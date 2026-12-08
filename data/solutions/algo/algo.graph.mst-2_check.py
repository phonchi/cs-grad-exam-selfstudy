verts = ["A", "B", "C", "D", "E", "F"]
mat = [
    [0, 2, 4, 0, 5, 0],
    [2, 0, 1, 9, 0, 7],
    [4, 1, 0, 0, 6, 10],
    [0, 9, 0, 0, 0, 8],
    [5, 0, 6, 0, 0, 3],
    [0, 7, 10, 8, 3, 0],
]

# Verify matrix symmetry
n = len(verts)
for i in range(n):
    for j in range(n):
        assert mat[i][j] == mat[j][i]

visited = {0}  # Start from A
added_weights = []
added_edges = []

while len(visited) < n:
    best = None
    for u in visited:
        for v in range(n):
            if v not in visited and mat[u][v] > 0:
                cand = (mat[u][v], u, v)
                if best is None or cand < best:
                    best = cand
    w, u, v = best
    visited.add(v)
    added_weights.append(w)
    added_edges.append((verts[u], verts[v]))

assert added_weights == [2, 1, 5, 3, 8], f"Unexpected weights: {added_weights}"
assert added_edges == [("A", "B"), ("B", "C"), ("A", "E"), ("E", "F"), ("F", "D")]
assert sum(added_weights) == 19
print("OK algo.graph.mst-2")
