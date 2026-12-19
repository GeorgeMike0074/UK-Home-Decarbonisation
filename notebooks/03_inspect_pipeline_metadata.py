
import duckdb
from pathlib import Path


# SECTION 1: Locate the database

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root / "data" / "bronze" / "greengrid.duckdb"
)


# SECTION 2: Connect to DuckDB

conn = duckdb.connect(
    database=str(database_path),
    read_only=True
)

print("Database connection established.")


# SECTION 3: Inspect pipeline load history

print("\nPipeline load history:")

conn.sql("""
    SELECT *
    FROM bronze._dlt_loads
""").show()


# SECTION 4: Inspect schema version history

print("\nSchema version history:")

conn.sql("""
    SELECT
        version,
        engine_version,
        inserted_at,
        schema_name,
        version_hash
    FROM bronze._dlt_version
    ORDER BY inserted_at DESC
""").show()


# SECTION 5: Inspect pipeline state

print("\nPipeline state structure:")

conn.sql("""
    DESCRIBE bronze._dlt_pipeline_state
""").show()


print("\nPipeline state history:")

conn.sql("""
    SELECT
        version,
        engine_version,
        pipeline_name,
        created_at
    FROM bronze._dlt_pipeline_state
    ORDER BY created_at DESC
""").show()


# SECTION 6: Inspect record-level data lineage

print("\nInstallation data lineage:")

conn.sql("""
    SELECT
        i.installation_id,
        i.location,
        i.status,
        i._dlt_load_id,
        l.inserted_at AS loaded_at
    FROM bronze.installations AS i
    LEFT JOIN bronze._dlt_loads AS l
        ON i._dlt_load_id = l.load_id
    ORDER BY i.installation_id
""").show()


# SECTION 7: Load reconciliation

print("\nLoad reconciliation:")

conn.sql("""
    SELECT
        _dlt_load_id AS load_id,
        COUNT(*) AS current_record_count
    FROM bronze.installations
    GROUP BY _dlt_load_id
    ORDER BY _dlt_load_id
""").show()


# SECTION 8: Close database connection

conn.close()

print("\nMetadata inspection completed successfully.")
