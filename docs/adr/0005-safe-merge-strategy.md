
# ADR-0005: Adopt Business-Aware Safe Merge Processing

| Attribute | Value |
|---|---|
| Decision identifier | ADR-0005 |
| Status | Accepted |
| Date documented | 20 December 2026 |
| Decision owner | Mike A. Akinremi |
| Project | GreenGrid Energy |
| Foundation Git commit | `790e52c` |
| Related decision | ADR-0004 |

---

## 1. Context

The GreenGrid Energy platform must process updates
to existing installation records while protecting
previously valid business information.

Source updates may contain a combination of valid
and invalid attributes.

Conventional merge processing can replace existing
destination values with incoming values.

Schema contract enforcement may remove incompatible
incoming values without independently preserving
previously valid destination information.

Experiment 5C.3 demonstrated that discard_value
combined with merge processing could overwrite
a previously valid installation cost with NULL.

The destination load succeeded, but financial
data completeness deteriorated.

Rejecting every partially invalid update would
protect existing information but could unnecessarily
prevent valid business changes from being applied.

A business-aware update policy is therefore required
to distinguish recoverable updates from updates
that must be rejected.

This ADR retrospectively documents the selected
safe merge strategy and its controlled implementation.

---

## 2. Decision Drivers

The decision was influenced by:

1. Preservation of previously valid business values.
2. Protection of financial data integrity.
3. Acceptance of independently valid business changes.
4. Prevention of invalid new business records.
5. Explicit control of partial acceptance.
6. Preservation of original source information.
7. Explainable update decisions.
8. Record-level auditability.
9. Financial reconciliation.
10. Compatibility with current-state merge processing.
11. Automated regression verification.
12. Future migration and recovery requirements.

Business correctness takes priority over
unconditional update acceptance.

---

## 3. Alternatives Considered

### 3.1 Option A: Conventional Merge

Load incoming records using the installation
identifier as the merge key.

Advantages:

- Relatively simple implementation.
- Supports insertion and updating of records.
- Compatible with current-state data management.
- Supports repeated loading without necessarily
  creating duplicate business identifiers.

Disadvantages:

- Invalid incoming values may replace valid values.
- Missing attributes may affect destination values.
- Structural compatibility does not establish
  business validity.
- Update decisions may lack business-level evidence.

Conventional merge remains appropriate for records
that have passed the required business validation.

It was not selected as the sole integrity control.

### 3.2 Option B: Reject Every Invalid Update

Reject an incoming record whenever any business
validation rule fails.

Advantages:

- Protects existing destination records.
- Provides predictable acceptance rules.
- Avoids partial-update ambiguity.
- Reduces recovery policy complexity.

Disadvantages:

- Valid status changes may be unnecessarily delayed.
- Recoverable updates may require manual correction.
- Operational information may become stale.
- Exception volumes may increase.

Complete rejection remains appropriate when
the configured recovery policy cannot safely
resolve the validation failures.

### 3.3 Option C: Unconditional Previous-Value Preservation

Automatically retain previous values when incoming
values are missing or incompatible.

A simple implementation might use SQL COALESCE
for missing incoming values.

Advantages:

- Can protect some existing non-null values.
- May allow compatible attributes to be updated.
- Can be relatively straightforward to implement.

Disadvantages:

- Missing values and invalid values are not equivalent.
- Negative numeric values may remain structurally valid.
- Previously stored values may themselves be invalid.
- Legitimate requests to clear optional values may
  be incorrectly ignored.
- Recovery decisions may lack audit evidence.
- Unrestricted preservation may conceal source defects.

This option was not selected as a universal policy.

### 3.4 Option D: Business-Aware Safe Merge

Validate incoming records and apply explicit
previous-value preservation only when permitted
by a defined recovery policy.

Revalidate the complete recovered candidate before
allowing destination loading.

Advantages:

- Protects previously valid financial values.
- Allows recoverable business updates to proceed.
- Preserves original validation violations.
- Produces explainable update decisions.
- Supports financial and record-level reconciliation.

Disadvantages:

- Requires additional application logic.
- Requires access to existing destination values.
- Requires explicit recovery policy definitions.
- Introduces concurrency and stale-state risks.
- Requires additional audit and quarantine storage.

This option was selected.

---

## 4. Decision

Adopt business-aware safe merge processing.

The selected approach validates incoming installation
records before destination loading.

Fully valid records may be inserted or updated.

An existing record containing only recoverable
installation cost violations may receive a partial
update when its previous cost can be restored
and the complete candidate passes revalidation.

Other invalid records are rejected.

Every incoming record receives an explicit
processing decision.

Original source payloads, decision evidence and
applicable validation failures remain available
for investigation.

Safe merge is an application-level processing
policy rather than an additional dlt schema
contract mode.

---

## 5. Recovery Policy

### 5.1 Fully valid incoming records

A fully valid record is eligible for destination
loading.

The processing decision depends on whether the
installation identifier already exists.

Existing installation:

    UPDATE_ACCEPTED

New installation:

    INSERT_ACCEPTED

### 5.2 Recoverable installation cost violations

The current recovery policy permits consideration
of the following business rules:

| Rule | Recovery context |
|---|---|
| DQ004 | Invalid installation cost representation |
| DQ005 | Non-positive installation cost |

Recovery is considered only when:

1. The installation already exists.
2. All original validation failures belong to
   the permitted cost-rule set.
3. A previous installation cost is available.
4. The previous cost is restored in the candidate.
5. The complete candidate passes revalidation.

A successfully recovered candidate receives:

    PARTIAL_UPDATE

The original incoming violations remain available
in quarantine and audit evidence.

### 5.3 Non-recoverable violations

The current policy does not recover invalid
installation identifiers, locations, statuses,
equipment types, equipment capacities or duplicate
incoming installation identifiers.

An invalid new installation cannot recover
a previous cost because no previous record exists.

A candidate that remains invalid after restoration
must not be loaded.

These outcomes receive:

    REJECTED

### 5.4 Full-record revalidation

Previous-value restoration is not sufficient
evidence of business correctness.

The entire recovered candidate must pass the
business validation rules.

This prevents an invalid previous financial
value from being treated as a successful recovery.

The current implementation does not separately
persist all fallback revalidation errors.

More detailed recovery diagnostics remain
a future improvement.

---

## 6. Architecture Implications

### 6.1 Safe merge decision flow

```mermaid
flowchart TD
    A[Incoming installation batch]
    A --> B[Read existing destination records]
    B --> C[Validate incoming records]

    C --> D{Record valid}

    D -->|Yes| E{Existing installation}
    E -->|Yes| F[UPDATE_ACCEPTED]
    E -->|No| G[INSERT_ACCEPTED]

    D -->|No| H{Existing record and cost-only errors}

    H -->|No| I[REJECTED]
    H -->|Yes| J[Restore previous installation cost]

    J --> K[Revalidate complete candidate]
    K --> L{Candidate valid}

    L -->|Yes| M[PARTIAL_UPDATE]
    L -->|No| I

    F --> N[Prepare accepted updates]
    G --> N
    M --> N

    F --> O[Prepare decision audit]
    G --> O
    M --> O
    I --> O

    M --> P[Prepare quarantine evidence]
    I --> P

    A --> Q[Prepare raw update evidence]

    N --> R[dlt merge loading]
    O --> R
    P --> R
    Q --> R

    R --> S[(DuckDB)]
    S --> T[Post-load reconciliation]
```

The diagram represents the logical processing
design demonstrated by the controlled safe merge
experiment.

It does not establish production transaction
atomicity or concurrent writer safety.

### 6.2 Logical data relationships

```mermaid
erDiagram
    RAW_UPDATES ||--|| MERGE_AUDIT : decision
    RAW_UPDATES ||--o| QUARANTINED_UPDATES : violation_evidence

    RAW_UPDATES {
        string source_record_id
        string batch_id
        int source_row_number
        string original_payload
    }

    MERGE_AUDIT {
        string source_record_id
        string batch_id
        string installation_id
        string decision
        string preserved_fields
        string error_rules
        int previous_cost
        string incoming_cost
        int final_cost
    }

    QUARANTINED_UPDATES {
        string source_record_id
        string batch_id
        string installation_id
        string decision
        int error_count
        string validation_errors
        string resolution_status
    }

    INSTALLATIONS {
        string installation_id
        string location
        string status
        int installation_cost
    }
```

The raw update, audit and quarantine datasets
share a logical source_record_id.

The merge audit records the affected installation
identifier.

The installations table represents current
business state.

Rejected new installation identifiers may appear
in audit evidence without corresponding accepted
installation records.

A mandatory physical foreign-key relationship
from every audit record to installations would
therefore be inappropriate for the current model.

The illustrated relationships are logical rather
than enforced physical database constraints.

### 6.3 Separation of responsibilities

The safe merge architecture separates:

- Incoming record preservation.
- Business validation.
- Recovery policy evaluation.
- Previous-value restoration.
- Candidate revalidation.
- Destination merge loading.
- Decision auditing.
- Quarantine evidence.
- Post-load reconciliation.

This separation allows business recovery logic
to be tested independently of destination loading.

---

## 7. Dataset Responsibilities

### 7.1 Installations

The installations dataset represents current
accepted business state.

The installation_id is used as the dlt merge key.

Accepted inserts, accepted updates and partially
accepted updates may modify this dataset.

Rejected updates do not modify the corresponding
existing installation record.

### 7.2 Raw updates

The raw_updates dataset preserves incoming
logical update payloads.

Its responsibilities include:

- Source record identification.
- Batch association.
- Source row numbering.
- Original payload preservation.
- Receipt timestamp recording.

Original invalid incoming values remain visible
even when the accepted candidate contains
restored previous values.

### 7.3 Merge audit

The merge_audit dataset records the processing
decision for every incoming update.

Its responsibilities include:

- Source record identification.
- Installation identifier association.
- Decision recording.
- Decision reason recording.
- Preserved field identification.
- Original validation rule identification.
- Previous financial value recording.
- Incoming financial value recording.
- Final effective financial value recording.
- Previous status recording.
- Incoming status recording.
- Final effective status recording.
- Processing timestamp recording.

For rejected existing records, the final effective
values describe the unchanged previous state.

For rejected new records, no accepted destination
state is created.

### 7.4 Quarantined updates

The quarantined_updates dataset preserves
original validation violations.

It includes evidence for both rejected updates
and partially accepted updates.

Its responsibilities include:

- Source record identification.
- Processing decision recording.
- Validation error count recording.
- Original validation error preservation.
- Original payload preservation.
- Initial resolution status recording.
- Quarantine timestamp recording.

A partially accepted update may therefore appear
in both the accepted processing population and
the quarantine evidence population.

---

## 8. Processing Decision Semantics

| Decision | Business write | Quarantine evidence |
|---|---|---|
| INSERT_ACCEPTED | Yes | No |
| UPDATE_ACCEPTED | Yes | No |
| PARTIAL_UPDATE | Yes | Yes |
| REJECTED | No | Yes |

Every incoming record receives raw payload evidence
and a corresponding decision audit.

The decision categories are mutually exclusive.

The accepted processing and quarantine evidence
populations are not mutually exclusive.

The following reconciliation rules apply to the
controlled experiment:

    source_count = insert_accepted
                 + update_accepted
                 + partial_update
                 + rejected

    accepted_count = insert_accepted
                   + update_accepted
                   + partial_update

    quarantine_count = partial_update
                     + rejected

These rules differ from the persistent quarantine
experiment, where accepted and rejected business
record populations were mutually exclusive.

---

## 9. Engineering Evidence

### 9.1 Unsafe merge experiment

Experiment 5C.3 demonstrated the financial
integrity risk of conventional merge processing
combined with discard_value.

| Evidence | Before merge | After merge |
|---|---:|---:|
| Installation records | 2 | 2 |
| Completion rate | 50% | 100% |
| Cost completeness | 100% | 50% |
| Total known installation costs | GBP 15,700 | GBP 8,500 |
| Average known installation cost | GBP 7,850 | GBP 8,500 |

A previously valid installation cost of GBP 7,200
was overwritten with NULL.

The reduction in recorded known costs was 45.86%.

This was a controlled synthetic experiment.

It did not represent an actual commercial loss.

### 9.2 Safe merge baseline

Experiment 5D.3 established four existing
installation records.

| Installation | Status | Cost |
|---|---|---:|
| SAFE001 | Scheduled | 7200 |
| SAFE002 | Scheduled | 8500 |
| SAFE003 | Scheduled | 9100 |
| SAFE004 | Scheduled | 7800 |
| Total | | 32600 |

The baseline installation cost was GBP 32,600.

### 9.3 Incoming update population

| Installation | Incoming status | Incoming cost |
|---|---|---|
| SAFE001 | Completed | Unknown |
| SAFE002 | Completed | -500 |
| SAFE003 | Completed | 9500 |
| SAFE004 | Finished | 8000 |
| SAFE005 | Scheduled | 8200 |
| SAFE006 | Scheduled | Unknown |

The incoming population intentionally included
valid and invalid updates.

### 9.4 Observed processing decisions

| Installation | Decision |
|---|---|
| SAFE001 | PARTIAL_UPDATE |
| SAFE002 | PARTIAL_UPDATE |
| SAFE003 | UPDATE_ACCEPTED |
| SAFE004 | REJECTED |
| SAFE005 | INSERT_ACCEPTED |
| SAFE006 | REJECTED |

The two partially accepted updates preserved
previously valid installation costs.

The invalid status update for SAFE004 was rejected.

The invalid new installation SAFE006 was not inserted.

### 9.5 Final destination population

| Installation | Final status | Final cost |
|---|---|---:|
| SAFE001 | Completed | 7200 |
| SAFE002 | Completed | 8500 |
| SAFE003 | Completed | 9500 |
| SAFE004 | Scheduled | 7800 |
| SAFE005 | Scheduled | 8200 |
| Total | | 41200 |

The existing SAFE004 record remained unchanged.

The valid cost adjustment for SAFE003 was accepted.

The valid new installation SAFE005 was inserted.

### 9.6 Decision distribution

| Decision | Observed records |
|---|---:|
| INSERT_ACCEPTED | 1 |
| UPDATE_ACCEPTED | 1 |
| PARTIAL_UPDATE | 2 |
| REJECTED | 2 |
| Total | 6 |

### 9.7 Persisted dataset evidence

| Dataset | Verified rows |
|---|---:|
| installations | 5 |
| raw_updates | 6 |
| merge_audit | 6 |
| quarantined_updates | 4 |
| Total business and monitoring rows | 21 |

The database also contains three dlt metadata
tables.

The 21 business and monitoring rows do not
represent 21 unique installations.

### 9.8 Final business metrics

| Evidence | Verified result |
|---|---|
| Baseline installation records | 4 |
| Incoming update records | 6 |
| Accepted updates | 4 |
| Rejected updates | 2 |
| Final installation records | 5 |
| Completed installations | 3 |
| Completion rate | 60% |
| Cost completeness | 100% |
| Baseline installation costs | GBP 32,600 |
| Previously valid costs preserved | GBP 15,700 |
| Final installation costs | GBP 41,200 |
| Average installation cost | GBP 8,240 |
| Financial reconciliation difference | GBP 0 |

The preserved GBP 15,700 represents existing
synthetic financial values protected from
invalid replacement.

It does not represent realised commercial savings.

---

## 10. Reconciliation Strategy

### 10.1 Incoming decision reconciliation

The six incoming records received six
processing decisions.

    6 = 1 + 1 + 2 + 2

Four records produced accepted business writes.

    4 = 1 + 1 + 2

Four records produced quarantine evidence.

    4 = 2 + 2

These counts are consistent with the selected
decision semantics.

### 10.2 Destination population reconciliation

The baseline contained four installation records.

One valid new installation was inserted.

No existing installation was deleted.

    4 + 1 = 5

The final destination population contained
five installation records.

### 10.3 Financial reconciliation

The baseline installation cost was GBP 32,600.

The valid cost adjustment was GBP 400.

The valid new installation cost was GBP 8,200.

    32600 + 400 + 8200 = 41200

The final known installation cost was GBP 41,200.

The reconciliation difference was zero.

The preserved previous costs were already
included in the baseline.

They must not be added again as additional
financial value.

### 10.4 Completeness reconciliation

All five final installation records retained
known positive installation costs.

The observed cost completeness was 100%.

No incompatible installation cost variant
column was introduced in the controlled
safe merge destination.

### 10.5 Logical relationship reconciliation

The controlled verification establishes that:

- Raw update identifiers are present and unique.
- Audit records reference appropriate raw updates.
- Quarantine evidence references appropriate raw updates.
- Every incoming update has a corresponding decision.
- Decision distributions match expected outcomes.
- Applicable quarantine evidence is retained.
- Final destination values match the selected policy.
- Technical load identifiers reference available metadata.

These controls apply to the verified
experimental snapshots.

---

## 11. Identity, Merge and Replay Strategy

### 11.1 Business identity

The installation_id identifies the current
business installation.

The dlt resource uses this identifier as its
merge key.

This merge hint is not equivalent to a physical
database primary-key constraint.

### 11.2 Source update identity

The source_record_id combines a batch identifier
with a source row number.

It distinguishes individual incoming occurrences.

The raw update, merge audit and quarantine
resources use source_record_id as their
configured merge key.

### 11.3 Replay limitations

The current implementation generates a new
batch UUID for each processing execution.

Reprocessing the same logical source event may
therefore generate a different source_record_id.

Merge loading alone does not establish
end-to-end replay idempotency.

Future processing requires deterministic
source event identity and explicit replay policies.

### 11.4 Current-state limitations

The installations dataset represents current
accepted business state.

The architecture does not yet provide complete
historical installation versioning.

Audit evidence supports investigation of
processing decisions but is not equivalent to
a complete SCD Type 2 implementation.

### 11.5 Concurrency limitations

The current experiment reads existing destination
records before preparing accepted updates.

Concurrent changes between the destination read
and subsequent write could invalidate the
previous-value assumptions.

The controlled implementation assumes a
single-writer processing context.

Production concurrency controls remain planned.

---

## 12. Positive Consequences

The selected strategy supports:

- Preservation of previously valid financial values.
- Acceptance of recoverable status updates.
- Rejection of non-recoverable records.
- Prevention of invalid new installations.
- Explicit update decision semantics.
- Original incoming payload preservation.
- Field-level recovery evidence.
- Financial reconciliation.
- Independent testing of business recovery logic.
- Improved visibility of defective source updates.

The architecture demonstrates that successful
business processing requires more than
structurally successful destination loading.

---

## 13. Negative Consequences

### 13.1 Additional application complexity

Safe merge requires explicit validation,
recovery, revalidation and auditing logic.

Recovery policies must be maintained as
business requirements evolve.

### 13.2 Destination state dependency

The processing engine requires access to
previous destination values.

The current implementation reads existing
installation records into memory.

This approach has not been benchmarked
for large production datasets.

### 13.3 Stale and out-of-order updates

The current policy does not establish
event-time ordering or source version precedence.

A structurally valid but outdated update may
replace more recent business information.

Timestamp and version-aware processing
remain future requirements.

### 13.4 Full snapshot assumptions

The controlled incoming records represent
complete installation snapshots.

The current implementation does not establish
general-purpose sparse patch semantics.

Missing attributes, explicit NULL values and
intentional value removal require separate
business definitions.

### 13.5 Numeric precision

The current validator accepts supported
integer and finite floating-point values.

Observed installation cost columns use BIGINT.

Fractional numeric preservation and explicit
financial precision require further testing.

### 13.6 Audit representation

Original incoming cost values are retained
using JSON-encoded representations.

Observed JSON-encoded fields are physically
stored as VARCHAR.

Unexpected representations in other audit
attributes, including non-string status values,
require further robustness testing.

### 13.7 Transaction and recovery limitations

Complete multi-table transaction atomicity
has not been established.

Partial destination failures, interrupted
processing and recovery behaviour require
further investigation.

### 13.8 Sensitive source information

Raw update and quarantine evidence may contain
sensitive information when real sources
are introduced.

Access, retention, deletion and disclosure
controls must be established before processing
sensitive production data.

---

## 14. Risk Mitigation

| Risk | Mitigation | Status |
|---|---|---|
| Valid cost overwritten by invalid update | Previous-value preservation | Demonstrated |
| Invalid restored cost | Full candidate revalidation | Demonstrated |
| Invalid new installation | Explicit rejection policy | Demonstrated |
| Invalid status update | Restricted recovery policy | Demonstrated |
| Unexplained partial acceptance | Decision audit | Demonstrated |
| Lost original validation evidence | Persistent quarantine | Demonstrated |
| Duplicate incoming identifiers | Batch validation | Demonstrated |
| Financial reporting inconsistency | Financial reconciliation | Demonstrated |
| Duplicate event replay | Deterministic event identity | Planned |
| Stale destination state | Concurrency controls | Planned |
| Out-of-order source events | Version-aware processing | Planned |
| Fractional financial values | Explicit precision policy | Planned |
| Incomplete historical lineage | Historical event modelling | Planned |
| Partial destination failure | Failure injection and recovery | Planned |
| Sensitive payload exposure | Access and retention controls | Planned |

Demonstrated controls apply to the controlled
foundation experiments.

They do not establish complete production
migration protection.

---

## 15. Automated Verification

### 15.1 Unit testing

The reusable safe merge module is supported
by 25 unit test cases.

The tests cover:

- Valid new installations.
- Valid existing installation updates.
- Incompatible incoming financial values.
- Negative and zero incoming costs.
- Missing incoming costs.
- Invalid new installations.
- Non-recoverable status violations.
- Multiple validation failures.
- Invalid previous financial values.
- Duplicate incoming identifiers.
- Missing installation identifiers.
- Empty incoming batches.
- Source and destination input immutability.
- Audit and quarantine reconciliation.
- Financial regression behaviour.

### 15.2 Integration testing

The safe merge integration suite contains
five controlled tests.

The tests verify:

1. Previous-value preservation and status updates.
2. Correct processing decisions.
3. Persistent decision audit evidence.
4. Persistent quarantine evidence.
5. Destination and financial reconciliation.

The integration tests use isolated temporary
DuckDB databases and isolated dlt pipeline state.

### 15.3 Foundation verification

| Evidence | Verified result |
|---|---|
| Safe merge unit tests | 25 |
| Safe merge integration tests | 5 |
| Total unit tests | 138 |
| Total integration tests | 29 |
| Environment and setup tests | 6 |
| Total automated tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical database integrity checks | 70 of 70 passed |

The recorded coverage applies specifically to
the reusable validation package.

The logical database integrity checks are
separate from the pytest suite.

The original learning experiment and reusable
safe merge module remain related but distinct
implementations.

---

## 16. Implementation References

- [Unsafe merge experiment](../../notebooks/11_merge_value_preservation.py)
- [Business rule experiment](../../notebooks/12_business_rule_validation.py)
- [Persistent quarantine experiment](../../notebooks/13_persistent_quarantine.py)
- [Safe merge experiment](../../notebooks/14_safe_merge.py)
- [Logical integrity verification](../../notebooks/15_logical_integrity_verification.py)
- [Installation validation module](../../src/green_grid/validation/installation_rules.py)
- [Safe merge module](../../src/green_grid/validation/safe_merge.py)
- [Safe merge unit tests](../../tests/unit/test_safe_merge.py)
- [Safe merge integration tests](../../tests/integration/test_safe_merge_integration.py)
- [Merge operation integration tests](../../tests/integration/test_merge_operations.py)
- [Schema contract integration tests](../../tests/integration/test_schema_contracts.py)

Generated experimental database files are
intentionally excluded from version control.

The isolated automated tests provide a more
repeatable verification entry point than
state-dependent learning experiments.

---

## 17. Review Triggers

This decision should be reviewed when:

1. Real-world installation updates are introduced.
2. Sparse source updates must be supported.
3. Explicit value-removal requests are required.
4. Additional fields become eligible for recovery.
5. Multiple ingestion writers are introduced.
6. Source event ordering becomes significant.
7. Deterministic replay becomes necessary.
8. Financial precision requirements change.
9. Historical installation modelling is introduced.
10. Destination data volumes increase materially.
11. New destination technologies are selected.
12. Partial destination failures are observed.
13. Business recovery policies change.
14. Sensitive source information is introduced.

Any significant recovery policy change should
be supported by explicit business requirements
and representative regression tests.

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
- [ADR-0004: Persistent Quarantine](0004-persistent-quarantine.md)

---

## 19. Decision Summary

GreenGrid Energy adopts business-aware safe
merge processing to protect previously valid
business information against defective
incoming updates.

Fully valid records may be inserted or updated.

Recoverable installation cost violations may
permit partial acceptance when previous-value
restoration and complete candidate revalidation
are successful.

Non-recoverable records remain rejected.

Original incoming payloads, validation failures
and processing decisions remain available
for investigation.

Deterministic replay, concurrency protection,
event ordering, historical modelling and
production recovery remain future requirements.

The guiding principle is:

An incoming update must not destroy previously
valid business information merely because the
destination can successfully load it.
