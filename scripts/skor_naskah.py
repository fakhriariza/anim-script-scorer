#!/usr/bin/env python3
"""
Short-form Indonesian animation script scorer (6 genres) — automated layer.

Input: plain-text script file, one sentence/beat per line.
  - Optional leading timestamp: "12: text" or "0:12 text" (seconds).
  - Without timestamps, timing is estimated from word count (default 2.0 words/sec).
  - Lines starting with "#" are ignored. "[SFX ...]" / "[CUT ...]" / "[MUSIK ...]" add 1.5s.
  - "[VISUAL ...]" = screen overlay (0s). Put your 0:00 hook text overlay on line 1, e.g.:
      0: [VISUAL teks hook: "BON 139RIBU ATAS NAMA GUE"]
    Missing a 0:00 visual hook deducts -3 pts. Pass --no-visual when scoring raw ASR transcripts.

Options:
  --genre         auto | komedi-horor | horor | komedi-pov | fantasi | drama | sketsa (default: auto)
  --part N        part number (1 = standalone/opening part; 2+ = continuation)
  --caption "..." TikTok/Reels caption to audit
  --wps 2.0       speaking pace (words per second)
  --no-visual     skip frame 0:00 visual hook check
  --json          JSON output

Output: automated structural score (max 45/100) + per-genre fit ranking (in auto mode) + flags.
Remaining 55 points are evaluated via the genre-tailored manual rubric (M1–M4).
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
    r"(jangan|pantangan|nggak boleh|tidak boleh|aturan|wajib|tiba-tiba|ternyata|kok|hilang|ilang|ludes|"
    r"atas nama|nggak ada|tidak ada|sendiri|kosong|kuburan|makam|nangis|ketok|ngetuk|bisik|setan|hantu|"
    r"kunti|pocong|tuyul|bukan orang|siapa|angker|kesurupan)",
    re.I,
)
GENERIC_ODD = re.compile(r"\b(kejadian aneh|hal aneh|sesuatu yang aneh|aneh-aneh|misteri)\b", re.I)
ENUM_OPEN = re.compile(r"^\s*(pertama|kedua|ketiga|keempat|kelima|nomor\s*[1-5]|satu,|dua,|tiga,)\b", re.I)
VISUAL_ACTION_RX = re.compile(
    r"(close[- ]?up|closeup|aksi|action|gerak|kaget|banting|kedip|muncul|nunjuk|lari|teriak|jatuh|pecah|nyala|mati)",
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
HORROR_CUE = re.compile(
    r"(setan|hantu|kunti|pocong|tuyul|pantangan|kuburan|makam|angker|kesurupan|merinding|malam jumat|kliwon|seram|mistis)",
    re.I,
)
COMEDY_CUE = re.compile(
    r"(tahu isi|gorengan|es teh|seblak|warkop|meledak|haha|wkwk|bercanda|kocak|lucu|prank|pelakunya|maling|bayar|cuci piring)",
    re.I,
)
AND_THEN = re.compile(r"^\s*(terus|lalu|habis itu|abis itu|setelah itu|kemudian|trus)\b", re.I)

PSYCHOLOGY_CHECKLIST = """
PSYCHOLOGY CHECK (Stop -> Stay -> Feel -> Finish -> Send):
  1. Stop:   Familiar format/setup + unexpected pattern break?
  2. Stay:   0–2s answers where/who/vibe/what to watch + opens an information gap?
  3. Feel:   Close-your-eyes test (visualizable words) + about viewer's world?
  4. Finish: Every beat adds new info, connects via 'but/therefore', & pays off setups (Chekhov's Gun)?
  5. Send:   Retellable to a friend in 1 sentence + triggers high-energy emotion (humor/shock)?"""

ANTI_BIAS_RULES = """
ANTI-BIAS MANUAL AUDIT RULES (Mandatory before scoring M1–M4):
  1. Blind critic pass: Never trust the author to self-score M1–M4 cleanly. Audit cold as a bored FYP viewer ready to swipe at 0:01.
  2. Zero-based evidence: Start every M1–M4 from 0 and cite exact seconds/quotes for each awarded point.
  3. M1 Kill Switches:
     - Static wide/sitting frame or slow narrator exposition at 0:00 -> CAP M1 <= 3/8.
     - Vague promise ('kejadian aneh' / 'serem banget') without concrete anomaly/conflict in 0–5s -> CAP M1 <= 4/8.
  4. Pre-mortem: Write 2 concrete reasons this video could flop <500 views BEFORE summing Total.
  5. Anchor 0–5s side-by-side against kac_seblak.txt (10.6M), p1_bon.txt (18K), and ep04_warkop.txt (126 views, 0:01 drop).
  6. Token budget: max 1 blind audit per script (+1 only after a structural rewrite), cheap model, <=350-word answer. >=70 = produce; don't chase 80."""

GENRES = {
    "komedi-horor": {
        "label": "Horror-Comedy (Kacaurus, Tahilalats haunted house, Disitu Ada Setan)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": True,
        "hook_rx": ODD,
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+lagi\b|di (kampung|warkop|rumah|gang|sekolah|kosan))", re.I),
        "hook_hint": "No anomaly, rule, or conflict found in seconds 0–5.",
        "dur_label": "55–150s",
        "rubrik": """
MANUAL LAYER [komedi-horor] (55 pts) — score by reading the script:
  M1 Hook feel (0–8): Familiar setup + pattern break? 0–2s answers where/who/vibe/focus + opens an information gap?
  M2 Mystery (0–20): Information gap held (Part 1 -> 50/50 ghost vs human; Part 2+ -> NEW question), 'but/therefore' causal flow, visualizable wording.
  M3 Mid-video punchline (0–15): Zero dead space; >=1 genuine laugh at 30–60% runtime from characters/situations (NOT goofy ghosts) + Chekhov's Gun setups planted.
  M4 Ending twist (0–12): Pays off setups in the last 5–8s, high-energy humor/shock, & retellable in 1 sentence (Social Currency).
     Part 1 / mid-series: TWIST + leave an A/B debate open (ghost or human?). Max 6 if certainty is given away.
     Finale: full reveal allowed; score on chill + comedic payoff.""",
    },
    "horor": {
        "label": "Narrative Horror (Kelir Malam, Rawi, Dhot Design mystery series)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": True,
        "hook_rx": ODD,
        "open_rx": re.compile(r"^\s*(di (kampung|desa|kosan|asrama|rumah|sekolah|warkop|gang)|pantangan|jangan pernah)", re.I),
        "hook_hint": "No village rule, taboo, or eerie hook at a specific location in seconds 0–5.",
        "dur_label": "55–150s",
        "rubrik": """
MANUAL LAYER [horor] (55 pts) — score by reading the script:
  M1 Rule/location hook (0–8): Specific taboo/haunted place in 0–5s? Clear 0–2s orientation (where/who/vibe/focus) + open information gap?
  M2 Horror escalation & mystery (0–20): Dread builds via 'but/therefore' causality (no flat 'and then'); viewer must learn who broke the rule or why.
  M3 Grounded sensory details (0–15): Zero dead space; visualizable close-your-eyes phrasing (~1.6 wps), everyday sounds/objects, Chekhov's Gun clues planted.
  M4 Eerie closing detail (0–12): Pays off planted clues in 1 unsettling detail/line in final 5–8s; retellable in 1 sentence (Social Currency).""",
    },
    "komedi-pov": {
        "label": "Everyday POV Comedy (Kacaurus, Vernalta)",
        "sweet": (50, 150),
        "ok": (35, 200),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{POV_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+(lagi|ditawarin|disuruh|baru)\b|bayangin|pernah nggak)", re.I),
        "hook_hint": "No relatable setup + absurd dilemma or concrete number in seconds 0–5.",
        "dur_label": "50–150s",
        "rubrik": """
MANUAL LAYER [komedi-pov] (55 pts) — score by reading the script:
  M1 Relatable POV hook (0–8): Familiar setup + pattern break, instant 'that is so me' + 0–2s orientation + open information gap?
  M2 Escalating absurdity (0–20): Snowballs via 'but/therefore' causality with funny logic, viewer-centric stakes, & concrete numbers/prices.
  M3 Mid-video punchlines (0–15): Zero dead space; >=1–2 visualizable situational jokes or character reactions mid-runtime + setups planted.
  M4 Climax / reality snap (0–12): Pays off setups with a sharp final punchline; high-energy humor retellable in 1 sentence (Social Currency).""",
    },
    "fantasi": {
        "label": "World-Rule Fantasy (Bloxyku)",
        "sweet": (55, 150),
        "ok": (45, 240),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{FANTASI_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*(di dunia( ini)?|setiap orang|di sini setiap)", re.I),
        "hook_hint": "World rule and its immediate consequence for the protagonist are missing in seconds 0–5.",
        "dur_label": "55–150s",
        "rubrik": """
MANUAL LAYER [fantasi] (55 pts) — score by reading the script:
  M1 World-rule hook (0–8): 'In this world...' clear in 1–2 lines with 0–2s orientation (where/who/vibe/focus) + open information gap?
  M2 Emotional/romance stakes (0–20): World rule immediately threatens/tests the lead; beats escalate via 'but/therefore' causality.
  M3 Mid-story complication (0–15): Zero dead space; hidden status, betrayal, or clash of interests + Chekhov's Gun setups planted.
  M4 Cliffhanger / POV shift (0–12): Pays off setups into a sharp twist/POV hook; high-energy surprise retellable in 1 sentence (Social Currency).""",
    },
    "drama": {
        "label": "Family & Relationship Drama (Random Animasi, Tekotok)",
        "sweet": (90, 420),
        "ok": (60, 480),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{DRAMA_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*((gue|gua|aku)\s+(nggak nyangka|capek|diusir|baru tau)|kenapa selalu)", re.I),
        "hook_hint": "No heated relationship conflict or unfairness hook in seconds 0–5.",
        "dur_label": "90–420s",
        "rubrik": """
MANUAL LAYER [drama] (55 pts) — score by reading the script:
  M1 Heated conflict hook (0–8): Instant 0–2s orientation on who is wronged/betrayed + open information gap?
  M2 Empathy & stakes (0–20): Viewer-centric stakes; beats escalate via 'but/therefore' conflict (no flat 'and then').
  M3 Mid-story confrontation (0–15): Zero dead space; secrets exposed, receipts dropped, or Chekhov's Gun proof revealed.
  M4 Karma / serialized cliffhanger (0–12): Pays off setups with high-energy payback/shock retellable in 1 sentence (Social Currency).""",
    },
    "sketsa": {
        "label": "Fast Sketch & Regional Comedy (Mantoon, Anw Cartoon, short Tahilalats)",
        "sweet": (15, 45),
        "ok": (10, 65),
        "mystery": False,
        "hook_rx": re.compile(f"{ODD.pattern}|{POV_HOOK.pattern}|{SKETSA_HOOK.pattern}", re.I),
        "open_rx": re.compile(r"^\s*(saat|ketika|pas|absen|kenapa|emang|kalo|kalau|versi)", re.I),
        "hook_hint": "Slow to reach the comedic premise/punch in seconds 0–5.",
        "dur_label": "15–45s",
        "rubrik": """
MANUAL LAYER [sketsa] (55 pts) — score by reading the script:
  M1 Instant 0–2s hook (0–8): Familiar setup + pattern break, instant 0–2s orientation (where/who/vibe/focus) with zero exposition?
  M2 Zero dead air (0–20): Every beat adds new info & pushes toward the gag via 'but/therefore' turns; zero filler.
  M3 Punchy dialogue / local flavor (0–15): Visualizable snappy banter or regional dialect + setups for the final callback.
  M4 Tag-a-friend finale (0–12): Pays off setups with high-energy humor retellable in 1 sentence (Social Currency) that sparks tags.""",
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


def genre_affinity(full_text, dur, genre):
    """Heuristic tie-breaker across genres when auto-ranking."""
    h_hits = len(HORROR_CUE.findall(full_text))
    c_hits = len(COMEDY_CUE.findall(full_text))
    pov_hits = len(POV_HOOK.findall(full_text))
    fan_hits = len(FANTASI_HOOK.findall(full_text))
    drm_hits = len(DRAMA_HOOK.findall(full_text))
    skt_hits = len(SKETSA_HOOK.findall(full_text))
    s_min, s_max = GENRES[genre]["sweet"]
    in_sweet = 1 if s_min <= dur <= s_max else 0

    if genre == "komedi-horor":
        sig = min(h_hits, c_hits) * 3 + (h_hits if c_hits else 0)
    elif genre == "horor":
        sig = h_hits * 2 - c_hits
    elif genre == "komedi-pov":
        sig = pov_hits + c_hits - h_hits
    elif genre == "fantasi":
        sig = fan_hits * 3
    elif genre == "drama":
        sig = drm_hits * 3
    else:
        sig = skt_hits * 2 + (3 if dur <= 45 else 0)
    return sig, in_sweet


def score(lines, dur, part, caption, genre="komedi-horor", cek_visual=True):
    cfg = GENRES[genre]
    flags, pts = [], {}
    visuals = [l for l in lines if l.get("visual")]
    lines = [l for l in lines if not l.get("visual")]
    first = lines[0]["text"] if lines else ""
    h3 = window(lines, 0, 5.5)
    h8 = window(lines, 0, 8.5)

    # A. Hook 0–5s (auto 0–12)
    a = 0
    if GENERIC_ODD.search(first) and not cfg["hook_rx"].search(first):
        a += 2
        flags.append(
            "Tell-don't-show generic hook ('kejadian aneh'/'hal aneh') in line 1: "
            "show the exact concrete bizarre event/object immediately instead of summarizing it."
        )
    elif cfg["hook_rx"].search(h3):
        a += 6
    elif GENERIC_ODD.search(h3):
        a += 2
        flags.append(
            "Tell-don't-show generic hook ('kejadian aneh'/'hal aneh') in 0–5s: "
            "show the exact concrete bizarre event/object immediately instead of summarizing it."
        )
    else:
        flags.append(cfg["hook_hint"])
    if NUM.search(h3) or LOCAL.search(h3):
        a += 3
    if BAD_OPEN.search(first):
        a -= 6
        flags.append(f'Weak opening line detected: "{first[:50]}"')
    if cfg["open_rx"].search(first):
        a += 3
    pts["hook_auto"] = max(0, min(12, a))

    # B. Concrete detail before 8s (0–8)
    b = 0
    if NUM.search(h8):
        b += 5
    else:
        flags.append("No concrete number, time, or price before second 8.")
    if LOCAL.search(h8):
        b += 3
    pts["konkret"] = b

    # C. Indonesian relatable anchors across script (0–10)
    full = " ".join(l["text"] for l in lines)
    loc = set(m.group(0).lower().strip() for m in LOCAL.finditer(full))
    pts["lokal_auto"] = min(10, len(loc) * 2)
    if len(loc) < 3 and genre != "fantasi":
        flags.append("Low local anchor density (<3 cultural/daily markers: warkop, RT, family, food, money, etc.).")

    # D. Structure & pacing for genre (0–8)
    d = 0
    s_min, s_max = cfg["sweet"]
    o_min, o_max = cfg["ok"]
    if s_min <= dur <= s_max:
        d += 5
    elif o_min <= dur < s_min or s_max < dur <= o_max:
        d += 3
        flags.append(f"Estimated duration ~{dur:.0f}s is outside {genre} sweet spot ({cfg['dur_label']}).")
    else:
        flags.append(
            f"Estimated duration ~{dur:.0f}s is too {'short' if dur < o_min else 'long'} for {genre} ({cfg['dur_label']})."
        )

    gaps = [(lines[i]["t"], lines[i + 1]["t"]) for i in range(len(lines) - 1) if lines[i + 1]["t"] - lines[i]["t"] > 5]
    if not gaps:
        d += 3
    else:
        flags.append(f"Found {len(gaps)} gap(s) >5s without a new beat (e.g., {gaps[0][0]:.0f}s–{gaps[0][1]:.0f}s).")
    pts["struktur"] = d

    # E. Penalties
    pen = 0
    tail = " ".join(l["text"] for l in lines[-2:])
    if CTA.search(tail):
        pen -= 2
        flags.append(
            "Ending closes with CTA/poll. Twist/punchline must hit FIRST; keep black end cards <=1.0–1.2s "
            "(A/B test: a 3.2s black end card caused drop at 1:07 & cut full-watch to 12.8%) or overlay CTA over the final scene while audio plays."
        )
    if cek_visual:
        hv = [v for v in visuals if v["t"] <= 0.5 and re.search(r"(teks|text|hook|judul)", v["text"], re.I)]
        if not hv:
            pen -= 3
            flags.append(
                "Missing frame 0:00 on-screen hook text (`[VISUAL teks hook: ...]`). A/B test: skipping it caused 50% drop at 0:01; "
                "adding it doubled AWT and held ~70–75% at 0:03. Do not animate from scale(0)."
            )
        else:
            has_action = any(
                v["t"] <= 0.5 and VISUAL_ACTION_RX.search(v["text"]) for v in visuals
            )
            if not has_action:
                flags.append(
                    "Advisory: 0:00 visual tag only specifies hook text, not frame 0:00 visual action. "
                    "Never open on a static wide sitting shot — specify a close-up action/shock frame."
                )

    speech_lines = [l for l in lines if l["words"] > 0]
    early_beats = [l for l in speech_lines if l["t"] < 5.0]
    first_words = speech_lines[0]["words"] if speech_lines else 0
    if len(early_beats) <= 1 or first_words >= 14:
        pen -= 4
        flags.append(
            f"Slow 0–5s pacing (only {len(early_beats)} beat / {first_words} words in line 1). "
            "Real A/B proof (Ep 4): a single 18-word / 6.5s opening beat caused 65% drop at 0:01. "
            "Break 0–5s into >=2–3 snappy beats (<12 words each) with immediate visual/dialogue action."
        )

    enum_cnt = sum(1 for l in speech_lines if l["t"] < 30.0 and ENUM_OPEN.search(l["text"]))
    if enum_cnt >= 2:
        pen -= 3
        flags.append(
            f"Listicle/enumeration narration in 0–30s ({enum_cnt}x Pertama/Kedua/Ketiga) delays character dialogue/conflict. "
            "Open in medias res with dialogue/action instead of listing events."
        )

    avg_beat = dur / max(1, len(speech_lines))
    if avg_beat > 4.2:
        pen -= 2
        flags.append(
            f"Slow overall beat density (avg {avg_beat:.1f}s/beat; viral benchmark <=2.5s/beat). Cut camera/beats faster."
        )
    elif avg_beat > 3.5:
        flags.append(
            f"Advisory: avg {avg_beat:.1f}s/beat is slightly slow (viral benchmark <=2.5s/beat)."
        )
    if cfg["mystery"]:
        early = window(lines, 0, dur * 0.25)
        if part == 1 and SPOIL.search(early):
            pen -= 6
            flags.append("Early spoiler in first 25% kills the ghost-vs-human mystery before it builds.")
    if part >= 2:
        if not re.search(r"(ternyata|udah ketauan|sekarang|udah \d|sejak|part|setelah)", h8, re.I):
            pen -= 4
            flags.append("Continuation part lacks a fast recap + new hook in the first 8s ('Turns out X. Now Y').")
    if caption:
        if cfg["mystery"] and CAPTION_SPOIL.search(caption):
            pen -= 3
            flags.append("Caption spoils the mystery answer.")
        if re.match(r"^\s*(part|bagian|episode|eps)", caption, re.I):
            pen -= 2
            flags.append("Caption opens with 'Part/Episode'. Open with a question or hook instead.")
        if "?" not in caption and genre not in ("sketsa", "drama"):
            flags.append("Caption has no question to spark comments.")
    and_then_cnt = sum(1 for l in lines if AND_THEN.search(l["text"]))
    if and_then_cnt >= 2:
        flags.append(
            f"Advisory: {and_then_cnt} beats open with flat 'and then' connectors (terus/lalu/kemudian). "
            "Prefer 'but / therefore' causality (conflict or consequence)."
        )
    pts["penalti"] = pen

    auto = max(0, sum(pts.values()))
    return pts, auto, flags


def score_all_genres(lines, dur, part, caption, cek_visual=True):
    clean_lines = [l for l in lines if not l.get("visual")]
    full_text = " ".join(l["text"] for l in clean_lines)
    ranked = []
    for g in GENRES:
        pts, auto, flags = score(lines, dur, part, caption, g, cek_visual)
        sig, in_sweet = genre_affinity(full_text, dur, g)
        ranked.append((auto, sig, in_sweet, g, pts, flags))
    ranked.sort(key=lambda x: (-x[0], -x[1], -x[2], list(GENRES.keys()).index(x[3])))
    return ranked


def main():
    ap = argparse.ArgumentParser(description="Score Indonesian short-form animation scripts across 6 genres")
    ap.add_argument("file")
    ap.add_argument("--genre", choices=["auto"] + list(GENRES.keys()), default="auto")
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--caption", default="")
    ap.add_argument("--wps", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-visual", action="store_true", help="skip frame 0:00 visual hook check (for raw ASR transcripts)")
    a = ap.parse_args()

    lines, dur = parse(open(a.file, encoding="utf-8").read().splitlines(), a.wps)
    cek_visual = not a.no_visual

    if a.genre == "auto":
        ranked = score_all_genres(lines, dur, a.part, a.caption, cek_visual)
        best_auto, _, _, best_g, pts, flags = ranked[0]
        per_genre = {g: auto for auto, _, _, g, _, _ in ranked}
        auto = best_auto
        selected = best_g
    else:
        pts, auto, flags = score(lines, dur, a.part, a.caption, a.genre, cek_visual)
        ranked = None
        per_genre = None
        selected = a.genre

    if a.json:
        res = {
            "genre_mode": a.genre,
            "selected_genre": selected,
            "durasi_estimasi": dur,
            "komponen": pts,
            "skor_otomatis_maks45": auto,
            "flags": flags,
        }
        if per_genre is not None:
            res["per_genre"] = per_genre
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if ranked is not None:
        print(f"Estimated duration ~{dur:.0f}s | Per-genre fit (Auto /45):")
        for idx, (g_auto, _, _, g, _, _) in enumerate(ranked):
            mark = "★" if idx == 0 else " "
            tag = "  (best fit)" if idx == 0 else ""
            print(f"  {mark} {g:13s} {g_auto:2d}/45{tag}")
        print()

    print(f"Selected: {selected} ({GENRES[selected]['label']}) | Auto score: {auto}/45")
    for k, v in pts.items():
        print(f"  {k:12s} {v}")
    print("Flags:")
    [print("  -", f) for f in flags] or print("  (none)")
    print(GENRES[selected]["rubrik"])
    print(PSYCHOLOGY_CHECKLIST)
    print(ANTI_BIAS_RULES)


if __name__ == "__main__":
    main()
