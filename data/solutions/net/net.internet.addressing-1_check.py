import ipaddress

base = ipaddress.IPv4Network("10.10.0.0/16")
subnets = list(base.subnets(prefixlen_diff=5))
assert len(subnets) == 32

s0, s1 = subnets[0], subnets[1]
assert s0.prefixlen == 21
assert str(s0.netmask) == "255.255.248.0"
assert s0.num_addresses - 2 == 2046
assert str(s1.network_address) == "10.10.8.0"
assert str(s1.broadcast_address) == "10.10.15.255"
assert str(s0.broadcast_address) == "10.10.7.255"
assert sum(sn.num_addresses - 2 for sn in subnets) == 65472

checks = {
    1: s0.prefixlen == 22,
    2: str(s0.netmask) == "255.255.248.0",
    3: (s0.num_addresses - 2) == 2046,
    4: str(s1.network_address) == "10.10.8.0",
    5: ipaddress.IPv4Address("10.10.15.255") in list(s1.hosts()),
    6: (s0.prefixlen - base.prefixlen) == 6,
    7: str(s0.broadcast_address) == "10.10.7.255",
    8: sum(sn.num_addresses - 2 for sn in subnets) == 65536,
}
true_opts = [k for k, v in checks.items() if v]
assert true_opts == [2, 3, 4, 7], true_opts
print("OK net.internet.addressing-1")
