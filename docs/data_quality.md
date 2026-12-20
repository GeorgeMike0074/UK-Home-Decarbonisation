
# GreenGrid Energy — Data Quality and Governance Framework

## UK Home Decarbonisation and Heat Pump Deployment Intelligence Platform

| Document attribute | Value |
|---|---|
| Version | 1.0 |
| Author | Mike A. Akinremi |
| Evidence date | 19 December 2026 |
| Status | Foundation capabilities verified |
| Data classification | Synthetic experimental data |
| Foundation Git commit | `790e52c` |

---

## 1. Purpose and Scope

This document defines the data quality and governance framework
for the GreenGrid Energy data platform.

Its purpose is to establish controls that protect the completeness,
validity, consistency, uniqueness, traceability and business
integrity of ingested information.

The current framework has been demonstrated using controlled
synthetic installation datasets, Python, dlt and DuckDB.

Real public API ingestion, production monitoring and enterprise
governance controls remain planned.

The experimental results must not be interpreted as real-world
installation performance or commercial outcomes.

---

## 2. Data Quality Objectives

The framework is designed to:

1. Detect structurally incompatible source records.
2. Identify invalid business values.
3. Prevent duplicate installation identifiers within incoming batches.
4. Preserve rejected source records for investigation.
5. Record individual validation failures.
6. Protect valid destination values during updates.
7. Reconcile incoming records with processing decisions.
8. Maintain technical and business lineage.
9. Support repeatable quality verification.
10. Prevent misleading analytical interpretations.

---

## 3. Data Quality Dimensions

| Dimension | Current control | Maturity |
|---|---|---|
| Completeness | Required fields and cost completeness checks | Demonstrated |
| Validity | Schema contracts and business validation rules | Demonstrated |
| Uniqueness | Batch duplicate detection and logical key verification | Demonstrated |
| Consistency | Relationship checks and reconciliation | Demonstrated |
| Accuracy | Comparison against controlled expected values | Demonstrated experimentally |
| Timeliness | Processing timestamps | Partially demonstrated |

Real-world accuracy requires comparison against authoritative
source information.

Source freshness thresholds and timeliness service-level
objectives will be defined during real API integration.

---

## 4. Data Quality Control Architecture

The framework applies complementary controls rather than relying
on a single validation mechanism.

```mermaid
flowchart TD
    A[Incoming source records]
    A --> B[Business validation]
    B --> C{Processing decision}

    C -->|Valid| D[Accepted records]
    C -->|Invalid| E[Quarantine]
    C -->|Recoverable cost error| F[Safe merge evaluation]

    F --> G{Revalidated candidate valid?}
    G -->|Yes| H[Partial update]
    G -->|No| E

    H --> I[Accepted update]
    H --> E

    D --> J[dlt structural controls]
    I --> J
    E --> K[Raw payload and error evidence]

    J --> L[(DuckDB)]
    K --> L

    L --> M[Reconciliation and lineage checks]
    L --> N[SQL quality reporting]

    O[Unit and integration tests] -.-> B
    O -.-> F
    O -.-> J
```

This diagram represents complementary capabilities demonstrated
across independent experiments.

It is not a single currently deployed production pipeline.

---

## 5. Structural Data Quality

### 5.1 Schema contracts

dlt schema contracts provide controls over tables, columns and
data-type changes.

The experiments evaluated four strategies.

| Strategy | Intended behaviour | Principal risk |
|---|---|---|
| evolve | Permit supported schema changes | Uncontrolled schema growth |
| freeze | Reject prohibited schema changes | Ingestion interruption |
| discard_row | Exclude incompatible records | Selection bias and record loss |
| discard_value | Exclude incompatible values | Missing information or unsafe updates |

### 5.2 Controlled schema evolution

The installation schema expanded from eight to twelve columns
when four equipment attributes were introduced.

The new attributes were:

- Equipment manufacturer.
- Equipment model.
- Seasonal coefficient of performance.
- Refrigerant.

Existing records remained available with NULL values for
attributes not supplied by historical source records.

The experiment demonstrated backward-compatible structural
expansion for the tested dataset.

### 5.3 Column contract enforcement

An unexpected `installer_rating` attribute was introduced
during a controlled schema contract experiment.

The freeze contract rejected the prohibited column.

Destination records remained unchanged.

### 5.4 Data-type contract enforcement

The value `"Unknown"` was supplied for a numeric installation
cost.

Under the tested freeze policy, dlt rejected the incompatible
type variation.

The attempted variant column was:

`installation_cost__v_text`

The failed load package was investigated and explicitly aborted.

The destination installation data remained unchanged.

### 5.5 Structural control limitations

Structural compatibility does not guarantee:

- Correct business meaning.
- Financial accuracy.
- Approved status values.
- Correct source event ordering.
- Safe update semantics.
- Appropriate analytical interpretation.

Business validation is therefore required in addition to
schema contracts.

---

## 6. Business Validation Rule Catalogue

The reusable installation validation engine is implemented in:

`src/green_grid/validation/installation_rules.py`

### 6.1 Rule definitions

| Rule | Field | Validation requirement |
|---|---|---|
| DQ001 | installation_id | Non-empty string |
| DQ002 | location | Non-empty string |
| DQ003 | status | Approved installation status |
| DQ004 | installation_cost | Valid finite numeric value |
| DQ005 | installation_cost | Strictly greater than zero |
| DQ006 | equipment.type | Approved equipment category |
| DQ007 | equipment.capacity_kw | Positive valid numeric value |
| DQ008 | installation_id | No duplicate identifier within the incoming batch |

### 6.2 Approved installation statuses

- Scheduled
- Completed
- Delayed
- Cancelled
- In Progress

These values are controlled business definitions for the
fictional installation system.

They are not externally mandated industry classifications.

### 6.3 Approved equipment categories

- Air Source Heat Pump
- Ground Source Heat Pump
- Water Source Heat Pump

### 6.4 Numeric validation

The numeric validation function accepts supported integer
values and finite floating-point values.

The following are rejected as numeric business values:

- Boolean values.
- Numeric strings.
- Non-numeric strings.
- Missing values.
- Non-finite floating-point values.

Installation cost and equipment capacity must additionally
be greater than zero.

Physical storage currently uses BIGINT for the observed
installation cost and capacity columns.

Fractional value preservation requires further verification.

### 6.5 Duplicate validation

Duplicate installation identifiers within the same incoming
batch are treated as ambiguous source records.

All occurrences of the duplicated identifier are rejected
under DQ008.

The current policy does not automatically select the first
or last occurrence.

This prevents arbitrary acceptance where source precedence
has not been established.

### 6.6 Validation error structure

Each validation failure records:

- Rule identifier.
- Affected field.
- Human-readable message.
- Rejected value.

A single source record may produce multiple validation errors.

---

## 7. Business Validation Experiment

### 7.1 Controlled dataset

The business validation experiment used thirteen synthetic
source records containing both valid and deliberately invalid
installation information.

| Metric | Observed result |
|---|---:|
| Source records | 13 |
| Accepted records | 3 |
| Rejected records | 10 |
| Individual rule violations | 13 |
| Acceptance rate | 23.08% |
| Rejection rate | 76.92% |
| Accepted installation cost | GBP 24,800 |

### 7.2 Rule violation distribution

| Rule | Violations |
|---|---:|
| DQ001 | 1 |
| DQ002 | 2 |
| DQ003 | 2 |
| DQ004 | 1 |
| DQ005 | 2 |
| DQ006 | 1 |
| DQ007 | 2 |
| DQ008 | 2 |
| Total | 13 |

The number of rule violations exceeds the number of rejected
records because some records violate multiple rules.

The rejection rate is intentionally high for negative testing.

It does not represent production source quality.

---

## 8. Persistent Quarantine Framework

### 8.1 Design objective

Rejected records must remain traceable and available for
investigation rather than silently disappearing.

The reusable quarantine preparation module is:

`src/green_grid/validation/quarantine.py`

### 8.2 Quarantine data flow

```mermaid
flowchart TD
    A[Incoming batch]
    A --> B[Preserve raw records]
    A --> C[Validate batch]

    C --> D[Accepted installations]
    C --> E[Quarantined installations]
    E --> F[Individual validation errors]

    B --> G[Batch reconciliation]
    D --> G
    E --> G
    F --> G

    G --> H[Batch audit]
```

### 8.3 Persisted datasets

| Dataset | Purpose | Observed rows |
|---|---|---:|
| raw_installations | Preserve incoming source occurrences | 13 |
| installations | Store accepted current-state installations | 3 |
| quarantined_installations | Preserve rejected record occurrences | 10 |
| validation_errors | Record individual rule violations | 13 |
| batch_audit | Record batch-level reconciliation | 1 |
| Total | Business and monitoring records | 40 |

The forty rows represent different entity grains.

They must not be interpreted as forty installations.

### 8.4 Source occurrence identity

Each source occurrence is identified using a combination of
batch identifier and source row number.

```text
source_record_id = batch_id + ":" + source_row_number
```

This allows rejected records to remain identifiable even
when their business installation identifier is missing
or duplicated.

### 8.5 Quarantine resolution

The current quarantine records are assigned a pending
resolution status.

A future operational resolution workflow should support:

1. Investigation of the original payload.
2. Identification of the responsible source owner.
3. Authorised correction or rejection.
4. Controlled reprocessing.
5. Recording the resolution decision.
6. Retention of original failure evidence.

An automated quarantine resolution and replay workflow
has not yet been implemented.

### 8.6 Quarantine limitations

Original payloads are preserved as logical JSON
representations rather than exact original source bytes.

The observed JSON-encoded fields are physically stored
as VARCHAR.

Batch UUID generation and append-based persistence do not
yet provide universal replay idempotency.

Multi-table transactional atomicity has not been established.

---

## 9. Schema Contract Impact on Business Metrics

### 9.1 Controlled comparison

The discard-row and discard-value experiments used
equivalent controlled source scenarios.

| Metric | Source batch | discard_row | discard_value |
|---|---:|---:|---:|
| Installation records | 5 | 4 | 5 |
| Completed installations | 3 | 3 | 3 |
| Completion rate | 60% | 75% | 60% |
| Records with known numeric cost | 4 | 4 | 4 |
| Cost completeness | 80% | 100% | 80% |
| Known installation cost | GBP 33,000 | GBP 33,000 | GBP 33,000 |

### 9.2 Analytical bias

The discard-row strategy excluded an incompatible
scheduled installation record.

The number of completed installations did not change.

However, the reported completion rate increased from
60% to 75% because the denominator decreased.

The increase of fifteen percentage points was caused
by record exclusion rather than improved operational
performance.

### 9.3 Engineering conclusion

Quality reporting must expose:

- Source record counts.
- Accepted record counts.
- Rejected record counts.
- Missing value counts.
- Metric denominator definitions.
- Applicable exclusion policies.

A high completeness rate among retained records does not
necessarily indicate high completeness across the source
population.

---

## 10. Safe Merge and Financial Integrity

### 10.1 Identified risk

The discard-value merge experiment demonstrated that an
invalid incoming cost could replace a previously valid
destination cost with NULL.

| Metric | Before unsafe merge | After unsafe merge |
|---|---:|---:|
| Installation records | 2 | 2 |
| Completed installations | 1 | 2 |
| Cost completeness | 100% | 50% |
| Known installation cost | GBP 15,700 | GBP 8,500 |

The known cost total decreased by GBP 7,200.

This was a controlled synthetic data integrity failure,
not an actual financial loss.

### 10.2 Safe merge policy

The reusable safe merge engine is:

`src/green_grid/validation/safe_merge.py`

The policy permits a partial update only when:

1. The installation already exists.
2. The incoming validation failures are restricted to
   approved installation cost rules.
3. A previous valid cost can be restored.
4. The complete candidate passes revalidation.

All other invalid updates are rejected.

Invalid new installations are rejected because no previous
trusted cost exists.

### 10.3 Decision matrix

| Scenario | Processing decision |
|---|---|
| Valid new installation | INSERT_ACCEPTED |
| Valid existing installation | UPDATE_ACCEPTED |
| Existing installation with recoverable cost-only errors | PARTIAL_UPDATE |
| New installation with invalid cost | REJECTED |
| Existing installation with invalid status | REJECTED |
| Existing installation with non-cost validation errors | REJECTED |
| Candidate fails revalidation | REJECTED |

### 10.4 Safe merge decision flow

```mermaid
flowchart TD
    A[Incoming record]
    A --> B{Record valid?}

    B -->|Yes| C[Accept insert or update]
    B -->|No| D{Existing record and cost-only errors?}

    D -->|No| E[Reject]
    D -->|Yes| F[Restore previous cost]

    F --> G[Revalidate complete record]
    G --> H{Valid candidate?}

    H -->|Yes| I[Accept partial update]
    H -->|No| E

    C --> J[Merge destination]
    I --> J

    C --> K[Decision audit]
    I --> K
    E --> K

    I --> L[Quarantine original invalid evidence]
    E --> L
```

### 10.5 Verified safe merge outcomes

| Metric | Observed result |
|---|---:|
| Baseline installations | 4 |
| Incoming updates | 6 |
| Accepted inserts | 1 |
| Accepted complete updates | 1 |
| Accepted partial updates | 2 |
| Rejected updates | 2 |
| Final installation records | 5 |
| Final completed installations | 3 |
| Final completion rate | 60% |
| Final cost completeness | 100% |
| Previous valid costs preserved | GBP 15,700 |

### 10.6 Financial reconciliation

```text
Baseline installation cost:       GBP 32,600
Valid existing cost adjustment:   GBP    400
Accepted new installation:        GBP  8,200
                                  ----------
Expected final cost:              GBP 41,200
Observed final cost:              GBP 41,200
Reconciliation difference:        GBP      0
```

The preserved cost values demonstrate protection of
synthetic business information.

They do not represent commercial savings.

### 10.7 Safe merge limitations

The current policy assumes complete incoming record snapshots.

It does not yet establish:

- Out-of-order event protection.
- Concurrent writer safety.
- Field-level update semantics for every business attribute.
- Full historical versioning.
- Replay-safe audit identity.
- Production-scale lookup performance.

---

## 11. Data Quality Metrics and Definitions

### 11.1 Metric catalogue

| Metric | Definition |
|---|---|
| Source record count | Number of incoming record occurrences |
| Accepted record count | Number of records accepted by the applicable validation policy |
| Rejected record count | Number of fully rejected source occurrences |
| Partial update count | Number of recoverable updates accepted after correction |
| Violation count | Number of individual rule failures |
| Acceptance rate | Accepted records divided by source records |
| Rejection rate | Fully rejected records divided by source records |
| Cost completeness | Records with known costs divided by retained installation records |
| Completion rate | Completed installations divided by the relevant installation population |
| Duplicate key groups | Number of logical identifiers occurring more than once |
| Reconciliation difference | Expected count or amount minus observed count or amount |

### 11.2 Denominator management

All percentage metrics must identify their population.

Source-batch metrics and current-state destination metrics
must not be combined without considering their different
grains and time boundaries.

Partial updates must be reported separately where applicable.

A quarantined safe merge record may also correspond to an
accepted partial update.

Consequently, safe merge quarantine counts must not
automatically be treated as fully rejected counts.

### 11.3 Empty populations

The current quarantine preparation module returns zero
acceptance and rejection rates for an empty batch.

For future business reporting, empty populations should
be explicitly distinguished from observed zero-percent
performance.

---

## 12. Data Reconciliation Framework

### 12.1 Persistent quarantine reconciliation

For the controlled quarantine batch:

```text
Source records = Accepted records + Rejected records

13 = 3 + 10
```

All thirteen source occurrences were accounted for.

### 12.2 Safe merge decision reconciliation

For the controlled safe merge batch:

```text
Incoming updates =
    Accepted inserts
    + Accepted complete updates
    + Accepted partial updates
    + Rejected updates

6 = 1 + 1 + 2 + 2
```

### 12.3 Current-state record reconciliation

```text
Final installations =
    Baseline installations
    + Accepted new installations

5 = 4 + 1
```

This equation applies to the controlled scenario in which
no installation deletion occurred.

### 12.4 Historical reconciliation limitation

Current-state tables cannot independently reconstruct
every previously accepted source event after subsequent
merge operations.

Historical event reconciliation requires additional
event history or versioned records.

---

## 13. Logical Integrity and Lineage

### 13.1 Logical integrity controls

The read-only verification script is:

`notebooks/15_logical_integrity_verification.py`

It verifies the existing experimental database snapshots.

| Verification category | Passed checks |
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

Final result: 70 of 70 passed.

### 13.2 Physical constraints

Physical database discovery identified 150 NOT NULL
constraints.

No physical PRIMARY KEY, UNIQUE, FOREIGN KEY or CHECK
constraints were observed in the seven experimental
databases.

Logical integrity is supported through application
validation, merge processing and explicit SQL checks.

### 13.3 Technical lineage

Business and monitoring records contain `_dlt_load_id`
references to dlt load metadata.

All fourteen business and monitoring tables passed
the tested load-reference checks.

### 13.4 Business lineage

Additional lineage is supported through:

- Installation identifiers.
- Batch identifiers.
- Source occurrence identifiers.
- Original logical payloads.
- Validation rule identifiers.
- Processing decisions.
- Previous and final installation costs.

Current lineage checks do not establish complete
column-level or end-to-end source API lineage.

---

## 14. Semantic Data Quality Incident GG-DQ-001

### 14.1 Incident description

The initial logical integrity verification reported
ten incorrect quarantine dispositions.

The overall result was 69 passed checks out of 70.

### 14.2 Root cause

The original experiment and refactored quarantine
module used different status vocabularies.

| Implementation | Accepted | Rejected |
|---|---|---|
| Original experiment | Accepted | Quarantined |
| Refactored module | ACCEPTED | REJECTED |

The verification query assumed the refactored
vocabulary was present in the historical database.

This generated false-positive violations.

### 14.3 Investigation

Individual source-to-destination relationships were
examined.

All thirteen source records were correctly routed.

No actual routing violation was identified.

### 14.4 Corrective action

The verification logic introduced a compatibility
mapping that normalises case and surrounding whitespace.

| Supported source value | Canonical value |
|---|---|
| Accepted | ACCEPTED |
| ACCEPTED | ACCEPTED |
| Quarantined | REJECTED |
| REJECTED | REJECTED |
| Unsupported or missing value | UNKNOWN |

Unknown statuses remain invalid.

Historical records were not modified.

### 14.5 Regression verification

| Metric | Before | After |
|---|---:|---:|
| Passed integrity checks | 69 | 70 |
| Failed integrity checks | 1 | 0 |
| False-positive record violations | 10 | 0 |
| Actual routing violations | 0 | 0 |
| Historical records modified | 0 | 0 |

### 14.6 Preventive recommendations

Future improvements should include:

- Centralised status definitions.
- Versioned semantic contracts.
- Explicit compatibility mappings.
- Tests for unknown status values.
- Consistent vocabulary across ingestion modules.
- Documented semantic migration policies.

The current compatibility mapping is implemented in
the verification script.

Centralisation remains planned.

---

## 15. Quality Monitoring and Operational Governance

### 15.1 Current monitoring capabilities

The experiments demonstrate:

- Batch-level audit records.
- Validation rule violation summaries.
- Raw and quarantined payload preservation.
- Merge decision auditing.
- Processing timestamps.
- dlt load metadata.
- Schema version history.
- Read-only integrity verification.

### 15.2 Proposed operational quality gates

The following gates are proposed for future integrated
pipeline operation.

| Quality gate | Proposed requirement |
|---|---|
| Missing required logical keys | Zero in accepted records |
| Duplicate logical keys | Zero in current-state tables |
| Unaccounted source records | Zero |
| Orphaned required relationships | Zero |
| Invalid accepted installation costs | Zero |
| Financial reconciliation difference | Zero for comparable amounts |
| Unsupported semantic statuses | Zero in trusted records |
| Failed automated tests | Zero before release |
| Validation coverage | Maintain the established validation-package gate |
| Source freshness | Define per source and endpoint |

These proposed gates are not all currently enforced by
an integrated operational pipeline.

### 15.3 Quality threshold policy

Rejection-rate thresholds should be defined after real
source behaviour has been profiled.

The deliberately invalid synthetic dataset must not
be used as a production quality baseline.

### 15.4 Future incident management

A future operational incident workflow should include:

1. Detection.
2. Severity assessment.
3. Source and batch identification.
4. Impact analysis.
5. Root cause investigation.
6. Controlled remediation.
7. Regression verification.
8. Closure and preventive actions.

Automated alerting and incident ticket integration
remain planned.

---

## 16. Data Governance Responsibilities

The following responsibilities describe proposed roles
within the fictional GreenGrid Energy organisation.

| Role | Proposed responsibility |
|---|---|
| Data owner | Approve business definitions and quality policies |
| Data steward | Review exceptions and maintain data definitions |
| Data engineer | Implement validation, ingestion and monitoring |
| Business analyst | Define metric populations and business requirements |
| Operations manager | Review operational exceptions and impacts |
| Security administrator | Manage access and credential policies |

These are proposed governance responsibilities rather
than evidence of an existing organisational team.

The portfolio implementation is maintained by its author.

---

## 17. Security, Privacy and Responsible Data Use

### 17.1 Current data classification

All installation records used during foundation
development are synthetic.

No real customer installation records are required
for the current experiments.

### 17.2 Future source governance

Public source integration must consider:

- Source licensing and terms of use.
- Data minimisation.
- Address-level information sensitivity.
- Source attribution.
- Retention and deletion requirements.
- Access restrictions.
- Responsible publication of analytical results.

### 17.3 Credential governance

API credentials must not be committed to version control.

Local secret configuration and generated databases
are excluded through repository ignore rules.

Automated security checks do not replace manual
credential review before publication.

### 17.4 Responsible interpretation

EPC information must not be presented as a definitive
heat pump suitability assessment.

Weather associations must not be presented as proof
of causality.

Carbon intensity analysis must not be presented as
measured household emissions savings without suitable
supporting evidence.

---

## 18. Automated Quality Assurance

### 18.1 Foundation testing results

| Test category | Passed tests |
|---|---:|
| Environment and project setup | 6 |
| Installation business rules | 95 |
| Validation equivalence | 5 |
| Safe merge unit tests | 25 |
| Quarantine unit tests | 13 |
| Integration tests | 29 |
| Total | 173 |

### 18.2 Validation coverage

| Coverage metric | Result |
|---|---:|
| Executable validation statements | 156 |
| Covered validation statements | 156 |
| Validation branches | 52 |
| Covered validation branches | 52 |
| Statement coverage | 100% |
| Branch coverage | 100% |

Coverage applies specifically to the reusable
`green_grid.validation` package.

It does not represent complete repository coverage.

### 18.3 Database integrity verification

The separate read-only verification script passed
all seventy logical integrity checks.

These checks are not additional pytest test cases.

### 18.4 Execution commands

Run the validation coverage gate:

```powershell
python -m pytest -q --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-fail-under=100
```

Verify existing experimental databases:

```powershell
python notebooks/15_logical_integrity_verification.py
```

The database verification requires the seven expected
experimental databases to exist.

---

## 19. Known Limitations and Improvement Roadmap

| Improvement | Status |
|---|---|
| Real source data profiling | Planned |
| Source-specific validation rules | Planned |
| Centralised semantic contracts | Planned |
| Explicit decimal precision and scale | Planned |
| Source freshness monitoring | Planned |
| Replay-safe batch identity | Planned |
| Automated quarantine resolution | Planned |
| Out-of-order event protection | Planned |
| Historical event reconciliation | Planned |
| Production-scale performance verification | Planned |
| Automated quality alerting | Planned |
| Integrated CI quality gates | Planned |
| Enterprise access management | Planned |

The current framework establishes foundational
capabilities rather than production readiness.

Future quality controls will be introduced alongside
real source integration and analytical modelling.

---

## 20. Engineering Evidence and Reproducibility

### 20.1 Experimental references

| Script | Demonstrated capability |
|---|---|
| 04_validate_schema_evolution.py | Schema evolution verification |
| 05_schema_contracts.py | Column contract enforcement |
| 08_data_type_contracts.py | Data-type contract enforcement |
| 09_discard_row_contract.py | Invalid row rejection |
| 10_discard_value_contract.py | Invalid value rejection |
| 11_merge_value_preservation.py | Unsafe merge behaviour |
| 12_business_rule_validation.py | Business validation |
| 13_persistent_quarantine.py | Persistent quarantine |
| 14_safe_merge.py | Financial value preservation |
| 15_logical_integrity_verification.py | Database integrity verification |

The scripts are located in the `notebooks/` directory.

The experiments are stateful learning references.

Running them repeatedly against existing databases may
change audit counts or experimental state.

Isolated automated tests are preferred for repeatable
behavioural verification.

### 20.2 Evidence summary

| Evidence | Verified result |
|---|---|
| Business validation rules | 8 |
| Schema contract strategies | 4 |
| Quarantine source records | 13 |
| Accepted quarantine batch records | 3 |
| Rejected quarantine batch records | 10 |
| Individual validation violations | 13 |
| Safe merge previous valid costs preserved | GBP 15,700 |
| Safe merge final cost | GBP 41,200 |
| Safe merge reconciliation difference | GBP 0 |
| Automated foundation tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical integrity checks | 70 of 70 passed |
| Semantic incident GG-DQ-001 | Resolved |

---

## 21. Related Documentation

- [Project README](../README.md)
- [System Architecture](architecture.md)
- [Business and Technical Requirements](requirements.md)

---

## 22. Conclusion

The GreenGrid Energy data quality framework demonstrates
that reliable data engineering requires more than
successful ingestion.

Structural validation must be complemented by business
rules, exception management, safe update policies,
reconciliation, lineage and systematic verification.

The controlled experiments demonstrate how apparently
successful processing can introduce misleading metrics
or overwrite valid financial information.

The framework establishes reusable quality controls
that will be extended during real API integration,
historical modelling, orchestration and future
cloud deployment.

The guiding principle is to preserve evidence,
protect business meaning and verify outcomes before
trusting analytical results.
