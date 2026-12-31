# Weather Data ETL Pipeline

A beginner-friendly data engineering project that collects current weather observations for five Indian cities, cleans them with Pandas, saves them in SQLite, and presents them in an interactive Streamlit dashboard.

The project uses live data from the free [Open-Meteo Forecast API](https://open-meteo.com/en/docs). No API key is required. The dashboard does not contain bundled or hardcoded weather readings: it displays observations fetched from Open-Meteo and saved locally.

## Features

- Fetches current temperature, relative humidity, and wind speed for Surat, Mumbai, Delhi, Ahmedabad, and Bangalore.
- Cleans values and timestamps with Pandas, removes invalid rows and duplicate city/time observations, and fills missing measurements only from observations for the same city.
- Stores observations in SQLite with a unique constraint on `(city, observed_at)` to prevent duplicate records.
- Shows current conditions, a temperature comparison, temperature history, and a filterable historical records table.
- Provides API, database, and dashboard error handling with application logging.
- Uses a responsive light theme with readable labels, chart text, and metric cards.

## Technologies

| Technology | Use |
| --- | --- |
| Python | Application and ETL code |
| Open-Meteo API | Live current weather source |
| Pandas | Data cleaning and table handling |
| SQLite | Local persistent storage |
| Streamlit | Interactive web dashboard |
| Plotly | Temperature charts |
| pytest | Basic unit tests |

## ETL architecture

```mermaid
flowchart LR
    A[Open-Meteo API] -->|Current observations| B[extractor.py]
    B -->|Raw records| C[transform.py]
    C -->|Clean Pandas DataFrame| D[database.py]
    D -->|SQLite weather.db| E[app.py]
    E -->|Charts, metrics, history| F[Streamlit dashboard]
    G[pipeline.py] -. Coordinates extract, transform, load .-> B
    G -.-> C
    G -.-> D
```

1. **Extract:** `weather_pipeline/extractor.py` requests current conditions from Open-Meteo for each city.
2. **Transform:** `weather_pipeline/transform.py` normalizes timestamps and measurements, handles missing values within each city, removes invalid rows, and deduplicates city/timestamp pairs.
3. **Load:** `weather_pipeline/database.py` creates the SQLite table and inserts clean observations. The database uniqueness constraint makes repeated pipeline runs safe.
4. **Display:** `app.py` reads saved records and renders the dashboard. Use **Fetch latest weather** in the sidebar to run the ETL pipeline.

Open-Meteo updates current conditions on its own schedule, so repeated fetches can return the same observation time. In that case SQLite ignores the duplicate and the dashboard reports zero new rows.

## Project structure

```text
weather-data-etl-pipeline/
├── .streamlit/
│   └── config.toml              # Streamlit light theme and server settings
├── data/                        # Created/used at runtime; database files are Git-ignored
├── tests/
│   └── test_pipeline.py         # Transformation and SQLite tests
├── weather_pipeline/
│   ├── __init__.py
│   ├── database.py              # SQLite schema, insert, and history queries
│   ├── extractor.py             # Open-Meteo API requests and city coordinates
│   ├── pipeline.py              # Extract-transform-load orchestration
│   └── transform.py             # Pandas cleaning and deduplication
├── .gitignore                   # Local environments, caches, databases, and secrets
├── app.py                       # Streamlit dashboard and Plotly charts
├── README.md
└── requirements.txt             # Runtime and test dependencies
```

## Installation

Requirements: Python 3.10 or newer and an internet connection to fetch current weather. The API does not require an account or key.

### macOS or Linux

Run these commands from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the application

With the virtual environment activated, run:

```bash
streamlit run app.py
```

Open the local address printed in the terminal. Select **Fetch latest weather** in the sidebar to retrieve and save current conditions. Previously saved observations remain available when the API is offline.

The SQLite database is created at `data/weather.db` when the app first runs. It is local application data and is excluded from Git by `.gitignore`.

## Run the tests

With the virtual environment activated:

```bash
pytest -q
```

## Screenshots

No screenshot has been committed yet. To add a real screenshot, run the dashboard locally, capture the page, save the image as `docs/images/weather-monitor-dashboard.png`, and add it below:

```markdown
![Weather Monitor dashboard](docs/images/weather-monitor-dashboard.png)
```

## Git and local files

`.gitignore` excludes virtual environments, Python and pytest caches, environment-variable files, Streamlit secrets, common credential files, and SQLite databases including journal, WAL, and shared-memory files. Keep local credentials and weather database files out of commits.

## Dashboard Preview

![Weather Dashboard](images/weather-dashboard.png)
