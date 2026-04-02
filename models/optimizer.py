"""
Route Optimization Engine
Uses graph-based algorithms to find optimal routes and alternatives
"""

import random
import math
from datetime import datetime

# Build the graph from route definitions
ROUTE_GRAPH = {
    "Shanghai": [
        {"to": "Los Angeles", "mode": "sea", "base_days": 14, "cost_per_ton": 45, "distance_km": 10500},
        {"to": "Rotterdam", "mode": "sea", "base_days": 28, "cost_per_ton": 55, "distance_km": 19500},
        {"to": "Singapore", "mode": "sea", "base_days": 5, "cost_per_ton": 25, "distance_km": 3800},
    ],
    "Singapore": [
        {"to": "Rotterdam", "mode": "sea", "base_days": 22, "cost_per_ton": 50, "distance_km": 15200},
        {"to": "Sydney", "mode": "sea", "base_days": 8, "cost_per_ton": 35, "distance_km": 6300},
        {"to": "Mumbai", "mode": "sea", "base_days": 7, "cost_per_ton": 30, "distance_km": 4600},
    ],
    "Rotterdam": [
        {"to": "London", "mode": "road", "base_days": 1, "cost_per_ton": 15, "distance_km": 570},
        {"to": "Hamburg", "mode": "road", "base_days": 1, "cost_per_ton": 12, "distance_km": 480},
    ],
    "Los Angeles": [
        {"to": "Chicago", "mode": "rail", "base_days": 3, "cost_per_ton": 20, "distance_km": 2800},
        {"to": "New York", "mode": "rail", "base_days": 5, "cost_per_ton": 28, "distance_km": 4500},
    ],
    "Dubai": [
        {"to": "Mumbai", "mode": "sea", "base_days": 3, "cost_per_ton": 20, "distance_km": 1900},
        {"to": "Rotterdam", "mode": "sea", "base_days": 15, "cost_per_ton": 42, "distance_km": 11000},
        {"to": "Istanbul", "mode": "air", "base_days": 1, "cost_per_ton": 150, "distance_km": 3000},
    ],
    "Mumbai": [
        {"to": "Singapore", "mode": "sea", "base_days": 7, "cost_per_ton": 30, "distance_km": 4600},
        {"to": "Dubai", "mode": "sea", "base_days": 3, "cost_per_ton": 20, "distance_km": 1900},
    ],
    "Hamburg": [
        {"to": "Istanbul", "mode": "rail", "base_days": 4, "cost_per_ton": 35, "distance_km": 2200},
        {"to": "London", "mode": "road", "base_days": 1, "cost_per_ton": 18, "distance_km": 940},
    ],
    "New York": [
        {"to": "London", "mode": "air", "base_days": 1, "cost_per_ton": 180, "distance_km": 5500},
        {"to": "Chicago", "mode": "rail", "base_days": 2, "cost_per_ton": 15, "distance_km": 1300},
    ],
    "Tokyo": [
        {"to": "Los Angeles", "mode": "sea", "base_days": 12, "cost_per_ton": 40, "distance_km": 8800},
        {"to": "Shanghai", "mode": "sea", "base_days": 3, "cost_per_ton": 20, "distance_km": 1800},
    ],
    "Sao Paulo": [
        {"to": "New York", "mode": "sea", "base_days": 10, "cost_per_ton": 38, "distance_km": 7700},
    ],
    "London": [
        {"to": "Hamburg", "mode": "road", "base_days": 1, "cost_per_ton": 18, "distance_km": 940},
        {"to": "Rotterdam", "mode": "road", "base_days": 1, "cost_per_ton": 15, "distance_km": 570},
    ],
    "Chicago": [
        {"to": "New York", "mode": "rail", "base_days": 2, "cost_per_ton": 15, "distance_km": 1300},
        {"to": "Los Angeles", "mode": "rail", "base_days": 3, "cost_per_ton": 20, "distance_km": 2800},
    ],
    "Sydney": [],
    "Nairobi": [
        {"to": "Dubai", "mode": "air", "base_days": 1, "cost_per_ton": 120, "distance_km": 3300},
    ],
    "Istanbul": [
        {"to": "Dubai", "mode": "air", "base_days": 1, "cost_per_ton": 150, "distance_km": 3000},
        {"to": "Rotterdam", "mode": "rail", "base_days": 5, "cost_per_ton": 40, "distance_km": 2800},
    ],
}


class RouteOptimizer:
    """
    Graph-based route optimizer using modified Dijkstra's algorithm.
    Considers time, cost, risk, and current disruptions.
    """

    def __init__(self):
        self.graph = ROUTE_GRAPH

    def find_shortest_path(self, origin, destination, weight="time", disruptions=None):
        """
        Find optimal path using Dijkstra's algorithm.

        Args:
            origin: Starting hub name
            destination: Target hub name
            weight: Optimization metric - "time", "cost", or "risk"
            disruptions: List of current disruptions to factor in

        Returns:
            dict with path details, or None if no path exists
        """
        if origin not in self.graph or destination not in self.graph:
            return None

        # Initialize distances
        distances = {node: float('inf') for node in self.graph}
        distances[origin] = 0
        predecessors = {node: None for node in self.graph}
        edge_info = {node: None for node in self.graph}
        visited = set()

        while len(visited) < len(self.graph):
            # Find unvisited node with minimum distance
            min_dist = float('inf')
            current = None
            for node in self.graph:
                if node not in visited and distances[node] < min_dist:
                    min_dist = distances[node]
                    current = node

            if current is None or current == destination:
                break

            visited.add(current)

            # Explore neighbors
            for edge in self.graph.get(current, []):
                neighbor = edge["to"]
                if neighbor in visited:
                    continue

                # Calculate edge weight
                edge_weight = self._calculate_weight(edge, weight, disruptions)

                new_dist = distances[current] + edge_weight
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    predecessors[neighbor] = current
                    edge_info[neighbor] = edge

        # Reconstruct path
        if distances[destination] == float('inf'):
            return None

        path = []
        segments = []
        current = destination
        while current is not None:
            path.append(current)
            if edge_info[current] is not None:
                segments.append({
                    "from": predecessors[current],
                    "to": current,
                    "mode": edge_info[current]["mode"],
                    "days": edge_info[current]["base_days"],
                    "cost_per_ton": edge_info[current]["cost_per_ton"],
                    "distance_km": edge_info[current]["distance_km"],
                })
            current = predecessors[current]

        path.reverse()
        segments.reverse()

        total_days = sum(s["days"] for s in segments)
        total_cost = sum(s["cost_per_ton"] for s in segments)
        total_distance = sum(s["distance_km"] for s in segments)

        return {
            "path": path,
            "segments": segments,
            "total_days": total_days,
            "total_cost_per_ton": total_cost,
            "total_distance_km": total_distance,
            "hops": len(segments),
            "modes": list(set(s["mode"] for s in segments)),
        }

    def _calculate_weight(self, edge, metric, disruptions=None):
        """Calculate edge weight based on metric and disruptions"""
        if metric == "time":
            weight = edge["base_days"]
        elif metric == "cost":
            weight = edge["cost_per_ton"]
        else:  # risk
            weight = edge["base_days"] * 0.5 + edge["cost_per_ton"] * 0.3

        # Apply disruption penalty
        if disruptions:
            for d in disruptions:
                if d.get("affected_hub") == edge["to"]:
                    impact_multiplier = {"low": 1.1, "medium": 1.3, "high": 1.6, "critical": 2.5}
                    weight *= impact_multiplier.get(d["impact"], 1.0)

        return weight

    def find_alternative_routes(self, origin, destination, disruptions=None, max_alternatives=3):
        """
        Find multiple alternative routes ranked by different criteria.
        """
        alternatives = []

        # Find optimal by time
        fastest = self.find_shortest_path(origin, destination, "time", disruptions)
        if fastest:
            fastest["optimization"] = "Fastest Route"
            fastest["priority"] = "time"
            alternatives.append(fastest)

        # Find optimal by cost
        cheapest = self.find_shortest_path(origin, destination, "cost", disruptions)
        if cheapest and (not fastest or cheapest["path"] != fastest["path"]):
            cheapest["optimization"] = "Most Economical"
            cheapest["priority"] = "cost"
            alternatives.append(cheapest)

        # Find optimal by risk
        safest = self.find_shortest_path(origin, destination, "risk", disruptions)
        if safest:
            is_unique = True
            for alt in alternatives:
                if alt["path"] == safest["path"]:
                    is_unique = False
                    break
            if is_unique:
                safest["optimization"] = "Lowest Risk"
                safest["priority"] = "risk"
                alternatives.append(safest)

        # Generate risk scores for each alternative
        for i, alt in enumerate(alternatives):
            risk_score = self._calculate_route_risk(alt, disruptions)
            alt["risk_score"] = risk_score
            alt["id"] = f"ALT-{i+1}"

            # Calculate savings comparison
            if i == 0:
                alt["time_savings"] = 0
                alt["cost_savings"] = 0
            else:
                alt["time_savings"] = alternatives[0]["total_days"] - alt["total_days"]
                alt["cost_savings"] = alternatives[0]["total_cost_per_ton"] - alt["total_cost_per_ton"]

        return alternatives

    def _calculate_route_risk(self, route, disruptions=None):
        """Calculate risk score for a route"""
        base_risk = min(100, route["total_days"] * 2 + route["hops"] * 5)

        if disruptions:
            for d in disruptions:
                for hub in route["path"]:
                    if d.get("affected_hub") == hub:
                        impact_score = {"low": 5, "medium": 15, "high": 30, "critical": 50}
                        base_risk += impact_score.get(d["impact"], 10)

        return round(min(100, base_risk + random.uniform(-5, 10)), 1)

    def optimize_shipment(self, shipment, disruptions=None):
        """
        Optimize routing for a specific shipment.
        Returns current route assessment and alternatives.
        """
        origin = shipment["origin"]
        destination = shipment["destination"]

        current_route = self.find_shortest_path(origin, destination, "time")
        alternatives = self.find_alternative_routes(origin, destination, disruptions)

        # Calculate potential savings
        if current_route and alternatives:
            best_alt = min(alternatives, key=lambda x: x.get("risk_score", 100))
            time_saving = current_route["total_days"] - best_alt["total_days"]
            cost_diff = current_route["total_cost_per_ton"] - best_alt["total_cost_per_ton"]
        else:
            time_saving = 0
            cost_diff = 0

        return {
            "shipment_id": shipment["id"],
            "origin": origin,
            "destination": destination,
            "current_route": current_route,
            "alternatives": alternatives,
            "recommendation": alternatives[0] if alternatives else None,
            "potential_time_saving_days": time_saving,
            "potential_cost_saving": cost_diff,
            "optimization_timestamp": datetime.now().isoformat(),
        }
