bitmap = [0] * 16
bitmap[0] = 1  # root directory

def alloc(n):
    allocated = []
    for i in range(len(bitmap)):
        if bitmap[i] == 0:
            bitmap[i] = 1
            allocated.append(i)
            if len(allocated) == n:
                break
    return allocated

def free(blocks):
    for i in blocks:
        bitmap[i] = 0

def fmt(bm):
    s = "".join(str(b) for b in bm)
    return " ".join(s[i:i+4] for i in range(0, len(s), 4))

file_a = alloc(6)
assert fmt(bitmap) == "1111 1110 0000 0000"

file_b = alloc(5)
ans_a = fmt(bitmap)
assert ans_a == "1111 1111 1111 0000"

free(file_a)
ans_b = fmt(bitmap)
assert ans_b == "1000 0001 1111 0000"

print("OK os.storage.fs-2")
