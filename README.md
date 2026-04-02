# 🛡️ ChainGuard AI — Supply Chain Intelligence Platform

An **AI-Powered Supply Chain Disruption Predictor & Route Optimizer** that continuously monitors shipments, predicts potential disruptions, and dynamically recommends optimal routes using real-time analytics and machine learning.

![Python](https://img.shields.io/badge/Python-3.9+-3776ab?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat-square&logo=flask&logoColor=white)
![AI/ML](https://img.shields.io/badge/AI%2FML-Predictive%20Analytics-8b5cf6?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-10b981?style=flat-square)

---

## 🌟 Features

### 📊 Real-Time Dashboard
- **Live shipment tracking** across 15 global logistics hubs
- **Interactive map** with Leaflet.js showing routes, hubs, and disruption zones
- **KPI cards** with animated counters for key metrics
- **Network health gauge** with real-time scoring

### 🤖 AI Predictive Analytics
- **ML-based disruption prediction** using multi-factor feature engineering
- **24-hour risk forecasting** with weather, traffic, and operational risk breakdown
- **Confidence scoring** for each prediction
- **Risk factor decomposition** showing contributing elements

### ⚠️ Disruption Detection
- **Real-time disruption monitoring** across weather, traffic, operational, and geopolitical categories
- **Impact severity classification** (Low → Critical)
- **Geographic disruption zones** visualized on the map
- **Automated alert system** with priority-based notifications

### 🚧 Bottleneck Analysis
- **Automatic bottleneck identification** in the supply chain network
- **Root cause analysis** for each bottleneck
- **Estimated resolution times**
- **Affected shipment counts**

### 🔀 Route Optimization
- **Dijkstra's algorithm** for optimal pathfinding
- **Multi-criteria optimization**: Time, Cost, and Risk
- **Disruption-aware routing** that factors in active disruptions
- **Side-by-side route comparison** with detailed metrics
- **AI-recommended route** with risk scoring

### 📈 Historical Analytics
- **30-day on-time delivery trends**
- **Disruption frequency analysis**
- **Delay pattern recognition**
- **Route risk heatmaps**

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Frontend (Dashboard)                │
│  ┌──────────┐ ┌──────────┐ ┌────────────────────┐  │
│  │ Leaflet  │ │ Chart.js │ │  Real-time SSE     │  │
│  │   Map    │ │  Charts  │ │  Updates           │  │
│  └──────────┘ └──────────┘ └────────────────────┘  │
├─────────────────────────────────────────────────────┤
│                  Flask REST API                      │
│  /api/dashboard  /api/optimize  /api/predictions    │
│  /api/shipments  /api/disruptions  /api/stream      │
├─────────────────────────────────────────────────────┤
│                  AI/ML Engine                        │
│  ┌──────────────┐ ┌────────────┐ ┌──────────────┐  │
│  │  Disruption  │ │   Route    │ │    Risk      │  │
│  │  Predictor   │ │  Optimizer │ │   Engine     │  │
│  │  (ML Model)  │ │ (Dijkstra) │ │ (Multi-factor│  │
│  └──────────────┘ └────────────┘ └──────────────┘  │
├─────────────────────────────────────────────────────┤
│              Data Simulation Layer                   │
│  Shipments · Routes · Weather · Traffic · Hubs      │
└─────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# Navigate to the project directory
cd "Google solution"

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### Access
Open your browser and navigate to: **http://localhost:5000**

---

## 📁 Project Structure

```
├── app.py                    # Main Flask application & API endpoints
├── models/
│   ├── __init__.py
│   ├── predictor.py          # AI disruption prediction engine
│   ├── optimizer.py          # Dijkstra-based route optimizer
│   └── risk_engine.py        # Multi-factor risk assessment
├── data/
│   ├── __init__.py
│   └── simulator.py          # Real-time supply chain simulator
├── templates/
│   └── index.html            # Dashboard UI template
├── static/
│   ├── css/
│   │   └── style.css         # Premium dark theme stylesheet
│   └── js/
│       └── dashboard.js      # Interactive dashboard logic
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🔧 Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3, Flask |
| ML/AI | NumPy, scikit-learn |
| Frontend | HTML5, CSS3, JavaScript |
| Maps | Leaflet.js |
| Charts | Chart.js |
| Real-time | Server-Sent Events (SSE) |
| Optimization | Dijkstra's Algorithm |
| Design | Glassmorphism, Dark Theme |

---

## 🌐 Global Network

The system monitors **15 logistics hubs** across **7 regions** with **20 trade routes**:

| Hub | Region | Type |
|-----|--------|------|
| Shanghai | Asia | Port |
| Singapore | Asia | Port |
| Tokyo | Asia | Port |
| Mumbai | Asia | Port |
| Dubai | Middle East | Hub |
| Rotterdam | Europe | Port |
| Hamburg | Europe | Port |
| London | Europe | Hub |
| Istanbul | Europe | Hub |
| Los Angeles | North America | Port |
| New York | North America | Port |
| Chicago | North America | Hub |
| Sao Paulo | South America | Hub |
| Nairobi | Africa | Hub |
| Sydney | Oceania | Port |

---

## 📜 License

This project is for educational and demonstration purposes.
