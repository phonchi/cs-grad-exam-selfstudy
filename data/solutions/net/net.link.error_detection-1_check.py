"""用整數移位除法重算 CRC，並確認碼字能被生成多項式整除。"""
DATA = "1011001110"
GEN = "101001"          # x^5 + x^3 + 1
ANSWER_REMAINDER = "10111"
ANSWER_CODEWORD = "101100111010111"


def mod2_remainder(value: int, divisor: int) -> int:
    """GF(2) 上的多項式除法，回傳餘數。"""
    width = divisor.bit_length()
    while value.bit_length() >= width:
        value ^= divisor << (value.bit_length() - width)
    return value


r = len(GEN) - 1
g = int(GEN, 2)
rem = mod2_remainder(int(DATA, 2) << r, g)
remainder = format(rem, f"0{r}b")
codeword = DATA + remainder

assert r == 5
assert remainder == ANSWER_REMAINDER, remainder
assert codeword == ANSWER_CODEWORD, codeword
assert len(codeword) == 15
# 接收端：整串直接除，餘數必須是 0
assert mod2_remainder(int(codeword, 2), g) == 0
# 任意翻轉一位，接收端都要看得出來
for i in range(len(codeword)):
    assert mod2_remainder(int(codeword, 2) ^ (1 << i), g) != 0

# 解答表格中每一步之後的整串
steps = {1: "000101111000000", 4: "000000110000000", 7: "000000011001000",
         8: "000000001101100", 9: "000000000111110", 10: "000000000010111"}
bits = [int(b) for b in DATA + "0" * r]
for i in range(len(DATA)):
    if bits[i]:
        for j, c in enumerate(GEN):
            bits[i + j] ^= int(c)
        assert "".join(map(str, bits)) == steps[i + 1], i + 1
    else:
        assert i + 1 not in steps
print("OK net.link.error_detection-1")
