# -*- coding: utf-8 -*-
"""veri/dizin.json: her döşeme katmanında hangi döşemelerin var olduğu
(uygulama okyanusta olmayan döşemeyi istemesin diye). Üreticilerden sonra koş.

    python gercek/uret/dizin.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402


def main():
    d = {}
    for kat in sorted(os.listdir(O.VERI)):
        yol = os.path.join(O.VERI, kat)
        if not os.path.isdir(yol):
            continue
        sev = {}
        for z in sorted(os.listdir(yol), key=int):
            ad = sorted(os.listdir(os.path.join(yol, z)))
            uz = ad[0].rsplit(".", 1)[1] if ad else ""
            sev[z] = [a.rsplit(".", 1)[0] for a in ad]
        d[kat] = {"uzanti": uz, "ust": max(int(z) for z in sev), "var": sev}
    with open(os.path.join(O.VERI, "dizin.json"), "w") as f:
        json.dump(d, f, separators=(",", ":"))
    print({k: (v["ust"], sum(len(x) for x in v["var"].values())) for k, v in d.items()})


if __name__ == "__main__":
    main()
