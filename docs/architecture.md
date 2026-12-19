# Architecture — local-first MVP

```mermaid
flowchart TD
    EPC[ EPC Open Data API ] --> DLT[dlt REST resources]
    CI[ Carbon Intensity API ] --> DLT
    WX[ Open-Meteo API ] --> DLT
    SYN[ Synthetic installation source ] --> DLT
    DLT --> BR[Bronze: source-aligned raw extracts]
    DLT --> DUCK[(DuckDB: normalized landing tables)]
    BR --> PARQ[Parquet snapshots / history]
    DUCK --> SIL[Silver: cleaned and conformed tables]
    PARQ --> SIL
    SIL --> GOLD[Gold: business marts]
    GOLD --> BI[Power BI / SQL analysis]
    DLT -. state, schema, load metadata .-> META[(dlt internal metadata)]
    CI2[Run logging, tests, freshness checks] --- DLT
```

## Layer responsibilities
- **Sources:** public APIs plus a locally generated synthetic operational source.
- **Ingestion:** dlt resources and RESTClient; authentication, pagination, retries and extraction logic are source-specific.
- **Bronze:** retain source-aligned extracts and ingestion metadata. Avoid destructive cleaning here.
- **Landing / normalization:** dlt manages schema inference, nested JSON normalization and loading into DuckDB.
- **Silver:** standardize types, timestamps, identifiers, postcode formatting and status values; run quality checks.
- **Gold:** dimensional/aggregated models for operations and sustainability reporting.
- **Metadata/observability:** dlt pipeline state, load history and trace plus application logs and tests.

## Initial local components
- Python 3.11 virtual environment
- dlt with DuckDB destination
- DuckDB database file (local, ignored by Git)
- Parquet files for durable file-based extracts in later milestones
- pytest for automated checks

## Design decisions
1. Start local-first to reduce cost and isolate engineering fundamentals from cloud configuration.
2. Use dlt resources and pipeline state as taught in the supplied notebook; do not hand-roll state management unless a source requires it.
3. Do not assume every API supports a reliable `updated_at` cursor. Confirm source semantics before implementing incremental loading.
4. Keep time-series observations append-oriented; use merge for mutable entities with stable natural/source keys.
5. SCD2 applies to business entities whose attribute history matters, not automatically to every table.
6. Keep public EPC address-level data access controlled; initial analytics should aggregate geographically where possible.
7. Cloud storage, Iceberg, Athena/Glue and orchestration are later extensions, not Phase 1 dependencies.
