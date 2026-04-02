"""
Real-time Supply Chain Data Simulator
Generates realistic shipment, weather, traffic, and operational data
"""

import random
import math
import time
from datetime import datetime, timedelta


# Major global logistics hubs with coordinates
HUBS = {
    "Shanghai": {"lat": 31.2304, "lng": 121.4737, "type": "port", "region": "Asia"},
    "Singapore": {"lat": 1.3521, "lng": 103.8198, "type": "port", "region": "Asia"},
    "Rotterdam": {"lat": 51.9244, "lng": 4.4777, "type": "port", "region": "Europe"},
    "Los Angeles": {"lat": 33.9425, "lng": -118.4081, "type": "port", "region": "North America"},
    "Dubai": {"lat": 25.276987, "lng": 55.296249, "type": "hub", "region": "Middle East"},
    "Mumbai": {"lat": 19.0760, "lng": 72.8777, "type": "port", "region": "Asia"},
    "Hamburg": {"lat": 53.5511, "lng": 9.9937, "type": "port", "region": "Europe"},
    "New York": {"lat": 40.7128, "lng": -74.0060, "type": "port", "region": "North America"},
    "Tokyo": {"lat": 35.6762, "lng": 139.6503, "type": "port", "region": "Asia"},
    "Sao Paulo": {"lat": -23.5505, "lng": -46.6333, "type": "hub", "region": "South America"},
    "London": {"lat": 51.5074, "lng": -0.1278, "type": "hub", "region": "Europe"},
    "Chicago": {"lat": 41.8781, "lng": -87.6298, "type": "hub", "region": "North America"},
    "Sydney": {"lat": -33.8688, "lng": 151.2093, "type": "port", "region": "Oceania"},
    "Nairobi": {"lat": -1.2921, "lng": 36.8219, "type": "hub", "region": "Africa"},
    "Istanbul": {"lat": 41.0082, "lng": 28.9784, "type": "hub", "region": "Europe"},
}

# Route definitions between hubs
ROUTES = [
    {"id": "R001", "from": "Shanghai", "to": "Los Angeles", "mode": "sea", "base_days": 14, "distance_km": 10500},
    {"id": "R002", "from": "Shanghai", "to": "Rotterdam", "mode": "sea", "base_days": 28, "distance_km": 19500},
    {"id": "R003", "from": "Singapore", "to": "Rotterdam", "mode": "sea", "base_days": 22, "distance_km": 15200},
    {"id": "R004", "from": "Rotterdam", "to": "London", "mode": "road", "base_days": 1, "distance_km": 570},
    {"id": "R005", "from": "Los Angeles", "to": "Chicago", "mode": "rail", "base_days": 3, "distance_km": 2800},
    {"id": "R006", "from": "Los Angeles", "to": "New York", "mode": "rail", "base_days": 5, "distance_km": 4500},
    {"id": "R007", "from": "Dubai", "to": "Mumbai", "mode": "sea", "base_days": 3, "distance_km": 1900},
    {"id": "R008", "from": "Dubai", "to": "Rotterdam", "mode": "sea", "base_days": 15, "distance_km": 11000},
    {"id": "R009", "from": "Mumbai", "to": "Singapore", "mode": "sea", "base_days": 7, "distance_km": 4600},
    {"id": "R010", "from": "Hamburg", "to": "Istanbul", "mode": "rail", "base_days": 4, "distance_km": 2200},
    {"id": "R011", "from": "Tokyo", "to": "Los Angeles", "mode": "sea", "base_days": 12, "distance_km": 8800},
    {"id": "R012", "from": "Shanghai", "to": "Singapore", "mode": "sea", "base_days": 5, "distance_km": 3800},
    {"id": "R013", "from": "New York", "to": "London", "mode": "air", "base_days": 1, "distance_km": 5500},
    {"id": "R014", "from": "Singapore", "to": "Sydney", "mode": "sea", "base_days": 8, "distance_km": 6300},
    {"id": "R015", "from": "Sao Paulo", "to": "New York", "mode": "sea", "base_days": 10, "distance_km": 7700},
    {"id": "R016", "from": "Nairobi", "to": "Dubai", "mode": "air", "base_days": 1, "distance_km": 3300},
    {"id": "R017", "from": "Chicago", "to": "New York", "mode": "rail", "base_days": 2, "distance_km": 1300},
    {"id": "R018", "from": "London", "to": "Hamburg", "mode": "road", "base_days": 1, "distance_km": 940},
    {"id": "R019", "from": "Mumbai", "to": "Dubai", "mode": "sea", "base_days": 3, "distance_km": 1900},
    {"id": "R020", "from": "Istanbul", "to": "Dubai", "mode": "air", "base_days": 1, "distance_km": 3000},
]

# Weather condition types
WEATHER_CONDITIONS = [
    {"type": "clear", "severity": 0, "delay_factor": 0},
    {"type": "rain", "severity": 1, "delay_factor": 0.1},
    {"type": "heavy_rain", "severity": 2, "delay_factor": 0.25},
    {"type": "storm", "severity": 3, "delay_factor": 0.5},
    {"type": "typhoon", "severity": 4, "delay_factor": 1.0},
    {"type": "fog", "severity": 2, "delay_factor": 0.3},
    {"type": "snow", "severity": 2, "delay_factor": 0.35},
    {"type": "blizzard", "severity": 4, "delay_factor": 0.9},
    {"type": "heatwave", "severity": 1, "delay_factor": 0.05},
]

CARGO_TYPES = [
    "Electronics", "Automotive Parts", "Pharmaceuticals", "Textiles",
    "Machinery", "Food & Perishables", "Chemicals", "Consumer Goods",
    "Raw Materials", "Medical Supplies"
]

CARRIERS = [
    "Maersk Line", "MSC", "CMA CGM", "COSCO", "Hapag-Lloyd",
    "ONE", "Evergreen", "Yang Ming", "ZIM", "HMM"
]


class SupplyChainSimulator:
    """Simulates a real-time supply chain with disruptions"""

    def __init__(self):
        self.shipments = []
        self.disruptions = []
        self.alerts = []
        self.tick = 0
        self._init_shipments()
        self._init_disruptions()

    def _init_shipments(self):
        """Create initial shipments with various statuses"""
        statuses = ["in_transit", "in_transit", "in_transit", "delayed", "at_hub", "in_transit", "delivered"]
        for i in range(25):
            route = random.choice(ROUTES)
            origin = HUBS[route["from"]]
            dest = HUBS[route["to"]]
            progress = random.uniform(0.05, 0.95)
            status = random.choice(statuses)

            # Interpolate current position
            current_lat = origin["lat"] + (dest["lat"] - origin["lat"]) * progress
            current_lng = origin["lng"] + (dest["lng"] - origin["lng"]) * progress
            # Add some randomness to path
            current_lat += random.uniform(-2, 2)
            current_lng += random.uniform(-2, 2)

            delay_hours = 0
            if status == "delayed":
                delay_hours = random.randint(4, 72)

            eta_days = route["base_days"] * (1 - progress) + (delay_hours / 24)

            shipment = {
                "id": f"SHP-{1000 + i}",
                "route_id": route["id"],
                "origin": route["from"],
                "destination": route["to"],
                "mode": route["mode"],
                "cargo_type": random.choice(CARGO_TYPES),
                "carrier": random.choice(CARRIERS),
                "weight_tons": round(random.uniform(5, 500), 1),
                "value_usd": round(random.uniform(50000, 5000000), 2),
                "status": status,
                "progress": round(progress * 100, 1),
                "current_lat": round(current_lat, 4),
                "current_lng": round(current_lng, 4),
                "delay_hours": delay_hours,
                "eta_days": round(eta_days, 1),
                "risk_score": 0,
                "departure_date": (datetime.now() - timedelta(days=int(route["base_days"] * progress))).isoformat(),
                "expected_arrival": (datetime.now() + timedelta(days=eta_days)).isoformat(),
                "temperature": round(random.uniform(-5, 35), 1) if random.random() > 0.5 else None,
                "humidity": round(random.uniform(30, 95), 1) if random.random() > 0.5 else None,
            }
            self.shipments.append(shipment)

    def _init_disruptions(self):
        """Create active disruptions across the network"""
        disruption_types = [
            {"type": "weather", "desc": "Severe storm system", "impact": "high"},
            {"type": "weather", "desc": "Typhoon warning", "impact": "critical"},
            {"type": "traffic", "desc": "Port congestion", "impact": "medium"},
            {"type": "traffic", "desc": "Canal blockage", "impact": "critical"},
            {"type": "operational", "desc": "Labor strike", "impact": "high"},
            {"type": "operational", "desc": "Equipment failure", "impact": "medium"},
            {"type": "weather", "desc": "Dense fog advisory", "impact": "low"},
            {"type": "geopolitical", "desc": "Trade restrictions", "impact": "medium"},
        ]

        for i in range(6):
            d = random.choice(disruption_types)
            affected_route = random.choice(ROUTES)
            hub = HUBS[random.choice([affected_route["from"], affected_route["to"]])]

            self.disruptions.append({
                "id": f"DIS-{200 + i}",
                "type": d["type"],
                "description": d["desc"],
                "impact": d["impact"],
                "affected_route": affected_route["id"],
                "affected_hub": affected_route["from"] if random.random() > 0.5 else affected_route["to"],
                "lat": hub["lat"] + random.uniform(-3, 3),
                "lng": hub["lng"] + random.uniform(-3, 3),
                "radius_km": random.randint(100, 1000),
                "start_time": (datetime.now() - timedelta(hours=random.randint(1, 48))).isoformat(),
                "estimated_duration_hours": random.randint(6, 96),
                "probability": round(random.uniform(0.5, 0.98), 2),
            })

    def update(self):
        """Advance the simulation by one tick"""
        self.tick += 1

        for shipment in self.shipments:
            if shipment["status"] == "delivered":
                continue

            # Progress movement
            speed = random.uniform(0.1, 0.5)
            if shipment["status"] == "delayed":
                speed *= 0.2
                if random.random() > 0.85:
                    shipment["status"] = "in_transit"
                    shipment["delay_hours"] = max(0, shipment["delay_hours"] - random.randint(1, 4))

            shipment["progress"] = min(100, shipment["progress"] + speed)

            # Update position
            route = next((r for r in ROUTES if r["id"] == shipment["route_id"]), None)
            if route:
                origin = HUBS[route["from"]]
                dest = HUBS[route["to"]]
                p = shipment["progress"] / 100
                shipment["current_lat"] = round(origin["lat"] + (dest["lat"] - origin["lat"]) * p + random.uniform(-0.5, 0.5), 4)
                shipment["current_lng"] = round(origin["lng"] + (dest["lng"] - origin["lng"]) * p + random.uniform(-0.5, 0.5), 4)
                shipment["eta_days"] = round(route["base_days"] * (1 - p) + shipment["delay_hours"] / 24, 1)

            # Random disruption events
            if random.random() > 0.95 and shipment["status"] == "in_transit":
                shipment["status"] = "delayed"
                shipment["delay_hours"] += random.randint(2, 12)
                self.alerts.append({
                    "id": f"ALT-{self.tick}-{shipment['id']}",
                    "shipment_id": shipment["id"],
                    "type": random.choice(["weather", "traffic", "operational"]),
                    "message": f"Disruption detected for {shipment['id']} on route {shipment['origin']} → {shipment['destination']}",
                    "severity": random.choice(["warning", "critical", "info"]),
                    "timestamp": datetime.now().isoformat(),
                })

            if shipment["progress"] >= 99:
                shipment["status"] = "delivered"
                shipment["progress"] = 100

        # Update disruptions
        for d in self.disruptions:
            d["probability"] = round(max(0.1, min(0.99, d["probability"] + random.uniform(-0.05, 0.05))), 2)

        # Keep only recent alerts
        self.alerts = self.alerts[-20:]

    def get_kpis(self):
        """Calculate key performance indicators"""
        total = len(self.shipments)
        in_transit = sum(1 for s in self.shipments if s["status"] == "in_transit")
        delayed = sum(1 for s in self.shipments if s["status"] == "delayed")
        delivered = sum(1 for s in self.shipments if s["status"] == "delivered")
        at_hub = sum(1 for s in self.shipments if s["status"] == "at_hub")

        total_value = sum(s["value_usd"] for s in self.shipments)
        at_risk_value = sum(s["value_usd"] for s in self.shipments if s["status"] == "delayed")

        avg_delay = 0
        delayed_ships = [s for s in self.shipments if s["delay_hours"] > 0]
        if delayed_ships:
            avg_delay = round(sum(s["delay_hours"] for s in delayed_ships) / len(delayed_ships), 1)

        on_time_rate = round(((total - delayed) / total) * 100, 1) if total > 0 else 100

        active_disruptions = len(self.disruptions)
        critical_disruptions = sum(1 for d in self.disruptions if d["impact"] == "critical")

        return {
            "total_shipments": total,
            "in_transit": in_transit,
            "delayed": delayed,
            "delivered": delivered,
            "at_hub": at_hub,
            "on_time_rate": on_time_rate,
            "avg_delay_hours": avg_delay,
            "total_value": round(total_value, 2),
            "at_risk_value": round(at_risk_value, 2),
            "active_disruptions": active_disruptions,
            "critical_disruptions": critical_disruptions,
            "network_health": round(max(0, 100 - (delayed / max(total, 1)) * 100 - critical_disruptions * 10), 1),
        }

    def get_route_analytics(self):
        """Get analytics data for routes"""
        analytics = []
        for route in ROUTES:
            ships_on_route = [s for s in self.shipments if s["route_id"] == route["id"]]
            disruptions_on_route = [d for d in self.disruptions if d["affected_route"] == route["id"]]

            total_delay = sum(s["delay_hours"] for s in ships_on_route)
            avg_progress = sum(s["progress"] for s in ships_on_route) / max(len(ships_on_route), 1)

            risk = 0
            risk += len(disruptions_on_route) * 20
            risk += min(total_delay, 50)
            risk = min(100, risk)

            if risk < 25:
                risk_level = "low"
            elif risk < 50:
                risk_level = "medium"
            elif risk < 75:
                risk_level = "high"
            else:
                risk_level = "critical"

            analytics.append({
                "route_id": route["id"],
                "from": route["from"],
                "to": route["to"],
                "mode": route["mode"],
                "base_days": route["base_days"],
                "distance_km": route["distance_km"],
                "active_shipments": len(ships_on_route),
                "total_delay_hours": total_delay,
                "avg_progress": round(avg_progress, 1),
                "risk_score": round(risk, 1),
                "risk_level": risk_level,
                "disruptions": len(disruptions_on_route),
                "origin_lat": HUBS[route["from"]]["lat"],
                "origin_lng": HUBS[route["from"]]["lng"],
                "dest_lat": HUBS[route["to"]]["lat"],
                "dest_lng": HUBS[route["to"]]["lng"],
            })
        return analytics

    def get_hub_data(self):
        """Get data for all hubs"""
        hub_data = []
        for name, info in HUBS.items():
            ships_at_hub = sum(1 for s in self.shipments if s["origin"] == name or s["destination"] == name)
            disruptions_near = sum(1 for d in self.disruptions if d["affected_hub"] == name)

            congestion = min(100, ships_at_hub * 15 + disruptions_near * 25 + random.randint(0, 20))

            hub_data.append({
                "name": name,
                "lat": info["lat"],
                "lng": info["lng"],
                "type": info["type"],
                "region": info["region"],
                "active_shipments": ships_at_hub,
                "congestion_level": congestion,
                "disruptions": disruptions_near,
                "throughput": random.randint(50, 300),
            })
        return hub_data

    def get_prediction_data(self):
        """Generate prediction time-series data"""
        now = datetime.now()
        predictions = []
        for i in range(24):
            hour = now + timedelta(hours=i)
            # Simulated prediction curve
            base_risk = 30 + 15 * math.sin(i / 6 * math.pi)
            weather_risk = random.uniform(0, 20)
            traffic_risk = random.uniform(0, 15)
            op_risk = random.uniform(0, 10)

            predictions.append({
                "hour": hour.strftime("%H:%M"),
                "timestamp": hour.isoformat(),
                "overall_risk": round(min(100, base_risk + weather_risk * 0.3 + traffic_risk * 0.2), 1),
                "weather_risk": round(weather_risk + base_risk * 0.3, 1),
                "traffic_risk": round(traffic_risk + base_risk * 0.2, 1),
                "operational_risk": round(op_risk + base_risk * 0.15, 1),
                "predicted_delays": random.randint(0, 5),
                "confidence": round(random.uniform(0.7, 0.95), 2),
            })
        return predictions

    def get_historical_data(self):
        """Generate historical performance data for charts"""
        data = []
        now = datetime.now()
        for i in range(30):
            day = now - timedelta(days=29 - i)
            data.append({
                "date": day.strftime("%b %d"),
                "on_time_rate": round(random.uniform(78, 98), 1),
                "total_shipments": random.randint(15, 40),
                "disruptions": random.randint(0, 5),
                "avg_delay": round(random.uniform(2, 24), 1),
                "cost_impact": round(random.uniform(1000, 50000), 2),
            })
        return data
