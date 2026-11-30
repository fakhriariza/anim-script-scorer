---
name: skor-naskah-komedi-horor
description: Scores the viral potential of Indonesian short-form horror-comedy & storytelling animation scripts or TikTok videos (e.g., Disitu Ada Setan, Kacaurus, Kelir Malam style) on a 100-point scale, and analyzes TikTok channel data to uncover retention & shareability patterns. Use when the user sends a script/naskah, asks "nilai naskah", "skor viral", "cek video", or wants to analyze Indonesian TikTok animation channels.
---

# Skor Naskah Komedi Horor + Analisis Pola Viral

Balas pakai bahasa Indonesia santai, langsung ke poin, dan jujur soal skor serta kelemahan naskah.

Baca `resources/riset.md` dulu: isinya temuan riset, bobot, dan tabel kalibrasi.

## Mode 1 — Nilai naskah (paling sering)

1. Simpan naskah ke file `.txt`, satu kalimat per baris. Timestamp opsional (`12: teks`). Tanpa timestamp, waktu diestimasi 2,0 kata/detik. Baris `[SFX ...]` dihitung 1,5 detik.
   Baris pertama WAJIB teks hook di layar (overlay, 0 detik): `0: [VISUAL teks hook: "BON 139RIBU ATAS NAMA GUE"]`. Tanpa ini skor otomatis -3. Buat transkrip channel lain, jalankan dengan `--no-visual`.
2. Jalankan lapisan otomatis (maks 45):
   ```
   python3 scripts/skor_naskah.py naskah.txt --part N --caption "caption tiktok"
   ```
3. Nilai lapisan manual (maks 55) dengan baca naskahnya:
   - **M1 Hook terasa (0–8):** dibaca tanpa konteks, orang berhenti scroll nggak?
   - **M2 Misteri (0–20):** part 1 → penonton beneran nggak tau hantu atau manusia. Part 2+ → ada pertanyaan BARU yang jelas (jangan hukum part 2 karena udah ketauan setan).
   - **M3 Punchline tengah (0–15):** minimal 1 momen ketawa di 30–60% durasi. Lucunya dari karakter/situasi, bukan hantunya yang dibuat lucu.
   - **M4 Ending (0–12):** dibelokkan di 5–8 detik terakhir dan bisa diceritain ulang dalam 1 kalimat.
     - Part 1 / part tengah: ending harus MEMBELOKKAN tapi NINGGALIN pertanyaan yang bisa dijawab A/B (setan atau manusia? siapa pelakunya?). Kalau ending udah ngasih kepastian penuh, maks 6.
     - Part terakhir / cerita tamat: boleh reveal tuntas, dinilai dari seberapa merinding/lucu.
4. Total = otomatis + manual. Kalau flag otomatis salah konteks, koreksi dan sebutin.
5. Format jawaban:
   - Skor total + rincian (otomatis vs M1–M4), 1 baris alasan per komponen
   - Detik ke berapa yang lemah
   - Maks 3 perbaikan paling ngaruh, termasuk contoh tulis ulang 0–5 detik
   - Cek caption: harus pertanyaan, nggak bocorin jawaban, info "Part x/y" taruh di akhir
   - Kalau premisnya terlalu mirip video viral orang lain, ingetin buat ganti premis
   - Patokan: ≥80 siap upload, 65–79 revisi hook/caption, <65 rombak struktur. Skor = kemiripan sama pola yang kebukti, bukan jaminan viral.

### Checklist Eksekusi & Retensi (wajib dicek bareng skor)
1. **Hook visual `0:00`:** teks hook besar harus muncul langsung dari frame 0 (jangan mulai `scale(0)`), bukan cuma di cover.
2. **Debat 50/50 di Part 1:** pastikan kalimat akhir tidak membunuh keraguan *setan vs manusia* (dinilai di M4). *(Hipotesis dari 1 video: ending yang terlalu jelas setan → 0 komen organik. Belum terbukti, uji di seri berikutnya.)*
3. **End card anti-drop (bukti `1:07` Part 2):** layar hitam diam maksimal **1,0–1,2 detik** atau **tanpa layar hitam sama sekali** (tempel CTA A/B/C + Follow langsung di atas adegan akhir sambil audio masih jalan). End card hitam 3,2 detik di Part 2 terbukti bikin `Most viewers stopped watching at 1:07` dan full watch turun ke 12,8%.
4. **Upload & Komen:** cukup **1 pinned comment** pertanyaan 1-ketikan (A/B/C) via HP, tanpa *engagement bait* ("100 komen..."), dan masukkan ke Playlist serial.
5. **Evaluasi minimal 24–48 jam:** jangan vonis video mentok sebelum 24–48 jam. Video full watch ≥25% bisa bangkit di **Gelombang 2** (Part 1 mati 3 jam di 4,3K lalu meledak ke 18K tepat setelah Part 2 tayang).

## Mode 2 — Nilai video yang udah tayang

- Kalau ada transkrip (dari collector, field `transcript`), pakai Mode 1.
- Kalau nggak ada transkrip (TikTok sering nggak bikin ASR buat video dialog/3D): buka video di browser, pause, seek tiap 4 detik (`document.querySelector('video').currentTime = t`), screenshot, terus baca subtitle yang nempel di layar. Bilang ke user kalau audio nggak kedengeran dan bisa ada dialog yang kelewat.

## Mode 3 — Analisis pola dari data TikTok

1. Buka tiktok.com di browser. Paste `scripts/tiktok_collector.js` ke DevTools Console, lalu:
   - buka profil/search → `await __scroll(8)` (ulangi per channel; pindah halaman lewat klik link, atau reload lalu paste ulang, data aman di localStorage)
   - transkrip top/flop: `await __subs(__topBottom('kacaurus', 5))`
   - `__export()` → download `tiktok_data.json`
2. Analisis:
   ```
   python3 scripts/analisis.py tiktok_data.json                          # ringkasan + efek fitur
   python3 scripts/analisis.py tiktok_data.json --channel kacaurus       # top vs flop 1 channel
   python3 scripts/analisis.py tiktok_data.json --channel disituada.setan --skor
   ```
3. Aturan analisis (penting, jangan dilanggar):
   - Bandingin top vs flop **di dalam channel yang sama**. Beda lintas channel biasanya efek ukuran channel, bukan format.
   - Buang video < 3 hari dan video promo/kompilasi.
   - Share rate (share/views) itu sinyal utama.
   - Bedah per detik pakai transkrip ber-timestamp: apa yang terjadi di 0–5 detik, 8 detik, tengah, 5 detik terakhir.
   - Jujur soal ukuran sampel dan bedain korelasi vs sebab.
4. Kalau temuan baru bertentangan sama `resources/riset.md`, laporin dan usulkan update bobot di `scripts/skor_naskah.py`.

## Kalibrasi berkelanjutan
Temuan dari 1 video tandai *(hipotesis, n=1)* sampai kebukti di ≥3 video. Jangan ubah bobot skor dari satu video aja.

Tiap ada views 48 jam setelah upload, bandingin sama skor naskahnya. Catat yang meleset jauh di `resources/riset.md` bagian "Log kalibrasi".
