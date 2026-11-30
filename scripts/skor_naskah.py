#!/usr/bin/env python3
"""
Skor naskah animasi pendek Indonesia (6 genre) — lapisan otomatis.

Input: file teks naskah. Satu baris = satu kalimat VO/dialog.
  - Boleh pakai timestamp di depan: "12: teks" atau "0:12 teks" (detik).
  - Tanpa timestamp -> waktu diestimasi dari jumlah kata (default 2.0 kata/detik).
  - Baris diawali "#" diabaikan. "[SFX ...]" / "[CUT ...]" / "[MUSIK ...]" dihitung 1.5 detik.
  - "[VISUAL ...]" = overlay (0 detik). Tulis teks hook di layar sebagai baris pertama, mis.
      0: [VISUAL teks hook: "BON 139RIBU ATAS NAMA GUE"]
    Tanpa baris ini skor kena -3 (hook visual frame 0:00 belum ada). Pakai --no-visual buat
    transkrip channel lain yang visualnya nggak dicek.
Opsi:
  --genre         komedi-horor | horor | komedi-pov | fantasi | drama | sketsa (default: komedi-horor)
  --part N        nomor part (1 = cerita baru / berdiri sendiri)
  --caption "..." caption TikTok yang akan dipakai
  --wps 2.0       kecepatan bicara (kata per detik)
  --no-visual     lewati cek teks hook visual frame 0:00
  --json          output format JSON

Output: skor komponen otomatis (maks 45 dari 100) + daftar flag.
Sisa 55 poin dinilai lewat rubrik manual sesuai genre.
"""
import argparse
import json
import re

NUM = re.compile(
    r"(\d|rp\.?\s?\d|\bjam\b|\bribu\b|\bjuta\b|\bmiliar\b|\bsatu\b|\bdua\b|\btiga\b|\bempat\b|\blima\b|"
    r"\benam\b|\btujuh\b|\bdelapan\b|\bsembilan\b|\bsepuluh\b|\bbelas\b|\bpuluh\b|\bratus\b|\bmalem\b|\bmalam\b)",
    re.I,
)
ODD = re.compile(
    r"(jangan|pantangan|nggak boleh|tidak boleh|aturan|wajib|tiba-tiba|ternyata|kok|aneh|hilang|ilang|ludes|"
    r"atas nama|nggak ada|tidak ada|sendiri|kosong|kuburan|makam|nangis|ketok|ngetuk|bisik|setan|hantu|"
    r"kunti|pocong|tuyul|bukan orang|siapa|angker|kesurupan)",
    re.I,
)
LOCAL = re.compile(
    r"(warkop|warung|kantin|gang|rt\b|pak rt|ronda|pos ronda|malam jumat|malem jumat|malem selasa|kliwon|"
    r"tahu isi|gorengan|seblak|bakso|nasi uduk|cengek|bon|utang|kos|kosan|kontrakan|motor|ojol|angkot|krl|"
    r"mushola|masjid|tahlil|sekolah|ujian|uas|mamah|mama|abah|emak|bapak|ibu|mang|bu |pak |teh |kang |"
    r"gaji|rupiah|parkir|rumah)",
    re.I,
)
BAD_OPEN = re.compile(
    r"^\s*(kata|lanjutan|part|bagian|episode|eps|hai|halo|haloo|please|kenalin|sebelumnya|di part|"
    r"oke|jadi gini|guys|gaes|follow)",
    re.I,
)
CTA = re.compile(
    r"(follow|komen|comment|like|share|subscribe|tulis di kolom|ketik [abc]|link di bio|youtube|part \d+ besok|besok jam)",
    re.I,
)
SPOIL = re.compile(r"(bukan orang|ternyata setan|ternyata hantu|ternyata (dia )?(kunti|pocong|tuyul|jin))", re.I)
CAPTION_SPOIL = re.compile(
    r"(ngundang setan|ternyata (setan|hantu|kunti|pocong|tuyul)|pelakunya (setan|hantu))",
    re.I,
)

POV_HOOK = re.compile(
    r"(ditawarin|disuruh|kerjaan|dibayar|bayar|utang|pinjem|gaji|bos|tetangga|emak|guru|prank|parkir|ganti)",
    re.I,
)
FANTASI_HOOK = re.compile(
    r"(di dunia|setiap orang|punya kekuatan|level|status|kutukan|jodoh|takdir|sistem|simbol|angka di|tandanya)",
    re.I,
)
DRAMA_HOOK = re.compile(
    r"(suami|istri|poligami|selingkuh|obsesif|keluarga|anak|kakak|adik|mertua|warisan|pilih kasih|fitnah|diusir|nikah)",
    re.I,
)
SKETSA_HOOK = re.compile(
    r"(absen|kena marah|masuk surga|parkir|sopir|emang|kenapa|kalo|kalau|saat|versi|prank|ketika|ngejokes)",
    re.I,
)

GENRES = {
    "komedi-horor": {
        "label": "Komedi Horor (Kacaurus, Tahilalats rumah angker, Disitu Ada Setan)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": True,
        "hook_rx": ODD,
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+lagi\b|di (kampung|warkop|rumah|gang|sekolah|kosan))", re.I),
        "hook_hint": "Detik 0–5 belum ada kejanggalan/aturan/konflik.",
        "dur_label": "55–150s",
        "rubrik": """
LAPISAN MANUAL [komedi-horor] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook terasa (0–8): dibaca tanpa konteks, bikin orang berhenti scroll nggak?
  M2 Misteri (0–20): part 1 -> penonton beneran nebak 50/50 (hantu atau manusia/prank). Part 2+ -> ada pertanyaan BARU yang jelas.
  M3 Punchline tengah (0–15): minimal 1 momen ketawa di 30–60% durasi; lucu dari karakter/situasi, bukan hantunya yang dibuat lucu.
  M4 Ending (0–12): dibelokkan di 5–8 detik terakhir dan bisa diceritain ulang dalam 1 kalimat.
     Part 1 / tengah: MEMBELOKKAN tapi NINGGALIN pertanyaan A/B (setan atau manusia?). Kalau udah pasti setan, maks 6.
     Part tamat: boleh reveal tuntas, nilai dari seberapa merinding/lucu.""",
    },
    "horor": {
        "label": "Horor Cerita (Kelir Malam, Rawi, Dhot Design seri misteri)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": True,
        "hook_rx": ODD,
        "open_rx": re.compile(r"^\s*(di (kampung|desa|kosan|asrama|rumah|sekolah|warkop|gang)|pantangan|jangan pernah)", re.I),
        "hook_hint": "Detik 0–5 belum ada aturan/pantangan/kejadian ganjil di lokasi spesifik.",
        "dur_label": "55–150s",
        "rubrik": """
LAPISAN MANUAL [horor] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook aturan/lokasi (0–8): ada larangan spesifik / pesan orang tua / tempat angker langsung di 0–5 detik?
  M2 Eskalasi horor & misteri (0–20): suasana makin menekan, penonton penasaran siapa/kenapa aturan dilanggar.
  M3 Detail suasana nyata (0–15): pacing lega (±1,6 kata/dtk), bunyi/objek keseharian kerasa nyata (bukan jumpscare murahan).
  M4 Ending ganjil (0–12): ditutup 1 detail/kalimat ganjil di 5–8 detik terakhir yang bikin merinding & kebayang terus.""",
    },
    "komedi-pov": {
        "label": "Komedi POV Sehari-hari (Kacaurus, Vernalta)",
        "sweet": (50, 150),
        "ok": (35, 200),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{POV_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+(lagi|ditawarin|disuruh|baru)\b|bayangin|pernah nggak)", re.I),
        "hook_hint": "Detik 0–5 belum ada situasi biasa + dilema/kejadian aneh atau angka konkret.",
        "dur_label": "50–150s",
        "rubrik": """
LAPISAN MANUAL [komedi-pov] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook POV relatable (0–8): langsung kerasa 'gue banget' + ada kejadian/dilema absurd di detik 0–5?
  M2 Eskalasi masalah (0–20): masalah makin runyam dengan logika kocak atau detail angka/transaksi konkret.
  M3 Punchline tengah (0–15): minimal 1–2 komedi situasional/reaksi karakter di tengah durasi.
  M4 Klimaks/balik realita (0–12): penutup pecah atau nyelekit di akhir yang gampang diceritain ulang (shareable).""",
    },
    "fantasi": {
        "label": "Fantasi Aturan Dunia (Bloxyku)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{FANTASI_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*(di dunia( ini)?|setiap orang|di sini setiap)", re.I),
        "hook_hint": "Detik 0–5 belum langsung jelasin aturan dunia unik + dampaknya ke tokoh.",
        "dur_label": "55–150s",
        "rubrik": """
LAPISAN MANUAL [fantasi] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook aturan dunia (0–8): konsep 'di dunia ini...' langsung kebayang dalam 1–2 kalimat awal?
  M2 Taruhan emosional (0–20): aturan dunia itu langsung bikin tokoh terancam, terhina, atau diuji (romansa/nasib).
  M3 Komplikasi & rahasia (0–15): ada benturan kepentingan atau rahasia status karakter di tengah cerita.
  M4 Cliffhanger / ganti POV (0–12): ending ngegantung kuat atau membuka pintu POV karakter lain di part berikutnya.""",
    },
    "drama": {
        "label": "Drama Keluarga & Relasi (Random Animasi, Tekotok)",
        "sweet": (90, 420),
        "ok": (60, 480),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{DRAMA_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+(nggak nyangka|capek|diusir|baru tau)|kenapa selalu)", re.I),
        "hook_hint": "Detik 0–5 belum langsung lempar konflik relasi/ketidakadilan atau situasi memanas.",
        "dur_label": "90–420s",
        "rubrik": """
LAPISAN MANUAL [drama] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook konflik memanas (0–8): langsung kelihatan siapa yang tersakiti/dikhianati atau konflik ketidakadilannya?
  M2 Simpati & taruhan relasi (0–20): penonton langsung memihak tokoh utama dan ikut gemas sama antagonis.
  M3 Titik balik tengah (0–15): ada konfrontasi, kebohongan terbongkar, atau ledakan emosi di bagian tengah.
  M4 Karma / cliffhanger serial (0–12): ada balasan yang memuaskan atau cliffhanger tajam buat part lanjutan.""",
    },
    "sketsa": {
        "label": "Sketsa Cepat & Bahasa Daerah (Mantoon, Anw Cartoon, Tahilalats pendek)",
        "sweet": (15, 45),
        "ok": (10, 65),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{POV_HOOK.pattern}|{SKETSA_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*(saat|ketika|pas|absen|kenapa|emang|kalo|kalau|versi)", re.I),
        "hook_hint": "Detik 0–5 kurang cepat masuk ke premis/situasi lucu tanpa basa-basi.",
        "dur_label": "15–45s",
        "rubrik": """
LAPISAN MANUAL [sketsa] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook instan 0–2 dtk (0–8): premisnya langsung ketangkep di layar & dialog pertama tanpa penjelasan panjang?
  M2 Padat tanpa jeda mati (0–20): tiap kalimat langsung dorong ke komedi, nol kalimat pengisi/basa-basi.
  M3 Dialog hidup / lokalitas (0–15): celetukan natural (boleh bahasa daerah/logat khas) yang bikin komunitinya relate.
  M4 Punchline & tag-ability (0–12): punchline akhir meledak bikin orang langsung pengen tag teman di komen.""",
    },
}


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
        else:
            text = s
        if re.match(r"^\[visual", text, re.I):
            out.append({"t": t, "text": text, "words": 0, "visual": True})
            continue
        if re.match(r"^\[(sfx|cut|musik)", text, re.I):
            out.append({"t": t, "text": text, "words": 0})
            t += 1.5
            continue
        words = len(re.findall(r"\w+", text))
        out.append({"t": round(t, 1), "text": text, "words": words})
        t += max(words / wps, 0.8)
    dur = out[-1]["t"] + max(out[-1]["words"] / wps, 1.0) if out else 0
    return out, round(dur, 1)


def window(lines, a, b):
    return " ".join(l["text"] for l in lines if a <= l["t"] < b and not l.get("visual"))


def score(lines, dur, part, caption, genre="komedi-horor", cek_visual=True):
    cfg = GENRES[genre]
    flags, pts = [], {}
    visuals = [l for l in lines if l.get("visual")]
    lines = [l for l in lines if not l.get("visual")]
    first = lines[0]["text"] if lines else ""
    h3 = window(lines, 0, 5.5)
    h8 = window(lines, 0, 8.5)

    # A. Hook 0–5 detik (otomatis 0–12)
    a = 0
    if cfg["hook_rx"].search(h3):
        a += 6
    else:
        flags.append(cfg["hook_hint"])
    if NUM.search(h3) or LOCAL.search(h3):
        a += 3
    if BAD_OPEN.search(first):
        a -= 6
        flags.append(f'Kalimat pertama dibuka pola lemah: "{first[:50]}"')
    if cfg["open_rx"].search(first):
        a += 3
    pts["hook_auto"] = max(0, min(12, a))

    # B. Detail konkret sebelum detik 8 (0–8)
    b = 0
    if NUM.search(h8):
        b += 5
    else:
        flags.append("Belum ada angka/jam/nominal sebelum detik 8.")
    if LOCAL.search(h8):
        b += 3
    pts["konkret"] = b

    # C. Relate lokal di seluruh naskah (0–10)
    full = " ".join(l["text"] for l in lines)
    loc = set(m.group(0).lower().strip() for m in LOCAL.finditer(full))
    pts["lokal_auto"] = min(10, len(loc) * 2)
    if len(loc) < 3 and genre != "fantasi":
        flags.append("Detail lokal tipis (<3 penanda: warkop/RT/rumah/gaji/makanan/keluarga, dll).")

    # D. Struktur & durasi sesuai genre (0–8)
    d = 0
    s_min, s_max = cfg["sweet"]
    o_min, o_max = cfg["ok"]
    if s_min <= dur <= s_max:
        d += 5
    elif o_min <= dur < s_min or s_max < dur <= o_max:
        d += 3
        flags.append(f"Durasi ~{dur:.0f}s, di luar sweet spot {genre} ({cfg['dur_label']}).")
    else:
        flags.append(f"Durasi ~{dur:.0f}s terlalu {'pendek' if dur < o_min else 'panjang'} buat genre {genre} ({cfg['dur_label']}).")

    gaps = [(lines[i]["t"], lines[i + 1]["t"]) for i in range(len(lines) - 1) if lines[i + 1]["t"] - lines[i]["t"] > 5]
    if not gaps:
        d += 3
    else:
        flags.append(f"Ada {len(gaps)} celah >5 detik tanpa kalimat baru (mis. detik {gaps[0][0]:.0f}–{gaps[0][1]:.0f}).")
    pts["struktur"] = d

    # E. Penalti
    pen = 0
    tail = " ".join(l["text"] for l in lines[-2:])
    if CTA.search(tail):
        pen -= 2
        flags.append(
            "Ending ditutup CTA/polling. Twist/punchline harus datang DULU; end card hitam max 1,0–1,2 detik "
            "(uji A/B: end card hitam 3,2 dtk bikin full watch patah ke 12,8% di 1:07) atau tempel di atas adegan akhir saat audio masih jalan."
        )
    if cek_visual:
        hv = [v for v in visuals if v["t"] <= 0.5 and re.search(r"(teks|text|hook|judul)", v["text"], re.I)]
        if not hv:
            pen -= 3
            flags.append(
                "Belum ada teks hook di layar dari frame 0:00. Uji A/B: tanpa teks hook, drop 50% di detik 1; "
                "pakai teks hook, AWT naik ~2x & retensi detik 3 jadi 70–75%. Jangan animasi dari scale(0)."
            )
    if cfg["mystery"]:
        early = window(lines, 0, dur * 0.25)
        if part == 1 and SPOIL.search(early):
            pen -= 6
            flags.append('Spoiler di 25% awal ("bukan orang"/"ternyata setan"). Misteri mati sebelum mulai.')
    if part >= 2:
        if not re.search(r"(ternyata|udah ketauan|sekarang|udah \d|sejak|part|setelah)", h8, re.I):
            pen -= 4
            flags.append("Part lanjutan tapi 8 detik pertama nggak ada recap+pertanyaan baru (pola 'ternyata X. Sekarang Y').")
    if caption:
        if cfg["mystery"] and CAPTION_SPOIL.search(caption):
            pen -= 3
            flags.append("Caption ngebocorin jawaban misteri.")
        if re.match(r"^\s*(part|bagian|episode|eps)", caption, re.I):
            pen -= 2
            flags.append("Caption dibuka 'Part/Episode'. Buka pakai pertanyaan/hook.")
        if "?" not in caption and genre not in ("sketsa", "drama"):
            flags.append("Caption nggak ada pertanyaan.")
    pts["penalti"] = pen

    auto = sum(pts.values())
    return pts, max(0, auto), flags


def main():
    ap = argparse.ArgumentParser(description="Skor naskah animasi pendek Indonesia (multi-genre)")
    ap.add_argument("file")
    ap.add_argument("--genre", choices=list(GENRES.keys()), default="komedi-horor")
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--caption", default="")
    ap.add_argument("--wps", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-visual", action="store_true", help="jangan cek teks hook visual (buat transkrip channel lain)")
    a = ap.parse_args()
    lines, dur = parse(open(a.file, encoding="utf-8").read().splitlines(), a.wps)
    pts, auto, flags = score(lines, dur, a.part, a.caption, a.genre, not a.no_visual)
    res = {"genre": a.genre, "durasi_estimasi": dur, "komponen": pts, "skor_otomatis_maks45": auto, "flags": flags}
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    print(f"Genre: {a.genre} ({GENRES[a.genre]['label']}) | Durasi ~{dur:.0f}s | Skor otomatis: {auto}/45")
    for k, v in pts.items():
        print(f"  {k:12s} {v}")
    print("Flag:")
    [print("  -", f) for f in flags] or print("  (tidak ada)")
    print(GENRES[a.genre]["rubrik"])


if __name__ == "__main__":
    main()
