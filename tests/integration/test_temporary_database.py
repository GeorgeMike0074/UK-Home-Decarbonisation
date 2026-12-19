
import duckdb


def test_temporary_database(tmp_path):
    """Verify that DuckDB can persist isolated test data."""

    database_path = tmp_path / "test_greengrid.duckdb"

    # Confirm that the database does not exist yet.

    assert not database_path.exists()

    # Create the database and insert a test record.

    with duckdb.connect(str(database_path)) as conn:

        conn.execute("""
            CREATE TABLE installations (
                installation_id VARCHAR PRIMARY KEY,
                installation_cost BIGINT
            )
        """)

        conn.execute("""
            INSERT INTO installations
            VALUES ('TEST001', 8500)
        """)

    # Confirm that the database was created.

    assert database_path.exists()

    # Reconnect independently and verify persistence.

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        result = conn.execute("""
            SELECT
                installation_id,
                installation_cost
            FROM installations
        """).fetchall()

    assert result == [
        ("TEST001", 8500)
    ]

    print(f"\nTemporary database: {database_path}")
