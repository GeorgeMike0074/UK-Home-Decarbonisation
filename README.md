
# GreenGrid Energy

## UK Home Decarbonisation & Heat Pump Deployment Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11-blue)
![dlt](https://img.shields.io/badge/dlt-Data_Ingestion-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-yellow)
![Tests](https://img.shields.io/badge/Tests-173_passed-brightgreen)
![Coverage](https://img.shields.io/badge/Validation_Coverage-100%25-brightgreen)
![Status](https://img.shields.io/badge/Status-In_Development-orange)

A local-first data engineering and analytics platform designed to integrate property energy performance, electricity carbon intensity, weather observations and synthetic heat pump installation data.

GreenGrid Energy is a fictional organisation created for this engineering portfolio project.

**Current status:** Local synthetic-data foundation demonstrated.
Real-world API ingestion is the next development phase.

---

## 1. Business problem

Home decarbonisation requires reliable information about property energy performance, installation operations, regional opportunities and electricity carbon intensity.

These datasets originate from different systems, have different structures and may contain missing, inconsistent or invalid information.

The platform aims to establish a reliable data foundation for:

- Identifying regional property energy improvement opportunities.
- Monitoring heat pump installation performance and delays.
- Evaluating installer performance and operational trends.
- Exploring associations between weather and installation outcomes.
- Analysing electricity carbon intensity and hypothetical emissions scenarios.

The platform prioritises data integrity, traceability and reproducibility before introducing analytical dashboards or cloud infrastructure.

## 2. Engineering achievements

| Capability | Verified foundation evidence |
|---|---|
| Controlled engineering experiments | 15 Python scripts |
| Automated tests | 173 passed |
| Unit tests | 138 |
| Integration tests | 29 |
| Environment and setup tests | 6 |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical integrity verification | 70 checks passed |
| Experimental DuckDB databases | 7 |
| Architecture Decision Records | 5 |

The validation coverage baseline comprises 156 statements and 52 branches. Coverage applies to the validation package, not the entire repository.

These figures represent previously verified local execution results,
not a live CI status.

## 3. System architecture

The following diagram represents the target platform architecture.

```mermaid
flowchart TD
    EPC[EPC Open Data] --> INGEST[Python and dlt]
    CARBON[UK Carbon Intensity API] --> INGEST
    WEATHER[Open-Meteo API] --> INGEST
    SYNTHETIC[Synthetic installations] --> INGEST

    INGEST --> BRONZE[Bronze - Source-aligned data]
    BRONZE --> VALIDATE[Business validation and safe merge]
    VALIDATE --> QUARANTINE[Quarantine and audit]
    VALIDATE --> SILVER[Silver - Validated and historical data]
    SILVER --> GOLD[Gold - Analytical models and metrics]
    GOLD --> BI[Power BI and SQL]
```

The implemented foundation currently demonstrates synthetic ingestion,
DuckDB persistence, schema contracts, business validation, quarantine
and safe merge processing.

The complete medallion architecture and analytical serving layers
remain planned.

See [System architecture](docs/architecture.md) for implementation
boundaries, physical schemas, lineage and architectural decisions.

## 4. Technology stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Extraction, validation and pipeline logic | Implemented |
| dlt | Ingestion, normalisation and merge operations | Implemented |
| DuckDB | Local analytical persistence and SQL | Implemented |
| pytest | Unit and integration testing | Implemented |
| pytest-cov | Validation coverage measurement | Implemented |
| Git | Version control | Implemented |
| Parquet | Analytical file storage | Planned |
| dbt | Analytics engineering | Planned |
| Dagster | Pipeline orchestration | Planned |
| Docker | Reproducible execution environment | Planned |
| GitHub Actions | Continuous integration | Planned |
| Power BI | Business intelligence | Planned |
| Azure and AWS | Optional cloud migration | Deferred |

## 5. Data sources

| Source | Intended contribution | Status |
|---|---|---|
| UK Carbon Intensity API | Electricity carbon intensity observations | Planned |
| Open-Meteo API | Historical weather observations | Planned |
| EPC Open Data | Property energy performance certificates | Planned |
| Synthetic installation data | Installation costs, statuses and equipment | Experimental |

External API schemas, authentication requirements, usage conditions
and geographic coverage will be verified during source implementation.

## 6. Featured engineering case study: safe merge

### Problem

A controlled experiment demonstrated that schema-compliant merge processing
can still damage business information.

Using dlt's `discard_value` contract, an invalid incoming installation cost
was discarded, but the subsequent merge replaced a previously valid
destination cost with NULL.

Cost completeness declined from 100% to 50% in the two-record experiment.

### Solution

A business-aware merge policy was implemented to:

- Validate incoming installation records before persistence.
- Accept fully valid inserts and updates.
- Preserve previously valid costs when an existing record contains
  only recoverable cost validation errors.
- Revalidate the complete candidate record before partial acceptance.
- Quarantine invalid records and retain explicit decision evidence.

### Verified results

| Safe merge experiment metric | Result |
|---|---:|
| Existing installations | 4 |
| Incoming records | 6 |
| Fully accepted updates | 1 |
| Accepted inserts | 1 |
| Partially accepted updates | 2 |
| Rejected records | 2 |
| Final installations | 5 |
| Previously valid cost values preserved | GBP 15,700 |
| Final known installation cost | GBP 41,200 |
| Final cost completeness | 100% |
| Financial reconciliation difference | GBP 0 |

The unsafe and safe merge experiments used different controlled datasets.
The preserved values represent protected synthetic information,
not realised financial savings.

See [Safe merge implementation](src/green_grid/validation/safe_merge.py)
and [ADR-0005](docs/adr/0005-safe-merge-strategy.md).

## 7. Repository structure

```text
uk-home-decarbonisation-platform/
|-- README.md
|-- pyproject.toml
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- .gitattributes
|-- data/
|   |-- bronze/
|   |-- silver/
|   |-- gold/
|   `-- sandbox/
|-- docs/
|   |-- architecture.md
|   |-- requirements.md
|   |-- data_quality.md
|   |-- testing.md
|   |-- engineering_experiments.md
|   |-- roadmap.md
|   `-- adr/
|-- notebooks/
|   `-- 15 controlled experiment and verification scripts
|-- src/
|   `-- green_grid/
|       |-- sources/
|       `-- validation/
|           |-- installation_rules.py
|           |-- quarantine.py
|           `-- safe_merge.py
`-- tests/
    |-- unit/
    |-- integration/
    |-- conftest.py
    |-- test_environment.py
    `-- test_project_setup.py
```

The tree is a simplified navigation guide.
Generated databases, credentials, virtual environments and coverage
outputs are excluded from version control.

## 8. Getting started

### Prerequisites

Python 3.11 is the verified development environment.
Git and a terminal are required.

The following commands assume Windows PowerShell and an existing
local copy of the repository.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Verified foundation versions include Python 3.11.9, dlt 1.33.0,
DuckDB 2.0.1 and pytest 9.2.0.

Dependency locking and fresh-clone verification remain outstanding.
The installation commands are intended setup instructions rather
than a certified reproducibility guarantee.

No external API credentials are required for the synthetic tests.

## 9. Testing and reproduction

Run the automated regression suite:

```powershell
python -m pytest -q --tb=short
```

Run the validation coverage quality gate:

```powershell
python -m pytest -q --tb=short --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-fail-under=100
```

Run isolated test groups:

```powershell
python -m pytest tests/unit -v
python -m pytest tests/integration -v
```

The integration tests use isolated temporary databases and pipeline
state rather than relying on committed experimental data.

For Windows path-length problems, use a dedicated disposable directory
as described in [Testing and quality assurance](docs/testing.md).

Historical experiment scripts are retained as learning and engineering
evidence. Some depend on previously generated experimental state.

Do not assume that executing all scripts sequentially will reproduce
the historical database inventory.

See the [Engineering experiments catalogue](docs/engineering_experiments.md)
for experiment-specific reproduction guidance.

## 10. Project documentation

| Document | Purpose |
|---|---|
| [System architecture](docs/architecture.md) | Current and target architecture |
| [Requirements and traceability](docs/requirements.md) | Requirements, evidence and acceptance criteria |
| [Data quality and governance](docs/data_quality.md) | Validation, quarantine and business integrity |
| [Testing and quality assurance](docs/testing.md) | Automated tests, coverage and regression evidence |
| [Engineering experiments](docs/engineering_experiments.md) | Experiment register, results and incidents |
| [Development roadmap](docs/roadmap.md) | Delivery milestones, dependencies and risks |

### Architecture Decision Records

- [ADR-0001: Local-first architecture](docs/adr/0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](docs/adr/0002-dlt-and-duckdb.md)
- [ADR-0003: Schema contract strategy](docs/adr/0003-schema-contract-strategy.md)
- [ADR-0004: Persistent quarantine](docs/adr/0004-persistent-quarantine.md)
- [ADR-0005: Safe merge strategy](docs/adr/0005-safe-merge-strategy.md)

## 11. Development roadmap

| Phase | Delivery scope | Status |
|---|---|---|
| 1 | Local data engineering foundation | In progress |
| 2 | Real-world API ingestion | Next |
| 3 | Advanced ingestion and historical processing | Planned |
| 4 | Data lake and medallion architecture | Planned |
| 5 | Analytics engineering and dimensional modelling | Planned |
| 6 | Orchestration, containerisation and CI/CD | Planned |
| 7 | Business intelligence and portfolio delivery | Planned |
| Extension | Azure and AWS cloud migration | Deferred |

## 12. Current limitations

- Installation records and financial values are synthetic.
- Real external API ingestion is not yet implemented.
- Automatic incremental extraction and historical versioning remain planned.
- Replay-safe processing and out-of-order update handling require further work.
- Fractional numeric persistence requires explicit precision testing.
- Local database experiments do not demonstrate production scalability.
- EPC data will support opportunity screening, not definitive heat pump suitability.
- Analytical associations will not be interpreted as causal evidence.
- Hypothetical emissions scenarios will not be presented as measured savings.

## 13. Author

**Mike A. Akinremi**

Data engineering portfolio project focused on reliable ingestion,
data quality, analytical engineering and cloud data migration.

The project demonstrates an evidence-led approach to designing,
implementing, testing and documenting data engineering solutions.
