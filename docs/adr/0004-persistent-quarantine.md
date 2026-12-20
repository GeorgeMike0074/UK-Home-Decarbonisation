
# ADR-0004: Adopt Persistent Quarantine and Record-Level Reconciliation

| Attribute | Value |
|---|---|
| Decision identifier | ADR-0004 |
| Status | Accepted |
| Date documented | 20 December 2026 |
| Decision owner | Mike A. Akinremi |
| Project | GreenGrid Energy |
| Foundation Git commit | `790e52c` |
| Related decision | ADR-0003 |

---

## 1. Context

The GreenGrid Energy platform must process source
information that may contain invalid, incomplete,
inconsistent or incompatible business records.

Future data integration may involve public APIs,
legacy installation management systems and other
external data providers.

Source records may violate structural expectations
or business validation rules.

Silently excluding invalid information may create
unexplained differences between source and destination
populations.

Rejecting every batch containing an invalid record
may unnecessarily interrupt compatible processing.

The foundation experiments demonstrated that
schema contract enforcement alone does not provide
complete business exception management.

A persistent quarantine architecture is required
to preserve rejected information, explain validation
failures and support reconciliation.

This ADR retrospectively documents the selected
quarantine strategy and its verified foundation
implementation.

---

## 2. Decision Drivers

The decision was influenced by:

1. Preservation of original source information.
2. Visibility of rejected business records.
3. Record-level traceability.
4. Individual validation error identification.
5. Source-to-destination reconciliation.
6. Continued processing of independently valid records.
7. Investigation of recurring source-quality problems.
8. Support for controlled exception recovery.
9. Transparent analytical completeness reporting.
10. Auditability of business validation decisions.
11. Separation of accepted data from rejected data.
12. Protection against silent record exclusion.

The architecture prioritises accountable processing
rather than unconditional ingestion success.

---

## 3. Alternatives Considered

### 3.1 Option A: Silent Record Exclusion

Discard invalid records without retaining structured
rejection evidence.

Advantages:

- Minimal implementation complexity.
- Limited additional storage.
- Compatible records can continue processing.

Disadvantages:

- Original rejected information may be lost.
- Source-to-destination differences become difficult
  to explain.
- Analytical selection bias may remain undetected.
- Record-level recovery becomes difficult.
- Business auditability is limited.

This option was not selected.

### 3.2 Option B: Whole-Batch Rejection

Reject the entire batch when a validation failure
is encountered.

Advantages:

- Prevents partial acceptance of an invalid batch.
- May be appropriate for dependent records.
- Supports strict batch-level acceptance policies.

Disadvantages:

- Valid records may be unnecessarily delayed.
- A single invalid record may interrupt processing.
- Large batches may require complete reprocessing.
- Record-level investigation still requires evidence.

Whole-batch rejection remains appropriate where
partial processing would compromise business integrity.

It was not selected as the universal response to
independently recoverable record-level failures.

### 3.3 Option C: Application Logging Only

Record validation failures in application logs
while allowing compatible records to continue.

Advantages:

- Supports technical troubleshooting.
- Provides operational visibility.
- May require less implementation effort than
  dedicated exception datasets.

Disadvantages:

- Original payload preservation may be incomplete.
- Log retention policies may remove historical evidence.
- Structured analytical investigation may be difficult.
- Record-level reconciliation requires additional logic.
- Logging sensitive source values may create
  security and governance risks.

Application logging remains a complementary control.

It was not selected as the sole exception management
mechanism.

### 3.4 Option D: Persistent Quarantine

Preserve rejected records and individual validation
violations in dedicated persistent datasets.

Advantages:

- Original logical source payloads remain available.
- Rejected records can be investigated individually.
- Multiple violations can be associated with one record.
- Batch processing can be reconciled.
- Recurring validation problems can be analysed.
- Controlled recovery can be developed.

Disadvantages:

- Additional storage requirements.
- Additional application and schema complexity.
- Exception lifecycle management is required.
- Sensitive payloads require governance controls.
- Replay and recovery require explicit design.

This option was selected.

---

## 4. Decision

Adopt persistent quarantine with explicit
record-level reconciliation.

The selected architecture separates:

- Original source records.
- Accepted business records.
- Quarantined records.
- Individual validation errors.
- Batch-level audit information.

Every source record in the controlled quarantine
experiment receives an explicit acceptance or
rejection disposition.

Rejected records retain their original logical
payload and associated validation violations.

Compatible records may continue processing when
independent acceptance is permitted.

Whole-batch rejection remains available as an
architectural option for failures involving
dependent records or critical batch-level controls.

---

## 5. Architecture Implications

### 5.1 Logical processing architecture

```mermaid
flowchart TD
    A[Incoming source batch]
    A --> B[Assign batch and source record identifiers]

    B --> C[Prepare raw source records]
    B --> D[Apply business validation rules]

    D --> E{Record valid}

    E -->|Yes| F[Prepare accepted installations]
    E -->|No| G[Prepare quarantined installations]

    G --> H[Prepare individual validation errors]

    C --> I[Prepare batch audit]
    F --> I
    G --> I
    H --> I

    C --> J[dlt ingestion]
    F --> J
    G --> J
    H --> J
    I --> J

    J --> K[(DuckDB)]
    K --> L[Read-only reconciliation]
```

The diagram represents the demonstrated quarantine
processing design.

Dataset preparation occurs before destination loading.

The prepared batch audit does not independently
establish that every destination write succeeded.

Post-load verification remains necessary.

### 5.2 Logical data relationships

```mermaid
erDiagram
    BATCH_AUDIT ||--o{ RAW_INSTALLATIONS : identifies
    RAW_INSTALLATIONS ||--o| INSTALLATIONS : accepted_as
    RAW_INSTALLATIONS ||--o| QUARANTINED_INSTALLATIONS : rejected_as
    QUARANTINED_INSTALLATIONS ||--|{ VALIDATION_ERRORS : explains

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
    }

    VALIDATION_ERRORS {
        string error_id
        string quarantine_id
        string source_record_id
        string rule_id
        string field
        string message
    }
```

These are logical relationships observed or expected
within the controlled quarantine batch.

They are not physical foreign-key constraints.

The installations table represents current business
state and may be updated by subsequent merge operations.

The diagram must not be interpreted as establishing
complete historical acceptance-event retention.

---

## 6. Dataset Responsibilities

### 6.1 Raw installations

The raw_installations dataset preserves original
logical source records.

Its responsibilities include:

- Source record identification.
- Batch association.
- Source row numbering.
- Receipt timestamp recording.
- Validation disposition recording.
- Original payload preservation.

The original payload is stored as a JSON-encoded
representation of the source record.

This preserves logical record content.

It does not establish byte-for-byte preservation
of the original external source response.

### 6.2 Accepted installations

The installations dataset contains accepted
business records.

Its responsibilities include:

- Current installation state.
- Validated business attributes.
- Source record lineage.
- Batch association.
- Validation timestamp recording.

The current implementation uses merge loading
with installation_id as the dlt merge key.

This is not equivalent to a physical database
primary-key constraint.

### 6.3 Quarantined installations

The quarantined_installations dataset preserves
records that fail business validation.

Its responsibilities include:

- Quarantine record identification.
- Original source record association.
- Original payload preservation.
- Validation error counts.
- Quarantine timestamp recording.
- Initial exception resolution status.

The current experiment assigns Pending as the
initial resolution status.

A complete operational exception management
workflow has not yet been implemented.

### 6.4 Validation errors

The validation_errors dataset preserves individual
business rule violations.

Its responsibilities include:

- Individual error identification.
- Quarantine record association.
- Source record association.
- Validation rule identification.
- Affected field identification.
- Rejection reason recording.
- Rejected value preservation.
- Detection timestamp recording.

A quarantined record may contain multiple
validation errors.

Rejected record counts and validation violation
counts must therefore remain separate metrics.

### 6.5 Batch audit

The batch_audit dataset summarises the prepared
batch processing outcome.

Its responsibilities include:

- Batch identification.
- Source system identification.
- Validation rule version.
- Source record count.
- Accepted record count.
- Rejected record count.
- Validation violation count.
- Acceptance and rejection rates.
- Reconciliation status.
- Rule violation summary.

The prepared audit describes the application-level
processing decisions.

Destination loading and reconciliation must be
verified independently.

---

## 7. Identity and Lineage Strategy

### 7.1 Batch identity

The current implementation generates a batch
identifier using UUID when one is not supplied.

A batch identifier associates records and monitoring
information with a particular processing execution.

### 7.2 Source record identity

A source record identifier combines the batch
identifier and source row number.

The logical format is:

    batch_id:source_row_number

This distinguishes source occurrences even when
multiple records contain the same installation_id.

### 7.3 Quarantine identity

The logical quarantine identifier uses the format:

    Q:source_record_id

Individual validation error identifiers use the format:

    quarantine_id:error_number

These identifiers support relationships between
source records, quarantine records and validation
errors.

### 7.4 Technical load lineage

dlt adds technical metadata including:

- _dlt_id
- _dlt_load_id

The _dlt_load_id associates persisted records with
dlt load metadata.

Business batch identifiers and technical load
identifiers serve different purposes.

A business batch is not assumed to be equivalent
to a single technical load in every future design.

### 7.5 Replay limitations

Generating a new batch UUID for every execution
does not establish deterministic replay identity.

The current append-based monitoring datasets may
contain additional records when a batch is replayed.

Production replay requires explicit source event
identity, duplicate detection and recovery policies.

---

## 8. Reconciliation Strategy

### 8.1 Count reconciliation

The fundamental count reconciliation rule is:

    source_count = accepted_count + rejected_count

The controlled quarantine batch contains:

    13 = 3 + 10

The expected reconciliation difference is zero.

Count reconciliation is necessary but does not
independently establish correct record routing.

### 8.2 Record-level reconciliation

Record-level verification should establish that:

- Every raw source record has a logical identity.
- Logical source identifiers are unique.
- Accepted records reference appropriate source records.
- Quarantined records reference appropriate source records.
- Validation errors reference appropriate quarantine records.
- Recorded error counts match associated violations.
- Source dispositions agree with destination outcomes.
- Technical load identifiers reference available load metadata.

These controls are demonstrated within the
controlled experimental snapshots.

### 8.3 Financial reconciliation

Accepted financial values should be reconciled
against the accepted source population.

The controlled quarantine experiment retained
GBP 24,800 in accepted installation costs.

Invalid or unknown financial values must not be
silently interpreted as valid zero-cost installations.

The accepted financial total does not represent
the total financial value of all rejected and
accepted source records combined.

### 8.4 Historical reconciliation limitations

The accepted installations dataset uses current-state
merge processing.

Subsequent updates may replace the source lineage
associated with a current installation record.

Historical batch reconciliation therefore requires
a separate acceptance-event history or equivalent
historical modelling strategy.

This capability remains planned.

---

## 9. Engineering Evidence

### 9.1 Batch processing evidence

Experiment 5D.2 processed a deliberately challenging
synthetic installation dataset.

| Evidence | Verified result |
|---|---|
| Source records | 13 |
| Accepted records | 3 |
| Quarantined records | 10 |
| Validation violations | 13 |
| Acceptance rate | 23.08% |
| Rejection rate | 76.92% |
| Reconciliation difference | 0 |
| Accepted installation costs | GBP 24,800 |

The high rejection rate was intentional.

It does not represent the measured quality of
a real commercial source system.

### 9.2 Persisted dataset evidence

| Dataset | Verified rows |
|---|---:|
| raw_installations | 13 |
| installations | 3 |
| quarantined_installations | 10 |
| validation_errors | 13 |
| batch_audit | 1 |
| Total business and monitoring rows | 40 |

The database also contains three dlt metadata tables.

The 40 business and monitoring rows do not represent
40 unique installations.

### 9.3 Validation violation distribution

| Rule | Observed violations |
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

The number of violations exceeds the number of
quarantined records because individual records
may violate multiple rules.

### 9.4 Persistence verification

The persistent quarantine experiment completed
18 destination verification checks successfully.

These checks established the expected controlled
dataset counts, validation outcomes and associated
processing evidence.

---

## 10. Semantic Data Contract Incident

### 10.1 Incident GG-DQ-001

During physical database integrity verification,
one logical disposition check initially failed.

The original learning experiment represented
validation dispositions using:

- Accepted
- Quarantined

The refactored quarantine module uses:

- ACCEPTED
- REJECTED

The original verification logic did not accommodate
the historical vocabulary.

Ten correctly quarantined records were incorrectly
classified as inconsistent by the verification check.

### 10.2 Root cause

The failure was caused by a semantic vocabulary
mismatch rather than incorrect record routing.

The original persisted dataset was not modified.

The verification logic required compatibility with
the historical and refactored representations.

### 10.3 Resolution

The verification strategy normalises recognised
disposition values to a canonical vocabulary.

| Source representation | Canonical representation |
|---|---|
| Accepted | ACCEPTED |
| ACCEPTED | ACCEPTED |
| Quarantined | REJECTED |
| REJECTED | REJECTED |
| Unrecognised value | UNKNOWN |

Unknown dispositions remain invalid for the
reconciliation check.

The isolated corrected verification established:

| Evidence | Verified result |
|---|---|
| Source records | 13 |
| Accepted dispositions | 3 |
| Rejected dispositions | 10 |
| Unknown dispositions | 0 |
| Correctly routed records | 13 |
| Incorrectly routed records | 0 |

The subsequent full logical integrity verification
completed 70 of 70 checks successfully.

### 10.4 Architectural learning

Structural compatibility does not guarantee
semantic compatibility.

Future development should centralise business
vocabulary definitions and introduce version-aware
semantic contract tests.

Historical source representations should not be
silently rewritten solely to satisfy verification.

---

## 11. Exception Recovery Strategy

### 11.1 Current implementation

The current quarantine architecture provides:

- Persistent rejected records.
- Original logical payloads.
- Individual validation errors.
- Batch association.
- Initial Pending resolution status.
- Read-only reconciliation.

These capabilities support investigation.

They do not establish an automated exception
resolution or replay service.

### 11.2 Proposed exception lifecycle

```mermaid
flowchart TD
    A[Pending exception]
    A --> B[Investigate validation violations]

    B --> C{Correction permitted}

    C -->|No| D[Document unresolved exception]
    C -->|Yes| E[Prepare corrected candidate]

    E --> F[Revalidate corrected candidate]

    F --> G{Validation successful}

    G -->|No| H[Record additional failure]
    H --> B

    G -->|Yes| I[Approve controlled reprocessing]
    I --> J[Load corrected record]
    J --> K[Verify destination and reconciliation]

    K --> L{Verification successful}
    L -->|Yes| M[Mark resolved]
    L -->|No| N[Investigate processing failure]
    N --> B
```

This lifecycle is proposed.

The investigation, approval, replay and resolution
transitions have not yet been implemented.

### 11.3 Recovery requirements

Future controlled reprocessing should support:

- Preservation of the original rejected record.
- Separate corrected candidate representation.
- Correction reason recording.
- Validation rule version recording.
- Revalidation before destination loading.
- Deterministic replay identity.
- Prevention of duplicate business processing.
- Appropriate authorisation.
- Resolution timestamp recording.
- Post-load reconciliation.

Exception resolution must not destroy original
evidence required for auditability.

---

## 12. Positive Consequences

The selected architecture supports:

- Visibility of rejected records.
- Preservation of original logical source information.
- Separation of accepted and rejected information.
- Individual validation error investigation.
- Batch-level reconciliation.
- Record-level lineage.
- Analysis of recurring validation failures.
- Controlled development of recovery capabilities.
- More transparent analytical completeness reporting.

The architecture makes data-quality failures
observable rather than silently excluding them.

---

## 13. Negative Consequences

### 13.1 Storage and processing overhead

Persistent quarantine introduces additional
business and monitoring datasets.

The storage requirements depend on source volume,
payload size, rejection rates and retention policies.

Production storage overhead has not been benchmarked.

### 13.2 Application complexity

The architecture requires maintenance of:

- Validation rules.
- Logical identifiers.
- Dataset relationships.
- Semantic dispositions.
- Reconciliation checks.
- Exception resolution policies.

### 13.3 Sensitive information retention

Original payloads may contain sensitive information
when real-world sources are introduced.

Persistent quarantine may increase the number of
locations in which source information is retained.

Appropriate access, retention and deletion controls
must therefore be established.

The current installation records are synthetic.

### 13.4 Transaction and recovery limitations

The current implementation prepares multiple
datasets before loading them through dlt.

Complete multi-table atomicity has not been
established.

Partial destination failures and interrupted
processing require further investigation.

The prepared audit must not be treated as an
authoritative operational success record without
destination verification.

### 13.5 Replay limitations

The current monitoring datasets use append loading.

Repeated processing with newly generated batch
identifiers may create additional monitoring records.

Production replay idempotency remains unverified.

### 13.6 Physical integrity limitations

The experimental databases do not enforce physical
foreign-key relationships between quarantine datasets.

Logical relationships are verified through
application logic and read-only SQL checks.

JSON-encoded payloads are physically stored as
VARCHAR in the observed experimental database.

---

## 14. Risk Mitigation

| Risk | Mitigation | Status |
|---|---|---|
| Silent record exclusion | Persistent quarantine | Demonstrated |
| Loss of original logical payload | Raw source preservation | Demonstrated |
| Unexplained validation failures | Individual error records | Demonstrated |
| Incorrect batch counts | Count reconciliation | Demonstrated |
| Incorrect record routing | Logical integrity checks | Demonstrated |
| Duplicate installation IDs within an incoming batch (DQ008) | Batch validation | Demonstrated |
| Semantic vocabulary mismatch | Compatibility normalisation | Demonstrated |
| Invalid financial values | Business validation | Demonstrated |
| Duplicate batch replay | Deterministic replay design | Planned |
| Historical lineage replacement | Acceptance-event history | Planned |
| Sensitive payload exposure | Access and retention controls | Planned |
| Partial destination failure | Failure injection and recovery | Planned |
| Unresolved exception backlog | Operational exception monitoring | Planned |
| Unauthorised correction | Controlled approval workflow | Planned |

The demonstrated controls apply to the verified
foundation experiments.

They do not establish complete production
exception management.

---

## 15. Automated Verification

### 15.1 Unit testing

The quarantine module is supported by 13 unit tests.

The tests cover:

- Batch metadata generation.
- Source record identity.
- Dataset preparation.
- Accepted and rejected record counts.
- Original payload preservation.
- Duplicate installation identifiers.
- Multiple validation violations.
- Batch reconciliation rates.
- Empty batches.
- Fully rejected batches.
- Source data immutability.

### 15.2 Integration testing

The quarantine integration suite contains
eight controlled tests.

The tests verify:

- Destination dataset counts.
- Raw payload preservation.
- Accepted record persistence.
- Quarantine record persistence.
- Validation error distribution.
- Logical referential integrity.
- Batch audit persistence.
- Technical load lineage.

### 15.3 Foundation verification

| Evidence | Verified result |
|---|---|
| Quarantine unit tests | 13 |
| Quarantine integration tests | 8 |
| Total automated tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical database integrity checks | 70 of 70 passed |

The recorded coverage applies specifically to
the reusable validation package.

The logical integrity checks are separate from
the pytest test suite.

---

## 16. Implementation References

- [Business rule experiment](../../notebooks/12_business_rule_validation.py)
- [Persistent quarantine experiment](../../notebooks/13_persistent_quarantine.py)
- [Logical integrity verification](../../notebooks/15_logical_integrity_verification.py)
- [Installation validation module](../../src/green_grid/validation/installation_rules.py)
- [Quarantine preparation module](../../src/green_grid/validation/quarantine.py)
- [Quarantine unit tests](../../tests/unit/test_quarantine.py)
- [Quarantine integration tests](../../tests/integration/test_quarantine_integration.py)
- [Shared test fixtures](../../tests/conftest.py)

The learning experiment and reusable quarantine
module represent related implementations.

Their historical semantic differences must remain
visible when interpreting experimental evidence.

Generated database files are intentionally
excluded from version control.

---

## 17. Review Triggers

This decision should be reviewed when:

1. Real-world source ingestion is introduced.
2. Source records contain sensitive information.
3. Rejection volumes increase materially.
4. Automated exception recovery is required.
5. Deterministic replay becomes necessary.
6. Multiple ingestion writers are introduced.
7. Historical reconciliation is required.
8. Data retention requirements change.
9. Operational exception service levels are defined.
10. Cross-destination compatibility is required.
11. Partial destination failures are observed.
12. Validation rule definitions change materially.

Future changes should be supported by explicit
business requirements, representative test data,
security assessment and regression verification.

---

## 18. Related Documentation

- [Project README](../../README.md)
- [System Architecture](../architecture.md)
- [Data Quality and Governance](../data_quality.md)
- [Testing and Quality Assurance](../testing.md)
- [Business and Technical Requirements](../requirements.md)
- [ADR-0001: Local-First Architecture](0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](0002-dlt-and-duckdb.md)
- [ADR-0003: Schema Contract Strategy](0003-schema-contract-strategy.md)

---

## 19. Decision Summary

GreenGrid Energy adopts persistent quarantine
to preserve rejected information and make
business validation outcomes traceable.

Accepted records, rejected records, individual
validation violations and batch audit information
remain logically distinct.

The selected architecture supports transparent
reconciliation and investigation of data-quality
failures.

Controlled recovery, deterministic replay,
historical acceptance-event modelling and
production governance remain future requirements.

The guiding principle is:

Every source record should have an explainable
processing outcome, and every rejected record
should retain sufficient evidence for investigation.
