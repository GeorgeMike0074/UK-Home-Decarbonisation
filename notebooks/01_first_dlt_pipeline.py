
import dlt
import duckdb
from pathlib import Path


# SECTION 1: Synthetic installation dataset

installations = [
    {
        "installation_id": "INS001",
        "location": "London",
        "status": "Completed",
        "installation_cost": 8500,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8
        }
    },
    {
    "installation_id": "INS002",
    "location": "Manchester",
    "status": "Completed",
    "installation_cost": 7200,
    "equipment": {
        "type": "Air Source Heat Pump",
        "capacity_kw": 6
    }
    },
    {
        "installation_id": "INS003",
        "location": "Birmingham",
        "status": "Delayed",
        "installation_cost": 9100,
        "equipment": {
            "type": "Ground Source Heat Pump",
            "capacity_kw": 12
        }
    },
    {
        "installation_id": "INS004",
        "location": "Leeds",
        "status": "Completed",
        "installation_cost": 7800,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 8
        }
    },
    {
        "installation_id": "INS005",
        "location": "Bristol",
        "status": "Cancelled",
        "installation_cost": 8200,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 10
        }
    },
    {
        "installation_id": "INS006",
        "location": "Nottingham",
        "status": "Scheduled",
        "installation_cost": 8900,
        "equipment": {
            "type": "Air Source Heat Pump",
            "capacity_kw": 10,
            "manufacturer": "GreenTherm",
            "model": "GT-100",
            "scop": 4.2,
            "refrigerant": "R290"
        }
    }
]


# SECTION 2: Define the dlt resource

@dlt.resource(
    name="installations",
    primary_key="installation_id",
    write_disposition="merge"
)
def installation_resource():

    for installation in installations:

        if installation["installation_id"] == "INS006":
            yield installation


# SECTION 3: Test data extraction

# if __name__ == "__main__":
#     for record in installation_resource():
#         print(record)

# SECTION 3: Configure and execute the dlt pipeline

def run_pipeline():

    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root / "data" / "bronze" / "greengrid.duckdb"
    )

    database_path.parent.mkdir(parents=True, exist_ok=True)

    pipeline = dlt.pipeline(
        pipeline_name="greengrid_installations",
        destination=dlt.destinations.duckdb(
            credentials=str(database_path)
        ),
        dataset_name="bronze"
    )

    load_info = pipeline.run(installation_resource())

    print(load_info)

    return pipeline


# SECTION 4: Execute the pipeline

if __name__ == "__main__":
    run_pipeline()
