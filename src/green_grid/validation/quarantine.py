
import json

from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from green_grid.validation.installation_rules import (
    validate_batch,
    summarise_violations,
)


# ==================================================
# SECTION 1: Batch metadata
# ==================================================

def create_batch_metadata(
    batch_id=None,
    received_at=None,
    source_system="synthetic_installation_system",
):

    return {
        "batch_id": (
            batch_id
            if batch_id is not None
            else str(uuid4())
        ),
        "received_at": (
            received_at
            if received_at is not None
            else datetime.now(timezone.utc).isoformat()
        ),
        "source_system": source_system,
        "validation_rule_version": "1.0",
    }


# ==================================================
# SECTION 2: Source record identification
# ==================================================

def create_source_record_id(
    batch_id,
    source_row_number,
):

    return f"{batch_id}:{source_row_number}"


# ==================================================
# SECTION 3: Prepare persistent quality datasets
# ==================================================

def prepare_datasets(records, metadata=None):

    if metadata is None:
        metadata = create_batch_metadata()

    metadata = deepcopy(metadata)

    records = list(records)

    valid_records, rejected_records = validate_batch(
        records
    )

    rejected_by_row = {
        record["source_row_number"]: record
        for record in rejected_records
    }

    raw_installations = []

    accepted_installations = []

    quarantined_installations = []

    validation_errors = []

    batch_id = metadata["batch_id"]

    received_at = metadata["received_at"]

    for row_number, record in enumerate(
        records,
        start=1,
    ):

        source_record_id = create_source_record_id(
            batch_id,
            row_number,
        )

        installation_id = record.get(
            "installation_id"
        )

        original_payload = json.dumps(record)

        rejected = rejected_by_row.get(
            row_number
        )

        validation_status = (
            "REJECTED"
            if rejected is not None
            else "ACCEPTED"
        )

        # Preserve every source record.

        raw_installations.append({
            "source_record_id": source_record_id,
            "batch_id": batch_id,
            "source_row_number": row_number,
            "installation_id": installation_id,
            "received_at": received_at,
            "validation_status": validation_status,
            "original_payload": original_payload,
        })

        # Prepare accepted installations.

        if rejected is None:

            accepted_installations.append({
                **deepcopy(record),
                "source_record_id": source_record_id,
                "batch_id": batch_id,
                "validated_at": received_at,
            })

            continue

        # Prepare rejected installations.

        quarantine_id = f"Q:{source_record_id}"

        quarantined_installations.append({
            "quarantine_id": quarantine_id,
            "source_record_id": source_record_id,
            "batch_id": batch_id,
            "source_row_number": row_number,
            "installation_id": installation_id,
            "error_count": rejected["error_count"],
            "quarantined_at": received_at,
            "resolution_status": "Pending",
            "original_payload": original_payload,
        })

        # Store individual rule violations.

        for error_number, error in enumerate(
            rejected["validation_errors"],
            start=1,
        ):

            validation_errors.append({
                "error_id": (
                    f"{quarantine_id}:{error_number}"
                ),
                "quarantine_id": quarantine_id,
                "source_record_id": source_record_id,
                "batch_id": batch_id,
                "rule_id": error["rule_id"],
                "field": error["field"],
                "message": error["message"],
                "rejected_value": json.dumps(
                    error["rejected_value"]
                ),
                "detected_at": received_at,
            })

    # ==================================================
    # SECTION 4: Batch quality metrics
    # ==================================================

    source_count = len(records)

    accepted_count = len(accepted_installations)

    rejected_count = len(quarantined_installations)

    violation_count = len(validation_errors)

    if source_count > 0:

        acceptance_rate = (
            accepted_count / source_count
        ) * 100

        rejection_rate = (
            rejected_count / source_count
        ) * 100

    else:

        acceptance_rate = 0.0

        rejection_rate = 0.0

    reconciled = (
        source_count
        == accepted_count + rejected_count
        and accepted_count == len(valid_records)
    )

    batch_audit = [{
        **metadata,
        "source_count": source_count,
        "accepted_count": accepted_count,
        "rejected_count": rejected_count,
        "violation_count": violation_count,
        "acceptance_rate": acceptance_rate,
        "rejection_rate": rejection_rate,
        "reconciliation_status": (
            "Passed" if reconciled else "Failed"
        ),
        "rule_violation_summary": json.dumps(
            summarise_violations(rejected_records)
        ),
    }]

    return {
        "raw_installations": raw_installations,
        "installations": accepted_installations,
        "quarantined_installations": (
            quarantined_installations
        ),
        "validation_errors": validation_errors,
        "batch_audit": batch_audit,
    }
