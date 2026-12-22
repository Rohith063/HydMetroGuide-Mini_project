# Hyderabad Metro Route Optimizer & Fare Predictor

A Flask web app that finds the fastest route between any two Hyderabad Metro stations and estimates the fare.

**[Live demo](https://a-hybrid-graph-theoretic-and-machin.vercel.app)**

![Hyderabad Metro network map](static/metro_map.jpg)

## Features

- Fastest route between any two of 56 stations on the Red, Blue and Green lines
- Line changes at the 3 interchange stations: Ameerpet, MG Bus Station and Parade Ground
- Travel time, distance, station count and estimated fare for each trip
- Station-by-station directions

## How it works

### 1. Route: Dijkstra's algorithm

Stations are nodes and the track between neighbouring stations is an edge. Each edge has a travel time in minutes and a distance in kilometres.

Dijkstra's algorithm is written from scratch in `metro_logic.py`, using Python's `heapq` as the priority queue. It minimises travel time, then the distance is added up along the chosen route. With a priority queue, the time complexity is `O((V + E) log V)`.

### 2. Fare: Decision Tree

Metro fares follow fixed distance slabs:

| Distance | Fare | Distance | Fare |
|---|---|---|---|
| Up to 2 km | ₹11 | 12–15 km | ₹51 |
| 2–4 km | ₹17 | 15–18 km | ₹56 |
| 4–6 km | ₹28 | 18–21 km | ₹61 |
| 6–9 km | ₹37 | Over 21 km | ₹69 |
| 9–12 km | ₹47 | | |

A scikit-learn `DecisionTreeRegressor` is trained on 27 sample distances, 3 from each slab. A tree suits this data because it splits on thresholds, while a straight line cannot follow the steps.

## Tech stack

Python, Flask, scikit-learn, NumPy, HTML, CSS, JavaScript, Vercel

## Run it locally

```bash
git clone https://github.com/Rohith063/HydMetroGuide-Mini_project.git
cd HydMetroGuide-Mini_project
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/get_stations` | List all station names |
| POST | `/find_route` | Find a route and estimate its fare |

Example request to `/find_route`:

```json
{ "source": "LB Nagar", "destination": "Hitec City" }
```

Main fields in the response:

```json
{
  "success": true,
  "total_time": 50,
  "distance_km": 22.2,
  "num_stations": 24,
  "fare": 69,
  "fare_zone": 9
}
```

The response also has a `path` list with each station, its line and any line change.

## Project structure

```text
app.py                 Flask server and API routes
metro_logic.py         Metro graph, Dijkstra's algorithm and fare model
templates/index.html   Web page
static/                Images and background video
requirements.txt       Python packages
```

## Limitations

- Official fares are fixed by distance, so a lookup table would also work. The Decision Tree was used to learn how a model can recover threshold rules.
- The model is trained on points taken from the fare slabs, not on real ticket records.
- A trip of exactly 2.0 km is currently placed in the ₹17 slab instead of ₹11.
- Travel times and fares are stored in the code and don't update automatically. Waiting time and line-change time are not included.

## Team

Mini project by B.Tech Data Science students at Holy Mary Institute of Technology & Science, Hyderabad. Team lead: [Rohith Renuguntla](https://github.com/Rohith063).
