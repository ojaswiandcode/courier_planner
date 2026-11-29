"""Correctness evidence: each algorithm is checked against an independent method."""
import itertools, random
from models import Parcel
from sorting import sort_parcels, merge_sort
from knapsack import knapsack
from graph import generate_city
from planner import nearest_neighbor_route
from main import make_parcels


def test_sorting():
    for n in (0, 1, 10, 500):
        ps = make_parcels(n, 30, n)
        key = lambda p: (p.deadline, -p.priority, p.weight)
        assert sort_parcels(ps) == sorted(ps, key=key)
    print("sorting      OK  (merge sort == Python sorted on 4 sizes)")


def test_knapsack():
    for seed in range(30):
        ps = make_parcels(10, 30, seed)
        cap = 50
        best, chosen, _ = knapsack(ps, cap)
        brute = max(sum(p.value for p in c)
                    for r in range(len(ps) + 1) for c in itertools.combinations(ps, r)
                    if sum(p.weight for p in c) <= cap)
        assert best == brute and sum(p.weight for p in chosen) <= cap
        assert sum(p.value for p in chosen) == best
    print("knapsack     OK  (DP == brute force on 30 random instances)")


def test_dijkstra():
    g = generate_city(40, 3)
    nodes = list(g.adj)
    dist = {u: {v: float("inf") for v in nodes} for u in nodes}
    for u in nodes:
        dist[u][u] = 0
        for v, w in g.adj[u]: dist[u][v] = min(dist[u][v], w)
    for k in nodes:                                   # Floyd-Warshall reference
        for i in nodes:
            for j in nodes:
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    for s in (0, 7, 39):
        d, _ = g.dijkstra(s)
        assert all(abs(d[v] - dist[s][v]) < 1e-6 for v in nodes)
    print("dijkstra     OK  (== Floyd-Warshall on 40-node graph)")


def test_route():
    g = generate_city(60, 5)
    stops = [5, 12, 20, 33, 41, 58]
    order, km, path, legs = nearest_neighbor_route(g, 0, stops)
    assert sorted(order) == sorted(stops) and path[0] == path[-1] == 0
    assert abs(sum(l[2] for l in legs) - km) < 1e-6
    best = min(sum(g.dijkstra(a)[0][b] for a, b in zip((0,) + p, p + (0,)))
               for p in itertools.permutations(stops))
    print(f"tsp route    OK  (visits all stops; NN {km:.1f} km vs optimal {best:.1f} km "
          f"= {km/best:.2f}x)")


if __name__ == "__main__":
    test_sorting(); test_knapsack(); test_dijkstra(); test_route()
    print("All tests passed.")
