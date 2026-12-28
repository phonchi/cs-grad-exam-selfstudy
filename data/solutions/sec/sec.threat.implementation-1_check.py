TAG_LEN = 24


def last_written(cond, length):
    """模擬迴圈，回傳包含結尾 \\0 在內寫到的最大索引。"""
    n = 0
    while n < length and cond(n):
        n += 1
    return n


conds = {"甲": lambda n: n < TAG_LEN, "乙": lambda n: n < TAG_LEN - 1}
worst = {k: max(last_written(c, L) for L in range(200)) for k, c in conds.items()}
assert worst == {"甲": 24, "乙": 23}
assert [k for k, v in worst.items() if v == TAG_LEN - 1] == ["乙"]
assert max(last_written(lambda n: True, L) for L in range(200)) >= TAG_LEN  # 原程式會出界


def strncpy(dst, src, k):
    for i in range(k):
        dst[i] = src[i] if i < len(src) else "\0"


for size, ok in ((TAG_LEN, False), (TAG_LEN - 1, True)):
    buf = ["?"] * TAG_LEN
    strncpy(buf, "x" * 100, size)
    assert (buf[TAG_LEN - 1] == "?") is ok   # 最後一格沒被名稱用掉
    assert "\0" not in buf                    # 不會自動補結尾
    buf[TAG_LEN - 1] = "\0"
    assert buf.index("\0") == 23
print("OK sec.threat.implementation-1")
