from fractions import Fraction

t_seek_avg = Fraction(5)           # 5 ms
t_seek_cluster = Fraction(500, 1000)  # 0.5 ms
t_rot = Fraction(10)               # 10 ms
t_xfer = Fraction(20, 1000)        # 0.02 ms
n_blocks = 100

t_scattered = n_blocks * (t_seek_avg + t_rot + t_xfer)
t_clustered = (t_seek_avg + t_rot + t_xfer) + (n_blocks - 1) * (t_seek_cluster + t_rot + t_xfer)

assert t_scattered == Fraction(1502)
assert t_clustered == Fraction(2113, 2)  # 1056.5 ms
assert float(t_clustered) == 1056.5
print("OK os.storage.disk-2")
