
"""
GreenGrid Energy
Experiment 7F.3.3.2 - Logical Integrity Verification

Purpose:
    Verify logical keys, referential integrity, data reconciliation,
    JSON payload validity and dlt load lineage across the seven
    experimental DuckDB databases.

All database connections are read-only.
"""

from pathlib import Path

import duckdb


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIRECTORY = PROJECT_ROOT / "data"

EXPECTED_DATABASES = {
    "greengrid.duckdb",
    "data_quality_lab.duckdb",
    "discard_row_lab.duckdb",
    "discard_value_lab.duckdb",
    "merge_value_lab.duckdb",
    "safe_merge_lab.duckdb",
    "schema_contract_lab.duckdb",
}

LOGICAL_KEYS = {
    "installations": "installation_id",
    "raw_installations": "source_record_id",
    "quarantined_installations": "quarantine_id",
    "validation_errors": "error_id",
    "batch_audit": "batch_id",
    "raw_updates": "source_record_id",
    "merge_audit": "source_record_id",
    "quarantined_updates": "source_record_id",
}

EXPECTED_CHECK_COUNT = 70


# ============================================================
# 2. REUSABLE VERIFICATION FUNCTIONS
# ============================================================

def quote_identifier(value):
    """Safely quote a SQL identifier."""

    return '"' + value.replace('"', '""') + '"'


def check(connection, results, name, query, expected=0):
    """Execute a verification query and record its outcome."""

    try:

        actual = connection.execute(
            query
        ).fetchall()[0][0]

        passed = actual == expected

        results.append({
            "name": name,
            "expected": expected,
            "actual": actual,
            "passed": passed,
        })

        print(
            f"{'PASS' if passed else 'FAIL'} | "
            f"{name} | "
            f"Expected: {expected} | "
            f"Actual: {actual}"
        )

    except Exception as error:

        results.append({
            "name": name,
            "passed": False,
            "error": str(error),
        })

        print(f"ERROR | {name} | {error}")


def check_relationship(
    connection,
    results,
    child_table,
    child_key,
    parent_table,
    parent_key,
):
    """Detect missing foreign key values and orphan records."""

    check(
        connection,
        results,
        f"{child_table}.{child_key} -> "
        f"{parent_table}.{parent_key}",
        f"""
        SELECT COUNT(*)
        FROM {child_table} AS child
        WHERE child.{child_key} IS NULL
           OR NOT EXISTS (
               SELECT 1
               FROM {parent_table} AS parent
               WHERE parent.{parent_key}
                   = child.{child_key}
           )
        """,
    )


def check_json(connection, results, table, column):
    """Verify that a text column contains valid JSON."""

    check(
        connection,
        results,
        f"{table}.{column}: invalid or missing JSON",
        f"""
        SELECT COUNT(*)
        FROM {table}
        WHERE {column} IS NULL
           OR NOT json_valid({column})
        """,
    )


# ============================================================
# 3. DATABASE INVENTORY VERIFICATION
# ============================================================

def discover_databases():
    """Discover and verify the expected database inventory."""

    database_files = sorted(
        DATA_DIRECTORY.rglob("*.duckdb")
    )

    discovered_names = {
        path.name for path in database_files
    }

    missing = EXPECTED_DATABASES - discovered_names

    unexpected = discovered_names - EXPECTED_DATABASES

    if (
        len(database_files) != len(EXPECTED_DATABASES)
        or missing
        or unexpected
    ):

        print(f"Missing databases: {sorted(missing)}")
        print(f"Unexpected databases: {sorted(unexpected)}")

        raise SystemExit(
            "FAIL - Unexpected database inventory."
        )

    return database_files


# ============================================================
# 4. ENTITY INTEGRITY AND TECHNICAL LINEAGE
# ============================================================

def verify_entity_integrity(database_files, results):
    """
    Verify logical key completeness, uniqueness and load lineage.

    Expected checks: 42
    """

    for database_path in database_files:

        print("\n" + "=" * 75)
        print(f"DATABASE: {database_path.name}")
        print("=" * 75)

        with duckdb.connect(
            str(database_path),
            read_only=True,
        ) as connection:

            tables = connection.execute(
                """
                SELECT
                    table_schema,
                    table_name
                FROM information_schema.tables
                WHERE table_schema IN ('bronze', 'sandbox')
                  AND table_type = 'BASE TABLE'
                  AND NOT starts_with(table_name, '_dlt')
                ORDER BY table_schema, table_name
                """
            ).fetchall()

            for schema, table in tables:

                qualified_table = ".".join(
                    quote_identifier(part)
                    for part in (schema, table)
                )

                load_table = (
                    f'{quote_identifier(schema)}."_dlt_loads"'
                )

                if table not in LOGICAL_KEYS:

                    raise SystemExit(
                        f"Unexpected business table: {table}"
                    )

                key = quote_identifier(
                    LOGICAL_KEYS[table]
                )

                # Check 1: Logical key completeness

                check(
                    connection,
                    results,
                    f"{schema}.{table}: missing logical keys",
                    f"""
                    SELECT COUNT(*)
                    FROM {qualified_table}
                    WHERE {key} IS NULL
                       OR TRIM(CAST({key} AS VARCHAR)) = ''
                    """,
                )

                # Check 2: Logical key uniqueness

                check(
                    connection,
                    results,
                    f"{schema}.{table}: duplicate key groups",
                    f"""
                    SELECT COUNT(*)
                    FROM (
                        SELECT {key}
                        FROM {qualified_table}
                        GROUP BY {key}
                        HAVING COUNT(*) > 1
                    ) AS duplicates
                    """,
                )

                # Check 3: Technical load lineage

                check_relationship(
                    connection,
                    results,
                    qualified_table,
                    "_dlt_load_id",
                    load_table,
                    "load_id",
                )


# ============================================================
# 5. PERSISTENT QUARANTINE INTEGRITY
# ============================================================

def verify_quarantine_integrity(results):
    """
    Verify persistent quarantine relationships and reconciliation.

    Expected checks: 13
    """

    print("\n" + "=" * 75)
    print("PERSISTENT QUARANTINE RELATIONSHIPS")
    print("=" * 75)

    database_path = (
        DATA_DIRECTORY
        / "sandbox"
        / "data_quality_lab.duckdb"
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        # ----------------------------------------------------
        # 5.1 Referential integrity: five checks
        # ----------------------------------------------------

        relationships = [
            (
                "raw_installations",
                "batch_id",
                "batch_audit",
                "batch_id",
            ),
            (
                "installations",
                "source_record_id",
                "raw_installations",
                "source_record_id",
            ),
            (
                "quarantined_installations",
                "source_record_id",
                "raw_installations",
                "source_record_id",
            ),
            (
                "validation_errors",
                "quarantine_id",
                "quarantined_installations",
                "quarantine_id",
            ),
            (
                "validation_errors",
                "source_record_id",
                "raw_installations",
                "source_record_id",
            ),
        ]

        for (
            child,
            child_key,
            parent,
            parent_key,
        ) in relationships:

            check_relationship(
                connection,
                results,
                f"sandbox.{child}",
                child_key,
                f"sandbox.{parent}",
                parent_key,
            )

        # ----------------------------------------------------
        # 5.2 Source record reconciliation
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Source records reconciled",
            """
            SELECT
                (
                    SELECT COUNT(*)
                    FROM sandbox.raw_installations
                )
                -
                (
                    SELECT COUNT(*)
                    FROM sandbox.installations
                )
                -
                (
                    SELECT COUNT(*)
                    FROM sandbox.quarantined_installations
                )
            """,
        )

        # ----------------------------------------------------
        # 5.3 Validation error reconciliation
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Validation error counts reconciled",
            """
            SELECT COUNT(*)
            FROM sandbox.quarantined_installations AS q
            WHERE q.error_count IS DISTINCT FROM (
                SELECT COUNT(*)
                FROM sandbox.validation_errors AS e
                WHERE e.quarantine_id = q.quarantine_id
            )
            """,
        )

        # ----------------------------------------------------
        # 5.4 Corrected semantic disposition verification
        #
        # Incident: GG-DQ-001
        #
        # Historical vocabulary:
        #     Accepted / Quarantined
        #
        # Refactored vocabulary:
        #     ACCEPTED / REJECTED
        #
        # Both known vocabularies are explicitly supported.
        # Unknown statuses remain invalid.
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Each source record has the correct disposition",
            """
            WITH disposition AS (
                SELECT
                    r.source_record_id,

                    CASE
                        WHEN UPPER(TRIM(r.validation_status))
                            = 'ACCEPTED'
                            THEN 'ACCEPTED'

                        WHEN UPPER(TRIM(r.validation_status))
                            IN ('QUARANTINED', 'REJECTED')
                            THEN 'REJECTED'

                        ELSE 'UNKNOWN'
                    END AS canonical_status,

                    (
                        SELECT COUNT(*)
                        FROM sandbox.installations AS i
                        WHERE i.source_record_id
                            = r.source_record_id
                    ) AS accepted_matches,

                    (
                        SELECT COUNT(*)
                        FROM sandbox.quarantined_installations AS q
                        WHERE q.source_record_id
                            = r.source_record_id
                    ) AS quarantine_matches

                FROM sandbox.raw_installations AS r
            )

            SELECT COUNT(*)
            FROM disposition
            WHERE
                CASE
                    WHEN canonical_status = 'ACCEPTED'
                        THEN (
                            accepted_matches = 1
                            AND quarantine_matches = 0
                        )

                    WHEN canonical_status = 'REJECTED'
                        THEN (
                            accepted_matches = 0
                            AND quarantine_matches = 1
                        )

                    ELSE FALSE
                END IS NOT TRUE
            """,
        )

        # ----------------------------------------------------
        # 5.5 Batch audit reconciliation
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Batch audit counts reconciled",
            """
            SELECT COUNT(*)
            FROM sandbox.batch_audit AS b

            WHERE b.source_count IS DISTINCT FROM (
                SELECT COUNT(*)
                FROM sandbox.raw_installations AS r
                WHERE r.batch_id = b.batch_id
            )

            OR b.accepted_count IS DISTINCT FROM (
                SELECT COUNT(*)
                FROM sandbox.installations AS i
                WHERE i.batch_id = b.batch_id
            )

            OR b.rejected_count IS DISTINCT FROM (
                SELECT COUNT(*)
                FROM sandbox.quarantined_installations AS q
                WHERE q.batch_id = b.batch_id
            )

            OR b.violation_count IS DISTINCT FROM (
                SELECT COUNT(*)
                FROM sandbox.validation_errors AS e
                WHERE e.batch_id = b.batch_id
            )
            """,
        )

        # ----------------------------------------------------
        # 5.6 JSON payload integrity: four checks
        # ----------------------------------------------------

        json_fields = [
            ("raw_installations", "original_payload"),
            ("quarantined_installations", "original_payload"),
            ("validation_errors", "rejected_value"),
            ("batch_audit", "rule_violation_summary"),
        ]

        for table, column in json_fields:

            check_json(
                connection,
                results,
                f"sandbox.{table}",
                column,
            )


# ============================================================
# 6. SAFE MERGE INTEGRITY
# ============================================================

def verify_safe_merge_integrity(results):
    """
    Verify safe merge relationships and financial reconciliation.

    Expected checks: 15
    """

    print("\n" + "=" * 75)
    print("SAFE MERGE RELATIONSHIPS")
    print("=" * 75)

    database_path = (
        DATA_DIRECTORY
        / "sandbox"
        / "safe_merge_lab.duckdb"
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        # ----------------------------------------------------
        # 6.1 Referential integrity: four checks
        # ----------------------------------------------------

        relationships = [
            ("merge_audit", "raw_updates"),
            ("raw_updates", "merge_audit"),
            ("quarantined_updates", "raw_updates"),
            ("quarantined_updates", "merge_audit"),
        ]

        for child, parent in relationships:

            check_relationship(
                connection,
                results,
                f"sandbox.{child}",
                "source_record_id",
                f"sandbox.{parent}",
                "source_record_id",
            )

        # ----------------------------------------------------
        # 6.2 Audit and quarantine decision reconciliation
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Invalid update decisions reconciled with quarantine",
            """
            SELECT COUNT(*)
            FROM sandbox.merge_audit AS a
            WHERE
                CASE
                    WHEN a.decision IN (
                        'PARTIAL_UPDATE',
                        'REJECTED'
                    )
                    THEN (
                        SELECT COUNT(*)
                        FROM sandbox.quarantined_updates AS q
                        WHERE q.source_record_id
                            = a.source_record_id
                          AND q.decision = a.decision
                    ) = 1

                    WHEN a.decision IN (
                        'UPDATE_ACCEPTED',
                        'INSERT_ACCEPTED'
                    )
                    THEN NOT EXISTS (
                        SELECT 1
                        FROM sandbox.quarantined_updates AS q
                        WHERE q.source_record_id
                            = a.source_record_id
                    )

                    ELSE FALSE
                END IS NOT TRUE
            """,
        )

        # ----------------------------------------------------
        # 6.3 Accepted installation references
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Accepted decisions reference current installations",
            """
            SELECT COUNT(*)
            FROM sandbox.merge_audit AS a
            WHERE a.decision IN (
                'PARTIAL_UPDATE',
                'UPDATE_ACCEPTED',
                'INSERT_ACCEPTED'
            )
            AND NOT EXISTS (
                SELECT 1
                FROM sandbox.installations AS i
                WHERE i.installation_id = a.installation_id
            )
            """,
        )

        # ----------------------------------------------------
        # 6.4 Historical financial value preservation
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Partial updates preserved previous costs",
            """
            SELECT COUNT(*)
            FROM sandbox.merge_audit
            WHERE decision = 'PARTIAL_UPDATE'
              AND (
                  previous_cost IS NULL
                  OR final_cost IS DISTINCT FROM previous_cost
              )
            """,
        )

        # ----------------------------------------------------
        # 6.5 Current installation cost quality
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Missing or invalid current installation costs",
            """
            SELECT COUNT(*)
            FROM sandbox.installations
            WHERE installation_cost IS NULL
               OR installation_cost <= 0
            """,
        )

        # ----------------------------------------------------
        # 6.6 Financial reconciliation
        #
        # Expected value applies to the controlled experiment.
        # ----------------------------------------------------

        check(
            connection,
            results,
            "Final installation cost reconciliation",
            """
            SELECT SUM(installation_cost)
            FROM sandbox.installations
            """,
            expected=41200,
        )

        # ----------------------------------------------------
        # 6.7 JSON payload integrity: six checks
        # ----------------------------------------------------

        json_fields = [
            ("raw_updates", "original_payload"),
            ("merge_audit", "preserved_fields"),
            ("merge_audit", "error_rules"),
            ("merge_audit", "incoming_cost"),
            ("quarantined_updates", "validation_errors"),
            ("quarantined_updates", "original_payload"),
        ]

        for table, column in json_fields:

            check_json(
                connection,
                results,
                f"sandbox.{table}",
                column,
            )


# ============================================================
# 7. FINAL VERIFICATION SUMMARY
# ============================================================

def print_summary(database_files, results):
    """Print verification metrics and return an exit code."""

    total_checks = len(results)

    passed = sum(
        result["passed"]
        for result in results
    )

    failed = total_checks - passed

    pass_rate = (
        passed / total_checks * 100
        if total_checks
        else 0
    )

    print("\n" + "=" * 75)
    print("LOGICAL INTEGRITY VERIFICATION SUMMARY")
    print("=" * 75)

    print(f"Databases inspected: {len(database_files)}")
    print(f"Total checks: {total_checks}")
    print(f"Passed checks: {passed}")
    print(f"Failed checks: {failed}")
    print(f"Pass rate: {pass_rate:.2f}%")
    print("Connection mode: READ ONLY")

    if failed:

        print("\nFAILED CHECKS:")

        for result in results:

            if not result["passed"]:

                print(result)

    if total_checks != EXPECTED_CHECK_COUNT:

        print(
            f"\nFAIL - Expected {EXPECTED_CHECK_COUNT} "
            f"checks but executed {total_checks}."
        )

        return 1

    if failed:

        print(
            "\nFAIL - Logical integrity requires investigation."
        )

        return 1

    print(
        "\nPASS - Logical integrity verification "
        "completed successfully."
    )

    return 0


# ============================================================
# 8. MAIN EXECUTION FUNCTION
# ============================================================

def main():
    """Execute the complete logical integrity verification."""

    print("=" * 75)
    print("GREENGRID ENERGY - LOGICAL INTEGRITY VERIFICATION")
    print("=" * 75)

    print(f"Project root: {PROJECT_ROOT}")
    print(f"Data directory: {DATA_DIRECTORY}")

    results = []

    database_files = discover_databases()

    verify_entity_integrity(
        database_files,
        results,
    )

    verify_quarantine_integrity(results)

    verify_safe_merge_integrity(results)

    return print_summary(
        database_files,
        results,
    )


if __name__ == "__main__":

    raise SystemExit(main())
