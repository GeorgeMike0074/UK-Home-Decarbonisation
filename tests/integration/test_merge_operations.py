
import duckdb

from copy import deepcopy


# ==================================================
# SECTION 1: Reusable database helpers
# ==================================================

def load_records(pipeline, resource, records):
    """Execute a load and verify that no jobs failed."""

    load_info = pipeline.run(
        resource(records)
    )

    load_info.raise_on_failed_jobs()

    return load_info


def read_installations(database_path):
    """Retrieve the current business state."""

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        return conn.execute("""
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


def read_lineage(database_path):
    """Retrieve the current load ID for each installation."""

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        rows = conn.execute("""
            SELECT
                installation_id,
                _dlt_load_id
            FROM sandbox.installations
        """).fetchall()

    return dict(rows)


def count_completed_loads(database_path):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        return conn.execute("""
            SELECT COUNT(*)
            FROM sandbox._dlt_loads
            WHERE status = 0
        """).fetchall()[0][0]


def verify_unique_installations(database_path):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        total, unique_ids, missing_ids = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT installation_id),
                COUNT(*) FILTER (
                    WHERE installation_id IS NULL
                )
            FROM sandbox.installations
        """).fetchall()[0]

    assert total == unique_ids

    assert missing_ids == 0


# ==================================================
# SECTION 2: Idempotency
# ==================================================

def test_repeated_load_is_idempotent(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    records = [deepcopy(valid_installation)]

    load_records(
        pipeline,
        installation_resource,
        records,
    )

    before = read_installations(database_path)

    load_records(
        pipeline,
        installation_resource,
        records,
    )

    after = read_installations(database_path)

    # Business state must remain unchanged.

    assert before == after

    assert len(after) == 1

    verify_unique_installations(database_path)

    # Technical load history should contain two loads.

    assert count_completed_loads(database_path) == 2


# ==================================================
# SECTION 3: Update existing record
# ==================================================

def test_existing_installation_is_updated(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    original = deepcopy(valid_installation)

    original["status"] = "Scheduled"

    load_records(
        pipeline,
        installation_resource,
        [original],
    )

    before_lineage = read_lineage(database_path)

    updated = deepcopy(original)

    updated["status"] = "Completed"

    updated["installation_cost"] = 9500

    load_records(
        pipeline,
        installation_resource,
        [updated],
    )

    after = read_installations(database_path)

    assert after == [
        (
            original["installation_id"],
            original["location"],
            "Completed",
            9500,
            original["equipment"]["type"],
            original["equipment"]["capacity_kw"],
        )
    ]

    after_lineage = read_lineage(database_path)

    installation_id = original["installation_id"]

    assert (
        before_lineage[installation_id]
        != after_lineage[installation_id]
    )

    verify_unique_installations(database_path)

    assert count_completed_loads(database_path) == 2


# ==================================================
# SECTION 4: Insert new record
# ==================================================

def test_new_installation_is_inserted(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    original = deepcopy(valid_installation)

    original["installation_id"] = "TEST001"

    load_records(
        pipeline,
        installation_resource,
        [original],
    )

    before = read_installations(database_path)

    new_record = deepcopy(valid_installation)

    new_record.update({
        "installation_id": "TEST002",
        "location": "Manchester",
        "installation_cost": 7200,
        "status": "Scheduled",
    })

    load_records(
        pipeline,
        installation_resource,
        [new_record],
    )

    after = read_installations(database_path)

    assert len(before) == 1

    assert len(after) == 2

    assert before[0] in after

    assert {row[0] for row in after} == {
        "TEST001",
        "TEST002",
    }

    verify_unique_installations(database_path)

    assert count_completed_loads(database_path) == 2


# ==================================================
# SECTION 5: Mixed insert and update
# ==================================================

def test_mixed_batch_upsert(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    first = deepcopy(valid_installation)

    first.update({
        "installation_id": "TEST001",
        "installation_cost": 8500,
        "status": "Scheduled",
    })

    second = deepcopy(valid_installation)

    second.update({
        "installation_id": "TEST002",
        "location": "Manchester",
        "installation_cost": 7200,
        "status": "Scheduled",
    })

    load_records(
        pipeline,
        installation_resource,
        [first, second],
    )

    updated = deepcopy(first)

    updated.update({
        "status": "Completed",
        "installation_cost": 9000,
    })

    new_record = deepcopy(valid_installation)

    new_record.update({
        "installation_id": "TEST003",
        "location": "Birmingham",
        "installation_cost": 9100,
        "status": "Completed",
    })

    load_records(
        pipeline,
        installation_resource,
        [updated, new_record],
    )

    after = read_installations(database_path)

    assert len(after) == 3

    assert {row[0] for row in after} == {
        "TEST001",
        "TEST002",
        "TEST003",
    }

    costs = {
        row[0]: row[3]
        for row in after
    }

    assert costs == {
        "TEST001": 9000,
        "TEST002": 7200,
        "TEST003": 9100,
    }

    # Verify business metrics directly in DuckDB.

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        total, completed, total_cost = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE status = 'Completed'
                ),
                SUM(installation_cost)
            FROM sandbox.installations
        """).fetchall()[0]

    assert total == 3

    assert completed == 2

    assert total_cost == 25300

    verify_unique_installations(database_path)

    assert count_completed_loads(database_path) == 2


# ==================================================
# SECTION 6: Preserve unaffected records and lineage
# ==================================================

def test_partial_batch_preserves_unaffected_records(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    baseline = []

    for number, cost in enumerate(
        [8500, 7200, 9100],
        start=1,
    ):

        record = deepcopy(valid_installation)

        record.update({
            "installation_id": f"TEST{number:03d}",
            "installation_cost": cost,
            "status": "Scheduled",
        })

        baseline.append(record)

    load_records(
        pipeline,
        installation_resource,
        baseline,
    )

    before = {
        row[0]: row
        for row in read_installations(database_path)
    }

    before_lineage = read_lineage(database_path)

    updated = deepcopy(baseline[1])

    updated["status"] = "Completed"

    load_records(
        pipeline,
        installation_resource,
        [updated],
    )

    after = {
        row[0]: row
        for row in read_installations(database_path)
    }

    after_lineage = read_lineage(database_path)

    assert len(after) == 3

    # Unaffected business records must be preserved.

    assert before["TEST001"] == after["TEST001"]

    assert before["TEST003"] == after["TEST003"]

    # Unaffected records retain their original lineage.

    assert (
        before_lineage["TEST001"]
        == after_lineage["TEST001"]
    )

    assert (
        before_lineage["TEST003"]
        == after_lineage["TEST003"]
    )

    # Updated record receives the new load ID.

    assert (
        before_lineage["TEST002"]
        != after_lineage["TEST002"]
    )

    assert after["TEST002"][2] == "Completed"

    assert after["TEST002"][3] == 7200

    verify_unique_installations(database_path)

    assert count_completed_loads(database_path) == 2
