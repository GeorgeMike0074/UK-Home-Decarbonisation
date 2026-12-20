
# GreenGrid Energy — Testing and Quality Assurance

## UK Home Decarbonisation and Heat Pump Deployment Intelligence Platform

| Document attribute | Value |
|---|---|
| Version | 1.0 |
| Author | Mike A. Akinremi |
| Evidence date | 19 December 2026 |
| Status | Foundation testing verified |
| Foundation Git commit | `790e52c` |
| Testing framework | pytest |
| Coverage framework | pytest-cov |

---

## 1. Purpose and Scope

This document defines the testing and quality assurance
strategy for the GreenGrid Energy data platform.

The strategy establishes confidence in business validation,
schema management, ingestion, merge processing, quarantine,
financial reconciliation and database integrity.

The current implementation uses controlled synthetic datasets,
Python, dlt and DuckDB.

Testing results demonstrate verified foundation capabilities
rather than production readiness or real-world source accuracy.

---

## 2. Testing Objectives

The testing framework is designed to:

1. Verify individual business validation rules.
2. Detect unexpected changes in processing behaviour.
3. Validate ingestion and destination persistence.
4. Verify schema evolution and contract enforcement.
5. Protect valid destination information during updates.
6. Verify quarantine and audit completeness.
7. Reconcile source and destination records.
8. Maintain technical lineage.
9. Isolate automated tests from persistent databases.
10. Establish repeatable quality gates for future CI/CD.

---

## 3. Testing Architecture

### 3.1 Testing layers

```mermaid
flowchart TD
    A[Environment and project setup tests]
    A --> B[Unit tests]
    B --> C[Integration tests]
    C --> D[Database integrity verification]
    D --> E[Future CI quality gates]

    B --> F[Business validation]
    B --> G[Safe merge decisions]
    B --> H[Quarantine preparation]

    C --> I[dlt ingestion]
    C --> J[DuckDB persistence]
    C --> K[Schema contracts]
    C --> L[Merge operations]

    D --> M[Logical keys]
    D --> N[Relationships and lineage]
    D --> O[Financial reconciliation]
```

The diagram represents complementary verification layers.

The standalone database integrity verification is separate
from the automated pytest test suite.

### 3.2 Test distribution

| Testing layer | Tests |
|---|---:|
| Environment and project setup | 6 |
| Unit tests | 138 |
| Integration tests | 29 |
| Total pytest tests | 173 |
| Separate database integrity checks | 70 |

---

## 4. Testing Environment

### 4.1 Verified software versions

| Technology | Version |
|---|---|
| Python | 3.11.9 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage.py | 7.18.0 |
| pluggy | 1.7.0 |
| dlt | 1.33.0 |
| DuckDB | 2.0.1 |

The verified environment operates on Windows using
a Python virtual environment.

The dependency declarations are not yet a fully pinned
dependency lock file.

### 4.2 Development dependency installation

From the project root:

```powershell
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```powershell
python -m pip check
```

The project requirements install the local package
with its development dependencies.

---

## 5. Test Repository Structure

```text
tests/
├── conftest.py
├── test_environment.py
├── test_project_setup.py
├── unit/
│   ├── test_installation_rules.py
│   ├── test_validation_equivalence.py
│   ├── test_safe_merge.py
│   └── test_quarantine.py
└── integration/
    ├── conftest.py
    ├── test_temporary_database.py
    ├── test_installation_pipeline.py
    ├── test_merge_operations.py
    ├── test_safe_merge_integration.py
    ├── test_quarantine_integration.py
    └── test_schema_contracts.py
```

Reusable validation modules are located under:

`src/green_grid/validation/`

The separate database integrity verification script is:

`notebooks/15_logical_integrity_verification.py`

---

## 6. Environment and Project Setup Testing

Environment tests verify that the development environment
can support the intended engineering workflows.

| Test capability | Purpose |
|---|---|
| Python version | Verify minimum supported Python version |
| dlt import | Verify ingestion framework availability |
| DuckDB calculation | Verify local database execution |
| Installation cost calculation | Verify controlled financial arithmetic |
| Completion rate calculation | Verify controlled percentage arithmetic |
| Package imports | Verify project package configuration |

Total environment and project setup tests: 6.

An intentionally incorrect DuckDB arithmetic assertion
was introduced during test development.

The expected failure was observed before restoring the
correct assertion.

This demonstrated that the test execution mechanism could
detect a known incorrect result.

---

## 7. Unit Testing Strategy

### 7.1 Purpose

Unit tests verify reusable business logic independently
of external APIs, dlt pipelines and persistent databases.

This provides fast feedback and allows validation failures
to be investigated without involving storage infrastructure.

### 7.2 Unit test inventory

| Test file | Tests |
|---|---:|
| test_installation_rules.py | 95 |
| test_validation_equivalence.py | 5 |
| test_safe_merge.py | 25 |
| test_quarantine.py | 13 |
| Total | 138 |

### 7.3 Test design techniques

The unit tests use:

- Positive and negative test cases.
- Boundary-value testing.
- Parameterised inputs.
- Equivalence testing.
- Expected-value assertions.
- Input immutability checks.
- Business reconciliation assertions.
- Regression scenarios.

---

## 8. Installation Business Rule Testing

The installation validation module implements eight
business rules, DQ001 through DQ008.

The corresponding test suite contains 95 test cases.

### 8.1 Tested validation capabilities

| Capability | Representative test scenarios |
|---|---|
| Required identifiers | Valid, missing and empty identifiers |
| Location validation | Valid, empty and missing locations |
| Status validation | Approved and unsupported statuses |
| Numeric validation | Integers, floats, strings and booleans |
| Numeric boundaries | Positive, zero and negative values |
| Non-finite values | NaN and infinity |
| Equipment validation | Approved and unsupported categories |
| Batch uniqueness | Duplicate installation identifiers |
| Error reporting | Individual and multiple rule violations |
| Input preservation | Source records remain unchanged |

### 8.2 Validation coverage

| Metric | Result |
|---|---:|
| Executable statements | 60 |
| Covered statements | 60 |
| Branches | 30 |
| Covered branches | 30 |
| Statement coverage | 100% |
| Branch coverage | 100% |

The business validation rules are documented separately
in the data quality and governance framework.

---

## 9. Refactoring and Equivalence Testing

The original business validation logic was extracted from
an experimental script into a reusable Python module.

Five equivalence tests were introduced to verify that
the refactored implementation retained the expected
business behaviour.

The tests cover:

- Individual record validation equivalence.
- Batch validation equivalence.
- Rule violation summary equivalence.
- Original business outcome expectations.
- Source record immutability.

Refactoring should improve code organisation without
unintentionally changing established business behaviour.

The original experimental implementation remains available
as a learning and behavioural reference.

---

## 10. Safe Merge Unit Testing

### 10.1 Purpose

Safe merge testing verifies that invalid incoming values
cannot silently replace valid destination costs under
the defined update policy.

### 10.2 Tested scenarios

| Scenario | Expected behaviour |
|---|---|
| Valid new installation | Accept insert |
| Valid existing installation | Accept update |
| Existing installation with invalid incoming cost | Preserve previous valid cost where permitted |
| New installation with invalid cost | Reject |
| Unsupported installation status | Reject |
| Multiple incompatible business errors | Reject |
| Invalid previous cost | Reject if revalidation fails |
| Duplicate incoming identifiers | Reject ambiguous records |
| Missing identifier | Reject |
| Empty batch | Return empty processing datasets |
| Input mutation | Original inputs remain unchanged |
| Audit reconciliation | Every incoming occurrence has a decision |

The suite contains 25 test cases.

### 10.3 Financial regression scenario

The controlled safe merge scenario verifies:

- Four baseline installations.
- Six incoming updates.
- Two accepted partial updates.
- One accepted complete update.
- One accepted insert.
- Two rejected updates.
- Five final installation records.
- Final installation costs of GBP 41,200.
- Previous valid costs of GBP 15,700 preserved.

These are synthetic financial data protection results,
not realised commercial savings.

### 10.4 Coverage

| Metric | Result |
|---|---:|
| Executable statements | 48 |
| Covered statements | 48 |
| Branches | 12 |
| Covered branches | 12 |
| Statement coverage | 100% |
| Branch coverage | 100% |

---

## 11. Quarantine Unit Testing

### 11.1 Purpose

Quarantine testing verifies that incoming records and
validation failures remain traceable throughout dataset
preparation.

### 11.2 Tested capabilities

The thirteen unit tests cover:

- Batch metadata creation.
- Source occurrence identity.
- Dataset record counts.
- Accepted installation identifiers.
- Accepted installation cost reconciliation.
- Original payload preservation.
- Duplicate identifier handling.
- Multiple validation errors.
- Batch audit rates.
- Empty batch behaviour.
- Input immutability.
- Automatic batch metadata.
- Fully rejected batches.

### 11.3 Controlled batch expectations

| Metric | Expected result |
|---|---:|
| Source records | 13 |
| Accepted records | 3 |
| Quarantined records | 10 |
| Individual violations | 13 |
| Accepted installation costs | GBP 24,800 |
| Acceptance rate | 23.08% |
| Rejection rate | 76.92% |

### 11.4 Coverage

| Metric | Result |
|---|---:|
| Executable statements | 48 |
| Covered statements | 48 |
| Branches | 10 |
| Covered branches | 10 |
| Statement coverage | 100% |
| Branch coverage | 100% |

---

## 12. Integration Testing Strategy

### 12.1 Purpose

Integration tests verify interactions between application
logic, dlt resources, schema processing and DuckDB
destination persistence.

Unit tests establish isolated business behaviour.

Integration tests establish that the tested components
work together under controlled conditions.

### 12.2 Integration test inventory

| Test file | Tests |
|---|---:|
| test_temporary_database.py | 1 |
| test_installation_pipeline.py | 4 |
| test_merge_operations.py | 5 |
| test_safe_merge_integration.py | 5 |
| test_quarantine_integration.py | 8 |
| test_schema_contracts.py | 6 |
| Total | 29 |

### 12.3 Integration execution architecture

```mermaid
flowchart TD
    A[pytest integration test]
    A --> B[Isolated temporary directory]
    B --> C[Temporary DuckDB database]
    B --> D[Isolated dlt pipeline state]

    A --> E[Controlled source records]
    E --> F[Application validation]
    F --> G[dlt resource]

    D --> G
    G --> C

    C --> H[Read-only destination queries]
    H --> I[Business and technical assertions]
    I --> J[Test result]
```

The diagram describes the general isolation and verification
pattern used by the integration suite.

Not every individual test invokes business validation.

---

## 13. Ingestion and Merge Integration Tests

### 13.1 Installation pipeline tests

Four integration tests verify:

1. Valid installation ingestion.
2. Nested equipment normalisation.
3. dlt metadata lineage.
4. Invalid record exclusion.

### 13.2 Merge operation tests

Five integration tests verify:

1. Repeated-load business idempotency.
2. Existing installation updates.
3. New installation inserts.
4. Mixed insert and update processing.
5. Preservation of unaffected records during partial batches.

Repeated-load business idempotency does not imply that
technical load metadata remains unchanged.

A repeated successful load can produce new load identifiers
while retaining equivalent business records.

---

## 14. Quarantine and Safe Merge Integration Tests

### 14.1 Quarantine integration tests

Eight integration tests verify:

1. Destination table counts.
2. Raw payload preservation.
3. Accepted record persistence.
4. Quarantined record persistence.
5. Rule violation distribution.
6. Logical referential integrity.
7. Batch audit reconciliation.
8. Technical load lineage.

### 14.2 Safe merge integration tests

Five integration tests verify:

1. Preservation of valid costs and statuses.
2. Correct merge decision classification.
3. Persistent merge audit records.
4. Persistent quarantine evidence.
5. Final database reconciliation.

The controlled safe merge integration scenario verifies
a final installation cost total of GBP 41,200.

It also verifies that no current installation has a
missing or invalid cost in the tested final state.

---

## 15. Schema Contract Integration Tests

Six integration tests verify the behaviour of structural
and type-level schema controls.

| Test | Expected behaviour |
|---|---|
| Schema evolution | Add supported equipment columns |
| Column freeze | Reject unexpected columns |
| Data-type freeze | Reject incompatible type variants |
| discard_row | Exclude incompatible records |
| discard_value | Exclude incompatible values |
| discard_value with merge | Characterise unsafe overwrite behaviour |

### 15.1 Characterisation testing

The unsafe merge test intentionally verifies the observed
behaviour of discard-value processing.

It demonstrates that an invalid incoming cost can result
in a previously valid destination cost becoming NULL.

This test records the existing framework behaviour.

It is not an assertion that the behaviour is desirable.

Separate safe merge tests verify the application-level
policy designed to prevent this outcome.

### 15.2 Regression significance

The controlled unsafe merge scenario changed known
installation costs from GBP 15,700 to GBP 8,500.

The known cost total decreased by GBP 7,200.

The safe merge tests establish protection against the
corresponding invalid-update risk under the defined policy.

---

## 16. Test Isolation and Fixtures

### 16.1 Isolation principles

Integration tests use temporary DuckDB databases and
isolated dlt pipeline state.

This prevents tests from depending on or modifying the
seven persistent experimental databases.

### 16.2 Shared fixtures

| Fixture | Responsibility |
|---|---|
| valid_installation | Supply a valid controlled installation |
| batch_metadata | Supply deterministic batch metadata |
| quality_records | Supply controlled valid and invalid records |
| quality_record_factory | Construct installation test records |
| isolated_pipeline | Create temporary dlt and DuckDB resources |
| installation_resource | Provide a reusable installation resource |

Function-scoped integration isolation is retained.

Some tests perform similar setup operations independently
to avoid introducing shared mutable state.

### 16.3 Windows path-length issue

An initial integration fixture used long pipeline names
and deeply nested temporary directory paths.

This caused Windows filesystem path-related failures.

The fixture was simplified to use:

- A short pipeline name.
- A short pipeline state directory.
- A short database filename.
- A separate temporary directory per test.

The corrected fixture supported successful integration
test execution.

### 16.4 Optional temporary directory override

If Windows path-length problems recur:

```powershell
python -m pytest tests/integration -v --basetemp="C:\DataEngineering\ggtest" --tb=short
```

The selected base temporary directory must be dedicated
to disposable pytest output.

pytest can remove existing contents of that directory.

Never point it at a project directory or important data.

---

## 17. Automated Test Execution

### 17.1 Discover tests

```powershell
python -m pytest --collect-only -q
```

The recorded foundation suite contains 173 tests.

The count may increase as future capabilities are added.

### 17.2 Run the complete suite

```powershell
python -m pytest -q --tb=short
```

### 17.3 Run unit tests

```powershell
python -m pytest tests/unit -q
```

### 17.4 Run integration tests

```powershell
python -m pytest tests/integration -q --tb=short
```

### 17.5 Run environment and project setup tests

```powershell
python -m pytest tests/test_environment.py tests/test_project_setup.py -q
```

### 17.6 Run a specific validation test module

```powershell
python -m pytest tests/unit/test_installation_rules.py -v
```

A successful test execution returns process exit code zero.

A non-zero exit code requires investigation.

---

## 18. Code Coverage and Quality Gates

### 18.1 Coverage scope

Coverage is measured for the reusable validation package:

`green_grid.validation`

### 18.2 Verified coverage results

| Module | Statements | Missing | Branches | Partial branches |
|---|---:|---:|---:|---:|
| installation_rules.py | 60 | 0 | 30 | 0 |
| quarantine.py | 48 | 0 | 10 | 0 |
| safe_merge.py | 48 | 0 | 12 | 0 |
| Total | 156 | 0 | 52 | 0 |

Statement coverage: 100%.

Branch coverage: 100%.

### 18.3 Execute the coverage gate

```powershell
python -m pytest -q --tb=short --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-fail-under=100
```

The foundation quality gate requires all tests to pass
and the measured validation coverage threshold to be met.

### 18.4 Generate coverage reports

```powershell
python -m pytest -q --cov=green_grid.validation --cov-branch --cov-report=term-missing --cov-report=html --cov-report=xml
```

Generated coverage outputs include:

- `htmlcov/`
- `coverage.xml`
- `.coverage`

These generated files are excluded from version control.

### 18.5 Coverage interpretation

Complete measured coverage does not guarantee:

- Correctness for every possible input.
- Absence of defects.
- Complete source data accuracy.
- Production-scale performance.
- Full repository coverage.
- Complete concurrency or recovery testing.

The standalone database integrity script is outside the
recorded validation-package coverage scope.

---

## 19. Test Performance Assessment

### 19.1 Recorded execution measurements

| Execution scenario | Tests | Duration |
|---|---:|---:|
| Initial complete coverage run | 173 | 190.97 seconds |
| Complete duration-profiling run | 173 | 154.68 seconds |
| Final foundation coverage gate | 173 | 157.02 seconds |
| Isolated unit suite | 138 | 0.96 seconds |
| Isolated integration suite | 29 | 40.05 seconds |
| Isolated environment and setup suite | 6 | 2.30 seconds |

These measurements were observed during separate local
executions under potentially different conditions.

### 19.2 Duration profiling

```powershell
python -m pytest -q --durations=20
```

Duration profiling identified integration setup and
database operations as important contributors to runtime.

### 19.3 Interpretation

The final foundation coverage run was approximately
17.8% shorter than the initial complete coverage run.

This is an observed timing difference, not proof that
a particular optimisation caused the improvement.

The separately measured suite durations total 43.31 seconds.

That total is not a measured single full-suite execution.

### 19.4 Performance decisions

The current architecture retains function-scoped isolation
rather than sharing mutable integration database state
solely to reduce execution time.

Parallel execution and further optimisation remain
future evaluation opportunities.

---

## 20. Database Integrity Verification

### 20.1 Verification scope

The standalone verification script inspects the seven
existing experimental DuckDB databases.

It uses read-only database connections.

### 20.2 Verification categories

| Category | Checks |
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

### 20.3 Execute verification

```powershell
python notebooks/15_logical_integrity_verification.py
```

The seven expected experimental databases must exist.

This script does not create or initialise databases.

Its fixed reconciliation expectations are specific to
the controlled experimental snapshots.

### 20.4 Relationship to automated tests

The seventy integrity checks are complementary to the
173 pytest tests.

They are not additional pytest test cases and should
not be reported as part of the pytest test count.

---

## 21. Defect Investigation and Regression Management

### 21.1 Semantic verification incident

Engineering incident GG-DQ-001 identified a mismatch
between historical and refactored quarantine status
vocabularies.

The initial integrity verification passed 69 of 70 checks.

Investigation established that ten reported disposition
violations were false positives.

A semantic compatibility mapping corrected the verification
logic without modifying historical records.

The complete regression verification subsequently passed
all seventy checks.

### 21.2 Defect investigation process

```mermaid
flowchart TD
    A[Verification failure]
    A --> B[Reproduce failure]
    B --> C[Inspect actual inputs and outputs]
    C --> D[Identify root cause]
    D --> E{Implementation or verification defect?}

    E -->|Implementation| F[Correct implementation]
    E -->|Verification| G[Correct invalid test assumption]

    F --> H[Targeted verification]
    G --> H

    H --> I[Full relevant regression]
    I --> J[Document evidence and limitations]
```

A failed verification must be investigated before
changing implementation or expected results.

Changing expectations solely to obtain a passing result
is not an acceptable testing practice.

---

## 22. Future Continuous Integration Architecture

### 22.1 Proposed CI workflow

```mermaid
flowchart TD
    A[Push or pull request]
    A --> B[Create isolated Python environment]
    B --> C[Install project dependencies]
    C --> D[Dependency compatibility check]
    D --> E[Unit tests]
    E --> F[Integration tests]
    F --> G[Validation coverage gate]
    G --> H[Documentation and security checks]
    H --> I{All quality gates passed?}

    I -->|Yes| J[Eligible for review and merge]
    I -->|No| K[Block release pending investigation]
```

This workflow represents the proposed future GitHub
Actions architecture.

It is not yet an implemented CI pipeline.

### 22.2 Proposed release gates

| Quality gate | Proposed requirement |
|---|---|
| Dependency compatibility | No broken requirements |
| Unit tests | All tests pass |
| Integration tests | All tests pass |
| Validation coverage | Maintain established coverage threshold |
| Documentation links | No missing required local references |
| Credential checks | No exposed credentials |
| Repository whitespace | No prohibited whitespace violations |

The snapshot-specific database integrity script requires
a separate reproducible database preparation strategy
before inclusion in CI.

---

## 23. Known Testing Limitations

The current testing framework does not yet establish:

- Real public API integration correctness.
- API retry and rate-limit behaviour.
- Source cursor-based incremental ingestion.
- Full historical replay correctness.
- Production-scale throughput.
- Concurrent writer safety.
- Out-of-order event handling.
- Comprehensive failure recovery.
- End-to-end Bronze, Silver and Gold reconciliation.
- dbt model correctness.
- Orchestration reliability.
- Cloud infrastructure correctness.
- Complete repository code coverage.

The project dependencies are not fully locked.

Fresh-clone end-to-end reconstruction of all seven
experimental databases remains unverified.

These limitations will be addressed incrementally as
the corresponding platform capabilities are implemented.

---

## 24. Testing Evidence Summary

| Evidence | Verified result |
|---|---|
| Environment and setup tests | 6 |
| Unit tests | 138 |
| Integration tests | 29 |
| Total automated tests | 173 passed |
| Validation statements | 156 |
| Validation branches | 52 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Separate logical integrity checks | 70 of 70 passed |
| Final foundation regression duration | 157.02 seconds |
| Semantic incident GG-DQ-001 | Resolved |
| Safe merge financial reconciliation | GBP 41,200 |
| Previous valid costs preserved | GBP 15,700 |

These results describe the recorded foundation
verification evidence.

They must be updated when the test suite, validation
logic or experimental datasets change.

---

## 25. Related Documentation

- [Project README](../README.md)
- [System Architecture](architecture.md)
- [Data Quality and Governance](data_quality.md)
- [Business and Technical Requirements](requirements.md)

---

## 26. Conclusion

The GreenGrid Energy testing framework establishes
a systematic approach to verifying data engineering
behaviour before increasing platform complexity.

Unit tests protect reusable business logic.

Integration tests verify interactions between processing
components and destination storage.

Read-only database integrity checks verify the logical
properties of existing experimental snapshots.

Coverage measurement provides additional evidence of
the exercised validation code.

Together, these capabilities establish a foundation for
future automated release gates, real source integration,
historical modelling and cloud migration.

The guiding principle is to verify correctness through
repeatable evidence rather than assume that successful
pipeline execution guarantees reliable business data.
