from fractions import Fraction

RATE = 6_000_000            # 位元／秒
SIFS, DIFS = 16, 34         # 微秒
CONTROL_BYTES, DATA_BYTES = 30, 1200


def micro(nbytes):
    return Fraction(nbytes * 8 * 1_000_000, RATE)


control = micro(CONTROL_BYTES)
data = micro(DATA_BYTES + CONTROL_BYTES)
assert control == 40 and data == 1640

events = [DIFS, control, SIFS, control, SIFS, data, SIFS, control]   # DIFS RTS SIFS CTS SIFS 資料 SIFS ACK
running, total = [], 0
for item in events:
    total += item
    running.append(total)
assert running == [34, 74, 90, 130, 146, 1786, 1802, 1842]
assert total == DIFS + 3 * SIFS + 3 * control + data == 1842

nav_rts = sum(events[2:])   # RTS 送完之後
nav_cts = sum(events[4:])   # CTS 送完之後
assert nav_rts == 1768 and nav_cts == 1712
assert running[1] + nav_rts == total and running[3] + nav_cts == total
assert nav_rts - nav_cts == SIFS + control == 56
assert micro(DATA_BYTES) == 1600   # 常見錯誤：忘了加標頭
print("OK net.link.access-1")
