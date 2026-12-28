from ipaddress import ip_address, ip_network

table = [
    (ip_network("172.20.0.0/255.255.0.0"), "R1"),
    (ip_network("172.20.64.0/255.255.192.0"), "R2"),
    (ip_network("172.20.96.0/255.255.240.0"), "R3"),
    (ip_network("172.20.104.0/255.255.255.0"), "R4"),
    (ip_network("0.0.0.0/0"), "R5"),
]
assert [net.prefixlen for net, _ in table] == [16, 18, 20, 24, 0]
assert str(table[1][0].broadcast_address) == "172.20.127.255"
assert str(table[2][0].broadcast_address) == "172.20.111.255"


def lookup(address):
    matched = [(net, hop) for net, hop in table if ip_address(address) in net]
    return max(matched, key=lambda item: item[0].prefixlen)[1], len(matched)


expected = {
    "172.20.104.200": ("R4", 5),
    "172.20.100.9": ("R3", 4),
    "172.20.120.1": ("R2", 3),
    "172.20.130.5": ("R1", 2),
    "172.21.96.1": ("R5", 1),
}
for address, answer in expected.items():
    assert lookup(address) == answer, (address, lookup(address))
print("OK net.internet.routing-1")
