
# GreenGrid Energy — System Architecture

## UK Home Decarbonisation and Heat Pump Deployment Intelligence Platform

| Document attribute | Value |
|---|---|
| Document version | 1.0 |
| Author | Mike A. Akinremi |
| Architecture status | Foundation implemented; target architecture in development |
| Deployment model | Local-first |
| Organisation | GreenGrid Energy (fictional) |
| Architecture evidence date | 19 December 2026 |
| Foundation Git commit | `790e52c` |

---

## 1. Architecture Overview

GreenGrid Energy is a fictional energy technology organisation
seeking to improve the planning, monitoring and analytical
understanding of residential heat pump deployment across the UK.

The platform is designed to integrate property energy performance,
installation management, weather and electricity carbon intensity
data into a governed analytical environment.

The architecture follows a local-first development strategy,
establishing reliable ingestion, persistence, data quality and
testing capabilities before introducing external APIs, distributed
processing, orchestration or cloud infrastructure.

### 1.1 Architecture maturity

The current implementation demonstrates foundational engineering
capabilities through independent synthetic data experiments.

It is not yet a fully integrated production data platform.

This document distinguishes between:

- Implemented and verified capabilities.
- Architectural decisions supported by experimental evidence.
- Planned capabilities requiring future implementation.
- Known limitations and technical improvements.

---

## 2. Business Architecture

### 2.1 Business problem

Residential decarbonisation programmes require reliable information
about property characteristics, installation progress, installer
performance, environmental conditions and electricity carbon
intensity.

These datasets may originate from independent systems with
different schemas, identifiers, update frequencies and quality
standards.

Without a controlled integration architecture, organisations may
experience:

- Fragmented operational reporting.
- Inconsistent installation status definitions.
- Duplicate or incomplete records.
- Incorrect financial reconciliation.
- Limited visibility of installation delays.
- Difficulty tracing analytical results to source records.
- Unreliable regional deployment assessments.

### 2.2 Business objectives

The platform is designed to support:

1. Regional heat pump deployment opportunity analysis.
2. Installation progress and delay monitoring.
3. Installer performance assessment.
4. Property energy performance analysis.
5. Weather and installation performance comparisons.
6. Electricity carbon intensity analysis.
7. Transparent and reproducible analytical reporting.

### 2.3 Stakeholders

| Stakeholder | Information requirement |
|---|---|
| Operations manager | Installation progress, delays and completion rates |
| Regional planning team | Property characteristics and regional opportunities |
| Sustainability analyst | Carbon intensity and environmental indicators |
| Installer management team | Installation volumes and performance |
| Data engineer | Pipeline reliability, quality, lineage and recovery |
| Business analyst | Requirements, definitions and actionable insights |

### 2.4 Analytical boundaries

EPC information will support opportunity identification rather
than definitive engineering assessments of heat pump suitability.

Weather associations will not be interpreted as causal evidence.

Carbon intensity information will support contextual or modelled
analysis rather than claims of measured household emissions savings.

All current installation management records are synthetic.

---

## 3. Architectural Principles

| Principle | Architectural application |
|---|---|
| Local-first development | Establish reliability before cloud deployment |
| Separation of concerns | Separate ingestion, validation, persistence and analytics |
| Traceability | Retain source identifiers, batch identifiers and load metadata |
| Data quality by design | Validate records before trusted persistence |
| Controlled schema evolution | Explicitly manage structural and type changes |
| Idempotency where supported | Use stable business keys for current-state merges |
| Historical evidence preservation | Retain original rejected payloads |
| Financial integrity | Prevent invalid updates from replacing valid costs |
| Reproducibility | Version-control code, configuration and tests |
| Security by design | Exclude credentials and generated databases from Git |
| Incremental delivery | Introduce complexity only after foundational verification |

---

## 4. Current System Architecture

### 4.1 Implemented capabilities

The current architecture consists of independent engineering
experiments using Python, dlt and DuckDB.

These experiments demonstrate:

- Synthetic installation ingestion.
- Nested record normalisation.
- Current-state merge processing.
- Schema evolution.
- Schema contract enforcement.
- Business rule validation.
- Persistent quarantine.
- Safe merge processing.
- Metadata inspection.
- Automated unit and integration testing.
- Read-only logical integrity verification.

### 4.2 Current capability architecture

```mermaid
flowchart TD
    A[Synthetic installation records]

    A --> B[Direct ingestion experiments]
    A --> C[Business validation]
    A --> D[Safe merge processing]

    C --> E[Accepted records]
    C --> F[Rejected records and validation errors]

    D --> G[Accepted and partial updates]
    D --> H[Merge audit and quarantine]

    B --> I[Python and dlt]
    E --> I
    F --> I
    G --> I
    H --> I

    I --> J[Schema normalisation and contracts]
    J --> K[(Independent DuckDB databases)]

    K --> L[Business and monitoring tables]
    K --> M[dlt metadata tables]

    L --> N[SQL inspection]
    M --> N
    K --> O[Read-only integrity verification]

    P[Unit tests] -.-> C
    P -.-> D
    Q[Integration tests] -.-> I
    Q -.-> K
```

The diagram represents capabilities demonstrated across separate
experiments. It does not imply that all components currently run
as one integrated pipeline.

---

## 5. Target System Architecture

### 5.1 Planned source systems

| Source | Data domain | Implementation status |
|---|---|---|
| EPC Open Data | Property energy performance | Planned |
| UK Carbon Intensity API | Electricity carbon intensity | Planned |
| Open-Meteo API | Weather observations and forecasts | Planned |
| Synthetic installation system | Installation operations | Demonstrated experimentally |

The initial property analysis scope is England and Wales.

Electricity carbon intensity analysis will reflect the geographic
coverage supported by the selected Great Britain API endpoints.

Weather and installation analysis will use explicitly defined
geographic and temporal scopes.

### 5.2 Target architecture diagram

```mermaid
flowchart TD
    EPC[EPC Open Data API]
    CI[UK Carbon Intensity API]
    WX[Open-Meteo API]
    SYN[Synthetic installation system]

    EPC --> ING[Python and dlt ingestion]
    CI --> ING
    WX --> ING
    SYN --> ING

    ING --> BR[(Bronze layer)]
    BR --> RAW[Source-aligned records]
    BR --> PQ[Parquet storage]

    RAW --> DQ[Validation and transformation]
    PQ --> DQ

    DQ --> Q[(Quarantine and audit)]
    DQ --> SIL[(Silver layer)]

    SIL --> DBT[dbt analytical transformations]
    DBT --> GOLD[(Gold layer)]

    GOLD --> BI[Power BI and SQL analytics]

    META[Metadata and lineage] -.-> ING
    META -.-> DQ
    META -.-> DBT

    ORCH[Dagster orchestration] -.-> ING
    ORCH -.-> DBT

    CI_CD[GitHub Actions and automated testing] -.-> ING
    CI_CD -.-> DQ
    CI_CD -.-> DBT
```

The target architecture is a development roadmap rather than
a description of currently deployed infrastructure.

### 5.3 Medallion architecture

| Layer | Responsibility | Current status |
|---|---|---|
| Bronze | Source-aligned ingestion and traceability | Partially demonstrated |
| Silver | Validated, standardised and integrated records | Planned |
| Gold | Business-ready facts, dimensions and KPIs | Planned |

The current Bronze installation table is a normalised current-state
experimental table. It is not yet an immutable raw historical store.

Persistent raw payload preservation has been demonstrated separately
within the quarantine and safe merge experiments.

---

## 6. Technology Architecture

### 6.1 Verified development environment

| Technology | Verified version | Responsibility |
|---|---|---|
| Python | 3.11.9 | Ingestion and processing |
| dlt | 1.33.0 | Data loading and schema management |
| DuckDB | 2.0.1 | Local analytical persistence |
| python-dotenv | 1.2.4 | Environment configuration |
| pytest | 9.2.0 | Automated testing |
| pytest-cov | 7.1.0 | Coverage measurement |
| Git | 2.56.1.windows.2 | Version control |
| PowerShell | Windows environment | Local execution |
| VS Code | Development environment | Code editing and inspection |

These versions describe the verified development environment.

The project dependency declarations do not yet constitute a fully
pinned dependency lock file.

### 6.2 Planned technologies

| Technology | Intended responsibility |
|---|---|
| Parquet | Portable columnar data storage |
| dbt | SQL transformations and analytical modelling |
| Dagster | Pipeline orchestration and asset management |
| Docker | Reproducible execution environments |
| GitHub Actions | Continuous integration and quality gates |
| Power BI | Business intelligence and reporting |
| Azure | Optional future cloud deployment |
| AWS | Optional future cloud deployment |

---

## 7. Physical Data Architecture

### 7.1 Database inventory

Physical architecture discovery identified seven independent
DuckDB databases.

| Database | Schema | Purpose |
|---|---|---|
| greengrid.duckdb | bronze | Installation ingestion and schema evolution |
| data_quality_lab.duckdb | sandbox | Persistent validation and quarantine |
| discard_row_lab.duckdb | sandbox | Invalid row rejection |
| discard_value_lab.duckdb | sandbox | Invalid value rejection |
| merge_value_lab.duckdb | sandbox | Unsafe merge behaviour demonstration |
| safe_merge_lab.duckdb | sandbox | Financial value preservation |
| schema_contract_lab.duckdb | sandbox | Structural and type contract enforcement |

### 7.2 Physical storage locations

```text
data/
├── bronze/
│   └── greengrid.duckdb
├── sandbox/
│   ├── data_quality_lab.duckdb
│   ├── discard_row_lab.duckdb
│   ├── discard_value_lab.duckdb
│   ├── merge_value_lab.duckdb
│   ├── safe_merge_lab.duckdb
│   └── schema_contract_lab.duckdb
├── silver/
│   └── .gitkeep
└── gold/
    └── .gitkeep
```

Generated databases are excluded from Git.

Directory placeholders preserve the intended project structure.

### 7.3 Verified physical inventory

| Metric | Observed value |
|---|---:|
| DuckDB databases | 7 |
| Business and monitoring tables | 14 |
| dlt metadata tables | 21 |
| Total physical tables | 35 |
| Business column definitions | 142 |
| Metadata column definitions | 133 |
| Total column definitions | 275 |
| Installation table rows | 27 |
| Other business and monitoring rows | 53 |
| Total business and monitoring rows | 80 |
| Metadata rows | 37 |
| Total physical rows | 117 |
| Database storage | 18,698,240 bytes |
| Database storage in MiB | 17.83 |

These values represent a point-in-time inventory of independent
experimental databases.

Installation rows across the experiments must not be interpreted
as 27 unique real-world installations.

### 7.4 Database-level inventory

| Database | Business tables | Business columns | Installation rows | Other business rows |
|---|---:|---:|---:|---:|
| greengrid | 1 | 12 | 6 | 0 |
| data_quality_lab | 5 | 56 | 3 | 37 |
| discard_row_lab | 1 | 8 | 4 | 0 |
| discard_value_lab | 1 | 8 | 5 | 0 |
| merge_value_lab | 1 | 8 | 2 | 0 |
| safe_merge_lab | 4 | 42 | 5 | 16 |
| schema_contract_lab | 1 | 8 | 2 | 0 |
| Total | 14 | 142 | 27 | 53 |

Each database also contains three dlt metadata tables.

---

## 8. Installation Data Model

### 8.1 Entity grain

The current installation entity represents one current-state
record per logical installation identifier within an experiment.

The business identifier is `installation_id`.

dlt uses this identifier as a merge key in the relevant ingestion
resources.

### 8.2 Baseline physical schema

| Column | DuckDB type | Nullable | Purpose |
|---|---|---|---|
| installation_id | VARCHAR | No | Logical business identifier |
| location | VARCHAR | Yes | Installation location |
| status | VARCHAR | Yes | Installation lifecycle status |
| installation_cost | BIGINT | Yes | Installation cost in GBP |
| equipment__type | VARCHAR | Yes | Heat pump equipment category |
| equipment__capacity_kw | BIGINT | Yes | Equipment capacity |
| _dlt_load_id | VARCHAR | No | Technical load identifier |
| _dlt_id | VARCHAR | No | dlt-generated row identifier |

### 8.3 Nested data normalisation

The source installation record contains a nested equipment object.

Example:

```json
{
  "installation_id": "INS001",
  "location": "London",
  "status": "Completed",
  "installation_cost": 8500,
  "equipment": {
    "type": "Air Source Heat Pump",
    "capacity_kw": 8
  }
}
```

dlt normalises the nested equipment attributes into relational
columns:

- `equipment__type`
- `equipment__capacity_kw`

This enables conventional SQL filtering and aggregation without
requiring consumers to parse the original nested object.

### 8.4 Schema evolution

The Bronze installation experiment demonstrated the addition of
four equipment attributes.

| Additional column | Physical type |
|---|---|
| equipment__manufacturer | VARCHAR |
| equipment__model | VARCHAR |
| equipment__scop | DOUBLE |
| equipment__refrigerant | VARCHAR |

The installation schema expanded from eight to twelve columns.

Existing records remained available, with NULL values for the
new attributes where historical source values were unavailable.

One of the six installation records contained the newly
introduced equipment attributes.

### 8.5 Numeric precision consideration

The business validation engine accepts finite numeric values,
including valid floating-point values.

However, the observed installation cost and capacity columns
were inferred as BIGINT from integer-based experimental records.

Fractional cost and capacity preservation has not been verified.

Future source integration must define explicit numeric precision,
scale and units before relying on these fields for production
financial or engineering calculations.

---

## 9. Persistent Quarantine Architecture

### 9.1 Design objective

Invalid records must not silently disappear during ingestion.

The persistent quarantine architecture preserves source payloads,
records validation failures and separates accepted records from
records requiring investigation.

### 9.2 Logical data flow

```mermaid
flowchart TD
    A[Incoming batch]
    A --> B[Batch metadata]
    A --> C[Business validation]

    C --> D[Raw source records]
    C --> E[Accepted installations]
    C --> F[Quarantined installations]
    F --> G[Individual validation errors]

    B --> H[Batch audit]
    D --> H
    E --> H
    F --> H
    G --> H

    D --> I[(DuckDB)]
    E --> I
    F --> I
    G --> I
    H --> I
```

### 9.3 Table grain and logical keys

| Table | Grain | Logical key | Observed rows |
|---|---|---|---:|
| raw_installations | One incoming record occurrence | source_record_id | 13 |
| installations | One accepted current installation | installation_id | 3 |
| quarantined_installations | One rejected record occurrence | quarantine_id | 10 |
| validation_errors | One individual rule violation | error_id | 13 |
| batch_audit | One processed batch | batch_id | 1 |

### 9.4 Logical entity relationships

```mermaid
erDiagram
    BATCH_AUDIT ||--o{ RAW_INSTALLATIONS : contains
    RAW_INSTALLATIONS ||--o| INSTALLATIONS : accepted_as
    RAW_INSTALLATIONS ||--o| QUARANTINED_INSTALLATIONS : quarantined_as
    QUARANTINED_INSTALLATIONS ||--|{ VALIDATION_ERRORS : generates
    RAW_INSTALLATIONS ||--o{ VALIDATION_ERRORS : references

    BATCH_AUDIT {
        string batch_id
        int source_count
        int accepted_count
        int rejected_count
        int violation_count
    }

    RAW_INSTALLATIONS {
        string source_record_id
        string batch_id
        int source_row_number
        string installation_id
        string validation_status
        string original_payload
    }

    INSTALLATIONS {
        string installation_id
        string source_record_id
        string batch_id
        int installation_cost
    }

    QUARANTINED_INSTALLATIONS {
        string quarantine_id
        string source_record_id
        string batch_id
        int error_count
        string resolution_status
        string original_payload
    }

    VALIDATION_ERRORS {
        string error_id
        string quarantine_id
        string source_record_id
        string rule_id
        string field
        string rejected_value
    }
```

This diagram represents intended logical relationships and
selected attributes rather than an exhaustive physical schema.

The relationships are not enforced through physical foreign
key constraints.

For the controlled batch, each raw record has exactly one
accepted or quarantined disposition.

### 9.5 Source occurrence identity

The source occurrence identifier is constructed using the batch
identifier and source row number.

```text
source_record_id = batch_id + ":" + source_row_number
```

This design allows the system to preserve records even when:

- The installation identifier is missing.
- Multiple records contain the same installation identifier.
- A record violates several validation rules.

The identifier distinguishes record occurrences from business
entities.

### 9.6 Verified batch reconciliation

| Metric | Observed value |
|---|---:|
| Incoming records | 13 |
| Accepted records | 3 |
| Quarantined records | 10 |
| Individual rule violations | 13 |
| Acceptance rate | 23.08% |
| Rejection rate | 76.92% |
| Accepted installation cost | GBP 24,800 |
| Incorrect record dispositions | 0 |

The deliberately high rejection rate reflects a synthetic
negative-testing dataset, not operational source quality.

---

## 10. Safe Merge Architecture

### 10.1 Business problem

A structurally valid merge operation can still damage business
data integrity.

The discard-value experiment demonstrated that an incompatible
incoming installation cost could be removed during processing,
resulting in an existing valid destination cost becoming NULL.

This behaviour motivated the safe merge architecture.

### 10.2 Safe merge processing flow

```mermaid
flowchart TD
    A[Incoming installation update]
    A --> B[Preserve original payload]
    A --> C[Validate incoming record]

    C --> D{Record valid?}

    D -->|Yes| E[Accept insert or update]

    D -->|No| F{Existing installation and cost-only errors?}

    F -->|No| G[Reject and quarantine]

    F -->|Yes| H[Restore previous valid cost]
    H --> I[Revalidate complete candidate]

    I --> J{Candidate valid?}

    J -->|Yes| K[Accept partial update]
    J -->|No| G

    E --> L[Merge accepted records]
    K --> L
    K --> M[Preserve rejected field evidence]
    G --> M

    E --> N[Merge decision audit]
    K --> N
    G --> N
```

### 10.3 Decision policy

| Decision | Meaning |
|---|---|
| INSERT_ACCEPTED | Valid new installation |
| UPDATE_ACCEPTED | Valid existing installation update |
| PARTIAL_UPDATE | Valid update after restoring previous cost |
| REJECTED | Incoming record cannot be safely accepted |

The partial-update policy applies only to approved cost-related
validation failures affecting existing installations.

The complete candidate record is revalidated before acceptance.

New records with invalid costs are rejected because no previous
trusted cost exists.

### 10.4 Safe merge table inventory

| Table | Grain | Logical key | Rows |
|---|---|---|---:|
| installations | One current installation | installation_id | 5 |
| raw_updates | One incoming update occurrence | source_record_id | 6 |
| merge_audit | One decision per update occurrence | source_record_id | 6 |
| quarantined_updates | One rejected or partially accepted update | source_record_id | 4 |

### 10.5 Logical entity relationships

```mermaid
erDiagram
    RAW_UPDATES ||--|| MERGE_AUDIT : produces
    RAW_UPDATES ||--o| QUARANTINED_UPDATES : may_generate
    MERGE_AUDIT ||--o| QUARANTINED_UPDATES : explains

    RAW_UPDATES {
        string source_record_id
        string batch_id
        int source_row_number
        string original_payload
    }

    MERGE_AUDIT {
        string source_record_id
        string installation_id
        string decision
        int previous_cost
        string incoming_cost
        int final_cost
    }

    QUARANTINED_UPDATES {
        string source_record_id
        string installation_id
        string decision
        string validation_errors
        string resolution_status
    }

    INSTALLATIONS {
        string installation_id
        string status
        int installation_cost
    }
```

Accepted and partially accepted audit decisions reference
current installations through `installation_id`.

Rejected new installations may have no corresponding current
installation record.

The audit-to-installation relationship is therefore conditional
on the decision outcome.

### 10.6 Verified financial reconciliation

| Metric | Observed value |
|---|---:|
| Baseline installations | 4 |
| Incoming updates | 6 |
| Accepted inserts | 1 |
| Accepted complete updates | 1 |
| Accepted partial updates | 2 |
| Rejected updates | 2 |
| Final installations | 5 |
| Completed installations | 3 |
| Final cost completeness | 100% |
| Baseline installation costs | GBP 32,600 |
| Valid cost adjustment | GBP 400 |
| New installation cost | GBP 8,200 |
| Final installation costs | GBP 41,200 |
| Reconciliation difference | GBP 0 |
| Previous valid costs preserved | GBP 15,700 |

The preserved cost values represent protection of synthetic
financial data, not realised commercial savings.

---

## 11. Data Quality Architecture

### 11.1 Structural validation

dlt schema contracts provide controls over:

- Unexpected tables.
- Unexpected columns.
- Incompatible data types.
- Controlled schema evolution.

### 11.2 Schema contract strategies

| Strategy | Behaviour |
|---|---|
| evolve | Permit supported schema changes |
| freeze | Reject prohibited schema changes |
| discard_row | Exclude incompatible records |
| discard_value | Exclude incompatible values |

The experiments demonstrated that schema compliance alone
does not guarantee business correctness.

### 11.3 Business validation rules

| Rule | Description |
|---|---|
| DQ001 | Installation identifier must be a non-empty string |
| DQ002 | Location must be a non-empty string |
| DQ003 | Installation status must be approved |
| DQ004 | Installation cost must be a valid finite numeric value |
| DQ005 | Installation cost must be greater than zero |
| DQ006 | Equipment type must be approved |
| DQ007 | Equipment capacity must be a positive numeric value |
| DQ008 | Duplicate installation identifiers within a batch are rejected |

Boolean values are not treated as valid numeric installation
costs or capacities.

### 11.4 Reusable validation components

| Module | Responsibility |
|---|---|
| installation_rules.py | Individual and batch validation |
| quarantine.py | Raw, accepted, rejected and audit dataset preparation |
| safe_merge.py | Controlled update decisions and value preservation |

These modules are located under:

```text
src/green_grid/validation/
```

The original experimental scripts remain available as learning
and behavioural references.

---

## 12. Data Integrity Architecture

### 12.1 Physical constraint discovery

Read-only physical constraint discovery identified the following:

| Constraint type | Observed count |
|---|---:|
| NOT NULL | 150 |
| PRIMARY KEY | 0 |
| UNIQUE | 0 |
| FOREIGN KEY | 0 |
| CHECK | 0 |
| Other | 0 |

Of the 150 NOT NULL constraints:

- 112 apply to dlt metadata columns.
- 38 apply to business and monitoring columns.

### 12.2 Logical versus physical constraints

The dlt `primary_key` resource hint supports merge behaviour.

It does not automatically imply that the destination table
contains a database-enforced PRIMARY KEY constraint.

The current architecture relies on application validation,
merge processing and explicit SQL verification for logical
integrity.

Physical relational constraints have not been introduced into
the completed experimental databases.

### 12.3 Logical integrity verification

The reusable verification script is:

```text
notebooks/15_logical_integrity_verification.py
```

Execute from the project root:

```powershell
python notebooks/15_logical_integrity_verification.py
```

The script uses read-only DuckDB connections.

### 12.4 Verified integrity results

| Verification category | Checks passed |
|---|---:|
| Logical key completeness | 14 |
| Logical key uniqueness | 14 |
| dlt load references | 14 |
| Quarantine relationships | 5 |
| Quarantine reconciliation | 4 |
| Quarantine JSON validity | 4 |
| Safe merge relationships | 4 |
| Safe merge business reconciliation | 5 |
| Safe merge JSON validity | 6 |
| Total | 70 |

Final execution results:

- Databases inspected: 7.
- Checks executed: 70.
- Checks passed: 70.
- Checks failed: 0.
- Pass rate: 100%.
- Process exit code: 0.

These checks establish the tested properties of the current
experimental snapshots.

They do not establish that every possible future data state
will satisfy the same properties.

---

## 13. Semantic Data Contracts

### 13.1 Engineering incident GG-DQ-001

The initial logical integrity verification reported ten
incorrect record dispositions.

Investigation identified a vocabulary mismatch between the
original quarantine experiment and the refactored module.

| Implementation | Accepted value | Rejected value |
|---|---|---|
| Original experiment | Accepted | Quarantined |
| Refactored module | ACCEPTED | REJECTED |

Both implementations used string values, so structural
data-type validation did not identify the semantic difference.

### 13.2 Root cause

The verification query assumed the refactored vocabulary
was present in the historical experimental database.

All ten quarantined records were incorrectly reported as
disposition failures.

Individual relationship inspection confirmed that all thirteen
source records had the correct destination relationship.

### 13.3 Remediation

An explicit compatibility mapping was introduced.

| Source vocabulary | Canonical value |
|---|---|
| Accepted | ACCEPTED |
| ACCEPTED | ACCEPTED |
| Quarantined | REJECTED |
| REJECTED | REJECTED |
| Unsupported or missing status | UNKNOWN |

Capitalisation and surrounding whitespace are normalised
before applying the approved semantic mapping.

Unknown statuses remain invalid.

### 13.4 Regression results

| Metric | Before | After |
|---|---:|---:|
| Integrity checks passed | 69 | 70 |
| Integrity checks failed | 1 | 0 |
| False-positive record violations | 10 | 0 |
| Actual routing violations | 0 | 0 |
| Historical records modified | 0 | 0 |

### 13.5 Architectural lesson

Physical schema compatibility does not guarantee semantic
compatibility.

Future implementations should introduce centralised status
definitions, version-aware semantic contracts and explicit
regression tests for unsupported values.

The compatibility mapping is currently implemented within the
verification script rather than a shared production contract.

---

## 14. Metadata and Lineage Architecture

### 14.1 dlt metadata tables

Each experimental database contains:

| Metadata table | Responsibility | Columns |
|---|---|---:|
| _dlt_loads | Load execution metadata | 5 |
| _dlt_pipeline_state | Persisted pipeline state | 8 |
| _dlt_version | Schema version history | 6 |

### 14.2 Technical lineage

Business records contain a `_dlt_load_id` value that can be
associated with the corresponding load metadata.

```mermaid
flowchart LR
    A[Source record] --> B[dlt processing]
    B --> C[Business table record]
    B --> D[dlt load metadata]
    C -->|_dlt_load_id| D
    B --> E[Pipeline state]
    B --> F[Schema version history]
```

All fourteen business and monitoring tables passed the tested
load-reference integrity checks.

### 14.3 Business lineage

The quarantine and safe merge experiments provide additional
traceability through:

- Batch identifiers.
- Source occurrence identifiers.
- Original logical JSON payloads.
- Validation rule identifiers.
- Processing decisions.
- Previous and final financial values.

### 14.4 Lineage limitations

Current lineage verification confirms that tested load
references exist.

It does not yet provide:

- Complete column-level lineage.
- Source API request lineage.
- End-to-end lineage across analytical layers.
- Full historical versioning of every business entity.
- Comprehensive verification of load completion status.

---

## 15. Testing Architecture

### 15.1 Testing strategy

The platform uses complementary testing layers.

```mermaid
flowchart TD
    A[Environment and project setup tests]
    A --> B[Unit tests]
    B --> C[Integration tests]
    C --> D[Database integrity verification]
    D --> E[Future CI quality gates]
```

### 15.2 Verified automated testing inventory

| Test category | Tests |
|---|---:|
| Environment and project setup | 6 |
| Installation business rules | 95 |
| Validation equivalence | 5 |
| Safe merge unit tests | 25 |
| Quarantine unit tests | 13 |
| Integration tests | 29 |
| Total | 173 |

The latest completed foundation regression passed all
173 automated tests.

### 15.3 Coverage results

Coverage was measured specifically for the reusable validation
package.

| Module | Statements | Branches | Coverage |
|---|---:|---:|---:|
| installation_rules.py | 60 | 30 | 100% |
| quarantine.py | 48 | 10 | 100% |
| safe_merge.py | 48 | 12 | 100% |
| Total | 156 | 52 | 100% |

The result does not represent 100% coverage of the entire
repository.

The standalone logical integrity script was introduced after
the recorded 173-test foundation regression.

### 15.4 Test isolation

Integration tests use temporary databases and isolated dlt
pipeline state.

This prevents automated tests from modifying the persistent
experimental databases.

The standalone integrity script separately verifies existing
experimental snapshots using read-only connections.

Its seventy SQL checks are not additional pytest test cases.

---

## 16. Operational Architecture

### 16.1 Current execution model

The current platform operates through manually executed Python
scripts in a local Windows development environment.

Operational activities include:

- Executing individual engineering experiments.
- Inspecting dlt load and schema metadata.
- Running read-only SQL queries.
- Executing automated tests.
- Reviewing data quality outcomes.
- Performing logical integrity verification.
- Version-controlling implementation changes.

### 16.2 Execution commands

Run the automated test suite:

```powershell
python -m pytest -q --tb=short
```

Run the validation coverage gate:

```powershell
python -m pytest -q --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-fail-under=100
```

Run the database integrity verification:

```powershell
python notebooks/15_logical_integrity_verification.py
```

The integrity script requires the seven expected experimental
databases to exist.

It is not a database creation or initialisation command.

### 16.3 Error handling and recovery

The schema contract experiments demonstrated rejection of
prohibited structural and type changes.

Failed pending load packages were inspected and explicitly
aborted during controlled experiments.

Production-grade retry policies, alerting, checkpoint recovery
and disaster recovery procedures remain planned.

### 16.4 Idempotency boundaries

Current-state installation merge processing demonstrated
repeatable business results using stable installation keys.

However:

- Append-based audit records are not universally replay-safe.
- Automatically generated batch UUIDs change between runs.
- Full multi-table transactional atomicity has not been established.
- Source event ordering is not yet enforced.

These boundaries must be addressed before unattended
production execution.

---

## 17. Security and Governance Architecture

### 17.1 Repository security

The repository excludes:

- Virtual environments.
- Environment credential files.
- dlt secret configuration.
- Generated DuckDB databases.
- Generated data outputs.
- Local pipeline state.
- Coverage and test caches.
- Local IDE configuration.

A placeholder environment configuration file is retained for
documenting required configuration variables.

### 17.2 Credential management

Future API credentials must be supplied through approved
environment or secret management mechanisms.

Credentials must not be hardcoded into Python modules,
notebooks or documentation.

Automated staged-file security checks were performed during
repository preparation.

Manual credential review remains a required publication gate.

### 17.3 Data governance

The platform uses synthetic installation records during
foundation development.

Future public data ingestion must consider:

- Source licensing and terms of use.
- Geographic and temporal coverage.
- Address-level information sensitivity.
- Data minimisation.
- Source attribution.
- Retention requirements.
- Responsible interpretation of analytical outputs.

### 17.4 Security limitations

The current local environment does not demonstrate:

- Enterprise identity and access management.
- Role-based database access.
- Managed secret rotation.
- Encryption at rest configuration.
- Centralised security monitoring.

Read-only database connections provide protection against
accidental writes during inspection, not a comprehensive
security boundary.

---

## 18. Architecture Decisions and Trade-offs

| Decision | Rationale | Trade-off |
|---|---|---|
| Local-first development | Reduce infrastructure complexity | Limited distributed scalability |
| Python and dlt | Simplify ingestion and normalisation | Framework-specific behaviour requires verification |
| DuckDB | Embedded analytical persistence | Not a distributed multi-user warehouse |
| Independent experiments | Isolate behaviours and failures | Not yet a unified pipeline |
| Logical integrity checks | Verify relationships without changing experiments | No database-enforced relational guarantees |
| Persistent quarantine | Preserve rejected data and evidence | Additional storage and processing |
| Safe merge | Protect valid historical cost values | Requires explicit update policy |
| JSON-encoded payloads | Retain flexible source structures | Additional parsing and semantic validation |
| Isolated integration tests | Improve reproducibility and safety | Additional execution overhead |
| Semantic compatibility mapping | Preserve historical evidence | Requires future contract centralisation |

Formal Architecture Decision Records will document the most
important decisions separately.

---

## 19. Known Limitations and Technical Debt

### 19.1 Data ingestion

- Real public API ingestion is not yet implemented.
- Automatic source pagination remains planned.
- Source cursor-based incremental ingestion remains planned.
- API retry and rate-limit handling remain planned.
- Full source-to-destination historical replay is not established.

### 19.2 Data modelling

- Silver and Gold analytical models are not implemented.
- Slowly Changing Dimension Type 2 processing remains planned.
- Fractional cost and equipment capacity preservation requires
  explicit physical type verification.
- Physical primary key and foreign key constraints are absent.

### 19.3 Data quality and history

- Current-state reconciliation is specific to controlled
  experimental snapshots.
- Historical accepted-event reconciliation requires additional
  event history.
- Original payloads preserve logical JSON representations,
  not necessarily exact original source bytes.
- JSON syntax checks do not establish payload semantic validity.
- Semantic contracts are not yet centralised.

### 19.4 Safe merge processing

- Current implementation assumes complete incoming record snapshots.
- Out-of-order update protection is not established.
- Concurrent writer behaviour has not been verified.
- Existing records are loaded into memory for the controlled
  safe merge exercise.
- Replay-safe audit identity requires further development.

### 19.5 Operational maturity

- Dependency versions are not fully locked.
- Fresh-clone end-to-end database reconstruction is unverified.
- Automated scheduling and orchestration remain planned.
- CI/CD and production monitoring remain planned.
- Cloud deployment remains planned.

---

## 20. Cloud Migration Architecture

### 20.1 Migration strategy

Cloud deployment will be considered after the local ingestion,
transformation and quality controls have been demonstrated
against real source data.

The intended strategy is to preserve business rules, data
contracts and analytical definitions while adapting storage,
execution and security components.

### 20.2 Illustrative cloud service mapping

| Capability | Local foundation | Azure candidate | AWS candidate |
|---|---|---|---|
| Object storage | Local Parquet files | ADLS Gen2 | Amazon S3 |
| Ingestion | Python and dlt | Container Apps Jobs | ECS Fargate |
| Analytical processing | DuckDB and SQL | Azure Databricks | AWS Glue |
| Analytical serving | DuckDB | Databricks SQL or Synapse | Athena or Redshift |
| Secrets | Environment configuration | Azure Key Vault | AWS Secrets Manager |
| Monitoring | Local logs and metadata | Azure Monitor | Amazon CloudWatch |
| Identity | Local execution context | Managed identities | IAM roles |

These services are architectural candidates, not deployed
components or final service selections.

### 20.3 Cloud migration prerequisites

Before selecting a cloud architecture, evaluate:

1. Source data volumes and growth.
2. Ingestion frequency and latency requirements.
3. Transformation complexity.
4. Storage and compute costs.
5. Security and access requirements.
6. Data residency and governance.
7. Operational support requirements.
8. Recovery objectives and replay requirements.

The platform does not assume that cloud migration is necessary
for every analytical workload.

---

## 21. Architecture Evolution Roadmap

| Phase | Focus | Status |
|---|---|---|
| 1 | Local engineering foundation | Near completion |
| 2 | Real public API ingestion | Planned |
| 3 | Advanced ingestion and incremental processing | Planned |
| 4 | Parquet and layered data architecture | Planned |
| 5 | dbt transformation and analytical models | Planned |
| 6 | Orchestration, monitoring and CI/CD | Planned |
| 7 | Power BI and business intelligence | Planned |
| Future | Optional Azure and AWS deployment | Planned |

The architecture will evolve through incremental delivery,
with each major capability supported by implementation evidence,
verification results and documented limitations.

---

## 22. Architecture Evidence Summary

| Evidence | Verified result |
|---|---|
| Independent DuckDB databases | 7 |
| Business and monitoring tables | 14 |
| Metadata tables | 21 |
| Physical tables | 35 |
| Physical column definitions | 275 |
| NOT NULL constraints | 150 |
| Business validation rules | 8 |
| Automated foundation tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Database integrity verification | 70 of 70 passed |
| Quarantine source reconciliation | 13 of 13 records |
| Safe merge cost reconciliation | GBP 41,200 |
| Safe merge reconciliation difference | GBP 0 |
| Previous valid cost values preserved | GBP 15,700 |
| Engineering incident GG-DQ-001 | Resolved |

These results establish a verified local engineering foundation
for the subsequent development phases.

They are not evidence of production readiness, real-world
commercial performance or cloud deployment.

---

## 23. Related Documentation

- [Project README](../README.md)
- [Business and Technical Requirements](requirements.md)

Additional data quality, testing, engineering experiment and
Architecture Decision Record documents will be introduced
during the documentation milestone.

---

## 24. Conclusion

The GreenGrid Energy architecture establishes a local-first
foundation for a governed home decarbonisation intelligence
platform.

The implementation demonstrates controlled ingestion,
schema management, business validation, persistent quarantine,
safe merge processing, technical lineage and systematic
verification.

The next architectural objective is to extend these verified
capabilities to real public data sources before introducing
historical analytical models, orchestration, business
intelligence and optional cloud infrastructure.

The guiding principle is to establish correctness,
traceability and reproducibility before increasing
architectural complexity.
