#!/usr/bin/env python3
"""
Skor naskah komedi horor (Disitu Ada Setan) — lapisan otomatis.

Input: file teks naskah. Satu baris = satu kalimat VO/dialog.
  - Boleh pakai timestamp di depan: "12: teks" atau "0:12 teks" (detik).
  - Tanpa timestamp -> waktu diestimasi dari jumlah kata (default 2.0 kata/detik).
  - Baris diawali "#" diabaikan. "[SFX ...]" / "[CUT ...]" / "[MUSIK ...]" dihitung 1.5 detik.
  - "[VISUAL ...]" = overlay (0 detik). Tulis teks hook di layar sebagai baris pertama, mis.
      0: [VISUAL teks hook: "BON 139RIBU ATAS NAMA GUE"]
    Tanpa baris ini skor kena -3 (hook visual frame 0:00 belum ada). Pakai --no-visual buat
    transkrip channel lain yang visualnya nggak dicek.
Opsi:
  --part N        nomor part (1 = cerita baru / berdiri sendiri)
  --caption "..." caption TikTok yang akan dipakai
  --wps 2.0       kecepatan bicara (kata per detik)

Output: skor komponen otomatis (maks 45 dari 100) + daftar flag.
Sisa 55 poin dinilai lewat rubrik manual (lihat RUBRIK di bawah / SKILL).
"""
import argparse, re, sys, json

NUM = re.compile(r"(\d|rp\.?\s?\d|\bjam\b|\bribu\b|\bjuta\b|\bsatu\b|\bdua\b|\btiga\b|\bempat\b|\blima\b|"
                 r"\benam\b|\btujuh\b|\bdelapan\b|\bsembilan\b|\bsepuluh\b|\bbelas\b|\bpuluh\b|\bratus\b|\bmalem\b|\bmalam\b)", re.I)
ODD = re.compile(r"(jangan|pantangan|nggak boleh|tidak boleh|aturan|wajib|tiba-tiba|ternyata|kok|aneh|hilang|ilang|ludes|"
                 r"atas nama|nggak ada|tidak ada|sendiri|kosong|kuburan|makam|nangis|ketok|ngetuk|bisik|setan|hantu|"
                 r"kunti|pocong|tuyul|bukan orang|siapa)", re.I)
LOCAL = re.compile(r"(warkop|warung|kantin|gang|rt\b|pak rt|ronda|pos ronda|malam jumat|malem jumat|malem selasa|kliwon|"
                   r"tahu isi|gorengan|seblak|bakso|nasi uduk|cengek|bon|utang|kos|kosan|kontrakan|motor|ojol|angkot|krl|"
                   r"mushola|masjid|tahlil|sekolah|ujian|uas|mamah|mama|abah|emak|bapak|mang|bu |pak |teh |kang )", re.I)
BAD_OPEN = re.compile(r"^\s*(kata|lanjutan|part|bagian|episode|eps|hai|halo|haloo|please|kenalin|sebelumnya|di part|"
                      r"oke|jadi gini|guys|gaes|follow)", re.I)
CTA = re.compile(r"(follow|komen|comment|like|share|subscribe|tulis di kolom|ketik [abc]|link di bio|youtube|part \d+ besok|besok jam)", re.I)
SPOIL = re.compile(r"(bukan orang|ternyata setan|ternyata hantu|ternyata (dia )?(kunti|pocong|tuyul|jin))", re.I)
CAPTION_SPOIL = re.compile(r"(ngundang setan|ternyata (setan|hantu|kunti|pocong|tuyul)|pelakunya (setan|hantu))", re.I)

def parse(lines, wps):
    out, t = [], 0.0
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        m = re.match(r"^(?:(\d+):)?(\d+)(?:s)?\s*[:\-|]?\s+(.*)$", s)
        if m and (m.group(1) or re.match(r"^\d+\s*[:\-|s]", s)):
            mins = int(m.group(1)) if m.group(1) else 0
            t = mins * 60 + int(m.group(2)) if m.group(1) else int(m.group(2))
            text = m.group(3)
            timed = True
        else:
            text, timed = s, False
        if re.match(r"^\[visual", text, re.I):
            out.append({"t": t, "text": text, "words": 0, "visual": True}); continue
        if re.match(r"^\[(sfx|cut|musik)", text, re.I):
            out.append({"t": t, "text": text, "words": 0}); t += 1.5; continue
        words = len(re.findall(r"\w+", text))
        out.append({"t": round(t, 1), "text": text, "words": words})
        if not timed:
            t += max(words / wps, 0.8)
        else:
            t += max(words / wps, 0.8)  # dipakai kalau baris berikutnya tanpa timestamp
    dur = out[-1]["t"] + max(out[-1]["words"] / wps, 1.0) if out else 0
    return out, round(dur, 1)

def window(lines, a, b):
    return " ".join(l["text"] for l in lines if a <= l["t"] < b and not l.get("visual"))

def score(lines, dur, part, caption, cek_visual=True):
    flags, pts = [], {}
    visuals = [l for l in lines if l.get("visual")]
    lines = [l for l in lines if not l.get("visual")]
    first = lines[0]["text"] if lines else ""
    h3 = window(lines, 0, 5.5)  # hook window 0–5 detik (Kacaurus: kejanggalan muncul detik 4–5)
    h8 = window(lines, 0, 8.5)

    # A. Hook 0–5 detik (otomatis 0–12)
    a = 0
    if ODD.search(h3): a += 6
    else: flags.append("Detik 0–5 belum ada kejanggalan/aturan/konflik.")
    if NUM.search(h3) or LOCAL.search(h3): a += 3
    if BAD_OPEN.search(first): a -= 6; flags.append(f"Kalimat pertama dibuka pola lemah: \"{first[:50]}\"")
    if re.match(r"^\s*(gue|gua|aku)\s+lagi\b", first, re.I) or re.match(r"^\s*di (kampung|warkop|rumah|gang|sekolah)", first, re.I):
        a += 3
    pts["hook_auto"] = max(0, min(12, a))

    # B. Detail konkret sebelum detik 8 (0–8)
    b = 0
    if NUM.search(h8): b += 5
    else: flags.append("Belum ada angka/jam/nominal sebelum detik 8.")
    if LOCAL.search(h8): b += 3
    pts["konkret"] = b

    # C. Relate lokal di seluruh naskah (0–10)
    full = " ".join(l["text"] for l in lines)
    loc = set(m.group(0).lower().strip() for m in LOCAL.finditer(full))
    pts["lokal_auto"] = min(10, len(loc) * 2)
    if len(loc) < 3: flags.append("Detail lokal tipis (<3 penanda: warkop/RT/malem Jumat/makanan, dll).")

    # D. Struktur & durasi (0–8)
    d = 0
    if 55 <= dur <= 150: d += 5
    elif 45 <= dur < 55 or 150 < dur <= 240: d += 3; flags.append(f"Durasi ~{dur:.0f}s, di luar sweet spot 55–150s.")
    else: flags.append(f"Durasi ~{dur:.0f}s terlalu {'pendek' if dur < 45 else 'panjang'} buat format cerita.")
    # tempo: celah >5 detik tanpa info baru
    gaps = [(lines[i]["t"], lines[i+1]["t"]) for i in range(len(lines)-1) if lines[i+1]["t"] - lines[i]["t"] > 5]
    if not gaps: d += 3
    else: flags.append(f"Ada {len(gaps)} celah >5 detik tanpa kalimat baru (mis. detik {gaps[0][0]:.0f}–{gaps[0][1]:.0f}).")
    pts["struktur"] = d

    # E. Penalti
    pen = 0
    tail = " ".join(l["text"] for l in lines[-2:])
    if CTA.search(tail):
        pen -= 2; flags.append("Ending ditutup CTA/polling. Twist harus datang DULU; end card hitam max 1,2–1,5 detik (di Part 2, end card 3,2 detik bikin full watch patah dari ~28% ke 10%) atau tempel di atas adegan akhir saat audio masih jalan.")
    if cek_visual:
        hv = [v for v in visuals if v["t"] <= 0.5 and re.search(r"(teks|text|hook|judul)", v["text"], re.I)]
        if not hv:
            pen -= 3; flags.append("Belum ada teks hook di layar dari frame 0:00. Data akun: tanpa teks hook, penonton anjlok 50% di detik 1; pakai teks hook, retensi detik 3 jadi 70–75%. Jangan animasi dari scale(0).")
    early = window(lines, 0, dur * 0.25)
    if part == 1 and SPOIL.search(early):
        pen -= 6; flags.append("Spoiler di 25% awal (\"bukan orang\"/\"ternyata setan\"). Misteri mati sebelum mulai.")
    if part >= 2:
        if not re.search(r"(ternyata|udah ketauan|sekarang|udah \d|sejak)", h8, re.I):
            pen -= 4; flags.append("Part lanjutan tapi 8 detik pertama nggak ada recap+pertanyaan baru (pola 'ternyata X. Sekarang Y').")
    if caption:
        if CAPTION_SPOIL.search(caption): pen -= 3; flags.append("Caption ngebocorin jawaban misteri.")
        if re.match(r"^\s*(part|bagian|episode|eps)", caption, re.I): pen -= 2; flags.append("Caption dibuka 'Part/Episode'. Buka pakai pertanyaan.")
        if "?" not in caption: flags.append("Caption nggak ada pertanyaan.")
    pts["penalti"] = pen

    auto = sum(v for k, v in pts.items())
    return pts, max(0, auto), flags

RUBRIK = """
LAPISAN MANUAL (55 poin) — dinilai dengan membaca naskah:
  M1 Hook terasa (0–8): kalau dibaca tanpa konteks, apa orang berhenti scroll?
  M2 Misteri (0–20): part 1 -> penonton beneran nggak tau hantu/manusia. part 2+ -> ada pertanyaan BARU yang jelas.
  M3 Punchline tengah (0–15): minimal 1 momen ketawa di 30–60% durasi, lucu dari karakter, bukan hantunya yang dibuat lucu.
  M4 Ending (0–12): dibelokkan di 5–8 detik terakhir dan bisa diceritain ulang dalam 1 kalimat.
     Part 1 / part tengah: ending MEMBELOKKAN tapi NINGGALIN pertanyaan yang bisa dijawab A/B
     (setan atau manusia? siapa pelakunya?). Kalau ending udah ngasih kepastian penuh, maks 6.
     Part terakhir / cerita tamat: boleh reveal tuntas, nilai dari seberapa merinding/lucu.
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file"); ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--caption", default=""); ap.add_argument("--wps", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-visual", action="store_true", help="jangan cek teks hook visual (buat transkrip channel lain)")
    a = ap.parse_args()
    lines, dur = parse(open(a.file, encoding="utf-8").read().splitlines(), a.wps)
    pts, auto, flags = score(lines, dur, a.part, a.caption, not a.no_visual)
    res = {"durasi_estimasi": dur, "komponen": pts, "skor_otomatis_maks45": auto, "flags": flags}
    if a.json: print(json.dumps(res, ensure_ascii=False, indent=2)); return
    print(f"Durasi ~{dur:.0f}s | Skor otomatis: {auto}/45")
    for k, v in pts.items(): print(f"  {k:12s} {v}")
    print("Flag:"); [print("  -", f) for f in flags] or print("  (tidak ada)")
    print(RUBRIK)

if __name__ == "__main__":
    main()
