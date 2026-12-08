n = 4
total_pairs = n * n
diag_pairs = n
off_diag_pairs = total_pairs - diag_pairs
reflexive_count = 2 ** off_diag_pairs

# Also verify by enumerating all 2^16 relations on {0,1,2,3}
diag_mask = sum(1 << (i * n + i) for i in range(n))
brute = sum(1 for m in range(1 << total_pairs) if (m & diag_mask) == diag_mask)

assert reflexive_count == brute == 2**12 == 4096
print("OK dm.set.relation-2")
