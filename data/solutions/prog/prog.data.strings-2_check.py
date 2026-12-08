s = list("13579")

# Simulate fun1
left = 0
right = len(s) - 1
while left < right:
    temp = s[left]
    s[left] = s[right]
    s[right] = temp
    left += 1
    right -= 1

reversed_str = "".join(s)
assert reversed_str == "97531"
number = int(reversed_str)
ans = number % 10
assert ans == 1
print("OK prog.data.strings-2")
