
import pytest

from green_grid.validation.quarantine import (
    create_batch_metadata,
)

@pytest.fixture
def valid_installation():
    """Return a fresh, valid installation record."""

    return {
        "installation_id": "TEST001",
        "location": "London",
        "status": "Completed",
        "installation_cost": 8500,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8,
        },
    }
# ==================================================
# SECTION 1: Test fixtures
# ==================================================

@pytest.fixture
def batch_metadata():

    return create_batch_metadata(
        batch_id="BATCH-001",
        received_at="2026-01-01T10:00:00+00:00",
    )


def make_record(
    installation_id,
    location="London",
    status="Scheduled",
    cost=8500,
    equipment_type="Air Source Heat Pump",
    capacity=8,
):

    return {
        "installation_id": installation_id,
        "location": location,
        "status": status,
        "installation_cost": cost,
        "equipment": {
            "type": equipment_type,
            "capacity_kw": capacity,
        },
    }
@pytest.fixture
def quality_records():

    return [
        make_record(
            "DQTEST001",
            status="Completed",
        ),
        make_record(
            "DQTEST002",
            location="Manchester",
            cost=7200,
        ),
        make_record(
            "DQTEST003",
            cost=-9100,
        ),
        make_record(
            "DQTEST004",
            cost="Unknown",
        ),
        make_record(
            "DQTEST005",
            status="Finished",
        ),
        make_record(None),
        make_record(
            "DQTEST007",
            capacity=0,
        ),
        make_record(
            "DQTEST008",
            location="",
        ),
        make_record(
            "DQTEST009",
            equipment_type="Unknown Equipment",
        ),
        make_record(
            "DQTEST010",
            location=None,
            status="Invalid",
            cost=-500,
            capacity=-2,
        ),
        make_record(
            "DQTEST011",
            location="Bristol",
        ),
        make_record(
            "DQTEST011",
            location="Leeds",
        ),
        make_record(
            "DQTEST012",
            location="Birmingham",
            cost=9100,
            equipment_type="Ground Source Heat Pump",
            capacity=12,
        ),
    ]
@pytest.fixture
def quality_record_factory():
    return make_record
