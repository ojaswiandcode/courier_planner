"""Phase 3a - Weighted undirected graph (adjacency list) + Dijkstra's algorithm."""
import heapq
import math
import random


class Graph:
    def __init__(self):
        self.adj = {}      # node -> list of (neighbour, distance_km)
        self.coords = {}   # node -> (x, y), only used for display/generation

    def add_edge(self, u, v, w):
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    def dijkstra(self, src, targets=None):
        """Single-source shortest paths with a binary heap: O((V+E) log V).
        If `targets` is given, stop as soon as all of them are settled
        (early exit - a big saving when only a few stops are needed)."""
        pending = set(targets) if targets else None
        dist = {src: 0.0}
        prev = {}
        heap = [(0.0, src)]
        done = set()
        while heap:
            d, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            if pending is not None:
                pending.discard(u)
                if not pending:
                    break
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, math.inf):
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    @staticmethod
    def path_to(prev, src, dst):
        """Rebuild node sequence src -> dst from the predecessor map."""
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return path[::-1]


def generate_city(num_nodes, seed=0):
    """Random connected road-like network. Node 0 is the depot.
    Nodes are sorted by x; each connects to the next few (local roads) so the
    graph is always connected and has realistic detours (road factor 1.0-1.4)."""
    rng = random.Random(seed)
    pts = sorted(((rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(num_nodes)))
    g = Graph()
    for i, p in enumerate(pts):
        g.coords[i] = p
        g.adj.setdefault(i, [])
    for i in range(num_nodes):
        for j in range(i + 1, min(i + 5, num_nodes)):
            d = math.dist(pts[i], pts[j]) * rng.uniform(1.0, 1.4)
            g.add_edge(i, j, round(d, 2))
    return g
