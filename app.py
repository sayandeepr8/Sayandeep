"""
AI-Powered Supply Chain Disruption Predictor & Route Optimizer
Main Flask Application
"""

import json
import time
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request, Response

from data.simulator import SupplyChainSimulator
from models.predictor import DisruptionPredictor
from models.optimizer import RouteOptimizer
from models.risk_engine import RiskEngine

app = Flask(__name__)

# Initialize components
simulator = SupplyChainSimulator()
predictor = DisruptionPredictor()
optimizer = RouteOptimizer()
risk_engine = RiskEngine()

# Background simulation
simulation_running = True


def run_simulation():
    """Background thread for continuous simulation updates"""
    while simulation_running:
        simulator.update()
        time.sleep(3)


sim_thread = threading.Thread(target=run_simulation, daemon=True)
sim_thread.start()


@app.route("/")
def index():
    """Main dashboard page"""
    return render_template("index.html")


@app.route("/api/dashboard")
def get_dashboard():
    """Get complete dashboard data"""
    kpis = simulator.get_kpis()
    shipments = simulator.shipments
    disruptions = simulator.disruptions
    alerts = simulator.alerts
    route_analytics = simulator.get_route_analytics()
    hub_data = simulator.get_hub_data()
    predictions = simulator.get_prediction_data()
    historical = simulator.get_historical_data()

    # Run predictions on all shipments
    risk_predictions = predictor.batch_predict(shipments)
    risk_summary = predictor.get_network_risk_summary(risk_predictions)

    # Get risk assessments
    risk_assessments = risk_engine.batch_assess(shipments, disruptions)

    # Update shipments with risk scores
    for i, shipment in enumerate(shipments):
        if i < len(risk_predictions):
            shipment["risk_score"] = risk_predictions[i]["risk_score"]

    # Get bottlenecks
    bottlenecks = risk_engine.get_bottleneck_analysis(route_analytics, disruptions)

    # Get heatmap data
    heatmap = risk_engine.get_risk_heatmap_data(hub_data, disruptions)

    return jsonify({
        "kpis": kpis,
        "shipments": shipments,
        "disruptions": disruptions,
        "alerts": alerts,
        "route_analytics": route_analytics,
        "hub_data": hub_data,
        "predictions": predictions,
        "historical": historical,
        "risk_summary": risk_summary,
        "bottlenecks": bottlenecks,
        "heatmap": heatmap,
        "timestamp": datetime.now().isoformat(),
    })


@app.route("/api/shipments")
def get_shipments():
    """Get all shipments with current status"""
    return jsonify({"shipments": simulator.shipments})


@app.route("/api/shipment/<shipment_id>")
def get_shipment_detail(shipment_id):
    """Get detailed info for a specific shipment"""
    shipment = next((s for s in simulator.shipments if s["id"] == shipment_id), None)
    if not shipment:
        return jsonify({"error": "Shipment not found"}), 404

    prediction = predictor.predict_disruption(shipment)
    risk_assessment = risk_engine.assess_shipment_risk(shipment, simulator.disruptions)
    optimization = optimizer.optimize_shipment(shipment, simulator.disruptions)

    return jsonify({
        "shipment": shipment,
        "prediction": prediction,
        "risk_assessment": risk_assessment,
        "optimization": optimization,
    })


@app.route("/api/optimize", methods=["POST"])
def optimize_route():
    """Optimize route between two points"""
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination required"}), 400

    alternatives = optimizer.find_alternative_routes(
        origin, destination, simulator.disruptions
    )

    return jsonify({
        "origin": origin,
        "destination": destination,
        "alternatives": alternatives,
        "disruptions": simulator.disruptions,
        "timestamp": datetime.now().isoformat(),
    })


@app.route("/api/disruptions")
def get_disruptions():
    """Get current active disruptions"""
    return jsonify({"disruptions": simulator.disruptions})


@app.route("/api/predictions")
def get_predictions():
    """Get disruption predictions"""
    predictions = simulator.get_prediction_data()
    risk_preds = predictor.batch_predict(simulator.shipments)
    summary = predictor.get_network_risk_summary(risk_preds)

    return jsonify({
        "forecast": predictions,
        "risk_summary": summary,
        "individual_predictions": risk_preds[:10],
    })


@app.route("/api/bottlenecks")
def get_bottlenecks():
    """Get current bottleneck analysis"""
    route_analytics = simulator.get_route_analytics()
    bottlenecks = risk_engine.get_bottleneck_analysis(route_analytics, simulator.disruptions)
    return jsonify({"bottlenecks": bottlenecks})


@app.route("/api/stream")
def stream():
    """SSE endpoint for real-time updates"""
    def event_stream():
        last_tick = 0
        while True:
            if simulator.tick > last_tick:
                last_tick = simulator.tick
                kpis = simulator.get_kpis()
                data = {
                    "kpis": kpis,
                    "shipments": simulator.shipments[:10],
                    "alerts": simulator.alerts[-5:],
                    "tick": simulator.tick,
                    "timestamp": datetime.now().isoformat(),
                }
                yield f"data: {json.dumps(data)}\n\n"
            time.sleep(2)

    return Response(
        event_stream(),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)
