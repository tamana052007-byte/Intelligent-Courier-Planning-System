"""
Intelligent Courier Planning System
Algorithms: Merge Sort, 0/1 Knapsack (Dynamic Programming),
Dijkstra's Shortest Path, Nearest-Neighbor TSP Approximation.

Run:
    python courier_planner.py
    python courier_planner.py --data sample_data.json
    python courier_planner.py --benchmark

No third-party packages are required by the application.
"""
import argparse
import json
import random
import time
from pathlib import Path


def merge_sort_parcels(parcels):
    """Sort by earliest deadline, then higher priority, then parcel id."""
    if len(parcels) <= 1:
        return parcels[:]
    mid = len(parcels) // 2
    left = merge_sort_parcels(parcels[:mid])
    right = merge_sort_parcels(parcels[mid:])
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        a = (left[i]["deadline"], -left[i]["priority"], left[i]["id"])
        b = (right[j]["deadline"], -right[j]["priority"], right[j]["id"])
        if a <= b:
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    return result + left[i:] + right[j:]


def knapsack_dp(parcels, capacity):
    """
    0/1 knapsack: maximize parcel value subject to total weight <= capacity.
    Returns selected parcels, total weight, total value and the DP table.
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        weight = int(parcels[i - 1]["weight"])
        value = int(parcels[i - 1]["value"])
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if weight <= cap:
                dp[i][cap] = max(
                    dp[i][cap],
                    dp[i - 1][cap - weight] + value
                )
    selected, cap = [], capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            parcel = parcels[i - 1]
            selected.append(parcel)
            cap -= int(parcel["weight"])
    selected.reverse()
    return {
        "selected": selected,
        "total_weight": sum(int(p["weight"]) for p in selected),
        "total_value": sum(int(p["value"]) for p in selected),
        "dp_table": dp
    }


def build_graph(edges):
    """Undirected weighted graph represented by adjacency dictionaries."""
    graph = {}
    for u, v, distance in edges:
        graph.setdefault(u, {})[v] = float(distance)
        graph.setdefault(v, {})[u] = float(distance)
    return graph


def dijkstra(graph, start):
    """Return shortest distances and predecessor map from start."""
    nodes = set(graph)
    for neighbours in graph.values():
        nodes.update(neighbours)
    if start not in nodes:
        raise ValueError(f"Unknown graph node: {start}")
    unvisited = set(nodes)
    distance = {node: float("inf") for node in nodes}
    previous = {node: None for node in nodes}
    distance[start] = 0.0
    while unvisited:
        current = min(unvisited, key=lambda node: distance[node])
        if distance[current] == float("inf"):
            break
        unvisited.remove(current)
        for neighbour, cost in graph.get(current, {}).items():
            candidate = distance[current] + cost
            if candidate < distance[neighbour]:
                distance[neighbour] = candidate
                previous[neighbour] = current
    return distance, previous


def reconstruct_path(previous, destination):
    path = []
    current = destination
    while current is not None:
        path.append(current)
        current = previous[current]
    return list(reversed(path))


def nearest_neighbor_route(graph, depot, destinations):
    """
    TSP approximation: repeatedly visit the closest unvisited destination.
    Distances are Dijkstra shortest-path distances, not just direct edges.
    """
    current = depot
    remaining = set(destinations)
    route = [depot]
    total_distance = 0.0
    legs = []
    while remaining:
        distances, previous = dijkstra(graph, current)
        reachable = [node for node in remaining
                     if distances.get(node, float("inf")) < float("inf")]
        if not reachable:
            raise ValueError("Some delivery points are unreachable from the route.")
        nxt = min(reachable, key=lambda node: (distances[node], node))
        leg_distance = distances[nxt]
        legs.append({
            "from": current, "to": nxt, "distance": leg_distance,
            "path": reconstruct_path(previous, nxt)
        })
        total_distance += leg_distance
        route.append(nxt)
        remaining.remove(nxt)
        current = nxt
    # Return to depot to complete the delivery tour.
    distances, previous = dijkstra(graph, current)
    if depot not in distances or distances[depot] == float("inf"):
        raise ValueError("Depot cannot be reached from the final delivery point.")
    return_leg = {
        "from": current, "to": depot, "distance": distances[depot],
        "path": reconstruct_path(previous, depot)
    }
    legs.append(return_leg)
    total_distance += distances[depot]
    route.append(depot)
    return route, total_distance, legs


def run_system(data, show_table=True):
    parcels = data["parcels"]
    graph = build_graph(data["edges"])
    depot = data["depot"]
    capacity = int(data["vehicle_capacity"])

    t0 = time.perf_counter()
    sorted_parcels = merge_sort_parcels(parcels)
    sorting_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    packing = knapsack_dp(sorted_parcels, capacity)
    knapsack_ms = (time.perf_counter() - t0) * 1000

    # Visit only destinations belonging to selected parcels.
    destinations = sorted({p["destination"] for p in packing["selected"]})
    t0 = time.perf_counter()
    route, route_distance, legs = nearest_neighbor_route(
        graph, depot, destinations
    ) if destinations else ([depot, depot], 0.0, [])
    routing_ms = (time.perf_counter() - t0) * 1000

    result = {
        "sorted_parcels": sorted_parcels,
        "packing": packing,
        "route": route,
        "route_distance": route_distance,
        "legs": legs,
        "runtime_ms": {
            "sorting": sorting_ms,
            "knapsack": knapsack_ms,
            "routing": routing_ms
        }
    }
    if show_table:
        print_report(result, depot, capacity)
    return result


def print_report(result, depot, capacity):
    print("\\n" + "=" * 64)
    print("             INTELLIGENT COURIER PLANNING SYSTEM")
    print("=" * 64)
    print("\\n1. PARCEL PRIORITIZATION (deadline, priority)")
    for p in result["sorted_parcels"]:
        print(f"  {p['id']:>4} | deadline={p['deadline']:<5} "
              f"| priority={p['priority']} | weight={p['weight']} "
              f"| value={p['value']} | destination={p['destination']}")
    pack = result["packing"]
    print(f"\\n2. PACKING PLAN (vehicle capacity: {capacity})")
    print("  Selected:", ", ".join(p["id"] for p in pack["selected"]) or "None")
    print(f"  Total weight: {pack['total_weight']} / {capacity}")
    print(f"  Total value : {pack['total_value']}")
    print(f"  DP optimum  : {pack['dp_table'][-1][-1]}")
    print("\\n3. DELIVERY ROUTE (nearest-neighbor approximation)")
    print("  Route:", " -> ".join(result["route"]))
    for leg in result["legs"]:
        print(f"  {leg['from']} -> {leg['to']}: {leg['distance']:.1f} km "
              f"via {' -> '.join(leg['path'])}")
    print(f"  Total tour distance: {result['route_distance']:.1f} km")
    print("\\n4. COMPONENT RUNTIME")
    for name, value in result["runtime_ms"].items():
        print(f"  {name.title():<12}: {value:.4f} ms")
    print("=" * 64)


def benchmark():
    """Compare algorithm component runtimes on reproducible synthetic data."""
    rng = random.Random(42)
    sizes = [10, 20, 40, 80, 120]
    rows = []
    for n in sizes:
        parcels = []
        for i in range(n):
            parcels.append({
                "id": f"P{i:03}", "deadline": rng.randint(1, 48),
                "priority": rng.randint(1, 5), "weight": rng.randint(1, 10),
                "value": rng.randint(10, 100),
                "destination": f"C{i % 8}"
            })
        t0 = time.perf_counter()
        merge_sort_parcels(parcels)
        sort_ms = (time.perf_counter() - t0) * 1000

        # Keep capacity fixed to show how DP scales with item count.
        t0 = time.perf_counter()
        knapsack_dp(parcels, 100)
        dp_ms = (time.perf_counter() - t0) * 1000

        # Fixed small graph; increase requested stops with dataset size.
        names = ["DEPOT"] + [f"C{i}" for i in range(8)]
        edges = []
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                edges.append((names[i], names[j], rng.randint(2, 20)))
        graph = build_graph(edges)
        stops = [f"C{i}" for i in range(min(8, max(1, n // 10)))]
        t0 = time.perf_counter()
        nearest_neighbor_route(graph, "DEPOT", stops)
        route_ms = (time.perf_counter() - t0) * 1000
        rows.append((n, sort_ms, dp_ms, route_ms))
    return rows


def main():
    parser = argparse.ArgumentParser(description="Courier planning prototype")
    parser.add_argument("--data", default="sample_data.json",
                        help="Path to JSON input dataset")
    parser.add_argument("--benchmark", action="store_true",
                        help="Run runtime comparison")
    args = parser.parse_args()
    if args.benchmark:
        print("Parcel count | Merge sort ms | Knapsack DP ms | Route ms")
        for row in benchmark():
            print(f"{row[0]:12d} | {row[1]:13.4f} | "
                  f"{row[2]:14.4f} | {row[3]:8.4f}")
        return
    data_path = Path(args.data)
    if not data_path.exists():
        raise SystemExit(f"Dataset not found: {data_path.resolve()}")
    data = json.loads(data_path.read_text(encoding="utf-8"))
    run_system(data)


if __name__ == "__main__":
    main()
