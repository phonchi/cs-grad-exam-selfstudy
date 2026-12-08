import heapq

INF = 10**9
# Directed edges (u -> v, w) from matrix with col=u, row=v
edges = [(1, 2, 20), (1, 3, 40), (3, 2, -30)]
vertices = [1, 2, 3]

# Step 1 & 2: Bellman-Ford from dummy source 0
h = {0: 0, 1: INF, 2: INF, 3: INF}
bf_edges = [(0, v, 0) for v in vertices] + edges
for _ in range(len(h) - 1):
    for u, v, w in bf_edges:
        if h[u] != INF and h[u] + w < h[v]:
            h[v] = h[u] + w
# Verify no negative cycle
for u, v, w in bf_edges:
    assert not (h[u] != INF and h[u] + w < h[v])

assert (h[1], h[2], h[3]) == (0, -30, 0), h

# Step 3: Reweight
reweighted = {}
adj = {u: [] for u in vertices}
for u, v, w in edges:
    w_hat = w + h[u] - h[v]
    assert w_hat >= 0
    reweighted[(u, v)] = w_hat
    adj[u].append((v, w_hat))

assert reweighted == {(1, 2): 50, (1, 3): 40, (3, 2): 0}, reweighted

# Step 4: Dijkstra from each vertex + restore
D = {}
for s in vertices:
    dist_hat = {v: INF for v in vertices}
    dist_hat[s] = 0
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist_hat[u]:
            continue
        for v, w_hat in adj[u]:
            if d + w_hat < dist_hat[v]:
                dist_hat[v] = d + w_hat
                heapq.heappush(pq, (dist_hat[v], v))
    for v in vertices:
        D[(s, v)] = INF if dist_hat[v] == INF else dist_hat[v] - h[s] + h[v]

# Cross-check with Floyd-Warshall
fw = {(u, v): (0 if u == v else INF) for u in vertices for v in vertices}
for u, v, w in edges:
    fw[(u, v)] = w
for k in vertices:
    for i in vertices:
        for j in vertices:
            if fw[(i, k)] != INF and fw[(k, j)] != INF:
                fw[(i, j)] = min(fw[(i, j)], fw[(i, k)] + fw[(k, j)])

assert D == fw
expected = [
    [0, 10, 40],
    [INF, 0, INF],
    [INF, -30, 0],
]
for i, u in enumerate(vertices):
    for j, v in enumerate(vertices):
        assert D[(u, v)] == expected[i][j]

print("OK algo.graph.apsp-1")
