---
name: anim-script-scorer
description: Scores the viral potential of short-form animation scripts or TikTok/Reels/Shorts videos across 6 genres (komedi-horor, horor, komedi-pov, fantasi, drama, sketsa) on a 100-point scale with automatic per-genre ranking, acts as a Creative Muse to brainstorm premises, write full timestamped drafts, and punch up hooks/twists, and analyzes competitor channels for retention and shareability patterns. Use when the user sends a script/naskah, asks to score/review/check a script or video, wants to "brainstorm ideas", "write a script", "muse", "ide cerita", "bikin naskah", or wants to analyze animation channels.
---

# Short-Form Animation Script Scorer & Creative Muse

Reply in the same language as the user (Indonesian or English), concise, direct, and honest about script weaknesses.

Read `resources/riset.md` first: it contains research across 1,185+ Indonesian animation videos (6 genres), live A/B retention proof, and the calibration table.

## Mode 1 — Score a script (primary workflow)

1. Save the script to a `.txt` file, one sentence/beat per line. Optional leading timestamp (`12: text`). Without timestamps, timing is estimated at 2.0 words/sec. `[SFX ...]`/`[CUT ...]`/`[MUSIK ...]` lines count as 1.5s.
   Line 1 MUST declare BOTH frame `0:00` visual action AND on-screen hook overlay: `0: [VISUAL 0:00: <close-up action/shock frame> | teks hook: "SHORT HOOK TEXT"]`. Missing overlay deducts `-3`; missing visual action triggers an advisory warning (never open on a static wide sitting shot). Pass `--no-visual` only for raw ASR transcripts.
   The first 5 seconds (`0–5s`) should contain `>= 2–3` snappy beats (`< 12` words in line 1) opening *in medias res* with concrete action/dialogue — never a bloated narrator opener or `Pertama/Kedua/Ketiga` listicle.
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
   - Benchmarks (traffic light, not a target): `>= 70` go to production, `65–69` fix only the 0–5s hook/overlay/caption then produce, `< 65` rework structure/premise. Blind critics disagree by ±3–4 points on the same script, so never treat a 2–4 point change between versions as real improvement. The real verdict is TikTok data (0:01 drop, AWT, full watch) — log it under `## Log kalibrasi`.

### Production & Retention Checklist (always verify alongside score)
1. **Frame `0:00` visual action + hook text:** big hook text must appear from frame 0 (never animate up from `scale(0)`), AND frame `0:00` must show a close-up action/shock/prop anomaly with `>= 2–3` cuts in the first 4–5 seconds (never a static wide sitting shot > 2s — real Ep 4 proof: 6.5s static wide opener caused 65% drop at `0:01`).
2. **Keep Part 1 mystery open (`komedi-horor` / `horor`):** leave 50/50 debate room (*ghost vs human?*) so viewers comment.
3. **Anti-drop end card (`1:07` proof):** keep silent black end cards `<= 1.0–1.2s` max, or overlay CTA/poll directly on the final scene while audio is still running.
4. **Comments & Playlists:** use 1 pinned comment with a low-friction 1-key prompt (e.g., A/B/C), avoid explicit engagement bait ("100 comments..."), and group episodic parts into a Playlist.
5. **Evaluate at 24–48 hours minimum:** never declare a video dead before 24–48h (videos with >=25% full watch frequently catch a 2nd FYP wave after hours of flat views).
6. **5-Step Storytelling Psychology Check (Stop → Stay → Feel → Finish → Send):**
   - `0–2s` instant orientation (*where, who, vibe, what to watch*) + open *information gap* held until the end.
   - Visualizable script (*close-your-eyes test* — rewrite abstract lines you can't picture).
   - `"But / therefore"` causality between beats (rewrite flat `"and then"` sequences) + *Chekhov's Gun* & zero dead space (cut any beat/detail that adds no new info or never pays off).
   - *Social Currency* test: retellable to a friend in **1 sentence** + triggers high-energy emotion (humor/shock).

## Anti-Bias Protocol (Mandatory for Mode 1 & Mode 4)

To prevent author-bias score inflation when drafting and evaluating your own scripts:
0. **Token Budget (Mandatory):** A blind critic audit costs ~70–80K tokens. Max **1 blind audit per new script**, plus **1 re-audit only after a major structural rewrite** (hook, premise or ending changed) — never re-audit for line-level polish. Never loop chasing a number. Run the critic on a cheaper model (e.g. `sonnet`/`haiku`) and cap its answer at ~350 words: kill-switch check, M1–M4 numbers with one evidence quote each, 2 pre-mortem flop risks, top 3 fixes with rewritten lines. Skip the side-by-side calibration essay unless the 0–5s hook is in doubt.
1. **Separate Author from Critic (Blind Subagent Audit):** Whenever Mode 4 writes or revises a script, DO NOT self-score `M1–M4` in the same writer context. Spawn a fresh read-only subagent (`research` / Blind Critic) passing **ONLY the raw `.txt` script + `skor_naskah.py` output** (strip any author pitch/justifications), instructed to judge cold like a bored TikTok viewer ready to swipe at `0:01`.
2. **Zero-Based Evidence Scoring:** Build every category (`M1–M4`) upward from `0` (never subtract down from max). Every awarded point requires an exact timestamp and line quote from the script.
3. **Hard `M1` Kill Switches:**
   - Frame `0:00` is a static wide/sitting shot or slow narrator exposition (`> 3s` before dialogue/action) → **Cap `M1 <= 3/8`**.
   - `0–5s` only summarizes vaguely (*"4 kejadian aneh"*, *"serem banget"*) instead of showing a concrete anomaly/conflict → **Cap `M1 <= 4/8`**.
4. **Mandatory Red-Team Pre-Mortem:** Before summing `Auto + Manual`, write the **top 2 concrete reasons this video could flop `< 500 views`**.
5. **Comparative Anchoring:** Compare seconds `0–5` side-by-side against `resources/kalibrasi/kac_seblak.txt` (10.6M), `p1_bon.txt` (18K), and `ep04_warkop.txt` (126 views, 65% drop at `0:01`).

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
2. **Beat-by-Beat Drafting + Blind-Audit Loop:**
   - Turn the chosen premise into a full timestamped `.txt` script (including line 1 `0: [VISUAL 0:00: <close-up action/shock frame> | teks hook: "..."]`, `>= 2–3` snappy beats in `0–5s` opening *in medias res* with concrete action/dialogue — never a `Pertama/Kedua/Ketiga` monologue opener, tight `<= 2.5–3s` average visual beats, clear `0–2s` orientation, visualizable phrasing passing the *close-your-eyes test*, `"but / therefore"` causal transitions, mid-video payoff, every planted setup paid off (*Chekhov's Gun*), shareable ending, `<= 1.2s` end card or overlaid CTA, plus a question-led caption + 1 pinned comment).
   - Immediately run `python3 scripts/skor_naskah.py <draft.txt> --part N --caption "..."`, then follow the **Anti-Bias Protocol** above (delegate blind `M1–M4` evaluation to a separate read-only subagent with zero backstory, enforce M1 kill switches, and list 2 pre-mortem flop risks).
   - Apply the critic's top fixes once, re-run only `skor_naskah.py` (free), and hand the script to the user. Re-audit with a critic only if the total was `< 65` or the rewrite was structural (see Token Budget). Promo/recruitment videos plateau around 70–75 by design (riset: promos underperform) — say so instead of iterating.
3. **Hook & Twist Doctor:**
   - When asked to "muse" on or punch up an existing rough draft, diagnose missing `0–2s` orientation / leaked information gaps, flat `"and then"` stretches, unfired setups (*Chekhov's Gun*), and weak 1-sentence shareability, then pitch:
     - 3 stronger `0:00–0:05` hook variations (audio line + `0:00` visual overlay),
     - 2 mid-video comedic or escalation upgrades (30–60% mark),
     - 2 sharper ending twists or A/B debate cliffhangers.
