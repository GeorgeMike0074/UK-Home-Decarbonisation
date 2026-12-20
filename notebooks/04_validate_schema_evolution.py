
import duckdb
from pathlib import Path


# SECTION 1: Locate the database

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root / "data" / "bronze" / "greengrid.duckdb"
)


# SECTION 2: Connect to DuckDB

with duckdb.connect(
    database=str(database_path),
    read_only=True
) as conn:

    print("Database connection established successfully.")

    """_summary_
    """
    # SECTION 3: Inspect the evolved schema

    print("\nEvolved installation table schema:")

    conn.sql("""
        DESCRIBE bronze.installations
    """).show()


    # SECTION 4: Validate the new columns

    print("\nNew equipment attributes:")

    conn.sql("""
        SELECT
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'bronze'
          AND table_name = 'installations'
          AND column_name IN (
              'equipment__manufacturer',
              'equipment__model',
              'equipment__scop',
              'equipment__refrigerant'
          )
        ORDER BY column_name
    """).show()


    # SECTION 5: Inspect all installation records

    print("\nInstallation records after schema evolution:")

    conn.sql("""
        SELECT
            installation_id,
            location,
            equipment__manufacturer,
            equipment__model,
            equipment__scop,
            equipment__refrigerant
        FROM bronze.installations
        ORDER BY installation_id
    """).show()


    # SECTION 6: Check attribute completeness

    print("\nEquipment attribute completeness:")

    conn.sql("""
        SELECT
            COUNT(*) AS total_records,

            COUNT(equipment__manufacturer)
                AS manufacturer_populated,

            COUNT(equipment__model)
                AS model_populated,

            COUNT(equipment__scop)
                AS scop_populated,

            COUNT(equipment__refrigerant)
                AS refrigerant_populated

        FROM bronze.installations
    """).show()


    # SECTION 7: Validate record preservation

    print("\nRecord preservation check:")

    conn.sql("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT installation_id)
                AS unique_installations,

            COUNT(*) - COUNT(DISTINCT installation_id)
                AS duplicate_or_null_ids

        FROM bronze.installations
    """).show()


    # SECTION 8: Inspect schema version history

    print("\nSchema version history:")

    conn.sql("""
        SELECT
            version,
            schema_name,
            version_hash,
            inserted_at
        FROM bronze._dlt_version
        ORDER BY inserted_at
    """).show()



    # SECTION 9: Validate data integrity

    print("\nData integrity validation:")

    conn.sql("""
        SELECT
            installation_id,
            location,
            equipment__manufacturer,
            equipment__model,
            equipment__scop,
            equipment__refrigerant
        FROM bronze.installations
        WHERE installation_id = 'INS006'
    """).show()


    # SECTION 10: Automated data integrity assertions

    print("\nRunning automated integrity checks:")

    result = conn.execute("""
        SELECT
            installation_id,
            equipment__manufacturer,
            equipment__model,
            equipment__scop,
            equipment__refrigerant
        FROM bronze.installations
        WHERE installation_id = 'INS006'
    """).fetchall()

    assert len(result) == 1, "INS006 is missing or duplicated"

    assert result[0][1] == "GreenTherm", "Incorrect manufacturer"

    assert result[0][2] == "GT-100", "Incorrect equipment model"

    assert result[0][3] == 4.2, "Incorrect SCOP value"

    assert result[0][4] == "R290", "Incorrect refrigerant"

    print("All automated integrity checks passed.")


    print("\nSchema evolution validation completed successfully.")


    # SECTION 11: Automated record preservation checks

    print("\nRunning record preservation checks:")

    counts = conn.execute("""
            SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT installation_id) AS unique_ids,
            COUNT(*) FILTER (
                WHERE installation_id IS NULL
            ) AS missing_ids
        FROM bronze.installations
    """).fetchall()[0]

    assert counts[0] == 6, "Unexpected total record count"

    assert counts[1] == 6, "Duplicate or missing installations"

    assert counts[2] == 0, "Missing installation IDs detected"

    print("All record preservation checks passed.")
