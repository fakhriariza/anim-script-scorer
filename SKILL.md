---
name: skor-naskah-animasi
description: Scores the viral potential of short-form animation scripts or TikTok/Reels/Shorts videos across 6 genres (komedi-horor, horor, komedi-pov, fantasi, drama, sketsa) on a 100-point scale with automatic per-genre ranking, and analyzes competitor channels for retention and shareability patterns. Use when the user sends a script/naskah, asks to score/review/check a script or video, or wants to analyze animation channels.
---

# Short-Form Animation Script Scorer & Viral Pattern Analyzer

Reply in the same language as the user (Indonesian or English), concise, direct, and honest about script weaknesses.

Read `resources/riset.md` first: it contains research across 1,185+ Indonesian animation videos (6 genres), live A/B retention proof, and the calibration table.

## Mode 1 — Score a script (primary workflow)

1. Save the script to a `.txt` file, one sentence/beat per line. Optional leading timestamp (`12: text`). Without timestamps, timing is estimated at 2.0 words/sec. `[SFX ...]`/`[CUT ...]`/`[MUSIK ...]` lines count as 1.5s.
   Line 1 MUST declare the frame 0:00 on-screen hook overlay: `0: [VISUAL teks hook: "SHORT HOOK TEXT"]`. Missing it deducts `-3`. Pass `--no-visual` only for raw ASR transcripts.
2. Run the automated layer (`--genre auto` is default and scores **all 6 genres**, ranking the best fit):
   ```
   python3 scripts/skor_naskah.py naskah.txt --part N --caption "tiktok caption"
   ```
   *(Pass `--genre komedi-horor|horor|komedi-pov|fantasi|drama|sketsa` to lock a specific genre.)*
3. Score the manual layer (max 55) using the genre-specific rubric printed by the script (`M1` Hook 0–8, `M2` Premise/Mystery/Stakes 0–20, `M3` Mid-video Punchline/Escalation 0–15, `M4` Ending/Twist/Cliffhanger 0–12).
4. Total = Auto (45) + Manual (55). If an automated flag misreads context, override and explain it.
5. Output format:
   - Per-genre auto fit summary + final total score for the best-fit genre (Auto vs M1–M4 breakdown, 1-line rationale per item)
   - Weakest timestamps / seconds
   - Top 3 highest-impact fixes, including a rewrite for seconds 0–5
   - Caption audit: must open with a hook/question (never `"Part x/y"`), must not spoil mystery genres, put part label at the end
   - Warn if the premise closely copies an existing viral video
   - Benchmarks: `>= 80` ready for production/upload, `65–79` revise 0–5s hook/overlay/caption first, `< 65` rework structure/premise. Score measures alignment with proven retention/share patterns, not a guarantee of virality.

### Production & Retention Checklist (always verify alongside score)
1. **Frame `0:00` visual hook:** big hook text must appear from frame 0 (never animate up from `scale(0)`), not just on the cover.
2. **Keep Part 1 mystery open (`komedi-horor` / `horor`):** leave 50/50 debate room (*ghost vs human?*) so viewers comment.
3. **Anti-drop end card (`1:07` proof):** keep silent black end cards `<= 1.0–1.2s` max, or overlay CTA/poll directly on the final scene while audio is still running.
4. **Comments & Playlists:** use 1 pinned comment with a low-friction 1-key prompt (e.g., A/B/C), avoid explicit engagement bait ("100 comments..."), and group episodic parts into a Playlist.
5. **Evaluate at 24–48 hours minimum:** never declare a video dead before 24–48h (videos with >=25% full watch frequently catch a 2nd FYP wave after hours of flat views).

## Mode 2 — Audit an already-published video

- If a transcript exists (from `tiktok_collector.js`), run Mode 1 with `--no-visual`.
- If TikTok has no ASR transcript: inspect frames every 4s in browser (`document.querySelector('video').currentTime = t`), read burned-in subtitles, and note any potential missed audio cues.

## Mode 3 — Analyze TikTok competitor patterns

1. Open `tiktok.com` in browser DevTools Console, paste `scripts/tiktok_collector.js`, then run:
   - `await __scroll(8)` across profiles/searches
   - `await __subs(__topBottom('channel', 5))` for top vs flop transcripts
   - `__export()` to download `tiktok_data.json`
2. Analyze:
   ```
   python3 scripts/analisis.py tiktok_data.json
   python3 scripts/analisis.py tiktok_data.json --channel kacaurus
   python3 scripts/analisis.py tiktok_data.json --channel yourchannel --skor
   ```
3. Analysis rules: compare top vs flop **within the same channel** (share rate is primary signal), drop videos `< 3 days` old and promos/compilations/sponsors, and dissect transcripts second-by-second.

## Continuous Calibration
Log actual 48-hour views, AWT, and full-watch% in `resources/riset.md` under `## Log kalibrasi` whenever results diverge from predictions.
