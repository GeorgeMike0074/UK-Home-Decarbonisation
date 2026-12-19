"""Demonstrate dlt schema contract enforcement and destination integrity validation."""

import dlt
import duckdb
import json

from pathlib import Path
from dlt.common.schema.exceptions import DataValidationError


# SECTION 1: Configure the testing environment

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "schema_contract_lab.duckdb"
)


# SECTION 2: Define the schema contract

SCHEMA_CONTRACT = {
    "tables": "freeze",
    "columns": "freeze",
    "data_type": "freeze"
}


# SECTION 3: Define incoming test records

installations = [
    {
        "installation_id": "TEST001",
        "location": "London",
        "status": "Completed",
        "installation_cost": 8500,
        "installer_rating": 4.8,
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


# SECTION 5: Validate incoming test data

def validate_test_input():

    print("\nValidating incoming test data:")

    records = list(installation_resource())

    unexpected_records = [
        record
        for record in records
        if "installer_rating" in record
    ]

    assert len(records) == 2, (
        "Unexpected number of incoming records"
    )

    assert len(unexpected_records) == 1, (
        "Test input must contain one unexpected column"
    )

    assert unexpected_records[0]["installer_rating"] == 4.8, (
        "Incorrect test attribute value"
    )

    print(json.dumps(unexpected_records, indent=4))

    print("\nConfigured schema contract:")

    print(json.dumps(SCHEMA_CONTRACT, indent=4))

    print("\nTest input validation passed.")


# SECTION 6: Capture destination snapshot

def capture_snapshot():

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        columns = conn.execute("""
            SELECT
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'sandbox'
              AND table_name = 'installations'
            ORDER BY ordinal_position
        """).fetchall()

        records = conn.execute("""
            SELECT *
            FROM sandbox.installations
            ORDER BY installation_id
        """).fetchall()

        loads = conn.execute("""
            SELECT
                load_id,
                status,
                schema_version_hash
            FROM sandbox._dlt_loads
            ORDER BY inserted_at
        """).fetchall()

        schema_versions = conn.execute("""
            SELECT
                version,
                version_hash
            FROM sandbox._dlt_version
            ORDER BY inserted_at
        """).fetchall()

        return {
            "columns": columns,
            "records": records,
            "loads": loads,
            "schema_versions": schema_versions
        }


# SECTION 7: Configure and execute the pipeline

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


# SECTION 8: Inspect the exception chain

def find_validation_error(error):

    visited = set()

    while error is not None:

        if id(error) in visited:
            break

        visited.add(id(error))

        if isinstance(error, DataValidationError):
            return error

        error = (
            getattr(error, "exception", None)
            or error.__cause__
            or error.__context__
        )

    return None


# SECTION 9: Validate destination preservation

def validate_destination(before, after):

    print("\nRunning destination preservation checks:")

    assert before["columns"] == after["columns"], (
        "Destination schema changed"
    )

    print("PASS: Destination schema unchanged.")

    assert before["records"] == after["records"], (
        "Existing installation records changed"
    )

    print("PASS: Existing records unchanged.")

    assert before["loads"] == after["loads"], (
        "Unexpected destination load detected"
    )

    print("PASS: Destination load history unchanged.")

    assert (
        before["schema_versions"]
        == after["schema_versions"]
    ), "Stored schema version history changed"

    print("PASS: Schema version history unchanged.")

    column_names = [
        column[0]
        for column in after["columns"]
    ]

    assert "installer_rating" not in column_names, (
        "Unexpected column exists in destination"
    )

    print("PASS: Unexpected column does not exist.")

    assert len(after["records"]) == 2, (
        "Unexpected destination record count"
    )

    print("PASS: Both installation records preserved.")


# SECTION 10: Execute the controlled experiment

if __name__ == "__main__":

    print("\nStarting controlled schema contract experiment.")

    # Validate the test input before ingestion

    validate_test_input()

    # Capture the original destination state

    before = capture_snapshot()

    assert len(before["columns"]) == 8, (
        "Baseline schema must contain eight columns"
    )

    assert len(before["records"]) == 2, (
        "Baseline must contain two records"
    )

    print("\nBaseline snapshot captured.")

    print("Columns:", len(before["columns"]))
    print("Records:", len(before["records"]))
    print("Loads:", len(before["loads"]))

    # Attempt the intentional schema violation

    try:

        run_pipeline()

    except Exception as error:

        print("\nPipeline raised an exception.")

        print("Exception type:", type(error).__name__)

        print("Exception message:", str(error))

        validation_error = find_validation_error(error)

        if validation_error is None:
            raise

        if "installer_rating" not in str(validation_error):
            raise

        print("\nExpected schema validation error confirmed.")

    else:

        raise AssertionError(
            "Pipeline unexpectedly accepted the new column."
        )

    # Capture the destination state after failure

    after = capture_snapshot()

    # Compare the two snapshots

    validate_destination(before, after)

    print("\nExperiment 5A completed successfully.")
