from flask import Flask, render_template, request, jsonify
import os
from metro_logic import HyderabadMetroAnalytics

# Get absolute base directory
base_dir = os.path.abspath(os.path.dirname(__file__))

# Force Flask to use correct folders
app = Flask(
    __name__,
    template_folder=os.path.join(base_dir, "templates"),
    static_folder=os.path.join(base_dir, "static")
)

# Create ONE metro system object
metro = HyderabadMetroAnalytics()


@app.route("/")
def home():
    return render_template("index.html")


# Get all stations
@app.route("/get_stations")
def get_stations():
    stations = metro.get_all_stations()
    return jsonify(stations)


# Find route
@app.route("/find_route", methods=["POST"])
def find_route():
    data = request.get_json()
    source = data.get("source")
    destination = data.get("destination")

    result = metro.dijkstra(source, destination)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)