
import dlt
import duckdb
import json

from pathlib import Path
from importlib import import_module


# ==================================================
# SECTION 1: Reuse existing components
# ==================================================

row_lab = import_module("09_discard_row_contract")

value_lab = import_module("10_discard_value_contract")

baseline_installations = row_lab.baseline_installations

BASELINE_CONTRACT = row_lab.BASELINE_CONTRACT

DISCARD_VALUE_CONTRACT = value_lab.DISCARD_VALUE_CONTRACT

load_installations = value_lab.load_installations


# ==================================================
# SECTION 2: Configure an independent sandbox
# ==================================================

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "merge_value_lab.duckdb"
)

database_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

PIPELINE_NAME = "greengrid_merge_value_lab"

DATASET_NAME = "sandbox"


# ==================================================
# SECTION 3: Define an incompatible update
# ==================================================

incoming_updates = [
    {
        "installation_id": "TEST002",
        "location": "Manchester",
        "status": "Completed",
        "installation_cost": "Unknown",
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 6
        }
    }
]


# ==================================================
# SECTION 4: Create the pipeline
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
# SECTION 5: Capture destination snapshots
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
                equipment__capacity_kw,
                _dlt_load_id,
                _dlt_id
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
# SECTION 6: Retrieve a specific installation
# ==================================================

def get_installation(snapshot, installation_id):

    matches = [
        record
        for record in snapshot["records"]
        if record[0] == installation_id
    ]

    assert len(matches) == 1, (
        f"{installation_id} is missing or duplicated"
    )

    return matches[0]


# ==================================================
# SECTION 7: Validate the experimental input
# ==================================================

def validate_test_input():

    print("\nIncoming update:")

    print(json.dumps(
        incoming_updates,
        indent=4
    ))

    assert len(incoming_updates) == 1

    record = incoming_updates[0]

    assert record["installation_id"] == "TEST002"

    assert record["status"] == "Completed"

    assert record["installation_cost"] == "Unknown"

    print("PASS: Incoming update validated.")


# ==================================================
# SECTION 8: Display the before-and-after comparison
# ==================================================

def compare_installation(before, after):

    old_record = get_installation(
        before,
        "TEST002"
    )

    new_record = get_installation(
        after,
        "TEST002"
    )

    print("\nTEST002 before-and-after comparison:")

    fields = [
        "Installation ID",
        "Location",
        "Status",
        "Installation cost",
        "Equipment type",
        "Equipment capacity",
        "Load ID",
        "dlt row ID"
    ]

    for index, field in enumerate(fields):

        print(
            f"{field}: "
            f"{old_record[index]} "
            f"-> {new_record[index]}"
        )

    return old_record, new_record


# ==================================================
# SECTION 9: Validate merge integrity
# ==================================================

def validate_merge(before, after):

    print("\nRunning merge integrity checks:")

    assert before["columns"] == after["columns"]

    print("PASS: Destination columns unchanged.")

    assert len(after["records"]) == 2

    print("PASS: Two destination records retained.")

    destination_ids = {
        record[0]
        for record in after["records"]
    }

    assert destination_ids == {
        "TEST001",
        "TEST002"
    }

    print("PASS: No missing or duplicate installations.")

    old_unaffected = get_installation(
        before,
        "TEST001"
    )

    new_unaffected = get_installation(
        after,
        "TEST001"
    )

    assert old_unaffected == new_unaffected

    print("PASS: Unaffected installation preserved.")

    old_record = get_installation(
        before,
        "TEST002"
    )

    new_record = get_installation(
        after,
        "TEST002"
    )

    assert old_record[2] == "Scheduled"

    assert old_record[3] == 7200

    assert new_record[2] == "Completed"

    print("PASS: Valid status update applied.")

    assert old_record[1] == new_record[1]

    assert old_record[4:6] == new_record[4:6]

    print("PASS: Location and equipment preserved.")

    assert old_record[6] != new_record[6]

    print("PASS: Updated record has a new load ID.")

    assert len(after["loads"]) == len(before["loads"]) + 1

    assert after["loads"][:-1] == before["loads"]

    assert after["loads"][-1][1] == 0

    assert new_record[6] == after["loads"][-1][0]

    print("PASS: One additional completed load recorded.")

    column_names = [
        column[0]
        for column in after["columns"]
    ]

    assert not any(
        column.startswith("installation_cost__v_")
        for column in column_names
    )

    print("PASS: No cost variant columns created.")


# ==================================================
# SECTION 10: Investigate cost preservation
# ==================================================

def investigate_cost_preservation(before, after):

    old_record = get_installation(
        before,
        "TEST002"
    )

    new_record = get_installation(
        after,
        "TEST002"
    )

    old_cost = old_record[3]

    new_cost = new_record[3]

    print("\nInvestigating installation cost preservation:")

    print("Original cost:", old_cost)

    print("Incoming cost:", "Unknown")

    print("Final destination cost:", new_cost)

    if new_cost is None:

        print(
            "\nFINDING: Previously valid installation "
            "cost was replaced with NULL."
        )

        print(
            "DATA QUALITY RISK: "
            "Merge caused loss of known cost information."
        )

    elif new_cost == old_cost:

        print(
            "\nFINDING: Previously valid installation "
            "cost was preserved."
        )

    else:

        raise AssertionError(
            f"Unexpected destination cost: {new_cost}"
        )


# ==================================================
# SECTION 11: Calculate business metrics
# ==================================================

def calculate_metrics(snapshot):

    records = snapshot["records"]

    total_installations = len(records)

    completed_installations = sum(
        record[2] == "Completed"
        for record in records
    )

    known_costs = [
        record[3]
        for record in records
        if record[3] is not None
    ]

    total_known_cost = sum(known_costs)

    return {
        "total_installations": total_installations,

        "completed_installations": completed_installations,

        "completion_rate": (
            completed_installations
            / total_installations
        ) * 100,

        "known_costs": len(known_costs),

        "missing_costs": (
            total_installations - len(known_costs)
        ),

        "cost_completeness": (
            len(known_costs)
            / total_installations
        ) * 100,

        "total_known_cost": total_known_cost,

        "average_known_cost": (
            total_known_cost / len(known_costs)
            if known_costs
            else None
        )
    }


# ==================================================
# SECTION 12: Compare business metrics
# ==================================================

def compare_business_metrics(before, after):

    before_metrics = calculate_metrics(before)

    after_metrics = calculate_metrics(after)

    print("\nBusiness metrics before and after merge:")

    for metric in before_metrics:

        print(
            f"{metric}: "
            f"{before_metrics[metric]} "
            f"-> {after_metrics[metric]}"
        )

    cost_change = (
        after_metrics["total_known_cost"]
        - before_metrics["total_known_cost"]
    )

    print("\nChange in recorded cost:", cost_change)

    if cost_change < 0:

        print(
            "WARNING: Recorded cost decreased "
            "following an incompatible update."
        )


# ==================================================
# SECTION 13: Display destination records
# ==================================================

def display_destination():

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        print("\nFinal destination records:")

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


# ==================================================
# SECTION 14: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting merge value preservation experiment.")

    if database_path.exists():

        raise RuntimeError(
            "Experiment database already exists. "
            "Inspect existing results before rerunning."
        )

    validate_test_input()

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

    assert get_installation(
        before,
        "TEST002"
    )[3] == 7200

    print("PASS: Baseline schema established.")

    print("\nExecuting incompatible merge update:")

    print(json.dumps(
        DISCARD_VALUE_CONTRACT,
        indent=4
    ))

    load_installations(
        pipeline,
        incoming_updates,
        DISCARD_VALUE_CONTRACT
    )

    after = capture_snapshot()

    compare_installation(before, after)

    validate_merge(before, after)

    investigate_cost_preservation(before, after)

    compare_business_metrics(before, after)

    display_destination()

    print("\nExperiment 5C.3 completed successfully.")
