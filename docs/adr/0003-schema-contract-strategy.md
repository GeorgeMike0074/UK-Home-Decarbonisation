
# ADR-0003: Adopt Risk-Based Schema Contract Enforcement

| Attribute | Value |
|---|---|
| Decision identifier | ADR-0003 |
| Status | Accepted |
| Date documented | 20 December 2026 |
| Decision owner | Mike A. Akinremi |
| Project | GreenGrid Energy |
| Foundation Git commit | `790e52c` |
| Related decision | ADR-0002 |

---

## 1. Context

The GreenGrid Energy platform must ingest information
from source systems whose structures and data types
may change over time.

Future public API integration may introduce:

- Additional source attributes.
- Missing attributes.
- Unexpected nested structures.
- Incompatible data types.
- Changes to source representations.
- Changes to business terminology.

Uncontrolled schema changes may affect downstream
analytical models, reporting accuracy and business
integrity.

Conversely, excessively restrictive schema enforcement
may interrupt ingestion when legitimate source
enhancements occur.

The foundation experiments evaluated four dlt schema
contract strategies:

- evolve
- freeze
- discard_row
- discard_value

The experiments demonstrated that structural acceptance
does not necessarily establish business correctness.

This ADR retrospectively documents the selected
risk-based schema contract strategy.

---

## 2. Decision Drivers

The decision was influenced by:

1. Protection of business-critical information.
2. Controlled accommodation of legitimate schema changes.
3. Prevention of incompatible type variations.
4. Preservation of previously valid financial values.
5. Visibility of rejected records.
6. Prevention of misleading analytical metrics.
7. Predictable destination schemas.
8. Traceability of ingestion decisions.
9. Operational recoverability.
10. Future source and destination compatibility.

The project prioritises business integrity over
unconditional ingestion success.

---

## 3. Schema Contract Entities

dlt schema contracts can be configured for different
structural entities.

| Entity | Responsibility |
|---|---|
| tables | Controls unexpected table creation |
| columns | Controls unexpected column creation |
| data_type | Controls incompatible data-type variations |

These entities allow different enforcement strategies
to be applied within a single contract configuration.

An illustrative configuration is:

```python
schema_contract = {
    "tables": "freeze",
    "columns": "evolve",
    "data_type": "freeze",
}
```

The configuration allows controlled column evolution
while restricting unexpected tables and incompatible
data-type variations.

The precise behaviour depends on the existing schema,
resource configuration and ingestion context.

Schema contracts do not independently establish
required-field completeness, valid business ranges,
semantic consistency or financial correctness.

---

## 4. Alternatives Considered

### 4.1 Option A: evolve

Permit supported schema changes during ingestion.

Advantages:

- Accommodates legitimate source enhancements.
- Reduces interruptions caused by new attributes.
- Supports progressive source discovery.
- Allows historical records to remain available.

Disadvantages:

- May introduce unexpected columns or tables.
- May introduce incompatible type variants.
- May increase downstream maintenance requirements.
- Does not guarantee semantic compatibility.

Appropriate use cases include controlled source
discovery and approved additive schema evolution.

Unrestricted evolution is not selected as the
default policy for business-critical data types.

### 4.2 Option B: freeze

Reject schema changes that violate the configured
contract.

Advantages:

- Protects established structural expectations.
- Prevents unapproved schema changes.
- Makes incompatible changes visible.
- Supports predictable downstream schemas.

Disadvantages:

- May interrupt ingestion.
- Requires investigation of failed load packages.
- May reject legitimate source enhancements.
- Requires operational recovery procedures.

Appropriate use cases include stable source schemas,
business-critical fields and controlled downstream
interfaces.

### 4.3 Option C: discard_row

Exclude a record that violates the configured contract.

Advantages:

- Allows compatible records to continue processing.
- Prevents the affected record from entering the
  destination through the configured contract.
- May be suitable for independently recoverable records.

Disadvantages:

- Reduces retained source record counts.
- May introduce analytical selection bias.
- May conceal business events without separate monitoring.
- May exclude otherwise useful information.

This option must not be used without appropriate
record-level reconciliation and rejection visibility.

### 4.4 Option D: discard_value

Exclude an incompatible value while retaining
other compatible record attributes.

Advantages:

- Retains otherwise useful record information.
- Allows compatible attributes to continue processing.
- May be appropriate for optional non-critical fields.

Disadvantages:

- Reduces field completeness.
- May introduce missing business values.
- May overwrite previously valid values during merge.
- May produce misleading analytical aggregates.

This option is not selected as an unconditional
strategy for business-critical financial updates.

---

## 5. Decision

Adopt risk-based schema contract enforcement.

Select schema contract modes according to:

- Source maturity.
- Structural stability.
- Business criticality.
- Destination loading strategy.
- Downstream analytical dependencies.
- Recovery and reconciliation requirements.

The selected policy combines structural enforcement
with explicit Python business validation.

Persistent quarantine and safe merge processing
provide additional application-level controls.

The four schema contract modes remain available for
appropriate controlled use cases.

No single mode is selected as universally appropriate
for every source or destination.

---

## 6. Schema Contract Policy

### 6.1 Policy by processing context

| Processing context | Preferred approach |
|---|---|
| Initial source discovery | Controlled evolve |
| Approved additive changes | Controlled column evolution |
| Stable production-facing structures | Consider freeze |
| Business-critical incompatible types | Freeze or pre-load validation |
| Recoverable invalid records | Explicit quarantine before loading |
| Optional non-critical attributes | Controlled discard_value where justified |
| Financial updates | Business validation and safe merge |
| Unexpected nested structures | Review before accepting new tables |

These are architectural policy decisions.

They are not evidence that every future source
already implements the proposed configuration.

### 6.2 Business-critical attributes

The current installation model contains attributes
whose incorrect representation may materially affect
business reporting.

Examples include:

- installation_id
- installation_cost
- status
- equipment capacity
- equipment type

Structural compatibility alone is insufficient.

A negative numeric installation cost may satisfy a
numeric schema while violating business rules.

A valid string may contain an unapproved installation
status.

The reusable validation package therefore remains
responsible for explicit business validation.

### 6.3 Controlled evolution

Additive schema changes should be evaluated for:

- Business meaning.
- Expected data type.
- Nullability.
- Historical completeness.
- Downstream model compatibility.
- Reporting consequences.
- Source documentation.

Where an approved change is accepted, historical
records may legitimately contain NULL for newly
introduced attributes.

Historical completeness must not be confused with
a failed ingestion.

---

## 7. Architecture Implications

### 7.1 Structural and business validation

```mermaid
flowchart TD
    A[Incoming source records]
    A --> B[Business validation]

    B --> C{Business rules satisfied}

    C -->|Yes| D[Accepted candidate]
    C -->|No| E[Quarantine or recovery policy]

    E --> F{Recovery permitted}
    F -->|Yes| G[Restore permitted previous values]
    G --> H[Revalidate complete candidate]
    H --> I{Revalidation successful}
    I -->|Yes| D
    I -->|No| J[Rejected record]
    F -->|No| J

    D --> K[dlt schema contract]
    K --> L{Structural contract satisfied}

    L -->|Yes| M[Destination loading]
    L -->|No| N[Configured contract response]

    M --> O[SQL reconciliation]
    J --> P[Quarantine evidence]
    N --> Q[Operational investigation]
```

This is a conceptual architecture combining the
capabilities demonstrated in foundation experiments.

It does not establish that a single integrated
production pipeline has been deployed.

### 7.2 Contract selection

```mermaid
flowchart TD
    A[Detected schema change]
    A --> B{Approved additive change}

    B -->|Yes| C[Controlled evolution]
    B -->|No| D{Business-critical change}

    D -->|Yes| E[Reject or investigate]
    D -->|No| F{Recoverable record or value}

    F -->|Yes| G[Evaluate controlled discard policy]
    F -->|No| E

    C --> H[Verify downstream compatibility]
    G --> I[Reconcile records and values]
    E --> J[Record failure and recovery decision]

    H --> K[Document engineering evidence]
    I --> K
    J --> K
```

The diagram describes a proposed decision process.

Contract selection remains dependent on source
requirements and business risk.

---

## 8. Engineering Evidence

### 8.1 Controlled schema evolution

Experiment 4 introduced four additional equipment
attributes.

| Evidence | Verified result |
|---|---|
| Original installation schema columns | 8 |
| Evolved installation schema columns | 12 |
| Installation records retained | 6 |
| Records with new equipment attributes | 1 |
| Historical records with NULL new attributes | 5 |

The new attributes were manufacturer, model, SCOP
and refrigerant.

The existing installation records remained available.

### 8.2 Unexpected column rejection

Experiment 5A introduced an unexpected
installer_rating attribute.

The configured freeze policy rejected the schema
violation.

The previously persisted destination records remained
unchanged in the controlled experiment.

The failed load package was inspected and aborted.

### 8.3 Incompatible data-type rejection

Experiment 5B introduced an incompatible installation
cost value of Unknown.

The data-type freeze policy rejected the attempted
installation_cost__v_text variant.

The previously persisted destination records remained
unchanged.

The failed load package was inspected and aborted.

### 8.4 Record exclusion

Experiment 5C.1 evaluated discard_row.

| Evidence | Verified result |
|---|---|
| Combined source population | 5 |
| Destination records | 4 |
| Excluded incompatible records | 1 |
| Completed installations | 3 |
| Source completion rate | 60% |
| Destination completion rate | 75% |
| Completion-rate distortion | 15 percentage points |
| Total known installation costs | GBP 33,000 |

The increased completion rate resulted from record
exclusion rather than improved installation activity.

### 8.5 Value exclusion

Experiment 5C.2 evaluated discard_value.

| Evidence | Verified result |
|---|---|
| Combined source population | 5 |
| Destination records | 5 |
| Records with known installation costs | 4 |
| Cost completeness | 80% |
| Completed installations | 3 |
| Completion rate | 60% |
| Total known installation costs | GBP 33,000 |

The affected record remained available.

The incompatible cost was not retained as a numeric
installation cost.

### 8.6 Unsafe merge behaviour

Experiment 5C.3 evaluated discard_value during a merge
against an existing installation record.

| Evidence | Before merge | After merge |
|---|---:|---:|
| Installation records | 2 | 2 |
| Completed installations | 1 | 2 |
| Completion rate | 50% | 100% |
| Cost completeness | 100% | 50% |
| Total known installation costs | GBP 15,700 | GBP 8,500 |
| Average known installation cost | GBP 7,850 | GBP 8,500 |

The previous valid installation cost of GBP 7,200
was overwritten with NULL.

The reduction in recorded known costs was 45.86%.

The experiment demonstrates that successful structural
processing does not guarantee preservation of existing
business values.

These figures are synthetic experimental values.

They do not represent actual commercial losses.

### 8.7 Business-aware recovery

The subsequent safe merge experiment introduced
explicit value preservation and revalidation.

| Evidence | Verified result |
|---|---|
| Previous valid synthetic costs preserved | GBP 15,700 |
| Final safe merge cost | GBP 41,200 |
| Final cost completeness | 100% |
| Financial reconciliation difference | GBP 0 |

Safe merge is an application-level processing policy.

It is not an additional dlt schema contract mode.

---

## 9. Positive Consequences

The selected strategy supports:

- Controlled schema evolution.
- Explicit structural enforcement.
- Improved visibility of incompatible source changes.
- Protection of business-critical information.
- More predictable analytical schemas.
- Separation of structural and business validation.
- Explicit assessment of record exclusion.
- Explicit assessment of value exclusion.
- Evidence-based ingestion policy decisions.

The approach allows different source requirements
to be addressed without assuming that one contract
mode is appropriate for every situation.

---

## 10. Negative Consequences

### 10.1 Operational complexity

Restrictive schema contracts may interrupt ingestion.

Failed packages require investigation and appropriate
recovery or abortion procedures.

Automated production recovery has not yet been
implemented.

### 10.2 Analytical completeness

Record and value exclusion may affect:

- Record counts.
- Completion rates.
- Financial totals.
- Average installation costs.
- Regional comparisons.
- Downstream analytical models.

Reconciliation is required to identify these effects.

### 10.3 Application complexity

Business validation, quarantine and safe merge
introduce additional application responsibilities.

These responsibilities include:

- Maintaining validation rules.
- Maintaining semantic definitions.
- Recording rejection reasons.
- Preserving original payloads.
- Testing recovery decisions.
- Monitoring reconciliation outcomes.

### 10.4 Numeric representation

The current business validation accepts supported
integer and finite floating-point values.

Observed installation cost and equipment capacity
columns use BIGINT.

Fractional numeric preservation and explicit financial
precision require further testing.

Schema contracts must not be assumed to resolve
all precision and representation risks.

---

## 11. Risk Mitigation

| Risk | Mitigation | Status |
|---|---|---|
| Unapproved columns | Column freeze policy | Demonstrated |
| Incompatible type variants | Data-type freeze policy | Demonstrated |
| Legitimate additive changes | Controlled evolution | Demonstrated |
| Record exclusion bias | Source-to-destination reconciliation | Demonstrated |
| Missing financial values | Cost completeness verification | Demonstrated |
| Overwritten valid costs | Safe merge and revalidation | Demonstrated |
| Invalid business attributes | Explicit Python validation | Demonstrated |
| Untraceable rejected records | Persistent quarantine | Demonstrated |
| Dependency behaviour changes | Automated regression tests | Demonstrated |
| Fractional numeric loss | Explicit precision testing | Planned |
| Failed production loads | Operational recovery procedures | Planned |
| Cross-destination differences | Destination compatibility testing | Planned |

The demonstrated controls apply to the controlled
foundation experiments.

They do not establish complete production protection.

---

## 12. Automated Verification

The schema contract integration suite contains six
controlled tests covering:

1. Approved additive schema evolution.
2. Unexpected column rejection.
3. Incompatible data-type rejection.
4. Record exclusion behaviour.
5. Value exclusion behaviour.
6. Unsafe merge value replacement.

The unsafe merge test is a characterisation test.

It intentionally verifies the observed framework
behaviour so that the risk remains visible.

Separate safe merge tests verify the application-level
mitigation.

The recorded foundation verification includes:

| Evidence | Verified result |
|---|---|
| Schema contract integration tests | 6 |
| Total integration tests | 29 |
| Total automated tests | 173 passed |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical database integrity checks | 70 of 70 passed |

Coverage applies to the reusable validation package,
not every notebook or external framework component.

The logical database integrity checks are separate
from the pytest suite.

---

## 13. Implementation References

The following files contain the relevant engineering
experiments and verification logic.

- [Schema evolution verification](../../notebooks/04_validate_schema_evolution.py)
- [Schema contract experiment](../../notebooks/05_schema_contracts.py)
- [Schema contract debugging](../../notebooks/06_debug_schema_contracts.py)
- [Data-type contract experiment](../../notebooks/08_data_type_contracts.py)
- [Discard row experiment](../../notebooks/09_discard_row_contract.py)
- [Discard value experiment](../../notebooks/10_discard_value_contract.py)
- [Unsafe merge experiment](../../notebooks/11_merge_value_preservation.py)
- [Safe merge experiment](../../notebooks/14_safe_merge.py)
- [Business validation module](../../src/green_grid/validation/installation_rules.py)
- [Safe merge module](../../src/green_grid/validation/safe_merge.py)
- [Schema contract integration tests](../../tests/integration/test_schema_contracts.py)
- [Safe merge integration tests](../../tests/integration/test_safe_merge_integration.py)

The learning scripts represent independent controlled
experiments.

Their generated database files are intentionally
excluded from version control.

---

## 14. Review Triggers

This decision should be reviewed when:

1. A new real-world source is introduced.
2. Source schemas change unexpectedly.
3. Business-critical attributes are introduced.
4. New destination technologies are selected.
5. Numeric precision requirements change.
6. Rejection rates exceed agreed operational thresholds.
7. Downstream analytical requirements change.
8. Framework upgrades modify contract behaviour.
9. Incremental loading introduces new recovery risks.
10. Historical modelling introduces new integrity
    requirements.

Any significant change to the contract policy should
be supported by documented requirements and
representative regression tests.

---

## 15. Related Documentation

- [Project README](../../README.md)
- [System Architecture](../architecture.md)
- [Data Quality and Governance](../data_quality.md)
- [Testing and Quality Assurance](../testing.md)
- [Business and Technical Requirements](../requirements.md)
- [ADR-0001: Local-First Architecture](0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](0002-dlt-and-duckdb.md)

---

## 16. Decision Summary

GreenGrid Energy adopts risk-based schema contract
enforcement rather than unconditional schema evolution
or unconditional rejection.

Controlled evolution supports legitimate source
enhancements.

Restrictive contracts protect established structural
expectations.

Record and value exclusion require explicit assessment
of analytical and business consequences.

Business-critical information requires additional
application validation, quarantine, reconciliation
and recovery controls.

The guiding principle is:

A successful data load is not sufficient evidence
of correct business information.
