"""Phase 4 - runtime of every major step for growing input sizes + chart."""
import random, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from graph import generate_city
from main import make_parcels
from planner import plan_deliveries

SIZES = [20, 50, 100, 250, 500, 1000, 2000, 5000]
CAPACITY = 150   # 15 kg van


def run():
    rows = []
    print(f"{'parcels':>8} {'nodes':>6} {'trips':>6} {'sort(ms)':>10} {'knap(ms)':>10} "
          f"{'dijk+tsp(ms)':>13} {'total(ms)':>10} {'km':>9}")
    for n in SIZES:
        nodes = max(30, n // 2)
        g = generate_city(nodes, seed=1)
        ps = make_parcels(n, nodes, seed=n)
        clock = {}
        trips = plan_deliveries(ps, g, 0, CAPACITY, window=100, clock=clock)
        assert sum(len(t["parcels"]) for t in trips) == n      # every parcel delivered once
        s, k, d = (clock[x] * 1000 for x in ("sorting", "knapsack_dp", "dijkstra_tsp"))
        km = sum(t["km"] for t in trips)
        rows.append((n, nodes, len(trips), s, k, d, km))
        print(f"{n:>8} {nodes:>6} {len(trips):>6} {s:>10.2f} {k:>10.2f} {d:>13.2f} "
              f"{s+k+d:>10.2f} {km:>9.1f}")
    return rows


def chart(rows):
    ns = [r[0] for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for idx, label, c in ((3, "Merge sort", "#1f77b4"), (4, "Knapsack DP", "#d62728"),
                          (5, "Dijkstra + NN-TSP", "#2ca02c")):
        ax[0].plot(ns, [r[idx] for r in rows], marker="o", label=label, color=c)
    ax[0].set(xscale="log", yscale="log", xlabel="Number of parcels",
              ylabel="Runtime (ms)", title="Runtime of major steps")
    ax[0].legend(); ax[0].grid(alpha=.3, which="both")
    bottom = [0] * len(rows)
    for idx, label, c in ((3, "Sort", "#1f77b4"), (4, "Knapsack", "#d62728"),
                          (5, "Dijkstra+TSP", "#2ca02c")):
        vals = [r[idx] for r in rows]
        ax[1].bar(range(len(ns)), vals, bottom=bottom, label=label, color=c)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax[1].set_xticks(range(len(ns))); ax[1].set_xticklabels(ns)
    ax[1].set(xlabel="Number of parcels", ylabel="Runtime (ms)", title="Share of total runtime")
    ax[1].legend()
    plt.tight_layout(); plt.savefig("runtime_chart.png", dpi=150)
    print("Saved runtime_chart.png")


if __name__ == "__main__":
    chart(run())
