# Intelligent Courier Planning System (Capstone)

Given parcels and delivery points, the system produces (1) a prioritised, optimally packed
load for each van trip and (2) an ordered delivery route over a road graph.

```
python3 tests.py        # correctness evidence
python3 main.py         # demo with full output trace   (see sample_output.txt)
python3 benchmark.py    # runtimes + runtime_chart.png  (see benchmark_results.txt)
```
Requires Python 3.9+; `matplotlib` only for the chart.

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
See `sorting.py`, `knapsack.py`. `sample_output.txt` shows the sorted list, the DP table
(sampled every 10 capacity units), the best value (405) and the packed parcels (58/60 units).

## Phase 3 - Graph and route
See `graph.py`, `planner.py`. Output shows each Dijkstra leg with intermediate nodes, the
final stop order, total km and simulated ETA per parcel (30 km/h, 6 min per stop) with an
on-time / LATE flag.

## Phase 4 - Testing and performance
**Correctness (`tests.py`)**: merge sort equals Python's `sorted`; knapsack equals brute force
on 30 random instances; Dijkstra equals Floyd-Warshall; nearest-neighbour route visits
every stop and was 1.05x the brute-force optimum on a 6-stop test.

**Runtime (van 15 kg, window 100, one run each)**
| Parcels | Nodes | Trips | Sort ms | Knapsack ms | Dijkstra+TSP ms | Total ms |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 30 | 2 | 0.04 | 0.41 | 0.60 | 1.06 |
| 100 | 50 | 10 | 0.19 | 5.02 | 5.56 | 10.77 |
| 500 | 250 | 48 | 1.06 | 53.17 | 155.79 | 210.02 |
| 1000 | 500 | 94 | 3.08 | 98.96 | 691.99 | 794.03 |
| 2000 | 1000 | 187 | 5.26 | 206.51 | 2949.36 | 3161.13 |
| 5000 | 2500 | 473 | 22.33 | 535.47 | 19306.38 | 19864.18 |

![runtime chart](runtime_chart.png)

**Observations**
* Sorting is negligible and grows near n log n.
* Knapsack grows roughly linearly with n because the window caps the DP table per trip.
* Dijkstra + TSP dominates (97% at 5000 parcels): every trip runs about k+1 full Dijkstra
  searches, and graph size grows with the number of parcels, so cost is super-linear.
* Early-exit Dijkstra (stop once all stops are settled) is implemented, but on this
  chain-like generated network stops are spread across the whole graph, so it saved almost nothing.
  Timings are single runs, so differences of a few percent are noise.

**Improvement ideas**
1. Run Dijkstra from each stop only once per *day* and cache it (stops repeat across trips), or use a landmark / A* heuristic.
2. Cluster parcels geographically before packing so a trip's stops are near each other (shorter routes, smaller searches).
3. Improve the NN route with 2-opt (typically 5-15% shorter) at small extra cost.
4. Use a 1-D DP array (O(W) memory) when the table is not needed for evidence; use NumPy for the DP inner loop.
5. Add volume as a second knapsack dimension and deadline-aware route ordering to remove late deliveries.

## Limitations
Nearest-neighbour has no optimality guarantee and ignores deadlines when choosing the next stop,
so a trip can contain LATE parcels (flagged in the output). Travel times use a constant speed.
The generated road network is synthetic.
