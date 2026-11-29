from flask import Flask, jsonify, render_template, request
import json, os
from rules import evaluate
from ai_model import predict_failure

app = Flask(__name__)
DATA_FILE = "data/sensors.json"
LOG_FILE = "data/maintenance_log.json"
PLANTS_FILE = "data/plants.json"

def load_sensors():
    if not os.path.exists(DATA_FILE):
        os.makedirs("data", exist_ok=True)
        default_data = {
            "plant": "Karachi Textile ETP",
            "sensors": {
                "ph": 7.0,
                "flow_rate_m3h": 45.2,
                "membrane_pressure_bar": 1.8,
                "pump_status": "ON",
                "turbidity_ntu": 12.4
            }
        }
        with open(DATA_FILE, "w") as f:
            json.dump(default_data, f, indent=2)
    with open(DATA_FILE) as f:
        return json.load(f)

def save_sensors(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add-plant")
def add_plant():
    return render_template("add_plant.html")

@app.route("/alerts")
def alerts_page():
    return render_template("alerts.html")

@app.route("/reports")
def reports_page():
    return render_template("reports.html")

@app.route("/api/sensors")
def api_sensors():
    data = load_sensors()
    alerts = evaluate(data["sensors"])
    
    # Run the AI Engine
    ai_message = predict_failure(
        days_since_clean=45, 
        current_pressure=data["sensors"]["membrane_pressure_bar"],
        current_ph=data["sensors"]["ph"]
    )
    
    return jsonify({
        "plant": data["plant"],
        "sensors": data["sensors"],
        "alerts": alerts,
        "ai_prediction": ai_message
    })

@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = load_sensors()
    fault = request.json.get("fault")
    if fault == "membrane":
        data["sensors"]["membrane_pressure_bar"] = 3.2
    elif fault == "ph":
        data["sensors"]["ph"] = 5.2
    elif fault == "pump":
        data["sensors"]["pump_status"] = "OFF"
    elif fault == "normal":
        data["sensors"].update({
            "ph": 7.0, "flow_rate_m3h": 45.2, "membrane_pressure_bar": 1.8,
            "pump_status": "ON", "turbidity_ntu": 12.4
        })
    save_sensors(data)
    return jsonify({"ok": True, "sensors": data["sensors"], "alerts": evaluate(data["sensors"])})

@app.route("/api/acknowledge", methods=["POST"])
def acknowledge():
    alert_id = request.json.get("alert_id")
    plant_name = request.json.get("plant_name", "Unknown Plant") # <-- NEW
    
    log = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            log = json.load(f)
            
    import datetime
    log.append({
        "date": datetime.datetime.now().strftime("%d %b %Y, %H:%M"),
        "alert_id": alert_id, 
        "plant": plant_name, # <-- NEW
        "operator": "Fizza (Admin)",
        "action": "Followed SOP instructions"
    })
    
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)
        
    return jsonify({"ok": True, "acknowledged": alert_id})

@app.route("/api/get-logs")
def get_logs():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            return jsonify(json.load(f))
    return jsonify([])

@app.route("/api/save-plant", methods=["POST"])
def save_plant():
    plant_name = request.json.get("name")
    if not plant_name:
        return jsonify({"ok": False, "error": "No name provided"})
        
    # 1. Save to the list of plants
    plants = []
    if os.path.exists(PLANTS_FILE):
        with open(PLANTS_FILE) as f:
            plants = json.load(f)
    if plant_name not in plants and len(plants) < 3:
        plants.append(plant_name)
        with open(PLANTS_FILE, "w") as f:
            json.dump(plants, f, indent=2)
            
    # 2. UPDATE THE ACTIVE DASHBOARD PLANT
    data = load_sensors()
    data["plant"] = plant_name
    save_sensors(data)
        
    return jsonify({"ok": True})

@app.route("/api/save-plant", methods=["POST"])
def save_plant():
    plant_name = request.json.get("name")
    if not plant_name:
        return jsonify({"ok": False, "error": "No name provided"})
        
    # 1. Save to the list of plants
    plants = []
    if os.path.exists(PLANTS_FILE):
        with open(PLANTS_FILE) as f:
            plants = json.load(f)
            
    if plant_name not in plants and len(plants) < 3:
        plants.append(plant_name)
        with open(PLANTS_FILE, "w") as f:
            json.dump(plants, f, indent=2)
            
    # 2. UPDATE THE ACTIVE DASHBOARD PLANT
    data = load_sensors()
    data["plant"] = plant_name
    save_sensors(data)
        
    return jsonify({"ok": True})

@app.route("/api/get-plants")
def get_plants():
    if os.path.exists(PLANTS_FILE):
        with open(PLANTS_FILE) as f:
            return jsonify(json.load(f))
    return jsonify([])

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
  
