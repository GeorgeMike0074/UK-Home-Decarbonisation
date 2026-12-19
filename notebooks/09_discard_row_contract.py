
import dlt
import duckdb
import json

from pathlib import Path


# ==================================================
# SECTION 1: Configure the experimental environment
# ==================================================

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "discard_row_lab.duckdb"
)

database_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

PIPELINE_NAME = "greengrid_discard_row_lab"

DATASET_NAME = "sandbox"


# ==================================================
# SECTION 2: Define schema contracts
# ==================================================

BASELINE_CONTRACT = {
    "tables": "evolve",
    "columns": "evolve",
    "data_type": "evolve"
}

DISCARD_ROW_CONTRACT = {
    "tables": "freeze",
    "columns": "freeze",
    "data_type": "discard_row"
}


# ==================================================
# SECTION 3: Define baseline installation records
# ==================================================

baseline_installations = [
    {
        "installation_id": "TEST001",
        "location": "London",
        "status": "Completed",
        "installation_cost": 8500,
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


# ==================================================
# SECTION 4: Define incoming test records
# ==================================================

incoming_installations = [
    {
        "installation_id": "TEST003",
        "location": "Birmingham",
        "status": "Completed",
        "installation_cost": 9100,
        "equipment": {
            "type": "Ground Source Heat Pump",
            "capacity_kw": 12
        }
    },
    {
        "installation_id": "TEST004",
        "location": "Leeds",
        "status": "Scheduled",
        "installation_cost": "Unknown",
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8
        }
    },
    {
        "installation_id": "TEST005",
        "location": "Bristol",
        "status": "Completed",
        "installation_cost": 8200,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 10
        }
    }
]


# ==================================================
# SECTION 5: Create a reusable dlt resource
# ==================================================

def create_installation_resource(records, contract):

    @dlt.resource(
        name="installations",
        primary_key="installation_id",
        write_disposition="merge",
        schema_contract=contract
    )
    def installation_resource():

        for installation in records:
            yield installation

    return installation_resource()


# ==================================================
# SECTION 6: Configure the pipeline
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
# SECTION 7: Capture destination snapshots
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
# SECTION 8: Establish the baseline schema
# ==================================================

def establish_baseline(pipeline):

    print("\nEstablishing baseline schema:")

    resource = create_installation_resource(
        baseline_installations,
        BASELINE_CONTRACT
    )

    load_info = pipeline.run(
        resource,
        schema_contract=BASELINE_CONTRACT
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    snapshot = capture_snapshot()

    assert len(snapshot["records"]) == 2, (
        "Baseline must contain two records"
    )

    assert len(snapshot["columns"]) == 8, (
        "Baseline must contain eight columns"
    )

    print("PASS: Baseline schema established.")

    print("Baseline records:", len(snapshot["records"]))

    print("Baseline columns:", len(snapshot["columns"]))

    return snapshot


# ==================================================
# SECTION 9: Validate incoming test data
# ==================================================

def validate_test_input():

    print("\nIncoming installation records:")

    print(json.dumps(
        incoming_installations,
        indent=4
    ))

    assert len(incoming_installations) == 3, (
        "Expected three incoming records"
    )

    incoming_ids = {
        record["installation_id"]
        for record in incoming_installations
    }

    assert len(incoming_ids) == 3, (
        "Incoming installation IDs must be unique"
    )

    invalid_records = [
        record
        for record in incoming_installations
        if record["installation_cost"] == "Unknown"
    ]

    assert len(invalid_records) == 1, (
        "Expected one incompatible record"
    )

    assert invalid_records[0]["installation_id"] == "TEST004"

    print("PASS: Incoming test data validated.")


# ==================================================
# SECTION 10: Execute discard_row ingestion
# ==================================================

def run_discard_row_experiment(pipeline):

    print("\nExecuting discard_row experiment:")

    print("\nActive schema contract:")

    print(json.dumps(
        DISCARD_ROW_CONTRACT,
        indent=4
    ))

    resource = create_installation_resource(
        incoming_installations,
        DISCARD_ROW_CONTRACT
    )

    load_info = pipeline.run(
        resource,
        schema_contract=DISCARD_ROW_CONTRACT
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    print("PASS: Pipeline completed without failed load jobs.")


# ==================================================
# SECTION 11: Reconcile incoming and loaded records
# ==================================================

def reconcile_records(before, after):

    baseline_ids = {
        record[0]
        for record in before["records"]
    }

    destination_ids = {
        record[0]
        for record in after["records"]
    }

    incoming_ids = {
        record["installation_id"]
        for record in incoming_installations
    }

    accepted_ids = incoming_ids.intersection(
        destination_ids
    )

    rejected_ids = incoming_ids.difference(
        destination_ids
    )

    new_ids = destination_ids.difference(
        baseline_ids
    )

    total_incoming = len(incoming_ids)

    total_accepted = len(accepted_ids)

    total_rejected = len(rejected_ids)

    acceptance_rate = (
        total_accepted / total_incoming
    ) * 100

    rejection_rate = (
        total_rejected / total_incoming
    ) * 100

    print("\nSource-to-destination reconciliation:")

    print("Incoming records:", total_incoming)

    print("Accepted records:", total_accepted)

    print("Rejected records:", total_rejected)

    print("New destination records:", len(new_ids))

    print("Accepted IDs:", sorted(accepted_ids))

    print("Rejected IDs:", sorted(rejected_ids))

    print(f"Acceptance rate: {acceptance_rate:.2f}%")

    print(f"Rejection rate: {rejection_rate:.2f}%")

    assert accepted_ids == {"TEST003", "TEST005"}

    assert rejected_ids == {"TEST004"}

    assert new_ids == accepted_ids

    assert total_incoming == (
        total_accepted + total_rejected
    )

    print("PASS: Source-to-destination reconciliation.")


# ==================================================
# SECTION 12: Validate destination integrity
# ==================================================

def validate_destination(before, after):

    print("\nRunning destination integrity checks:")

    assert before["columns"] == after["columns"]

    print("PASS: Destination columns unchanged.")

    assert len(after["records"]) == 4

    print("PASS: Four destination records exist.")

    destination_ids = {
        record[0]
        for record in after["records"]
    }

    assert len(destination_ids) == 4

    print("PASS: No duplicate installation IDs.")

    assert "TEST004" not in destination_ids

    print("PASS: Incompatible installation excluded.")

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

    total_cost = sum(
        record[3]
        for record in after["records"]
    )

    assert total_cost == 33000

    print("PASS: Total recorded cost is correct.")

    assert len(after["loads"]) == len(before["loads"]) + 1

    assert after["loads"][:-1] == before["loads"]

    assert after["loads"][-1][1] == 0

    print("PASS: One additional completed load recorded.")


# ==================================================
# SECTION 13: Display final destination records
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

                SUM(installation_cost) AS total_cost,

                ROUND(
                    AVG(installation_cost),
                    2
                ) AS average_cost

            FROM sandbox.installations
        """).show()


# ==================================================
# SECTION 14: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting discard_row contract experiment.")

    if database_path.exists():

        raise RuntimeError(
            "Experiment database already exists. "
            "Inspect the existing results before rerunning."
        )

    validate_test_input()

    pipeline = create_pipeline()

    before = establish_baseline(pipeline)

    run_discard_row_experiment(pipeline)

    after = capture_snapshot()

    reconcile_records(before, after)

    validate_destination(before, after)

    display_destination()

    print("\nExperiment 5C.1 completed successfully.")
