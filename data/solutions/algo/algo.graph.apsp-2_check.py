INF = 10**9
W = [
    [0, 3, INF, 2, 6],
    [5, 0, 4, 2, INF],
    [INF, INF, 0, 5, INF],
    [INF, INF, 1, 0, 4],
    [5, INF, INF, INF, 0],
]
n = 5
D1 = [[W[i][j] for j in range(n)] for i in range(n)]
k = 0  # vertex 1 (0-indexed)
for i in range(n):
    for j in range(n):
        if W[i][k] < INF and W[k][j] < INF:
            D1[i][j] = min(W[i][j], W[i][k] + W[k][j])

expected = [
    [0, 3, INF, 2, 6],
    [5, 0, 4, 2, 11],
    [INF, INF, 0, 5, INF],
    [INF, INF, 1, 0, 4],
    [5, 8, INF, 7, 0],
]
assert D1 == expected, f"Unexpected: {D1}"
print("OK algo.graph.apsp-2")
