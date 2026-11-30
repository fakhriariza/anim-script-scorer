#!/usr/bin/env python3
"""
Analisis pola viral dari tiktok_data.json (hasil scripts/tiktok_collector.js).

Pakai:
  python3 analisis.py tiktok_data.json                      # ringkasan semua channel
  python3 analisis.py tiktok_data.json --channel kacaurus   # top vs flop di dalam 1 channel + transkrip awal/akhir
  python3 analisis.py tiktok_data.json --channel disituada.setan --skor   # skor tiap video yg punya transkrip

Prinsip (jangan dilanggar):
  - Bandingkan top vs flop DI DALAM channel yang sama (rasio terhadap median channel), bukan lintas channel.
  - Buang video < 3 hari (views masih naik) dan promo/kompilasi.
  - Share rate = share/play adalah sinyal utama; like & save sekunder.
"""
import argparse, json, re, time, statistics as st, os, sys

PROMO = re.compile(r"youtube|kompilasi|vol\.|terima kasih|link di bio", re.I)
FIRST = re.compile(r"\b(gue|gua|aku|gw)\b", re.I)
RULE = re.compile(r"(jangan|wajib|nggak boleh|tidak boleh|aturan|harus|pantangan)", re.I)
SERIES = re.compile(r"(part|bagian)\s*\d|cerita lengkap|\d/\d", re.I)
LATER = re.compile(r"(?:part|bagian)\s*([2-9])\b|\b([2-9])/\d", re.I)

def load(p):
    d = json.load(open(p, encoding="utf-8"))
    now = time.time()
    return [i for i in d if i.get("dur") and i.get("play") and now - i.get("create", now) > 3 * 86400]

def med(x): return st.median(x) if x else 0
def pct(a, b): return 100 * a / b if b else 0

def ringkas(items):
    by = {}
    for i in items: by.setdefault(i["author"], []).append(i)
    rows = []
    for a, v in by.items():
        if len(v) < 5: continue
        m = med([i["play"] for i in v])
        rows.append((a, len(v), m, max(i["play"] for i in v), med([pct(i["share"], i["play"]) for i in v])))
    rows.sort(key=lambda r: -r[2])
    print(f"{'channel':28s} {'n':>4s} {'median':>10s} {'max':>11s} {'share%':>7s}")
    for r in rows: print(f"{r[0]:28s} {r[1]:4d} {r[2]:10,.0f} {r[3]:11,.0f} {r[4]:7.2f}")

    # efek fitur di dalam channel (rasio vs median channel)
    def eff(name, rx):
        yes, no = [], []
        for a, v in by.items():
            if len(v) < 8: continue
            m = med([i["play"] for i in v]) or 1
            for i in v:
                (yes if rx.search(i.get("desc") or "") else no).append(i["play"] / m)
        print(f"  {name:22s} ya: {med(yes):.2f}x (n={len(yes)})  tidak: {med(no):.2f}x (n={len(no)})")
    print("\nEfek fitur caption (rasio views vs median channel sendiri; >1 = di atas rata2 channel):")
    eff("POV orang pertama", FIRST); eff("aturan/larangan", RULE); eff("series/part", SERIES); eff("part lanjutan (2+)", LATER)

def channel(items, a, skor=False):
    v = sorted([i for i in items if i["author"] == a and not PROMO.search(i.get("desc") or "")], key=lambda i: -i["play"])
    if not v: print("Channel nggak ketemu / data kosong."); return
    m = med([i["play"] for i in v])
    print(f"@{a}: {len(v)} video, median {m:,.0f}")
    q = max(3, len(v) // 4)
    for label, grp in (("TOP", v[:q]), ("FLOP", v[-q:])):
        print(f"\n== {label} {q}: durasi median {med([i['dur'] for i in grp]):.0f}s, share {med([pct(i['share'], i['play']) for i in grp]):.2f}%")
        for i in grp[:6]:
            print(f"- {i['play']:>10,} ({i['play']/m:.1f}x) {i['dur']}s sh{pct(i['share'], i['play']):.2f}% | {(i.get('desc') or '')[:90]}")
            if i.get("transcript"):
                lines = i["transcript"].splitlines()
                print("    awal :", " / ".join(lines[:5])[:220])
                print("    akhir:", " / ".join(lines[-3:])[:160])
    if skor:
        here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
        import skor_naskah as sk
        print("\n== Skor otomatis (maks 45) untuk video yang punya transkrip")
        for i in sorted(v, key=lambda i: i["create"]):
            if not i.get("transcript"): print(f"- {i['id']} {i['play']:,} views: tanpa transkrip (baca subtitle di layar manual)"); continue
            lines, dur = sk.parse(i["transcript"].splitlines(), 2.0)
            pm = LATER.search(i.get("desc") or "")
            pts, auto, flags = sk.score(lines, dur, 2 if pm else 1, i.get("desc") or "", cek_visual=False)
            print(f"- {i['id']} {i['play']:,} views: otomatis {auto}/45 | " + "; ".join(flags[:3]))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data"); ap.add_argument("--channel"); ap.add_argument("--skor", action="store_true")
    a = ap.parse_args()
    items = load(a.data)
    channel(items, a.channel, a.skor) if a.channel else ringkas(items)
