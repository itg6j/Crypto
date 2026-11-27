import hashlib
from Crypto.Cipher import AES
from Crypto.Util.number import long_to_bytes
from Crypto.Util.Padding import unpad
p = int(input("[+] Enter p : "))
q = int(input("[+] Enter q : "))
g = int(input("[+] Enter g : "))
y = int(input("[+] Enter y (public key) : "))
m1 = input(b"[+] Enter m1")
m2 = input(b"[+] Enter m1")
r = int(input("[+] Enter r : "))
s1 = int(input("[+] Enter s1 : "))
s2 = int(input("[+] Enter s2 : "))
ivs = input("[+] Enter iv : ")
cts = input("[+] Enter ct : ")
iv = bytes.fromhex(ivs)
ct = bytes.fromhex(cts)
hashes = {
    "sha256": lambda m: int.from_bytes(hashlib.sha256(m).digest(), "big"),
    "sha1": lambda m: int.from_bytes(hashlib.sha1(m).digest(), "big"),
    "md5": lambda m: int.from_bytes(hashlib.md5(m).digest(), "big"),
}
x = None
for name, h_fn in hashes.items():
    h1, h2 = h_fn(m1), h_fn(m2)
    k = ((h1 - h2) * pow(s1 - s2, -1, q)) % q
    cand_x = ((s1 * k - h1) * pow(r, -1, q)) % q
    if pow(g, cand_x, p) == y:
        print(f"[+] Hash: {name}")
        print(f"[+] k = {k}")
        print(f"[+] x = {cand_x}")
        x = cand_x
        break
if x is not None:
    keys = {
        "sha256(long_to_bytes(x))": hashlib.sha256(long_to_bytes(x)).digest(),
        "sha256(str(x))": hashlib.sha256(str(x).encode()).digest(),
        "md5(long_to_bytes(x))": hashlib.md5(long_to_bytes(x)).digest(),
        "md5(str(x))": hashlib.md5(str(x).encode()).digest(),
        "sha256(long_to_bytes(x))[:16]": hashlib.sha256(long_to_bytes(x)).digest()[:16],
        "sha256(str(x))[:16]": hashlib.sha256(str(x).encode()).digest()[:16],
    }
    for label, key in keys.items():
        try:
            pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), AES.block_size)
            print(f"[+] Flag ({label}): {pt.decode(errors='replace')}")
        except Exception:
            pass
