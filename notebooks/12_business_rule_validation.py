
import json
import math

from collections import Counter
from copy import deepcopy


# ==================================================
# SECTION 1: Define approved business values
# ==================================================

VALID_STATUSES = {
    "Scheduled",
    "Completed",
    "Delayed",
    "Cancelled",
    "In Progress"
}

VALID_EQUIPMENT_TYPES = {
    "Air Source Heat Pump",
    "Ground Source Heat Pump",
    "Water Source Heat Pump"
}


# ==================================================
# SECTION 2: Define synthetic source records
# ==================================================

def make_installation(
    installation_id,
    location="London",
    status="Scheduled",
    installation_cost=8500,
    equipment_type="Air Source Heat Pump",
    capacity_kw=8
):

    return {
        "installation_id": installation_id,
        "location": location,
        "status": status,
        "installation_cost": installation_cost,
        "equipment": {
            "type": equipment_type,
            "capacity_kw": capacity_kw
        }
    }


installations = [

    # Valid records
    make_installation(
        "DQTEST001",
        status="Completed"
    ),

    make_installation(
        "DQTEST002",
        location="Manchester",
        installation_cost=7200
    ),

    # Negative installation cost
    make_installation(
        "DQTEST003",
        installation_cost=-9100
    ),

    # Incompatible installation cost
    make_installation(
        "DQTEST004",
        installation_cost="Unknown"
    ),

    # Invalid installation status
    make_installation(
        "DQTEST005",
        status="Finished"
    ),

    # Missing installation ID
    make_installation(None),

    # Invalid equipment capacity
    make_installation(
        "DQTEST007",
        capacity_kw=0
    ),

    # Missing location
    make_installation(
        "DQTEST008",
        location=""
    ),

    # Invalid equipment type
    make_installation(
        "DQTEST009",
        equipment_type="Unknown Equipment"
    ),

    # Multiple business rule violations
    make_installation(
        "DQTEST010",
        location=None,
        status="Invalid",
        installation_cost=-500,
        capacity_kw=-2
    ),

    # Duplicate installation IDs
    make_installation(
        "DQTEST011",
        location="Bristol"
    ),

    make_installation(
        "DQTEST011",
        location="Leeds"
    ),

    # Valid installation
    make_installation(
        "DQTEST012",
        location="Birmingham",
        installation_cost=9100,
        equipment_type="Ground Source Heat Pump",
        capacity_kw=12
    )
]


# ==================================================
# SECTION 3: Create reusable validation helpers
# ==================================================

def is_non_empty_string(value):

    return (
        isinstance(value, str)
        and bool(value.strip())
    )


def is_valid_number(value):

    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return True

    return (
        isinstance(value, float)
        and math.isfinite(value)
    )


def create_error(rule_id, field, message, value):

    return {
        "rule_id": rule_id,
        "field": field,
        "message": message,
        "rejected_value": value
    }


# ==================================================
# SECTION 4: Validate individual records
# ==================================================

def validate_installation(record):

    errors = []

    installation_id = record.get(
        "installation_id"
    )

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
                installation_id
            )
        )


    # DQ002: Mandatory location

    if not is_non_empty_string(location):

        errors.append(
            create_error(
                "DQ002",
                "location",
                "Location is missing or invalid",
                location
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
                status
            )
        )


    # DQ004: Numeric installation cost

    if not is_valid_number(cost):

        errors.append(
            create_error(
                "DQ004",
                "installation_cost",
                "Installation cost must be numeric",
                cost
            )
        )


    # DQ005: Positive installation cost

    elif cost <= 0:

        errors.append(
            create_error(
                "DQ005",
                "installation_cost",
                "Installation cost must be positive",
                cost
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
                equipment_type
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
                capacity
            )
        )

    return errors


# ==================================================
# SECTION 5: Validate the entire incoming batch
# ==================================================

def validate_batch(records):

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
        start=1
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
                    installation_id
                )
            )


        # Classify the source record

        if errors:

            quarantined_records.append({
                "source_row_number": source_row_number,
                "installation_id": installation_id,
                "error_count": len(errors),
                "validation_errors": errors,
                "original_record": deepcopy(record)
            })

        else:

            valid_records.append(
                deepcopy(record)
            )

    return valid_records, quarantined_records


# ==================================================
# SECTION 6: Summarise rule violations
# ==================================================

def summarise_violations(quarantined_records):

    violation_counts = Counter()

    for record in quarantined_records:

        for error in record["validation_errors"]:

            violation_counts[
                error["rule_id"]
            ] += 1

    return dict(
        sorted(violation_counts.items())
    )


# ==================================================
# SECTION 7: Display validation results
# ==================================================

def display_results(
    records,
    valid_records,
    quarantined_records
):

    total = len(records)

    accepted = len(valid_records)

    rejected = len(quarantined_records)

    acceptance_rate = (
        accepted / total * 100
        if total else 0
    )

    rejection_rate = (
        rejected / total * 100
        if total else 0
    )

    print("\nData quality summary:")

    print("Incoming records:", total)

    print("Accepted records:", accepted)

    print("Quarantined records:", rejected)

    print(f"Acceptance rate: {acceptance_rate:.2f}%")

    print(f"Rejection rate: {rejection_rate:.2f}%")

    print("\nAccepted installation IDs:")

    for record in valid_records:

        print(record["installation_id"])

    print("\nQuarantined records:")

    for record in quarantined_records:

        print(
            "\nSource row:",
            record["source_row_number"]
        )

        print(
            "Installation ID:",
            record["installation_id"]
        )

        print(
            "Error count:",
            record["error_count"]
        )

        for error in record["validation_errors"]:

            print(
                f"  {error['rule_id']}: "
                f"{error['message']} "
                f"| Value: {error['rejected_value']!r}"
            )

    print("\nRule violation summary:")

    violation_counts = summarise_violations(
        quarantined_records
    )

    print(
        json.dumps(
            violation_counts,
            indent=4
        )
    )

    print(
        "Total rule violations:",
        sum(violation_counts.values())
    )


# ==================================================
# SECTION 8: Automated validation assertions
# ==================================================

def verify_results(
    original_records,
    valid_records,
    quarantined_records
):

    print("\nRunning validation engine checks:")

    assert len(original_records) == 13

    assert len(valid_records) == 3

    assert len(quarantined_records) == 10

    print("PASS: Expected record counts confirmed.")

    assert len(original_records) == (
        len(valid_records)
        + len(quarantined_records)
    )

    print("PASS: All source records accounted for.")

    accepted_ids = {
        record["installation_id"]
        for record in valid_records
    }

    assert accepted_ids == {
        "DQTEST001",
        "DQTEST002",
        "DQTEST012"
    }

    print("PASS: Correct installations accepted.")

    assert len(accepted_ids) == len(valid_records)

    print("PASS: Accepted installation IDs are unique.")

    expected_violations = {
        "DQ001": 1,
        "DQ002": 2,
        "DQ003": 2,
        "DQ004": 1,
        "DQ005": 2,
        "DQ006": 1,
        "DQ007": 2,
        "DQ008": 2
    }

    actual_violations = summarise_violations(
        quarantined_records
    )

    assert actual_violations == expected_violations

    print("PASS: All expected rule violations detected.")

    multiple_errors = [
        record
        for record in quarantined_records
        if record["installation_id"] == "DQTEST010"
    ]

    assert len(multiple_errors) == 1

    assert multiple_errors[0]["error_count"] == 4

    print("PASS: Multiple violations captured.")

    duplicates = [
        record
        for record in quarantined_records
        if record["installation_id"] == "DQTEST011"
    ]

    assert len(duplicates) == 2

    print("PASS: Both duplicate records quarantined.")

    for record in quarantined_records:

        source_index = (
            record["source_row_number"] - 1
        )

        assert record["original_record"] == (
            original_records[source_index]
        )

    print("PASS: Original rejected payloads preserved.")

    assert not any(
        validate_installation(record)
        for record in valid_records
    )

    print("PASS: Accepted records satisfy business rules.")


# ==================================================
# SECTION 9: Execute the controlled experiment
# ==================================================

if __name__ == "__main__":

    print("\nStarting business rule validation experiment.")

    original_snapshot = deepcopy(installations)

    valid_records, quarantined_records = (
        validate_batch(installations)
    )

    display_results(
        installations,
        valid_records,
        quarantined_records
    )

    verify_results(
        installations,
        valid_records,
        quarantined_records
    )

    assert installations == original_snapshot

    print("PASS: Original source data was not modified.")

    print("\nExperiment 5D.1 completed successfully.")
