
import json

import pytest

from collections import Counter
from copy import deepcopy

from green_grid.validation.safe_merge import (
    prepare_safe_updates,
)

from green_grid.validation.installation_rules import (
    validate_installation,
)


# ==================================================
# SECTION 1: Valid inserts and updates
# ==================================================

def test_valid_new_installation(valid_installation):

    result = prepare_safe_updates(
        [valid_installation],
        {},
    )

    assert len(result["accepted_updates"]) == 1

    assert result["accepted_updates"][0] == (
        valid_installation
    )

    assert result["audit_records"][0]["decision"] == (
        "INSERT_ACCEPTED"
    )

    assert result["quarantined_updates"] == []


def test_valid_existing_update(valid_installation):

    previous = deepcopy(valid_installation)

    incoming = deepcopy(valid_installation)

    incoming["installation_cost"] = 9500

    existing = {
        previous["installation_id"]: previous,
    }

    result = prepare_safe_updates(
        [incoming],
        existing,
    )

    assert result["accepted_updates"][0][
        "installation_cost"
    ] == 9500

    audit = result["audit_records"][0]

    assert audit["decision"] == "UPDATE_ACCEPTED"

    assert audit["previous_cost"] == 8500

    assert audit["final_cost"] == 9500


# ==================================================
# SECTION 2: Protect previously valid costs
# ==================================================

@pytest.mark.parametrize(
    "invalid_cost",
    [
        "Unknown",
        "8500",
        None,
        True,
        -500,
        0,
    ],
)
def test_invalid_cost_preserves_previous_value(
    valid_installation,
    invalid_cost,
):

    previous = deepcopy(valid_installation)

    previous["status"] = "Scheduled"

    incoming = deepcopy(valid_installation)

    incoming["installation_cost"] = invalid_cost

    incoming["status"] = "Completed"

    existing = {
        previous["installation_id"]: previous,
    }

    result = prepare_safe_updates(
        [incoming],
        existing,
    )

    assert len(result["accepted_updates"]) == 1

    accepted = result["accepted_updates"][0]

    assert accepted["installation_cost"] == 8500

    assert accepted["status"] == "Completed"

    assert validate_installation(accepted) == []

    audit = result["audit_records"][0]

    assert audit["decision"] == "PARTIAL_UPDATE"

    assert audit["previous_cost"] == 8500

    assert audit["final_cost"] == 8500

    assert json.loads(
        audit["preserved_fields"]
    ) == ["installation_cost"]

    assert len(result["quarantined_updates"]) == 1

    assert json.loads(
        result["quarantined_updates"][0][
            "original_payload"
        ]
    ) == incoming


# ==================================================
# SECTION 3: Reject invalid new installations
# ==================================================

@pytest.mark.parametrize(
    "invalid_cost",
    ["Unknown", None, -500, 0, True],
)
def test_invalid_new_installation(
    valid_installation,
    invalid_cost,
):

    valid_installation["installation_cost"] = (
        invalid_cost
    )

    result = prepare_safe_updates(
        [valid_installation],
        {},
    )

    assert result["accepted_updates"] == []

    assert len(result["quarantined_updates"]) == 1

    audit = result["audit_records"][0]

    assert audit["decision"] == "REJECTED"

    assert audit["previous_cost"] is None

    assert audit["final_cost"] is None


# ==================================================
# SECTION 4: Reject non-recoverable errors
# ==================================================

def test_invalid_status_rejects_entire_update(
    valid_installation,
):

    previous = deepcopy(valid_installation)

    incoming = deepcopy(valid_installation)

    incoming["status"] = "Finished"

    incoming["installation_cost"] = 9500

    result = prepare_safe_updates(
        [incoming],
        {previous["installation_id"]: previous},
    )

    assert result["accepted_updates"] == []

    audit = result["audit_records"][0]

    assert audit["decision"] == "REJECTED"

    assert audit["final_cost"] == 8500

    assert audit["final_status"] == "Completed"

    assert json.loads(
        audit["error_rules"]
    ) == ["DQ003"]


def test_multiple_errors_prevent_partial_update(
    valid_installation,
):

    previous = deepcopy(valid_installation)

    incoming = deepcopy(valid_installation)

    incoming["installation_cost"] = "Unknown"

    incoming["status"] = "Finished"

    result = prepare_safe_updates(
        [incoming],
        {previous["installation_id"]: previous},
    )

    assert result["accepted_updates"] == []

    audit = result["audit_records"][0]

    assert audit["decision"] == "REJECTED"

    assert json.loads(
        audit["error_rules"]
    ) == ["DQ003", "DQ004"]


# ==================================================
# SECTION 5: Recovery must pass revalidation
# ==================================================

@pytest.mark.parametrize(
    "previous_cost",
    [None, -500, 0, "Unknown"],
)
def test_invalid_previous_cost_rejects_recovery(
    valid_installation,
    previous_cost,
):

    previous = deepcopy(valid_installation)

    previous["installation_cost"] = previous_cost

    incoming = deepcopy(valid_installation)

    incoming["installation_cost"] = "Unknown"

    result = prepare_safe_updates(
        [incoming],
        {previous["installation_id"]: previous},
    )

    assert result["accepted_updates"] == []

    audit = result["audit_records"][0]

    assert audit["decision"] == "REJECTED"

    assert audit["reason"] == (
        "Candidate failed revalidation"
    )

    assert audit["final_cost"] == previous_cost


# ==================================================
# SECTION 6: Duplicate incoming IDs
# ==================================================

def test_duplicate_updates_are_rejected(
    valid_installation,
):

    previous = deepcopy(valid_installation)

    first = deepcopy(valid_installation)

    second = deepcopy(valid_installation)

    first["installation_cost"] = 9000

    second["installation_cost"] = 9500

    result = prepare_safe_updates(
        [first, second],
        {previous["installation_id"]: previous},
    )

    assert result["accepted_updates"] == []

    assert len(result["quarantined_updates"]) == 2

    for audit in result["audit_records"]:

        assert audit["decision"] == "REJECTED"

        assert json.loads(
            audit["error_rules"]
        ) == ["DQ008"]

        assert audit["final_cost"] == 8500


# ==================================================
# SECTION 7: Invalid installation identifier
# ==================================================

def test_missing_installation_id(valid_installation):

    valid_installation["installation_id"] = None

    result = prepare_safe_updates(
        [valid_installation],
        {},
    )

    assert result["accepted_updates"] == []

    audit = result["audit_records"][0]

    assert audit["decision"] == "REJECTED"

    assert json.loads(
        audit["error_rules"]
    ) == ["DQ001"]


# ==================================================
# SECTION 8: Empty batch
# ==================================================

def test_empty_incoming_batch():

    result = prepare_safe_updates([], {})

    assert result == {
        "accepted_updates": [],
        "raw_updates": [],
        "audit_records": [],
        "quarantined_updates": [],
    }


# ==================================================
# SECTION 9: Source and destination preservation
# ==================================================

def test_input_records_remain_unchanged(
    valid_installation,
):

    previous = deepcopy(valid_installation)

    incoming = deepcopy(valid_installation)

    incoming["installation_cost"] = "Unknown"

    incoming_records = [incoming]

    existing_records = {
        previous["installation_id"]: previous,
    }

    incoming_snapshot = deepcopy(incoming_records)

    existing_snapshot = deepcopy(existing_records)

    result = prepare_safe_updates(
        incoming_records,
        existing_records,
    )

    assert incoming_records == incoming_snapshot

    assert existing_records == existing_snapshot

    # Confirm nested output objects are independent.

    result["accepted_updates"][0][
        "equipment"
    ]["capacity_kw"] = 20

    assert incoming_records == incoming_snapshot

    assert existing_records == existing_snapshot


# ==================================================
# SECTION 10: Audit reconciliation
# ==================================================

def test_audit_reconciliation(valid_installation):

    previous = deepcopy(valid_installation)

    first = deepcopy(valid_installation)

    first["installation_cost"] = "Unknown"

    second = deepcopy(valid_installation)

    second["installation_id"] = "TEST002"

    third = deepcopy(valid_installation)

    third["installation_id"] = "TEST003"

    third["status"] = "Finished"

    incoming = [first, second, third]

    result = prepare_safe_updates(
        incoming,
        {previous["installation_id"]: previous},
    )

    raw = result["raw_updates"]

    audit = result["audit_records"]

    quarantine = result["quarantined_updates"]

    assert len(raw) == 3

    assert len(audit) == 3

    assert len(quarantine) == 2

    assert len(result["accepted_updates"]) == 2

    raw_ids = {
        record["source_record_id"]
        for record in raw
    }

    audit_ids = {
        record["source_record_id"]
        for record in audit
    }

    quarantine_ids = {
        record["source_record_id"]
        for record in quarantine
    }

    assert len(raw_ids) == len(raw)

    assert len(audit_ids) == len(audit)

    assert raw_ids == audit_ids

    assert quarantine_ids.issubset(raw_ids)

    assert len(quarantine_ids) == len(quarantine)

    assert len({
        record["batch_id"]
        for record in raw + audit + quarantine
    }) == 1

    for record in raw:

        source_index = record["source_row_number"] - 1

        assert json.loads(
            record["original_payload"]
        ) == incoming[source_index]

    assert Counter(
        record["decision"]
        for record in audit
    ) == {
        "PARTIAL_UPDATE": 1,
        "INSERT_ACCEPTED": 1,
        "REJECTED": 1,
    }


# ==================================================
# SECTION 11: Original financial regression scenario
# ==================================================

def test_original_safe_merge_business_results(
    valid_installation,
):

    def make_record(
        installation_id,
        location,
        cost,
        status="Scheduled",
    ):

        record = deepcopy(valid_installation)

        record.update({
            "installation_id": installation_id,
            "location": location,
            "installation_cost": cost,
            "status": status,
        })

        return record

    baseline = [
        make_record("SAFE001", "London", 7200),
        make_record("SAFE002", "Manchester", 8500),
        make_record("SAFE003", "Birmingham", 9100),
        make_record("SAFE004", "Leeds", 7800),
    ]

    incoming = [
        make_record(
            "SAFE001", "London",
            "Unknown", "Completed",
        ),
        make_record(
            "SAFE002", "Manchester",
            -500, "Completed",
        ),
        make_record(
            "SAFE003", "Birmingham",
            9500, "Completed",
        ),
        make_record(
            "SAFE004", "Leeds",
            8000, "Finished",
        ),
        make_record("SAFE005", "Bristol", 8200),
        make_record("SAFE006", "Nottingham", "Unknown"),
    ]

    existing = {
        record["installation_id"]: record
        for record in baseline
    }

    result = prepare_safe_updates(
        incoming,
        existing,
    )

    # Simulate the expected current-state merge.

    final = deepcopy(existing)

    for record in result["accepted_updates"]:

        final[record["installation_id"]] = record

    assert len(final) == 5

    assert final["SAFE001"]["installation_cost"] == 7200

    assert final["SAFE002"]["installation_cost"] == 8500

    assert final["SAFE003"]["installation_cost"] == 9500

    assert final["SAFE004"] == existing["SAFE004"]

    assert final["SAFE005"]["installation_cost"] == 8200

    assert "SAFE006" not in final

    before_cost = sum(
        record["installation_cost"]
        for record in existing.values()
    )

    after_cost = sum(
        record["installation_cost"]
        for record in final.values()
    )

    assert before_cost == 32600

    assert after_cost == 41200

    assert after_cost - before_cost == 8600

    assert sum(
        record["status"] == "Completed"
        for record in final.values()
    ) == 3

    assert all(
        not validate_installation(record)
        for record in final.values()
    )

    assert len(result["accepted_updates"]) == 4

    assert len(result["raw_updates"]) == 6

    assert len(result["audit_records"]) == 6

    assert len(result["quarantined_updates"]) == 4

    assert Counter(
        record["decision"]
        for record in result["audit_records"]
    ) == {
        "PARTIAL_UPDATE": 2,
        "UPDATE_ACCEPTED": 1,
        "INSERT_ACCEPTED": 1,
        "REJECTED": 2,
    }

    protected_cost = sum(
        record["previous_cost"]
        for record in result["audit_records"]
        if record["decision"] == "PARTIAL_UPDATE"
    )

    assert protected_cost == 15700
