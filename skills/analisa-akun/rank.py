#!/usr/bin/env python3
"""Ringkas keluaran get_post_performance (Tebar) jadi tabel kecil yang bisa dibaca agen.

Pemakaian:
  python3 rank.py <file.json> [--min-age-hours 72] [--top 5] [--now 2026-12-04T03:00:00Z]

File.json adalah hasil get_post_performance yang disimpan ke disk oleh MCP.
Hanya post yang sudah berumur >= min-age-hours yang dianalisa, karena angka
24 jam pertama belum stabil.
"""
import argparse, json, statistics as st
from datetime import datetime, timezone, timedelta

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def metric(p, k):
    """Nilai metrik, atau None bila platform tidak menyediakannya (beda dari 0)."""
    for m in p.get("metrics", []):
        if m.get("metric") == k:
            return m.get("value")
    return None

def num(p, k):
    v = metric(p, k)
    return v if v is not None else 0

def has(posts, k):
    return any(metric(p, k) is not None for p in posts)

def med(xs):
    return st.median(xs) if xs else 0

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--min-age-hours", type=float, default=72)
ap.add_argument("--top", type=int, default=5)
ap.add_argument("--now", default=None)
a = ap.parse_args()

with open(a.file, encoding="utf-8") as f:
    perf = json.load(f)["performance"]
now = ts(a.now) if a.now else datetime.now(timezone.utc)
cut = now - timedelta(hours=a.min_age_hours)
allp = perf["posts"]
posts = [p for p in allp if ts(p["published_at"]) <= cut and not p.get("deleted_on_platform")]
print(f"Rentang {perf['from']} s/d {perf['to']} | total {len(allp)} post | dianalisa {len(posts)} (umur >= {a.min_age_hours:g} jam)")
if len(posts) < 20:
    print(f"PERINGATAN: sampel {len(posts)} post (<20). Pola di bawah hanya petunjuk, bukan kesimpulan.")
if not posts:
    raise SystemExit(0)

views = [num(p, "views") for p in posts]
print(f"Median views {med(views):g} | maks {max(views)}")
avail = [k for k in ("completion_rate","skip_rate","average_view_duration","shares","saves","follows","reactions","post_clicks","replies")
         if has(posts, k)]
absent = [k for k in ("completion_rate","skip_rate","shares","saves","follows") if k not in avail]
for k in avail:
    vals = [metric(p, k) for p in posts if metric(p, k) is not None]
    print(f"  {k}: median {med(vals):g}, total {sum(vals):g}, ada di {len(vals)}/{len(posts)} post")
if absent:
    print("  Tidak tersedia dari platform ini: " + ", ".join(absent))
if has(posts, "follows"):
    print(f"  Post tanpa follower baru: {sum(1 for p in posts if metric(p,'follows')==0)}/{len(posts)}")

def row(p):
    mult = (p.get("outlier") or {}).get("multiplier")
    parts = [f"{p['published_at'][:16]}Z", f"x{mult if mult is not None else '?'}", f"views {num(p,'views')}"]
    for k, lab in (("completion_rate","comp"),("skip_rate","skip"),("average_view_duration","avg"),
                   ("shares","share"),("saves","save"),("follows","follow"),("reactions","react")):
        v = metric(p, k)
        if v is not None:
            parts.append(f"{lab} {v}")
    parts.append(repr(p.get("text","")[:80]))
    return " | ".join(parts)

withm = [p for p in posts if (p.get("outlier") or {}).get("multiplier") is not None]
if len(withm) < len(posts):
    print(f"Catatan: {len(posts)-len(withm)} post tanpa kelipatan (basis tidak ada), dikeluarkan dari peringkat.")
ranked = sorted(withm, key=lambda p: -p["outlier"]["multiplier"])
print("\nTERATAS (kelipatan terhadap median 10 post sebelumnya):")
for p in ranked[:a.top]: print("  " + row(p))
print("\nTERBAWAH:")
for p in ranked[-a.top:][::-1]: print("  " + row(p))

# Deteksi format jenuh: median views per minggu
by_week = {}
for p, v in zip(posts, views):
    d = ts(p["published_at"]).date()
    wk = (d - timedelta(days=d.weekday())).isoformat()
    by_week.setdefault(wk, []).append(v)
print("\nMEDIAN VIEWS PER MINGGU (awal minggu | jumlah post | median):")
for wk in sorted(by_week):
    print(f"  {wk} | {len(by_week[wk])} | {med(by_week[wk]):g}")

# Jam tayang (UTC), hanya jika sampel cukup
hrs = {}
for p, v in zip(posts, views):
    hrs.setdefault(ts(p["published_at"]).hour, []).append(v)
good = {h: v for h, v in hrs.items() if len(v) >= 3}
if good:
    print("\nJAM TAYANG UTC (>=3 post) | jumlah | median views:")
    for h in sorted(good): print(f"  {h:02d}:00 | {len(good[h])} | {med(good[h]):g}")
