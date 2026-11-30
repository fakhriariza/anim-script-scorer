# Skor Naskah Animasi

[![Python 3](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](#1-cli-python-tanpa-install-library-tambahan)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](#1-cli-python-tanpa-install-library-tambahan)
[![6 Genres](https://img.shields.io/badge/Genres-6%20Animasi%20ID-purple)](#6-genre-yang-didukung)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Claude%20%7C%20Antigravity-orange)](#2-skill-untuk-claude-code--google-antigravity)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

**AI Agent Skill + CLI Python** untuk menilai kualitas & potensi viral **semua genre naskah animasi pendek Indonesia** (TikTok, Reels, Shorts) dengan skala **100 poin** — sebelum lu buang waktu produksi audio dan render animasi.

Dibangun dari **riset 1.185 video animasi Indonesia** (849 video dataset awal + 70 transkrip ber-timestamp + 44 komedi horor + 292 kartu profil dari `@vernalta`, `@tekotokworld`, `@tahilalats`, `@dhotdesign`) serta **uji A/B riil** di akun `@disituada.setan`.

---

## 6 Genre yang Didukung

Skoring otomatis & rubrik manual otomatis menyesuaikan struktur tiap genre:

| Flag `--genre` | Contoh Channel | Sweet Spot Durasi | Fokus Penilaian Utama |
|---|---|---|---|
| `komedi-horor` | Kacaurus, Tahilalats (rumah angker), Disitu Ada Setan | `55–150 dtk` | Aktivitas biasa + kejanggalan horor, punchline dari karakter (bukan hantu gemoy), teka-teki akhir |
| `horor` | Kelir Malam, Rawi, Dhot Design (seri misteri) | `55–150 dtk` | Aturan kampung/pantangan di kalimat 1, lokasi spesifik, eskalasi tegang, 1 detail ganjil |
| `komedi-pov` | Kacaurus, Vernalta | `50–150 dtk` | POV "Gue lagi...", dilema absurd + angka konkret (`1 M`, `Rp139rb`), klimaks pecah |
| `fantasi` | Bloxyku | `55–150 dtk` | Aturan dunia unik di 0–3 dtk + taruhan emosional/nasib tokoh + ganti POV antar-part |
| `drama` | Tekotok, Random Animasi | `90–420 dtk` | Konflik ketidakadilan/relasi memanas, empati tokoh utama, titik balik tengah, karma/cliffhanger |
| `sketsa` | Mantoon, Anw Cartoon, Tahilalats pendek | `15–45 dtk` | Hook instan 0–2 dtk tanpa basa-basi, celetukan lokal/bahasa daerah, punchline tag-teman |

---

## Temuan Data Riil (Bukan Teori)

### 1. Benchmark Channel Besar Indonesia (1.185 video)
* **Kacaurus** (komedi-horor POV): format *"kayak horor, ternyata belokan manusia/situasi absurd"* (mis. pesanan seblak ke gang kuburan **10,6 juta views**) dapet share rate **0,5–1,6%**, sedangkan *"hantu dibikin lucu dari awal"* cuma **0,03–0,1%**.
* **`@vernalta`** (8,3M follower · median 106,3K · max **40,5M**): hook teks 1 baris di cover langsung ke situasi absurd/meme (*"saat mau masuk surga"* 40,5M, *"Optimum Pride versi animasi"* 29,1M) + rapikan serial pakai **Playlist**.
* **`@tekotokworld`** (1,5M follower · median **675K** · max **3,7M**): konsisten serial drama/obsesi relasi (*Poligami #7* 3,7M, *Obsesif Part 6* 3,0M) menjaga median tetap sangat tinggi.
* **`@tahilalats`** (2,6M follower · median 33,15K · max **4,3M**): video #1 (**4,3M = ~130× median!**) menggabungkan horor-komedi + angka konkret (*"Ditawarin kerjaan buat jaga rumah angker dan dibayar 1 M"*), sementara video sponsor/iklan cuma **3,8K–3,9K**.
* **`@dhotdesign`** (7,7M follower · median **993K** · max **3,3M**): serial misteri sekolah pakai karakter tetap (*13 DETIK PART 6* 3,3M, *Aku Masih Di Sini PART 11* 2,6M) jauh ngalahin postingan gambar Q&A statis (446K–511K).

### 2. Studi Kasus Uji A/B Produksi (`@disituada.setan`)
| Naskah | Skor | Views | Pelajaran Retensi |
|---|---:|---:|---|
| *Kenalin Geng* | **18** | 654 | Opening kenalan tanpa konflik |
| *Lastri Minta Pulang* | **48** | 675 | Horor gelap tanpa hook angka/konflik di 0–5 dtk |
| *Bon Gorengan P1* | **76** | **18.000** | Tanpa teks hook `0:00` → drop 50% di `0:01` (AWT 23,67s), tapi full watch **25,3%** → bangkit di Gelombang 2! |
| *Bon Gorengan P2* | **69** | 2.164 (7j) | Pakai teks hook `0:00` → **AWT naik hampir 2× ke 43,68s**, TAPI end card hitam 3,2 dtk bikin **`Most viewers stopped at 1:07`** (full watch 12,8%) |

**Kesimpulan formula produksi:** gabungkan **teks hook `0:00` dari frame pertama** (tanpa animasi `scale(0)`) + **tanpa end card layar hitam >1,2 detik** (tempel CTA di atas adegan terakhir sambil audio jalan).

---

## Cara Pakai

### 1. CLI Python (tanpa install library tambahan)

Cukup Python 3 standar:

```bash
git clone https://github.com/fakhriariza/skor-naskah-animasi.git
cd skor-naskah-animasi

# Nilai naskah sesuai genre-nya
python3 scripts/skor_naskah.py naskah.txt --genre komedi-horor --part 1 --caption "Menurut kalian ini ulah siapa?! 👀 Part 1/3"
python3 scripts/skor_naskah.py resources/kalibrasi/lastri.txt --genre horor --part 1
python3 scripts/skor_naskah.py resources/kalibrasi/kac_seblak.txt --genre komedi-horor --no-visual
```

Format file `.txt`: satu kalimat per baris (timestamp depan & tag `[VISUAL ...]` / `[SFX ...]` opsional):

```txt
0: [VISUAL teks hook: "BON Rp139.000 ATAS NAMA GUE"]
0: Gue lagi mau bayar es teh tiga ribu, pas Mang Ujang nyodorin bon seratus tiga puluh sembilan ribu.
5: Atas nama gue, tulisannya bukan tulisan gue.
```

**Contoh output terminal:**

```text
Genre: komedi-horor (Komedi Horor (Kacaurus, Tahilalats rumah angker, Disitu Ada Setan)) | Durasi ~60s | Skor otomatis: 35/45
  hook_auto    12
  konkret      8
  lokal_auto   10
  struktur     8
  penalti      -3
Flag:
  - Belum ada teks hook di layar dari frame 0:00. ...

LAPISAN MANUAL [komedi-horor] (55 poin) — dinilai dengan membaca naskah:
  M1 Hook terasa (0–8): ...
```

**Patokan skor total (Otomatis 45 + Manual 55):**
* **`≥ 80`:** Siap produksi & upload.
* **`65 – 79`:** Premis udah kuat — revisi hook 0–5 dtk, teks layar, atau caption dulu.
* **`< 65`:** Jangan produksi dulu — rombak struktur atau premisnya.

---

### 2. Skill untuk Claude Code & Google Antigravity

Pasang sebagai skill supaya AI otomatis memilih genre, menjalankan `skor_naskah.py`, menilai rubrik manual `M1–M4`, mengecek checklist retensi, dan menulis ulang detik 0–5 yang lemah:

**Claude Code:**
```bash
git clone https://github.com/fakhriariza/skor-naskah-animasi.git ~/.claude/skills/skor-naskah-animasi
```

**Google Antigravity:**
```bash
git clone https://github.com/fakhriariza/skor-naskah-animasi.git ~/.gemini/antigravity/skills/skor-naskah-animasi
```

Tinggal chat:
> *"Nilai naskah drama ini: [tempel naskah]"*
> *"Skor viral naskah sketsa ini + bikinin 3 variasi hook 0–5 detiknya"*

---

### 3. Upload ke Claude.ai / Claude Desktop

1. Download repo ini sebagai `.zip` (**Code → Download ZIP**).
2. Buka **Settings → Capabilities** (atau **Customize → Skills**).
3. Nyalakan **Code execution and file creation**, lalu **Upload skill** dan pilih `.zip`-nya.

---

## Mode Bonus: Riset Kompetitor TikTok Sendiri

1. Buka profil/search TikTok di browser → paste isi `scripts/tiktok_collector.js` ke DevTools Console.
2. Jalankan `await __scroll(8)` → ambil transkrip top vs flop lewat `await __subs(__topBottom('namachannel', 5))` → `__export()` untuk download `tiktok_data.json`.
3. Analisis hasilnya:
   ```bash
   python3 scripts/analisis.py tiktok_data.json --channel namachannel --skor
   ```

## Struktur Folder

```text
skor-naskah-animasi/
├── SKILL.md                  # Instruksi skill + rubrik 6 genre + checklist retensi
├── README.md                 # Dokumentasi & rangkuman temuan riset
├── LICENSE                   # Lisensi MIT
├── scripts/
│   ├── skor_naskah.py        # Skoring otomatis multi-genre (--genre)
│   ├── analisis.py           # Analisis top vs flop dari data collector
│   └── tiktok_collector.js   # Helper DevTools Console TikTok
└── resources/
    ├── riset.md              # Data 1.185 video, temuan 6 genre, studi A/B & log kalibrasi
    └── kalibrasi/            # 5 contoh naskah terkalibrasi (18K, 10,6jt, hingga 654 views)
```

## Lisensi

[MIT License](LICENSE) — bebas dipakai, dimodifikasi, dan dikalibrasi untuk channel animasi atau storytelling lu.
