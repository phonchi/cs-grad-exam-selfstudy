plaintext = "RUNNING REINDEERS".replace(" ", "")
assert len(plaintext) == 16

block_size = 5
rem = len(plaintext) % block_size
if rem != 0:
    plaintext_padded = plaintext + "X" * (block_size - rem)
else:
    plaintext_padded = plaintext

assert plaintext_padded == "RUNNINGREINDEERSXXXX"

# 1-indexed permutation sigma: c_i = p_{sigma(i)}
sigma = {1: 3, 2: 5, 3: 1, 4: 2, 5: 4}
inv_sigma = {v: k for k, v in sigma.items()}

blocks = [plaintext_padded[i:i + block_size] for i in range(0, len(plaintext_padded), block_size)]
assert blocks == ["RUNNI", "NGREI", "NDEER", "SXXXX"]

cipher_blocks = [
    "".join(blk[sigma[i] - 1] for i in range(1, block_size + 1))
    for blk in blocks
]
assert cipher_blocks == ["NIRUN", "RINGE", "ERNDE", "XXSXX"]

# Verify decryption recovers original padded plaintext
decrypted_blocks = [
    "".join(cblk[inv_sigma[i] - 1] for i in range(1, block_size + 1))
    for cblk in cipher_blocks
]
assert "".join(decrypted_blocks) == plaintext_padded
assert " ".join(cipher_blocks) == "NIRUN RINGE ERNDE XXSXX"
print("OK sec.crypto.symmetric-1")
