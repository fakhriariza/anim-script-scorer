# Skor Naskah Komedi Horor

[![Python 3](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](#1-cli-python-tanpa-install-library-tambahan)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](#1-cli-python-tanpa-install-library-tambahan)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Claude%20%7C%20Antigravity-orange)](#2-skill-untuk-claude-code--google-antigravity)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

**AI Agent Skill + CLI Python** untuk menilai kualitas dan potensi viral naskah **animasi komedi-horor / storytelling pendek Indonesia** (TikTok, Reels, Shorts) dengan skala **100 poin** — sebelum lu buang waktu render audio & 3D/2D.

Dibangun dari **riset 849 video animasi Indonesia** (70 transkrip ber-timestamp dari Kacaurus, Kelir Malam, Bloxyku, dll.) dan **uji A/B langsung** di akun [@disituada.setan](https://www.tiktok.com/@disituada.setan).

---

## Kenapa perlu dinilai sebelum produksi?

Di lapangan, naskah yang kelihatan "seru" sering jeblok cuma gara-gara **detik 0–5 kurang greget**, **nggak ada detail lokal yang bikin relate**, atau **end card hitam yang ngebunuh completion rate**.

Hasil kalibrasi dari data asli akun **@disituada.setan**:

| Naskah | Skor | Views | Catatan Lapangan |
|---|---:|---:|---|
| *Kenalin Geng* | **18** | 654 | Opening perkenalan tanpa konflik |
| *Lastri Minta Pulang* | **48** | 675 | Horor gelap tanpa hook konkret di 0–5 dtk |
| *Bon Gorengan Rp139.000 — Part 1* | **76** | **18.000** (27 jam) | ~26× median akun; 98,3% FYP, 25,3% full watch |
| *Seblak ke Gang Kuburan* (Kacaurus) | **87** | **10,6 juta** | Benchmark emas komedi-horor POV Indonesia |

### Temuan A/B Riil (30 Nov 2026)
* **Teks hook di frame `0:00` ngubah retensi total:** Part 1 (tanpa teks hook di layar pada detik 0) anjlok 50% di `0:01` dengan *Average Watch Time* **23,67 dtk**. Part 2 (pakai teks hook besar langsung di `0:00`) nahan detik ke-3 di **~70–75%** dan naikin AWT hampir 2× lipat ke **43,68 dtk** (63,7% durasi).
* **End card hitam >1,5 dtk bikin completion rate patah:** Di Part 2, retensi datar kuat sampai `1:05`, lalu TikTok melapor **`Most viewers stopped watching at 1:07`** tepat di tengah end card layar hitam diam 3,2 detik — full watch turun ke **12,8%**. Batas aman end card hitam: **maksimal 1,0–1,2 detik**, atau tempel CTA langsung di atas adegan akhir saat audio masih jalan.
* **Tipe cerita yang menang:** Format *"kayak horor, ternyata ada belokan manusia/situasi absurd"* dapet share rate **0,5–1,6%**, jauh ngalahin format *"hantunya dibikin lucu dari awal"* (0,03–0,1%).
* **Jangan vonis video mati sebelum 24–48 jam:** Part 1 sempat nol views selama 3 jam (di 4,3K), lalu bangkit 4× lipat ke **18K** tepat setelah Part 2 diupload (83,7% traffic awal Part 2 datang dari penonton Part 1 yang klik profil).

---

## Cara Kerja Skor 100 Poin

Penilaian dibagi jadi **2 lapisan** supaya cepat dicek tapi tetap ngerti konteks cerita:

### 1. Lapisan Otomatis — `scripts/skor_naskah.py` (Maks 45 poin)
Mengecek sinyal struktural langsung dari teks naskah & caption:
* **Hook 0–5 detik (`0–12`):** ada kejanggalan/aturan/konflik, detail lokal atau angka, bebas pembuka lemah (*"Hai guys"*, *"Episode 1"*).
* **Detail konkret sebelum detik 8 (`0–8`):** ada angka, jam, atau nominal (contoh: `Rp139.000`, `jam 23.14`, `68 tahu`).
* **Penanda lokal Indonesia (`0–10`):** warkop, gang, Pak RT, kosan, gorengan, malam Jumat, dll.
* **Struktur & tempo (`0–8`):** sweet spot durasi 55–150 detik dan nggak ada jeda >5 detik tanpa kalimat/beat baru.
* **Penalti otomatis:** tidak ada teks hook visual `0:00` (`-3`), spoiler hantu di 25% awal Part 1 (`-6`), Part 2+ lupa recap+pertanyaan baru (`-4`), caption bocor/nggak berbentuk pertanyaan (`-2` s/d `-3`), ending ditutup CTA panjang (`-2`).

### 2. Lapisan Manual + Checklist Retensi — via AI Agent / Review Mandiri (Maks 55 poin)
* **M1 Hook terasa (`0–8`):** dibaca tanpa konteks, bikin orang berhenti scroll nggak?
* **M2 Misteri (`0–20`):** Part 1 bikin penonton beneran nebak 50/50 (*setan atau manusia?*). Part 2+ punya pertanyaan baru yang jelas.
* **M3 Punchline tengah (`0–15`):** minimal 1 momen ketawa organik di 30–60% durasi (lucu dari tingkah karakter/situasi, bukan hantunya yang dibuat lucu).
* **M4 Ending (`0–12`):** belokan/reveal di 5–8 detik terakhir yang bisa diceritain ulang dalam 1 kalimat (shareable).

### Patokan Skor
* **`≥ 80`:** Siap produksi & upload.
* **`65 – 79`:** Premis udah kuat — revisi hook 0–5 detik, teks layar, atau caption dulu.
* **`< 65`:** Jangan buru-buru produksi — rombak struktur atau premisnya.

---

## Cara Pakai

### 1. CLI Python (tanpa install library tambahan)

Cukup Python 3 standar, langsung jalan di Mac/Windows/Linux:

```bash
git clone https://github.com/fakhriariza/skor-naskah-komedi-horor.git
cd skor-naskah-komedi-horor

# Uji pakai naskah kalibrasi bawaan
python3 scripts/skor_naskah.py resources/kalibrasi/p1_bon.txt --part 1
```

Buat naskah lu sendiri, simpan sebagai `.txt` (1 kalimat per baris; timestamp di depan & tag `[VISUAL ...]` / `[SFX ...]` opsional):

```txt
0: [VISUAL teks hook: "BON Rp139.000 ATAS NAMA GUE"]
0: Gue lagi mau bayar es teh tiga ribu, pas Mang Ujang nyodorin bon seratus tiga puluh sembilan ribu.
5: Atas nama gue, tulisannya bukan tulisan gue.
```

Lalu jalankan:

```bash
python3 scripts/skor_naskah.py naskah.txt --part 1 --caption "Menurut kalian ini ulah siapa?! 👀 Part 1/3"
```

**Contoh output asli terminal:**

```text
Durasi ~60s | Skor otomatis: 35/45
  hook_auto    12
  konkret      8
  lokal_auto   10
  struktur     8
  penalti      -3
Flag:
  - Belum ada teks hook di layar dari frame 0:00. Data akun: tanpa teks hook, penonton anjlok 50% di detik 1; pakai teks hook, retensi detik 3 jadi 70–75%. Jangan animasi dari scale(0).

LAPISAN MANUAL (55 poin) — dinilai dengan membaca naskah:
  M1 Hook terasa (0–8): ...
```

*(Kalau lagi menilai transkrip video channel lain tanpa info teks layar, tambahkan flag `--no-visual`.)*

---

### 2. Skill untuk Claude Code & Google Antigravity

Pasang sebagai skill supaya AI otomatis menilai naskah lu (otomatis + rubrik M1–M4 + checklist retensi + saran tulis ulang detik 0–5) tiap kali lu kirim draft:

**Claude Code:**
```bash
git clone https://github.com/fakhriariza/skor-naskah-komedi-horor.git ~/.claude/skills/skor-naskah-komedi-horor
```

**Google Antigravity:**
```bash
git clone https://github.com/fakhriariza/skor-naskah-komedi-horor.git ~/.gemini/antigravity/skills/skor-naskah-komedi-horor
```

Setelah terpasang, tinggal chat:
> *"Nilai naskah ini buat Part 1: [tempel naskah]"*
> *"Skor viral naskah ini + bikinin 3 opsi hook 0–5 detiknya"*

---

### 3. Upload ke Claude.ai / Claude Desktop

1. Download repo ini sebagai `.zip` (**Code → Download ZIP**).
2. Buka **Settings → Capabilities** (atau **Customize → Skills**).
3. Nyalakan **Code execution and file creation**, lalu **Upload skill** dan pilih file `.zip`-nya.

---

## Mode Bonus: Analisis Channel TikTok Kompetitor

Mau riset pola viral channel animasi lain langsung dari akun TikTok mereka?

1. Buka TikTok di browser → buka profil/hasil search → paste isi `scripts/tiktok_collector.js` ke DevTools Console.
2. Jalankan `await __scroll(8)` → ambil transkrip video top vs flop via `await __subs(__topBottom('namachannel', 5))` → download dengan `__export()`.
3. Analisis hasilnya:
   ```bash
   python3 scripts/analisis.py tiktok_data.json --channel namachannel --skor
   ```
   *(Otomatis ngebuang video < 3 hari & promo/kompilasi, serta membandingkan top vs flop di dalam channel yang sama berdasarkan share rate.)*

---

## Struktur Folder

```text
skor-naskah-komedi-horor/
├── SKILL.md                  # Instruksi skill + rubrik manual M1–M4 + checklist retensi
├── README.md                 # Panduan pemakaian & hasil riset
├── LICENSE                   # Lisensi MIT
├── scripts/
│   ├── skor_naskah.py        # Skoring otomatis 45 poin + deteksi flag & penalti
│   ├── analisis.py           # Analisis top vs flop dari data hasil collector
│   └── tiktok_collector.js   # Helper DevTools Console untuk ambil data + transkrip TikTok
└── resources/
    ├── riset.md              # Ringkasan riset 849 video, uji A/B, & log kalibrasi
    └── kalibrasi/            # 5 contoh naskah terkalibrasi (18K, 10,6jt, hingga flop 654 views)
```

---

## Kalibrasi untuk Channel Lu Sendiri

Setiap 48 jam setelah upload video baru, bandingin skor prediksi sama performa riilnya (*views*, *average watch time*, *full watch%*, *share%*), lalu catat di `resources/riset.md` bagian **Log kalibrasi** supaya benchmark-nya makin pas dengan audiens channel lu.

## Lisensi

[MIT License](LICENSE) — bebas dipakai, dimodifikasi, dan dikalibrasi untuk channel animasi atau storytelling lu.
