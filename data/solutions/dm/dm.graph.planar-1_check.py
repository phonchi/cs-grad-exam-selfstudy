import itertools

def chromatic_number(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    for k in range(1, n + 1):
        # Backtracking k-coloring
        color = [-1] * n
        def dfs(u):
            if u == n:
                return True
            used = {color[w] for w in adj[u] if color[w] != -1}
            for c in range(k):
                if c not in used:
                    color[u] = c
                    if dfs(u + 1):
                        return True
                    color[u] = -1
            return False
        if dfs(0):
            return k
    return n

# K4
k4_edges = list(itertools.combinations(range(4), 2))
chi_k4 = chromatic_number(4, k4_edges)

# Q3: vertices 0..7, edge if popcount(u^v) == 1
q3_edges = [(u, v) for u in range(8) for v in range(u + 1, 8) if bin(u ^ v).count('1') == 1]
chi_q3 = chromatic_number(8, q3_edges)

assert chi_k4 == 4
assert chi_q3 == 2
print("OK dm.graph.planar-1")
