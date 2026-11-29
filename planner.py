"""Phase 3b + orchestration - Nearest-neighbour TSP approximation and trip planner."""
import time
from knapsack import knapsack
from sorting import sort_parcels

SPEED_KMPH = 30.0     # average courier speed
SERVICE_HOURS = 0.1   # time spent at each stop


def nearest_neighbor_route(graph, depot, stops):
    """Greedy TSP approximation on the shortest-path metric.
    Distances between stops come from Dijkstra, so the route is valid on the real
    road graph. Returns (order, total_km, full_node_path, leg_info)."""
    sources = [depot] + list(stops)
    sp = {s: graph.dijkstra(s, targets=sources) for s in sources}  # one Dijkstra per stop (early exit)
    unvisited, order, cur, total = set(stops), [], depot, 0.0
    full_path, legs = [depot], []
    while unvisited:
        nxt = min(unvisited, key=lambda s: (sp[cur][0][s], s))   # nearest unvisited
        d = sp[cur][0][nxt]
        seg = graph.path_to(sp[cur][1], cur, nxt)
        legs.append((cur, nxt, d, seg))
        full_path += seg[1:]
        total += d; order.append(nxt); unvisited.remove(nxt); cur = nxt
    d_back = sp[cur][0][depot] if stops else 0.0           # return to depot
    if stops:
        seg = graph.path_to(sp[cur][1], cur, depot)
        legs.append((cur, depot, d_back, seg)); full_path += seg[1:]
    return order, total + d_back, full_path, legs


def plan_deliveries(parcels, graph, depot, capacity, window=100, clock=None):
    """Full pipeline: sort -> repeat { knapsack on earliest-deadline window ->
    nearest-neighbour route } until every parcel is assigned to a trip.
    `clock` (dict) accumulates runtime of each major step."""
    clock = clock if clock is not None else {}
    tick = lambda k, t0: clock.__setitem__(k, clock.get(k, 0.0) + time.perf_counter() - t0)

    t0 = time.perf_counter()
    remaining = sort_parcels(parcels)
    tick("sorting", t0)

    trips, now = [], 0.0
    while remaining:
        pool = remaining[:window]            # DP only looks at the most urgent parcels
        t0 = time.perf_counter()
        value, chosen, _ = knapsack(pool, capacity)
        tick("knapsack_dp", t0)
        if not chosen:                       # parcel heavier than the van: skip it
            remaining.pop(0); continue
        ids = {p.pid for p in chosen}
        remaining = [p for p in remaining if p.pid not in ids]

        t0 = time.perf_counter()
        stops = sorted({p.destination for p in chosen})
        order, km, path, legs = nearest_neighbor_route(graph, depot, stops)
        tick("dijkstra_tsp", t0)

        # Simulate the trip to check deadlines
        t, cur, late, eta = now, depot, [], {}
        for (a, b, d, _) in legs:
            t += d / SPEED_KMPH
            if b != depot:
                eta[b] = t; t += SERVICE_HOURS
        for p in chosen:
            if eta[p.destination] > p.deadline:
                late.append(p.pid)
        trips.append(dict(parcels=chosen, value=value, order=order, km=km, path=path,
                          legs=legs, eta=eta, start=now, end=t, late=late,
                          load=sum(p.weight for p in chosen)))
        now = t
    return trips
