
import json
import pytest

from copy import deepcopy
from uuid import UUID
from datetime import datetime

from green_grid.validation.quarantine import (
    create_batch_metadata,
    create_source_record_id,
    prepare_datasets,
)

# ==================================================
# TEST 1: Generated batch metadata
# ==================================================

def test_generated_batch_metadata():

    metadata = create_batch_metadata()

    assert UUID(metadata["batch_id"]).version == 4

    timestamp = datetime.fromisoformat(
        metadata["received_at"]
    )

    assert timestamp.utcoffset().total_seconds() == 0

    assert metadata["source_system"] == (
        "synthetic_installation_system"
    )

    assert metadata["validation_rule_version"] == "1.0"


# ==================================================
# TEST 2: Explicit batch metadata
# ==================================================

def test_explicit_batch_metadata(batch_metadata):

    assert batch_metadata["batch_id"] == "BATCH-001"

    assert batch_metadata["received_at"] == (
        "2026-01-01T10:00:00+00:00"
    )


# ==================================================
# TEST 3: Unique source identities
# ==================================================

def test_source_record_identity():

    first = create_source_record_id(
        "BATCH-001",
        1,
    )

    second = create_source_record_id(
        "BATCH-001",
        2,
    )

    assert first == "BATCH-001:1"

    assert second == "BATCH-001:2"

    assert first != second


# ==================================================
# TEST 4: Dataset preparation counts
# ==================================================

def test_prepared_dataset_counts(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    assert len(result["raw_installations"]) == 13

    assert len(result["installations"]) == 3

    assert len(
        result["quarantined_installations"]
    ) == 10

    assert len(result["validation_errors"]) == 13

    assert len(result["batch_audit"]) == 1


# ==================================================
# TEST 5: Accepted installation identities
# ==================================================

def test_accepted_installations(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    accepted = result["installations"]

    assert {
        record["installation_id"]
        for record in accepted
    } == {
        "DQTEST001",
        "DQTEST002",
        "DQTEST012",
    }

    assert sum(
        record["installation_cost"]
        for record in accepted
    ) == 24800


# ==================================================
# TEST 6: Raw source preservation
# ==================================================

def test_raw_payload_preservation(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    raw_records = result["raw_installations"]

    assert len({
        record["source_record_id"]
        for record in raw_records
    }) == 13

    for record in raw_records:

        row_number = record["source_row_number"]

        assert json.loads(
            record["original_payload"]
        ) == quality_records[row_number - 1]


# ==================================================
# TEST 7: Duplicate record preservation
# ==================================================

def test_duplicate_records_are_preserved(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    duplicates = [
        record
        for record in result[
            "quarantined_installations"
        ]
        if record["installation_id"] == "DQTEST011"
    ]

    assert len(duplicates) == 2

    assert (
        duplicates[0]["quarantine_id"]
        != duplicates[1]["quarantine_id"]
    )

    assert {
        json.loads(
            record["original_payload"]
        )["location"]
        for record in duplicates
    } == {"Bristol", "Leeds"}


# ==================================================
# TEST 8: Multiple violations per record
# ==================================================

def test_multiple_rule_violations(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    rejected = next(
        record
        for record in result[
            "quarantined_installations"
        ]
        if record["installation_id"] == "DQTEST010"
    )

    errors = [
        error
        for error in result["validation_errors"]
        if error["quarantine_id"]
        == rejected["quarantine_id"]
    ]

    assert rejected["error_count"] == 4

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
# TEST 9: Batch quality metrics
# ==================================================

def test_batch_audit_metrics(
    quality_records,
    batch_metadata,
):

    result = prepare_datasets(
        quality_records,
        batch_metadata,
    )

    audit = result["batch_audit"][0]

    assert audit["source_count"] == 13

    assert audit["accepted_count"] == 3

    assert audit["rejected_count"] == 10

    assert audit["violation_count"] == 13

    assert audit["acceptance_rate"] == pytest.approx(
        23.0769230769
    )

    assert audit["rejection_rate"] == pytest.approx(
        76.9230769231
    )

    assert audit["reconciliation_status"] == "Passed"

    assert json.loads(
        audit["rule_violation_summary"]
    ) == {
        "DQ001": 1,
        "DQ002": 2,
        "DQ003": 2,
        "DQ004": 1,
        "DQ005": 2,
        "DQ006": 1,
        "DQ007": 2,
        "DQ008": 2,
    }


# ==================================================
# TEST 10: Empty source batch
# ==================================================

def test_empty_batch(batch_metadata):

    result = prepare_datasets(
        [],
        batch_metadata,
    )

    assert result["raw_installations"] == []

    assert result["installations"] == []

    assert result["quarantined_installations"] == []

    assert result["validation_errors"] == []

    audit = result["batch_audit"][0]

    assert audit["source_count"] == 0

    assert audit["acceptance_rate"] == 0.0

    assert audit["rejection_rate"] == 0.0

    assert audit["reconciliation_status"] == "Passed"


# ==================================================
# TEST 11: Original source remains unchanged
# ==================================================

def test_source_records_are_not_mutated(
    quality_records,
    batch_metadata,
):

    original_records = deepcopy(quality_records)

    original_metadata = deepcopy(batch_metadata)

    prepare_datasets(
        quality_records,
        batch_metadata,
    )

    assert quality_records == original_records

    assert batch_metadata == original_metadata



# ==================================================
# TEST 12: Automatic metadata generation
# ==================================================

def test_prepare_datasets_without_metadata(
    quality_record_factory,
):

    result = prepare_datasets([
        quality_record_factory("AUTO001")
    ])

    audit = result["batch_audit"][0]

    assert UUID(audit["batch_id"]).version == 4

    assert audit["accepted_count"] == 1

    assert audit["rejected_count"] == 0

    assert audit["acceptance_rate"] == 100.0

    assert audit["rejection_rate"] == 0.0


# ==================================================
# TEST 13: Fully rejected batch
# ==================================================

def test_fully_rejected_batch(
    batch_metadata,
    quality_record_factory,
):

    result = prepare_datasets(
        [
            quality_record_factory(
                "INVALID001",
                cost=-500,
            )
        ],
        batch_metadata,
    )

    assert result["installations"] == []

    assert len(
        result["quarantined_installations"]
    ) == 1

    audit = result["batch_audit"][0]

    assert audit["acceptance_rate"] == 0.0

    assert audit["rejection_rate"] == 100.0

    assert audit["reconciliation_status"] == "Passed"
