"""
AI Disruption Prediction Engine
Uses machine learning to predict supply chain disruptions
"""

import numpy as np
import random
import math
from datetime import datetime, timedelta


class DisruptionPredictor:
    """
    ML-based disruption prediction model.
    Uses feature engineering and ensemble scoring for predictions.
    """

    def __init__(self):
        self.feature_weights = {
            "weather_severity": 0.25,
            "traffic_density": 0.20,
            "historical_delay_rate": 0.15,
            "distance_factor": 0.10,
            "seasonal_factor": 0.10,
            "hub_congestion": 0.10,
            "cargo_sensitivity": 0.05,
            "carrier_reliability": 0.05,
        }

        # Simulated trained model parameters
        self.carrier_scores = {}
        self.route_history = {}
        self._init_model()

    def _init_model(self):
        """Initialize model with simulated training data"""
        carriers = [
            "Maersk Line", "MSC", "CMA CGM", "COSCO", "Hapag-Lloyd",
            "ONE", "Evergreen", "Yang Ming", "ZIM", "HMM"
        ]
        for carrier in carriers:
            self.carrier_scores[carrier] = random.uniform(0.7, 0.98)

    def predict_disruption(self, shipment, weather_data=None, route_data=None):
        """
        Predict disruption probability for a shipment.

        Returns:
            dict: Prediction results including probability, contributing factors, etc.
        """
        features = self._extract_features(shipment, weather_data, route_data)

        # Weighted scoring
        risk_score = 0
        factor_contributions = {}

        for feature, weight in self.feature_weights.items():
            value = features.get(feature, 0)
            contribution = value * weight
            risk_score += contribution
            factor_contributions[feature] = round(contribution * 100, 2)

        risk_score = min(1.0, max(0.0, risk_score))

        # Determine risk level
        if risk_score < 0.25:
            risk_level = "low"
            action = "Monitor"
        elif risk_score < 0.5:
            risk_level = "medium"
            action = "Review route alternatives"
        elif risk_score < 0.75:
            risk_level = "high"
            action = "Activate contingency plan"
        else:
            risk_level = "critical"
            action = "Immediate rerouting required"

        # Generate prediction confidence
        confidence = round(random.uniform(0.75, 0.95), 2)

        # Estimated delay if disruption occurs
        base_delay = shipment.get("eta_days", 5) * 24  # hours
        estimated_delay = round(base_delay * risk_score * random.uniform(0.2, 0.5), 1)

        return {
            "shipment_id": shipment["id"],
            "risk_score": round(risk_score * 100, 1),
            "risk_level": risk_level,
            "confidence": confidence,
            "recommended_action": action,
            "estimated_delay_hours": estimated_delay,
            "factor_contributions": factor_contributions,
            "top_risk_factors": self._get_top_factors(factor_contributions),
            "prediction_time": datetime.now().isoformat(),
        }

    def _extract_features(self, shipment, weather_data=None, route_data=None):
        """Extract features from shipment and environmental data"""
        features = {}

        # Weather severity (0-1)
        if weather_data:
            features["weather_severity"] = weather_data.get("severity", 0) / 4
        else:
            features["weather_severity"] = random.uniform(0, 0.6)

        # Traffic density (0-1)
        features["traffic_density"] = random.uniform(0.1, 0.8)

        # Historical delay rate for this route
        features["historical_delay_rate"] = random.uniform(0.05, 0.4)

        # Distance factor - longer routes have more risk
        distance = route_data.get("distance_km", 5000) if route_data else 5000
        features["distance_factor"] = min(1.0, distance / 20000)

        # Seasonal factor
        month = datetime.now().month
        seasonal = 0.3 + 0.2 * math.sin((month - 3) / 12 * 2 * math.pi)
        features["seasonal_factor"] = max(0, min(1, seasonal))

        # Hub congestion
        progress = shipment.get("progress", 50)
        if progress < 20 or progress > 80:
            features["hub_congestion"] = random.uniform(0.3, 0.8)
        else:
            features["hub_congestion"] = random.uniform(0.1, 0.4)

        # Cargo sensitivity
        sensitive_cargo = ["Pharmaceuticals", "Food & Perishables", "Medical Supplies", "Electronics"]
        if shipment.get("cargo_type") in sensitive_cargo:
            features["cargo_sensitivity"] = random.uniform(0.5, 0.9)
        else:
            features["cargo_sensitivity"] = random.uniform(0.1, 0.4)

        # Carrier reliability
        carrier = shipment.get("carrier", "Unknown")
        features["carrier_reliability"] = 1 - self.carrier_scores.get(carrier, 0.8)

        return features

    def _get_top_factors(self, contributions):
        """Get top 3 contributing risk factors"""
        sorted_factors = sorted(contributions.items(), key=lambda x: x[1], reverse=True)
        return [
            {"factor": f[0].replace("_", " ").title(), "contribution": f[1]}
            for f in sorted_factors[:3]
        ]

    def batch_predict(self, shipments):
        """Predict disruptions for multiple shipments"""
        predictions = []
        for shipment in shipments:
            pred = self.predict_disruption(shipment)
            predictions.append(pred)
        return predictions

    def get_network_risk_summary(self, predictions):
        """Generate a network-wide risk summary from predictions"""
        if not predictions:
            return {"overall_risk": 0, "risk_distribution": {}}

        scores = [p["risk_score"] for p in predictions]

        risk_dist = {
            "low": sum(1 for s in scores if s < 25),
            "medium": sum(1 for s in scores if 25 <= s < 50),
            "high": sum(1 for s in scores if 50 <= s < 75),
            "critical": sum(1 for s in scores if s >= 75),
        }

        return {
            "overall_risk": round(np.mean(scores), 1),
            "max_risk": round(max(scores), 1),
            "min_risk": round(min(scores), 1),
            "std_risk": round(float(np.std(scores)), 1),
            "risk_distribution": risk_dist,
            "high_risk_count": risk_dist["high"] + risk_dist["critical"],
            "timestamp": datetime.now().isoformat(),
        }
