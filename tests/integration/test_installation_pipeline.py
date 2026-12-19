
import dlt
import duckdb
import pytest

from copy import deepcopy
from uuid import uuid4

from green_grid.validation.installation_rules import (
    validate_batch,
)


# ==================================================
# SECTION 1: Isolated pipeline fixture
# ==================================================

@pytest.fixture
def isolated_pipeline(tmp_path):
    """Create an isolated dlt pipeline and DuckDB database."""

    database_path = tmp_path / "test.duckdb"

    pipelines_dir = tmp_path / "p"

    pipeline = dlt.pipeline(
        pipeline_name="test",

        pipelines_dir=str(pipelines_dir),

        destination=dlt.destinations.duckdb(
            credentials=str(database_path)
        ),

        dataset_name="sandbox",
    )

    return pipeline, database_path


# ==================================================
# SECTION 2: Installation resource
# ==================================================

@dlt.resource(
    name="installations",
    primary_key="installation_id",
    write_disposition="merge",
)
def installation_resource(records):

    yield from records


# ==================================================
# SECTION 3: Test actual data ingestion
# ==================================================

def test_installation_ingestion(
    isolated_pipeline,
    valid_installation,
    installation_resource,
):

    pipeline, database_path = isolated_pipeline

    records = [valid_installation]

    valid, quarantined = validate_batch(records)

    assert len(valid) == 1

    assert quarantined == []

    load_info = pipeline.run(
        installation_resource(valid)
    )

    load_info.raise_on_failed_jobs()

    assert database_path.exists()

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        result = conn.execute("""
            SELECT
                installation_id,
                location,
                status,
                installation_cost
            FROM sandbox.installations
        """).fetchall()

    assert result == [
        ("TEST001", "London", "Completed", 8500)
    ]


# ==================================================
# SECTION 4: Test nested JSON normalisation
# ==================================================

def test_equipment_normalisation(
    isolated_pipeline,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    load_info = pipeline.run(
        installation_resource(
            [valid_installation]
        )
    )

    load_info.raise_on_failed_jobs()

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        columns = conn.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'sandbox'
              AND table_name = 'installations'
        """).fetchall()

        column_names = {
            row[0] for row in columns
        }

        assert "equipment__type" in column_names

        assert "equipment__capacity_kw" in column_names

        result = conn.execute("""
            SELECT
                equipment__type,
                equipment__capacity_kw
            FROM sandbox.installations
        """).fetchall()

    assert result == [
        ("Air Source Heat Pump", 8)
    ]


# ==================================================
# SECTION 5: Test pipeline metadata and lineage
# ==================================================

def test_pipeline_metadata(
    isolated_pipeline,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    load_info = pipeline.run(
        installation_resource(
            [valid_installation]
        )
    )

    load_info.raise_on_failed_jobs()

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        completed_loads = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox._dlt_loads
            WHERE status = 0
        """).fetchall()[0][0]

        assert completed_loads == 1

        lineage = conn.execute("""
            SELECT
                i.installation_id,
                l.status
            FROM sandbox.installations AS i

            INNER JOIN sandbox._dlt_loads AS l
                ON i._dlt_load_id = l.load_id
        """).fetchall()

        assert lineage == [
            ("TEST001", 0)
        ]

        schema_versions = conn.execute("""
            SELECT COUNT(*)
            FROM sandbox._dlt_version
        """).fetchall()[0][0]

        assert schema_versions >= 1


# ==================================================
# SECTION 6: Test validation before ingestion
# ==================================================

def test_invalid_records_are_not_loaded(
    isolated_pipeline,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    valid_record = deepcopy(valid_installation)

    invalid_record = deepcopy(valid_installation)

    invalid_record["installation_id"] = "TEST002"

    invalid_record["installation_cost"] = -500

    incoming = [
        valid_record,
        invalid_record,
    ]

    valid, quarantined = validate_batch(incoming)

    assert len(valid) == 1

    assert len(quarantined) == 1

    load_info = pipeline.run(
        installation_resource(valid)
    )

    load_info.raise_on_failed_jobs()

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        result = conn.execute("""
            SELECT
                installation_id,
                installation_cost
            FROM sandbox.installations
        """).fetchall()

    assert result == [
        ("TEST001", 8500)
    ]

    assert quarantined[0][
        "validation_errors"
    ][0]["rule_id"] == "DQ005"
