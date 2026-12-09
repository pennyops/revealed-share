# revealed-share

How much bitcoin in a set of addresses sits behind public keys that are already on-chain?

Once an address spends any output, its public key (or full multisig script) is public. Coins left at that address, or sent back to it later, are what a future quantum attacker could take. Coins at never-spent hash addresses aren't exposed that way. Proof-of-reserve pages publish totals; this script adds the one number they leave out.

```
python3 revealed_share.py elsalvador_onbtc.txt
python3 revealed_share.py custodians_ge1000btc.txt
python3 revealed_share.py bc1q... 3J98...
```

No dependencies, no keys. It reads the public Esplora API (blockstream.info, with mempool.space as fallback).

Results on 2026-12-09:

- El Salvador's published reserve (20 addresses, 7,859.37 BTC): 0.00001111 BTC behind revealed keys. The 500 BTC vaults have never been spent. Daily purchases collect in one accumulator address, which is periodically spent in full into a fresh vault plus a fresh accumulator.
- Custodial addresses holding at least 1,000 BTC in DefiLlama's bitcoin-book lists (114 addresses): most of the balance sits at addresses that have already spent outputs.

Caveats: taproot (bc1p) outputs expose a key even when unspent; the script reports them separately. Labels for the custodian list come from a third party.

License: MIT.
