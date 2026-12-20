
import importlib.util

from pathlib import Path
from copy import deepcopy

from green_grid.validation.installation_rules import (
    validate_installation,
    validate_batch,
    summarise_violations,
)

# ==================================================
# SECTION 1: Load the original experimental module
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ORIGINAL_SCRIPT = (
    PROJECT_ROOT
    / "notebooks"
    / "12_business_rule_validation.py"
)

def load_original_module():

    spec = importlib.util.spec_from_file_location(
        "original_validation_lab",
        ORIGINAL_SCRIPT,
    )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    return module

# ==================================================
# SECTION 2: Compare individual validation results
# ==================================================

def test_individual_validation_equivalence():

    original = load_original_module()

    for record in original.installations:

        expected = original.validate_installation(
            record
        )

        actual = validate_installation(
            record
        )

        assert actual == expected

# ==================================================
# SECTION 3: Compare batch classification
# ==================================================

def test_batch_validation_equivalence():

    original = load_original_module()

    records = deepcopy(original.installations)

    expected_valid, expected_quarantine = (
        original.validate_batch(records)
    )

    actual_valid, actual_quarantine = (
        validate_batch(records)
    )

    assert actual_valid == expected_valid

    assert actual_quarantine == expected_quarantine

# ==================================================
# SECTION 4: Compare violation summaries
# ==================================================

def test_violation_summary_equivalence():

    original = load_original_module()

    _, quarantined = validate_batch(
        original.installations
    )

    expected = original.summarise_violations(
        quarantined
    )

    actual = summarise_violations(
        quarantined
    )

    assert actual == expected

# ==================================================
# SECTION 5: Verify established business results
# ==================================================

def test_original_business_expectations():

    original = load_original_module()

    records = deepcopy(original.installations)

    valid, quarantined = validate_batch(records)

    assert len(records) == 13

    assert len(valid) == 3

    assert len(quarantined) == 10

    assert sum(
        summarise_violations(quarantined).values()
    ) == 13

    assert {
        record["installation_id"]
        for record in valid
    } == {
        "DQTEST001",
        "DQTEST002",
        "DQTEST012",
    }

    assert sum(
        record["installation_cost"]
        for record in valid
    ) == 24800

# ==================================================
# SECTION 6: Verify source data preservation
# ==================================================

def test_source_records_remain_unchanged():

    original = load_original_module()

    records = deepcopy(original.installations)

    snapshot = deepcopy(records)

    validate_batch(records)

    assert records == snapshot
