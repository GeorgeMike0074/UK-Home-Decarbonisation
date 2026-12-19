
import dlt
import duckdb
import json

from pathlib import Path
from datetime import datetime, timezone
from importlib import import_module
from uuid import uuid4


# ==================================================
# SECTION 1: Import the existing validation engine
# ==================================================

validation_lab = import_module(
    "12_business_rule_validation"
)

installations = validation_lab.installations

validate_batch = validation_lab.validate_batch

summarise_violations = (
    validation_lab.summarise_violations
)

verify_results = validation_lab.verify_results


# ==================================================
# SECTION 2: Configure the experimental environment
# ==================================================

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "data_quality_lab.duckdb"
)

database_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

PIPELINE_NAME = "greengrid_data_quality_lab"

DATASET_NAME = "sandbox"


# ==================================================
# SECTION 3: Prepare batch metadata
# ==================================================

def create_batch_metadata():

    return {
        "batch_id": str(uuid4()),

        "received_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "source_system": "synthetic_installation_system",

        "validation_rule_version": "1.0"
    }


# ==================================================
# SECTION 4: Generate source record identifiers
# ==================================================

def create_source_record_id(
    batch_id,
    source_row_number
):

    return f"{batch_id}:{source_row_number}"


# ==================================================
# SECTION 5: Prepare persistent datasets
# ==================================================

def prepare_datasets(records, batch_metadata):

    valid_records, quarantined_records = (
        validate_batch(records)
    )

    verify_results(
        records,
        valid_records,
        quarantined_records
    )

    batch_id = batch_metadata["batch_id"]

    received_at = batch_metadata["received_at"]

    raw_rows = []

    accepted_rows = []

    quarantine_rows = []

    error_rows = []


    # Identify rejected source row numbers

    rejected_row_numbers = {
        record["source_row_number"]
        for record in quarantined_records
    }


    # Prepare raw and accepted records

    for row_number, record in enumerate(
        records,
        start=1
    ):

        source_record_id = create_source_record_id(
            batch_id,
            row_number
        )

        is_rejected = (
            row_number in rejected_row_numbers
        )

        raw_rows.append({

            "source_record_id": source_record_id,

            "batch_id": batch_id,

            "source_row_number": row_number,

            "installation_id": record.get(
                "installation_id"
            ),

            "received_at": received_at,

            "validation_status": (
                "Quarantined"
                if is_rejected
                else "Accepted"
            ),

            "original_payload": json.dumps(
                record,
                ensure_ascii=False
            )
        })

        if not is_rejected:

            accepted_rows.append({

                **record,

                "source_record_id": source_record_id,

                "batch_id": batch_id,

                "validated_at": received_at
            })


    # Prepare quarantined records

    for record in quarantined_records:

        source_record_id = create_source_record_id(
            batch_id,
            record["source_row_number"]
        )

        quarantine_id = f"Q:{source_record_id}"

        quarantine_rows.append({

            "quarantine_id": quarantine_id,

            "source_record_id": source_record_id,

            "batch_id": batch_id,

            "source_row_number": (
                record["source_row_number"]
            ),

            "installation_id": (
                record["installation_id"]
            ),

            "error_count": record["error_count"],

            "quarantined_at": received_at,

            "resolution_status": "Pending",

            "original_payload": json.dumps(
                record["original_record"],
                ensure_ascii=False
            )
        })


        # Prepare individual validation errors

        for error_number, error in enumerate(
            record["validation_errors"],
            start=1
        ):

            error_rows.append({

                "error_id": (
                    f"{quarantine_id}:{error_number}"
                ),

                "quarantine_id": quarantine_id,

                "source_record_id": source_record_id,

                "batch_id": batch_id,

                "rule_id": error["rule_id"],

                "field": error["field"],

                "message": error["message"],

                "rejected_value": json.dumps(
                    error["rejected_value"],
                    ensure_ascii=False
                ),

                "detected_at": received_at
            })


    # Prepare batch-level audit information

    source_count = len(records)

    accepted_count = len(accepted_rows)

    rejected_count = len(quarantine_rows)

    violation_count = len(error_rows)

    audit_rows = [{

        **batch_metadata,

        "source_count": source_count,

        "accepted_count": accepted_count,

        "rejected_count": rejected_count,

        "violation_count": violation_count,

        "acceptance_rate": round(
            100 * accepted_count / source_count,
            2
        ) if source_count else 0,

        "rejection_rate": round(
            100 * rejected_count / source_count,
            2
        ) if source_count else 0,

        "reconciliation_status": (
            "Passed"
            if source_count == (
                accepted_count + rejected_count
            )
            else "Failed"
        ),

        "rule_violation_summary": json.dumps(
            summarise_violations(
                quarantined_records
            )
        )
    }]

    return {

        "raw_installations": raw_rows,

        "installations": accepted_rows,

        "quarantined_installations": quarantine_rows,

        "validation_errors": error_rows,

        "batch_audit": audit_rows
    }


# ==================================================
# SECTION 6: Create a multi-resource dlt source
# ==================================================

@dlt.source(name="greengrid_data_quality")
def data_quality_source(datasets):

    @dlt.resource(
        name="raw_installations",
        write_disposition="append"
    )
    def raw_installations():

        yield from datasets["raw_installations"]


    @dlt.resource(
        name="installations",
        primary_key="installation_id",
        write_disposition="merge"
    )
    def valid_installations():

        yield from datasets["installations"]


    @dlt.resource(
        name="quarantined_installations",
        write_disposition="append"
    )
    def quarantined_installations():

        yield from datasets[
            "quarantined_installations"
        ]


    @dlt.resource(
        name="validation_errors",
        write_disposition="append"
    )
    def validation_errors():

        yield from datasets["validation_errors"]


    @dlt.resource(
        name="batch_audit",
        write_disposition="append"
    )
    def batch_audit():

        yield from datasets["batch_audit"]


    return [

        raw_installations,

        valid_installations,

        quarantined_installations,

        validation_errors,

        batch_audit
    ]


# ==================================================
# SECTION 7: Execute the dlt pipeline
# ==================================================

def run_pipeline(datasets):

    pipeline = dlt.pipeline(

        pipeline_name=PIPELINE_NAME,

        destination=dlt.destinations.duckdb(
            credentials=str(database_path)
        ),

        dataset_name=DATASET_NAME
    )

    load_info = pipeline.run(
        data_quality_source(datasets),

        schema_contract={
            "tables": "evolve",
            "columns": "evolve",
            "data_type": "evolve"
        }
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    print("PASS: Pipeline completed without failed jobs.")

    return pipeline


# ==================================================
# SECTION 8: Validate persisted data
# ==================================================

def validate_destination(datasets):

    print("\nRunning destination integrity checks:")

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        expected_counts = {

            "raw_installations": 13,

            "installations": 3,

            "quarantined_installations": 10,

            "validation_errors": 13,

            "batch_audit": 1
        }


        # Check all table counts

        for table, expected in expected_counts.items():

            actual = conn.execute(
                f"SELECT COUNT(*) FROM sandbox.{table}"
            ).fetchall()[0][0]

            assert actual == expected, (
                f"{table}: expected {expected}, got {actual}"
            )

            print(
                f"PASS: {table} contains {actual} records."
            )


        # Verify accepted installation IDs

        accepted_ids = conn.execute("""
            SELECT installation_id
            FROM sandbox.installations
            ORDER BY installation_id
        """).fetchall()

        assert accepted_ids == [

            ("DQTEST001",),

            ("DQTEST002",),

            ("DQTEST012",)
        ]

        print("PASS: Correct installations persisted.")


        # Check raw record identifier uniqueness

        duplicate_raw_ids = conn.execute("""
            SELECT
                COUNT(*) -
                COUNT(DISTINCT source_record_id)
            FROM sandbox.raw_installations
        """).fetchall()[0][0]

        assert duplicate_raw_ids == 0

        print("PASS: Raw source identifiers are unique.")


        # Check quarantine identifier uniqueness

        duplicate_quarantine_ids = conn.execute("""
            SELECT
                COUNT(*) -
                COUNT(DISTINCT quarantine_id)
            FROM sandbox.quarantined_installations
        """).fetchall()[0][0]

        assert duplicate_quarantine_ids == 0

        print("PASS: Quarantine identifiers are unique.")


        # Check error identifier uniqueness

        duplicate_error_ids = conn.execute("""
            SELECT
                COUNT(*) -
                COUNT(DISTINCT error_id)
            FROM sandbox.validation_errors
        """).fetchall()[0][0]

        assert duplicate_error_ids == 0

        print("PASS: Validation error identifiers are unique.")


        # Check complete source reconciliation

        classification_errors = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox.raw_installations AS r

            LEFT JOIN sandbox.installations AS i
                ON r.source_record_id = i.source_record_id

            LEFT JOIN sandbox.quarantined_installations AS q
                ON r.source_record_id = q.source_record_id

            WHERE
                (
                    i.source_record_id IS NULL
                    AND q.source_record_id IS NULL
                )
                OR
                (
                    i.source_record_id IS NOT NULL
                    AND q.source_record_id IS NOT NULL
                )
        """).fetchall()[0][0]

        assert classification_errors == 0

        print("PASS: Every raw record classified exactly once.")


        # Check orphan validation errors

        orphan_errors = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox.validation_errors AS e

            LEFT JOIN sandbox.quarantined_installations AS q
                ON e.quarantine_id = q.quarantine_id

            WHERE q.quarantine_id IS NULL
        """).fetchall()[0][0]

        assert orphan_errors == 0

        print("PASS: No orphan validation errors.")


        # Check quarantine error counts

        error_count_mismatches = conn.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT
                    q.quarantine_id,
                    q.error_count,
                    COUNT(e.error_id) AS actual_error_count

                FROM sandbox.quarantined_installations AS q

                LEFT JOIN sandbox.validation_errors AS e
                    ON q.quarantine_id = e.quarantine_id

                GROUP BY
                    q.quarantine_id,
                    q.error_count

                HAVING q.error_count <> COUNT(e.error_id)
            ) AS mismatches
        """).fetchall()[0][0]

        assert error_count_mismatches == 0

        print("PASS: Quarantine error counts reconciled.")


        # Check original payload preservation

        raw_payloads = conn.execute("""
            SELECT
                source_row_number,
                original_payload
            FROM sandbox.raw_installations
            ORDER BY source_row_number
        """).fetchall()

        for row_number, payload in raw_payloads:

            assert json.loads(payload) == (
                installations[row_number - 1]
            )

        print("PASS: All original source payloads preserved.")


        # Check quarantine payloads match raw records

        payload_mismatches = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox.quarantined_installations AS q

            LEFT JOIN sandbox.raw_installations AS r
                ON q.source_record_id = r.source_record_id

            WHERE
                r.source_record_id IS NULL
                OR q.original_payload
                    IS DISTINCT FROM r.original_payload
        """).fetchall()[0][0]

        assert payload_mismatches == 0

        print("PASS: Quarantine payloads match raw records.")


        # Check rule violation distribution

        actual_violations = dict(
            conn.execute("""
                SELECT
                    rule_id,
                    COUNT(*)
                FROM sandbox.validation_errors
                GROUP BY rule_id
                ORDER BY rule_id
            """).fetchall()
        )

        expected_violations = {

            "DQ001": 1,

            "DQ002": 2,

            "DQ003": 2,

            "DQ004": 1,

            "DQ005": 2,

            "DQ006": 1,

            "DQ007": 2,

            "DQ008": 2
        }

        assert actual_violations == expected_violations

        print("PASS: All rule violations persisted correctly.")


        # Check accepted installation costs

        total_cost = conn.execute("""
            SELECT SUM(installation_cost)
            FROM sandbox.installations
        """).fetchall()[0][0]

        assert total_cost == 24800

        print("PASS: Accepted installation costs reconciled.")


        # Check batch audit metrics

        audit = conn.execute("""
            SELECT
                source_count,
                accepted_count,
                rejected_count,
                violation_count,
                reconciliation_status
            FROM sandbox.batch_audit
        """).fetchall()[0]

        assert audit == (
            13,
            3,
            10,
            13,
            "Passed"
        )

        print("PASS: Batch audit metrics verified.")


# ==================================================
# SECTION 9: Display the persisted datasets
# ==================================================

def display_destination():

    with duckdb.connect(
        database=str(database_path),
        read_only=True
    ) as conn:

        print("\nAvailable sandbox tables:")

        conn.sql("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'sandbox'
            ORDER BY table_name
        """).show()


        print("\nBatch audit summary:")

        conn.sql("""
            SELECT
                source_count,
                accepted_count,
                rejected_count,
                violation_count,
                acceptance_rate,
                rejection_rate,
                reconciliation_status
            FROM sandbox.batch_audit
        """).show()


        print("\nAccepted installations:")

        conn.sql("""
            SELECT
                installation_id,
                location,
                status,
                installation_cost
            FROM sandbox.installations
            ORDER BY installation_id
        """).show()


        print("\nQuarantined installations:")

        conn.sql("""
            SELECT
                source_row_number,
                installation_id,
                error_count,
                resolution_status
            FROM sandbox.quarantined_installations
            ORDER BY source_row_number
        """).show()


        print("\nValidation rule summary:")

        conn.sql("""
            SELECT
                rule_id,
                COUNT(*) AS violation_count
            FROM sandbox.validation_errors
            GROUP BY rule_id
            ORDER BY rule_id
        """).show()


        print("\nDetailed errors for DQTEST010:")

        conn.sql("""
            SELECT
                q.installation_id,
                e.rule_id,
                e.field,
                e.rejected_value,
                e.message

            FROM sandbox.quarantined_installations AS q

            INNER JOIN sandbox.validation_errors AS e
                ON q.quarantine_id = e.quarantine_id

            WHERE q.installation_id = 'DQTEST010'

            ORDER BY e.rule_id
        """).show()


        print("\nPipeline load history:")

        conn.sql("""
            SELECT
                load_id,
                status,
                inserted_at
            FROM sandbox._dlt_loads
            ORDER BY inserted_at
        """).show()


# ==================================================
# SECTION 10: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting persistent quarantine experiment.")

    if database_path.exists():

        raise RuntimeError(
            "Experiment database already exists. "
            "Inspect existing results before rerunning."
        )

    batch_metadata = create_batch_metadata()

    print("\nBatch metadata:")

    print(json.dumps(
        batch_metadata,
        indent=4
    ))

    datasets = prepare_datasets(
        installations,
        batch_metadata
    )

    print("\nPrepared datasets:")

    for table_name, records in datasets.items():

        print(
            f"{table_name}: {len(records)} records"
        )

    run_pipeline(datasets)

    validate_destination(datasets)

    display_destination()

    print("\nExperiment 5D.2 completed successfully.")
