
# ADR-0002: Select dlt and DuckDB for Foundation Data Engineering

| Attribute | Value |
|---|---|
| Decision identifier | ADR-0002 |
| Status | Accepted |
| Date documented | 19 December 2026 |
| Decision owner | Mike A. Akinremi |
| Project | GreenGrid Energy |
| Foundation Git commit | `790e52c` |
| Related decision | ADR-0001 |

---

## 1. Context

The GreenGrid Energy platform requires an ingestion
framework and analytical persistence technology capable
of supporting progressive data engineering development.

The initial architecture must support:

- Synthetic installation ingestion.
- Future REST API integration.
- Nested data normalisation.
- Schema inference and evolution.
- Structural validation controls.
- Merge and append loading.
- Pipeline metadata and lineage.
- Business validation.
- Persistent quarantine.
- Financial reconciliation.
- Automated integration testing.

ADR-0001 established a local-first development approach.

Technology selection must therefore support reliable
local execution while retaining opportunities for
future cloud migration.

This ADR retrospectively documents the technology
selection and the engineering evidence collected
during foundation development.

---

## 2. Decision Drivers

The technology selection was influenced by:

1. Compatibility with Python application development.
2. Low initial infrastructure requirements.
3. Support for structured and nested source records.
4. Schema management capabilities.
5. Configurable loading strategies.
6. Pipeline metadata and state management.
7. Analytical SQL support.
8. Automated test isolation.
9. Transparent debugging and verification.
10. Future destination portability.
11. Maintainable business logic.
12. Progressive cloud integration opportunities.

Technology selection prioritises the current workload
and verified engineering requirements.

It does not assume that one technology is suitable
for every future workload.

---

## 3. Ingestion Framework Alternatives

### 3.1 Option A: dlt

dlt provides a Python-oriented ingestion framework
with schema management, normalisation, pipeline state
and destination loading capabilities.

Advantages:

- Direct integration with Python application logic.
- Configurable resources and data loading strategies.
- Nested data normalisation.
- Schema inference and evolution.
- Schema contract support.
- Pipeline metadata and state.
- Multiple supported destinations.
- Relatively lightweight local execution.

Disadvantages:

- Framework-specific concepts require learning.
- Destination behaviour requires verification.
- Business semantics require additional application logic.
- Pipeline state introduces operational considerations.
- Complex production recovery requires further design.

This option was selected.

### 3.2 Option B: Custom Python Ingestion

Implement extraction, normalisation, schema management,
state tracking and loading using custom Python code.

Advantages:

- Maximum implementation control.
- Minimal ingestion framework abstraction.
- Flexible handling of specialised source requirements.

Disadvantages:

- Greater custom implementation responsibility.
- Additional state management development.
- Additional schema evolution development.
- Additional load recovery development.
- Increased maintenance and testing requirements.

Custom Python remains appropriate for business logic
and source-specific processing.

It was not selected as the sole ingestion framework.

### 3.3 Option C: Airbyte

Airbyte provides a connector-oriented data integration
platform.

Advantages:

- Broad connector ecosystem.
- Centralised integration management opportunities.
- Existing source and destination integrations.

Disadvantages:

- Deployment requirements depend on the selected model.
- Custom processing may require connector development
  or additional transformation components.
- Self-hosted operation may introduce infrastructure
  responsibilities beyond the foundation requirements.

Airbyte was not selected for the current foundation.

It remains a potential future integration alternative.

### 3.4 Option D: Meltano

Meltano provides a code-oriented integration approach
associated with the Singer ecosystem.

Advantages:

- Configuration-driven integration workflows.
- Singer-compatible connector ecosystem.
- Opportunities for modular integration development.

Disadvantages:

- Additional connector and configuration concepts.
- Schema and loading behaviour depend on the selected
  components.
- The current project would require evaluation of
  connector compatibility and business logic integration.

Meltano was not selected for foundation development.

---

## 4. Analytical Database Alternatives

### 4.1 Option A: DuckDB

DuckDB provides embedded analytical database capabilities
with SQL support and local file persistence.

Advantages:

- No separate database server required.
- Analytical query execution.
- Python integration.
- Local database persistence.
- Straightforward temporary database creation.
- Support for analytical file formats.
- Low initial infrastructure requirements.

Disadvantages:

- Limited suitability for high-concurrency operational
  application workloads.
- Multi-process writing requires architectural care.
- Local hardware constrains practical processing scale.
- Enterprise access management requires additional design.

This option was selected.

### 4.2 Option B: PostgreSQL

PostgreSQL provides general-purpose relational database
capabilities through a server-based architecture.

Advantages:

- Mature relational database capabilities.
- Transactional application support.
- Concurrent client access.
- Physical integrity constraint support.
- Established operational database ecosystem.

Disadvantages:

- Requires database server configuration.
- Integration test isolation requires additional setup.
- Introduces service administration responsibilities.
- The current project does not require a shared
  operational database server.

PostgreSQL remains a potential future operational
storage technology.

### 4.3 Option C: SQLite

SQLite provides lightweight embedded relational storage.

Advantages:

- No separate database server required.
- Simple local deployment.
- Low infrastructure requirements.
- Convenient temporary database creation.

Disadvantages:

- Primarily designed for embedded relational workloads.
- Less aligned with the project's analytical processing
  requirements than a dedicated analytical engine.
- Concurrent writing limitations require consideration.

SQLite was not selected as the analytical destination.

### 4.4 Option D: Cloud Data Warehouse

A managed cloud analytical service could provide
shared analytical processing and storage capabilities.

Advantages:

- Managed infrastructure opportunities.
- Potential scalability.
- Shared analytical access.
- Cloud security and monitoring integration.

Disadvantages:

- Potential recurring service expenditure.
- Additional network and credential requirements.
- Environment-specific deployment configuration.
- Greater initial infrastructure complexity.

Cloud analytical services remain future candidates.

No specific cloud warehouse has been selected or deployed.

---

## 5. Decision

Select dlt as the foundation ingestion framework.

Select DuckDB as the foundation analytical destination.

The verified development environment uses:

| Technology | Verified version |
|---|---|
| Python | 3.11.9 |
| dlt | 1.33.0 |
| DuckDB | 2.0.1 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |

Reusable business validation remains implemented
in Python application modules.

dlt provides ingestion and loading capabilities.

DuckDB provides local analytical persistence and SQL
verification capabilities.

The selection is appropriate for the current
local-first analytical workload.

It does not establish permanent technology choices
for every future platform component.

---

## 6. Architecture Implications

### 6.1 Technology responsibilities

```mermaid
flowchart TD
    A[Source records]
    A --> B[Python application logic]

    B --> C[Business validation]
    C --> D[Accepted records]
    C --> E[Quarantine evidence]

    D --> F[dlt resources]
    E --> F

    F --> G[Normalisation and schema processing]
    G --> H[Destination loading]

    H --> I[(DuckDB)]
    I --> J[SQL analytical verification]
    I --> K[Metadata and lineage verification]

    L[pytest] -.-> B
    L -.-> F
    L -.-> I
```

This diagram represents complementary capabilities
demonstrated across independent foundation experiments.

It does not represent a single deployed production
pipeline.

### 6.2 Responsibility boundaries

| Component | Responsibility |
|---|---|
| Python | Business rules and application decisions |
| dlt | Resource ingestion and destination loading |
| DuckDB | Analytical persistence and querying |
| pytest | Automated behavioural verification |
| Git | Source control |
| Future dbt models | Analytical transformations |
| Future orchestration | Scheduling and workflow management |

Business validation must not be delegated entirely
to ingestion framework schema controls.

Analytical storage must not be assumed to provide
every required business integrity constraint.

### 6.3 Future destination portability

```mermaid
flowchart TD
    A[Reusable Python business logic]
    A --> B[dlt ingestion resources]

    B --> C[Current DuckDB destination]
    B --> D[Future destination evaluation]

    D --> E[Storage compatibility]
    D --> F[Data type compatibility]
    D --> G[Merge behaviour verification]
    D --> H[Security and identity]
    D --> I[Performance and cost assessment]

    E --> J[Selected future architecture]
    F --> J
    G --> J
    H --> J
    I --> J
```

Destination portability is a design objective.

Changing a destination configuration does not
automatically establish equivalent behaviour across
database technologies.

---

## 7. Positive Consequences

The selected technologies have supported:

- Controlled synthetic installation ingestion.
- Nested equipment normalisation.
- Schema evolution from eight to twelve columns.
- Schema contract experimentation.
- Merge-based installation updates.
- Business-level repeated-load idempotency.
- Persistent quarantine datasets.
- Financial value preservation.
- Pipeline metadata inspection.
- SQL-based reconciliation.
- Isolated integration testing.

The embedded analytical destination avoids requiring
a separate database server during foundation development.

The Python-oriented ingestion framework supports
integration with reusable business validation modules.

---

## 8. Negative Consequences

### 8.1 Framework dependency

The ingestion implementation depends on dlt behaviour
and framework-specific resource definitions.

Future framework changes may affect:

- Schema inference.
- Normalisation.
- Merge semantics.
- Contract enforcement.
- Pipeline state.
- Destination loading.

Regression testing is required when dependencies change.

### 8.2 Analytical destination limitations

DuckDB is selected for local analytical workloads.

The current implementation does not establish:

- High-concurrency operational application support.
- Distributed processing performance.
- Multi-writer coordination.
- Enterprise identity and access management.
- Managed service availability.
- Production disaster recovery.

### 8.3 Business integrity limitations

Physical database discovery identified 150 NOT NULL
constraints across seven experimental databases.

No physical PRIMARY KEY, UNIQUE, FOREIGN KEY or CHECK
constraints were observed.

dlt primary-key merge hints must not be interpreted
as physical database primary-key constraints.

Business integrity therefore requires explicit
application validation and logical verification.

### 8.4 Numeric representation

The business validation module accepts supported
integer and finite floating-point values.

The observed installation cost and equipment capacity
columns use BIGINT.

Fractional value preservation and explicit financial
precision require further verification.

### 8.5 Dependency reproducibility

The verified package versions describe the recorded
development environment.

The project dependencies are not yet fully locked.

Fresh-clone end-to-end reconstruction of all seven
experimental databases remains unverified.

---

## 9. Risk Mitigation

| Risk | Mitigation | Status |
|---|---|---|
| Unexpected source columns | Schema contract enforcement | Demonstrated |
| Incompatible source types | Data-type contracts | Demonstrated |
| Invalid business values | Reusable validation rules | Demonstrated |
| Silent record exclusion | Persistent quarantine | Demonstrated |
| Unsafe financial updates | Safe merge and revalidation | Demonstrated |
| Logical relationship failures | Read-only integrity verification | Demonstrated |
| Persistent database contamination | Isolated integration databases | Demonstrated |
| Dependency behaviour changes | Regression tests | Demonstrated |
| Dependency version drift | Fully pinned dependency locking | Planned |
| Fractional value loss | Explicit precision and scale testing | Planned |
| Concurrent writer conflicts | Concurrency architecture assessment | Planned |
| Destination incompatibility | Cross-destination integration tests | Planned |
| Operational recovery gaps | Failure injection and recovery testing | Planned |

Schema contracts and automated tests reduce specific
risks under the tested conditions.

They do not eliminate every possible ingestion or
database integrity failure.

---

## 10. Engineering Evidence

### 10.1 Ingestion and storage evidence

| Evidence | Verified result |
|---|---|
| Experimental DuckDB databases | 7 |
| Business and monitoring tables | 14 |
| dlt metadata tables | 21 |
| Total discovered tables | 35 |
| Total discovered column definitions | 275 |
| Physical NOT NULL constraints | 150 |
| Original installation schema columns | 8 |
| Evolved installation schema columns | 12 |
| Schema contract strategies evaluated | 4 |

The databases represent independent experimental
snapshots rather than a single integrated data warehouse.

### 10.2 Business integrity evidence

| Evidence | Verified result |
|---|---|
| Business validation rules | 8 |
| Quarantine source records | 13 |
| Accepted quarantine batch records | 3 |
| Rejected quarantine batch records | 10 |
| Individual validation violations | 13 |
| Previous valid synthetic costs preserved | GBP 15,700 |
| Final safe merge cost | GBP 41,200 |
| Financial reconciliation difference | GBP 0 |

The financial figures are controlled synthetic values.

They do not represent commercial savings.

### 10.3 Automated verification evidence

| Evidence | Verified result |
|---|---|
| Automated tests | 173 passed |
| Unit tests | 138 |
| Integration tests | 29 |
| Environment and setup tests | 6 |
| Validation statements | 156 |
| Validation branches | 52 |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical database integrity checks | 70 of 70 passed |

Coverage applies specifically to the reusable
validation package.

The logical integrity checks are separate from
the pytest test suite.

---

## 11. Review Triggers

This decision should be reconsidered when:

1. Required source connectors are unsuitable for
   the selected ingestion framework.
2. Data volumes exceed practical local processing capacity.
3. Concurrent writing becomes a material requirement.
4. Distributed ingestion or transformation is required.
5. A shared operational database becomes necessary.
6. Destination-specific limitations affect business integrity.
7. Managed infrastructure provides clear operational benefits.
8. Cloud security requirements cannot be met by the
   existing architecture.
9. Dependency maintenance becomes disproportionate.
10. Recovery and availability requirements exceed
    the capabilities of the selected approach.

Future technology decisions should be supported by:

- Representative workload measurements.
- Compatibility testing.
- Security assessment.
- Cost evaluation.
- Operational requirements.
- Migration and recovery planning.

No comparative performance benchmark has yet been
conducted across the alternatives described in this ADR.

---

## 12. Related Documentation

- [Project README](../../README.md)
- [System Architecture](../architecture.md)
- [Data Quality and Governance](../data_quality.md)
- [Testing and Quality Assurance](../testing.md)
- [Business and Technical Requirements](../requirements.md)
- [ADR-0001: Local-First Architecture](0001-local-first-architecture.md)

---

## 13. Decision Summary

dlt and DuckDB were selected to establish a lightweight,
Python-oriented local data engineering foundation.

The selected technologies have demonstrated ingestion,
normalisation, schema management, merge processing,
analytical persistence and automated verification.

Business integrity remains the responsibility of
explicit application policies and verification controls.

Future cloud migration and alternative technology
selection will be driven by measured requirements
rather than assumptions of automatic portability.

The guiding principle is to select technologies that
solve the current engineering problem while preserving
options for future architectural evolution.
