
import sys

import dlt
import duckdb


def test_python_version():

    assert sys.version_info >= (3, 11)


def test_dlt_import():

    assert hasattr(dlt, "pipeline")


def test_duckdb_connection():

    with duckdb.connect(":memory:") as conn:

        result = conn.execute(
            "SELECT 10 + 20"
        ).fetchall()[0][0]

    assert result == 30


def test_installation_cost_calculation():

    installation_costs = [
        7200,
        8500,
        9500,
        7800,
        8200
    ]

    assert sum(installation_costs) == 41200


def test_completion_rate():

    total_installations = 5

    completed_installations = 3

    completion_rate = (
        completed_installations
        / total_installations
    ) * 100

    assert completion_rate == 60.0
