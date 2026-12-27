#!/usr/bin/env python3
"""Rebase the Bullets Missed counter before every redeploy.

Reads data-base and data-epoch from index.html, computes the number a visitor
sees right now with the same PRNG the page uses, then writes that number back
as the new base and stamps the current time as the new epoch.
"""
import re
import sys
import time
from pathlib import Path

HTML = Path(__file__).resolve().parents[1] / "index.html"
MASK = 0xFFFFFFFF


def imul(a, b):
    return ((a & MASK) * (b & MASK)) & MASK


def current_count(now_ms, base, epoch_ms):
    s = 0x9E3779B9

    def rnd():
        nonlocal s
        s = (s + 0x6D2B79F5) & MASK
        x = s
        x = imul(x ^ (x >> 15), x | 1)
        x = (x ^ ((x + imul(x ^ (x >> 7), x | 61)) & MASK)) & MASK
        return ((x ^ (x >> 14)) & MASK) / 4294967296.0

    n = base
    t = epoch_ms
    i = 0
    while i < 400000:
        i += 1
        gap = (16 + rnd() * 74) * 60000
        inc = 1 + int(rnd() * 4)
        if t + gap > now_ms:
            break
        t += gap
        n += inc
    return n


def main():
    html = HTML.read_text()
    m = re.search(r'id="missed-num"\s+data-base="(\d+)"\s+data-epoch="(\d+)"', html)
    if not m:
        sys.exit("missed-num data attributes not found")
    base = int(m.group(1))
    epoch = int(m.group(2))
    now = int(time.time() * 1000)
    val = current_count(now, base, epoch)
    tag = f'id="missed-num" data-base="{val}" data-epoch="{now}">{val}</b>'
    html2 = re.sub(r'id="missed-num"[^<]*>[^<]*</b>', tag, html, count=1)
    HTML.write_text(html2)
    print(f"Bullets Missed rebased: {base} -> {val}")


if __name__ == "__main__":
    main()
