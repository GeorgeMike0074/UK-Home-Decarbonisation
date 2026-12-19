
import json
import dlt
import duckdb
import pytest

from copy import deepcopy

from green_grid.validation.safe_merge import (
    prepare_safe_updates,
)

from green_grid.validation.installation_rules import (
    validate_batch,
)


# ==================================================
# SECTION 1: Synthetic installation factory
# ==================================================

def make_record(
    installation_id,
    location,
    status,
    cost,
):
    return {
        "installation_id": installation_id,
        "location": location,
        "status": status,
        "installation_cost": cost,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8,
        },
    }


# ==================================================
# SECTION 2: Safe merge scenario
# ==================================================

@pytest.fixture
def safe_merge_scenario():

    baseline = [
        make_record(
            "SAFE001", "London", "Scheduled", 7200
        ),
        make_record(
            "SAFE002", "Manchester", "Scheduled", 8500
        ),
        make_record(
            "SAFE003", "Birmingham", "Scheduled", 9100
        ),
        make_record(
            "SAFE004", "Leeds", "Scheduled", 7800
        ),
    ]

    incoming = [
        make_record(
            "SAFE001", "London", "Completed", "Unknown"
        ),
        make_record(
            "SAFE002", "Manchester", "Completed", -500
        ),
        make_record(
            "SAFE003", "Birmingham", "Completed", 9500
        ),
        make_record(
            "SAFE004", "Leeds", "Finished", 8000
        ),
        make_record(
            "SAFE005", "Bristol", "Scheduled", 8200
        ),
        make_record(
            "SAFE006", "Nottingham", "Scheduled", "Unknown"
        ),
    ]

    return baseline, incoming


# ==================================================
# SECTION 3: Supporting dlt resources
# ==================================================

@dlt.resource(
    name="raw_updates",
    primary_key="source_record_id",
    write_disposition="merge",
)
def raw_update_resource(records):

    yield from records


@dlt.resource(
    name="merge_audit",
    primary_key="source_record_id",
    write_disposition="merge",
)
def audit_resource(records):

    yield from records


@dlt.resource(
    name="quarantined_updates",
    primary_key="source_record_id",
    write_disposition="merge",
)
def quarantine_resource(records):

    yield from records



# ==================================================
# SECTION 4: Read existing destination records
# ==================================================

def read_existing_records(database_path):

    with duckdb.connect(
        str(database_path),
        read_only=True,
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
                "capacity_kw": row[5],
            },
        }
        for row in rows
    }


# ==================================================
# SECTION 5: Complete safe merge integration fixture
# ==================================================

@pytest.fixture
def loaded_safe_merge(
    isolated_pipeline,
    installation_resource,
    safe_merge_scenario,
):

    pipeline, database_path = isolated_pipeline

    baseline, incoming = safe_merge_scenario

    original_incoming = deepcopy(incoming)

    # Validate the baseline before loading.

    valid, quarantined = validate_batch(baseline)

    assert len(valid) == 4

    assert quarantined == []

    # Establish the destination baseline.

    baseline_load = pipeline.run(
        installation_resource(valid)
    )

    baseline_load.raise_on_failed_jobs()

    # Retrieve actual persisted destination data.

    existing_records = read_existing_records(
        database_path
    )

    assert len(existing_records) == 4

    # Execute the real safe merge engine.

    prepared = prepare_safe_updates(
        incoming,
        existing_records,
    )

    assert len(prepared["accepted_updates"]) == 4

    assert len(prepared["raw_updates"]) == 6

    assert len(prepared["audit_records"]) == 6

    assert len(prepared["quarantined_updates"]) == 4

    # Persist all four prepared datasets.

    update_load = pipeline.run(
        [
            installation_resource(
                prepared["accepted_updates"]
            ),
            raw_update_resource(
                prepared["raw_updates"]
            ),
            audit_resource(
                prepared["audit_records"]
            ),
            quarantine_resource(
                prepared["quarantined_updates"]
            ),
        ],
        schema_contract={
            "tables": "evolve",
            "columns": "evolve",
            "data_type": "freeze",
        },
    )

    update_load.raise_on_failed_jobs()

    # Ensure the original source data was not mutated.

    assert incoming == original_incoming

    return {
        "database_path": database_path,
        "before": existing_records,
        "prepared": prepared,
        "incoming": incoming,
    }


# ==================================================
# TEST 1: Financial data preservation
# ==================================================

def test_safe_merge_preserves_existing_costs(
    loaded_safe_merge,
):

    database_path = loaded_safe_merge["database_path"]

    before = loaded_safe_merge["before"]

    after = read_existing_records(database_path)

    # Previously valid costs must survive invalid updates.

    assert after["SAFE001"]["installation_cost"] == 7200

    assert after["SAFE002"]["installation_cost"] == 8500

    assert (
        before["SAFE001"]["installation_cost"]
        == after["SAFE001"]["installation_cost"]
    )

    assert (
        before["SAFE002"]["installation_cost"]
        == after["SAFE002"]["installation_cost"]
    )

    # Legitimate status changes must still be accepted.

    assert after["SAFE001"]["status"] == "Completed"

    assert after["SAFE002"]["status"] == "Completed"

    # Verify the total protected recorded costs.

    protected_cost = (
        after["SAFE001"]["installation_cost"]
        + after["SAFE002"]["installation_cost"]
    )

    assert protected_cost == 15700



# ==================================================
# TEST 2: Accepted and rejected records
# ==================================================

def test_safe_merge_applies_correct_decisions(
    loaded_safe_merge,
):

    database_path = loaded_safe_merge["database_path"]

    before = loaded_safe_merge["before"]

    after = read_existing_records(database_path)

    # Valid update.

    assert after["SAFE003"]["installation_cost"] == 9500

    assert after["SAFE003"]["status"] == "Completed"

    # Invalid update must leave the existing record intact.

    assert after["SAFE004"] == before["SAFE004"]

    # Valid insertion.

    assert after["SAFE005"]["installation_cost"] == 8200

    assert after["SAFE005"]["status"] == "Scheduled"

    # Invalid new installation must not be inserted.

    assert "SAFE006" not in after

    assert set(after) == {
        "SAFE001",
        "SAFE002",
        "SAFE003",
        "SAFE004",
        "SAFE005",
    }



# ==================================================
# TEST 3: Persistent audit decisions
# ==================================================

def test_safe_merge_audit_is_persisted(
    loaded_safe_merge,
):

    database_path = loaded_safe_merge["database_path"]

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        rows = conn.execute("""
            SELECT
                installation_id,
                decision,
                previous_cost,
                incoming_cost,
                final_cost,
                preserved_fields
            FROM sandbox.merge_audit
            ORDER BY installation_id
        """).fetchall()

    assert len(rows) == 6

    decisions = {
        row[0]: row[1]
        for row in rows
    }

    assert decisions == {
        "SAFE001": "PARTIAL_UPDATE",
        "SAFE002": "PARTIAL_UPDATE",
        "SAFE003": "UPDATE_ACCEPTED",
        "SAFE004": "REJECTED",
        "SAFE005": "INSERT_ACCEPTED",
        "SAFE006": "REJECTED",
    }

    audit = {
        row[0]: row
        for row in rows
    }

    # SAFE001: invalid text cost.

    assert audit["SAFE001"][2] == 7200

    assert json.loads(
        audit["SAFE001"][3]
    ) == "Unknown"

    assert audit["SAFE001"][4] == 7200

    assert json.loads(
        audit["SAFE001"][5]
    ) == ["installation_cost"]

    # SAFE002: invalid negative cost.

    assert audit["SAFE002"][2] == 8500

    assert json.loads(
        audit["SAFE002"][3]
    ) == -500

    assert audit["SAFE002"][4] == 8500

    # Rejected update retains previous cost.

    assert audit["SAFE004"][4] == 7800

    # Rejected new record has no effective final cost.

    assert audit["SAFE006"][4] is None



# ==================================================
# TEST 4: Quarantine and raw source preservation
# ==================================================

def test_safe_merge_quarantine_is_persisted(
    loaded_safe_merge,
):

    database_path = loaded_safe_merge["database_path"]

    incoming = loaded_safe_merge["incoming"]

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        quarantine = conn.execute("""
            SELECT
                installation_id,
                decision,
                validation_errors,
                original_payload,
                resolution_status
            FROM sandbox.quarantined_updates
            ORDER BY installation_id
        """).fetchall()

        raw_records = conn.execute("""
            SELECT
                source_row_number,
                original_payload
            FROM sandbox.raw_updates
            ORDER BY source_row_number
        """).fetchall()

    assert len(quarantine) == 4

    assert len(raw_records) == 6

    expected_rules = {
        "SAFE001": "DQ004",
        "SAFE002": "DQ005",
        "SAFE004": "DQ003",
        "SAFE006": "DQ004",
    }

    assert {
        row[0] for row in quarantine
    } == set(expected_rules)

    incoming_by_id = {
        record["installation_id"]: record
        for record in incoming
    }

    for row in quarantine:

        installation_id = row[0]

        errors = json.loads(row[2])

        assert {
            error["rule_id"]
            for error in errors
        } == {
            expected_rules[installation_id]
        }

        assert json.loads(row[3]) == (
            incoming_by_id[installation_id]
        )

        assert row[4] == "Pending"

    # Verify every raw source record is preserved.

    for source_row_number, payload in raw_records:

        assert json.loads(payload) == (
            incoming[source_row_number - 1]
        )



# ==================================================
# TEST 5: Reconciliation and business metrics
# ==================================================

def test_safe_merge_database_reconciliation(
    loaded_safe_merge,
):

    database_path = loaded_safe_merge["database_path"]

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        metrics = conn.execute("""
            SELECT
                COUNT(*) AS total_records,
                COUNT(DISTINCT installation_id),
                COUNT(*) FILTER (
                    WHERE installation_cost IS NULL
                ),
                COUNT(*) FILTER (
                    WHERE installation_cost <= 0
                ),
                COUNT(*) FILTER (
                    WHERE status = 'Completed'
                ),
                SUM(installation_cost),
                AVG(installation_cost)
            FROM sandbox.installations
        """).fetchall()[0]

        assert metrics == (
            5,       # Total records
            5,       # Unique installation IDs
            0,       # Missing costs
            0,       # Non-positive costs
            3,       # Completed installations
            41200,   # Total recorded costs
            8240.0,  # Average recorded cost
        )

        # Verify source-to-audit reconciliation.

        mismatches = conn.execute("""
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
            ) AS unmatched
        """).fetchall()[0][0]

        assert mismatches == 0

        # Verify there are no orphan audit records.

        orphan_audits = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox.merge_audit AS a
            LEFT JOIN sandbox.raw_updates AS r
                ON a.source_record_id =
                   r.source_record_id
            WHERE r.source_record_id IS NULL
        """).fetchall()[0][0]

        assert orphan_audits == 0

        # Verify that no cost variant columns exist.

        variant_columns = conn.execute("""
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_schema = 'sandbox'
              AND table_name = 'installations'
              AND starts_with(
                  column_name,
                  'installation_cost__v_'
              )
        """).fetchall()[0][0]

        assert variant_columns == 0

        # Verify successful baseline and update loads.

        completed_loads = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox._dlt_loads
            WHERE status = 0
        """).fetchall()[0][0]

        assert completed_loads == 2
