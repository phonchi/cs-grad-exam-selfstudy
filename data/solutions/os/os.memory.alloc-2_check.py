virtual_space = 4 * (2**30)   # 4 GiB
page_size = 1 * (2**10)       # 1 KiB
entries = virtual_space // page_size

assert entries == 2**22 == 4_194_304
print("OK os.memory.alloc-2")
