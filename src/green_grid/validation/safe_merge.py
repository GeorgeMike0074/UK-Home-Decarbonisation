
"""
GreenGrid safe merge decision engine.

Protects previously validated installation values,
classifies incoming changes and prepares audit datasets.
"""

import json

from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from green_grid.validation.installation_rules import (
    validate_installation,
    validate_batch,
)


# ==================================================
# SECTION 1: Recoverable business rules
# ==================================================

COST_RULES = {
    "DQ004",
    "DQ005",
}


# ==================================================
# SECTION 2: Prepare safe merge datasets
# ==================================================

def prepare_safe_updates(incoming, existing_records):
    """
    Evaluate incoming installation records against
    previously validated destination records.

    Args:
        incoming:
            A collection of incoming installation records.

        existing_records:
            A dictionary of existing installation records,
            keyed by installation ID.

    Returns:
        A dictionary containing approved updates,
        raw updates, audit records and quarantined updates.
    """

    batch_id = str(uuid4())

    processed_at = datetime.now(
        timezone.utc
    ).isoformat()

    accepted_updates = []
    raw_updates = []
    audit_records = []
    quarantined_updates = []

    # Validate the entire incoming batch.

    _, rejected_records = validate_batch(incoming)

    errors_by_row = {
        record["source_row_number"]:
            record["validation_errors"]
        for record in rejected_records
    }

    for row_number, record in enumerate(
        incoming,
        start=1,
    ):

        installation_id = record.get(
            "installation_id"
        )

        source_record_id = (
            f"{batch_id}:{row_number}"
        )

        previous = (
            existing_records.get(installation_id)
            if isinstance(installation_id, str)
            else None
        )

        errors = errors_by_row.get(
            row_number,
            [],
        )

        error_rules = {
            error["rule_id"]
            for error in errors
        }

        candidate = deepcopy(record)

        final_record = None

        preserved_fields = []

        # Preserve the original incoming payload.

        raw_updates.append({
            "source_record_id": source_record_id,
            "batch_id": batch_id,
            "source_row_number": row_number,
            "original_payload": json.dumps(record),
            "received_at": processed_at,
        })

        # CASE 1: Fully valid record.

        if not errors:

            decision = (
                "UPDATE_ACCEPTED"
                if previous is not None
                else "INSERT_ACCEPTED"
            )

            final_record = candidate

            reason = (
                "All business rules satisfied"
            )

        # CASE 2: Existing record with cost-only errors.

        elif (
            previous is not None
            and error_rules.issubset(COST_RULES)
        ):

            candidate["installation_cost"] = (
                previous["installation_cost"]
            )

            remaining_errors = validate_installation(
                candidate
            )

            if not remaining_errors:

                decision = "PARTIAL_UPDATE"

                final_record = candidate

                preserved_fields.append(
                    "installation_cost"
                )

                reason = (
                    "Invalid incoming cost rejected; "
                    "previous valid cost preserved"
                )

            else:

                decision = "REJECTED"

                reason = (
                    "Candidate failed revalidation"
                )

        # CASE 3: Other invalid updates or inserts.

        else:

            decision = "REJECTED"

            reason = (
                "Record failed business validation "
                "and is not eligible for partial acceptance"
            )

        # Prepare approved records for ingestion.

        if final_record is not None:

            accepted_updates.append(
                final_record
            )

        # Preserve invalid changes for investigation.

        if errors:

            quarantined_updates.append({
                "source_record_id": source_record_id,
                "batch_id": batch_id,
                "installation_id": installation_id,
                "decision": decision,
                "error_count": len(errors),
                "validation_errors": json.dumps(errors),
                "original_payload": json.dumps(record),
                "resolution_status": "Pending",
                "quarantined_at": processed_at,
            })

        # Determine the effective destination record.

        effective_record = (
            final_record
            if final_record is not None
            else previous
        )

        # Record before-and-after audit information.

        audit_records.append({
            "source_record_id": source_record_id,
            "batch_id": batch_id,
            "installation_id": installation_id,
            "decision": decision,
            "reason": reason,
            "preserved_fields": json.dumps(
                preserved_fields
            ),
            "error_rules": json.dumps(
                sorted(error_rules)
            ),
            "previous_cost": (
                previous["installation_cost"]
                if previous is not None
                else None
            ),
            "incoming_cost": json.dumps(
                record.get("installation_cost")
            ),
            "final_cost": (
                effective_record["installation_cost"]
                if effective_record is not None
                else None
            ),
            "previous_status": (
                previous["status"]
                if previous is not None
                else None
            ),
            "incoming_status": record.get("status"),
            "final_status": (
                effective_record["status"]
                if effective_record is not None
                else None
            ),
            "processed_at": processed_at,
        })

    return {
        "accepted_updates": accepted_updates,
        "raw_updates": raw_updates,
        "audit_records": audit_records,
        "quarantined_updates": quarantined_updates,
    }
