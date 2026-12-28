"""依題目的極性 RZ 約定產生每半個位元的電位，和〈答案〉比對。"""
BITS = "0110010111"
ANSWER = "-V, 0, +V, 0, +V, 0, -V, 0, -V, 0, +V, 0, -V, 0, +V, 0, +V, 0, +V, 0"

levels = []
for bit in BITS:
    levels += ["+V" if bit == "1" else "-V", "0"]   # 前半表示位元值，後半歸零

assert ", ".join(levels) == ANSWER, levels
assert len(levels) == 2 * len(BITS) == 20
assert levels.count("+V") == BITS.count("1") == 6
assert levels.count("-V") == BITS.count("0") == 4
assert levels.count("0") == 10
assert all(level == "0" for level in levels[1::2])

# 解答中的文字波形：三列分別是 +V、0、-V
rows = {"+V": "", "0": "", "-V": ""}
for bit in BITS:
    first = "+V" if bit == "1" else "-V"
    for name in rows:
        rows[name] += "|" + ("##" if name == first else "  ") + ("##" if name == "0" else "  ")
expected = {
    "+V": "|    |##  |##  |    |    |##  |    |##  |##  |##  |",
    "0": "|  ##|  ##|  ##|  ##|  ##|  ##|  ##|  ##|  ##|  ##|",
    "-V": "|##  |    |    |##  |##  |    |##  |    |    |    |",
}
for name in rows:
    assert rows[name] + "|" == expected[name], name
print("OK net.physical.signal-1")
