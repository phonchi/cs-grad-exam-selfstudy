from collections import deque
import heapq

# Dinic's max-flow to verify min-cut values on concrete grid counterexamples
class Dinic:
    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]

    def add_edge(self, u, v, cap):
        self.adj[u].append([v, cap, len(self.adj[v])])
        self.adj[v].append([u, 0, len(self.adj[u]) - 1])

    def bfs(self, s, t, level):
        for i in range(self.n):
            level[i] = -1
        level[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v, cap, _ in self.adj[u]:
                if cap > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        return level[t] >= 0

    def dfs(self, u, t, f, level, it):
        if u == t:
            return f
        while it[u] < len(self.adj[u]):
            v, cap, rev = self.adj[u][it[u]]
            if cap > 0 and level[v] == level[u] + 1:
                pushed = self.dfs(v, t, min(f, cap), level, it)
                if pushed > 0:
                    self.adj[u][it[u]][1] -= pushed
                    self.adj[v][rev][1] += pushed
                    return pushed
            it[u] += 1
        return 0

    def max_flow(self, s, t):
        flow = 0
        level = [-1] * self.n
        while self.bfs(s, t, level):
            it = [0] * self.n
            while True:
                pushed = self.dfs(s, t, 10**18, level, it)
                if pushed == 0:
                    break
                flow += pushed
        return flow


def grid_min_cut(n, weights):
    def vid(r, c):
        return (r - 1) * n + (c - 1)
    dinic = Dinic(n * n)
    for (u, v), w in weights.items():
        dinic.add_edge(vid(*u), vid(*v), w)
        dinic.add_edge(vid(*v), vid(*u), w)
    return dinic.max_flow(vid(1, 1), vid(n, n))


# 1) Counterexample to (A) and (B) on n=5 grid: snake dual path crossing 17 > 2*5 = 10 edges
n = 5
M = 10**6
edges5 = {}
for r in range(1, n + 1):
    for c in range(1, n + 1):
        if r < n:
            edges5[((r, c), (r + 1, c))] = M
        if c < n:
            edges5[((r, c), (r, c + 1))] = M

# Snake dual path through all 16 interior faces (r, c) in 1..4 x 1..4:
# SW -> (4,1) -> (3,1) -> (2,1) -> (1,1) -> (1,2) -> (2,2) -> (3,2) -> (4,2)
#    -> (4,3) -> (3,3) -> (2,3) -> (1,3) -> (1,4) -> (2,4) -> (3,4) -> (4,4) -> NE
cut_edges_5 = [
    ((5, 1), (5, 2)),  # SW into (4,1)
    ((4, 1), (4, 2)),  # (4,1)-(3,1)
    ((3, 1), (3, 2)),  # (3,1)-(2,1)
    ((2, 1), (2, 2)),  # (2,1)-(1,1)
    ((1, 2), (2, 2)),  # (1,1)-(1,2)
    ((2, 2), (2, 3)),  # (1,2)-(2,2)
    ((3, 2), (3, 3)),  # (2,2)-(3,2)
    ((4, 2), (4, 3)),  # (3,2)-(4,2)
    ((4, 3), (5, 3)),  # (4,2)-(4,3)
    ((4, 3), (4, 4)),  # (4,3)-(3,3)
    ((3, 3), (3, 4)),  # (3,3)-(2,3)
    ((2, 3), (2, 4)),  # (2,3)-(1,3)
    ((1, 4), (2, 4)),  # (1,3)-(1,4)
    ((2, 4), (2, 5)),  # (1,4)-(2,4)
    ((3, 4), (3, 5)),  # (2,4)-(3,4)
    ((4, 4), (4, 5)),  # (3,4)-(4,4)
    ((4, 5), (5, 5)),  # (4,4) out to NE
]
assert len(cut_edges_5) == 17 > 2 * n
for e in cut_edges_5:
    assert e in edges5
    edges5[e] = 1
mc5 = grid_min_cut(5, edges5)
assert mc5 == 17, f"Expected min-cut 17, got {mc5}"

# 2) Counterexample to (D) on n=3 grid: 3 parallel weight-1 horizontal edges between col 1 and col 2
edges3 = {}
for r in range(1, 4):
    for c in range(1, 4):
        if r < 3:
            edges3[((r, c), (r + 1, c))] = 100
        if c < 3:
            edges3[((r, c), (r, c + 1))] = 100
for r in (1, 2, 3):
    edges3[((r, 1), (r, 2))] = 1

mc3 = grid_min_cut(3, edges3)
assert mc3 == 3, f"Expected min-cut 3, got {mc3}"

# Compute shortest primal path from WS to NE on n=3 grid
WS = {(2, 1), (3, 1), (3, 2)}
NE = {(1, 2), (1, 3), (2, 3)}
adj3 = {(r, c): [] for r in range(1, 4) for c in range(1, 4)}
for (u, v), w in edges3.items():
    adj3[u].append((v, w))
    adj3[v].append((u, w))

dist = {v: 10**9 for v in adj3}
pq = []
for s in WS:
    dist[s] = 0
    heapq.heappush(pq, (0, s))
while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]:
        continue
    for v, w in adj3[u]:
        if d + w < dist[v]:
            dist[v] = d + w
            heapq.heappush(pq, (dist[v], v))

ws_ne_shortest = min(dist[t] for t in NE)
assert ws_ne_shortest == 101 and ws_ne_shortest != mc3, f"Got {ws_ne_shortest}"
print("OK algo.graph.flow-2")
