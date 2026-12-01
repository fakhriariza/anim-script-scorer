---
name: anim-script-scorer
description: Scores the viral potential of short-form animation scripts or TikTok/Reels/Shorts videos across 6 genres (komedi-horor, horor, komedi-pov, fantasi, drama, sketsa) on a 100-point scale with automatic per-genre ranking, acts as a Creative Muse to brainstorm premises, write full timestamped drafts, and punch up hooks/twists, and analyzes competitor channels for retention and shareability patterns. Use when the user sends a script/naskah, asks to score/review/check a script or video, wants to "brainstorm ideas", "write a script", "muse", "ide cerita", "bikin naskah", or wants to analyze animation channels.
---

# Short-Form Animation Script Scorer & Creative Muse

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
3. Score the manual layer (max 55) using the genre-specific rubric printed by the script (`M1` Hook 0–8, `M2` Premise/Mystery/Stakes 0–20, `M3` Mid-video Punchline/Escalation 0–15, `M4` Ending/Twist/Cliffhanger 0–12), which incorporates the 5-step addictive storytelling psychology check (**Stop → Stay → Feel → Finish → Send** — see `resources/riset.md`).
4. Total = Auto (45) + Manual (55). If an automated flag misreads context, override and explain it.
5. Output format:
   - Per-genre auto fit summary + final total score for the best-fit genre (Auto vs M1–M4 breakdown, 1-line rationale per item)
   - Weakest timestamps / seconds
   - Storytelling psychology audit: flag weak `0–2s` orientation (*where/who/vibe/focus*), flat `"and then"` beat chains lacking `"but / therefore"` causality, unfired setups (*Chekhov's Gun* / dead-space lines), and whether the script passes the **1-sentence retellability** test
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
6. **5-Step Storytelling Psychology Check (Stop → Stay → Feel → Finish → Send):**
   - `0–2s` instant orientation (*where, who, vibe, what to watch*) + open *information gap* held until the end.
   - Visualizable script (*close-your-eyes test* — rewrite abstract lines you can't picture).
   - `"But / therefore"` causality between beats (rewrite flat `"and then"` sequences) + *Chekhov's Gun* & zero dead space (cut any beat/detail that adds no new info or never pays off).
   - *Social Currency* test: retellable to a friend in **1 sentence** + triggers high-energy emotion (humor/shock).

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

## Mode 4 — Creative Muse (Brainstorm, Draft & Rewrite)

Use this mode whenever the user wants fresh ideas, a brand-new script, or help unblocking a weak draft:

1. **Idea Generation (3–5 concrete premises):**
   - Given a topic, setting, or genre (or nothing at all — propose ideas from the 6 genres), pitch 3–5 concrete premises grounded in `resources/riset.md`.
   - Every pitch MUST include: (a) specific everyday setting + concrete number/rule/price, (b) **familiar setup + pattern break** (*Format Steal + Predictive Processing*) so viewers stop and stay past second 5, (c) character-driven comedy or emotional turn (never cheap goofy ghosts), (d) a **1-sentence friend-retell pitch** (*Social Currency*), and (e) best-fit genre (`komedi-horor`, `horor`, `komedi-pov`, `fantasi`, `drama`, `sketsa`).
   - Avoid cloning viral competitors verbatim — borrow proven structure/pacing, invent original situations.
2. **Beat-by-Beat Drafting + Auto-Scoring Loop:**
   - Turn the chosen premise into a full timestamped `.txt` script (including line 1 `0: [VISUAL teks hook: "..."]`, tight `<= 5s` beats, clear `0–2s` orientation for *where/who/vibe/focus*, visualizable concrete phrasing passing the *close-your-eyes test*, `"but / therefore"` causal transitions instead of flat `"and then"`, mid-video payoff, every planted setup paid off (*Chekhov's Gun*), shareable ending, `<= 1.2s` end card or overlaid CTA, plus a question-led caption + 1 pinned comment).
   - Immediately run `python3 scripts/skor_naskah.py <draft.txt> --part N --caption "..."` and evaluate `M1–M4` manually.
   - If the draft scores `< 80/100`, revise weak timestamps/hooks/endings automatically and re-score until it clears `>= 80/100` (or clearly state any deliberate trade-off).
3. **Hook & Twist Doctor:**
   - When asked to "muse" on or punch up an existing rough draft, diagnose missing `0–2s` orientation / leaked information gaps, flat `"and then"` stretches, unfired setups (*Chekhov's Gun*), and weak 1-sentence shareability, then pitch:
     - 3 stronger `0:00–0:05` hook variations (audio line + `0:00` visual overlay),
     - 2 mid-video comedic or escalation upgrades (30–60% mark),
     - 2 sharper ending twists or A/B debate cliffhangers.
