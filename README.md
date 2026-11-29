# 🚦 TrafficSense AI
### Intelligent Traffic Pattern Analysis and Forecasting System

**Turning Traffic Data into Intelligent Decisions.**

TrafficSense AI is a data-driven traffic intelligence platform designed to analyze historical traffic observations, identify traffic patterns, understand congestion behaviour and support traffic forecasting through data analytics and machine learning.

The platform combines data processing, exploratory analysis, machine learning techniques and interactive visualizations to transform raw traffic observations into meaningful insights for smarter transportation planning and decision-making.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Project Objectives](#-project-objectives)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Dataset Information](#-dataset-information)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Installation and Setup](#-installation-and-setup)
- [Running the Application](#-running-the-application)
- [Application Modules](#-application-modules)
- [Machine Learning Approach](#-machine-learning-approach)
- [Evaluation Metrics](#-evaluation-metrics)
- [Future Scope](#-future-scope)
- [Limitations](#-limitations)
- [Dataset Attribution](#-dataset-attribution)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌐 Overview

Urban traffic congestion is a growing challenge for modern cities. Understanding traffic behaviour requires more than simply collecting vehicle counts. It requires identifying patterns, analyzing historical observations, understanding junction-level variations and estimating potential future traffic conditions.

TrafficSense AI aims to address this challenge through an integrated traffic analysis and forecasting platform.

The system processes traffic datasets, performs data quality checks, generates analytical visualizations and provides a foundation for machine learning-based traffic forecasting and congestion intelligence.

The prototype focuses on traffic observations from selected Pune junctions and demonstrates how historical transportation data can be converted into useful analytical insights.

## ❗ Problem Statement

Traditional traffic monitoring and analysis face several challenges:

- Increasing traffic congestion in urban areas.
- Difficulty identifying recurring traffic patterns.
- Limited visibility into junction-wise traffic behaviour.
- Challenges in analyzing large volumes of traffic observations.
- Lack of accessible historical traffic visualization.
- Difficulty identifying unusual traffic variations.
- Need for data-driven approaches to traffic forecasting.

**Our approach:** Build an intelligent platform that organizes, processes and analyzes traffic data while supporting forecasting and congestion analysis.

## 🎯 Project Objectives

1. Develop a centralized platform for traffic dataset management.
2. Process and clean raw traffic observations.
3. Identify missing values, duplicate records and timestamp gaps.
4. Perform exploratory data analysis on historical traffic.
5. Analyze traffic variations across junctions, directions and vehicle categories.
6. Explore machine learning and statistical forecasting techniques.
7. Support congestion analysis using historical observations and forecast information.
8. Present analytical results through an interactive dashboard.
9. Establish a scalable foundation for future smart-city traffic intelligence applications.

## ✨ Key Features

### 1. Dataset Management
- Traffic dataset ingestion and management.
- Dataset inspection and profiling.
- Data quality assessment.
- Missing-value and duplicate detection.
- Processed dataset preview.

### 2. Traffic Data Analytics
- Historical traffic analysis.
- Junction-wise traffic comparisons.
- Vehicle-category analysis.
- Direction-wise traffic observations.
- Traffic trend visualization.
- Data-driven statistical insights.

### 3. Traffic Visualization
- Interactive dashboard.
- Historical traffic charts.
- Junction-level analysis.
- Traffic map visualization.
- Visual representation of analytical results.

### 4. Machine Learning and Forecasting
- Time-series forecasting workflow.
- Statistical and machine learning model support.
- Historical versus predicted traffic comparison.
- Forecast evaluation using appropriate metrics.

### 5. Congestion Intelligence
- Traffic threshold analysis.
- Congestion classification framework.
- Junction-level congestion assessment.
- Rule-based alert architecture.
- Traffic trend and unusual-pattern monitoring.

*Note: The availability of individual forecasting models, alert types and interactive features depends on their implementation and validation in the current prototype.*

---

## 🏗️ System Architecture

TrafficSense AI follows a modular full-stack architecture.

```text
             USER
               |
               v
       REACT FRONTEND
               |
               v
        FASTAPI BACKEND
               |
       +-------+-------+
       |       |       |
       v       v       v
    DATA    ANALYTICS  API
  PROCESSING  ENGINE  SERVICES
       |       |
       +-------+
               |
               v
       MACHINE LEARNING
          PIPELINE
               |
               v
       POSTGRESQL DATABASE
               |
               v
     RESULTS & VISUALIZATION
               |
               v
       INTERACTIVE DASHBOARD
```

The architecture separates the presentation layer, backend services, data processing, machine learning workflows and persistent data storage.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, TypeScript |
| Frontend Build Tool | Vite |
| Styling | Tailwind CSS |
| Routing | React Router |
| Data Visualization | Recharts |
| Backend | Python, FastAPI |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost, LightGBM |
| Statistical Forecasting | Statsmodels / ARIMA |
| Database | PostgreSQL |
| Mapping | Leaflet, OpenStreetMap |
| Version Control | Git, GitHub |

The technology stack is modular and supports the integration of additional analytical and forecasting components.

---

## 📊 Dataset Information

**Dataset:** Pune Heterogeneous Traffic Count Dataset

The prototype uses traffic observations from selected locations in Pune, Maharashtra.

### Locations Covered

- Alankar Chowk
- Jehangir Chowk
- RTO Chowk

### Dataset Characteristics

- Vehicle-category traffic counts.
- Direction-wise observations.
- Timestamp-based traffic records.
- Approximately five-minute observation intervals where available.
- Historical traffic observations collected during January 2023.

The dataset contains limited observation periods and may include missing intervals. Data processing therefore considers actual timestamp coverage and data quality instead of assuming continuous observations.

### Data Processing Workflow

```text
Raw Traffic Dataset
        |
        v
Dataset Inspection
        |
        v
Data Validation
        |
        v
Missing Value Detection
        |
        v
Duplicate Detection
        |
        v
Timestamp Gap Analysis
        |
        v
Data Quality Assessment
        |
        v
Processed Dataset
        |
        v
Analytics and Forecasting
```

Raw data is kept separate from processed data to preserve the original observations.

---

## 📁 Project Structure

```text
Traffic Pattern Forecasting/
│
├── .agents/
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── data/
│   ├── raw/
│   │   └── pune/
│   │
│   ├── processed/
│   │   └── pune/
│   │
│   ├── congestion/
│   │
│   └── alerts/
│
├── ml/
│   ├── preprocessing/
│   ├── reports/
│   ├── saved_models/
│   ├── alert_service.py
│   ├── congestion_service.py
│   ├── data_prep.py
│   ├── evaluation_service.py
│   ├── forecasting_engine.py
│   ├── metrics.py
│   ├── model_registry.py
│   └── training_orchestrator.py
│
├── .env.example
├── .gitignore
├── README.md
│
├── start.bat
├── start.ps1
├── stop.bat
└── stop.ps1
```

*The structure above is representative of the project workspace. Individual files and subdirectories may vary as development progresses.*

---

## ⚙️ How It Works

TrafficSense AI follows a structured data-to-intelligence workflow.

**Step 1 – Data Ingestion**

Historical traffic datasets are loaded into the platform.

**Step 2 – Data Preprocessing**

Raw observations are inspected, validated and processed. Data quality issues such as missing values, duplicate records and timestamp gaps are identified.

**Step 3 – Exploratory Data Analysis**

Traffic observations are analyzed across available junctions, directions, vehicle categories and time periods.

**Step 4 – Model Preparation**

Suitable historical observations are prepared for statistical and machine learning forecasting workflows.

**Step 5 – Forecasting**

Supported forecasting models generate traffic estimates using available historical information.

**Step 6 – Congestion Intelligence**

Traffic observations and available forecast information can be evaluated against traffic thresholds to support congestion analysis.

**Step 7 – Visualization**

Analytical outputs are presented through the interactive dashboard.

---

## 💻 Installation and Setup

### Prerequisites

Ensure the following software is installed:

- Python 3.10 or later (subject to project dependency compatibility).
- Node.js and npm.
- PostgreSQL.
- Git.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/TrafficSense-AI.git
```

```bash
cd TrafficSense-AI
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
cd backend
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Frontend Setup

Open a separate terminal:

```bash
cd frontend
npm install
```

### 4. Environment Configuration

Create local environment files using the supplied templates:

- Root `.env.example`
- `backend/.env.example`
- `frontend/.env.example`

Copy the relevant templates to their corresponding local `.env` files and configure your own local database connection and application settings.

Do not commit actual environment files or private credentials.

### 5. Database Configuration

Ensure PostgreSQL is installed and running.

Create the project database and configure the local application settings according to the backend database configuration.

Apply the database migrations if provided by the project.

---

## ▶️ Running the Application

The project includes Windows startup scripts.

From the project root, run:

```powershell
.\start.ps1
```

Alternatively, use:

```cmd
start.bat
```

For stopping the application, use:

```powershell
.\stop.ps1
```

Or:

```cmd
stop.bat
```

### Local Development URLs

| Service | Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| FastAPI Documentation | http://localhost:8000/docs |

Actual ports may depend on your local environment configuration.

---

## 📈 Application Modules

The platform is organized into the following major functional areas:

| Module | Purpose |
|---|---|
| Overview | Central traffic analytics dashboard |
| Traffic Map | Geographic traffic visualization |
| Forecasting | Traffic prediction and forecast analysis |
| Model Analysis | Model evaluation and performance analysis |
| Historical Patterns | Historical traffic trend exploration |
| Congestion Alerts | Congestion intelligence and alert monitoring |
| Dataset Management | Dataset ingestion, inspection and processing |

---

## 🤖 Machine Learning Approach

TrafficSense AI is designed to support multiple forecasting approaches.

### Candidate Models

**ARIMA**

Statistical time-series forecasting for suitable historical traffic sequences.

**XGBoost**

Gradient-boosted decision trees for structured traffic features.

**LightGBM**

Efficient gradient-boosting approach for tabular traffic data.

**LSTM**

A recurrent neural network approach that may be explored when sufficient sequential observations are available.

### Model Evaluation

Forecasting models are evaluated using chronological data splitting to reduce information leakage.

The evaluation framework includes:

- Training data.
- Validation data.
- Testing data.
- Actual versus predicted comparisons.

Models should only be evaluated for datasets and forecast horizons that have sufficient valid observations.

---

## 📐 Evaluation Metrics

The project uses or is designed to support the following forecasting evaluation metrics:

| Metric | Purpose |
|---|---|
| MAE | Measures average absolute prediction error |
| RMSE | Gives greater weight to larger prediction errors |
| WAPE | Measures weighted absolute percentage error |

No model accuracy or performance score is claimed in this documentation. Actual evaluation results should be taken from executed experiments.

---

## 🚀 Future Scope

TrafficSense AI can be extended through the following capabilities:

1. Real-time traffic camera integration.
2. Live traffic data ingestion.
3. GPS and IoT-based traffic monitoring.
4. Integration with additional urban traffic datasets.
5. Advanced deep learning forecasting.
6. Improved congestion prediction.
7. Automated notification integrations.
8. Intelligent traffic signal coordination.
9. Multi-city traffic analytics.
10. Integration with smart-city transportation infrastructure.

---

## ⚠️ Limitations

- The current dataset represents selected Pune junctions rather than the entire city.
- Historical observations cover limited recording periods.
- Missing intervals can affect trend analysis and forecasting.
- Model performance depends on data quality and available historical observations.
- Real-time traffic monitoring requires additional live data sources.
- Forecasting capabilities must be validated against actual test observations before operational use.

TrafficSense AI is a prototype and should not be treated as a replacement for certified traffic-control or emergency-management systems.

---

## 📚 Dataset Attribution

This project uses the following publicly published dataset:

**Heterogeneous Traffic Count Dataset, Pune**

- Authors: Ashwini Matange and Jibi Abraham.
- Repository: Mendeley Data.
- Version: 1.
- DOI: https://doi.org/10.17632/xnf2k6n288.1
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).

Please retain the original dataset attribution and licence information when redistributing the dataset.

---

## 🤝 Contributing

Contributions, suggestions and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a new feature branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request with a clear description.

Please avoid committing environment files, private credentials, local databases or unrelated generated files.

---

## 📄 License

The project's source-code licence should be specified by the project owner before public distribution.

The dataset has its own separate CC BY 4.0 licence. Its licence does not automatically determine the licence of this project's source code.

---

## ⭐ Acknowledgement

TrafficSense AI demonstrates how data analytics, machine learning and interactive visualization can contribute to a more intelligent approach to understanding urban traffic patterns.

**TrafficSense AI – From Traffic Data to Intelligent Decisions.**
