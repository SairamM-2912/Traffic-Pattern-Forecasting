# TrafficSense AI – Intelligent Traffic Pattern Analysis and Forecasting System

> **Enterprise Full-Stack Intelligent Transportation System (ITS)**  
> Real-world Pune traffic count dataset ingestion, exploratory spatio-temporal analytics, recursive multi-horizon machine learning forecasting, empirical percentile congestion intelligence, smart automated dispatch alerts, and Leaflet OpenStreetMap geospatial mapping.

---

## 1. Complete Architecture & Tech Stack

- **Frontend**: React 18, TypeScript, Vite 5, Tailwind CSS, Recharts, Leaflet / OpenStreetMap, React Router v6, Lucide Icons
- **Backend**: Python 3.10–3.13, FastAPI, Pydantic v2, SQLAlchemy, Pandas, NumPy, Scikit-learn, XGBoost, LightGBM, Statsmodels (ARIMA)
- **Database**: Relational storage engine with SQLAlchemy ORM (SQLite local engine for instant out-of-the-box local execution, PostgreSQL-ready via `DATABASE_URL` / `.env`)
- **Machine Learning Engine**: Recursive autoregressive multi-horizon forecasting (15m, 30m, 1h, 24h) with strict chronological train (70%) / validation (15%) / holdout test (15%) splits
- **Protocol**: RESTful JSON with CORS configured for local development

---

## 2. Project Directory Structure

```
Traffic Pattern Forecasting/
├── start.bat                        # Windows 1-click startup (FastAPI + Vite)
├── start.ps1                        # PowerShell 1-click startup script
├── stop.bat                         # Windows 1-click shutdown script
├── stop.ps1                         # PowerShell shutdown script
├── README.md                        # Documentation & operator manual
├── .env.example                     # Environment template (Local & PostgreSQL)
│
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app factory, CORS & route registry
│   │   ├── core/config.py           # Pydantic Settings & database configuration
│   │   ├── db/                      # Relational database persistence
│   │   │   ├── base.py              # SQLAlchemy Declarative Base
│   │   │   ├── models.py            # Datasets, Models, Forecasts & Alerts tables
│   │   │   ├── session.py           # Engine & SessionLocal (SQLite/PostgreSQL)
│   │   │   ├── init_db.py           # Schema initialization & seed synchronizer
│   │   │   └── crud.py              # Transactional CRUD operations
│   │   ├── schemas/                 # Pydantic v2 schemas
│   │   │   ├── health.py            # Diagnostic health responses
│   │   │   ├── dataset.py           # Dataset metadata, profile & quality reports
│   │   │   ├── analytics.py         # EDA hourly, daily, junction & vehicle schemas
│   │   │   ├── ml.py                # Prediction requests & model summaries
│   │   │   └── phase5.py            # Evaluation, thresholds, alerts & map schemas
│   │   └── api/v1/endpoints/        # Versioned & modular API endpoints
│   │       ├── health.py            # GET /api/health
│   │       ├── datasets.py          # GET /api/datasets, upload, profile, quality, preview, download
│   │       ├── analytics.py         # /api/analytics: overview, hourly, daily, junctions, heatmap, export
│   │       ├── forecast.py          # /api/forecast: predict, compare, timeline, heatmap, comparison
│   │       ├── ml.py                # /api/ml: models, performance, training status
│   │       ├── evaluation.py        # /api/evaluation: summary, errors, residuals, by-horizon
│   │       ├── congestion.py        # /api/congestion: thresholds, recalculate, current, forecast
│   │       ├── alerts.py            # /api/alerts: list, generate, acknowledge, resolve
│   │       └── map.py               # /api/map: junctions, telemetry by ID
│   ├── tests/                       # 88 automated unit & integration tests (100% passing)
│   ├── requirements.txt             # Backend dependencies
│   └── run.py                       # Development server runner
│
├── ml/                              # Core Machine Learning & Intelligence Services
│   ├── data_prep.py                 # Feature engineering (lags, rolling stats, cyclical encoding)
│   ├── models.py                    # Persistence, HistAvg, ARIMA, XGBoost, LightGBM
│   ├── model_registry.py            # Model serialization, version tracking & manifest
│   ├── forecasting_engine.py        # Recursive autoregressive multi-horizon inference
│   ├── evaluation_service.py        # Out-of-sample error analysis, WAPE & reliability score
│   ├── congestion_service.py        # Empirical P50/P75/P90 percentile calibration engine
│   ├── alert_service.py             # 6 heuristic alert rules, composite duplicate prevention
│   ├── map_service.py               # Verified Pune coordinates & junction telemetry mapping
│   ├── forecast_viz_service.py      # Timeline curves with thresholds, comparison & heatmap
│   └── saved_models/                # Serialized model artifacts (.joblib / .json)
│
├── data/
│   ├── raw/pune/                    # Pune raw telemetry source archives
│   ├── processed/pune/              # Cleaned Pune dataset, dataset profile & quality report
│   ├── congestion/thresholds.json   # Calibrated P50/P75/P90 threshold cuts
│   ├── alerts/alerts.json           # Persistent alert incident repository
│   └── trafficsense.db              # SQLite relational database storage
│
└── frontend/
    ├── src/
    │   ├── api/                     # Typed API clients for all backend modules
    │   ├── components/              # Modular UI components & Recharts charts
    │   ├── pages/                   # All 7 functional dashboard views:
    │   │   ├── OverviewPage.tsx     # Executive command summary & pulse
    │   │   ├── TrafficMapPage.tsx   # Interactive Leaflet OpenStreetMap view
    │   │   ├── ForecastingPage.tsx  # Multi-horizon trajectory & threshold bands
    │   │   ├── ModelAnalysisPage.tsx# Model holdout benchmarks & residual analysis
    │   │   ├── HistoricalPatternsPage.tsx # Hourly, daily, junction & fleet EDA
    │   │   ├── CongestionAlertsPage.tsx # Heuristic alerts & incident management
    │   │   └── DatasetManagementPage.tsx # Ingestion dropzone, profiling & table
    │   └── styles/index.css         # Dark instrument theme (#070b13, #0b1120, cyan/teal)
    └── package.json
```

---

## 3. Quick Local Startup

### Option A: Windows 1-Click Launch (Recommended)
Double-click `start.bat` or run in terminal:
```cmd
start.bat
```

### Option B: PowerShell 1-Click Launch
```powershell
.\start.ps1
```

### Option C: Manual Launch
1. **Start Backend**:
   ```cmd
   python backend/run.py
   ```
2. **Start Frontend** (in a separate terminal):
   ```cmd
   npm --prefix frontend run dev
   ```

### Stopping Services
Double-click `stop.bat` or run:
```powershell
.\stop.ps1
```

---

## 4. Local URLs & Endpoints

| Service | Local URL | Description |
| :--- | :--- | :--- |
| **Frontend Dashboard** | `http://localhost:5173` | React 18 + Vite Web Dashboard |
| **Backend API Gateway** | `http://localhost:8000` | FastAPI ASGI Server |
| **Interactive API Docs** | `http://localhost:8000/docs` | Swagger UI documentation |
| **ReDoc Documentation** | `http://localhost:8000/redoc` | OpenAPI specification viewer |
| **System Health Probe** | `http://localhost:8000/api/health` | Comprehensive subsystem health JSON |

---

## 5. Functional Capabilities Matrix

### A. Dataset Management (`/datasets`)
- Drag-and-drop or file selector upload for CSV and ZIP archives.
- Automated path traversal security check (ZipSlip mitigation).
- Comprehensive dataset profiling (columns, types, record count, null counts, detected junctions).
- Data quality health scoring (0–100%) checking missing values, duplicate timestamps, and anomalous negatives.
- Paginated table preview with live text search and CSV export download.

### B. Exploratory Data Analysis (`/history`)
- Diurnal hourly profile line chart and peak-hour detection.
- Daily aggregation volume curves.
- Comparative junction modal breakdown (Alankar, Jehangir, RTO Chowk).
- Fleet composition pie/bar charts (Two Wheeler, Auto Rickshaw, Car, Bus, Truck).
- Date vs. Hour intensity heatmap grid.
- Statistical metrics (Mean, Std, Median, Min, Max, Skewness, IQR) and rule-derived factual insights.

### C. Machine Learning Engine (`/models`)
- **Algorithms:** Baseline Persistence, Historical Average, ARIMA (Statsmodels), XGBoost Regressor, LightGBM Regressor.
- Strict chronological 70% train / 15% validation / 15% holdout test evaluation.
- Hyperparameter tuning, model serialization (`ml/saved_models/`), and model registry manifest tracking.
- Test holdout benchmarking reporting MAE, RMSE, WAPE, and $R^2$.

### D. Traffic Forecasting (`/forecasting`)
- Multi-horizon inference: **15 Min** (1 step), **30 Min** (2 steps), **1 Hour** (4 steps), **24 Hours** (96 steps).
- Continuous Forecast Timeline curve with observed telemetry anchor and projected trajectory.
- Empirical $P_{50}, P_{75}, P_{90}$ threshold band overlays.
- Multi-corridor side-by-side comparison across Pune junctions.
- Time-of-day vs. junction intensity matrix heatmap.

### E. Congestion Intelligence (`/alerts`)
- Empirical percentile calibration engine calculating $P_{50}$ (Low cutoff), $P_{75}$ (Moderate cutoff), and $P_{90}$ (Severe cutoff) per junction.
- Live classification of observed and forecasted volumes into `LOW`, `MODERATE`, `HIGH`, `SEVERE`.
- Trajectory trend classification (`INCREASING`, `DECREASING`, `STABLE`), expected peak interval, and duration.
- Automated recalculation endpoint: `POST /api/congestion/thresholds/recalculate`.

### F. Smart Automated Alerts (`/alerts`)
- 6 heuristic rule triggers: Severe Congestion, Upcoming Congestion, Rapid Traffic Increase, Unusual Pattern Divergence, Forecast Reliability Warning, Data Quality Warning.
- Idempotent composite key hashing preventing duplicate alert generation.
- Complete lifecycle management: `active` $\to$ `acknowledged` $\to$ `resolved`.

### G. Geospatial Traffic Map (`/map`)
- Leaflet + OpenStreetMap engine centered on Pune metropolitan core (`18.5302° N, 73.8722° E`).
- Ground truth verified coordinates:
  - **Alankar Chowk:** `18.5284° N, 73.8741° E`
  - **Jehangir Chowk:** `18.5312° N, 73.8778° E`
  - **RTO Chowk:** `18.5308° N, 73.8647° E`
- Dynamic status markers colored by congestion severity (`LOW`: emerald, `MODERATE`: cyan, `HIGH`: amber, `SEVERE`: rose) with incident count badges.
- Click-to-inspect corridor telemetry drawer.

---

## 6. Database Configuration (PostgreSQL / SQLite)

The platform includes a database layer in `backend/app/db/`:
- **Default (Local)**: Automatically creates and uses SQLite database at `data/trafficsense.db` with 4 relational tables (`datasets_metadata`, `ml_models_registry`, `forecast_history`, `smart_alerts_history`).
- **PostgreSQL**: To connect an external or local PostgreSQL server, configure `.env`:
  ```ini
  USE_POSTGRES=true
  POSTGRES_SERVER=localhost
  POSTGRES_PORT=5432
  POSTGRES_USER=postgres
  POSTGRES_PASSWORD=your_password
  POSTGRES_DB=trafficsense_db
  # or provide direct connection string:
  DATABASE_URL=postgresql://postgres:your_password@localhost:5432/trafficsense_db
  ```

---

## 7. Verification & Automated Testing

### Backend Test Suite (88/88 Passing)
Run all unit and integration tests:
```cmd
python -m pytest backend/tests/ -v
```

### Frontend Build & Type Check
Verify TypeScript compilation and production bundle:
```cmd
npm --prefix frontend run build
```
*(Produces clean production assets in `frontend/dist/` with zero TypeScript errors)*
