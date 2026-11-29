"""Demo: intelligent courier planning on a small dataset, with full output trace."""
import random
from models import Parcel
from sorting import sort_parcels
from knapsack import knapsack
from graph import generate_city
from planner import plan_deliveries, nearest_neighbor_route

SEED, N_PARCELS, N_NODES, CAPACITY = 7, 14, 20, 60   # capacity 60 units = 6.0 kg


def make_parcels(n, num_nodes, seed):
    rng = random.Random(seed)
    return [Parcel(pid=i + 1, destination=rng.randint(1, num_nodes - 1),
                   weight=rng.randint(3, 25), priority=rng.randint(1, 5),
                   deadline=rng.randint(2, 24)) for i in range(n)]


def main():
    graph = generate_city(N_NODES, SEED)
    parcels = make_parcels(N_PARCELS, N_NODES, SEED)

    print("=" * 70, "\nINPUT PARCELS (unsorted)\n", "=" * 70, sep="")
    for p in parcels: print(p)

    ordered = sort_parcels(parcels)
    print("\n" + "=" * 70 + "\nPHASE 2a - SORTED (deadline asc, priority desc)\n" + "=" * 70)
    for p in ordered: print(p)

    print("\n" + "=" * 70 + f"\nPHASE 2b - KNAPSACK DP (capacity {CAPACITY} units)\n" + "=" * 70)
    best, chosen, dp = knapsack(ordered, CAPACITY)
    cols = list(range(0, CAPACITY + 1, 10))
    print("dp[i][c]   " + "".join(f"c={c:<6}" for c in cols))
    for i in range(len(dp)):
        label = "none" if i == 0 else f"P{ordered[i-1].pid}"
        print(f"i={i:<2} {label:<5}" + "".join(f"{dp[i][c]:<8}" for c in cols))
    print(f"\nBest value = {best}; load = {sum(p.weight for p in chosen)}/{CAPACITY} units")
    for p in chosen: print("  packed:", p)

    print("\n" + "=" * 70 + "\nPHASE 3 - ROUTE (Dijkstra legs + nearest-neighbour TSP)\n" + "=" * 70)
    trips = plan_deliveries(parcels, graph, depot=0, capacity=CAPACITY)
    for k, t in enumerate(trips, 1):
        print(f"\n--- Trip {k}: {len(t['parcels'])} parcels, load {t['load']}/{CAPACITY}, "
              f"value {t['value']}, starts at t={t['start']:.2f}h ---")
        print("Stop order  : 0 (depot) -> " + " -> ".join(map(str, t["order"])) + " -> 0 (depot)")
        for a, b, d, seg in t["legs"]:
            print(f"  leg {a:>2} -> {b:<2} {d:7.2f} km   via {seg}")
        print(f"Total route length: {t['km']:.2f} km | returns at t={t['end']:.2f}h")
        print("Full node path    :", t["path"])
        for p in t["parcels"]:
            flag = "LATE!" if p.pid in t["late"] else "on time"
            print(f"  P{p.pid:<3} -> node {p.destination:<3} ETA {t['eta'][p.destination]:5.2f}h "
                  f"(due {p.deadline}h) {flag}")
    print(f"\nTotal distance, all trips: {sum(t['km'] for t in trips):.2f} km "
          f"in {len(trips)} trips")


if __name__ == "__main__":
    main()
