"""
Risk Assessment Engine
Comprehensive risk scoring for supply chain routes and shipments
"""

import random
import math
from datetime import datetime


class RiskEngine:
    """
    Multi-factor risk assessment engine for supply chain operations.
    Evaluates weather, geopolitical, operational, and traffic risks.
    """

    def __init__(self):
        self.risk_weights = {
            "weather": 0.30,
            "traffic": 0.25,
            "operational": 0.20,
            "geopolitical": 0.15,
            "cargo": 0.10,
        }

        # Regional risk baselines
        self.regional_risks = {
            "Asia": {"weather": 0.3, "traffic": 0.5, "geopolitical": 0.2, "operational": 0.3},
            "Europe": {"weather": 0.2, "traffic": 0.3, "geopolitical": 0.1, "operational": 0.2},
            "North America": {"weather": 0.25, "traffic": 0.4, "geopolitical": 0.1, "operational": 0.15},
            "Middle East": {"weather": 0.15, "traffic": 0.2, "geopolitical": 0.5, "operational": 0.3},
            "South America": {"weather": 0.3, "traffic": 0.35, "geopolitical": 0.3, "operational": 0.4},
            "Africa": {"weather": 0.25, "traffic": 0.3, "geopolitical": 0.4, "operational": 0.45},
            "Oceania": {"weather": 0.35, "traffic": 0.2, "geopolitical": 0.05, "operational": 0.15},
        }

    def assess_shipment_risk(self, shipment, disruptions=None):
        """
        Comprehensive risk assessment for a single shipment.
        """
        risk_components = self._calculate_risk_components(shipment, disruptions)

        # Weighted total
        total_risk = sum(
            risk_components[k] * self.risk_weights.get(k, 0)
            for k in risk_components
        )
        total_risk = round(min(100, total_risk), 1)

        # Risk level
        if total_risk < 25:
            level = "low"
            color = "#10b981"
        elif total_risk < 50:
            level = "medium"
            color = "#f59e0b"
        elif total_risk < 75:
            level = "high"
            color = "#f97316"
        else:
            level = "critical"
            color = "#ef4444"

        # Generate recommendations
        recommendations = self._generate_recommendations(risk_components, level)

        return {
            "shipment_id": shipment["id"],
            "total_risk": total_risk,
            "risk_level": level,
            "risk_color": color,
            "components": {k: round(v, 1) for k, v in risk_components.items()},
            "recommendations": recommendations,
            "assessment_time": datetime.now().isoformat(),
        }

    def _calculate_risk_components(self, shipment, disruptions=None):
        """Calculate individual risk components"""
        components = {}

        # Weather risk
        base_weather = random.uniform(10, 50)
        if disruptions:
            weather_disruptions = [d for d in disruptions if d["type"] == "weather"]
            base_weather += len(weather_disruptions) * 15
        components["weather"] = min(100, base_weather)

        # Traffic risk
        mode_traffic = {"sea": 30, "rail": 25, "road": 45, "air": 15}
        base_traffic = mode_traffic.get(shipment.get("mode", "sea"), 30)
        base_traffic += random.uniform(-10, 20)
        if disruptions:
            traffic_disruptions = [d for d in disruptions if d["type"] == "traffic"]
            base_traffic += len(traffic_disruptions) * 20
        components["traffic"] = min(100, base_traffic)

        # Operational risk
        progress = shipment.get("progress", 50)
        base_operational = 20 + random.uniform(0, 30)
        if progress < 10 or progress > 90:
            base_operational += 15  # Higher risk at loading/unloading
        if shipment.get("status") == "delayed":
            base_operational += 25
        components["operational"] = min(100, base_operational)

        # Geopolitical risk
        components["geopolitical"] = random.uniform(5, 40)

        # Cargo risk
        high_risk_cargo = ["Pharmaceuticals", "Food & Perishables", "Chemicals", "Medical Supplies"]
        if shipment.get("cargo_type") in high_risk_cargo:
            components["cargo"] = random.uniform(40, 80)
        else:
            components["cargo"] = random.uniform(10, 35)

        return components

    def _generate_recommendations(self, components, risk_level):
        """Generate actionable recommendations based on risk"""
        recs = []

        if components.get("weather", 0) > 50:
            recs.append({
                "type": "weather",
                "action": "Consider delaying departure or rerouting to avoid severe weather",
                "priority": "high" if components["weather"] > 70 else "medium"
            })

        if components.get("traffic", 0) > 50:
            recs.append({
                "type": "traffic",
                "action": "Switch to alternative port or adjust timing to avoid congestion",
                "priority": "high" if components["traffic"] > 70 else "medium"
            })

        if components.get("operational", 0) > 50:
            recs.append({
                "type": "operational",
                "action": "Arrange backup carrier or increase monitoring frequency",
                "priority": "high" if components["operational"] > 70 else "medium"
            })

        if components.get("geopolitical", 0) > 40:
            recs.append({
                "type": "geopolitical",
                "action": "Review compliance requirements and consider alternative routes",
                "priority": "medium"
            })

        if risk_level == "critical":
            recs.insert(0, {
                "type": "critical",
                "action": "IMMEDIATE: Activate contingency plan. Consider temporary hold or emergency rerouting.",
                "priority": "critical"
            })

        if not recs:
            recs.append({
                "type": "info",
                "action": "Continue monitoring. No immediate action required.",
                "priority": "low"
            })

        return recs

    def batch_assess(self, shipments, disruptions=None):
        """Assess risk for multiple shipments"""
        assessments = []
        for shipment in shipments:
            assessment = self.assess_shipment_risk(shipment, disruptions)
            assessments.append(assessment)
        return assessments

    def get_risk_heatmap_data(self, hub_data, disruptions=None):
        """Generate risk data for geographic heatmap visualization"""
        heatmap_points = []

        for hub in hub_data:
            risk = hub.get("congestion_level", 30) + random.uniform(-10, 10)

            if disruptions:
                for d in disruptions:
                    if d.get("affected_hub") == hub["name"]:
                        impact = {"low": 10, "medium": 25, "high": 40, "critical": 60}
                        risk += impact.get(d["impact"], 15)

            risk = min(100, max(0, risk))

            heatmap_points.append({
                "name": hub["name"],
                "lat": hub["lat"],
                "lng": hub["lng"],
                "risk": round(risk, 1),
                "intensity": round(risk / 100, 2),
            })

        return heatmap_points

    def get_bottleneck_analysis(self, route_analytics, disruptions=None):
        """Identify bottlenecks in the supply chain network"""
        bottlenecks = []

        for route in route_analytics:
            score = route.get("risk_score", 0)
            if score > 40:
                severity = "critical" if score > 75 else "high" if score > 50 else "moderate"
                bottlenecks.append({
                    "route_id": route["route_id"],
                    "location": f"{route['from']} → {route['to']}",
                    "severity": severity,
                    "score": score,
                    "cause": random.choice([
                        "Port congestion",
                        "Weather disruption",
                        "Equipment shortage",
                        "Customs delays",
                        "Labor dispute",
                        "Infrastructure maintenance"
                    ]),
                    "affected_shipments": route.get("active_shipments", 0),
                    "estimated_resolution": f"{random.randint(4, 72)} hours",
                })

        bottlenecks.sort(key=lambda x: x["score"], reverse=True)
        return bottlenecks
