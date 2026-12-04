#!/usr/bin/env python3
"""Ringkas keluaran get_post_performance (Tebar) jadi tabel kecil yang bisa dibaca agen.

Pemakaian:
  python3 rank.py <file.json | -> [--min-age-hours 72] [--top 5] [--tz-offset 7] [--now ISO]

  file.json : hasil get_post_performance yang disimpan ke disk. Boleh berbentuk
              {"performance": {...}} atau dibungkus {"structuredContent": {...}}.
              Pakai "-" untuk membaca dari stdin.
  --tz-offset : selisih jam dari UTC untuk tabel jam tayang (default 7 = WIB).

Aturan: metrik null berarti "tidak tersedia", BUKAN 0. Post tanpa nilai views
dikeluarkan dari statistik views dan jumlahnya dilaporkan.
"""
import argparse, json, sys, statistics as st
from datetime import datetime, timezone, timedelta


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def metric(p, k):
    """Nilai metrik, atau None bila platform tidak menyediakannya (beda dari 0)."""
    for m in p.get("metrics", []):
        if m.get("metric") == k:
            return m.get("value")
    return None


def has(posts, k):
    return any(metric(p, k) is not None for p in posts)


def med(xs):
    return st.median(xs) if xs else 0


def mult(p):
    return (p.get("outlier") or {}).get("multiplier")


ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--min-age-hours", type=float, default=72)
ap.add_argument("--top", type=int, default=5)
ap.add_argument("--now", default=None)
ap.add_argument("--tz-offset", type=float, default=7)
a = ap.parse_args()

raw = json.load(sys.stdin if a.file == "-" else open(a.file, encoding="utf-8"))
raw = raw.get("structuredContent", raw)
perf = raw.get("performance", raw)
tzname = f"UTC{a.tz_offset:+g}" + (" (WIB)" if a.tz_offset == 7 else "")
tz = timezone(timedelta(hours=a.tz_offset))

now = ts(a.now) if a.now else datetime.now(timezone.utc)
cut = now - timedelta(hours=a.min_age_hours)
allp = perf["posts"]
posts = [p for p in allp if ts(p["published_at"]) <= cut and not p.get("deleted_on_platform")]
print(f"Rentang {perf['from']} s/d {perf['to']} | total {len(allp)} post | dianalisa {len(posts)} (umur >= {a.min_age_hours:g} jam)")
if len(posts) < 20:
    print(f"PERINGATAN: sampel {len(posts)} post (<20). Pola di bawah hanya petunjuk, bukan kesimpulan.")

vp = [p for p in posts if metric(p, "views") is not None]
if len(vp) < len(posts):
    print(f"Catatan: {len(posts)-len(vp)} post tanpa nilai views (null), dikeluarkan dari statistik views.")
if not vp:
    raise SystemExit(0)

views = [metric(p, "views") for p in vp]
M = med(views)
print(f"Median views {M:g} | maks {max(views)}")

keys = ("completion_rate", "skip_rate", "average_view_duration", "shares", "saves",
        "follows", "reactions", "post_clicks", "replies")
for k in keys:
    if has(posts, k):
        vals = [metric(p, k) for p in posts if metric(p, k) is not None]
        print(f"  {k}: median {med(vals):g}, total {sum(vals):g}, ada di {len(vals)}/{len(posts)} post")
absent = [k for k in ("completion_rate", "skip_rate", "shares", "saves", "follows") if not has(posts, k)]
if absent:
    print("  Tidak tersedia dari platform ini: " + ", ".join(absent))
if has(posts, "follows"):
    print(f"  Post tanpa follower baru: {sum(1 for p in posts if metric(p,'follows')==0)}/{len(posts)}")


def rel(p):
    v = metric(p, "views")
    return v / M if M else 0


def row(p):
    m = mult(p)
    parts = [
        ts(p["published_at"]).astimezone(tz).strftime("%Y-%m-%d %H:%M"),
        f"views {metric(p,'views')}",
        f"{rel(p):.1f}x median akun",
        f"kelipatan Tebar {('x'+format(m,'g')) if m is not None else 'tidak ada'}",
    ]
    for k, lab in (("completion_rate", "comp"), ("skip_rate", "skip"), ("average_view_duration", "avg"),
                   ("shares", "share"), ("saves", "save"), ("follows", "follow"), ("reactions", "react")):
        v = metric(p, k)
        if v is not None:
            parts.append(f"{lab} {v}")
    parts.append(repr(p.get("text", "")[:80]) + f" id={p.get('post_id') or p.get('id') or '?'}")
    return " | ".join(parts)


byv = sorted(vp, key=lambda p: -metric(p, "views"))
print(f"\nTERATAS menurut VIEWS MENTAH (termasuk post tanpa kelipatan Tebar), waktu {tzname}:")
for p in byv[:a.top]:
    print("  " + row(p))

withm = [p for p in vp if mult(p) is not None]
print(f"\nTERATAS menurut KELIPATAN TEBAR ({len(withm)} dari {len(vp)} post punya kelipatan; basis = 10 post sebelumnya):")
for p in sorted(withm, key=lambda p: -mult(p))[:a.top]:
    print("  " + row(p))

print("\nTERBAWAH menurut VIEWS MENTAH:")
for p in byv[::-1][:a.top]:
    print("  " + row(p))

# Kelipatan Tebar yang menyesatkan: terbaca jelek padahal wajar terhadap median akun (basis 10 post sebelumnya tinggi)
mis = [p for p in withm if mult(p) < 0.6 and rel(p) >= 0.8]
if mis:
    print(f"\nKELIPATAN TEBAR MENYESATKAN: {len(mis)} post terbaca < 0.6x padahal >= 0.8x median akun (basis sebelumnya terlalu tinggi). Contoh:")
    for p in sorted(mis, key=lambda p: -rel(p))[:3]:
        print("  " + row(p))

by_week = {}
for p in vp:
    d = ts(p["published_at"]).astimezone(tz).date()
    wk = (d - timedelta(days=d.weekday())).isoformat()
    by_week.setdefault(wk, []).append(metric(p, "views"))
print("\nMEDIAN VIEWS PER MINGGU (Senin awal minggu | jumlah post | median; minggu terakhir mungkin belum penuh):")
for wk in sorted(by_week):
    print(f"  {wk} | {len(by_week[wk])} | {med(by_week[wk]):g}")

hrs = {}
for p in vp:
    hrs.setdefault(ts(p["published_at"]).astimezone(tz).hour, []).append(metric(p, "views"))
good = {h: v for h, v in hrs.items() if len(v) >= 3}
if good:
    print(f"\nJAM TAYANG {tzname} (>=3 post) | jumlah | median views:")
    for h in sorted(good):
        print(f"  {h:02d}:00 | {len(good[h])} | {med(good[h]):g}")
