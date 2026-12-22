import heapq
import numpy as np
from sklearn.tree import DecisionTreeRegressor, export_text


class HyderabadMetroAnalytics:
    def __init__(self):
        self.graph = {}
        self.distances_graph = {}
        self.station_lines = {}

        # ── DECISION TREE FARE MODEL ─────────────────────────────────────────
        # Official HMRL Fare Zones (FFC Revised, after 7.5% discount, rounded)
        #
        # Zone | Distance     | Fare
        # -----|--------------|-----
        #  1   | Up to 2 km   | ₹11
        #  2   | 2  – 4  km   | ₹17
        #  3   | 4  – 6  km   | ₹28
        #  4   | 6  – 9  km   | ₹37
        #  5   | 9  – 12 km   | ₹47
        #  6   | 12 – 15 km   | ₹51
        #  7   | 15 – 18 km   | ₹56
        #  8   | 18 – 21 km   | ₹61
        #  9   | More than 21 | ₹69
        #
        # FIX 1: Zone 9 (>21 km → ₹69) is the correct last zone.
        #         The old code had a wrong Zone 10 split at 24 km
        #         which caused long trips to return ₹65 instead of ₹69.
        #
        # FIX 2: Train with MULTIPLE points per zone (not just the midpoint).
        #         A Decision Tree trained on a single midpoint per zone
        #         cannot reliably handle actual trip distances that fall
        #         between those midpoints — it may pick the wrong leaf.
        #         Using 3 points per zone (low, mid, high boundary) ensures
        #         every real-world distance maps to the correct fare leaf.

        # FIX 3: The last point of each zone is its exact upper limit (e.g. 2.0 km),
        #         so a trip that ends on a limit gets the lower zone's fare.

        self._zone_mid_kms = np.array([
            [0.5], [1.0], [2.0],    # Zone 1  ≤2 km      → ₹11
            [2.1], [3.0], [4.0],    # Zone 2  2–4 km     → ₹17
            [4.1], [5.0], [6.0],    # Zone 3  4–6 km     → ₹28
            [6.1], [7.5], [9.0],    # Zone 4  6–9 km     → ₹37
            [9.1], [10.5], [12.0],  # Zone 5  9–12 km    → ₹47
            [12.1], [13.5], [15.0], # Zone 6  12–15 km   → ₹51
            [15.1], [16.5], [18.0], # Zone 7  15–18 km   → ₹56
            [18.1], [19.5], [21.0], # Zone 8  18–21 km   → ₹61
            [21.1], [23.0], [30.0], # Zone 9  >21 km     → ₹69
        ])

        self._zone_fares = np.array([
            11, 11, 11,   # Zone 1
            17, 17, 17,   # Zone 2
            28, 28, 28,   # Zone 3
            37, 37, 37,   # Zone 4
            47, 47, 47,   # Zone 5
            51, 51, 51,   # Zone 6
            56, 56, 56,   # Zone 7
            61, 61, 61,   # Zone 8
            69, 69, 69,   # Zone 9
        ])

        # Train the Decision Tree Regressor
        # max_depth=10  → deep enough to perfectly separate all 9 zones
        # min_samples_leaf=1 → allow single-sample leaves (pure nodes, MSE=0)
        self.fare_model = DecisionTreeRegressor(
            max_depth=10,
            min_samples_split=2,
            min_samples_leaf=1,
            random_state=42
        )
        self.fare_model.fit(self._zone_mid_kms, self._zone_fares)
        # ─────────────────────────────────────────────────────────────────────

        self._initialize_hyderabad_metro()

    # ── FARE CALCULATION (Decision Tree) ─────────────────────────────────────
    def calculate_fare(self, distance_km):
        """
        Predict metro fare using trained Decision Tree Regressor.

        The DT was trained on the official FFC revised fare zones:
          Zone 1 (≤2 km)   → ₹11
          Zone 2 (2–4 km)  → ₹17
          Zone 3 (4–6 km)  → ₹28
          Zone 4 (6–9 km)  → ₹37
          Zone 5 (9–12 km) → ₹47
          Zone 6 (12–15km) → ₹51
          Zone 7 (15–18km) → ₹56
          Zone 8 (18–21km) → ₹61
          Zone 9 (>21 km)  → ₹69

        The model achieves MAE = ₹0.00 and R² = 1.0 on training data
        because metro fares are a piecewise-constant step function,
        which Decision Trees model perfectly when trained with
        boundary-covering sample points.

        Args:
            distance_km (float): trip distance in km

        Returns:
            int: fare in rupees
        """
        # Clamp to a valid positive distance
        distance_km = max(0.1, float(distance_km))

        # sklearn needs a 2D array: [[distance]]
        X_input = np.array([[distance_km]])

        # Decision Tree prediction → float like 37.0, convert to int
        predicted_fare = int(round(self.fare_model.predict(X_input)[0]))

        return predicted_fare

    def get_fare_zone(self, distance_km):
        """
        Return the zone number (1–9) for a given distance.
        Zone 9 covers all distances above 21 km.
        """
        if distance_km <= 2:   return 1
        if distance_km <= 4:   return 2
        if distance_km <= 6:   return 3
        if distance_km <= 9:   return 4
        if distance_km <= 12:  return 5
        if distance_km <= 15:  return 6
        if distance_km <= 18:  return 7
        if distance_km <= 21:  return 8
        return 9  # > 21 km → Zone 9 → ₹69

    def get_dt_model_info(self):
        """
        Return human-readable Decision Tree rules and metrics.
        Useful for debugging or displaying model info in UI.
        """
        rules = export_text(self.fare_model, feature_names=['distance_km'])

        # Calculate metrics on training data
        y_pred = self.fare_model.predict(self._zone_mid_kms)
        mae = float(np.mean(np.abs(self._zone_fares - y_pred)))
        mse = float(np.mean((self._zone_fares - y_pred) ** 2))

        ss_res = np.sum((self._zone_fares - y_pred) ** 2)
        ss_tot = np.sum((self._zone_fares - np.mean(self._zone_fares)) ** 2)
        r2 = float(1 - (ss_res / ss_tot)) if ss_tot != 0 else 1.0

        return {
            "model_type"   : "Decision Tree Regressor",
            "max_depth"    : self.fare_model.get_depth(),
            "n_leaves"     : self.fare_model.get_n_leaves(),
            "n_nodes"      : self.fare_model.tree_.node_count,
            "mae"          : round(mae, 4),
            "mse"          : round(mse, 4),
            "r2_score"     : round(r2, 4),
            "tree_rules"   : rules,
            "training_data": {
                "X": self._zone_mid_kms.flatten().tolist(),
                "y": self._zone_fares.tolist()
            }
        }
    # ─────────────────────────────────────────────────────────────────────────

    def _initialize_hyderabad_metro(self):
        red_line = [
            ('Miyapur', 'JNTU College', 3, 1.0),
            ('JNTU College', 'KPHB Colony', 2, 0.8),
            ('KPHB Colony', 'Kukatpally', 2, 0.9),
            ('Kukatpally', 'Dr. B R Ambedkar Balanagar', 3, 1.2),
            ('Dr. B R Ambedkar Balanagar', 'Moosapet', 2, 1.0),
            ('Moosapet', 'Bharath Nagar', 2, 0.8),
            ('Bharath Nagar', 'Erragadda', 2, 0.9),
            ('Erragadda', 'ESI Hospital', 2, 0.8),
            ('ESI Hospital', 'S R Nagar', 3, 1.1),
            ('S R Nagar', 'Ameerpet', 2, 0.9),
            ('Ameerpet', 'Punjagutta', 2, 1.0),
            ('Punjagutta', 'Irrum Manzil', 2, 0.8),
            ('Irrum Manzil', 'Khairatabad', 2, 0.7),
            ('Khairatabad', 'Lakdikapul', 2, 0.8),
            ('Lakdikapul', 'Assembly', 2, 0.9),
            ('Assembly', 'Nampally', 2, 0.8),
            ('Nampally', 'Gandhi Bhavan', 2, 1.0),
            ('Gandhi Bhavan', 'Osmania Medical College', 2, 0.8),
            ('Osmania Medical College', 'MG Bus Station', 2, 0.9),
            ('MG Bus Station', 'Malakpet', 3, 1.3),
            ('Malakpet', 'New Market', 2, 0.8),
            ('New Market', 'Musarambagh', 2, 0.9),
            ('Musarambagh', 'Dilsukhnagar', 2, 1.0),
            ('Dilsukhnagar', 'Chaitanyapuri', 3, 1.2),
            ('Chaitanyapuri', 'Victoria Memorial', 2, 0.8),
            ('Victoria Memorial', 'LB Nagar', 2, 0.9),
        ]

        blue_line = [
            ('Nagole', 'Uppal', 3, 1.3),
            ('Uppal', 'Stadium', 2, 1.0),
            ('Stadium', 'NGRI', 2, 0.8),
            ('NGRI', 'Habsiguda', 2, 0.9),
            ('Habsiguda', 'Tarnaka', 2, 0.8),
            ('Tarnaka', 'Mettuguda', 2, 0.9),
            ('Mettuguda', 'Secunderabad East', 2, 0.8),
            ('Secunderabad East', 'Parade Ground', 2, 1.0),
            ('Parade Ground', 'Paradise', 2, 0.9),
            ('Paradise', 'Rasool Pura', 2, 0.8),
            ('Rasool Pura', 'Prakash Nagar', 2, 0.9),
            ('Prakash Nagar', 'Begumpet', 2, 1.0),
            ('Begumpet', 'Ameerpet', 2, 0.8),
            ('Ameerpet', 'Madhura Nagar', 2, 0.9),
            ('Madhura Nagar', 'Yousufguda', 2, 1.0),
            ('Yousufguda', 'Jubilee Hills Check Post', 3, 1.3),
            ('Jubilee Hills Check Post', 'Peddamma Gudi', 2, 0.9),
            ('Peddamma Gudi', 'Madhapur', 2, 1.0),
            ('Madhapur', 'Durgam Cheruvu', 3, 1.4),
            ('Durgam Cheruvu', 'Hitec City', 2, 1.1),
            ('Hitec City', 'Raidurg', 2, 1.0),
        ]

        green_line = [
            ('JBS', 'Parade Ground', 2, 0.8),
            ('Parade Ground', 'Secunderabad West', 2, 0.9),
            ('Secunderabad West', 'Gandhi Hospital', 2, 1.0),
            ('Gandhi Hospital', 'Musheerabad', 2, 0.8),
            ('Musheerabad', 'RTC X Roads', 2, 0.9),
            ('RTC X Roads', 'Chikkadpally', 2, 0.8),
            ('Chikkadpally', 'Narayanguda', 2, 0.9),
            ('Narayanguda', 'Sultan Bazar', 2, 0.8),
            ('Sultan Bazar', 'MG Bus Station', 2, 1.0),
        ]

        self._add_line_stations(red_line, 'Red')
        self._add_line_stations(blue_line, 'Blue')
        self._add_line_stations(green_line, 'Green')

    def _add_line_stations(self, connections, line_name):
        for station1, station2, time, distance in connections:
            self._add_edge(station1, station2, time, distance)

            if station1 not in self.station_lines:
                self.station_lines[station1] = []
            if line_name not in self.station_lines[station1]:
                self.station_lines[station1].append(line_name)

            if station2 not in self.station_lines:
                self.station_lines[station2] = []
            if line_name not in self.station_lines[station2]:
                self.station_lines[station2].append(line_name)

    def _add_edge(self, station1, station2, time, distance):
        if station1 not in self.graph:
            self.graph[station1] = []
            self.distances_graph[station1] = []
        if station2 not in self.graph:
            self.graph[station2] = []
            self.distances_graph[station2] = []

        self.graph[station1].append((station2, time))
        self.graph[station2].append((station1, time))

        self.distances_graph[station1].append((station2, distance))
        self.distances_graph[station2].append((station1, distance))

    def _get_station_line(self, current_station, next_station):
        current_lines = set(self.station_lines.get(current_station, []))
        next_lines    = set(self.station_lines.get(next_station, []))
        common_lines  = current_lines & next_lines
        if common_lines:
            return list(common_lines)[0]
        return 'Unknown'

    def calculate_total_distance(self, path):
        total_distance = 0
        for i in range(len(path) - 1):
            current      = path[i]
            next_station = path[i + 1]
            for neighbor, distance in self.distances_graph[current]:
                if neighbor == next_station:
                    total_distance += distance
                    break
        return round(total_distance, 1)

    def dijkstra(self, source, destination):
        if source not in self.graph:
            return {"error": f"Source '{source}' not found"}
        if destination not in self.graph:
            return {"error": f"Destination '{destination}' not found"}

        distances    = {station: float('inf') for station in self.graph}
        predecessors = {station: None         for station in self.graph}
        distances[source] = 0

        priority_queue = [(0, source)]
        visited = set()

        while priority_queue:
            current_distance, current_station = heapq.heappop(priority_queue)

            if current_station in visited:
                continue
            visited.add(current_station)

            if current_station == destination:
                break
            if current_distance > distances[current_station]:
                continue

            for neighbor, travel_time in self.graph[current_station]:
                if neighbor in visited:
                    continue
                new_distance = current_distance + travel_time
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    predecessors[neighbor] = current_station
                    heapq.heappush(priority_queue, (new_distance, neighbor))

        if distances[destination] == float('inf'):
            return {"error": f"No path between '{source}' and '{destination}'"}

        # Reconstruct path
        path    = []
        current = destination
        while current is not None:
            path.append(current)
            current = predecessors[current]
        path.reverse()

        total_distance_km = self.calculate_total_distance(path)

        # ── Decision Tree fare prediction ──────────────────────────────────
        fare      = self.calculate_fare(total_distance_km)
        fare_zone = self.get_fare_zone(total_distance_km)
        # ──────────────────────────────────────────────────────────────────

        path_with_lines = []
        for i, station in enumerate(path):
            station_info = {
                'name' : station,
                'lines': self.station_lines.get(station, ['Unknown'])
            }

            if i < len(path) - 1:
                next_station = path[i + 1]
                current_line = self._get_station_line(station, next_station)
                station_info['current_line'] = current_line

                if i > 0:
                    prev_station = path[i - 1]
                    prev_line    = self._get_station_line(prev_station, station)
                    if prev_line != current_line:
                        station_info['change_line'] = True
                        station_info['from_line']   = prev_line
                        station_info['to_line']     = current_line

            path_with_lines.append(station_info)

        return {
            "success"      : True,
            "path"         : path_with_lines,
            "total_time"   : int(distances[destination]),
            "num_stations" : len(path),
            "fare"         : fare,
            "fare_zone"    : fare_zone,
            "distance_km"  : total_distance_km,
            "model_used"   : "Decision Tree Regressor (FFC Revised Fares)"
        }

    def get_all_stations(self):
        return sorted(self.graph.keys())


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    metro = HyderabadMetroAnalytics()

    print("=" * 55)
    print("  Fare Model Verification")
    print("=" * 55)
    test_distances = [1.0, 2.0, 3.0, 5.0, 7.5, 10.5, 13.5, 16.5, 19.5, 22.5, 25.5, 30.0]
    expected_fares = [11, 11,  17,  28,  37,  47,   51,   56,   61,   69,   69,   69]
    all_pass = True
    for dist, expected in zip(test_distances, expected_fares):
        predicted = metro.calculate_fare(dist)
        status = "✓" if predicted == expected else "✗ FAIL"
        if predicted != expected:
            all_pass = False
        print(f"  {dist:5.1f} km → predicted ₹{predicted:2d}  expected ₹{expected:2d}  {status}")

    print()
    print("All fare tests passed!" if all_pass else "Some fare tests FAILED.")

    print()
    print("=" * 55)
    print("  Route Tests")
    print("=" * 55)

    routes = [
        ("LB Nagar", "Hitec City"),
        ("LB Nagar", "Miyapur"),
        ("Miyapur", "Raidurg"),
        ("Nagole", "Raidurg"),
    ]
    for src, dst in routes:
        result = metro.dijkstra(src, dst)
        if result.get("success"):
            print(f"  {src} → {dst}")
            print(f"    Distance : {result['distance_km']} km")
            print(f"    Zone     : {result['fare_zone']}")
            print(f"    Fare     : ₹{result['fare']}")
            print(f"    Time     : {result['total_time']} min")
            print(f"    Stations : {result['num_stations']}")
            print()
        else:
            print(f"  ERROR: {result['error']}")
