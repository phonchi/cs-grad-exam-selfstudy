import itertools

squares = 8
colors = ('R', 'W')
all_colorings = list(itertools.product(colors, repeat=squares))

assert len(all_colorings) == 2**8 == 256
print("OK dm.count.basic-1")
