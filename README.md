# Intelligent Courier Planning System (Capstone)

**Name:** Ojaswi Pandey  |  **Enrollment:** 2501060183  |  **University:** K.R. Mangalam University

Given parcels and delivery points, the system produces (1) a prioritised, optimally packed
load for each van trip and (2) an ordered delivery route over a road graph.

```
python3 tests.py        # correctness evidence
python3 main.py         # demo with full output trace   (see sample_output.txt)
python3 benchmark.py    # runtimes + runtime_chart.png  (see benchmark_results.txt)
```
Requires Python 3.9+; `matplotlib` only for the chart (`pip install matplotlib`).

## Project structure
| File | Purpose |
|---|---|
| `models.py` | Parcel data design and value formula (Phase 1) |
| `sorting.py` | Merge sort (Phase 2) |
| `knapsack.py` | 0/1 knapsack DP (Phase 2) |
| `graph.py` | Graph, Dijkstra, city generator (Phase 3) |
| `planner.py` | Nearest-neighbour TSP and trip planner (Phase 3) |
| `main.py` | Demo with output trace (Phase 5) |
| `tests.py`, `benchmark.py` | Correctness and performance (Phase 4) |
| `screenshots/` | Output evidence (Phase 5) |

## Phase 1 - Design

**Problem.** A van with limited capacity starts at a depot. Parcels have a weight, priority,
deadline and destination. The van cannot carry everything, so we must decide
*which* parcels go on each trip, *in what order* to visit their destinations, and *how* to
travel between them on a road network.

**Data design**
| Item | Representation |
|---|---|
| Parcel | `Parcel(pid, destination, weight, priority 1-5, deadline in hours)`; weight in 100 g units (integer for DP) |
| Parcel value | `priority*10 + max(0, 24 - deadline)` (urgent + important = more valuable) |
| Road network | Undirected weighted graph, adjacency list `node -> [(neighbour, km)]`, node 0 = depot |
| Van | Capacity in weight units |

**Pipeline**
```
parcels --> [Merge sort: deadline, priority] --> urgent-first list
        --> [0/1 Knapsack DP on most urgent window] --> parcels for this trip
        --> [Dijkstra from depot & each stop] --> shortest distances / paths
        --> [Nearest-neighbour TSP on those distances] --> stop order + full path + km
        --> remove delivered parcels, repeat until none remain
```
| Task | Algorithm | Why | Complexity |
|---|---|---|---|
| Prioritise | Merge sort | stable, guaranteed O(n log n), handles multi-key ties | O(n log n) |
| Packing | 0/1 Knapsack DP | exact optimum; a parcel is either loaded or not | O(n*W) |
| Distances | Dijkstra (binary heap) | non-negative road lengths | O((V+E) log V) per source |
| Route order | Nearest-neighbour TSP | TSP is NP-hard; greedy gives a fast approximation | O(k^2) after k+1 Dijkstra runs |

Sorting feeds the DP: only the `window` (default 100) most urgent remaining parcels are
considered per trip, which keeps DP cost bounded and favours early deadlines.

## Phase 2 - Sorting and packing
Code: `sorting.py`, `knapsack.py`. Demo dataset: 14 parcels, van capacity 60 units (6.0 kg).

**Sorted parcels** (earliest deadline first, ties by higher priority):

![Sorted parcels](screenshots/2_sorting.png)

**Knapsack DP table, best value and packing plan.** Best value = 405, load = 58/60 units,
7 parcels chosen (P7, P8, P5, P2, P9, P12, P1):

![Knapsack DP](screenshots/3_knapsack.png)

## Phase 3 - Graph and route
Code: `graph.py`, `planner.py`. The demo uses a 20-node road graph with the depot at node 0.
Each leg is a Dijkstra shortest path (with intermediate nodes). The stop order comes from
nearest-neighbour TSP. The output also gives total route length and simulated ETA per parcel
(30 km/h, 6 minutes per stop). Trip 1 is 445.10 km; the 3 trips total 954.80 km.

**Trip 1:**

![Route trip 1](screenshots/4a_route.png)

**Trips 2 and 3 and total distance:**

![Route trips 2 and 3](screenshots/4b_route.png)

## Phase 4 - Testing and performance
**Correctness (`tests.py`)**: merge sort equals Python's `sorted`; knapsack equals brute force
on 30 random instances; Dijkstra equals Floyd-Warshall; the nearest-neighbour route visits
every stop and was 1.05x the brute-force optimum on a 6-stop test.

![Tests passing](screenshots/1_tests.png)

**Runtime (van 15 kg, window 100, one run each, measured on my machine)**
| Parcels | Nodes | Trips | Sort ms | Knapsack ms | Dijkstra+TSP ms | Total ms |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 30 | 2 | 0.14 | 3.74 | 2.57 | 6.45 |
| 50 | 30 | 5 | 0.39 | 15.70 | 9.59 | 25.68 |
| 100 | 50 | 10 | 0.54 | 19.26 | 14.13 | 33.93 |
| 250 | 125 | 22 | 2.18 | 47.83 | 71.31 | 121.31 |
| 500 | 250 | 48 | 1.77 | 90.06 | 254.67 | 346.50 |
| 1000 | 500 | 94 | 15.24 | 212.01 | 1161.46 | 1388.71 |
| 2000 | 1000 | 187 | 10.75 | 540.03 | 5676.54 | 6227.32 |
| 5000 | 2500 | 473 | 36.53 | 1459.49 | 38864.96 | 40360.99 |

![Benchmark output](screenshots/5_benchmark.png)

![Runtime chart](runtime_chart.png)

**Observations**
* Sorting is negligible and grows roughly as n log n.
* Knapsack grows roughly linearly with n because the window caps the DP table per trip.
* Dijkstra + TSP dominates (about 96% of runtime at 5000 parcels): every trip runs about k+1
  full Dijkstra searches, and graph size grows with the number of parcels, so the cost is super-linear.
* An early-exit Dijkstra (stop once all stops are settled) is implemented, but on this
  chain-like generated network stops are spread across the whole graph, so it saved almost nothing.
  Timings are single runs and vary between runs and machines (an earlier run of the same code
  gave about 20 s at 5000 parcels).

**Improvement ideas**
1. Run Dijkstra from each stop only once per day and cache it (stops repeat across trips), or use a landmark / A* heuristic.
2. Cluster parcels geographically before packing so a trip's stops are near each other (shorter routes, smaller searches).
3. Improve the nearest-neighbour route with 2-opt (typically 5-15% shorter) at small extra cost.
4. Use a 1-D DP array (O(W) memory) when the table is not needed for evidence; use NumPy for the DP inner loop.
5. Add volume as a second knapsack dimension and deadline-aware route ordering to remove late deliveries.

## Phase 5 - Result explanation
* The pipeline sorts 14 parcels by urgency, packs the best 7 into the first van load (value 405,
  58/60 units used), then routes the van over the road graph, and repeats for the remaining parcels
  (3 trips, 954.80 km in total).
* In the demo, 8 of 14 parcels are flagged LATE. Trip 1 alone takes 15.5 hours of driving and
  service time, so trips 2 and 3 start after most of their deadlines. The packing step favours
  urgent parcels, but the route step (nearest-neighbour) only minimises distance and ignores
  deadlines. A smaller road network, more vans or deadline-aware routing would reduce lateness.
* Algorithm choices were verified in `tests.py` against independent methods.

## Limitations
Nearest-neighbour has no optimality guarantee and ignores deadlines when choosing the next stop,
so some parcels are delivered late (flagged in the output). Travel times use a constant speed
with one van. The generated road network is synthetic and chain-like, so routes are long.