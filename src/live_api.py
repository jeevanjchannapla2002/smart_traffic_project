from flask import Flask, request, jsonify
import joblib
from src.map_utils import get_road_direction

app = Flask(__name__)

# Load trained model
print("Loading ML model...")
model = joblib.load("model.pkl")
print("Model loaded!")

@app.route('/detect', methods=['POST'])
def detect():
    data = request.json

    lat = data['lat']
    lon = data['lon']
    heading = data['heading']

    # Get road direction
    road_heading = get_road_direction(lat, lon)

    if road_heading is None:
        return jsonify({"error": "Road not found"})

    # Feature preparation
    angle_diff = abs(heading - road_heading)
    angle_diff = min(angle_diff, 360 - angle_diff)

    features = [[heading, road_heading, angle_diff]]

    # Prediction
    prediction = model.predict(features)[0]

    return jsonify({
        "vehicle_heading": heading,
        "road_heading": road_heading,
        "angle_diff": angle_diff,
        "violation": bool(prediction)
    })


if __name__ == "__main__":
    app.run(debug=True)