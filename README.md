# Hyderabad Metro Analytics: Route Optimization & Fare Prediction

A hybrid framework combining graph-theoretic route optimization and machine learning-based fare estimation to assist urban commuters navigating the Hyderabad Metro Rail (HMRL) network.

This repository implements the complete backend analytics engine and the web application interface presented in the research paper: 
**"A Hybrid Graph-Theoretic and Machine Learning Framework for Urban Metro Route Optimization and Fare Prediction: A Case Study of Hyderabad Metro Rail"**

---

## 👥 Authors & Contributors
- **Renuguntla Rohith** (Holy Mary Institute of Technology and Science)
- **Dharani Kommoji** (Holy Mary Institute of Technology and Science)
- **Koturi Gnanendra** (Holy Mary Institute of Technology and Science)
- **H Hima Giri** (Holy Mary Institute of Technology and Science)
- **S Srinivas** (Associate Professor, Holy Mary Institute of Technology and Science)
- **Bandaru Ramana** (Associate Professor, Holy Mary Institute of Technology and Science)

---

## 🚀 Key Features

* **Time-Optimal Routing**: Models the metro network as a weighted undirected graph of **64 stations** across 3 corridors. Uses **Dijkstra's Algorithm** with min-heap priority queues to compute time-optimal paths.
* **Interchange Support**: Accurately handles transfer-point routing across the Red, Blue, and Green lines at major interchange hubs (Ameerpet, Parade Ground, and MG Bus Station).
* **Machine Learning-Based Fare Estimation**: Implements a **Decision Tree Regressor** trained on the official Fare Fixation Committee (FFC) tariff structure to calculate fares based on journey distance.
* **Interactive UI**: Flask-based web application with a responsive user interface featuring a full-screen cityscape video background, a zoomable metro network map, and station-by-station path directions with line change indications.

---

## 🛠️ Tech Stack
* **Language**: Python 3.8+
* **Backend Framework**: Flask (Micro web framework)
* **Mathematical Operations**: NumPy
* **Machine Learning**: Scikit-Learn (Decision Tree Regressor)
* **Frontend**: HTML5, CSS3, JavaScript

---

## 🔬 Core Methodology

### 1. Dual-Weight Graph Modeling
The network maintains two parallel graph representations:
* **Time-weighted Graph**: Edges represent travel time between adjacent stations (in minutes) for routing optimization.
* **Distance-weighted Graph**: Edges represent physical distance (in kilometers) to determine cumulative travel distance.

### 2. Route Optimization (Dijkstra)
Using a min-heap priority queue, Dijkstra's algorithm retrieves the minimum tentative time node at each step. This allows real-time route query execution in **sub-millisecond** time:
$$\text{Time Complexity: } O((V + E) \log V)$$

### 3. Fare Prediction (Decision Tree Regression vs. Linear Regression)
The official Hyderabad Metro fare follows a discrete step-function:
* **Zone 1 (≤2 km)**: ₹11
* **Zone 2 (2–4 km)**: ₹17
* **Zone 3 (4–6 km)**: ₹28
* ...
* **Zone 9 (>21 km)**: ₹69

* **Linear Regression Failure**: Fitting a continuous line to discrete steps results in decimal fares (e.g. ₹48.2) and high error rates ($\text{MAE} \approx 3.45$).
* **Decision Tree Regression Success**: By partitioning distances using threshold splits, the Decision Tree Regressor mirrors the staircase tariff structure perfectly, achieving zero error ($\text{MAE} = 0.0$, $R^2 = 1.0$) on all test cases.

---

## 📂 Project Structure
```text
├── app.py                   # Flask server entry point & API endpoints
├── metro_logic.py           # Dijkstra router & Decision Tree fare engine
├── create_ppt.py            # Script generating presentation materials
├── requirements.txt         # Project dependencies
├── templates/
│   └── index.html           # Web UI layout
└── static/
    ├── metro-bg.mp4         # Immersive video background
    ├── metro_logo.png       # HMRL branding logo
    └── metro_map.jpg        # Zoomable Hyderabad Metro network map
```

---

## 🖥️ Running the Project Locally

### 1. Prerequisites
Ensure you have **Python 3.8+** installed.

### 2. Clone and Setup Environment
```bash
# Clone the repository (if downloaded from GitHub)
git clone https://github.com/Rohith063/hyderabad-metro-analytics.git
cd hyderabad-metro-analytics

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Launch the Server
```bash
python app.py
```
Open [http://localhost:5000](http://localhost:5000) in your web browser to explore the dashboard.

---

## 🌐 API Endpoints

### `GET /get_stations`
Returns an alphabetical JSON list of all 64 available stations.

### `POST /find_route`
Computes the optimal path, travel metrics, and predicted fare between two stations.
* **Payload**:
  ```json
  {
    "source": "LB Nagar",
    "destination": "Hitec City"
  }
  ```
* **Response**:
  ```json
  {
    "success": true,
    "distance_km": 24.3,
    "total_time": 50,
    "fare": 69,
    "fare_zone": 9,
    "num_stations": 21,
    "path": [
      { "name": "LB Nagar", "lines": ["Red"], "current_line": "Red" },
      ...
    ]
  }
  ```

---

## 🎓 Acknowledgments
The authors express their gratitude to the **Department of Computer Science & Engineering (Data Science) at Holy Mary Institute of Technology and Science (HITS), Hyderabad** for providing computational resources and academic guidance throughout this study.
