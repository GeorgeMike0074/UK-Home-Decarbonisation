import json
import dlt

from importlib import import_module


# SECTION 1: Import the existing ingestion module

module = import_module("05_schema_contracts")

print("Module imported successfully.")

print("\nModule file location:")
print(module.__file__)

print("\ndlt version:")
print(dlt.__version__)


# SECTION 2: Inspect the original source data

print("\nOriginal installation records:")

print(
    json.dumps(
        module.installations,
        indent=4
    )
)


# SECTION 3: Inspect the resource output

print("\nInspecting extracted resource records:")

resource = module.installation_resource()

records = list(resource)

for record in records:

    print(
        json.dumps(
            record,
            indent=4
        )
    )


# SECTION 4: Check for the unexpected attribute

print("\nUnexpected attribute validation:")

unexpected_records = [
    record
    for record in records
    if "installer_rating" in record
]

print("Total extracted records:", len(records))

print(
    "Records containing installer_rating:",
    len(unexpected_records)
)

if unexpected_records:

    print("\nUnexpected attribute found:")

    print(
        json.dumps(
            unexpected_records,
            indent=4
        )
    )

else:

    print(
        "installer_rating is absent from the resource output."
    )


print("\nResource inspection completed.")
