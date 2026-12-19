
# ============================================================
# PROJECT: GreenGrid Energy
#
# EXPERIMENT 6F.6:
# Automated Schema Contract Integration Testing
#
# FILE: tests/integration/test_schema_contracts.py
# ============================================================

import dlt
import duckdb
import pytest

from copy import deepcopy

from dlt.common.schema.exceptions import DataValidationError
from dlt.pipeline.exceptions import PipelineStepFailed

# ============================================================
# SECTION 5: Inspect nested pipeline exceptions
# ============================================================

def find_validation_error(exception):

    pending = [exception]

    visited = set()

    while pending:

        current = pending.pop()

        if id(current) in visited:

            continue

        visited.add(id(current))

        if isinstance(current, DataValidationError):

            return current

        for attribute in (
            "__cause__",
            "__context__",
            "exception",
        ):

            nested = getattr(
                current,
                attribute,
                None,
            )

            if isinstance(nested, BaseException):

                pending.append(nested)

    return None

# ============================================================
# SECTION 1: Reusable database query helper
# ============================================================

def query_database(
    database_path,
    sql,
    parameters=None,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as conn:

        if parameters is None:

            return conn.execute(sql).fetchall()

        return conn.execute(
            sql,
            parameters,
        ).fetchall()

# ============================================================
# SECTION 2: Retrieve destination column names
# ============================================================

def get_destination_columns(database_path):

    rows = query_database(
        database_path,
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
        ORDER BY ordinal_position
        """,
    )

    return {
        row[0] for row in rows
    }

# ============================================================
# SECTION 3: Count completed ingestion loads
# ============================================================

def count_completed_loads(database_path):

    return query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox._dlt_loads
        WHERE status = 0
        """,
    )[0][0]

# ============================================================
# SECTION 4: Schema contract ingestion helper
# ============================================================

def load_records(
    pipeline,
    installation_resource,
    records,
    schema_contract="evolve",
):

    load_info = pipeline.run(
        installation_resource(records),
        schema_contract=schema_contract,
    )

    load_info.raise_on_failed_jobs()

    return load_info

# ============================================================
# TEST 1: Automatic schema evolution
# ============================================================

def test_schema_evolution_adds_new_columns(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # --------------------------------------------------------
    # STEP 1: Prepare the baseline installation.
    # --------------------------------------------------------

    baseline = deepcopy(valid_installation)

    baseline["installation_id"] = "SCHEMA001"

    baseline["location"] = "London"

    baseline["status"] = "Completed"

    baseline["installation_cost"] = 8500

    # --------------------------------------------------------
    # STEP 2: Load the baseline record.
    # --------------------------------------------------------

    load_records(
        pipeline,
        installation_resource,
        [baseline],
        schema_contract="evolve",
    )

    columns_before = get_destination_columns(
        database_path
    )

    assert len(columns_before) == 8

    new_columns = {
        "equipment__manufacturer",
        "equipment__model",
        "equipment__scop",
        "equipment__refrigerant",
    }

    assert new_columns.isdisjoint(
        columns_before
    )

    assert count_completed_loads(
        database_path
    ) == 1

    # Capture the original ingestion lineage.

    original_lineage = query_database(
        database_path,
        """
        SELECT _dlt_load_id
        FROM sandbox.installations
        WHERE installation_id = 'SCHEMA001'
        """,
    )[0][0]

    # --------------------------------------------------------
    # STEP 3: Prepare a new installation containing
    # additional equipment attributes.
    # --------------------------------------------------------

    evolved = deepcopy(baseline)

    evolved["installation_id"] = "SCHEMA002"

    evolved["location"] = "Manchester"

    evolved["status"] = "Scheduled"

    evolved["installation_cost"] = 8900

    evolved["equipment"].update({
        "manufacturer": "GreenTherm",
        "model": "GT-100",
        "scop": 4.2,
        "refrigerant": "R290",
    })

    # --------------------------------------------------------
    # STEP 4: Load the new record using evolve.
    # --------------------------------------------------------

    load_records(
        pipeline,
        installation_resource,
        [evolved],
        schema_contract="evolve",
    )

    # --------------------------------------------------------
    # STEP 5: Verify schema evolution.
    # --------------------------------------------------------

    columns_after = get_destination_columns(
        database_path
    )

    assert len(columns_after) == 12

    assert columns_before.issubset(
        columns_after
    )

    assert new_columns.issubset(
        columns_after
    )

    assert columns_after - columns_before == (
        new_columns
    )

    # --------------------------------------------------------
    # STEP 6: Verify that the original record is preserved.
    # --------------------------------------------------------

    original_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost,
            equipment__manufacturer,
            equipment__model,
            equipment__scop,
            equipment__refrigerant,
            _dlt_load_id
        FROM sandbox.installations
        WHERE installation_id = 'SCHEMA001'
        """,
    )[0]

    assert original_record == (
        "SCHEMA001",
        "London",
        "Completed",
        8500,
        None,
        None,
        None,
        None,
        original_lineage,
    )

    # --------------------------------------------------------
    # STEP 7: Verify the newly evolved record.
    # --------------------------------------------------------

    evolved_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost,
            equipment__manufacturer,
            equipment__model,
            equipment__scop,
            equipment__refrigerant,
            _dlt_load_id
        FROM sandbox.installations
        WHERE installation_id = 'SCHEMA002'
        """,
    )[0]

    assert evolved_record[:6] == (
        "SCHEMA002",
        "Manchester",
        "Scheduled",
        8900,
        "GreenTherm",
        "GT-100",
    )

    assert evolved_record[6] == pytest.approx(
        4.2
    )

    assert evolved_record[7] == "R290"

    assert evolved_record[8] != original_lineage

    # --------------------------------------------------------
    # STEP 8: Verify business integrity.
    # --------------------------------------------------------

    metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            SUM(installation_cost),
            COUNT(equipment__manufacturer),
            COUNT(equipment__model),
            COUNT(equipment__scop),
            COUNT(equipment__refrigerant)
        FROM sandbox.installations
        """,
    )[0]

    assert metrics == (
        2,       # Total installations
        2,       # Unique installation IDs
        17400,   # Total installation costs
        1,       # Known manufacturers
        1,       # Known models
        1,       # Known SCOP values
        1,       # Known refrigerants
    )

    # --------------------------------------------------------
    # STEP 9: Verify ingestion and schema history.
    # --------------------------------------------------------

    assert count_completed_loads(
        database_path
    ) == 2

    schema_versions = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox._dlt_version
        """,
    )[0][0]

    assert schema_versions >= 2

# ============================================================
# TEST 2: Strict column freeze contract
# ============================================================

def test_column_freeze_rejects_unexpected_columns(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # STEP 1: Prepare the baseline installation.

    baseline = deepcopy(valid_installation)

    baseline["installation_id"] = "SCHEMA001"
    baseline["location"] = "London"
    baseline["status"] = "Scheduled"
    baseline["installation_cost"] = 8500

    # STEP 2: Establish the initial destination schema.

    load_records(
        pipeline,
        installation_resource,
        [baseline],
        schema_contract="evolve",
    )

    # STEP 3: Capture the destination before the invalid load.

    columns_before = get_destination_columns(
        database_path
    )

    records_before = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    loads_before = count_completed_loads(
        database_path
    )

    assert len(columns_before) == 8
    assert len(records_before) == 1
    assert loads_before == 1
    assert "installer_rating" not in columns_before

    # STEP 4: Prepare an unexpected schema change.

    incoming = deepcopy(baseline)

    incoming["status"] = "Completed"
    incoming["installation_cost"] = 9500
    incoming["installer_rating"] = 4.8

    assert incoming["installer_rating"] == 4.8
    assert "installer_rating" not in baseline

    # STEP 5: Define the strict schema contract.

    strict_contract = {
        "tables": "freeze",
        "columns": "freeze",
        "data_type": "freeze",
    }

    # STEP 6: Attempt the prohibited ingestion.

    with pytest.raises(
        PipelineStepFailed
    ) as exception_info:

        load_records(
            pipeline,
            installation_resource,
            [incoming],
            schema_contract=strict_contract,
        )

    # STEP 7: Verify the underlying validation error.

    validation_error = find_validation_error(
        exception_info.value
    )

    assert validation_error is not None, (
        "Pipeline failed without an underlying "
        "DataValidationError"
    )

    assert "installer_rating" in str(
        validation_error
    ).lower()

    assert "freeze" in str(
        validation_error
    ).lower()

    # STEP 8: Verify that the schema remains unchanged.

    columns_after = get_destination_columns(
        database_path
    )

    assert columns_after == columns_before
    assert "installer_rating" not in columns_after
    assert len(columns_after) == 8

    # STEP 9: Verify that existing records remain unchanged.

    records_after = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert records_after == records_before

    # STEP 10: Independently verify business integrity.

    business_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        WHERE installation_id = 'SCHEMA001'
        """,
    )

    assert business_record == [
        (
            "SCHEMA001",
            "London",
            "Scheduled",
            8500,
        )
    ]

    # STEP 11: Verify completed ingestion loads.

    loads_after = count_completed_loads(
        database_path
    )

    assert loads_after == loads_before
    assert loads_after == 1

    # STEP 12: Verify source record preservation.

    assert baseline["status"] == "Scheduled"
    assert baseline["installation_cost"] == 8500
    assert "installer_rating" not in baseline

# ============================================================
# TEST 3: Strict data type freeze contract
# ============================================================

def test_data_type_freeze_rejects_incompatible_values(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # STEP 1: Prepare the baseline installation.

    baseline = deepcopy(valid_installation)

    baseline["installation_id"] = "SCHEMA001"
    baseline["location"] = "London"
    baseline["status"] = "Scheduled"
    baseline["installation_cost"] = 8500

    # STEP 2: Establish the initial destination schema.

    load_records(
        pipeline,
        installation_resource,
        [baseline],
        schema_contract="evolve",
    )

    # STEP 3: Capture the destination before the invalid load.

    columns_before = get_destination_columns(
        database_path
    )

    records_before = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    loads_before = count_completed_loads(
        database_path
    )

    assert len(columns_before) == 8
    assert len(records_before) == 1
    assert loads_before == 1

    assert (
        "installation_cost__v_text"
        not in columns_before
    )

    # STEP 4: Verify the original destination data type.

    cost_type_before = query_database(
        database_path,
        """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
          AND column_name = 'installation_cost'
        """,
    )

    assert cost_type_before == [("BIGINT",)]

    # STEP 5: Prepare an incompatible source update.

    incoming = deepcopy(baseline)

    incoming["status"] = "Completed"
    incoming["installation_cost"] = "Unknown"

    assert isinstance(
        incoming["installation_cost"], str
    )

    assert isinstance(
        baseline["installation_cost"], int
    )

    # STEP 6: Define the strict data type contract.

    strict_type_contract = {
        "tables": "freeze",
        "columns": "evolve",
        "data_type": "freeze",
    }

    # STEP 7: Attempt the incompatible ingestion.

    with pytest.raises(
        PipelineStepFailed
    ) as exception_info:

        load_records(
            pipeline,
            installation_resource,
            [incoming],
            schema_contract=strict_type_contract,
        )

    # STEP 8: Inspect the underlying validation error.

    validation_error = find_validation_error(
        exception_info.value
    )

    assert validation_error is not None, (
        "Pipeline failed without an underlying "
        "DataValidationError"
    )

    error_message = str(validation_error).lower()

    assert (
        "installation_cost__v_text"
        in error_message
    )

    assert "freeze" in error_message

    # STEP 9: Verify that no variant column was created.

    columns_after = get_destination_columns(
        database_path
    )

    assert columns_after == columns_before

    assert (
        "installation_cost__v_text"
        not in columns_after
    )

    assert len(columns_after) == 8

    # STEP 10: Verify the original numerical data type.

    cost_type_after = query_database(
        database_path,
        """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
          AND column_name = 'installation_cost'
        """,
    )

    assert cost_type_after == cost_type_before

    # STEP 11: Verify that destination records are unchanged.

    records_after = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert records_after == records_before

    # STEP 12: Independently verify business integrity.

    business_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        WHERE installation_id = 'SCHEMA001'
        """,
    )

    assert business_record == [
        (
            "SCHEMA001",
            "London",
            "Scheduled",
            8500,
        )
    ]

    # STEP 13: Verify financial data integrity.

    financial_metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(installation_cost),
            SUM(installation_cost),
            AVG(installation_cost)
        FROM sandbox.installations
        """,
    )

    assert financial_metrics == [
        (1, 1, 8500, 8500.0)
    ]

    # STEP 14: Verify completed ingestion loads.

    loads_after = count_completed_loads(
        database_path
    )

    assert loads_after == loads_before
    assert loads_after == 1

    # STEP 15: Verify source record preservation.

    assert baseline["status"] == "Scheduled"
    assert baseline["installation_cost"] == 8500

    assert incoming["status"] == "Completed"
    assert incoming["installation_cost"] == "Unknown"


# ============================================================
# TEST 4: Discard incompatible rows
# ============================================================

def test_discard_row_rejects_only_incompatible_records(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # STEP 1: Prepare the baseline installation records.

    baseline_1 = deepcopy(valid_installation)

    baseline_1["installation_id"] = "TEST001"
    baseline_1["location"] = "London"
    baseline_1["status"] = "Completed"
    baseline_1["installation_cost"] = 8500

    baseline_2 = deepcopy(valid_installation)

    baseline_2["installation_id"] = "TEST002"
    baseline_2["location"] = "Manchester"
    baseline_2["status"] = "Scheduled"
    baseline_2["installation_cost"] = 7200
    baseline_2["equipment"]["capacity_kw"] = 6

    baseline_records = [
        baseline_1,
        baseline_2,
    ]

    # STEP 2: Establish the initial destination schema.

    load_records(
        pipeline,
        installation_resource,
        baseline_records,
        schema_contract="evolve",
    )

    # STEP 3: Capture the original destination state.

    columns_before = get_destination_columns(
        database_path
    )

    baseline_before = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    loads_before = count_completed_loads(
        database_path
    )

    assert len(columns_before) == 8
    assert len(baseline_before) == 2
    assert loads_before == 1

    # STEP 4: Prepare the incoming installation records.

    incoming_1 = deepcopy(valid_installation)

    incoming_1["installation_id"] = "TEST003"
    incoming_1["location"] = "Birmingham"
    incoming_1["status"] = "Completed"
    incoming_1["installation_cost"] = 9100
    incoming_1["equipment"]["type"] = (
        "Ground Source Heat Pump"
    )
    incoming_1["equipment"]["capacity_kw"] = 12

    incoming_2 = deepcopy(valid_installation)

    incoming_2["installation_id"] = "TEST004"
    incoming_2["location"] = "Leeds"
    incoming_2["status"] = "Scheduled"
    incoming_2["installation_cost"] = "Unknown"

    incoming_3 = deepcopy(valid_installation)

    incoming_3["installation_id"] = "TEST005"
    incoming_3["location"] = "Bristol"
    incoming_3["status"] = "Completed"
    incoming_3["installation_cost"] = 8200
    incoming_3["equipment"]["capacity_kw"] = 10

    incoming_records = [
        incoming_1,
        incoming_2,
        incoming_3,
    ]

    source_snapshot = deepcopy(incoming_records)

    assert len(incoming_records) == 3

    # STEP 5: Define the discard_row schema contract.

    discard_row_contract = {
        "tables": "freeze",
        "columns": "freeze",
        "data_type": "discard_row",
    }

    # STEP 6: Execute the incoming ingestion.
    # Unlike freeze, this load should succeed.

    load_records(
        pipeline,
        installation_resource,
        incoming_records,
        schema_contract=discard_row_contract,
    )

    # STEP 7: Verify the destination schema.

    columns_after = get_destination_columns(
        database_path
    )

    assert columns_after == columns_before
    assert len(columns_after) == 8

    assert (
        "installation_cost__v_text"
        not in columns_after
    )

    # STEP 8: Verify the final destination records.

    final_records = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert final_records == [
        ("TEST001", "London", "Completed", 8500),
        ("TEST002", "Manchester", "Scheduled", 7200),
        ("TEST003", "Birmingham", "Completed", 9100),
        ("TEST005", "Bristol", "Completed", 8200),
    ]

    # STEP 9: Verify that the incompatible record
    # was completely discarded.

    rejected_record = query_database(
        database_path,
        """
        SELECT COUNT(*)
        FROM sandbox.installations
        WHERE installation_id = 'TEST004'
        """,
    )

    assert rejected_record == [(0,)]

    # STEP 10: Verify existing record preservation.

    baseline_after = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        WHERE installation_id IN (
            'TEST001',
            'TEST002'
        )
        ORDER BY installation_id
        """,
    )

    assert baseline_after == baseline_before

    # STEP 11: Reconcile incoming source records
    # against the destination.

    source_ids = {
        record["installation_id"]
        for record in incoming_records
    }

    destination_ids = {
        row[0]
        for row in final_records
    }

    accepted_ids = source_ids & destination_ids
    rejected_ids = source_ids - destination_ids

    assert accepted_ids == {
        "TEST003",
        "TEST005",
    }

    assert rejected_ids == {"TEST004"}

    assert len(source_ids) == (
        len(accepted_ids) + len(rejected_ids)
    )

    # STEP 12: Verify destination data quality.

    quality_metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            COUNT(installation_cost),
            COUNT(*) FILTER (
                WHERE installation_cost <= 0
            )
        FROM sandbox.installations
        """,
    )

    assert quality_metrics == [
        (4, 4, 4, 0)
    ]

    # STEP 13: Verify business and financial metrics.

    business_metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(*) FILTER (
                WHERE status = 'Completed'
            ),
            SUM(installation_cost),
            AVG(installation_cost)
        FROM sandbox.installations
        """,
    )

    assert business_metrics == [
        (4, 3, 33000, 8250.0)
    ]

    total, completed, total_cost, average_cost = (
        business_metrics[0]
    )

    completion_rate = (
        completed / total
    ) * 100

    assert completion_rate == pytest.approx(75.0)

    # STEP 14: Verify ingestion acceptance rates.

    acceptance_rate = (
        len(accepted_ids) / len(source_ids)
    ) * 100

    rejection_rate = (
        len(rejected_ids) / len(source_ids)
    ) * 100

    assert acceptance_rate == pytest.approx(
        66.6666667
    )

    assert rejection_rate == pytest.approx(
        33.3333333
    )

    # STEP 15: Verify successful ingestion history.

    loads_after = count_completed_loads(
        database_path
    )

    assert loads_after == loads_before + 1
    assert loads_after == 2

    # STEP 16: Verify source record preservation.

    assert incoming_records == source_snapshot


# ============================================================
# TEST 5: Discard incompatible field values
# ============================================================

def test_discard_value_preserves_valid_record_fields(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # STEP 1: Prepare the baseline installation records.

    baseline_1 = deepcopy(valid_installation)

    baseline_1["installation_id"] = "TEST001"
    baseline_1["location"] = "London"
    baseline_1["status"] = "Completed"
    baseline_1["installation_cost"] = 8500

    baseline_2 = deepcopy(valid_installation)

    baseline_2["installation_id"] = "TEST002"
    baseline_2["location"] = "Manchester"
    baseline_2["status"] = "Scheduled"
    baseline_2["installation_cost"] = 7200
    baseline_2["equipment"]["capacity_kw"] = 6

    baseline_records = [
        baseline_1,
        baseline_2,
    ]

    # STEP 2: Establish the initial destination schema.

    load_records(
        pipeline,
        installation_resource,
        baseline_records,
        schema_contract="evolve",
    )

    # STEP 3: Capture the original destination state.

    columns_before = get_destination_columns(
        database_path
    )

    baseline_before = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    loads_before = count_completed_loads(
        database_path
    )

    assert len(columns_before) == 8
    assert len(baseline_before) == 2
    assert loads_before == 1

    # STEP 4: Prepare the incoming installation records.

    incoming_1 = deepcopy(valid_installation)

    incoming_1["installation_id"] = "TEST003"
    incoming_1["location"] = "Birmingham"
    incoming_1["status"] = "Completed"
    incoming_1["installation_cost"] = 9100
    incoming_1["equipment"]["type"] = (
        "Ground Source Heat Pump"
    )
    incoming_1["equipment"]["capacity_kw"] = 12

    incoming_2 = deepcopy(valid_installation)

    incoming_2["installation_id"] = "TEST004"
    incoming_2["location"] = "Leeds"
    incoming_2["status"] = "Scheduled"
    incoming_2["installation_cost"] = "Unknown"

    incoming_3 = deepcopy(valid_installation)

    incoming_3["installation_id"] = "TEST005"
    incoming_3["location"] = "Bristol"
    incoming_3["status"] = "Completed"
    incoming_3["installation_cost"] = 8200
    incoming_3["equipment"]["capacity_kw"] = 10

    incoming_records = [
        incoming_1,
        incoming_2,
        incoming_3,
    ]

    source_snapshot = deepcopy(incoming_records)

    assert len(incoming_records) == 3

    # STEP 5: Define the discard_value schema contract.

    discard_value_contract = {
        "tables": "freeze",
        "columns": "freeze",
        "data_type": "discard_value",
    }

    # STEP 6: Execute the incoming ingestion.

    load_records(
        pipeline,
        installation_resource,
        incoming_records,
        schema_contract=discard_value_contract,
    )

    # STEP 7: Verify that the destination schema
    # remains unchanged.

    columns_after = get_destination_columns(
        database_path
    )

    assert columns_after == columns_before
    assert len(columns_after) == 8

    assert (
        "installation_cost__v_text"
        not in columns_after
    )

    # STEP 8: Verify the physical cost data type.

    cost_type = query_database(
        database_path,
        """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
          AND column_name = 'installation_cost'
        """,
    )

    assert cost_type == [("BIGINT",)]

    # STEP 9: Verify that all five records exist.

    final_records = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert final_records == [
        ("TEST001", "London", "Completed", 8500),
        ("TEST002", "Manchester", "Scheduled", 7200),
        ("TEST003", "Birmingham", "Completed", 9100),
        ("TEST004", "Leeds", "Scheduled", None),
        ("TEST005", "Bristol", "Completed", 8200),
    ]

    # STEP 10: Verify that only the incompatible
    # field value was discarded.

    partially_valid_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost,
            equipment__type,
            equipment__capacity_kw
        FROM sandbox.installations
        WHERE installation_id = 'TEST004'
        """,
    )

    assert partially_valid_record == [
        (
            "TEST004",
            "Leeds",
            "Scheduled",
            None,
            "Air Source Heat Pump",
            8,
        )
    ]

    # STEP 11: Verify existing record preservation.

    baseline_after = query_database(
        database_path,
        """
        SELECT *
        FROM sandbox.installations
        WHERE installation_id IN (
            'TEST001',
            'TEST002'
        )
        ORDER BY installation_id
        """,
    )

    assert baseline_after == baseline_before

    # STEP 12: Reconcile incoming source records
    # against the destination.

    source_ids = {
        record["installation_id"]
        for record in incoming_records
    }

    destination_ids = {
        row[0]
        for row in final_records
    }

    accepted_ids = source_ids & destination_ids
    rejected_ids = source_ids - destination_ids

    assert accepted_ids == {
        "TEST003",
        "TEST004",
        "TEST005",
    }

    assert rejected_ids == set()

    assert len(source_ids) == len(accepted_ids)

    # STEP 13: Verify destination data quality.

    quality_metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            COUNT(installation_cost),
            COUNT(*) FILTER (
                WHERE installation_cost IS NULL
            ),
            COUNT(*) FILTER (
                WHERE installation_cost <= 0
            )
        FROM sandbox.installations
        """,
    )

    assert quality_metrics == [
        (5, 5, 4, 1, 0)
    ]

    (
        total_records,
        unique_records,
        known_costs,
        missing_costs,
        invalid_costs,
    ) = quality_metrics[0]

    # STEP 14: Verify cost completeness.

    cost_completeness = (
        known_costs / total_records
    ) * 100

    missing_cost_rate = (
        missing_costs / total_records
    ) * 100

    assert cost_completeness == pytest.approx(80.0)

    assert missing_cost_rate == pytest.approx(20.0)

    # STEP 15: Verify operational and financial metrics.

    business_metrics = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(*) FILTER (
                WHERE status = 'Completed'
            ),
            SUM(installation_cost),
            AVG(installation_cost)
        FROM sandbox.installations
        """,
    )

    assert business_metrics == [
        (5, 3, 33000, 8250.0)
    ]

    (
        total,
        completed,
        total_cost,
        average_cost,
    ) = business_metrics[0]

    completion_rate = (
        completed / total
    ) * 100

    assert completion_rate == pytest.approx(60.0)

    # STEP 16: Verify incoming record acceptance.

    acceptance_rate = (
        len(accepted_ids) / len(source_ids)
    ) * 100

    rejection_rate = (
        len(rejected_ids) / len(source_ids)
    ) * 100

    assert acceptance_rate == pytest.approx(100.0)

    assert rejection_rate == pytest.approx(0.0)

    # STEP 17: Verify successful ingestion history.

    loads_after = count_completed_loads(
        database_path
    )

    assert loads_after == loads_before + 1
    assert loads_after == 2

    # STEP 18: Verify source record preservation.

    assert incoming_records == source_snapshot

    assert incoming_2["installation_cost"] == "Unknown"





# ============================================================
# TEST 6: Discard value and merge-related data integrity risk
# ============================================================

def test_discard_value_merge_overwrites_existing_valid_cost(
    isolated_pipeline,
    installation_resource,
    valid_installation,
):

    pipeline, database_path = isolated_pipeline

    # STEP 1: Prepare the baseline installation records.

    baseline_1 = deepcopy(valid_installation)

    baseline_1["installation_id"] = "TEST001"
    baseline_1["location"] = "London"
    baseline_1["status"] = "Completed"
    baseline_1["installation_cost"] = 8500

    baseline_2 = deepcopy(valid_installation)

    baseline_2["installation_id"] = "TEST002"
    baseline_2["location"] = "Manchester"
    baseline_2["status"] = "Scheduled"
    baseline_2["installation_cost"] = 7200
    baseline_2["equipment"]["capacity_kw"] = 6

    baseline_records = [
        baseline_1,
        baseline_2,
    ]

    baseline_snapshot = deepcopy(baseline_records)

    # STEP 2: Establish the initial destination schema.

    load_records(
        pipeline,
        installation_resource,
        baseline_records,
        schema_contract="evolve",
    )

    # STEP 3: Capture the original destination schema.

    columns_before = get_destination_columns(
        database_path
    )

    loads_before = count_completed_loads(
        database_path
    )

    assert len(columns_before) == 8
    assert loads_before == 1

    # STEP 4: Capture the original business records.

    records_before = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert records_before == [
        ("TEST001", "London", "Completed", 8500),
        ("TEST002", "Manchester", "Scheduled", 7200),
    ]

    # STEP 5: Capture the original financial metrics.

    metrics_before = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            COUNT(*) FILTER (
                WHERE status = 'Completed'
            ),
            COUNT(installation_cost),
            SUM(installation_cost),
            AVG(installation_cost)
        FROM sandbox.installations
        """,
    )

    assert metrics_before == [
        (2, 2, 1, 2, 15700, 7850.0)
    ]

    # STEP 6: Capture original ingestion lineage.

    lineage_before = dict(
        query_database(
            database_path,
            """
            SELECT
                installation_id,
                _dlt_load_id
            FROM sandbox.installations
            """,
        )
    )

    # STEP 7: Prepare an incompatible update
    # for an existing installation.

    incoming = deepcopy(baseline_2)

    incoming["status"] = "Completed"
    incoming["installation_cost"] = "Unknown"

    incoming_snapshot = deepcopy(incoming)

    assert incoming["installation_id"] == "TEST002"
    assert incoming["installation_cost"] == "Unknown"

    assert baseline_2["installation_cost"] == 7200

    # STEP 8: Define the discard_value contract.

    discard_value_contract = {
        "tables": "freeze",
        "columns": "freeze",
        "data_type": "discard_value",
    }

    # STEP 9: Execute the merge operation.
    # The pipeline is expected to succeed.

    load_records(
        pipeline,
        installation_resource,
        [incoming],
        schema_contract=discard_value_contract,
    )

    # STEP 10: Verify that the destination schema
    # remains unchanged.

    columns_after = get_destination_columns(
        database_path
    )

    assert columns_after == columns_before
    assert len(columns_after) == 8

    assert (
        "installation_cost__v_text"
        not in columns_after
    )

    # STEP 11: Verify that the original numerical
    # destination data type remains unchanged.

    cost_type = query_database(
        database_path,
        """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = 'sandbox'
          AND table_name = 'installations'
          AND column_name = 'installation_cost'
        """,
    )

    assert cost_type == [("BIGINT",)]

    # STEP 12: Verify the final business records.

    records_after = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        ORDER BY installation_id
        """,
    )

    assert records_after == [
        ("TEST001", "London", "Completed", 8500),
        ("TEST002", "Manchester", "Completed", None),
    ]

    # STEP 13: Explicitly verify the known merge risk.

    updated_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            status,
            installation_cost,
            equipment__type,
            equipment__capacity_kw
        FROM sandbox.installations
        WHERE installation_id = 'TEST002'
        """,
    )

    assert updated_record == [
        (
            "TEST002",
            "Completed",
            None,
            "Air Source Heat Pump",
            6,
        )
    ]

    # The valid status update was accepted,
    # but the previously valid cost was overwritten.

    assert updated_record[0][1] == "Completed"
    assert updated_record[0][2] is None

    # STEP 14: Verify the unaffected installation.

    unaffected_record = query_database(
        database_path,
        """
        SELECT
            installation_id,
            location,
            status,
            installation_cost
        FROM sandbox.installations
        WHERE installation_id = 'TEST001'
        """,
    )

    assert unaffected_record == [
        ("TEST001", "London", "Completed", 8500)
    ]

    # STEP 15: Verify final business and financial metrics.

    metrics_after = query_database(
        database_path,
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT installation_id),
            COUNT(*) FILTER (
                WHERE status = 'Completed'
            ),
            COUNT(installation_cost),
            SUM(installation_cost),
            AVG(installation_cost)
        FROM sandbox.installations
        """,
    )

    assert metrics_after == [
        (2, 2, 2, 1, 8500, 8500.0)
    ]

    # STEP 16: Calculate the deterioration in
    # financial data completeness.

    total_before = metrics_before[0][0]
    total_after = metrics_after[0][0]

    known_costs_before = metrics_before[0][3]
    known_costs_after = metrics_after[0][3]

    completeness_before = (
        known_costs_before / total_before
    ) * 100

    completeness_after = (
        known_costs_after / total_after
    ) * 100

    assert completeness_before == pytest.approx(100.0)
    assert completeness_after == pytest.approx(50.0)

    completeness_change = (
        completeness_after - completeness_before
    )

    assert completeness_change == pytest.approx(-50.0)

    # STEP 17: Quantify the reduction in reported
    # known installation costs.

    total_cost_before = metrics_before[0][4]
    total_cost_after = metrics_after[0][4]

    reported_cost_reduction = (
        total_cost_before - total_cost_after
    )

    assert reported_cost_reduction == 7200

    percentage_reduction = (
        reported_cost_reduction / total_cost_before
    ) * 100

    assert percentage_reduction == pytest.approx(
        45.8598726
    )

    # STEP 18: Verify operational completion rates.

    completed_before = metrics_before[0][2]
    completed_after = metrics_after[0][2]

    completion_before = (
        completed_before / total_before
    ) * 100

    completion_after = (
        completed_after / total_after
    ) * 100

    assert completion_before == pytest.approx(50.0)
    assert completion_after == pytest.approx(100.0)

    # STEP 19: Verify successful ingestion history.

    loads_after = count_completed_loads(
        database_path
    )

    assert loads_after == loads_before + 1
    assert loads_after == 2

    # STEP 20: Verify ingestion lineage.

    lineage_after = dict(
        query_database(
            database_path,
            """
            SELECT
                installation_id,
                _dlt_load_id
            FROM sandbox.installations
            """,
        )
    )

    # Unaffected record retains its original lineage.

    assert (
        lineage_after["TEST001"]
        == lineage_before["TEST001"]
    )

    # Updated record belongs to a new ingestion load.

    assert (
        lineage_after["TEST002"]
        != lineage_before["TEST002"]
    )

    # STEP 21: Verify source record preservation.

    assert baseline_records == baseline_snapshot
    assert incoming == incoming_snapshot

    assert baseline_2["installation_cost"] == 7200
    assert incoming["installation_cost"] == "Unknown"
