
# ADR-0001: Adopt a Local-First Data Engineering Architecture

| Attribute | Value |
|---|---|
| Decision identifier | ADR-0001 |
| Status | Accepted |
| Date documented | 19 December 2026 |
| Decision owner | Mike A. Akinremi |
| Project | GreenGrid Energy |
| Foundation Git commit | `790e52c` |

---

## 1. Context

The GreenGrid Energy platform is designed to support
UK home decarbonisation and heat pump deployment
intelligence.

The target architecture will integrate public data
sources and synthetic installation management data
through ingestion, validation, historical modelling,
analytical transformation and reporting.

Future deployment may involve Azure or AWS infrastructure.

At the beginning of development, the project required
a reliable foundation for:

- Data ingestion.
- Schema management.
- Business validation.
- Merge processing.
- Persistent quarantine.
- Financial integrity.
- Metadata and lineage.
- Automated testing.
- Reconciliation.

Introducing cloud infrastructure before establishing
these capabilities would increase the number of
variables involved in debugging and verification.

The project is also a portfolio and professional
development initiative maintained by an individual
developer.

Infrastructure cost, development complexity and
reproducibility are therefore important considerations.

This ADR retrospectively documents the foundational
architecture decision and the evidence collected
during its implementation.

---

## 2. Decision Drivers

The architecture decision was influenced by:

1. Low initial infrastructure expenditure.
2. Rapid development and debugging feedback.
3. Repeatable controlled experiments.
4. Independent automated test environments.
5. Separation of business logic from infrastructure.
6. Protection of persistent experimental datasets.
7. Progressive development of engineering capabilities.
8. Future portability to cloud infrastructure.
9. Transparent engineering evidence.
10. Manageable operational complexity.

The project prioritises verified business behaviour
before distributed infrastructure complexity.

---

## 3. Alternatives Considered

### 3.1 Option A: Cloud-First Architecture

Provision cloud infrastructure before implementing
the core data engineering capabilities.

Potential infrastructure could include managed storage,
cloud compute, identity management, monitoring and
orchestration services.

Advantages:

- Early exposure to cloud infrastructure.
- Access to managed services.
- Potential scalability.
- Early infrastructure integration testing.

Disadvantages:

- Additional infrastructure configuration.
- Potential recurring cloud expenditure.
- Greater debugging complexity.
- Dependence on network connectivity.
- Additional credential and identity management.
- Infrastructure failures may obscure application defects.

This option was not selected for foundation development.

### 3.2 Option B: Local-First Architecture

Implement and verify foundational data engineering
capabilities using a local Python environment,
dlt and DuckDB.

Advantages:

- Low initial infrastructure expenditure.
- Direct access to local files and databases.
- Straightforward debugging.
- Isolated automated integration tests.
- Rapid controlled experimentation.
- Reduced initial external service dependencies.

Disadvantages:

- Limited infrastructure scalability.
- No immediate managed cloud service experience.
- Limited distributed processing realism.
- Local hardware and operating system constraints.
- Additional migration work will be required.

This option was selected.

### 3.3 Option C: Hybrid Architecture

Maintain local application development while introducing
selected cloud storage or compute services.

Advantages:

- Progressive cloud integration.
- Earlier infrastructure compatibility testing.
- Potential balance between local development and
  cloud service exposure.

Disadvantages:

- Additional configuration during foundation development.
- More complex environment management.
- Partial dependency on external infrastructure.
- Additional credential and network considerations.

This option remains a potential intermediate stage
during future cloud migration.

---

## 4. Decision

Adopt a local-first data engineering architecture
for foundation development.

The selected foundation uses:

- Python 3.11.
- dlt for ingestion and schema processing.
- DuckDB for local analytical persistence.
- pytest for automated testing.
- pytest-cov for coverage measurement.
- Git for source control.
- Isolated temporary databases for integration testing.

Reusable business validation logic should remain
independent of cloud infrastructure wherever practical.

Cloud infrastructure will be introduced progressively
after the relevant local engineering capabilities
have been verified.

This decision does not prohibit future cloud-native
services or distributed processing technologies.

---

## 5. Architecture Implications

### 5.1 Current foundation

```mermaid
flowchart LR
    A[Synthetic source records]
    A --> B[Python validation]
    B --> C[dlt ingestion]
    C --> D[(Local DuckDB)]
    D --> E[SQL verification]
    D --> F[Metadata and lineage]

    G[pytest] -.-> B
    G -.-> C
    G -.-> D
```

The diagram represents capabilities demonstrated
across independent foundation experiments.

It does not represent a single fully integrated
production pipeline.

### 5.2 Future architecture evolution

```mermaid
flowchart TD
    A[Local foundation]
    A --> B[Real public API integration]
    B --> C[Historical and analytical modelling]
    C --> D[Orchestration and deployment preparation]
    D --> E[Cloud migration assessment]
    E --> F[Selected Azure or AWS services]
    F --> G[Cloud integration verification]
```

The future architecture is illustrative.

Cloud services have not yet been provisioned.

---

## 6. Positive Consequences

The local-first architecture has supported:

- Controlled synthetic ingestion experiments.
- Schema evolution and contract verification.
- Reusable business validation modules.
- Persistent quarantine processing.
- Safe merge financial integrity experiments.
- Independent integration test databases.
- Read-only database integrity verification.
- Local Git repository development.

The architecture allows business behaviour to be
investigated without requiring managed cloud
infrastructure for every experiment.

---

## 7. Negative Consequences

The selected architecture introduces limitations.

### 7.1 Infrastructure limitations

Local execution does not establish:

- Distributed processing performance.
- Cloud network reliability.
- Managed identity correctness.
- Cloud storage access policies.
- Infrastructure availability.
- Production disaster recovery.

### 7.2 Migration requirements

Future migration may require:

- Cloud-compatible storage formats.
- Environment-specific configuration.
- Credential management changes.
- Destination compatibility testing.
- Infrastructure provisioning.
- Cloud monitoring and alerting.
- Performance and cost assessment.

### 7.3 Local environment constraints

Windows filesystem path-length limitations were
encountered during integration test development.

Shorter pipeline names and temporary directory paths
were introduced to address the observed issue.

The project dependencies are not yet fully locked.

Fresh-clone reconstruction of all experimental
databases remains unverified.

---

## 8. Risk Mitigation

| Risk | Mitigation | Status |
|---|---|---|
| Infrastructure coupling | Separate reusable business validation logic | Demonstrated |
| Persistent database contamination | Isolated integration test databases | Demonstrated |
| Invalid financial updates | Safe merge policy and regression tests | Demonstrated |
| Silent record rejection | Persistent quarantine and reconciliation | Demonstrated |
| Local filesystem constraints | Short temporary paths and pipeline names | Demonstrated |
| Credential exposure | Ignore rules and repository security checks | Partially demonstrated |
| Dependency version drift | Introduce dependency locking | Planned |
| Cloud compatibility gaps | Cloud-specific integration testing | Planned |
| Production recovery gaps | Recovery and failure injection testing | Planned |

The current repository security checks do not replace
manual credential review before public publication.

---

## 9. Engineering Evidence

The following evidence was collected during
foundation development.

| Evidence | Verified result |
|---|---|
| Persistent experimental databases | 7 |
| Business and monitoring tables | 14 |
| dlt metadata tables | 21 |
| Automated tests | 173 passed |
| Unit tests | 138 |
| Integration tests | 29 |
| Environment and setup tests | 6 |
| Validation statements | 156 |
| Validation branches | 52 |
| Validation statement coverage | 100% |
| Validation branch coverage | 100% |
| Logical database integrity checks | 70 of 70 passed |
| Previous valid synthetic costs preserved | GBP 15,700 |
| Final synthetic safe merge cost | GBP 41,200 |

The evidence establishes verified local foundation
capabilities.

It does not establish production scalability,
cloud readiness or real-world source accuracy.

The recorded coverage applies specifically to
the reusable validation package.

---

## 10. Review Triggers

This decision should be reviewed when:

1. Local hardware becomes a material processing constraint.
2. Data volumes exceed practical local storage capacity.
3. Concurrent ingestion or distributed processing is required.
4. Remote access becomes a business requirement.
5. Managed infrastructure provides a clear operational benefit.
6. Source ingestion requires cloud-hosted connectivity.
7. Cloud-specific security or compliance controls are required.
8. Local development no longer represents the intended
   deployment architecture adequately.

Cloud migration should be supported by explicit
requirements, compatibility testing, security
assessment and cost evaluation.

A subsequent ADR should document any significant
change to the deployment architecture.

---

## 11. Related Documentation

- [Project README](../../README.md)
- [System Architecture](../architecture.md)
- [Data Quality and Governance](../data_quality.md)
- [Testing and Quality Assurance](../testing.md)
- [Business and Technical Requirements](../requirements.md)

---

## 12. Decision Summary

The local-first architecture was selected to reduce
initial infrastructure complexity while establishing
reliable data engineering behaviour.

The foundation experiments demonstrate ingestion,
validation, schema management, exception handling,
financial integrity and automated verification.

The selected approach intentionally defers managed
cloud infrastructure until the relevant application
capabilities and deployment requirements are understood.

The guiding principle is:

Establish reliable data engineering behaviour before
introducing distributed infrastructure complexity.
