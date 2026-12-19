
import duckdb
import json
from pathlib import Path


# SECTION 1: Locate the sandbox database

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root
    / "data"
    / "sandbox"
    / "schema_contract_lab.duckdb"
)


# SECTION 2: Connect to the sandbox database

with duckdb.connect(
    database=str(database_path),
    read_only=True
) as conn:

    print("Sandbox database connection established.")


    # SECTION 3: Inspect the current table schema

    print("\nCurrent destination schema:")

    conn.sql("""
        DESCRIBE sandbox.installations
    """).show()


    # SECTION 4: Check whether the unexpected column exists

    print("\nUnexpected column investigation:")

    columns = conn.execute("""
        SELECT
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
          AND column_name = 'installer_rating'
    """).fetchall()

    if columns:

        print("Unexpected column EXISTS.")

        print("Column details:", columns)

    else:

        print("Unexpected column DOES NOT EXIST.")


    # SECTION 5: Inspect current installation records

    print("\nCurrent installation records:")

    conn.sql("""
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
    """).show()


    # SECTION 6: Inspect load history

    print("\nSandbox load history:")

    conn.sql("""
        SELECT
            load_id,
            status,
            inserted_at,
            schema_version_hash
        FROM sandbox._dlt_loads
        ORDER BY inserted_at
    """).show()


    # SECTION 7: Inspect schema version history

    print("\nSchema version history:")

    conn.sql("""
        SELECT
            version,
            schema_name,
            version_hash,
            inserted_at
        FROM sandbox._dlt_version
        ORDER BY inserted_at
    """).show()


    # SECTION 8: Retrieve the stored dlt schema

    print("\nInspecting stored dlt schema configuration:")

    schema_result = conn.execute("""
        SELECT schema
        FROM sandbox._dlt_version
        ORDER BY inserted_at DESC
        LIMIT 1
    """).fetchall()

    if schema_result:

        stored_schema = json.loads(
            schema_result[0][0]
        )

        print("\nSchema-level contract:")

        print(
            json.dumps(
                stored_schema.get("settings", {}).get(
                    "schema_contract"
                ),
                indent=4
            )
        )

        installation_table = stored_schema.get(
            "tables", {}
        ).get("installations", {})

        print("\nTable-level contract:")

        print(
            json.dumps(
                installation_table.get(
                    "schema_contract"
                ),
                indent=4
            )
        )

        print("\nStored installation column definitions:")

        print(
            json.dumps(
                installation_table.get("columns", {}),
                indent=4
            )
        )


print("\nSchema contract investigation completed.")
