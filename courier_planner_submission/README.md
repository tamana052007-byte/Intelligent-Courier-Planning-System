# Intelligent Courier Planning System

An integrated Python prototype that simulates an intelligent courier dispatch workflow using:
- **Merge Sort** for parcel prioritization
- **0/1 Knapsack Dynamic Programming** for capacity-constrained parcel selection
- **Dijkstra's Algorithm** for shortest paths on a weighted graph
- **Nearest-Neighbor TSP Approximation** for an ordered delivery tour
- **Runtime benchmarking** to compare algorithm components

## Project structure

```text
intelligent-courier-planner/
├── courier_planner.py
├── sample_data.json
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
│   ├── Courier_Planner_Submission.pdf
│   └── runtime_chart.png
└── outputs/
    └── sample_output.txt
```

## Requirements

- Python 3.9 or later
- The application uses only the Python standard library.
- `matplotlib` is only needed if you want to regenerate the runtime chart; it is not needed to run the courier application.

## Run the application

Open a terminal in the project directory:

```bash
python courier_planner.py
```

Run with a different JSON dataset:

```bash
python courier_planner.py --data sample_data.json
```

Run the performance benchmark:

```bash
python courier_planner.py --benchmark
```

## Input data format

The JSON input contains:
- `depot`: starting and ending graph node
- `vehicle_capacity`: maximum parcel weight
- `parcels`: parcel records with `id`, `deadline`, `priority`, `weight`, `value`, and `destination`
- `edges`: undirected weighted graph edges in `[node_a, node_b, distance]` format

See `sample_data.json` for a complete example.

## Algorithm overview

1. **Merge Sort:** sorts parcels by earliest deadline, then descending priority, then parcel ID.
2. **Knapsack DP:** maximizes the total value of selected parcels without exceeding vehicle capacity.
3. **Dijkstra:** finds shortest paths between the current route position and candidate destinations.
4. **Nearest Neighbor:** repeatedly visits the closest unvisited selected destination and returns to the depot.
5. **Benchmark:** measures sorting, packing and route-planning runtimes over multiple sample sizes.

## Complexity

- Merge Sort: `O(n log n)` time.
- 0/1 Knapsack DP: `O(nW)` time and `O(nW)` space, where `W` is vehicle capacity.
- Dijkstra in this educational implementation: `O(V² + E)` time because it uses a linear scan to select the next vertex.
- Nearest-neighbor routing invokes Dijkstra repeatedly, once for each next stop.

## Sample result

With the included sample dataset:
- Vehicle capacity: 15 weight units
- Selected parcels: P103, P101, P102
- Total selected weight: 15
- Total selected value: 215
- Delivery tour: `DEPOT -> A -> B -> C -> DEPOT`
- Tour distance: 16.0 km

Runtime values vary by computer and Python version.

## Assumptions and limitations

- Road distances are static, undirected and non-negative.
- The packing objective maximizes parcel value. Deadline and priority determine sorting order; hard deadline feasibility is not modelled.
- Nearest-neighbor is an approximation and does not guarantee the globally shortest TSP tour.
- This is an academic simulation, not a live navigation or dispatch system.

## Submission

The `docs/` folder contains the project report PDF and runtime chart. The complete runnable source code and sample dataset are at the project root.
