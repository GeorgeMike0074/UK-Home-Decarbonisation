
import dlt
import duckdb
import json

from pathlib import Path
from copy import deepcopy
from importlib import import_module
from datetime import datetime, timezone
from collections import Counter
from uuid import uuid4


# ==================================================
# SECTION 1: Reuse the business validation engine
# ==================================================

validation_lab = import_module(
    "12_business_rule_validation"
)

make_installation = validation_lab.make_installation

validate_installation = (
    validation_lab.validate_installation
)

validate_batch = validation_lab.validate_batch


# ==================================================
# SECTION 2: Configure the experimental environment
# ==================================================

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "safe_merge_lab.duckdb"
)

database_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

PIPELINE_NAME = "greengrid_safe_merge_lab"

DATASET_NAME = "sandbox"

COST_RULES = {"DQ004", "DQ005"}


# ==================================================
# SECTION 3: Establish valid baseline records
# ==================================================

baseline_records = [

    make_installation(
        "SAFE001",
        location="London",
        installation_cost=7200
    ),

    make_installation(
        "SAFE002",
        location="Manchester",
        installation_cost=8500
    ),

    make_installation(
        "SAFE003",
        location="Birmingham",
        installation_cost=9100
    ),

    make_installation(
        "SAFE004",
        location="Leeds",
        installation_cost=7800
    )
]


# ==================================================
# SECTION 4: Define incoming updates
# ==================================================

incoming_records = [

    # Valid status, incompatible cost
    make_installation(
        "SAFE001",
        location="London",
        status="Completed",
        installation_cost="Unknown"
    ),

    # Valid status, negative cost
    make_installation(
        "SAFE002",
        location="Manchester",
        status="Completed",
        installation_cost=-500
    ),

    # Fully valid update
    make_installation(
        "SAFE003",
        location="Birmingham",
        status="Completed",
        installation_cost=9500
    ),

    # Invalid status, valid cost
    make_installation(
        "SAFE004",
        location="Leeds",
        status="Finished",
        installation_cost=8000
    ),

    # Valid new installation
    make_installation(
        "SAFE005",
        location="Bristol",
        installation_cost=8200
    ),

    # Invalid new installation
    make_installation(
        "SAFE006",
        location="Nottingham",
        installation_cost="Unknown"
    )
]


# ==================================================
# SECTION 5: Create the dlt resources
# ==================================================

@dlt.resource(
    name="installations",
    primary_key="installation_id",
    write_disposition="merge"
)
def installation_resource(records):

    yield from records


@dlt.resource(
    name="raw_updates",
    primary_key="source_record_id",
    write_disposition="merge"
)
def raw_update_resource(records):

    yield from records


@dlt.resource(
    name="merge_audit",
    primary_key="source_record_id",
    write_disposition="merge"
)
def merge_audit_resource(records):

    yield from records


@dlt.resource(
    name="quarantined_updates",
    primary_key="source_record_id",
    write_disposition="merge"
)
def quarantine_resource(records):

    yield from records


# ==================================================
# SECTION 6: Create the pipeline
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
# SECTION 7: Read existing destination records
# ==================================================

def read_existing_records():

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        rows = conn.execute("""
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

    return {

        row[0]: {

            "installation_id": row[0],

            "location": row[1],

            "status": row[2],

            "installation_cost": row[3],

            "equipment": {

                "type": row[4],

                "capacity_kw": row[5]
            }
        }

        for row in rows
    }


# ==================================================
# SECTION 8: Implement safe merge decisions
# ==================================================

def prepare_safe_updates(
    incoming,
    existing_records
):

    batch_id = str(uuid4())

    processed_at = datetime.now(
        timezone.utc
    ).isoformat()

    accepted_updates = []

    raw_updates = []

    audit_records = []

    quarantined_updates = []


    # Reuse batch validation, including duplicate checks

    _, rejected_records = validate_batch(
        incoming
    )

    errors_by_row = {

        record["source_row_number"]:
            record["validation_errors"]

        for record in rejected_records
    }


    for row_number, record in enumerate(
        incoming,
        start=1
    ):

        installation_id = record.get(
            "installation_id"
        )

        source_record_id = (
            f"{batch_id}:{row_number}"
        )

        previous = (

            existing_records.get(installation_id)

            if isinstance(installation_id, str)

            else None
        )

        errors = errors_by_row.get(
            row_number,
            []
        )

        error_rules = {

            error["rule_id"]

            for error in errors
        }

        candidate = deepcopy(record)

        final_record = None

        preserved_fields = []


        # Preserve original incoming payload

        raw_updates.append({

            "source_record_id": source_record_id,

            "batch_id": batch_id,

            "source_row_number": row_number,

            "original_payload": json.dumps(record),

            "received_at": processed_at
        })


        # CASE 1: Fully valid record

        if not errors:

            decision = (

                "UPDATE_ACCEPTED"

                if previous is not None

                else "INSERT_ACCEPTED"
            )

            final_record = candidate

            reason = (
                "All business rules satisfied"
            )


        # CASE 2: Existing record with cost-only errors

        elif (

            previous is not None

            and error_rules.issubset(COST_RULES)

        ):

            candidate["installation_cost"] = (
                previous["installation_cost"]
            )

            remaining_errors = validate_installation(
                candidate
            )

            if not remaining_errors:

                decision = "PARTIAL_UPDATE"

                final_record = candidate

                preserved_fields.append(
                    "installation_cost"
                )

                reason = (
                    "Invalid incoming cost rejected; "
                    "previous valid cost preserved"
                )

            else:

                decision = "REJECTED"

                reason = (
                    "Candidate failed revalidation"
                )


        # CASE 3: Other invalid updates or inserts

        else:

            decision = "REJECTED"

            reason = (
                "Record failed business validation "
                "and is not eligible for partial acceptance"
            )


        # Prepare accepted records for dlt

        if final_record is not None:

            accepted_updates.append(
                final_record
            )


        # Preserve rejected changes for investigation

        if errors:

            quarantined_updates.append({

                "source_record_id": source_record_id,

                "batch_id": batch_id,

                "installation_id": installation_id,

                "decision": decision,

                "error_count": len(errors),

                "validation_errors": json.dumps(
                    errors
                ),

                "original_payload": json.dumps(
                    record
                ),

                "resolution_status": "Pending",

                "quarantined_at": processed_at
            })


        # Record before-and-after audit information

        effective_record = (

            final_record

            if final_record is not None

            else previous
        )

        audit_records.append({

            "source_record_id": source_record_id,

            "batch_id": batch_id,

            "installation_id": installation_id,

            "decision": decision,

            "reason": reason,

            "preserved_fields": json.dumps(
                preserved_fields
            ),

            "error_rules": json.dumps(
                sorted(error_rules)
            ),

            "previous_cost": (
                previous["installation_cost"]
                if previous is not None
                else None
            ),

            "incoming_cost": json.dumps(
                record.get("installation_cost")
            ),

            "final_cost": (
                effective_record["installation_cost"]
                if effective_record is not None
                else None
            ),

            "previous_status": (
                previous["status"]
                if previous is not None
                else None
            ),

            "incoming_status": record.get("status"),

            "final_status": (
                effective_record["status"]
                if effective_record is not None
                else None
            ),

            "processed_at": processed_at
        })

    return {

        "accepted_updates": accepted_updates,

        "raw_updates": raw_updates,

        "audit_records": audit_records,

        "quarantined_updates": quarantined_updates
    }


# ==================================================
# SECTION 9: Validate prepared merge decisions
# ==================================================

def validate_prepared_updates(datasets):

    print("\nValidating safe merge decisions:")

    decisions = Counter(

        record["decision"]

        for record in datasets["audit_records"]
    )

    expected_decisions = {

        "PARTIAL_UPDATE": 2,

        "UPDATE_ACCEPTED": 1,

        "INSERT_ACCEPTED": 1,

        "REJECTED": 2
    }

    assert dict(decisions) == expected_decisions

    print("PASS: Expected merge decisions confirmed.")

    assert len(datasets["accepted_updates"]) == 4

    print("PASS: Four records approved for loading.")

    assert len(datasets["raw_updates"]) == 6

    print("PASS: All incoming payloads preserved.")

    assert len(datasets["quarantined_updates"]) == 4

    print("PASS: All invalid changes captured.")

    assert len(datasets["audit_records"]) == 6

    print("PASS: Every incoming record has an audit decision.")

    for record in datasets["accepted_updates"]:

        assert not validate_installation(record)

    print("PASS: All approved records satisfy business rules.")

    print("\nMerge decision summary:")

    print(json.dumps(dict(decisions), indent=4))


# ==================================================
# SECTION 10: Load approved records and audit tables
# ==================================================

def load_safe_updates(pipeline, datasets):

    load_info = pipeline.run(

        [

            installation_resource(
                datasets["accepted_updates"]
            ),

            raw_update_resource(
                datasets["raw_updates"]
            ),

            merge_audit_resource(
                datasets["audit_records"]
            ),

            quarantine_resource(
                datasets["quarantined_updates"]
            )
        ],

        schema_contract={

            "tables": "evolve",

            "columns": "evolve",

            "data_type": "freeze"
        }
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    print("PASS: Safe merge load completed.")


# ==================================================
# SECTION 11: Validate destination integrity
# ==================================================

def validate_destination(before):

    after = read_existing_records()

    print("\nRunning destination integrity checks:")

    assert len(after) == 5

    print("PASS: Five installation records retained.")


    # SAFE001: Unknown cost must not overwrite 7200

    assert after["SAFE001"]["installation_cost"] == 7200

    assert after["SAFE001"]["status"] == "Completed"

    print("PASS: SAFE001 cost preserved; status updated.")


    # SAFE002: Negative cost must not overwrite 8500

    assert after["SAFE002"]["installation_cost"] == 8500

    assert after["SAFE002"]["status"] == "Completed"

    print("PASS: SAFE002 cost preserved; status updated.")


    # SAFE003: Valid changes should be accepted

    assert after["SAFE003"]["installation_cost"] == 9500

    assert after["SAFE003"]["status"] == "Completed"

    print("PASS: SAFE003 valid cost and status accepted.")


    # SAFE004: Entire invalid update rejected

    assert after["SAFE004"] == before["SAFE004"]

    print("PASS: SAFE004 original record preserved.")


    # SAFE005: Valid new installation

    assert after["SAFE005"]["installation_cost"] == 8200

    print("PASS: SAFE005 inserted successfully.")


    # SAFE006: Invalid new installation

    assert "SAFE006" not in after

    print("PASS: SAFE006 excluded from installation table.")


    # Verify persistent audit and reconciliation

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        quality = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT installation_id),
                COUNT(*) FILTER (
                    WHERE installation_cost IS NULL
                ),
                COUNT(*) FILTER (
                    WHERE installation_cost <= 0
                ),
                SUM(installation_cost)

            FROM sandbox.installations
        """).fetchall()[0]

        assert quality == (
            5,
            5,
            0,
            0,
            41200
        )

        print("PASS: Installation quality and costs reconciled.")

        expected_counts = {

            "raw_updates": 6,

            "merge_audit": 6,

            "quarantined_updates": 4
        }

        for table, expected in expected_counts.items():

            actual = conn.execute(
                f"SELECT COUNT(*) FROM sandbox.{table}"
            ).fetchall()[0][0]

            assert actual == expected

            print(
                f"PASS: {table} contains {actual} records."
            )


        # Every raw update must have one audit decision

        audit_mismatches = conn.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT
                    r.source_record_id

                FROM sandbox.raw_updates AS r

                LEFT JOIN sandbox.merge_audit AS a
                    ON r.source_record_id =
                       a.source_record_id

                GROUP BY r.source_record_id

                HAVING COUNT(a.source_record_id) <> 1
            ) AS mismatches
        """).fetchall()[0][0]

        assert audit_mismatches == 0

        print("PASS: Raw updates and audit decisions reconciled.")


        # Confirm no incompatible cost variants

        variants = conn.execute("""
            SELECT COUNT(*)

            FROM information_schema.columns

            WHERE table_schema = 'sandbox'

                AND table_name = 'installations'

                AND starts_with(
                    column_name,
                    'installation_cost__v_'
                )
        """).fetchall()[0][0]

        assert variants == 0

        print("PASS: No installation cost variant columns.")


        # Verify two completed load packages

        load_count = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox._dlt_loads
            WHERE status = 0
        """).fetchall()[0][0]

        assert load_count == 2

        print("PASS: Both expected load packages completed.")

    return after


# ==================================================
# SECTION 12: Display business and audit results
# ==================================================

def display_results(before, after):

    before_cost = sum(

        record["installation_cost"]

        for record in before.values()
    )

    after_cost = sum(

        record["installation_cost"]

        for record in after.values()
    )

    print("\nBusiness metrics before and after merge:")

    print(
        "Installation count:",
        len(before),
        "->",
        len(after)
    )

    print(
        "Total recorded cost:",
        before_cost,
        "->",
        after_cost
    )

    print(
        "Change in recorded cost:",
        after_cost - before_cost
    )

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
                installation_cost

            FROM sandbox.installations

            ORDER BY installation_id
        """).show()


        print("\nSafe merge audit trail:")

        conn.sql("""
            SELECT
                installation_id,
                decision,
                previous_cost,
                incoming_cost,
                final_cost

            FROM sandbox.merge_audit

            ORDER BY installation_id
        """).show()


        print("\nQuarantined updates:")

        conn.sql("""
            SELECT
                installation_id,
                decision,
                error_count,
                resolution_status

            FROM sandbox.quarantined_updates

            ORDER BY installation_id
        """).show()


        print("\nMerge decision summary:")

        conn.sql("""
            SELECT
                decision,
                COUNT(*) AS record_count

            FROM sandbox.merge_audit

            GROUP BY decision

            ORDER BY decision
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

                SUM(installation_cost) AS total_cost,

                ROUND(
                    AVG(installation_cost),
                    2
                ) AS average_cost

            FROM sandbox.installations
        """).show()


# ==================================================
# SECTION 13: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting safe merge experiment.")

    if database_path.exists():

        raise RuntimeError(
            "Experiment database already exists. "
            "Inspect existing results before rerunning."
        )

    original_snapshot = deepcopy(
        incoming_records
    )

    valid_baseline, invalid_baseline = (
        validate_batch(baseline_records)
    )

    assert len(valid_baseline) == 4

    assert not invalid_baseline

    pipeline = create_pipeline()

    print("\nEstablishing baseline records:")

    baseline_load = pipeline.run(

        installation_resource(
            valid_baseline
        )
    )

    print(baseline_load)

    baseline_load.raise_on_failed_jobs()

    before = read_existing_records()

    assert len(before) == 4

    print("PASS: Baseline established.")

    datasets = prepare_safe_updates(
        incoming_records,
        before
    )

    validate_prepared_updates(datasets)

    print("\nExecuting safe merge pipeline:")

    load_safe_updates(
        pipeline,
        datasets
    )

    after = validate_destination(
        before
    )

    assert incoming_records == original_snapshot

    print("PASS: Original incoming records unchanged.")

    display_results(
        before,
        after
    )

    print("\nExperiment 5D.3 completed successfully.")
