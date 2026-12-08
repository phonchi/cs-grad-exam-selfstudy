import itertools

rows = []
for p, q, r in itertools.product([True, False], repeat=3):
    q_and_r = q and r
    p_or_r = p or r
    not_p_or_r = not p_or_r
    impl = (not q_and_r) or not_p_or_r
    bicond = (p == impl)
    # Also verify algebraic simplification impl == not(q and r)
    assert impl == (not (q and r))
    rows.append((p, q, r, bicond))

expected = [False, True, True, True, True, False, False, False]
assert [row[3] for row in rows] == expected
print("OK dm.logic.prop-1")
