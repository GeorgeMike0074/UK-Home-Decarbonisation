import duckdb
from pathlib import Path


# SECTION 1: Locate the database

project_root = Path(__file__).resolve().parent.parent

database_path = (
    project_root / "data" / "bronze" / "greengrid.duckdb"
)


# SECTION 2: Establish a database connection

conn = duckdb.connect(
    database=str(database_path),
    read_only=True
)

print("Database connection established successfully.")


# SECTION 3: Discover available tables

print("\nAvailable tables:")

tables = conn.execute("""
    SELECT
        table_schema,
        table_name
    FROM information_schema.tables
    WHERE table_schema = 'bronze'
    ORDER BY table_name
""").fetchall()

for table in tables:
    print(table)



# SECTION 4: Inspect table structure

print("\nInstallation table schema:")

schema = conn.execute("""
    DESCRIBE bronze.installations
""").fetchall()

for column in schema:
    print(column)


# SECTION 5: Retrieve installation records

print("\nInstallation records:")

records = conn.execute("""
    SELECT
        installation_id,
        location,
        status,
        installation_cost,
        equipment__type,
        equipment__capacity_kw
    FROM bronze.installations
    ORDER BY installation_id
""").fetchall()

for record in records:
    print(record)


# SECTION 6: Data quality validation

print("\nData quality results:")

quality_results = conn.execute("""
    SELECT
        COUNT(*) AS total_records,
        COUNT(DISTINCT installation_id) AS unique_installations,
        COUNT(*) - COUNT(DISTINCT installation_id) AS duplicate_or_null_ids,
        COUNT(*) FILTER (
            WHERE installation_id IS NULL
        ) AS missing_ids,
        COUNT(*) FILTER (
            WHERE installation_cost < 0
        ) AS negative_costs
    FROM bronze.installations
""").fetchall()[0]

print("Total records:", quality_results[0])
print("Unique installations:", quality_results[1])
print("Duplicate or null IDs:", quality_results[2])
print("Missing IDs:", quality_results[3])
print("Negative costs:", quality_results[4])


# SECTION 7: Business summary

print("\nBusiness summary:")

summary = conn.execute("""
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

        SUM(installation_cost) AS total_recorded_cost,

        ROUND(AVG(installation_cost), 2) AS average_cost

    FROM bronze.installations
""").fetchall()[0]

print("Total installations:", summary[0])
print("Completed installations:", summary[1])
print("Completion rate:", summary[2], "%")
print("Total recorded cost:", summary[3])
print("Average installation cost:", summary[4])


# SECTION 8: Targeted merge validation

print("\nTargeted merge validation:")

conn.sql("""
    SELECT
        installation_id,
        location,
        status,
        installation_cost,
        _dlt_load_id
    FROM bronze.installations
    WHERE installation_id = 'INS002'
""").show()

print("\nDuplicate validation for INS002:")

conn.sql("""
    SELECT
        installation_id,
        COUNT(*) AS record_count
    FROM bronze.installations
    WHERE installation_id = 'INS002'
    GROUP BY installation_id
""").show()

# SECTION 9: Targeted insertion validation

print("\nTargeted insertion validation:")

conn.sql("""
    SELECT
        installation_id,
        location,
        status,
        installation_cost,
        equipment__type,
        equipment__capacity_kw,
        _dlt_load_id
    FROM bronze.installations
    WHERE installation_id = 'INS006'
""").show()
print("\nExisting records preservation check:")

conn.sql("""
    SELECT
        COUNT(*) AS existing_record_count,
        COUNT(DISTINCT installation_id) AS unique_existing_ids
    FROM bronze.installations
    WHERE installation_id IN (
        'INS001',
        'INS002',
        'INS003',
        'INS004',
        'INS005'
    )
""").show()
# SECTION 10: Close database connection
conn.close()

print("\nDatabase connection closed successfully.")
