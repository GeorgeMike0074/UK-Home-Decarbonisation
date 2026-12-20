
"""
GreenGrid installation business validation engine.

Provides reusable functions for validating individual
installation records, classifying incoming batches and
summarising business rule violations.
"""

import math

from collections import Counter
from copy import deepcopy

# ==================================================
# SECTION 1: Approved business values
# ==================================================

VALID_STATUSES = {
    "Scheduled",
    "Completed",
    "Delayed",
    "Cancelled",
    "In Progress",
}

VALID_EQUIPMENT_TYPES = {
    "Air Source Heat Pump",
    "Ground Source Heat Pump",
    "Water Source Heat Pump",
}

# ==================================================
# SECTION 2: Reusable validation helpers
# ==================================================

def is_non_empty_string(value):
    """Return True for a non-empty, non-whitespace string."""

    return (
        isinstance(value, str)
        and bool(value.strip())
    )

def is_valid_number(value):
    """Accept integers and finite floats, excluding Booleans."""

    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return True

    return (
        isinstance(value, float)
        and math.isfinite(value)
    )

def create_error(rule_id, field, message, value):
    """Create a structured business rule violation."""

    return {
        "rule_id": rule_id,
        "field": field,
        "message": message,
        "rejected_value": value,
    }

# ==================================================
# SECTION 3: Individual record validation
# ==================================================

def validate_installation(record):
    """
    Validate an individual installation record.

    Returns:
        A list of structured validation errors.
        An empty list indicates a valid record.
    """

    errors = []

    installation_id = record.get("installation_id")
    location = record.get("location")
    status = record.get("status")
    cost = record.get("installation_cost")
    equipment = record.get("equipment")

    if not isinstance(equipment, dict):
        equipment = {}

    equipment_type = equipment.get("type")
    capacity = equipment.get("capacity_kw")

    # DQ001: Mandatory installation ID

    if not is_non_empty_string(installation_id):

        errors.append(
            create_error(
                "DQ001",
                "installation_id",
                "Installation ID is missing or invalid",
                installation_id,
            )
        )

    # DQ002: Mandatory location

    if not is_non_empty_string(location):

        errors.append(
            create_error(
                "DQ002",
                "location",
                "Location is missing or invalid",
                location,
            )
        )

    # DQ003: Approved installation status

    if (
        not isinstance(status, str)
        or status not in VALID_STATUSES
    ):

        errors.append(
            create_error(
                "DQ003",
                "status",
                "Installation status is not approved",
                status,
            )
        )

    # DQ004: Numeric installation cost

    if not is_valid_number(cost):

        errors.append(
            create_error(
                "DQ004",
                "installation_cost",
                "Installation cost must be numeric",
                cost,
            )
        )

    # DQ005: Positive installation cost

    elif cost <= 0:

        errors.append(
            create_error(
                "DQ005",
                "installation_cost",
                "Installation cost must be positive",
                cost,
            )
        )

    # DQ006: Approved equipment type

    if (
        not isinstance(equipment_type, str)
        or equipment_type not in VALID_EQUIPMENT_TYPES
    ):

        errors.append(
            create_error(
                "DQ006",
                "equipment.type",
                "Equipment type is not approved",
                equipment_type,
            )
        )

    # DQ007: Positive numeric equipment capacity

    if (
        not is_valid_number(capacity)
        or capacity <= 0
    ):

        errors.append(
            create_error(
                "DQ007",
                "equipment.capacity_kw",
                "Equipment capacity must be positive and numeric",
                capacity,
            )
        )

    return errors

# ==================================================
# SECTION 4: Incoming batch validation
# ==================================================

def validate_batch(records):
    """
    Classify incoming installation records.

    Applies individual validation rules and rejects
    every occurrence of duplicate installation IDs.

    Returns:
        A tuple containing accepted records and
        quarantined records.
    """

    valid_records = []
    quarantined_records = []

    id_counts = Counter(
        record.get("installation_id")
        for record in records
        if is_non_empty_string(
            record.get("installation_id")
        )
    )

    for source_row_number, record in enumerate(
        records,
        start=1,
    ):

        errors = validate_installation(record)

        installation_id = record.get(
            "installation_id"
        )

        # DQ008: Duplicate installation IDs

        if (
            is_non_empty_string(installation_id)
            and id_counts[installation_id] > 1
        ):

            errors.append(
                create_error(
                    "DQ008",
                    "installation_id",
                    "Duplicate installation ID in incoming batch",
                    installation_id,
                )
            )

        # Classify the source record

        if errors:

            quarantined_records.append({
                "source_row_number": source_row_number,
                "installation_id": installation_id,
                "error_count": len(errors),
                "validation_errors": errors,
                "original_record": deepcopy(record),
            })

        else:

            valid_records.append(
                deepcopy(record)
            )

    return valid_records, quarantined_records

# ==================================================
# SECTION 5: Violation summarisation
# ==================================================

def summarise_violations(quarantined_records):
    """Return the number of violations for each rule."""

    violation_counts = Counter()

    for record in quarantined_records:

        for error in record["validation_errors"]:

            violation_counts[
                error["rule_id"]
            ] += 1

    return dict(
        sorted(violation_counts.items())
    )
