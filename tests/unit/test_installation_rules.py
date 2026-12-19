
import pytest

from copy import deepcopy

from green_grid.validation.installation_rules import (
    is_non_empty_string,
    is_valid_number,
    validate_installation,
    validate_batch,
    summarise_violations,
)


# ==================================================
# SECTION 1: Valid installation records
# ==================================================

def test_valid_installation(valid_installation):

    assert validate_installation(
        valid_installation
    ) == []


# ==================================================
# SECTION 2: String validation helper
# ==================================================

@pytest.mark.parametrize(
    "value, expected",
    [
        ("INS001", True),
        ("London", True),
        ("", False),
        ("   ", False),
        (None, False),
        (123, False),
        (True, False),
    ],
)
def test_non_empty_string(value, expected):

    assert is_non_empty_string(value) is expected


# ==================================================
# SECTION 3: Numeric validation helper
# ==================================================

@pytest.mark.parametrize(
    "value, expected",
    [
        (8500, True),
        (8500.50, True),
        (0, True),
        (-500, True),
        (True, False),
        (False, False),
        ("8500", False),
        ("Unknown", False),
        (None, False),
        (float("nan"), False),
        (float("inf"), False),
        (float("-inf"), False),
    ],
)
def test_numeric_validation(value, expected):

    assert is_valid_number(value) is expected


# ==================================================
# SECTION 4: DQ001 - Installation ID
# ==================================================

@pytest.mark.parametrize(
    "invalid_id",
    [None, "", "   ", 123, True],
)
def test_invalid_installation_id(
    valid_installation,
    invalid_id,
):

    valid_installation["installation_id"] = invalid_id

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ001"
    assert errors[0]["field"] == "installation_id"


# ==================================================
# SECTION 5: DQ002 - Location
# ==================================================

@pytest.mark.parametrize(
    "invalid_location",
    [None, "", "   ", 123, True],
)
def test_invalid_location(
    valid_installation,
    invalid_location,
):

    valid_installation["location"] = invalid_location

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ002"
    assert errors[0]["field"] == "location"


# ==================================================
# SECTION 6: DQ003 - Installation status
# ==================================================

@pytest.mark.parametrize(
    "status",
    [
        "Scheduled",
        "Completed",
        "Delayed",
        "Cancelled",
        "In Progress",
    ],
)
def test_approved_statuses(
    valid_installation,
    status,
):

    valid_installation["status"] = status

    assert validate_installation(
        valid_installation
    ) == []


@pytest.mark.parametrize(
    "status",
    ["Finished", "Unknown", "", None, 123, []],
)
def test_invalid_statuses(
    valid_installation,
    status,
):

    valid_installation["status"] = status

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ003"
    assert errors[0]["field"] == "status"


# ==================================================
# SECTION 7: DQ004 - Numeric installation cost
# ==================================================

@pytest.mark.parametrize(
    "cost",
    [
        "Unknown",
        "8500",
        None,
        True,
        False,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_invalid_cost_type(
    valid_installation,
    cost,
):

    valid_installation["installation_cost"] = cost

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ004"
    assert errors[0]["field"] == "installation_cost"


# ==================================================
# SECTION 8: DQ005 - Positive installation cost
# ==================================================

@pytest.mark.parametrize(
    "cost",
    [0, -1, -500, -0.01],
)
def test_non_positive_cost(
    valid_installation,
    cost,
):

    valid_installation["installation_cost"] = cost

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ005"


@pytest.mark.parametrize(
    "cost",
    [0.01, 1, 8500, 8500.50],
)
def test_positive_cost(
    valid_installation,
    cost,
):

    valid_installation["installation_cost"] = cost

    assert validate_installation(
        valid_installation
    ) == []


# ==================================================
# SECTION 9: DQ006 - Equipment type
# ==================================================

@pytest.mark.parametrize(
    "equipment_type",
    [
        "Air Source Heat Pump",
        "Ground Source Heat Pump",
        "Water Source Heat Pump",
    ],
)
def test_approved_equipment_type(
    valid_installation,
    equipment_type,
):

    valid_installation["equipment"]["type"] = (
        equipment_type
    )

    assert validate_installation(
        valid_installation
    ) == []


@pytest.mark.parametrize(
    "equipment_type",
    ["Unknown", "", None, 123, []],
)
def test_invalid_equipment_type(
    valid_installation,
    equipment_type,
):

    valid_installation["equipment"]["type"] = (
        equipment_type
    )

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ006"


# ==================================================
# SECTION 10: DQ007 - Equipment capacity
# ==================================================

@pytest.mark.parametrize(
    "capacity",
    [
        0,
        -1,
        -8,
        None,
        "Unknown",
        "8",
        True,
        False,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_invalid_equipment_capacity(
    valid_installation,
    capacity,
):

    valid_installation["equipment"]["capacity_kw"] = (
        capacity
    )

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 1
    assert errors[0]["rule_id"] == "DQ007"


@pytest.mark.parametrize(
    "capacity",
    [0.1, 6, 8, 12.5],
)
def test_positive_equipment_capacity(
    valid_installation,
    capacity,
):

    valid_installation["equipment"]["capacity_kw"] = (
        capacity
    )

    assert validate_installation(
        valid_installation
    ) == []


# ==================================================
# SECTION 11: Missing or malformed equipment
# ==================================================

@pytest.mark.parametrize(
    "equipment",
    [None, {}, [], "Unknown", 123],
)
def test_malformed_equipment(
    valid_installation,
    equipment,
):

    valid_installation["equipment"] = equipment

    errors = validate_installation(
        valid_installation
    )

    assert {
        error["rule_id"]
        for error in errors
    } == {
        "DQ006",
        "DQ007",
    }


def test_missing_equipment_key(valid_installation):

    del valid_installation["equipment"]

    errors = validate_installation(
        valid_installation
    )

    assert {
        error["rule_id"]
        for error in errors
    } == {
        "DQ006",
        "DQ007",
    }


# ==================================================
# SECTION 12: DQ008 - Duplicate installation IDs
# ==================================================

def test_duplicate_installation_ids(
    valid_installation,
):

    first_record = deepcopy(valid_installation)
    second_record = deepcopy(valid_installation)

    second_record["location"] = "Manchester"

    valid, quarantined = validate_batch([
        first_record,
        second_record,
    ])

    assert len(valid) == 0
    assert len(quarantined) == 2

    for record in quarantined:

        assert record["error_count"] == 1

        assert record["validation_errors"][0][
            "rule_id"
        ] == "DQ008"


def test_unique_installation_ids(
    valid_installation,
):

    first_record = deepcopy(valid_installation)
    second_record = deepcopy(valid_installation)

    second_record["installation_id"] = "TEST002"

    valid, quarantined = validate_batch([
        first_record,
        second_record,
    ])

    assert len(valid) == 2
    assert quarantined == []


# ==================================================
# SECTION 13: Multiple rule violations
# ==================================================

def test_multiple_rule_violations(
    valid_installation,
):

    valid_installation["location"] = None
    valid_installation["status"] = "Finished"
    valid_installation["installation_cost"] = -500
    valid_installation["equipment"]["capacity_kw"] = 0

    errors = validate_installation(
        valid_installation
    )

    assert len(errors) == 4

    assert {
        error["rule_id"]
        for error in errors
    } == {
        "DQ002",
        "DQ003",
        "DQ005",
        "DQ007",
    }


# ==================================================
# SECTION 14: Empty batch handling
# ==================================================

def test_empty_batch():

    valid, quarantined = validate_batch([])

    assert valid == []
    assert quarantined == []


def test_empty_violation_summary():

    assert summarise_violations([]) == {}


# ==================================================
# SECTION 15: Source data preservation
# ==================================================

def test_batch_does_not_modify_source(
    valid_installation,
):

    records = [valid_installation]

    snapshot = deepcopy(records)

    validate_batch(records)

    assert records == snapshot


def test_accepted_record_is_independent(
    valid_installation,
):

    records = [valid_installation]

    valid, _ = validate_batch(records)

    valid[0]["equipment"]["capacity_kw"] = 20

    assert records[0]["equipment"]["capacity_kw"] == 8


def test_quarantined_payload_is_independent(
    valid_installation,
):

    valid_installation["installation_cost"] = -500

    records = [valid_installation]

    _, quarantined = validate_batch(records)

    quarantined[0]["original_record"][
        "equipment"
    ]["capacity_kw"] = 20

    assert records[0]["equipment"]["capacity_kw"] == 8


# ==================================================
# SECTION 16: Batch reconciliation
# ==================================================

def test_batch_reconciliation(valid_installation):

    valid_record = deepcopy(valid_installation)

    invalid_record = deepcopy(valid_installation)

    invalid_record["installation_id"] = "TEST002"
    invalid_record["installation_cost"] = -500

    records = [
        valid_record,
        invalid_record,
    ]

    valid, quarantined = validate_batch(records)

    assert len(records) == (
        len(valid) + len(quarantined)
    )

    assert len(valid) == 1
    assert len(quarantined) == 1

    assert quarantined[0]["source_row_number"] == 2

    assert summarise_violations(
        quarantined
    ) == {
        "DQ005": 1,
    }
