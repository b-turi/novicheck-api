# Check wallets against the NoviCheck list, then verify a label against the root attested on Solana.
# Free, no key. Run: python check_and_verify.py
import hashlib, requests

API = "https://novicheck.com/api/v1"
wallets = ["12V72n2AMFag8PiqmuL4V96pLJf6b4i9yWJ95dRhThJj"]

# 1. labels of up to 10 wallets a call without a key (100 with one)
res = requests.get(f"{API}/check", timeout=10,
                   params={"wallets": ",".join(wallets)}).json()
for w in res["results"]:
    print(w["wallet"], [l["id"] for l in w["labels"]])

# 2. a launcher label against the root put on Solana
wallet = "12NC7q8yLVxJLPnVR9uMop4goEkv4eMW7FGRp1Awm6xU"
d = requests.get(f"{API}/proof/{wallet}", timeout=10).json()
for lab in d["labels"]:
    h = hashlib.sha256(b"\x00" + lab["leaf"].encode()).digest()
    for p in map(bytes.fromhex, lab["proof"]):
        a, b = sorted([h, p])
        h = hashlib.sha256(b"\x01" + a + b).digest()
    print(lab["label"], "matches the root:", h.hex() == d["root"])
print("root on chain:", d["on_chain"]["attestation"])
