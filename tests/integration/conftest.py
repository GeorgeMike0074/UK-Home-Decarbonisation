
import dlt
import pytest


# ==================================================
# SECTION 1: Isolated pipeline infrastructure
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
# SECTION 2: Reusable installation resource
# ==================================================

@pytest.fixture
def installation_resource():

    @dlt.resource(
        name="installations",
        primary_key="installation_id",
        write_disposition="merge",
    )
    def resource(records):

        yield from records

    return resource
