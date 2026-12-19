# UK Home Decarbonisation & Heat Pump Deployment Intelligence Platform

A local-first, portfolio-grade data engineering project for a fictional UK energy-services company, GreenGrid Energy.

## Business objective
Integrate public property-energy, electricity-carbon-intensity and weather data with clearly labelled synthetic installation-operations data. Produce trusted datasets that help operations teams understand property energy performance, installation delivery and estimated environmental impact.

## Initial scope
- Geography: England and Wales for the EPC pilot; Great Britain for electricity carbon intensity; weather observations/forecasts for selected pilot locations.
- Sources: Energy Performance of Buildings (EPC) Open Data, National Grid ESO Carbon Intensity API, Open-Meteo, and a synthetic installation-management source.
- Runtime: local Windows development environment.
- Initial destination: DuckDB. Raw extracts will later be retained as Parquet; cloud deployment is explicitly out of scope for the first milestone.
- Ingestion approach: Python + dlt REST API client/resources, following the supplied dlt notebook's resource, normalization, state, write-disposition and incremental-loading patterns.

## Planned architecture
See [docs/architecture.md](docs/architecture.md).

## Project requirements
See [docs/requirements.md](docs/requirements.md).

## Setup (Windows PowerShell)
1. Install Python 3.11 (64-bit) and Git.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and add credentials only when a source requires them. Never commit `.env`.
5. Verify the environment:

   ```powershell
   python --version
   python -c "import dlt, duckdb, green_grid; print('dlt', dlt.__version__); print('duckdb', duckdb.__version__)"
   pytest
   ```

6. Initialise a dlt REST API + DuckDB example in a temporary folder or review its generated files before merging them into this repository:

   ```powershell
   dlt init rest_api duckdb
   ```

## Data and modelling principles
- Preserve source payloads in the Bronze layer; do not silently overwrite raw history.
- Use stable source identifiers and explicit primary keys where available.
- Use incremental cursors only when the source provides a reliable update timestamp or sequence.
- Use merge for mutable entity snapshots and append for immutable observations/events.
- Use SCD Type 2 only where business history is required and source changes can be identified reliably.
- Label synthetic installation records as synthetic in the data and documentation.
- Do not interpret EPC ratings as proof of heat-pump suitability. Suitability requires additional property and technical assessment.
- Treat estimated carbon savings as modelled estimates with documented assumptions, not measured outcomes.

## Milestones
1. Phase 1: requirements, architecture and local environment.
2. Phase 2: source reconnaissance and first dlt ingestion pipeline.
3. Phase 3: normalization, data contracts and data quality.
4. Phase 4: incremental loading, merge, state and SCD2.
5. Phase 5: Parquet data lake and analytical models.
6. Phase 6: orchestration, automated tests and monitoring.
7. Phase 7: business metrics and Power BI dashboard.
