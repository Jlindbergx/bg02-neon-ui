#!/usr/bin/env python3
"""
Compute the OTA unlock token for a Magicminer BG02.

The firmware ships with OTA locked (allowUpdate = 0). To accept an OTA
upload the miner must first receive a GET request to:

    /api/system/up?t=<T>&h=<H>

where H = first 32 hex chars of sha256("a.Defrgfdn" + str(T)).
The check only requires T to be greater than the value stored in NVS,
so a large constant T works and never needs to change.

Usage:
    python3 compute-unlock.py            # default T = 10000000000
    python3 compute-unlock.py 12345678   # custom T
"""
import sys, hashlib

T = sys.argv[1] if len(sys.argv) > 1 else "10000000000"
H = hashlib.sha256(("a.Defrgfdn" + str(T)).encode()).hexdigest()[:32]
print(f"t = {T}")
print(f"h = {H}")
print(f"unlock URL: /api/system/up?t={T}&h={H}")
