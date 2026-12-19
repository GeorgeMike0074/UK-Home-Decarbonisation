# Project requirements — version 0.1

## 1. Business context
GreenGrid Energy is a fictional installer/energy-services provider. It needs a consolidated view of public property-energy context, local weather and grid carbon intensity, plus its own installation delivery activity. The platform is a portfolio simulation, not a representation of a real company's systems or customer records.

## 2. Users and decisions
- Operations manager: monitor job pipeline, completion, cancellations and delays.
- Regional planning analyst: compare property-energy context and installation activity by area.
- Sustainability analyst: explore grid carbon intensity and estimate emissions impacts under explicit assumptions.
- Data engineer: monitor ingestion freshness, failures, schema changes, duplicates and data quality.

## 3. Functional requirements
FR-01 Ingest EPC records from the authorised EPC Open Data API for a bounded England-and-Wales pilot.
FR-02 Ingest regional/national carbon-intensity observations and forecasts from the Carbon Intensity API.
FR-03 Ingest historical and forecast weather observations for selected pilot locations from Open-Meteo.
FR-04 Generate a synthetic installation source containing properties, installers, jobs, status changes and timestamps; mark all synthetic records explicitly.
FR-05 Persist source-aligned raw data and load normalized tables into local DuckDB using dlt.
FR-06 Support repeatable runs and demonstrate incremental extraction where a trustworthy source cursor exists.
FR-07 Use append for time-series observations/events and merge for mutable entities with stable keys.
FR-08 Record pipeline run metadata, load outcomes and source freshness.
FR-09 Validate required fields, key uniqueness, accepted status values, timestamp validity and referential integrity.
FR-10 Preserve historical changes for selected entities using SCD Type 2 where appropriate.
FR-11 Publish curated analytical tables for installation operations and regional energy context.

## 4. Non-functional requirements
- Reproducible local setup on Windows with Python 3.11.
- Secrets stored outside source control in environment variables / dlt secret providers.
- Modular source code, type hints where useful, structured logging and automated tests.
- Idempotent/recoverable ingestion where the source API permits it.
- Respect API terms, rate limits and access requirements.
- Document lineage, assumptions, limitations and synthetic data generation.
- No personal customer data; synthetic operational records only.

## 5. Initial source inventory
| Source | Intended fields | Access / constraints |
|---|---|---|
| EPC Open Data | certificate ID, address/postcode fields where permitted, property type, current/potential rating, assessment and lodgement dates, floor area, heating descriptors | Registration/API credentials may be required; confirm current API access and permitted use before ingestion. Start with a small query and avoid collecting unnecessary address-level data. |
| Carbon Intensity API | region, forecast/actual intensity, from/to timestamps, generation mix where available | Public API; inspect endpoint response and update cadence before defining cursor. |
| Open-Meteo | location, timestamp, temperature, precipitation, wind and selected forecast variables | Public API; historical availability and usage terms depend on endpoint/product. |
| Synthetic operations API | property key, job key, installer key, created/updated timestamps, status, planned/completed dates, equipment category, cost band | Generated locally; clearly synthetic and not real customer or company data. |

## 6. Initial analytical questions
- How do EPC rating distributions vary by local authority or region?
- How many synthetic jobs are created, scheduled, completed, delayed or cancelled over time?
- What are median time-to-completion and completion rates by installer and region?
- How do weather conditions coincide with installation delays? (Association, not causal attribution.)
- How does grid carbon intensity vary by time and region?
- Under stated assumptions, what is the estimated operational emissions difference for a hypothetical installation cohort?

## 7. Explicit exclusions for the MVP
- No claim that EPC data alone establishes heat-pump suitability.
- No live installer dispatch, customer-facing application or real personal data.
- No causal claims about weather and delays.
- No measured carbon-savings claims without metered baseline and post-installation data.
- No cloud deployment until the local pipeline is reliable and tested.

## 8. MVP acceptance criteria
1. A fresh clone can be set up from the README on Windows.
2. A first dlt run loads at least one real public source into DuckDB.
3. A repeat run does not create unintended duplicates for the chosen resource.
4. A failed request is logged and can be retried safely.
5. Source schema and key assumptions are documented.
6. Automated tests cover parsing/validation and synthetic source generation.
7. The README shows how to inspect the resulting DuckDB tables.
