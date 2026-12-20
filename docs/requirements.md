# Project requirements — version 0.2

## 1. Business context
GreenGrid Energy is a fictional installer/energy-services provider. It needs a consolidated view of public property-energy context, local weather and grid carbon intensity, plus its own installation delivery activity. The platform is a portfolio simulation, not a representation of a real company's systems or customer records.

## 2. Users and decisions
- Operations manager: monitor job pipeline, completion, cancellations and delays.
- Regional planning analyst: compare property-energy context and installation activity by area.
- Sustainability analyst: explore grid carbon intensity and estimate emissions impacts under explicit assumptions.
- Data engineer: monitor ingestion freshness, failures, schema changes, duplicates and data quality.

## 3. Functional requirements
FR-01 Ingest EPC records from the authorised EPC Open Data API for a bounded England-and-Wales pilot.
FR-02 Ingest regional/national carbon-intensity observations and forecasts from the Carbon Intensity API.
FR-03 Ingest historical and forecast weather observations for selected pilot locations from Open-Meteo.
FR-04 Generate a synthetic installation source containing properties, installers, jobs, status changes and timestamps; mark all synthetic records explicitly.
FR-05 Persist source-aligned raw data and load normalized tables into local DuckDB using dlt.
FR-06 Support repeatable runs and demonstrate incremental extraction where a trustworthy source cursor exists.
FR-07 Use append for time-series observations/events and merge for mutable entities with stable keys.
FR-08 Record pipeline run metadata, load outcomes and source freshness.
FR-09 Validate required fields, key uniqueness, accepted status values, timestamp validity and referential integrity.
FR-10 Preserve historical changes for selected entities using SCD Type 2 where appropriate.
FR-11 Publish curated analytical tables for installation operations and regional energy context.

## 4. Non-functional requirements
- Reproducible local setup on Windows with Python 3.11.
- Secrets stored outside source control in environment variables / dlt secret providers.
- Modular source code, type hints where useful, structured logging and automated tests.
- Idempotent/recoverable ingestion where the source API permits it.
- Respect API terms, rate limits and access requirements.
- Document lineage, assumptions, limitations and synthetic data generation.
- No personal customer data; synthetic operational records only.

## 5. Initial source inventory
| Source | Intended fields | Access / constraints |
|---|---|---|
| EPC Open Data | certificate ID, address/postcode fields where permitted, property type, current/potential rating, assessment and lodgement dates, floor area, heating descriptors | Registration/API credentials may be required; confirm current API access and permitted use before ingestion. Start with a small query and avoid collecting unnecessary address-level data. |
| Carbon Intensity API | region, forecast/actual intensity, from/to timestamps, generation mix where available | Public API; inspect endpoint response and update cadence before defining cursor. |
| Open-Meteo | location, timestamp, temperature, precipitation, wind and selected forecast variables | Public API; historical availability and usage terms depend on endpoint/product. |
| Synthetic operations API | property key, job key, installer key, created/updated timestamps, status, planned/completed dates, equipment category, cost band | Generated locally; clearly synthetic and not real customer or company data. |

## 6. Initial analytical questions
- How do EPC rating distributions vary by local authority or region?
- How many synthetic jobs are created, scheduled, completed, delayed or cancelled over time?
- What are median time-to-completion and completion rates by installer and region?
- How do weather conditions coincide with installation delays? (Association, not causal attribution.)
- How does grid carbon intensity vary by time and region?
- Under stated assumptions, what is the estimated operational emissions difference for a hypothetical installation cohort?

## 7. Explicit exclusions for the MVP
- No claim that EPC data alone establishes heat-pump suitability.
- No live installer dispatch, customer-facing application or real personal data.
- No causal claims about weather and delays.
- No measured carbon-savings claims without metered baseline and post-installation data.
- No cloud deployment until the local pipeline is reliable and tested.

## 8. MVP acceptance criteria
1. A fresh clone can be set up from the README on Windows.
2. A first dlt run loads at least one real public source into DuckDB.
3. A repeat run does not create unintended duplicates for the chosen resource.
4. A failed request is logged and can be retried safely.
5. Source schema and key assumptions are documented.
6. Automated tests cover parsing/validation and synthetic source generation.
7. The README shows how to inspect the resulting DuckDB tables.



---

## 9. Requirements Traceability Framework

### 9.1 Assessment metadata

| Attribute | Value |
|---|---|
| Project | GreenGrid Energy |
| Requirements version | 0.2 |
| Assessment date | 20 December 2026 |
| Assessment owner | Mike A. Akinremi |
| Foundation Git commit | `790e52c` |
| Assessment scope | Phase 1 local engineering foundation |
| Original requirements version | 0.1 |
| Assessment type | Retrospective implementation traceability |

The original business context, functional requirements,
non-functional requirements, source inventory, analytical
questions, exclusions and MVP acceptance criteria remain
unchanged in intent.

This assessment adds implementation traceability and
delivery status without expanding the original MVP scope.

### 9.2 Delivery status definitions

| Status | Definition |
|---|---|
| Demonstrated | Implemented and verified within the controlled foundation scope |
| Partial | Some required capabilities are implemented, with outstanding work |
| Not started | Required implementation has not commenced |
| Accepted | All applicable acceptance criteria have been satisfied |

A demonstrated engineering capability does not necessarily
establish complete production readiness or MVP acceptance.

### 9.3 Traceability model

```mermaid
flowchart TD
    A[Business context] --> B[Business requirements]
    B --> C[Functional requirements]
    B --> D[Non-functional requirements]
    C --> E[Technical implementation]
    D --> E
    E --> F[Engineering experiments]
    E --> G[Automated tests]
    F --> H[Verification evidence]
    G --> H
    H --> I[Delivery assessment]
    I --> J[Outstanding requirements]
    I --> K[MVP acceptance assessment]
    J --> L[Development roadmap]
```

Traceability is maintained through stable requirement
identifiers, implementation references, verification
evidence and outstanding delivery obligations.

---

## 10. Functional Requirements Traceability Matrix

| ID | Capability | Status | Foundation evidence | Outstanding work |
|---|---|---|---|---|
| FR-01 | EPC ingestion | Not started | Source inventory and architecture | Authorised access, bounded extraction, pagination and testing |
| FR-02 | Carbon Intensity ingestion | Not started | Source inventory and architecture | REST ingestion, normalisation, persistence and testing |
| FR-03 | Weather ingestion | Not started | Source inventory and architecture | Historical and forecast extraction, location mapping and testing |
| FR-04 | Synthetic operations source | Partial | Synthetic installations and test fixtures | Properties, installers, lifecycle events, timestamps and explicit synthetic markers |
| FR-05 | Raw and normalised storage | Partial | DuckDB ingestion, nested normalisation and raw payload preservation | Consistent source-aligned storage for all real sources |
| FR-06 | Repeatability and incremental extraction | Partial | Repeated merge loads and duplicate prevention | Automatic source cursors, backfills and deterministic replay |
| FR-07 | Append and merge processing | Demonstrated | Append-based quarantine and merge-based current-state processing | Apply demonstrated strategies to real source observations and entities |
| FR-08 | Metadata and monitoring | Partial | dlt metadata, batch audit and load lineage | Source freshness, failed-request monitoring and operational alerts |
| FR-09 | Business validation and integrity | Partial | Eight validation rules, quarantine, safe merge and logical integrity checks | Timestamp validation, cross-source integrity and real-source validation |
| FR-10 | SCD Type 2 history | Not started | Current-state merge and decision auditing | Historical versioning, effective dates and temporal integrity |
| FR-11 | Curated analytical datasets | Not started | Exploratory SQL metrics | Silver transformations, Gold models and analytical publication |

### 10.1 Functional requirement distribution

| Status | Count |
|---|---:|
| Demonstrated | 1 |
| Partial | 5 |
| Not started | 5 |
| Total | 11 |

This distribution measures requirement delivery states.

It is not a weighted measure of engineering effort,
project completion or production readiness.

---

## 11. Detailed Functional Requirement Evidence

### 11.1 FR-01: EPC ingestion

Status: Not started.

The source has been identified in the original source
inventory and target architecture.

No authorised EPC extraction has yet been demonstrated.

Outstanding acceptance evidence:

- Confirm current access requirements and permitted use.
- Establish secure credential configuration.
- Implement bounded pilot extraction.
- Handle pagination and response errors.
- Document certificate identifiers and source schema.
- Demonstrate persistence and repeatable ingestion.

The initial implementation must avoid unnecessary
address-level data collection.

### 11.2 FR-02: Carbon Intensity ingestion

Status: Not started.

The Carbon Intensity API is the planned first real
public source for Phase 2.

Outstanding acceptance evidence:

- Inspect actual API response structures.
- Implement bounded REST extraction.
- Normalise observations and forecasts.
- Establish timestamp and regional semantics.
- Load records into DuckDB.
- Verify repeated runs and duplicate prevention.
- Test parsing and request failure handling.

The exact resource keys and cursor strategy must
be based on verified source behaviour.

### 11.3 FR-03: Weather ingestion

Status: Not started.

Open-Meteo has been identified as the planned weather
source for selected pilot locations.

Outstanding acceptance evidence:

- Confirm endpoint selection and usage requirements.
- Implement historical and forecast extraction.
- Normalise timestamped weather observations.
- Establish location identifiers.
- Validate units and temporal semantics.
- Test response parsing and persistence.

Weather observations must not be interpreted as
evidence of causal installation delays.

### 11.4 FR-04: Synthetic operations source

Status: Partial.

Implemented foundation capabilities:

- Synthetic installation records.
- Synthetic installation identifiers.
- Installation status and cost attributes.
- Nested equipment attributes.
- Controlled valid and invalid test populations.
- Reusable test record factories.

Implementation references:

- [First installation pipeline](../notebooks/01_first_dlt_pipeline.py)
- [Business validation experiment](../notebooks/12_business_rule_validation.py)
- [Persistent quarantine experiment](../notebooks/13_persistent_quarantine.py)
- [Safe merge experiment](../notebooks/14_safe_merge.py)
- [Shared test fixtures](../tests/conftest.py)

Outstanding acceptance evidence:

- Reusable synthetic source generation module.
- Synthetic property and installer entities.
- Explicit job lifecycle events.
- Created and updated timestamps.
- Planned and completed dates.
- Reproducible generation configuration.
- Explicit synthetic record markers.
- Automated source generation tests.

Existing experimental records are synthetic, but the
complete planned operations source is not yet implemented.

### 11.5 FR-05: Raw and normalised storage

Status: Partial.

Implemented foundation capabilities:

- Local DuckDB persistence using dlt.
- Nested equipment attribute normalisation.
- Raw logical payload preservation.
- Accepted business record persistence.
- Quarantine and validation error persistence.

Implementation references:

- [First installation pipeline](../notebooks/01_first_dlt_pipeline.py)
- [Schema evolution experiment](../notebooks/04_validate_schema_evolution.py)
- [Persistent quarantine module](../src/green_grid/validation/quarantine.py)
- [Installation pipeline integration tests](../tests/integration/test_installation_pipeline.py)
- [Quarantine integration tests](../tests/integration/test_quarantine_integration.py)

Outstanding acceptance evidence:

- Consistent source-aligned storage for external APIs.
- Source-specific normalisation rules.
- Explicit raw retention policies.
- Real-source schema verification.
- Reproducible extraction and loading.

Existing raw payload preservation uses logical
JSON-encoded representations rather than guaranteed
byte-for-byte preservation of original HTTP responses.

### 11.6 FR-06: Repeatability and incremental extraction

Status: Partial.

Implemented foundation capabilities:

- Repeated loading without duplicate installation keys
  in controlled merge experiments.
- Existing record updates.
- New record insertion.
- Partial-batch loading.
- Preservation of unaffected destination records.

Implementation references:

- [First installation pipeline](../notebooks/01_first_dlt_pipeline.py)
- [Merge operation integration tests](../tests/integration/test_merge_operations.py)
- [Safe merge module](../src/green_grid/validation/safe_merge.py)

Outstanding acceptance evidence:

- Automatic source cursor configuration.
- Source-specific incremental extraction.
- Cursor persistence and recovery.
- Late-arriving record handling.
- Controlled historical backfills.
- Deterministic source event identity.
- Replay and restart verification.

Manual selection of new installation records during
foundation experiments is not automatic incremental
extraction.

Generated batch UUIDs do not establish deterministic
event replay.

### 11.7 FR-07: Append and merge processing

Status: Demonstrated.

Implemented foundation capabilities:

- Append-based raw and quarantine evidence loading.
- Merge-based current installation state.
- Merge-based safe update processing.
- Stable installation identifiers as merge keys.
- Record insertion and updating.
- Controlled repeated-load verification.

Implementation references:

- [First installation pipeline](../notebooks/01_first_dlt_pipeline.py)
- [Persistent quarantine experiment](../notebooks/13_persistent_quarantine.py)
- [Safe merge experiment](../notebooks/14_safe_merge.py)
- [Merge operation integration tests](../tests/integration/test_merge_operations.py)
- [Quarantine integration tests](../tests/integration/test_quarantine_integration.py)
- [Safe merge integration tests](../tests/integration/test_safe_merge_integration.py)

The underlying append and merge strategies have been
demonstrated within the controlled foundation scope.

Outstanding source-specific application:

- Append real time-series observations and events.
- Establish appropriate event identity.
- Merge mutable external entities using verified keys.
- Test source-specific replay behaviour.

A dlt merge key is not equivalent to a physical
database primary-key constraint.

### 11.8 FR-08: Metadata and monitoring

Status: Partial.

Implemented foundation capabilities:

- Inspection of dlt load metadata.
- Pipeline state and schema version inspection.
- Technical load identifier verification.
- Batch-level quality audit records.
- Record-level processing decisions.
- Logical lineage checks.

Implementation references:

- [Pipeline metadata inspection](../notebooks/03_inspect_pipeline_metadata.py)
- [Persistent quarantine module](../src/green_grid/validation/quarantine.py)
- [Safe merge module](../src/green_grid/validation/safe_merge.py)
- [Logical integrity verification](../notebooks/15_logical_integrity_verification.py)

Outstanding acceptance evidence:

- Real-source freshness monitoring.
- Request failure classification.
- Structured operational logging.
- Retry and recovery monitoring.
- Operational alerting.
- Run-level service indicators.

Existing batch audit records describe prepared
processing outcomes and are not a complete
operational monitoring system.

### 11.9 FR-09: Business validation and integrity

Status: Partial.

Implemented foundation capabilities:

- Required installation identifier validation.
- Required location validation.
- Approved installation status validation.
- Numeric installation cost validation.
- Positive installation cost validation.
- Approved equipment type validation.
- Positive equipment capacity validation.
- Duplicate incoming identifier detection.
- Persistent quarantine.
- Business-aware safe merge.
- Logical database relationship verification.

Implementation references:

- [Installation validation rules](../src/green_grid/validation/installation_rules.py)
- [Persistent quarantine module](../src/green_grid/validation/quarantine.py)
- [Safe merge module](../src/green_grid/validation/safe_merge.py)
- [Installation rule unit tests](../tests/unit/test_installation_rules.py)
- [Quarantine unit tests](../tests/unit/test_quarantine.py)
- [Safe merge unit tests](../tests/unit/test_safe_merge.py)
- [Logical integrity verification](../notebooks/15_logical_integrity_verification.py)

Outstanding acceptance evidence:

- Source timestamp validity rules.
- Cross-source property and installer relationships.
- Real-source validation contracts.
- Explicit financial precision.
- Operational data quality thresholds.
- Recovery and replay verification.

Logical integrity checks do not imply that physical
foreign-key or uniqueness constraints are enforced.

### 11.10 FR-10: Historical versioning

Status: Not started.

Current-state merge processing and decision auditing
provide useful foundational concepts.

They do not constitute an SCD Type 2 implementation.

Outstanding acceptance evidence:

- Historical entity model.
- Business and version identifiers.
- Effective start and end timestamps.
- Current-record indicators.
- Change detection.
- Late-arriving change policy.
- Temporal overlap and uniqueness tests.
- Historical analytical queries.

### 11.11 FR-11: Curated analytical datasets

Status: Not started.

Exploratory SQL metrics have been calculated from
controlled installation datasets.

Implementation reference:

- [Installation validation and metrics](../notebooks/02_validate_installations.py)

These calculations are not equivalent to published
curated analytical tables.

Outstanding acceptance evidence:

- Standardised Silver datasets.
- Gold fact and dimension models.
- Installation operations metrics.
- Regional energy context.
- Documented analytical grain.
- Analytical model tests.
- Business-facing reporting.

---

## 12. Non-functional Requirements Register

The following identifiers are assigned retrospectively
to the seven original non-functional requirements.

| ID | Original requirement |
|---|---|
| NFR-01 | Reproducible local setup on Windows with Python 3.11 |
| NFR-02 | Secrets stored outside source control in environment variables / dlt secret providers |
| NFR-03 | Modular source code, type hints where useful, structured logging and automated tests |
| NFR-04 | Idempotent/recoverable ingestion where the source API permits it |
| NFR-05 | Respect API terms, rate limits and access requirements |
| NFR-06 | Document lineage, assumptions, limitations and synthetic data generation |
| NFR-07 | No personal customer data; synthetic operational records only |

These identifiers preserve the original requirement
order and intent.

---

## 13. Non-functional Requirements Traceability

| ID | Status | Foundation evidence | Outstanding work |
|---|---|---|---|
| NFR-01 | Partial | Verified Windows environment, Python 3.11.9 and project configuration | Fresh clone verification and dependency reproducibility |
| NFR-02 | Partial | Git ignore controls, environment template and staged security checks | Manual credential review and real-source secret configuration |
| NFR-03 | Partial | Reusable validation modules, unit tests and integration tests | Consistent structured logging and source module implementation |
| NFR-04 | Partial | Controlled merge repeatability and safe merge recovery policy | API retries, deterministic replay and interruption recovery |
| NFR-05 | Not started | Access constraints documented in source inventory | Verify current API terms, limits and authorised access |
| NFR-06 | Partial | Architecture, quality, testing, lineage and ADR documentation | Complete real-source lineage and synthetic generator documentation |
| NFR-07 | Demonstrated | Controlled synthetic installation experiments and test fixtures | Maintain synthetic-only operational scope as sources expand |

### 13.1 Non-functional requirement distribution

| Status | Count |
|---|---:|
| Demonstrated | 1 |
| Partial | 5 |
| Not started | 1 |
| Total | 7 |

### 13.2 Environment and reproducibility references

- [Project README](../README.md)
- [Project configuration](../pyproject.toml)
- [Dependency entry point](../requirements.txt)
- [Environment tests](../tests/test_environment.py)
- [Project setup tests](../tests/test_project_setup.py)

### 13.3 Security references

- [Git ignore configuration](../.gitignore)
- [Environment configuration template](../.env.example)
- [Local-first architecture decision](adr/0001-local-first-architecture.md)

Automated security checks reduce the likelihood of
accidental credential inclusion.

They do not guarantee the absence of secrets.

Manual credential review remains necessary before
public repository publication.

### 13.4 Engineering quality references

- [Installation validation module](../src/green_grid/validation/installation_rules.py)
- [Persistent quarantine module](../src/green_grid/validation/quarantine.py)
- [Safe merge module](../src/green_grid/validation/safe_merge.py)
- [Testing and quality assurance](testing.md)
- [Data quality and governance](data_quality.md)

### 13.5 Governance and lineage references

- [System architecture](architecture.md)
- [Logical integrity verification](../notebooks/15_logical_integrity_verification.py)
- [Persistent quarantine decision](adr/0004-persistent-quarantine.md)
- [Safe merge decision](adr/0005-safe-merge-strategy.md)

---

## 14. MVP Acceptance Criteria Traceability

Stable acceptance identifiers are assigned to the
seven original MVP acceptance criteria.

| ID | Acceptance criterion | Status |
|---|---|---|
| AC-01 | Fresh clone setup on Windows | Pending |
| AC-02 | First real public source loaded into DuckDB | Pending |
| AC-03 | Repeat run without unintended duplicates | Partial |
| AC-04 | Failed request logged and safely retried | Pending |
| AC-05 | Source schema and key assumptions documented | Partial |
| AC-06 | Automated parsing, validation and generation tests | Partial |
| AC-07 | README instructions for DuckDB inspection | Pending verification |

### 14.1 Acceptance evidence matrix

| ID | Related requirements | Existing evidence | Remaining acceptance evidence |
|---|---|---|---|
| AC-01 | NFR-01, NFR-02 | Local environment and setup tests | Independent fresh clone setup |
| AC-02 | FR-01, FR-02, FR-03, FR-05 | Synthetic DuckDB ingestion | Successful real public source load |
| AC-03 | FR-06, FR-07, NFR-04 | Controlled merge integration tests | Repeat ingestion of the selected real source |
| AC-04 | FR-08, NFR-04, NFR-05 | Quality and schema failure investigation | Controlled HTTP failure, logging and retry |
| AC-05 | FR-05, FR-09, NFR-06 | Synthetic schema and logical key documentation | Verified real-source schema and key semantics |
| AC-06 | FR-04, FR-09, NFR-03 | Validation and integration tests | API parsing and synthetic generator tests |
| AC-07 | FR-05, NFR-01, NFR-06 | README and DuckDB inspection scripts | Final README navigation and executable inspection instructions |

The original MVP requires at least one real public
source to be loaded successfully.

It does not require all three external sources to be
implemented before that individual criterion can pass.

### 14.2 Acceptance assessment

No complete MVP acceptance decision is recorded
at this foundation assessment.

The foundation provides tested engineering capabilities
that support future acceptance.

The original acceptance criteria must be evaluated
against actual source integration evidence.

---

## 15. Engineering Evidence Baseline

| Evidence | Verified foundation result |
|---|---|
| Foundation Git commit | `790e52c` |
| Reusable Python modules | 6 |
| Engineering experiment scripts | 15 |
| Automated test files | 12 |
| Test fixture files | 2 |
| Business validation rules | 8 |
| Unit tests | 138 |
| Integration tests | 29 |
| Environment and setup tests | 6 |
| Total automated tests | 173 passed |
| Validation statements | 156 |
| Validation branches | 52 |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical integrity checks | 70 of 70 passed |
| Experimental DuckDB databases | 7 |
| Business and monitoring tables | 14 |
| dlt metadata tables | 21 |
| Architecture Decision Records | 5 |
| ADR documentation verification checks | 83 of 83 passed |

The automated test and coverage figures describe the
previously executed foundation regression suite.

Coverage applies to the reusable validation package,
not the entire repository.

The logical integrity checks were performed separately
against controlled experimental database snapshots.

The ADR verification checks establish documentation
structure, references and selected evidence consistency.

They are not additional automated application tests.

### 15.1 Data quality evidence

| Evidence | Verified result |
|---|---:|
| Synthetic source records | 13 |
| Accepted records | 3 |
| Quarantined records | 10 |
| Validation violations | 13 |

The deliberately defective synthetic population
was designed to exercise validation behaviour.

Its rejection rate is not representative of a
real operational installation source.

### 15.2 Safe merge evidence

| Evidence | Verified result |
|---|---:|
| Baseline installation records | 4 |
| Incoming updates | 6 |
| Accepted updates | 4 |
| Rejected updates | 2 |
| Final installation records | 5 |
| Previously valid costs preserved | GBP 15,700 |
| Final installation costs | GBP 41,200 |
| Final cost completeness | 100% |
| Financial reconciliation difference | GBP 0 |

The preserved financial values are synthetic
engineering evidence, not realised commercial savings.

---

## 16. Requirements Delivery Dependencies

```mermaid
flowchart TD
    A[Phase 1 engineering foundation]
    A --> B[Real public API ingestion]
    B --> C[FR-01 EPC ingestion]
    B --> D[FR-02 Carbon Intensity ingestion]
    B --> E[FR-03 Weather ingestion]

    A --> F[FR-04 Synthetic operations source]

    C --> G[FR-05 Source persistence]
    D --> G
    E --> G
    F --> G

    G --> H[FR-06 Incremental extraction]
    G --> I[FR-07 Append and merge]
    G --> J[FR-08 Metadata and monitoring]
    G --> K[FR-09 Validation and integrity]

    H --> L[FR-10 Historical modelling]
    I --> L
    K --> L

    G --> M[FR-11 Curated analytical datasets]
    L --> M

    J --> N[MVP acceptance verification]
    K --> N
    M --> O[Extended analytical platform]
```

This diagram illustrates development dependencies.

It is not a formal critical-path schedule.

Complete Gold-layer publication is an extended
platform objective rather than an additional
original MVP acceptance criterion.

---

## 17. Outstanding Delivery Priorities

| Priority | Capability | Related requirements |
|---|---|---|
| 1 | Real Carbon Intensity API ingestion | FR-02, FR-05 |
| 2 | REST parsing and request failure handling | FR-08, NFR-04, NFR-05 |
| 3 | Real-source repeatability and cursor assessment | FR-06, FR-07 |
| 4 | Weather and authorised EPC ingestion | FR-01, FR-03 |
| 5 | Reusable synthetic operations source | FR-04 |
| 6 | Timestamp and cross-source validation | FR-09 |
| 7 | Source freshness and operational monitoring | FR-08 |
| 8 | Deterministic replay and historical modelling | FR-06, FR-10 |
| 9 | Silver and Gold analytical datasets | FR-11 |
| 10 | Independent setup and acceptance verification | NFR-01, AC-01 to AC-07 |

These priorities are provisional engineering
sequencing decisions.

They may change as actual source behaviour,
access constraints and technical dependencies
become better understood.

---

## 18. Requirements Change Management

Future requirement changes should record:

1. The affected requirement identifier.
2. The reason for the proposed change.
3. The business and technical implications.
4. The affected implementation components.
5. The affected acceptance criteria.
6. The required verification evidence.
7. The updated delivery status.

Existing requirement identifiers should remain stable.

New requirements should receive new identifiers.

A requirement must not be marked as accepted solely
because its implementation file exists.

Acceptance requires appropriate verification evidence.

---

## 19. Related Engineering Documentation

- [Project README](../README.md)
- [System architecture](architecture.md)
- [Data quality and governance](data_quality.md)
- [Testing and quality assurance](testing.md)
- [ADR-0001: Local-first architecture](adr/0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](adr/0002-dlt-and-duckdb.md)
- [ADR-0003: Schema contract strategy](adr/0003-schema-contract-strategy.md)
- [ADR-0004: Persistent quarantine](adr/0004-persistent-quarantine.md)
- [ADR-0005: Safe merge strategy](adr/0005-safe-merge-strategy.md)

---

## 20. Assessment Summary

The GreenGrid Energy foundation demonstrates
controlled local ingestion, append and merge
processing, schema evolution, schema contracts,
business validation, persistent quarantine,
safe merge and automated verification.

Of the 11 functional requirements:

- One is demonstrated within the foundation scope.
- Five are partially implemented.
- Five have not commenced.

Of the seven non-functional requirements:

- One is demonstrated within the foundation scope.
- Five are partially implemented.
- One has not commenced.

The original MVP acceptance criteria remain
subject to real-source integration and independent
acceptance verification.

The next engineering priority is to extend the
tested foundation to real public API ingestion
without weakening its existing quality controls.
