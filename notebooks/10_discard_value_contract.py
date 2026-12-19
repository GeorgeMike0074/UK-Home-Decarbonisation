
import dlt
import duckdb
import json

from pathlib import Path
from importlib import import_module


# ==================================================
# SECTION 1: Reuse existing experimental components
# ==================================================

row_lab = import_module("09_discard_row_contract")

baseline_installations = row_lab.baseline_installations

incoming_installations = row_lab.incoming_installations

create_installation_resource = (
    row_lab.create_installation_resource
)

BASELINE_CONTRACT = row_lab.BASELINE_CONTRACT


# ==================================================
# SECTION 2: Configure an independent environment
# ==================================================

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "discard_value_lab.duckdb"
)

database_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

PIPELINE_NAME = "greengrid_discard_value_lab"

DATASET_NAME = "sandbox"


# ==================================================
# SECTION 3: Define the discard_value contract
# ==================================================

DISCARD_VALUE_CONTRACT = {
    "tables": "freeze",
    "columns": "freeze",
    "data_type": "discard_value"
}


# ==================================================
# SECTION 4: Configure the pipeline
# ==================================================

def create_pipeline():

    return dlt.pipeline(
        pipeline_name=PIPELINE_NAME,

        destination=dlt.destinations.duckdb(
            credentials=str(database_path)
        ),

        dataset_name=DATASET_NAME
    )


# ==================================================
# SECTION 5: Create a reusable ingestion function
# ==================================================

def load_installations(pipeline, records, contract):

    resource = create_installation_resource(
        records,
        contract
    )

    load_info = pipeline.run(
        resource,
        schema_contract=contract
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    return load_info


# ==================================================
# SECTION 6: Capture destination snapshots
# ==================================================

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
            SELECT
                installation_id,
                location,
                status,
                installation_cost,
                equipment__type,
                equipment__capacity_kw
            FROM sandbox.installations
            ORDER BY installation_id
        """).fetchall()

        loads = conn.execute("""
            SELECT
                load_id,
                status
            FROM sandbox._dlt_loads
            ORDER BY inserted_at
        """).fetchall()

        return {
            "columns": columns,
            "records": records,
            "loads": loads
        }


# ==================================================
# SECTION 7: Validate destination integrity
# ==================================================

def validate_destination(before, after):

    print("\nRunning destination integrity checks:")

    assert before["columns"] == after["columns"]

    print("PASS: Destination schema unchanged.")

    assert len(after["records"]) == 5

    print("PASS: Five destination records exist.")

    destination_ids = {
        record[0]
        for record in after["records"]
    }

    assert destination_ids == {
        "TEST001",
        "TEST002",
        "TEST003",
        "TEST004",
        "TEST005"
    }

    print("PASS: All expected installations retained.")

    baseline_ids = {
        record[0]
        for record in before["records"]
    }

    preserved_records = [
        record
        for record in after["records"]
        if record[0] in baseline_ids
    ]

    assert preserved_records == before["records"]

    print("PASS: Existing business records preserved.")

    column_names = [
        column[0]
        for column in after["columns"]
    ]

    assert not any(
        column.startswith("installation_cost__v_")
        for column in column_names
    )

    print("PASS: No cost variant columns created.")

    assert len(after["loads"]) == len(before["loads"]) + 1

    assert after["loads"][:-1] == before["loads"]

    assert after["loads"][-1][1] == 0

    print("PASS: One additional completed load recorded.")


# ==================================================
# SECTION 8: Validate the discarded value
# ==================================================

def validate_discarded_value(after):

    print("\nValidating discarded cost value:")

    target_records = [
        record
        for record in after["records"]
        if record[0] == "TEST004"
    ]

    assert len(target_records) == 1

    record = target_records[0]

    assert record[1] == "Leeds"

    assert record[2] == "Scheduled"

    assert record[3] is None

    assert record[4] == "Air Source Heat Pump"

    assert record[5] == 8

    print("PASS: TEST004 retained.")

    print("PASS: Location and status preserved.")

    print("PASS: Incompatible cost replaced by NULL.")

    print("PASS: Equipment attributes preserved.")

    expected_costs = {
        "TEST001": 8500,
        "TEST002": 7200,
        "TEST003": 9100,
        "TEST005": 8200
    }

    for record in after["records"]:

        if record[0] in expected_costs:

            assert record[3] == expected_costs[record[0]]

    print("PASS: All valid cost values preserved.")


# ==================================================
# SECTION 9: Reconcile source and destination
# ==================================================

def reconcile_records(before, after):

    incoming_ids = {
        record["installation_id"]
        for record in incoming_installations
    }

    baseline_ids = {
        record[0]
        for record in before["records"]
    }

    destination_ids = {
        record[0]
        for record in after["records"]
    }

    accepted_ids = incoming_ids & destination_ids

    rejected_ids = incoming_ids - destination_ids

    new_ids = destination_ids - baseline_ids

    new_records = [
        record
        for record in after["records"]
        if record[0] in new_ids
    ]

    missing_cost_ids = {
        record[0]
        for record in new_records
        if record[3] is None
    }

    print("\nSource-to-destination reconciliation:")

    print("Incoming records:", len(incoming_ids))

    print("Accepted records:", len(accepted_ids))

    print("Rejected records:", len(rejected_ids))

    print("Accepted IDs:", sorted(accepted_ids))

    print("Rejected IDs:", sorted(rejected_ids))

    print("New records with missing costs:",
          len(missing_cost_ids))

    print("Missing cost IDs:", sorted(missing_cost_ids))

    acceptance_rate = (
        len(accepted_ids) / len(incoming_ids)
    ) * 100

    cost_completeness = (
        (len(new_records) - len(missing_cost_ids))
        / len(new_records)
    ) * 100

    print(f"Record acceptance rate: {acceptance_rate:.2f}%")

    print(f"Incoming cost completeness: {cost_completeness:.2f}%")

    assert accepted_ids == incoming_ids

    assert len(rejected_ids) == 0

    assert new_ids == incoming_ids

    assert missing_cost_ids == {"TEST004"}

    print("PASS: Source-to-destination reconciliation.")


# ==================================================
# SECTION 10: Display final business metrics
# ==================================================

def display_destination():

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        print("\nFinal installation records:")

        conn.sql("""
            SELECT
                installation_id,
                location,
                status,
                installation_cost,
                _dlt_load_id
            FROM sandbox.installations
            ORDER BY installation_id
        """).show()

        print("\nFinal business summary:")

        conn.sql("""
            SELECT
                COUNT(*) AS total_installations,

                COUNT(*) FILTER (
                    WHERE status = 'Completed'
                ) AS completed_installations,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status = 'Completed'
                    ) / NULLIF(COUNT(*), 0),
                    2
                ) AS completion_rate,

                COUNT(installation_cost) AS known_costs,

                COUNT(*) FILTER (
                    WHERE installation_cost IS NULL
                ) AS missing_costs,

                ROUND(
                    100.0 * COUNT(installation_cost)
                    / NULLIF(COUNT(*), 0),
                    2
                ) AS cost_completeness,

                SUM(installation_cost) AS total_known_cost,

                ROUND(
                    AVG(installation_cost),
                    2
                ) AS average_known_cost

            FROM sandbox.installations
        """).show()


# ==================================================
# SECTION 11: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting discard_value contract experiment.")

    if database_path.exists():

        raise RuntimeError(
            "Experiment database already exists. "
            "Inspect the existing results before rerunning."
        )

    row_lab.validate_test_input()

    pipeline = create_pipeline()

    print("\nEstablishing baseline schema:")

    load_installations(
        pipeline,
        baseline_installations,
        BASELINE_CONTRACT
    )

    before = capture_snapshot()

    assert len(before["records"]) == 2

    assert len(before["columns"]) == 8

    print("PASS: Baseline schema established.")

    print("\nExecuting discard_value experiment:")

    print(json.dumps(
        DISCARD_VALUE_CONTRACT,
        indent=4
    ))

    load_installations(
        pipeline,
        incoming_installations,
        DISCARD_VALUE_CONTRACT
    )

    after = capture_snapshot()

    validate_destination(before, after)

    validate_discarded_value(after)

    reconcile_records(before, after)

    display_destination()

    print("\nExperiment 5C.2 completed successfully.")
