# Short-Form Animation Script Scorer & Creative Muse

[![Python 3](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](#1-python-cli-zero-dependencies)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](#1-python-cli-zero-dependencies)
[![6 Genres](https://img.shields.io/badge/Genres-6%20Auto--Ranked-purple)](#6-supported-genres)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Claude%20%7C%20Antigravity%20%7C%20Muse%20by%20Meta-orange)](#2-install-as-an-ai-agent-skill)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

**AI Agent Skill (Script Scorer + Creative Muse) & zero-dependency Python CLI** to brainstorm, draft, and score short-form animation scripts (TikTok, Reels, YouTube Shorts) on a **100-point scale** — **automatically ranking your script across 6 genres** before you spend hours animating, voicing, and rendering.

Grounded in **1,185+ analyzed Indonesian short-form animation videos across 11+ channels** (849 initial dataset + 70 timestamped ASR transcripts + 44 horror-comedy samples + 292 video cards from `@vernalta`, `@tekotokworld`, `@tahilalats`, `@dhotdesign`) plus **live A/B retention testing** on `@disituada.setan`.

---

## Why audit scripts before animating?

In short-form animation, most underperforming videos don't fail because of 3D/2D art quality — they fail because **seconds 0–5 miss a concrete hook**, the **format fights its runtime**, or a **3-second silent black end card kills completion rate**.

Run your `.txt` script once and get:
1. **Per-genre compatibility ranking (`--genre auto`, default):** instantly see whether your script fits best as `komedi-horor`, `horor`, `komedi-pov`, `fantasi`, `drama`, or `sketsa`.
2. **Automated 45-point structural audit (`v3`):** detects weak openings, bloated `0–5s` openers (`<=1` beat or `>=14` words in line 1), tell-don't-show generic hooks (*"kejadian aneh"*), listicle narration (`Pertama/Kedua/Ketiga`), slow overall beat density (`>4.2s/beat`), missing concrete numbers/anchors in the first 8 seconds, dead gaps >5s, runtime mismatches, missing frame `0:00` hook text/visual action, early spoilers, and caption mistakes.
3. **Genre-tailored 55-point manual rubric (`M1–M4`) + Anti-Bias Protocol:** actionable review criteria covering `0–2s` orientation, information gap discipline, `"but/therefore"` causal flow, *Chekhov's Gun* payoffs, 1-sentence *Social Currency* shareability, blind subagent critic separation, zero-based evidence scoring, hard `M1` kill switches, and mandatory 2-risk pre-mortems.

---

## 6 Supported Genres

| Genre (`--genre`) | Benchmark Channels | Sweet Spot | What Scores Highest |
|---|---|---|---|
| `komedi-horor` | Kacaurus, Tahilalats (haunted house), Disitu Ada Setan | `55–150s` | Normal routine + eerie anomaly, comedy from characters (not goofy ghosts), twist + A/B mystery |
| `horor` | Kelir Malam, Rawi, Dhot Design (mystery arcs) | `55–150s` | Specific village rule/taboo in line 1, grounded daily details, steady dread, 1 chilling closing detail |
| `komedi-pov` | Kacaurus, Vernalta | `50–150s` | "I was just..." relatable POV + absurd dilemma + concrete prices/numbers, snappy payoff |
| `fantasi` | Bloxyku | `55–150s` | Clear "In this world..." rule in seconds 0–3, immediate personal/romance stakes, POV shifts |
| `drama` | Tekotok, Random Animasi | `90–420s` | Heated family/relationship unfairness right at 0s, strong audience sympathy, mid-arc confrontation, karma/cliffhanger |
| `sketsa` | Mantoon, Anw Cartoon, short Tahilalats | `15–45s` | Zero-exposition instant premise (0–2s), snappy local/regional banter, tag-a-friend finale |

---

## Evidence Behind the Rubric (1,185+ Videos)

### 1. Patterns Across Top Indonesian Animation Channels
* **Kacaurus** (horror-comedy POV): *"looks like horror, turns into human/absurd twist"* (e.g., seblak delivery to a graveyard alley, **10.6M views**) achieved **0.5–1.6% share rate**, beating *"goofy/cute ghosts from second 0"* (**0.03–0.1%**).
* **`@vernalta`** (8.3M followers · median 106.3K · max **40.5M**): 1-line cover text hooks into absurd situations (*"saat mau masuk surga"* **40.5M**, *"Optimum Pride versi animasi"* **29.1M**) + organized **Playlists**.
* **`@tekotokworld`** (1.5M followers · median **675K** · max **3.7M**): numbered dramatic/relationship thrillers (*Poligami #7* **3.7M**, *Obsesif Part 6* **3.0M**) keep channel medians remarkably high.
* **`@tahilalats`** (2.6M followers · median 33.15K · max **4.3M**): #1 video (**4.3M = ~130× channel median!**) combines horror-comedy dilemma + concrete number (*"Ditawarin kerjaan buat jaga rumah angker dan dibayar 1 M"*), while sponsored promos drop to **3.8K–3.9K**.
* **`@dhotdesign`** (7.7M followers · median **993K** · max **3.3M**): serialized school mysteries with recurring characters (*13 DETIK PART 6* **3.3M**, *Aku Masih Di Sini PART 11* **2.6M**) consistently outperform static `/photo/` Q&A posts (446K–511K).

### 2. Live Production A/B Proof (`@disituada.setan`)

| Script | Genre | Score | Views | Key Retention Finding |
|---|---|---:|---:|---|
| *Kenalin Geng* | `komedi-pov` | **18** | 654 | Intro opener without conflict |
| *Lastri Minta Pulang* | `horor` | **48** | 675 | Dark horror without a concrete 0–5s hook |
| *Bon Gorengan P1* | `komedi-horor` | **76** | **18,000** | Missing `0:00` text overlay → 50% drop at `0:01` (23.67s AWT), yet **25.3% full-watch** drove a Wave-2 FYP surge |
| *Bon Gorengan P2* | `komedi-horor` | **69** | 2,164 (7h) | Added `0:00` text hook → **AWT nearly doubled to 43.68s (63.7%)**, but a 3.2s black end card triggered **`Most viewers stopped at 1:07`** (12.8% full-watch) |

**Proven formula:** show big on-screen hook text from **frame `0:00`** (never animate from `scale(0)`), and keep silent black end cards **`<= 1.0–1.2s`** (or overlay your CTA directly on the final scene while audio plays).

---

## Quick Start

### 1. Python CLI (Zero Dependencies)

Requires only standard Python 3.8+:

```bash
git clone https://github.com/fakhriariza/anim-script-scorer.git
cd anim-script-scorer

# Auto-detect & rank across all 6 genres (default)
python3 scripts/skor_naskah.py resources/kalibrasi/p1_bon.txt --part 1

# Or force a specific genre + audit your caption
python3 scripts/skor_naskah.py naskah.txt --genre komedi-horor --part 1 --caption "Menurut kalian ini ulah siapa?! 👀 Part 1/3"
```

Format your script `.txt` with one beat/line per line (timestamps & `[VISUAL ...]` / `[SFX ...]` tags optional):

```txt
0: [VISUAL teks hook: "BON Rp139.000 ATAS NAMA GUE"]
0: Gue lagi mau bayar es teh tiga ribu, pas Mang Ujang nyodorin bon seratus tiga puluh sembilan ribu.
5: Atas nama gue, tulisannya bukan tulisan gue.
```

**Real CLI output (`--genre auto`):**

```text
Estimated duration ~60s | Per-genre fit (Auto /45):
  ★ komedi-pov    35/45  (best fit)
    komedi-horor  35/45
    fantasi       32/45
    horor         32/45
    sketsa        30/45
    drama         27/45

Selected: komedi-pov (Everyday POV Comedy (Kacaurus, Vernalta)) | Auto score: 35/45
  hook_auto    12
  konkret      8
  lokal_auto   10
  struktur     8
  penalti      -3
Flags:
  - Missing frame 0:00 on-screen hook text (`[VISUAL teks hook: ...]`). ...

MANUAL LAYER [komedi-pov] (55 pts) — score by reading the script:
  M1 Relatable POV hook (0–8): ...
```

*(Pass `--no-visual` when scoring raw ASR transcripts without overlay metadata, or `--json` for machine-readable output.)*

**Score Tiers (Auto 45 + Manual 55 = 100 pts):**
* **`>= 70`:** Ready for voiceover & animation production.
* **`65 – 69`:** Solid premise — tighten seconds 0–5, frame-0 hook text, or caption, then produce.
* **`< 65`:** Rework structure or premise before spending production hours.

*Score is a traffic light, not a target: blind critics vary ±3–4 points, so max 1 blind audit per script (+1 after a structural rewrite).*

---

### 2. Install as an AI Agent Skill

Let your coding/writing assistant automatically score every script draft, flag weak seconds, check retention rules, and rewrite seconds 0–5:

**Claude Code:**
```bash
git clone https://github.com/fakhriariza/anim-script-scorer.git ~/.claude/skills/anim-script-scorer
```

**Google Antigravity:**
```bash
git clone https://github.com/fakhriariza/anim-script-scorer.git ~/.gemini/antigravity/skills/anim-script-scorer
```

Then prompt naturally:
> *"Score this animation script and tell me which genre fits best: [paste script]"*
> *"Act as my muse — pitch 5 horror-comedy premises set in a night market, then draft the best one and score it."*
> *"Give me 3 stronger 0–5s hooks and a better twist for this draft: [paste script]"*

---

### 3. Creative Muse Mode (Brainstorm, Draft & Auto-Score)

When installed in Claude, Antigravity, or Muse by Meta, the skill doubles as an **evidence-backed writing partner**:
* **Premise Generator:** Pitches 3–5 original ideas tailored to your chosen setting/genre using concrete numbers, rules, familiar setup + pattern breaks, and 1-sentence *Social Currency* hooks proven in the 1,185-video dataset.
* **Draft + Self-Score Loop:** Writes a full timestamped beat-by-beat script (including frame `0:00` visual overlay, `0–2s` instant orientation, visualizable phrasing, `"but/therefore"` causal beats, *Chekhov's Gun* payoffs, `<= 1.2s` end-card spec, caption, and 1 pinned comment), then immediately runs `scripts/skor_naskah.py` + `M1–M4` and iterates until the script hits **`>= 80/100`**.
* **Hook & Twist Doctor:** Rewrites weak 0–5s openings, mid-video punchlines, and endings on demand.

---

### 4. Upload to Claude.ai / Claude Desktop

1. Download this repository as a `.zip` (**Code → Download ZIP**).
2. Go to **Settings → Capabilities** (or **Customize → Skills**).
3. Enable **Code execution and file creation**, click **Upload skill**, and select the `.zip`.

---

### 5. Use with Muse by Meta (Web, Mobile, or WhatsApp)

Because **Muse by Meta** runs in an isolated Linux environment and reads `SKILL.md` workflow instructions + zero-dependency Python 3 out of the box, you can run it two ways:

1. **Direct GitHub URL in Muse chat (recommended — runs `skor_naskah.py` inside Muse's VM):**
   > *"Clone `https://github.com/fakhriariza/anim-script-scorer`, read `SKILL.md` and `resources/riset.md`, then run `scripts/skor_naskah.py` to score this script across all 6 genres (or brainstorm & draft a new script scoring >= 80): [paste script or topic]"*
2. **Paste `SKILL.md` directly** into Muse (Web, Mobile, or WhatsApp) as a custom workflow instruction for fast ideation, Creative Muse mode, and manual `M1–M4` scoring.

---

## Bonus Mode: Analyze Any TikTok Channel Yourself

1. Open a TikTok profile or search page in your browser DevTools Console and paste `scripts/tiktok_collector.js`.
2. Run `await __scroll(8)` → fetch top vs flop transcripts via `await __subs(__topBottom('channelname', 5))` → download `tiktok_data.json` with `__export()`.
3. Run the analyzer:
   ```bash
   python3 scripts/analisis.py tiktok_data.json --channel channelname --skor
   ```
   *(Automatically excludes videos `< 3 days` old and promo/compilation clips, and compares top vs flop within the same channel by share rate.)*

---

## Repository Structure

```text
anim-script-scorer/
├── SKILL.md                  # Agent skill instructions + 6-genre rubrics + Creative Muse + retention checklist
├── README.md                 # Documentation & empirical benchmarks
├── LICENSE                   # MIT License
├── scripts/
│   ├── skor_naskah.py        # Multi-genre automated script scorer (--genre auto + 6 genres)
│   ├── analisis.py           # Within-channel top vs flop analyzer
│   └── tiktok_collector.js   # Browser DevTools Console collector
└── resources/
    ├── riset.md              # 1,185+ video research, 6-genre breakdown, A/B case study & calibration log
    └── kalibrasi/            # 5 calibrated scripts (18K, 10.6M, down to 654 views)
```

## License

[MIT License](LICENSE) — free to use, adapt, and calibrate for your own animation or storytelling channel.
