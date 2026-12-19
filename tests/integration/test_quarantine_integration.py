
# ============================================================
# PROJECT: GreenGrid Energy
# UK Home Decarbonisation and Heat Pump Deployment
# Intelligence Platform
#
# EXPERIMENT 6F.5.3:
# Persistent Quarantine Integration Testing
#
# FILE: tests/integration/test_quarantine_integration.py
# ============================================================


# ============================================================
# SECTION 1: Imports
# ============================================================

import json
import dlt
import duckdb
import pytest

from copy import deepcopy

from green_grid.validation.quarantine import (
    prepare_datasets,
)


# ============================================================
# SECTION 2: Persistent data quality resources
# ============================================================

@dlt.resource(
    name="raw_installations",
    write_disposition="append",
)
def raw_installation_resource(records):

    yield from records


@dlt.resource(
    name="quarantined_installations",
    write_disposition="append",
)
def quarantine_resource(records):

    yield from records


@dlt.resource(
    name="validation_errors",
    write_disposition="append",
)
def validation_error_resource(records):

    yield from records


@dlt.resource(
    name="batch_audit",
    write_disposition="append",
)
def batch_audit_resource(records):

    yield from records


# ============================================================
# SECTION 3: Complete quality ingestion fixture
# ============================================================

@pytest.fixture
def loaded_quarantine(
    isolated_pipeline,
    installation_resource,
    quality_records,
    batch_metadata,
):

    pipeline, database_path = isolated_pipeline

    # Preserve copies of the original source data
    # and batch metadata.

    original_records = deepcopy(quality_records)

    original_metadata = deepcopy(batch_metadata)

    # Prepare all five datasets using the reusable
    # quarantine module.

    prepared = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    # Verify the prepared datasets before ingestion.

    assert len(prepared["raw_installations"]) == 13

    assert len(prepared["installations"]) == 3

    assert len(
        prepared["quarantined_installations"]
    ) == 10

    assert len(prepared["validation_errors"]) == 13

    assert len(prepared["batch_audit"]) == 1

    # Load all five datasets into DuckDB.

    load_info = pipeline.run(
        [
            raw_installation_resource(
                prepared["raw_installations"]
            ),
            installation_resource(
                prepared["installations"]
            ),
            quarantine_resource(
                prepared["quarantined_installations"]
            ),
            validation_error_resource(
                prepared["validation_errors"]
            ),
            batch_audit_resource(
                prepared["batch_audit"]
            ),
        ],
        schema_contract={
            "tables": "evolve",
            "columns": "evolve",
            "data_type": "freeze",
        },
    )

    # Raise an exception if any load jobs failed.

    load_info.raise_on_failed_jobs()

    # Confirm that the destination database exists.

    assert database_path.exists()

    # Confirm that the source records and metadata
    # were not mutated during processing.

    assert quality_records == original_records

    assert batch_metadata == original_metadata

    return {
        "database_path": database_path,
        "prepared": prepared,
        "source_records": quality_records,
        "metadata": batch_metadata,
    }


# ============================================================
# SECTION 4: Reusable database query helper
# ============================================================

def query_database(
    database_path,
    sql,
    parameters=None,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        if parameters is None:

            return conn.execute(sql).fetchall()

        return conn.execute(
            sql,
            parameters,
        ).fetchall()


# ============================================================
# TEST 1: Destination tables and record counts
# ============================================================

def test_quality_destination_tables(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    expected_counts = {
        "raw_installations": 13,
        "installations": 3,
        "quarantined_installations": 10,
        "validation_errors": 13,
        "batch_audit": 1,
    }

    # Retrieve all tables in the sandbox schema.

    tables = query_database(
        database_path,
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'sandbox'
        """,
    )

    actual_tables = {
        row[0] for row in tables
    }

    # Verify that all expected tables exist.

    assert set(expected_counts).issubset(
        actual_tables
    )

    # Verify the record count of every table.

    for table_name, expected_count in (
        expected_counts.items()
    ):

        result = query_database(
            database_path,
            f"""
            SELECT COUNT(*)
            FROM sandbox.{table_name}
            """,
        )

        assert result[0][0] == expected_count, (
            f"{table_name}: expected {expected_count}, "
            f"received {result[0][0]}"
        )


# ============================================================
# TEST 2: Raw source preservation
# ============================================================

def test_raw_source_is_fully_preserved(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    source_records = loaded_quarantine["source_records"]

    batch_id = loaded_quarantine["metadata"]["batch_id"]

    rows = query_database(
        database_path,
        """
        SELECT
            source_record_id,
            source_row_number,
            installation_id,
            original_payload,
            validation_status
        FROM sandbox.raw_installations
        ORDER BY source_row_number
        """,
    )

    # All 13 source records must be preserved.

    assert len(rows) == 13

    # Every source record must have a unique identity.

    assert len({
        row[0] for row in rows
    }) == 13

    # Verify that every original payload is preserved.

    for row in rows:

        source_id = row[0]

        row_number = row[1]

        installation_id = row[2]

        payload = json.loads(row[3])

        assert source_id == (
            f"{batch_id}:{row_number}"
        )

        assert payload == (
            source_records[row_number - 1]
        )

        assert installation_id == (
            payload.get("installation_id")
        )

    # Verify accepted and rejected classifications.

    statuses = [
        row[4] for row in rows
    ]

    assert statuses.count("ACCEPTED") == 3

    assert statuses.count("REJECTED") == 10


# ============================================================
# TEST 3: Accepted installation integrity
# ============================================================

def test_only_valid_installations_are_persisted(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    rows = query_database(
        database_path,
        """
        SELECT
            installation_id,
            installation_cost,
            status,
            equipment__type,
            equipment__capacity_kw
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    # Verify that only the three valid installations
    # have entered the accepted destination table.

    assert rows == [
        (
            "DQTEST001",
            8500,
            "Completed",
            "Air Source Heat Pump",
            8,
        ),
        (
            "DQTEST002",
            7200,
            "Scheduled",
            "Air Source Heat Pump",
            8,
        ),
        (
            "DQTEST012",
            9100,
            "Scheduled",
            "Ground Source Heat Pump",
            12,
        ),
    ]

    # Verify business and data integrity metrics.

    metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            SUM(installation_cost),
            COUNT(*) FILTER (
                WHERE installation_cost IS NULL
                   OR installation_cost <= 0
            )
        FROM sandbox.installations
        """,
    )[0]

    assert metrics == (
        3,       # Total installations
        3,       # Unique installation IDs
        24800,   # Total accepted installation costs
        0,       # Invalid installation costs
    )


# ============================================================
# TEST 4: Quarantine record integrity
# ============================================================

def test_quarantine_preserves_rejected_records(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    source_records = loaded_quarantine["source_records"]

    rows = query_database(
        database_path,
        """
        SELECT
            quarantine_id,
            source_record_id,
            source_row_number,
            installation_id,
            error_count,
            original_payload,
            resolution_status
        FROM sandbox.quarantined_installations
        ORDER BY source_row_number
        """,
    )

    # Verify the number of rejected records.

    assert len(rows) == 10

    # Every quarantine record must have a unique ID.

    assert len({
        row[0] for row in rows
    }) == 10

    # Verify quarantine identity, original payload,
    # error counts and resolution status.

    for row in rows:

        assert row[0] == f"Q:{row[1]}"

        assert row[4] >= 1

        assert json.loads(row[5]) == (
            source_records[row[2] - 1]
        )

        assert row[6] == "Pending"

    # Verify that both duplicate business records
    # remain independently identifiable.

    duplicates = [
        row for row in rows
        if row[3] == "DQTEST011"
    ]

    assert len(duplicates) == 2

    assert duplicates[0][0] != duplicates[1][0]

    assert {
        json.loads(row[5])["location"]
        for row in duplicates
    } == {
        "Bristol",
        "Leeds",
    }

    # Verify that a record with a missing business ID
    # has also been preserved.

    missing_ids = [
        row for row in rows
        if row[3] is None
    ]

    assert len(missing_ids) == 1


# ============================================================
# TEST 5: Validation error distribution
# ============================================================

def test_validation_error_distribution(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    # Aggregate the number of violations per rule.

    rows = query_database(
        database_path,
        """
        SELECT
            rule_id,
            COUNT(*) AS violation_count
        FROM sandbox.validation_errors
        GROUP BY rule_id
        ORDER BY rule_id
        """,
    )

    assert dict(rows) == {
        "DQ001": 1,
        "DQ002": 2,
        "DQ003": 2,
        "DQ004": 1,
        "DQ005": 2,
        "DQ006": 1,
        "DQ007": 2,
        "DQ008": 2,
    }

    # Every validation error must have a unique ID.

    counts = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT error_id)
        FROM sandbox.validation_errors
        """,
    )[0]

    assert counts == (13, 13)

    # Verify that one rejected installation contains
    # four separate business rule violations.

    multiple_errors = query_database(
        database_path,
        """
        SELECT e.rule_id
        FROM sandbox.validation_errors AS e
        INNER JOIN
            sandbox.quarantined_installations AS q
            ON e.quarantine_id = q.quarantine_id
        WHERE q.installation_id = 'DQTEST010'
        ORDER BY e.rule_id
        """,
    )

    assert len(multiple_errors) == 4

    assert {
        row[0] for row in multiple_errors
    } == {
        "DQ002",
        "DQ003",
        "DQ005",
        "DQ007",
    }


# ============================================================
# TEST 6: Referential integrity
# ============================================================

def test_quality_referential_integrity(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    # --------------------------------------------------------
    # Check 1: Every validation error must reference
    # an existing quarantine record.
    # --------------------------------------------------------

    orphan_errors = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox.validation_errors AS e
        LEFT JOIN
            sandbox.quarantined_installations AS q
            ON e.quarantine_id = q.quarantine_id
           AND e.source_record_id = q.source_record_id
           AND e.batch_id = q.batch_id
        WHERE q.quarantine_id IS NULL
        """,
    )[0][0]

    assert orphan_errors == 0

    # --------------------------------------------------------
    # Check 2: Every quarantine record must reference
    # an existing rejected raw source record.
    # --------------------------------------------------------

    orphan_quarantine = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox.quarantined_installations AS q
        LEFT JOIN sandbox.raw_installations AS r
            ON q.source_record_id = r.source_record_id
           AND q.batch_id = r.batch_id
           AND r.validation_status = 'REJECTED'
        WHERE r.source_record_id IS NULL
        """,
    )[0][0]

    assert orphan_quarantine == 0

    # --------------------------------------------------------
    # Check 3: Every accepted installation must reference
    # an existing accepted raw source record.
    # --------------------------------------------------------

    orphan_accepted = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox.installations AS i
        LEFT JOIN sandbox.raw_installations AS r
            ON i.source_record_id = r.source_record_id
           AND i.batch_id = r.batch_id
           AND r.validation_status = 'ACCEPTED'
        WHERE r.source_record_id IS NULL
        """,
    )[0][0]

    assert orphan_accepted == 0

    # --------------------------------------------------------
    # Check 4: Every quarantine error_count must match
    # the actual number of persisted validation errors.
    # --------------------------------------------------------

    error_count_mismatches = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM (
            SELECT
                q.quarantine_id,
                q.error_count,
                COUNT(e.error_id) AS actual_errors
            FROM
                sandbox.quarantined_installations AS q
            LEFT JOIN sandbox.validation_errors AS e
                ON q.quarantine_id = e.quarantine_id
            GROUP BY
                q.quarantine_id,
                q.error_count
            HAVING
                q.error_count <> COUNT(e.error_id)
        ) AS mismatches
        """,
    )[0][0]

    assert error_count_mismatches == 0


# ============================================================
# TEST 7: Batch audit and source reconciliation
# ============================================================

def test_batch_audit_matches_destination(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    batch_id = loaded_quarantine["metadata"]["batch_id"]

    # --------------------------------------------------------
    # Retrieve the persisted batch audit metrics.
    # --------------------------------------------------------

    audit = query_database(
        database_path,
        """
        SELECT
            source_count,
            accepted_count,
            rejected_count,
            violation_count,
            acceptance_rate,
            rejection_rate,
            reconciliation_status,
            rule_violation_summary
        FROM sandbox.batch_audit
        WHERE batch_id = ?
        """,
        [batch_id],
    )[0]

    # --------------------------------------------------------
    # Independently calculate the actual destination counts.
    # --------------------------------------------------------

    actual_counts = query_database(
        database_path,
        """
        SELECT
            (
                SELECT COUNT(*)
                FROM sandbox.raw_installations
                WHERE batch_id = ?
            ),
            (
                SELECT COUNT(*)
                FROM sandbox.installations
                WHERE batch_id = ?
            ),
            (
                SELECT COUNT(*)
                FROM sandbox.quarantined_installations
                WHERE batch_id = ?
            ),
            (
                SELECT COUNT(*)
                FROM sandbox.validation_errors
                WHERE batch_id = ?
            )
        """,
        [batch_id] * 4,
    )[0]

    assert actual_counts == (
        13,
        3,
        10,
        13,
    )

    # Compare the stored audit metrics with the actual
    # database record counts.

    assert audit[:4] == actual_counts

    source, accepted, rejected, violations = (
        actual_counts
    )

    # --------------------------------------------------------
    # Aggregate record reconciliation.
    # --------------------------------------------------------

    assert source == accepted + rejected

    # --------------------------------------------------------
    # Verify acceptance and rejection rates.
    # --------------------------------------------------------

    assert audit[4] == pytest.approx(
        accepted / source * 100
    )

    assert audit[5] == pytest.approx(
        rejected / source * 100
    )

    assert audit[4] + audit[5] == pytest.approx(
        100
    )

    assert audit[6] == "Passed"

    # --------------------------------------------------------
    # Verify the stored rule violation summary.
    # --------------------------------------------------------

    actual_rules = query_database(
        database_path,
        """
        SELECT
            rule_id,
            COUNT(*)
        FROM sandbox.validation_errors
        WHERE batch_id = ?
        GROUP BY rule_id
        """,
        [batch_id],
    )

    assert json.loads(audit[7]) == dict(
        actual_rules
    )

    assert sum(
        dict(actual_rules).values()
    ) == violations

    # --------------------------------------------------------
    # Record-level reconciliation.
    #
    # Every raw source record must have exactly one
    # accepted or quarantined destination outcome.
    # --------------------------------------------------------

    mismatches = query_database(
        database_path,
        """
        WITH outcomes AS (

            SELECT
                source_record_id,
                batch_id,
                'ACCEPTED' AS outcome
            FROM sandbox.installations

            UNION ALL

            SELECT
                source_record_id,
                batch_id,
                'REJECTED' AS outcome
            FROM sandbox.quarantined_installations
        )

        SELECT COUNT(*)
        FROM (
            SELECT
                r.source_record_id,
                r.validation_status
            FROM sandbox.raw_installations AS r
            LEFT JOIN outcomes AS o
                ON r.source_record_id =
                   o.source_record_id
               AND r.batch_id = o.batch_id
            WHERE r.batch_id = ?
            GROUP BY
                r.source_record_id,
                r.validation_status
            HAVING
                COUNT(o.source_record_id) <> 1
                OR COUNT(*) FILTER (
                    WHERE o.outcome =
                          r.validation_status
                ) <> 1
        ) AS unmatched
        """,
        [batch_id],
    )[0][0]

    assert mismatches == 0


# ============================================================
# TEST 8: Metadata and ingestion lineage
# ============================================================

def test_quality_pipeline_lineage(
    loaded_quarantine,
):

    database_path = loaded_quarantine["database_path"]

    # Retrieve all completed dlt loads.

    completed_loads = query_database(
        database_path,
        """
        SELECT load_id
        FROM sandbox._dlt_loads
        WHERE status = 0
        """,
    )

    # This isolated pipeline should contain one
    # completed load.

    assert len(completed_loads) == 1

    load_id = completed_loads[0][0]

    business_tables = [
        "raw_installations",
        "installations",
        "quarantined_installations",
        "validation_errors",
        "batch_audit",
    ]

    # Verify that every destination table references
    # the same completed ingestion load.

    for table_name in business_tables:

        lineage = query_database(
            database_path,
            f"""
            SELECT DISTINCT _dlt_load_id
            FROM sandbox.{table_name}
            """,
        )

        assert lineage == [(load_id,)], (
            f"Unexpected ingestion lineage "
            f"in {table_name}"
        )

    # Verify that dlt schema version metadata exists.

    schema_versions = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox._dlt_version
        """,
    )[0][0]

    assert schema_versions >= 1


# ============================================================
# END OF PERSISTENT QUARANTINE INTEGRATION TESTS
# ============================================================
