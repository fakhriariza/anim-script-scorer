---
name: skor-naskah-animasi
description: Scores the viral potential of Indonesian short-form animation scripts or TikTok videos across 6 genres (komedi-horor, horor, komedi-pov, fantasi, drama, sketsa) on a 100-point scale, and analyzes TikTok animation channels to uncover retention & shareability patterns. Use when the user sends a script/naskah, asks "nilai naskah", "skor viral", "cek video", or wants to analyze Indonesian TikTok animation channels.
---

# Skor Naskah Animasi Indonesia + Analisis Pola Viral

Balas pakai bahasa Indonesia santai, langsung ke poin, dan jujur soal skor serta kelemahan naskah.

Baca `resources/riset.md` dulu: isinya temuan riset lintas 6 genre (1.185 video animasi Indonesia), studi kasus uji A/B, dan tabel kalibrasi.

## Mode 1 — Nilai naskah (paling sering)

1. Tentukan genre naskah yang paling cocok (atau pakai yang diminta user):
   `komedi-horor` · `horor` · `komedi-pov` · `fantasi` · `drama` · `sketsa`
2. Simpan naskah ke file `.txt`, satu kalimat per baris. Timestamp opsional (`12: teks`). Tanpa timestamp, waktu diestimasi 2,0 kata/detik. Baris `[SFX ...]`/`[CUT ...]`/`[MUSIK ...]` dihitung 1,5 detik.
   Baris pertama WAJIB teks hook di layar (overlay, 0 detik): `0: [VISUAL teks hook: "TEKS HOOK SINGKAT"]`. Tanpa ini skor otomatis `-3`. Buat transkrip channel lain, jalankan dengan `--no-visual`.
3. Jalankan lapisan otomatis (maks 45):
   ```
   python3 scripts/skor_naskah.py naskah.txt --genre GENRE --part N --caption "caption tiktok"
   ```
4. Nilai lapisan manual (maks 55) sesuai rubrik genre yang dicetak skrip (`M1` Hook 0–8, `M2` Premis/Misteri/Taruhan 0–20, `M3` Tengah/Punchline/Eskalasi 0–15, `M4` Ending/Twist/Cliffhanger 0–12).
5. Total = otomatis + manual. Kalau flag otomatis salah konteks, koreksi dan sebutin.
6. Format jawaban:
   - Genre terdeteksi + skor total + rincian (otomatis vs M1–M4), 1 baris alasan per komponen
   - Detik ke berapa yang lemah
   - Maks 3 perbaikan paling ngaruh, termasuk contoh tulis ulang 0–5 detik
   - Cek caption: buka pakai pertanyaan/hook (jangan dibuka `"Part x/y"`), nggak bocorin jawaban (untuk misteri), info part taruh di akhir
   - Kalau premisnya terlalu mirip video viral orang lain, ingetin buat ganti premis
   - Patokan: ≥80 siap produksi/upload, 65–79 revisi hook/teks layar/caption, <65 rombak struktur. Skor = kemiripan sama pola yang kebukti, bukan jaminan viral.

### Checklist Eksekusi & Retensi (wajib dicek bareng skor)
1. **Hook visual `0:00`:** teks hook besar harus muncul langsung dari frame 0 (jangan animasi dari `scale(0)`), bukan cuma di cover.
2. **Jangan bocorin akhir di tengah (khusus `komedi-horor` / `horor`):** di Part 1, pertahankan ruang debat 50/50 (*setan atau manusia?*).
3. **End card anti-drop (bukti `1:07`):** layar hitam diam maksimal **1,0–1,2 detik** atau **tanpa layar hitam sama sekali** (tempel CTA langsung di atas adegan akhir sambil audio masih jalan).
4. **Komen & Playlist:** cukup **1 pinned comment** pertanyaan 1-ketikan (mis. A/B/C) via HP tanpa *engagement bait* ("100 komen..."), dan masukkan ke Playlist bila berseri.
5. **Evaluasi minimal 24–48 jam:** jangan vonis video mentok sebelum 24–48 jam (video dengan full watch ≥25% bisa bangkit di Gelombang 2 setelah beberapa jam sepi).

## Mode 2 — Nilai video yang udah tayang

- Kalau ada transkrip (dari collector, field `transcript`), pakai Mode 1 (`--no-visual` bila tanpa info overlay).
- Kalau nggak ada transkrip (TikTok sering nggak bikin ASR buat video dialog/3D): buka video di browser, pause, seek tiap 4 detik (`document.querySelector('video').currentTime = t`), screenshot, terus baca subtitle yang nempel di layar. Bilang ke user kalau audio nggak kedengeran dan bisa ada dialog yang kelewat.

## Mode 3 — Analisis pola dari data TikTok

1. Buka tiktok.com di browser. Paste `scripts/tiktok_collector.js` ke DevTools Console, lalu:
   - buka profil/search → `await __scroll(8)` (ulangi per channel; pindah halaman lewat klik link, atau reload lalu paste ulang, data aman di localStorage)
   - transkrip top/flop: `await __subs(__topBottom('channel', 5))`
   - `__export()` → download `tiktok_data.json`
2. Analisis:
   ```
   python3 scripts/analisis.py tiktok_data.json                          # ringkasan + efek fitur
   python3 scripts/analisis.py tiktok_data.json --channel kacaurus       # top vs flop 1 channel
   python3 scripts/analisis.py tiktok_data.json --channel namachannel --skor
   ```
3. Aturan analisis (penting, jangan dilanggar):
   - Bandingin top vs flop **di dalam channel yang sama**. Beda lintas channel biasanya efek ukuran channel, bukan format.
   - Buang video < 3 hari dan video promo/kompilasi/sponsor.
   - Share rate (share/views) itu sinyal utama.
   - Bedah per detik pakai transkrip ber-timestamp: 0–5 detik, 8 detik, tengah, 5 detik terakhir.
   - Jujur soal ukuran sampel dan bedain korelasi vs sebab.
4. Kalau temuan baru bertentangan sama `resources/riset.md`, laporin dan usulkan update bobot di `scripts/skor_naskah.py`.

## Kalibrasi berkelanjutan
Tiap ada views 48 jam setelah upload, bandingin sama skor naskahnya. Catat yang meleset jauh di `resources/riset.md` bagian "Log kalibrasi".
