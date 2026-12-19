
import dlt
import json

from importlib import import_module


# SECTION 1: Reuse existing validation functions

contract_lab = import_module("05_schema_contracts")

database_path = contract_lab.database_path

capture_snapshot = contract_lab.capture_snapshot

find_validation_error = contract_lab.find_validation_error

validate_destination = contract_lab.validate_destination


# SECTION 2: Configure the data type contract

SCHEMA_CONTRACT = {
    "tables": "freeze",
    "columns": "evolve",
    "data_type": "freeze"
}


# SECTION 3: Define incompatible test data

installations = [
    {
        "installation_id": "TEST001",
        "location": "London",
        "status": "Completed",
        "installation_cost": "Unknown",
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8
        }
    },
    {
        "installation_id": "TEST002",
        "location": "Manchester",
        "status": "Scheduled",
        "installation_cost": 7200,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 6
        }
    }
]


# SECTION 4: Define the dlt resource

@dlt.resource(
    name="installations",
    primary_key="installation_id",
    write_disposition="merge",
    schema_contract=SCHEMA_CONTRACT
)
def installation_resource():

    for installation in installations:
        yield installation


# SECTION 5: Validate the test input

def validate_test_input():

    print("\nValidating incoming test data:")

    records = list(installation_resource())

    assert len(records) == 2, (
        "Expected two incoming records"
    )

    invalid_records = [
        record
        for record in records
        if record["installation_cost"] == "Unknown"
    ]

    assert len(invalid_records) == 1, (
        "Expected one incompatible cost value"
    )

    assert isinstance(
        invalid_records[0]["installation_cost"],
        str
    ), "Expected a string value"

    print(json.dumps(invalid_records, indent=4))

    print("\nConfigured schema contract:")

    print(json.dumps(SCHEMA_CONTRACT, indent=4))

    print("\nTest input validation passed.")


# SECTION 6: Configure and execute the pipeline

def run_pipeline():

    pipeline = dlt.pipeline(
        pipeline_name="greengrid_schema_contract_lab",

        destination=dlt.destinations.duckdb(
            credentials=str(database_path)
        ),

        dataset_name="sandbox"
    )

    load_info = pipeline.run(
        installation_resource(),
        schema_contract=SCHEMA_CONTRACT
    )

    print(load_info)


# SECTION 7: Validate absence of variant columns

def validate_variant_columns(snapshot):

    column_names = [
        column[0]
        for column in snapshot["columns"]
    ]

    variant_columns = [
        column
        for column in column_names
        if column.startswith("installation_cost__v_")
    ]

    assert len(variant_columns) == 0, (
        "Unexpected installation cost variant column created"
    )

    print("PASS: No installation cost variant columns created.")

    cost_column = [
        column
        for column in snapshot["columns"]
        if column[0] == "installation_cost"
    ]

    assert len(cost_column) == 1, (
        "Installation cost column missing or duplicated"
    )

    assert cost_column[0][1] == "BIGINT", (
        "Installation cost data type changed"
    )

    print("PASS: Installation cost remains BIGINT.")


# SECTION 8: Execute the controlled experiment

if __name__ == "__main__":

    print("\nStarting incompatible data type experiment.")

    validate_test_input()

    before = capture_snapshot()

    assert len(before["columns"]) == 8, (
        "Expected eight baseline columns"
    )

    assert len(before["records"]) == 2, (
        "Expected two baseline records"
    )

    print("\nBaseline snapshot captured.")

    print("Columns:", len(before["columns"]))
    print("Records:", len(before["records"]))
    print("Loads:", len(before["loads"]))

    try:

        run_pipeline()

    except Exception as error:

        print("\nPipeline raised an exception.")

        print("Exception type:", type(error).__name__)

        print("Exception message:", str(error))

        validation_error = find_validation_error(error)

        if validation_error is None:
            raise

        error_message = str(validation_error)

        if "installation_cost" not in error_message:
            raise

        if "data_type" not in error_message:
            raise

        print("\nExpected data type violation confirmed.")

    else:

        raise AssertionError(
            "Pipeline unexpectedly accepted the incompatible value."
        )

    after = capture_snapshot()

    validate_destination(before, after)

    validate_variant_columns(after)

    print("\nExperiment 5B completed successfully.")
