
# Engineering Development Roadmap

**Project:** UK Home Decarbonisation and Heat Pump Deployment Intelligence Platform

**Organisation:** GreenGrid Energy (fictional)

**Author:** Mike A. Akinremi

**Version:** 1.0

**Date documented:** 20 December 2026

**Foundation commit:** `790e52c`

---

## 1. Purpose

This roadmap defines the progressive implementation of a local-first
data engineering and analytics platform supporting home
decarbonisation and heat pump deployment intelligence.

Development is organised around demonstrated engineering capabilities,
business requirements, dependencies and measurable acceptance criteria.

The project is a portfolio and learning implementation, not an
operational commercial energy platform.

Delivery is milestone-based rather than governed by fixed dates.

---

## 2. Current engineering baseline

| Engineering capability | Current evidence |
|---|---|
| Experimental Python scripts | 15 |
| Experimental source lines | 6,326 |
| Automated tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical integrity checks | 70 passed |
| Experimental DuckDB databases | 7 |
| Architecture Decision Records | 5 |
| Functional requirements | 11 |
| Non-functional requirements | 7 |
| MVP acceptance criteria | 7 |

The current implementation demonstrates synthetic ingestion,
schema evolution, schema contracts, business validation,
persistent quarantine and business-aware safe merge.

Coverage applies specifically to the validation package.

Real external API ingestion, historical modelling, orchestration,
cloud deployment and business intelligence remain outstanding.

---

## 3. Development principles

- Implement locally before introducing cloud infrastructure.
- Deliver working vertical slices before increasing system complexity.
- Preserve source evidence and technical lineage.
- Separate structural validation from business validation.
- Make failure handling explicit and testable.
- Protect business-critical information during updates.
- Prefer reusable modules over duplicated pipeline logic.
- Use isolated and reproducible automated tests.
- Introduce dependencies only when they serve a defined purpose.
- Distinguish demonstrated outcomes from proposed capabilities.

---

## 4. Delivery phase register

| ID | Phase | Status |
|---|---|---|
| P01 | Foundation and local data engineering | In progress |
| P02 | Real-world API ingestion | Not started |
| P03 | Advanced ingestion engineering | Not started |
| P04 | Data lake and medallion architecture | Not started |
| P05 | Analytics engineering | Not started |
| P06 | Orchestration and deployment | Not started |
| P07 | Business intelligence and delivery | Not started |
| EXT-01 | Optional Azure and AWS cloud migration | Deferred |

Status is updated only when supported by implementation evidence.

---

## 5. Phase 1 - Foundation and local data engineering

### Objective

Establish a reliable local engineering environment and demonstrate
fundamental ingestion, validation and persistence capabilities.

### Demonstrated capabilities

- Python virtual environment and project packaging.
- dlt ingestion into DuckDB.
- Business-key-based merge operations.
- Schema evolution and schema enforcement.
- Domain-specific business validation.
- Persistent quarantine.
- Business-aware safe merge.
- Automated unit and integration testing.
- Logical integrity verification.
- Initial Git foundation commit.
- Architecture and requirements documentation.

### Remaining milestones

| ID | Deliverable |
|---|---|
| P01-M01 | Complete development roadmap |
| P01-M02 | Consolidate README and repository navigation |
| P01-M03 | Complete repository-wide documentation verification |
| P01-M04 | Commit documentation and integrity verification implementation |
| P01-M05 | Verify credential safety and repository publication readiness |

### Exit criteria

- All required foundation documentation verified.
- Repository integrity and whitespace checks pass.
- Existing automated regression baseline remains valid.
- No generated databases or credentials committed.
- Manual credential review completed.
- Working tree clean after the intended commits.

Public GitHub publication requires explicit approval.

---

## 6. Phase 2 - Real-world API ingestion

### Objective

Extend the demonstrated ingestion foundation to external data sources.

### Source implementation sequence

| ID | Source | Priority |
|---|---|---|
| P02-M01 | UK Carbon Intensity API | First |
| P02-M02 | Open-Meteo API | Second |
| P02-M03 | EPC Open Data API | Third |
| P02-M04 | Reproducible synthetic installation source | Fourth |

### P02-M01: UK Carbon Intensity API

Implement an initial end-to-end ingestion slice.

Activities:

- Review current official API documentation and usage conditions.
- Inspect representative JSON responses.
- Identify source grain, timestamps and business keys.
- Configure HTTP extraction and response validation.
- Normalise nested source structures.
- Load source-aligned records into DuckDB.
- Reconcile extracted and persisted records.
- Implement automated response parsing tests.

Potential analytical attributes include forecast and actual carbon
intensity, intensity classification and observation intervals.

The final schema will be determined from verified API responses.

### P02-M02: Open-Meteo API

Implement weather extraction for a controlled set of locations.

Activities:

- Review endpoint availability and usage conditions.
- Define location identifiers and geographic coverage.
- Extract selected historical weather observations.
- Validate units, timestamps and missing observations.
- Persist source-aligned weather records.

### P02-M03: EPC Open Data API

Implement property energy performance extraction.

Activities:

- Confirm current authentication and access requirements.
- Configure credentials outside source control.
- Review licensing and permitted data usage.
- Inspect available certificate fields.
- Establish a controlled geographic extraction scope.
- Implement pagination where required.
- Protect property-level information from unnecessary exposure.

EPC attributes will support opportunity screening rather than
definitive heat pump suitability assessments.

### P02-M04: Synthetic installation source

Replace manually edited experimental batches with a reproducible
synthetic source generator.

Include controlled installation identifiers, installer identifiers,
locations, statuses, costs, equipment and relevant timestamps.

Synthetic records must remain explicitly distinguishable from
external source observations.

### Exit criteria

- At least one real public API successfully ingested.
- Source grain and business keys documented.
- Extraction and persistence independently reconciled.
- Credentials excluded from Git.
- Representative parsing and validation tests pass.
- Source-specific assumptions and usage conditions documented.

---

## 7. Phase 3 - Advanced ingestion engineering

### Objective

Improve repeatability, recoverability and operational reliability.

| ID | Deliverable |
|---|---|
| P03-M01 | Source-specific incremental extraction |
| P03-M02 | Pagination and controlled backfills |
| P03-M03 | Timeout, retry and rate-limit handling |
| P03-M04 | Stable event identity and replay-safe processing |
| P03-M05 | Late-arriving and out-of-order record handling |
| P03-M06 | Historical record versioning |
| P03-M07 | Canonical data quality contracts |
| P03-M08 | Operational audit and recovery procedures |

### Engineering considerations

Incremental cursor behaviour must be based on actual source
semantics rather than assumed timestamp ordering.

Historical modelling will distinguish source observation time,
ingestion time and business-effective time where appropriate.

Retry policies must respect source-specific rate limits.

Critical numeric attributes require explicit precision and
persistence tests.

Quarantine disposition values should follow a shared canonical
contract.

### Exit criteria

- Repeated processing does not introduce unintended duplicates.
- Incremental processing captures eligible source changes.
- Failed requests produce observable and recoverable outcomes.
- Backfills do not corrupt current-state datasets.
- Historical changes are retained where required.
- Replay and recovery scenarios have automated tests.

---

## 8. Phase 4 - Data lake and medallion architecture

### Objective

Establish a reproducible local analytical storage architecture.

| ID | Deliverable |
|---|---|
| P04-M01 | Bronze source-aligned datasets |
| P04-M02 | Parquet persistence and partitioning |
| P04-M03 | Silver standardisation and validation |
| P04-M04 | Gold analytical dataset foundations |
| P04-M05 | Storage and transformation reconciliation |
| P04-M06 | Local performance and partitioning assessment |

### Layer responsibilities

| Layer | Responsibility |
|---|---|
| Bronze | Preserve source-aligned information and ingestion metadata |
| Silver | Standardise, validate, deduplicate and manage history |
| Gold | Expose governed analytical datasets and business metrics |

DuckDB will remain the initial local analytical engine.

Partitioning will be based on observed access patterns and
source characteristics rather than arbitrary directory structures.

### Exit criteria

- Layer responsibilities and schemas documented.
- Source-to-target reconciliation established.
- Parquet datasets readable through the selected analytical engine.
- Data quality failures remain traceable.
- Generated data remains excluded from Git.
- Reproduction instructions are available.

---

## 9. Phase 5 - Analytics engineering

### Objective

Transform validated data into reliable analytical models.

| ID | Deliverable |
|---|---|
| P05-M01 | dbt project and DuckDB integration |
| P05-M02 | Staging and intermediate models |
| P05-M03 | Dimensional model design |
| P05-M04 | Fact and dimension implementation |
| P05-M05 | Historical dimension management |
| P05-M06 | dbt tests, documentation and lineage |
| P05-M07 | Business metric definitions |

### Candidate analytical models

| Model | Proposed grain |
|---|---|
| dim_date | One row per calendar date |
| dim_location | One row per defined geographic entity |
| dim_installer | One row per installer version where history is required |
| dim_property | One row per property version where justified |
| fact_installation | One row per installation at the defined fact grain |
| fact_installation_event | One row per installation event |
| fact_carbon_intensity | One row per observation interval and applicable geography |
| fact_weather | One row per location and observation interval |
| fact_epc_certificate | One row per energy performance certificate |

These are candidate models. Final grains and relationships
depend on verified source data and analytical requirements.

### Exit criteria

- Model grains explicitly defined.
- Business keys and surrogate key strategies documented.
- Required uniqueness and relationship tests pass.
- Business metrics reconcile to validated source datasets.
- Historical modelling behaviour verified.
- Analytical models have documented lineage.

---

## 10. Phase 6 - Orchestration and deployment

### Objective

Automate reliable pipeline execution and engineering quality gates.

| ID | Deliverable |
|---|---|
| P06-M01 | Dagster asset and dependency definitions |
| P06-M02 | Scheduled execution and controlled retries |
| P06-M03 | Operational logging and monitoring |
| P06-M04 | Docker-based execution environment |
| P06-M05 | Reproducible dependency management |
| P06-M06 | GitHub Actions continuous integration |
| P06-M07 | Failure recovery and operational runbook |

### Exit criteria

- Pipeline dependencies are explicit.
- Failed executions are observable.
- Recovery procedures are documented and tested.
- Automated tests execute in an isolated environment.
- Dependency versions are reproducible.
- Secrets are supplied securely at runtime.
- CI quality gates prevent unacceptable changes.

Containerisation and orchestration do not replace source-level
validation or business reconciliation.

---

## 11. Phase 7 - Business intelligence and delivery

### Objective

Convert governed analytical data into actionable business intelligence.

| ID | Deliverable |
|---|---|
| P07-M01 | Power BI semantic model |
| P07-M02 | Installation performance dashboard |
| P07-M03 | Regional decarbonisation opportunity dashboard |
| P07-M04 | Weather and installation performance analysis |
| P07-M05 | Carbon intensity and scenario analysis |
| P07-M06 | Executive findings and recommendations |
| P07-M07 | Portfolio presentation and reproduction guide |

### Proposed business questions

- Which regions contain greater potential for property energy improvements?
- How do installation statuses and completion rates vary?
- Where are installation delays concentrated?
- How does installer performance vary across controlled cohorts?
- Are weather observations associated with installation outcomes?
- How does electricity carbon intensity vary over time?
- What hypothetical emissions scenarios can be evaluated?

### Exit criteria

- Dashboard measures reconcile to Gold datasets.
- Metric denominators and missing-data treatment are documented.
- Synthetic and external observations remain distinguishable.
- Analytical limitations are clearly communicated.
- Associations are not presented as causal findings.
- Hypothetical emissions are not presented as measured savings.
- Portfolio documentation supports independent review.

---

## 12. Optional cloud migration extension

### Objective

Demonstrate how a reliable local data platform can be migrated
to cloud-managed infrastructure.

This extension is deferred until the local implementation is
sufficiently reproducible and reliable.

### Candidate service mapping

| Capability | Local | Azure candidate | AWS candidate |
|---|---|---|---|
| Object storage | Local Parquet | ADLS Gen2 | Amazon S3 |
| Pipeline execution | Python and dlt | Container Apps Jobs | ECS Fargate |
| Analytical processing | DuckDB | Azure Databricks | AWS Glue |
| Analytical serving | DuckDB | Databricks SQL | Athena |
| Secret management | Environment configuration | Key Vault | Secrets Manager |
| Monitoring | Local logs | Azure Monitor | CloudWatch |
| Access control | Local permissions | Managed identities and RBAC | IAM |

Service selections are illustrative and subject to cost,
security, compatibility and deployment assessment.

### Migration deliverables

- Source and target architecture assessment.
- Data migration strategy.
- Security and access control design.
- Migration validation and reconciliation.
- Performance and cost comparison.
- Recovery and rollback plan.
- Documented infrastructure teardown procedures.

No paid cloud resources will be provisioned without approval.

---

## 13. Delivery dependencies

```mermaid
flowchart TD
    P01[Foundation] --> P02[Real API ingestion]
    P02 --> P03[Advanced ingestion]
    P03 --> P04[Medallion architecture]
    P04 --> P05[Analytics engineering]
    P05 --> P06[Orchestration and deployment]
    P05 --> P07[Business intelligence]
    P06 --> P07
    P07 --> EXT[Optional cloud migration]
```

The sequence represents primary delivery dependencies.

Testing, documentation, security and data governance continue
throughout all phases.

Individual capabilities may be introduced earlier where they
support a working vertical slice.

---

## 14. Engineering risk register

| ID | Risk | Mitigation |
|---|---|---|
| R01 | External API schema changes | Source contracts and regression tests |
| R02 | Rate limits and unavailable endpoints | Controlled retries and backoff |
| R03 | Credential exposure | External secrets and pre-publication review |
| R04 | Duplicate source events | Stable identities and replay tests |
| R05 | Invalid values overwrite valid information | Business-aware merge policies |
| R06 | Missing or rejected records bias metrics | Completeness and rejection monitoring |
| R07 | Inconsistent geographic coverage | Explicit geography and source-grain definitions |
| R08 | Historical updates arrive out of order | Source-specific ordering and history policies |
| R09 | Numeric precision is lost | Explicit types and precision tests |
| R10 | Local environments cannot reproduce results | Dependency locking and isolated execution |
| R11 | Property-level information is unnecessarily exposed | Data minimisation and usage review |
| R12 | Unexpected cloud expenditure | Budgets, approval and teardown controls |

Risk mitigations are proposed unless supported by documented
implementation evidence.

---

## 15. Requirements alignment

| Phase | Primary functional requirements |
|---|---|
| P01 | FR-04, FR-05, FR-06, FR-07, FR-08, FR-09 |
| P02 | FR-01, FR-02, FR-03, FR-04, FR-05 |
| P03 | FR-06, FR-07, FR-08, FR-09, FR-10 |
| P04 | FR-05, FR-09, FR-11 |
| P05 | FR-09, FR-10, FR-11 |
| P06 | FR-06, FR-08, FR-09 |
| P07 | FR-11 |

This mapping identifies planned delivery contributions.
It does not establish that a requirement has been satisfied.

The requirements traceability matrix remains the authoritative
record of requirement delivery status.

---

## 16. Progress and change management

Milestones use the following status vocabulary:

- Not started
- In progress
- Blocked
- Completed
- Deferred

A milestone is completed only when its defined acceptance criteria
are supported by implementation and verification evidence.

Roadmap changes should record:

- Reason for the change.
- Affected requirements and dependencies.
- Revised acceptance criteria.
- Technical and business implications.
- Relevant architectural decisions.

---

## 17. Immediate next actions

Complete the remaining Phase 1 repository preparation milestones.

Then begin P02-M01 with the UK Carbon Intensity API.

The first real-source implementation will establish:

1. Official API documentation review.
2. Controlled HTTP request.
3. JSON response inspection.
4. Source grain and key definition.
5. Python and dlt resource implementation.
6. DuckDB persistence.
7. Independent SQL reconciliation.
8. Automated parsing and ingestion tests.

Advanced incremental extraction will be introduced after the
initial source behaviour has been understood.

---

## 18. Related documentation

- [Project README](../README.md)
- [System architecture](architecture.md)
- [Requirements and traceability](requirements.md)
- [Data quality and governance](data_quality.md)
- [Testing and quality assurance](testing.md)
- [Engineering experiments catalogue](engineering_experiments.md)
- [ADR-0001: Local-first architecture](adr/0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](adr/0002-dlt-and-duckdb.md)
- [ADR-0003: Schema contract strategy](adr/0003-schema-contract-strategy.md)
- [ADR-0004: Persistent quarantine](adr/0004-persistent-quarantine.md)
- [ADR-0005: Safe merge strategy](adr/0005-safe-merge-strategy.md)
