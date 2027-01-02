# Premier League Data Pipeline

An end-to-end batch data engineering project that extracts English Premier League match data, transforms it using Python, and loads it into a PostgreSQL Data Warehouse.

## Project Objectives

The main objectives are to:

- Build a reliable batch ETL pipeline using Python.
- Extract historical Premier League match data from Football-Data.co.uk.
- Clean, standardize, and validate raw datasets.
- Store data in a PostgreSQL Data Warehouse.
- Implement a dimensional data model.
- Ensure data quality through automated tests.
- Implement ETL execution logging.
- Orchestrate pipeline execution using Apache Airflow.
- Run the infrastructure locally using Docker.

## Architecture


```text
Football-Data.co.uk
        |
        v
     EXTRACT
        |
        v
   BRONZE LAYER
   Raw CSV files
        |
        v
    TRANSFORM
        |
        v
   SILVER LAYER
 Cleaned and validated data
        |
        v
      LOAD
        |
        v
    GOLD LAYER
 PostgreSQL Data Warehouse
        |
        v
  Analytics / Reporting
```

Apache Airflow is being integrated to orchestrate the ETL workflow.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| pandas | Data transformation |
| requests | Data extraction |
| PostgreSQL 16 | Data Warehouse |
| SQLAlchemy | Database connectivity |
| psycopg | PostgreSQL driver |
| Apache Airflow 2.10.5 | Workflow orchestration |
| Docker Desktop | Containerization |
| Docker Compose | Infrastructure management |
| Git | Version control |
| GitHub | Source code hosting |
| VS Code | Development environment |
| DBeaver | Database management |
| pytest | Automated testing |

## Data Source

The project uses historical English Premier League match data from:

[Football-Data.co.uk](https://www.football-data.co.uk/)


## Data Pipeline

### 1. Extract

Module: `src/extract/football_data_extractor.py`

Responsibilities:

- Download the Premier League CSV dataset.
- Save the original dataset in the Bronze layer.
- Validate the downloaded file.
- Check the presence of required source columns.
- Reject empty datasets.

Output:

```text
data/bronze/football_data/
└── premier_league_2024_2025_E0.csv
```

### 2. Transform

Module: `src/transform/football_data_transformer.py`

Responsibilities:

- Read raw Bronze data.
- Select the required 21 columns.
- Standardize column names.
- Convert match dates into a consistent format.
- Convert numerical fields into appropriate data types.
- Handle missing statistical values using nullable integer types.
- Validate match results.
- Detect invalid dates, negative goals, missing required values, and duplicate matches.

Output:

```text
data/silver/football_data/
└── premier_league_2024_2025_matches.csv
```

Current output:

- 380 matches
- 21 standardized columns

### 3. Load

Module: `src/load/football_data_loader.py`

Responsibilities:

- Connect to PostgreSQL using SQLAlchemy.
- Load dimension tables.
- Load match records into fact tables.
- Load home and away team statistics.
- Handle duplicate records using database conflict handling.
- Execute database operations within transactions.

The loader has been tested for idempotency: running it repeatedly does not create duplicate match records or team statistics.

## Data Warehouse Design

The PostgreSQL Data Warehouse uses four schemas:

| Schema | Purpose |
|---|---|
| bronze | Raw data layer |
| silver | Cleaned and standardized data layer |
| gold | Analytical data model |
| ops | ETL operational metadata |

### Gold Schema

The analytical model consists of:

**Dimension tables**

- `dim_dates`
- `dim_seasons`
- `dim_teams`
- `dim_match_results`

**Fact tables**

- `fact_matches`
- `fact_team_match_stats`

The model separates match-level information from team-specific match statistics.



## Infrastructure

The project uses Docker Compose to run PostgreSQL and Apache Airflow locally.

Two separate Compose configurations are maintained:

- `docker-compose.yml` – PostgreSQL Data Warehouse.
- `docker-compose.airflow.yaml` – Apache Airflow and its dedicated metadata database.

The Airflow metadata database is separate from the `football_dw` Data Warehouse.

A custom Airflow image is defined in `Dockerfile.airflow`, containing the Python dependencies required by the ETL pipeline.



## Running the Pipeline

The ETL modules can currently be executed individually from the project root.

Extract:

```bash
python -m src.extract.football_data_extractor
```

Transform:

```bash
python -m src.transform.football_data_transformer
```

Load:

```bash
python -m src.load.football_data_loader
```


## Current Project Status

### Completed

- [x] Local development environment setup.
- [x] Docker Desktop and WSL 2 configuration.
- [x] PostgreSQL 16 deployment using Docker Compose.
- [x] PostgreSQL Data Warehouse schemas.
- [x] Bronze layer implementation.
- [x] Football-Data.co.uk extraction module.
- [x] Silver layer implementation.
- [x] Data transformation and validation.
- [x] PostgreSQL dimensional data model.
- [x] Database loading module.
- [x] Idempotent loading logic.
- [x] ETL execution logging in `ops.etl_runs`.
- [x] Extractor unit tests.
- [x] Transformer unit tests.
- [x] Loader unit tests.
- [x] 27 passing unit tests.
- [x] Apache Airflow Docker environment configuration.
- [x] Custom Airflow Docker image.
- [x] Airflow metadata database initialization.
- [x] Local Airflow webserver and scheduler startup.
- [x] Initial DAG definition.

### In Progress

- [ ] Refactor the loader to expose a callable function for Airflow.
- [ ] Complete DAG integration with the existing ETL modules.
- [ ] Validate task dependencies and execution in the Airflow UI.
- [ ] Verify end-to-end execution through Airflow.

### Planned

- [ ] Configure automated pipeline scheduling.
- [ ] Improve monitoring and failure handling.
- [ ] Add additional Premier League seasons.
- [ ] Expand analytical SQL queries.
- [ ] Add reporting and visualization capabilities.

## Project Scope

This project implements **batch processing**, not real-time streaming.

The initial scope focuses on a single Premier League season (2024/2025), with an architecture designed to support additional seasons in the future.

The goal is to demonstrate a complete, maintainable, and reproducible data engineering workflow using open-source technologies.

## Author

Data Engineering Portfolio Project

Built as a hands-on project to demonstrate practical skills in Python, SQL, PostgreSQL, ETL development, testing, Docker, and Apache Airflow.
