
# Engineering Experiments Catalogue

**Project:** UK Home Decarbonisation and Heat Pump Deployment Intelligence Platform

**Organisation:** GreenGrid Energy (fictional)

**Author:** Mike A. Akinremi

**Document version:** 1.0

**Date documented:** 20 December 2026

**Foundation commit:** `790e52c`

**Scope:** Phase 1 — Foundation and Local Data Engineering

---

## 1. Purpose

This catalogue records the controlled engineering experiments undertaken
during the development of the GreenGrid Energy data platform.

The objective is to demonstrate evidence-based engineering decisions,
rather than merely document the technologies used.

The experiments investigate:

- Data ingestion and persistence.
- Repeatable processing and merge behaviour.
- Schema evolution and schema enforcement.
- Data quality and business validation.
- Persistent quarantine and auditability.
- Preservation of previously valid business information.
- Automated testing and logical integrity.
- Non-destructive troubleshooting and reconciliation.

All installation records used in these experiments are synthetic.
The results do not represent actual customers, installations,
commercial savings or measured environmental outcomes.

---

## 2. Experimental methodology

Each experiment follows a controlled investigation process:

1. Define the engineering question.
2. Establish the expected behaviour.
3. Prepare an isolated test scenario.
4. Execute the experiment.
5. Collect destination and pipeline evidence.
6. Compare expected and observed outcomes.
7. Investigate unexpected behaviour.
8. Establish an engineering decision.
9. Record limitations and follow-up actions.

```mermaid
flowchart TD
    A[Engineering question] --> B[Hypothesis]
    B --> C[Controlled experiment]
    C --> D[Evidence collection]
    D --> E{Expected behaviour?}
    E -->|Yes| F[Record verified outcome]
    E -->|No| G[Root cause investigation]
    G --> H[Corrective action]
    H --> C
    F --> I[Engineering decision]
    I --> J[Regression verification]
    J --> K[Document limitations]
```

Unexpected outcomes are treated as engineering evidence.
They are not automatically classified as unsuccessful experiments.

---

## 3. Verified source inventory

Static source inspection was completed without importing or executing
the experimental scripts.

| Inventory metric | Verified result |
|---|---:|
| Engineering experiment scripts | 15 |
| Successfully parsed scripts | 15 |
| Syntax errors | 0 |
| Total source lines | 6,326 |
| Total source bytes | 147,429 |
| Function names counted | 81 |
| Static assert statements | 142 |
| Scripts with main guards | 10 |
| Scripts with module docstrings | 2 |
| Reusable validation modules | 3 |
| Automated test files | 12 |
| Test fixture files | 2 |
| Experimental DuckDB databases | 7 |
| Database storage bytes | 18,698,240 |
| Database storage MiB | 17.83 |
| Fingerprinted source files | 18 |
| Changed source files | 0 |
| Discovery verification checks | 10 of 10 passed |

Function names were counted uniquely within each inspected script.
The resulting total is not necessarily the number of globally unique
functions.

Static assertion counts are not equivalent to automated test counts.

Successful AST parsing demonstrates syntactic validity, not runtime
correctness or production readiness.

---

## 4. Experiment register

| ID | Implementation | Lines | Investigation |
|---|---|---:|---|
| EXP-01 | [First dlt pipeline](../notebooks/01_first_dlt_pipeline.py) | 128 | Ingestion and merge |
| EXP-02 | [Installation validation](../notebooks/02_validate_installations.py) | 192 | SQL reconciliation |
| EXP-03 | [Pipeline metadata](../notebooks/03_inspect_pipeline_metadata.py) | 109 | Operational metadata |
| EXP-04 | [Schema evolution](../notebooks/04_validate_schema_evolution.py) | 199 | Additive schema changes |
| EXP-05 | [Schema contracts](../notebooks/05_schema_contracts.py) | 321 | Unexpected column rejection |
| EXP-06 | [Contract debugging](../notebooks/06_debug_schema_contracts.py) | 157 | Failure investigation |
| EXP-07 | [Resource inspection](../notebooks/07_inspect_resource.py) | 85 | Source configuration |
| EXP-08 | [Data type contracts](../notebooks/08_data_type_contracts.py) | 229 | Incompatible data types |
| EXP-09 | [Discard row](../notebooks/09_discard_row_contract.py) | 550 | Record-level rejection |
| EXP-10 | [Discard value](../notebooks/10_discard_value_contract.py) | 471 | Field-level rejection |
| EXP-11 | [Merge value preservation](../notebooks/11_merge_value_preservation.py) | 547 | Unsafe value replacement |
| EXP-12 | [Business rule validation](../notebooks/12_business_rule_validation.py) | 624 | Domain-specific validation |
| EXP-13 | [Persistent quarantine](../notebooks/13_persistent_quarantine.py) | 859 | Rejection evidence |
| EXP-14 | [Safe merge](../notebooks/14_safe_merge.py) | 1,030 | Business-aware updates |
| EXP-15 | [Logical integrity](../notebooks/15_logical_integrity_verification.py) | 825 | Cross-table reconciliation |
| | **Total** | **6,326** | |

The catalogue identifiers provide stable documentation references.
They do not replace the original learning milestone identifiers.

---

## 5. Ingestion and persistence experiments

### 5.1 EXP-01 — First dlt pipeline

**Engineering question**

Can synthetic installation records be ingested into DuckDB using dlt,
with a stable business key and repeatable merge behaviour?

**Approach**

- Define a dlt installation resource.
- Use `installation_id` as the merge key.
- Load nested equipment information.
- Repeat the same business data.
- Update an existing installation.
- Insert a new installation.

**Observed evidence**

| Scenario | Records | Completed | Completion rate | Total cost |
|---|---:|---:|---:|---:|
| Initial load | 5 | 2 | 40% | GBP 40,800 |
| Repeated load | 5 | 2 | 40% | GBP 40,800 |
| Existing record update | 5 | 3 | 60% | GBP 40,800 |
| New record insertion | 6 | 3 | 50% | GBP 49,700 |

Repeated ingestion did not introduce duplicate business records.

An existing installation status was successfully updated.
A new installation was inserted without removing unaffected records.

**Engineering decision**

Use business-key-based merge processing for installation
current-state datasets.

**Business relevance**

Supports repeated ingestion of operational installation information
without inflating installation counts.

**Limitations**

Business-level idempotency does not imply identical technical metadata.
The insertion experiment used manually selected records rather than
automatic incremental extraction.

The current experimental script was modified during successive
learning exercises. Running it once against a fresh database is not
guaranteed to reproduce the entire historical six-record snapshot.

---

### 5.2 EXP-02 — Installation validation

**Engineering question**

Can SQL independently reconcile the destination records and
business metrics produced by ingestion?

**Approach**

Inspect the destination schema, record counts, installation identifiers,
completion rates, costs and targeted installation updates.

**Observed evidence**

The initial five-record snapshot contained:

- Five unique installation identifiers.
- Two completed installations.
- A completion rate of 40%.
- Total installation costs of GBP 40,800.
- Average installation costs of GBP 8,160.

Subsequent validation confirmed the controlled update and insertion
scenarios.

**Engineering decision**

Validate destination outcomes independently of pipeline success messages.

**Business relevance**

Prevents technically successful loads from being accepted without
business-level reconciliation.

**Limitations**

The SQL checks operate on controlled synthetic snapshots.
They do not establish completeness against a real external source.

---

### 5.3 EXP-03 — Pipeline metadata and lineage

**Engineering question**

Can dlt metadata explain when records were loaded and how the
destination schema changed?

**Approach**

Inspect:

- `_dlt_loads`
- `_dlt_pipeline_state`
- `_dlt_version`
- Business records containing `_dlt_load_id`

**Observed evidence**

The experiments demonstrated successful load tracking, schema history
and relationships between current business records and load metadata.

Repeated business data could retain the same business values while
receiving different technical load identifiers.

**Engineering decision**

Retain operational metadata and distinguish business idempotency
from technical execution history.

**Business relevance**

Supports troubleshooting, operational monitoring and investigation
of record provenance.

**Limitations**

Load identifier existence does not provide complete field-level lineage.
Current-state merge processing does not preserve every historical
business version.

---

### 5.4 EXP-04 — Controlled schema evolution

**Engineering question**

Can new equipment attributes be introduced without losing existing
installation records?

**Approach**

Introduce four additional attributes for a synthetic installation:

- Manufacturer.
- Model.
- Seasonal coefficient of performance.
- Refrigerant.

**Observed evidence**

| Metric | Result |
|---|---:|
| Original destination columns | 8 |
| Evolved destination columns | 12 |
| Installation records retained | 6 |
| Records containing new attributes | 1 |
| Existing records with new attributes absent | 5 |

The new attributes were introduced successfully.
Historical records remained available with null values in the new
columns.

**Engineering decision**

Permit controlled additive schema evolution where compatible with
the destination's data contract.

**Business relevance**

Allows new installation and equipment information to be introduced
without requiring a complete destination rebuild.

**Limitations**

New-column completeness was only one of six records.
Schema evolution does not automatically backfill historical data.

---

## 6. Schema contract and troubleshooting experiments

### 6.1 EXP-05 — Unexpected column rejection

**Engineering question**

Can an unexpected source attribute be rejected without modifying
previously accepted destination records?

**Approach**

Establish a baseline and apply a freeze contract.
Introduce an unexpected `installer_rating` attribute.

**Observed evidence**

The corrected experiment raised a schema validation error.
The destination retained two baseline installation records and
eight columns.

The failed load package was investigated and aborted.

**Engineering decision**

Use strict schema contracts where unexpected structural changes
must be explicitly reviewed.

**Business relevance**

Reduces the risk of unapproved source changes silently affecting
downstream reporting.

**Limitations**

The initial experimental attempt did not actually supply the
unexpected attribute. Additional input verification was required.

---

### 6.2 EXP-06 — Schema contract debugging

**Engineering question**

Can pipeline metadata distinguish an unsuccessful contract test
from a genuine schema enforcement failure?

**Approach**

Inspect schema metadata, load history, pipeline state and
pending load packages.

**Observed evidence**

The investigation helped establish that the original test input
had not exercised the intended unexpected-column scenario.

Subsequent corrected execution demonstrated the expected rejection.

**Engineering decision**

Inspect actual source input and pipeline metadata before concluding
that a framework feature is defective.

**Business relevance**

Improves the reliability of incident investigation and avoids
unnecessary changes to functioning ingestion controls.

**Limitations**

The diagnostic is specific to the controlled local experiment.

---

### 6.3 EXP-07 — Source resource inspection

**Engineering question**

Does the configured resource expose the data required to exercise
the intended schema contract?

**Approach**

Inspect the actual dlt resource and its supplied records.

**Observed evidence**

Resource inspection supported correction of the test scenario and
verification that the unexpected attribute was genuinely present.

**Engineering decision**

Introduce preflight source assertions for controlled schema
contract experiments.

**Business relevance**

Ensures validation scenarios actually exercise the failure conditions
they claim to test.

**Limitations**

The script uses dynamic module inspection.
It should not be treated as a generally safe module import utility.

---

### 6.4 EXP-08 — Incompatible data type rejection

**Engineering question**

Can a numeric installation cost reject an incompatible text value?

**Approach**

Supply the value `"Unknown"` for an existing numeric cost field.
Apply a freeze contract to data types.

**Observed evidence**

The incompatible value triggered schema validation failure involving
the proposed variant column `installation_cost__v_text`.

Previously accepted destination data remained unchanged.
The failed package was subsequently aborted.

**Engineering decision**

Explicitly control incompatible type changes rather than silently
accepting unexpected variant columns in governed datasets.

**Business relevance**

Protects financial reporting from inconsistent source data types.

**Limitations**

Schema enforcement alone does not identify all invalid business
values, such as negative numeric installation costs.

---

### 6.5 EXP-09 — Record-level rejection

**Engineering question**

Can incompatible records be discarded while valid records continue
through ingestion?

**Approach**

Apply `discard_row` to incompatible data types in a batch containing
both valid and invalid installation records.

**Observed evidence**

| Metric | Result |
|---|---:|
| Baseline records | 2 |
| Incoming records | 3 |
| Incoming records accepted | 2 |
| Incoming records discarded | 1 |
| Final destination records | 4 |
| Completed installations | 3 |
| Destination completion rate | 75% |
| Combined source completion rate | 60% |
| Known installation costs | GBP 33,000 |

The incompatible record was excluded while valid records were loaded.

**Engineering decision**

Use record-level rejection only when its effect on completeness
and analytical populations is understood.

**Business relevance**

Maintains processing continuity but may introduce selection bias
into operational performance measures.

**Limitations**

Discarded records require separate evidence capture if remediation
and accountability are required.

---

### 6.6 EXP-10 — Field-level rejection

**Engineering question**

Can valid fields be retained when another field has an incompatible
data type?

**Approach**

Apply `discard_value` to the same controlled mixed-quality scenario.

**Observed evidence**

| Metric | Result |
|---|---:|
| Final destination records | 5 |
| Completed installations | 3 |
| Completion rate | 60% |
| Records with known costs | 4 |
| Cost completeness | 80% |
| Known installation costs | GBP 33,000 |
| Average known cost | GBP 8,250 |

The invalid cost became null while other installation information
was retained.

**Engineering decision**

Field-level rejection may be useful for non-critical attributes,
but requires explicit completeness monitoring.

**Business relevance**

Preserves more operational information than whole-record rejection.

**Limitations**

A null value can affect aggregates and may overwrite previously
valid information during merge processing.

---

## 7. Business integrity and governance experiments

### 7.1 EXP-11 — Unsafe merge value replacement

**Engineering question**

Does `discard_value` protect a previously valid destination value
when an incompatible update is merged?

**Hypothesis**

The previously valid cost might remain unchanged when the
incoming incompatible value is discarded.

**Observed evidence**

The hypothesis was not supported.

| Metric | Before update | After update |
|---|---:|---:|
| Installation records | 2 | 2 |
| Completion rate | 50% | 100% |
| Cost completeness | 100% | 50% |
| Known installation costs | GBP 15,700 | GBP 8,500 |
| Average known cost | GBP 7,850 | GBP 8,500 |

A previously valid cost of GBP 7,200 was replaced by null.

The known-cost aggregate decreased by GBP 7,200 even though the
incoming update did not establish a genuine financial adjustment.

**Engineering decision**

Do not rely on schema contracts alone to preserve business-critical
values during merge processing.

**Business relevance**

Demonstrates a risk of silent information loss and misleading
financial aggregates during data migration.

**Limitations**

The observed reduction represents a synthetic reporting discrepancy,
not actual financial loss.

---

### 7.2 EXP-12 — Business rule validation

**Engineering question**

Can domain-specific rules detect invalid records that might otherwise
satisfy structural schema requirements?

**Approach**

Implement eight validation rules.

| Rule | Validation requirement |
|---|---|
| DQ001 | Non-empty installation identifier |
| DQ002 | Non-empty installation location |
| DQ003 | Approved installation status |
| DQ004 | Valid finite numeric installation cost |
| DQ005 | Strictly positive installation cost |
| DQ006 | Approved equipment type |
| DQ007 | Positive numeric equipment capacity |
| DQ008 | No duplicate installation identifiers within the incoming batch |

**Observed evidence**

| Metric | Result |
|---|---:|
| Synthetic source records | 13 |
| Accepted records | 3 |
| Rejected records | 10 |
| Validation violations | 13 |
| Accepted installation costs | GBP 24,800 |

Multiple violations could be associated with a single record.

The validation process did not modify the original source records.

**Engineering decision**

Separate business validation from structural schema enforcement.

**Business relevance**

Prevents invalid financial, operational and equipment information
from entering governed installation datasets.

**Limitations**

The rules are fictional domain assumptions requiring business
approval before real operational use.

---

### 7.3 EXP-13 — Persistent quarantine

**Engineering question**

Can invalid records be retained with sufficient evidence for
investigation and reconciliation?

**Approach**

Separate raw source records, accepted installations, quarantined
records, validation errors and batch audit information.

**Observed evidence**

| Dataset | Records |
|---|---:|
| Raw installations | 13 |
| Accepted installations | 3 |
| Quarantined installations | 10 |
| Validation errors | 13 |
| Batch audit | 1 |

The controlled batch achieved:

- Acceptance rate of approximately 23.08%.
- Rejection rate of approximately 76.92%.
- Complete source-to-disposition reconciliation.
- Persistent record-level validation evidence.

**Engineering decision**

Retain rejected records and validation evidence instead of relying
solely on silent exclusion or application logs.

**Business relevance**

Supports accountability, investigation, remediation and auditability.

**Limitations**

The deliberately defective synthetic batch is not representative
of real source quality.

Replay-safe event identity, operational remediation workflows and
cross-table transactional guarantees remain unverified.

---

### 7.4 EXP-14 — Business-aware safe merge

**Engineering question**

Can valid operational updates be accepted without replacing
previously valid financial values with invalid incoming data?

**Approach**

Apply a controlled merge decision policy:

- Accept fully valid inserts and updates.
- Preserve an existing valid cost for eligible cost-only failures.
- Revalidate the complete candidate record.
- Reject other invalid updates.
- Reject invalid new installations.
- Retain raw updates, audit decisions and quarantine evidence.

```mermaid
flowchart TD
    A[Incoming installation] --> B[Business validation]
    B --> C{Record valid?}
    C -->|Yes| D[Accept insert or update]
    C -->|No| E{Existing record and cost-only failure?}
    E -->|No| F[Reject and quarantine]
    E -->|Yes| G[Restore previous cost]
    G --> H{Complete candidate valid?}
    H -->|Yes| I[Accept partial update]
    H -->|No| F
    I --> J[Retain invalid source evidence]
    D --> K[Merge audit]
    F --> K
    J --> K
```

**Observed evidence**

| Decision | Count |
|---|---:|
| INSERT_ACCEPTED | 1 |
| UPDATE_ACCEPTED | 1 |
| PARTIAL_UPDATE | 2 |
| REJECTED | 2 |
| Total incoming decisions | 6 |

| Business metric | Result |
|---|---:|
| Baseline installation costs | GBP 32,600 |
| Previously valid costs preserved | GBP 15,700 |
| Valid cost adjustment | GBP 400 |
| Valid new installation | GBP 8,200 |
| Final installation costs | GBP 41,200 |
| Final installation records | 5 |
| Completed installations | 3 |
| Final completion rate | 60% |
| Final cost completeness | 100% |
| Financial reconciliation difference | GBP 0 |

The financial reconciliation is:

`32,600 + 400 + 8,200 = 41,200`

Previously valid costs were preserved without preventing eligible
installation status updates.

**Engineering decision**

Adopt explicit business-aware merge decisions for critical
installation attributes.

**Business relevance**

Protects reporting integrity while maintaining operational data
freshness and preserving evidence of rejected source values.

**Limitations**

The experiment assumes complete incoming record snapshots and
single-writer processing.

Out-of-order updates, concurrent writers, replay-safe identifiers,
historical versioning and production-scale processing remain
outstanding.

The preserved GBP 15,700 represents synthetic data values protected,
not realised financial savings.

---

### 7.5 EXP-15 — Logical integrity verification

**Engineering question**

Can relationships, reconciliation rules and lineage references be
verified independently across the experimental databases?

**Approach**

Execute read-only logical integrity checks covering:

- Business key completeness.
- Duplicate business identifiers.
- Load metadata references.
- Quarantine relationships.
- Batch reconciliation.
- JSON syntax.
- Safe merge audit relationships.
- Financial and operational consistency.

**Observed evidence**

| Database | Passed checks |
|---|---:|
| greengrid.duckdb | 3 |
| data_quality_lab.duckdb | 28 |
| discard_row_lab.duckdb | 3 |
| discard_value_lab.duckdb | 3 |
| merge_value_lab.duckdb | 3 |
| safe_merge_lab.duckdb | 27 |
| schema_contract_lab.duckdb | 3 |
| **Total** | **70** |

All 70 checks passed following correction of a semantic
compatibility issue in the verification logic.

**Engineering decision**

Verify logical relationships independently where physical database
constraints do not enforce the required business relationships.

**Business relevance**

Supports reconciliation and investigation across related datasets.

**Limitations**

The verifier targets existing controlled database snapshots.
It is not yet a fresh-clone or production monitoring solution.

JSON syntax checks do not establish full semantic correctness.

---

## 8. Schema contract comparison

The following results originate from controlled synthetic scenarios.

| Strategy | Behaviour demonstrated | Principal risk |
|---|---|---|
| evolve | Accept compatible structural additions | Uncontrolled schema growth |
| freeze | Reject prohibited structural changes | Processing interruption |
| discard_row | Exclude incompatible records | Incomplete analytical population |
| discard_value | Retain valid fields | Missing or overwritten values |
| Business-aware safe merge | Preserve eligible valid destination values | Additional decision complexity |

The appropriate strategy depends on the business importance of
the affected dataset and attributes.

Structural validity and business validity must be assessed separately.

---

## 9. Automated testing experiments

The experimental business logic was progressively extracted into
reusable validation modules.

### 9.1 Reusable implementation

| Module | Responsibility |
|---|---|
| [installation_rules.py](../src/green_grid/validation/installation_rules.py) | Domain validation |
| [quarantine.py](../src/green_grid/validation/quarantine.py) | Persistent quarantine dataset preparation |
| [safe_merge.py](../src/green_grid/validation/safe_merge.py) | Business-aware merge decisions |

The original experimental implementations remain available as
historical learning references.

### 9.2 Verified testing baseline

| Metric | Result |
|---|---:|
| Unit tests | 138 |
| Integration tests | 29 |
| Environment and setup tests | 6 |
| Total automated tests | 173 passed |
| Validation statements | 156 |
| Missing validation statements | 0 |
| Validation branches | 52 |
| Partial validation branches | 0 |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |

The coverage result applies to `green_grid.validation`, not the
entire repository.

### 9.3 Regression evidence

The automated suite includes controlled tests for:

- Individual and batch validation.
- Duplicate installation identifiers.
- Source record immutability.
- Persistent quarantine.
- Safe merge decisions.
- Schema evolution.
- Schema freeze behaviour.
- Record and field rejection.
- Unsafe merge characterisation.
- Business-key-based merge idempotency.
- Destination persistence and lineage.

Integration tests use isolated temporary databases and pipeline
state directories.

Further details are available in the [testing documentation](testing.md).

---

## 10. Engineering incident register

### 10.1 GG-DQ-001 — Semantic vocabulary mismatch

**Symptom:** One logical integrity check initially failed.

**Cause:** Historical and refactored quarantine implementations
used different disposition labels.

Historical labels included `Accepted` and `Quarantined`.
Refactored labels included `ACCEPTED` and `REJECTED`.

**Investigation:** Record routing and associated quarantine
evidence were independently reconciled.

**Resolution:** The verification logic introduced an explicit
compatibility mapping.

**Verified outcome:** 70 of 70 logical integrity checks passed.

**Preventive action:** Establish a shared canonical disposition
contract for future implementations.

**Status:** Closed for the controlled verification scenario.

---

### 10.2 GG-ENC-001 — Unicode character corruption

**Symptom:** Two requirements verification checks failed despite
the document containing the correct heading and original content.

**Observed character conversion:**

- Expected Unicode code point: U+2014.
- Received Unicode code point: U+003F.

The character corruption occurred during transmission of a
Python verification script through PowerShell.

**Resolution:**

- Configure UTF-8 for the current terminal session.
- Construct expected Unicode characters programmatically.
- Separate heading and original-content validation.
- Apply consistent Boolean verification logic.

**Verified outcome:**

- Character transmission verification passed.
- Preservation regression: 7 of 7 passed.
- Final traceability verification: 17 of 17 passed.
- SHA-256 document fingerprint unchanged during the regression.

**Limitation:** The exact original PowerShell output encoding
configuration was not captured.

**Status:** Closed for the verified terminal session.

---

### 10.3 GG-PARSE-001 — Roadmap verification parser

**Symptom:** The initial roadmap verification passed 17 of 19 checks. Phase register extraction and phase status validation failed.

**Cause:** The regular expression scanned the entire document rather than the intended phase register. Cross-line matching allowed unrelated table rows to overwrite valid phase statuses.

**Resolution:** Restrict extraction to the intended Markdown section and use line-bounded patterns with explicit horizontal whitespace and newline exclusions.

**Verified outcome:**

- Isolated parser regression: 9 of 9 passed.
- Full roadmap verification: 19 of 19 passed.
- Roadmap SHA-256 fingerprint unchanged during correction.

**Preventive action:** Use explicit section boundaries, line-safe extraction and regression checks for structural document validation.

**Status:** Closed for the verified roadmap scenario.

---

### 10.4 Additional troubleshooting observations

| Observation | Investigation | Corrective action |
|---|---|---|
| Unexpected column test initially passed | Actual source input inspected | Introduce intended attribute and preflight validation |
| DuckDB result remained active | Query result consumption reviewed | Fully consume aggregate query results |
| Windows temporary path failure | Integration fixture paths inspected | Shorten isolated pipeline names and directories |
| Staged whitespace violations | Source and AST comparison | Remove whitespace without changing executable structure |
| Unexpected terminal artifacts | File inventory and fingerprints | Preserve verified copies outside the repository |

These observations demonstrate troubleshooting approaches.
They are not evidence that every possible recurrence has been prevented.

---

## 11. Experimental database inventory

| Database | Purpose | Bytes |
|---|---|---:|
| greengrid.duckdb | Initial ingestion and evolution | 2,633,728 |
| schema_contract_lab.duckdb | Strict schema enforcement | 2,371,584 |
| discard_row_lab.duckdb | Record-level rejection | 2,371,584 |
| discard_value_lab.duckdb | Field-level rejection | 2,371,584 |
| merge_value_lab.duckdb | Unsafe merge investigation | 2,371,584 |
| data_quality_lab.duckdb | Persistent quarantine | 2,895,872 |
| safe_merge_lab.duckdb | Business-aware merge | 3,682,304 |
| **Total** | | **18,698,240** |

The databases represent independent controlled experiments.
Their installation records must not be combined and interpreted
as unique real-world installations.

Generated database files are excluded from Git.

---

## 12. Engineering decisions and business relevance

| Engineering finding | Adopted decision | Business benefit |
|---|---|---|
| Repeated loads can preserve business counts | Business-key-based merge | Reduced duplicate reporting |
| Additive schema changes retain existing records | Controlled schema evolution | Adaptability to source changes |
| Unexpected structures can be rejected | Risk-based schema contracts | Improved schema governance |
| Discarded rows change analytical populations | Monitor rejection and completeness | More reliable performance reporting |
| Invalid fields can overwrite valid values | Business-aware safe merge | Protection of critical information |
| Structural validation misses business defects | Domain-specific rules | Improved data validity |
| Silent rejection loses investigation evidence | Persistent quarantine | Auditability and remediation |
| Merge hints do not enforce every relationship | Logical integrity checks | Stronger reconciliation |
| Validation mechanisms can themselves fail | Independent regression checks | More reliable quality gates |

These benefits describe the intended business relevance of the
demonstrated engineering controls.

They are not measured commercial outcomes.

---

## 13. Maintainability and technical debt

Static inspection identified several opportunities for improvement.

| Observation | Current state | Proposed action |
|---|---|---|
| Conventional main guards | 10 of 15 scripts | Improve entry-point isolation where appropriate |
| Module docstrings | 2 of 15 scripts | Document purpose and execution assumptions |
| Repeated experimental implementations | Present | Continue extraction into reusable modules |
| Database snapshot dependencies | Present | Provide reproducible fixture generation |
| Replay-safe event identifiers | Not established | Introduce stable source event identities |
| Historical business versions | Not implemented | Introduce explicit history management |
| Fractional numeric persistence | Unverified | Define numeric precision contracts and tests |
| Concurrent update handling | Unverified | Establish writer and transaction policies |
| Logical integrity verifier automation | Partial | Add independent tests and CI integration |
| External API ingestion | Not started | Implement real-source ingestion in Phase 2 |

Historical experimental scripts should not automatically be treated
as production pipeline entry points.

Reusable application logic should progressively reside under
`src/green_grid/`.

---

## 14. Reproduction and safety guidance

Before executing an experiment:

1. Inspect the script and its destination configuration.
2. Identify whether the script performs writes.
3. Confirm the intended database and pipeline state directory.
4. Use an isolated environment where practical.
5. Preserve existing experimental evidence.
6. Reconcile the destination after execution.

The current historical scripts evolved during successive experiments.
Executing them sequentially against an existing database may not
reproduce the original observations.

For repeatable automated validation, prefer the isolated test suite.

From the project root:

```powershell
python -m pytest tests/unit -q
python -m pytest tests/integration -q
```

For validation coverage:

```powershell
python -m pytest -q --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-fail-under=100
```

The logical integrity verifier requires the expected local
experimental database snapshots.

Fresh-clone reproduction remains an outstanding acceptance criterion.

---

## 15. Related engineering documentation

- [Project README](../README.md)
- [System architecture](architecture.md)
- [Requirements and traceability](requirements.md)
- [Data quality and governance](data_quality.md)
- [Testing and quality assurance](testing.md)
- [ADR-0001: Local-first architecture](adr/0001-local-first-architecture.md)
- [ADR-0002: dlt and DuckDB](adr/0002-dlt-and-duckdb.md)
- [ADR-0003: Schema contract strategy](adr/0003-schema-contract-strategy.md)
- [ADR-0004: Persistent quarantine](adr/0004-persistent-quarantine.md)
- [ADR-0005: Safe merge strategy](adr/0005-safe-merge-strategy.md)

---

## 16. Assessment summary

Phase 1 established a controlled local foundation for data ingestion,
schema management, business validation, quarantine, safe merge,
automated testing and logical reconciliation.

The engineering evidence includes:

- 15 experimental Python scripts.
- 6,326 lines of experimental source code.
- 173 passing automated tests.
- 100% statement and branch coverage of the validation package.
- 70 passing logical integrity checks.
- Five documented architecture decisions.
- Seven isolated experimental databases.

The most significant finding was that structurally valid ingestion
can still produce incorrect business outcomes.

This finding informed the adoption of explicit business validation,
persistent quarantine and business-aware merge processing.

The next development phase will extend these controls to real
external data sources, incremental extraction, recovery and
operational monitoring.

The current foundation is a demonstrated learning and engineering
environment, not a production-ready decarbonisation platform.
