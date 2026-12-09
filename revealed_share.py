#!/usr/bin/env python3
"""revealed_share.py - how much BTC in a list of addresses sits behind already-revealed public keys.

An address "has revealed keys" once it has spent any output: the spend puts its public key(s)
(or the full multisig script) on-chain. Coins still sitting there are exposed to a future
quantum attacker; coins at never-spent hash-based addresses (P2PKH/P2SH/P2WPKH/P2WSH) are not.
(P2PK, bare multisig and P2TR outputs expose keys even unspent; flagged separately.)

Usage:
  python3 revealed_share.py addresses.txt          # one address per line ('#' comments ok)
  python3 revealed_share.py addr1 addr2 ...
Data: public Esplora API (blockstream.info, fallback mempool.space). No keys, no accounts.
"""
import json, sys, time, urllib.request

APIS = ["https://blockstream.info/api", "https://mempool.space/api"]


def get(path):
    for i in range(6):
        try:
            req = urllib.request.Request(APIS[i % 2] + path, headers={"User-Agent": "revealed-share/1.0"})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:
            time.sleep(1 + i)
    raise RuntimeError("API unreachable: " + path)


def main(args):
    if len(args) == 1 and not args[0].startswith(("1", "3", "bc1")):
        args = [l.split("#")[0].strip() for l in open(args[0])]
    addrs = [a for a in args if a]
    if not addrs:
        sys.exit(__doc__)
    tot = rev = keyexp = 0
    rows = []
    for a in addrs:
        cs = get("/address/" + a)["chain_stats"]
        bal = (cs["funded_txo_sum"] - cs["spent_txo_sum"]) / 1e8
        spent = cs["spent_txo_count"]
        taproot = a.lower().startswith("bc1p")
        tot += bal
        if spent > 0:
            rev += bal
        elif taproot:
            keyexp += bal
        rows.append((bal, a, spent, "revealed" if spent else ("taproot-key-in-output" if taproot else "hidden")))
    for bal, a, spent, st in sorted(rows, reverse=True):
        print(f"{bal:16,.8f}  {a}  spent_outputs={spent:<6} {st}")
    print(f"\n{len(addrs)} addresses, {tot:,.8f} BTC")
    if tot:
        print(f"behind revealed keys: {rev:,.8f} BTC ({rev / tot:.2%})")
        print(f"taproot (key in output, never spent): {keyexp:,.8f} BTC ({keyexp / tot:.2%})")
        print(f"hidden (never-spent hash addresses): {tot - rev - keyexp:,.8f} BTC ({(tot - rev - keyexp) / tot:.2%})")


if __name__ == "__main__":
    main(sys.argv[1:])
