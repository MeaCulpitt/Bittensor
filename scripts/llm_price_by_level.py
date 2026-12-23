#!/usr/bin/env python3
"""Cheapest open-weight models by size level, function, and flag (Bittensor subnets).

Inventory of open-source LLM inference subnets (Dec 2026):
  SN64  Chutes   chutes.ai            public JSON model+price API
  SN53  engy     api.engy.ai          public /v1/models + pricing table
  SN132 Kitani   api.kitani.ai        public /v1/models with $/M embedded
  SN103 Terza    terza.si             public model catalog with live miner quotes
  SN28  SayGM    api.saygm.com        public OpenAI-style catalog, cheapest-offer prices
Inventory members without anonymous pricing (noted in output, not ranked):
  SN46  Instant  instantnetwork.ai    models public, pricing Bittensor-metered
  SN95  Actual   api.actual.inc       /v1/models requires API key
  SN2   DaniLabs api.danilabs.ai      /v1/models requires API key

Per model this script derives:
  size level  - Nano <8B, Small 8-32B, Mid 32-70B, Large 70-200B, Frontier >=200B,
                by TOTAL params (provider-published parameter count first, then the
                curated table below, then explicit sizes in the model name).
  function    - language / vision-language / video-language / image-gen /
                video-gen / tts / music / transcription / decision, from each
                provider's modality, capability, or offer-detail fields.
  flags       - abliterated, uncensored, flash, tee, moe, quant, available,
                from provider fields and model-name markers.

"Cheapest" = lowest input $/M tokens; ties broken by output $/M.
Per-level tables use per-token models only; per-function tables include
per-second (video) and per-image pricing with the unit shown.
Only models marked closed (closed prefix / model_class=frontier) or explicitly
unavailable are excluded from ranking; open-weight status is not
assumed-closed when unknown.

Usage:
  python3 scripts/llm_price_by_level.py [--markdown OUT.md] [--json OUT.json]
      [--quiet] [--function language,vision-language,...] [--flag abliterated,flash,...]
Exit 0 unless every priced source fails (exit 2). Cron-friendly: one provider
failing degrades to a note, never a crash.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
PACED = 1.5  # seconds between provider fetches (courtesy rate limit)

FUNCTIONS = ["language", "vision-language", "video-language", "image-gen",
             "video-gen", "tts", "music", "transcription", "decision"]
FLAG_KEYS = ["abliterated", "uncensored", "flash", "tee", "moe"]

# ---------------------------------------------------------------- fetchers

def http_get(url, timeout=25):
    last = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(4_000_000).decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2)
    raise last


def fetch_chutes():
    """SN64 Chutes: chutes.ai/api/models, USD per 1M tokens in JSON. -> (rows, notes)"""
    d = json.loads(http_get("https://chutes.ai/api/models"))
    out = []
    for m in d.get("models", []):
        if m.get("kind") != "llm" or m.get("input_price") is None:
            continue
        out.append(dict(
            subnet="Chutes (SN64)", sn=64,
            model=m["id"],
            in_price=float(m["input_price"]),
            out_price=float(m["output_price"]) if m.get("output_price") is not None else None,
            cache_price=float(m["cache_read_price"]) if m.get("cache_read_price") is not None else None,
            price_unit="tok",
            endpoint="chutes.ai  model=" + m["id"],
            source="https://chutes.ai/api/models",
            meta=dict(in_m=m.get("input_modalities"), out_m=m.get("output_modalities"),
                      feats=set(m.get("supported_features") or []), caps={},
                      abliterated=m.get("abliterated") is True,
                      tee=m.get("tee") is True,
                      quant=m.get("quantization"),
                      desc=""),
        ))
    return out, []


def clean_engy_name(name):
    """'deepseek-v4.1-flash 1017 New Hot 80% off' -> 'deepseek-v4.1-flash-1017'."""
    n = re.sub(r"\s*[—-]\s*$", "", name)
    n = re.sub(r"\s+(New|Hot)\b", "", n)
    n = re.sub(r"\s+\d+% off\b", "", n)
    toks = n.split()
    if len(toks) >= 2 and toks[-1].isdigit():
        toks[-2:] = [toks[-2] + "-" + toks[-1]]
    return " ".join(toks).strip()


def fetch_engy():
    """SN53 engy: /v1/models (list+modalities) + engy.ai/pricing HTML table ('Engy:' column)."""
    models = json.loads(http_get("https://api.engy.ai/v1/models"))
    live = {m.get("id"): m for m in models.get("data", [])}
    html = http_get("https://engy.ai/pricing")
    rows = re.findall(r"<tr[\s\S]*?</tr>", html)

    def cells(r):
        return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", td)).strip()
                for td in re.findall(r"<t[dh][\s\S]*?</t[dh]>", r)]

    def engy_price(cell):
        m = re.search(r"Engy:\s*\$([\d.]+)", cell)
        return float(m.group(1)) if m else None

    out, skipped = [], []
    for r in rows:
        c = cells(r)
        if len(c) < 4 or not c[0]:
            continue
        name = clean_engy_name(c[0])
        if name.lower() == "model":
            continue  # pricing table header row
        if name not in live:
            skipped.append(name + " (in table, not in /v1/models)")
            continue
        price_cells = [x for x in c[1:] if "Engy: $" in x]
        lm = live[name]
        if len(price_cells) >= 2:
            rec = dict(in_price=engy_price(price_cells[0]),
                       out_price=engy_price(price_cells[1]),
                       price_unit="tok")
        elif name.lower().startswith("minimax-h3"):
            v = [engy_price(x) for x in c[1:]]
            v = [x for x in v if x is not None]
            if not v:
                skipped.append(name + " (per-second video model, no price parsed)")
                continue
            rec = dict(in_price=None, out_price=v[0], price_unit="video_second")
        else:
            skipped.append(name + " (no per-token price cells)")
            continue
        if rec["in_price"] is None and rec["out_price"] is None:
            skipped.append(name + " (no Engy price parsed)")
            continue
        rec.update(
            subnet="engy (SN53)", sn=53, model=name, cache_price=None,
            endpoint="api.engy.ai/v1  model=" + name,
            source="https://engy.ai/pricing",
            meta=dict(in_m=lm.get("input_modalities"), out_m=lm.get("output_modalities"),
                      feats=set(), caps={}, abliterated=False, tee=False, quant=None,
                      desc=""),
        )
        out.append(rec)
    notes = []
    if skipped:
        notes.append("engy: skipped from ranking: " + "; ".join(skipped) + ".")
    return out, notes


def fetch_kitani():
    """SN132 Kitani: /v1/models with suggested_*_price_per_million, parameter_count,
    capabilities, modalities, availability; morgana is priced per image in its description."""
    d = json.loads(http_get("https://api.kitani.ai/v1/models"))
    out = []
    for m in d.get("data", []):
        desc = m.get("description") or ""
        caps = set(m.get("capabilities") or [])
        inm = m.get("input_modalities")
        outm = m.get("output_modalities")
        rec = None
        if "image_generation" in caps or "image" in (outm or []):
            mpr = re.search(r"\$([\d.]+)\s+per", desc)
            if mpr:
                rec = dict(in_price=float(mpr.group(1)), out_price=None, price_unit="image")
        if rec is None:
            inp = m.get("suggested_input_price_per_million")
            if inp is not None:
                rec = dict(in_price=float(inp),
                           out_price=float(m["suggested_output_price_per_million"])
                           if m.get("suggested_output_price_per_million") is not None else None,
                           price_unit="tok")
        if rec is None:
            continue
        rec.update(
            subnet="Kitani (SN132)", sn=132, model=m["id"], cache_price=None,
            endpoint="api.kitani.ai/v1  model=" + m["id"],
            source="https://api.kitani.ai/v1/models",
            param_hint=float(m["parameter_count"]) / 1e9 if m.get("parameter_count") else None,
            meta=dict(in_m=inm, out_m=outm, feats=caps, caps={},
                      abliterated="abliterated" in (m["id"] + " " + (m.get("source_model") or "")).lower(),
                      tee=False, quant=None, desc=desc,
                      available=m.get("available") is not False),
        )
        out.append(rec)
    return out, []


def fetch_terza():
    """SN103 Terza: /api/public/model-catalog, live per-miner quotes in $/M tokens.
    All functions included; cheapest group per model."""
    d = json.loads(http_get("https://terza.si/api/public/model-catalog"))
    models = d if isinstance(d, list) else d.get("models", d.get("data", []))
    out = []
    n_unpriced = 0
    for m in models:
        name = m.get("displayName") or m.get("id")
        best = None
        cats, feats = set(), set()
        for g in m.get("groups", []):
            od = (g.get("capabilities") or {}).get("offer_details") or {}
            cats |= set(od.get("categories") or [])
            feats |= set(od.get("features") or [])
            if g.get("pricingUnit") != "per_million_tokens":
                continue
            ip, op = g.get("inputPricePerM"), g.get("outputPricePerM")
            if ip is None or ip <= 0:
                continue
            if best is None or ip < best[0]:
                best = (ip, op, g.get("tier"), g.get("label"), (g.get("miner") or {}).get("uid"))
        if best is None:
            n_unpriced += 1
            continue
        ip, op, tier, label, uid = best
        out.append(dict(
            subnet="Terza (SN103)", sn=103,
            model=name,
            in_price=float(ip), out_price=float(op) if op is not None else None,
            cache_price=None, price_unit="tok",
            endpoint="terza.si  model=" + name + (f"  [{label or tier} @miner{uid}]" if uid else ""),
            source="https://terza.si/api/public/model-catalog",
            meta=dict(in_m=list(cats), out_m=list(cats), feats=feats, caps={},
                      abliterated=False, tee=False, quant=None, desc="",
                      modality=m.get("modality")),
        ))
    notes = []
    if n_unpriced:
        notes.append(f"Terza: {n_unpriced} catalog models currently unpriced (no positive miner quote).")
    return out, notes


def fetch_saygm():
    """SN28 SayGM: api.saygm.com/v1/models, OpenAI-style. Prices in nanodollars per
    1M tokens (or per video second); basis 'cheapest_eligible_offer'. Open models only
    (model_class='open'); closed frontier pass-throughs are noted, not ranked."""
    d = json.loads(http_get("https://api.saygm.com/v1/models"))
    out, n_closed = [], 0
    for m in d.get("data", []):
        if m.get("available") is not True:
            continue
        if m.get("model_class") != "open":
            n_closed += 1
            continue
        p = m.get("pricing") or {}
        dims = p.get("dimensions") or {}

        def usd(k):
            v = dims.get(k)
            return v / 1e9 if v is not None else None

        unit = p.get("unit")
        if unit == "ndollars_per_mtok":
            ip, op, cp = usd("input_per_mtok_ndollars"), usd("output_per_mtok_ndollars"), usd("cache_read_per_mtok_ndollars")
            pu = "tok"
        elif unit == "ndollars_per_video_second":
            ip, op, cp = None, usd("output_per_video_second_ndollars"), None
            pu = "video_second"
        else:
            continue
        if ip is None and op is None:
            continue
        arch = m.get("architecture") or {}
        out.append(dict(
            subnet="SayGM (SN28)", sn=28,
            model=m["id"],
            in_price=ip, out_price=op, cache_price=cp, price_unit=pu,
            endpoint="api.saygm.com/v1  model=" + m["id"],
            source="https://api.saygm.com/v1/models",
            meta=dict(in_m=arch.get("input_modalities"), out_m=arch.get("output_modalities"),
                      feats=set(), caps=m.get("capabilities") or {},
                      abliterated="abliterated" in m["id"].lower(),
                      tee=m.get("confidential") is True, quant=None, desc=""),
        ))
    notes = []
    if n_closed:
        notes.append(f"SayGM: {n_closed} closed frontier pass-through models (Claude/GPT/Gemini etc.) excluded from ranking.")
    return out, notes

# ------------------------------------------------------- size classification

# (normalized-prefix, total_B, active_B, open_weight, note)
# Checked longest-first; sources: provider/HF model cards, Dec 2026.
SIZE_TABLE = [
    ("deepseek-v4.1-flash", 552, 16, True, "HF DeepSeek-V4.1-Flash: 552B MoE, 8-16B active (Kitani states 763B)"),
    ("deepseek-v4-flash",   284, 13, True, "DeepSeek V4 paper (Aug 2026): V4-Flash 284B, 13B active"),
    ("deepseek-v4-pro",     1600, 49, True, "HF DeepSeek-V4-Pro: 1.6T, 49B active"),
    ("deepseek-v3",         671, 37, True, "DeepSeek-V3: 671B, 37B active"),
    ("glm-5.3-flash",       320, 18, True, "HF zai-org/GLM-5.3-Flash: 320B, 18B active"),
    ("glm-5.4",             744, 40, True, "GLM-5.x base (assumed: 744B, 40B active)"),
    ("glm-5.3",             744, 40, True, "Z.ai GLM-5 family: ~744B, 40B active"),
    ("glm-5.2",             744, 40, True, "Z.ai GLM-5 family: ~744B, 40B active"),
    ("glm-5.1",             744, 40, True, "Z.ai GLM-5 family: ~744B, 40B active"),
    ("glm-5",               744, 40, True, "Z.ai GLM-5 family: ~744B, 40B active"),
    ("kimi-k3.1-pro",       2800, 104, True, "HF moonshotai/Kimi-K3.1-Pro: 2.8T, 104B active"),
    ("kimi-k3.1",           2800, 104, True, "Kimi K3.1: 2.8T, 104B active"),
    ("kimi-k3",             2800, 104, True, "HF moonshotai/Kimi-K3: 2.8T, 104B active"),
    ("kimi-k2.7",           1000, 32, True, "Kimi K2 lineage (assumed: 1T, 32B active)"),
    ("kimi-k2.6",           1000, 32, True, "Kimi K2 lineage (assumed: 1T, 32B active)"),
    ("kimi-k2",             1000, 32, True, "Kimi K2: 1T, 32B active"),
    ("inkling-2-mini",      26.4, 5.4, True, "Thinking Machines card: 26.4B, 5.4B effective active"),
    ("inkling-2-small",     594, 17, True, "Thinking Machines blog: 594B, 17B active"),
    ("inkling",             952, None, True, "HF thinkingmachines/Inkling: 952B"),
    ("ergo",                1100, 55, True, "Amazon Bedrock card: 1.1T, 55B active"),
    ("minimax-h3",          33.1, None, True, "HF MiniMax-H3: 33.1B, omni/video model"),
    ("qwen4-max",           2400, 71, False, "Alibaba: 2.4T, 71B active, cloud-only (no downloadable weights)"),
    ("qwen3.8-max",         2400, 95, True, "Qwen3.8-Max = Qwen3.8-2.4T-A95B, open weights"),
    ("qwen3.8-2.4t-a95b",   2400, 95, True, "name: 2.4T, 95B active"),
    ("gpt-oss-120b",        117, 5.1, True, "OpenAI gpt-oss-120b: 117B, 5.1B active"),
    ("gpt-oss-20b",         21, 3.6, True, "OpenAI gpt-oss-20b: 21B, 3.6B active"),
    ("gemma-4-e2b",         3, 2, True, "effective-2B Gemma 3n-class (assumed raw ~3B)"),
    ("llama-3.3-70b",       70, 70, True, "Meta Llama 3.3 70B"),
    ("llama-3.1-70b",       70, 70, True, "Meta Llama 3.1 70B"),
    ("mistral-large",       123, 123, True, "Mistral Large: 123B"),
]

CLOSED_PREFIXES = (
    "claude", "gemini", "grok", "doubao", "seedance", "seedream",
    "eleven", "whisper", "tts-", "muse", "kling", "ace-step", "acemusic",
    "gpt-4", "gpt-5", "gpt-6", "gpt-image", "veo",  # gpt-oss handled by SIZE_TABLE first
)

LEVELS = [("Nano", 0, 8), ("Small", 8, 32), ("Mid", 32, 70), ("Large", 70, 200), ("Frontier", 200, float("inf"))]


def normalize(name):
    n = name.split("/")[-1].lower()
    for tag in ("-uncensored-tee", "-uncensored", "-abliterated", "-heretic", "-tee",
                "-fp8", "-nvfp4", "-int4", "-it"):
        n = n.replace(tag, "")
    return n.strip(" -.")


def level_of(total_b):
    if total_b is None:
        return "unknown"
    for name, lo, hi in LEVELS:
        if lo <= total_b < hi:
            return name
    return "unknown"


def classify(name, param_hint):
    """-> (total_B, active_B, open: bool|None, note). open=False only when closed."""
    if param_hint:
        return param_hint, None, None, f"provider: parameter_count {param_hint:g}B"
    n = normalize(name)
    for prefix, tot, act, openw, note in SIZE_TABLE:
        if n.startswith(prefix):
            return tot, act, openw, note
    m = re.search(r"(\d+(?:\.\d+)?)\s*[tT](?![a-z0-9])", n)
    if m:
        return float(m.group(1)) * 1000, None, None, "name: explicit T"
    m = re.search(r"(\d+)\s*x\s*(\d+(?:\.\d+)?)[bB](?![a-z0-9])", n)
    if m:
        return float(m.group(1)) * float(m.group(2)), None, None, "name: experts x params"
    m = re.search(r"(?<![\w.])(\d+(?:\.\d+)?)\s*[bB](?![a-z0-9])", n)
    if m:
        return float(m.group(1)), None, None, "name: explicit B"
    for cp in CLOSED_PREFIXES:
        if n.startswith(cp):
            return None, None, False, "closed model (no public weights/size)"
    return None, None, None, "unknown"


def active_from_name(name):
    """'a3b'/'A17B' active-params marker in the raw model name."""
    m = re.search(r"[aA](\d+(?:\.\d+)?)b(?![a-z0-9])", name.split("/")[-1])
    return float(m.group(1)) if m else None


def function_of(meta):
    """Primary function from provider modalities/capabilities/offer features."""
    inm = set(meta.get("in_m") or [])
    outm = set(meta.get("out_m") or [])
    feats = set(meta.get("feats") or [])
    caps = meta.get("caps") or {}
    if "transcription" in feats:
        return "transcription"
    if "video" in outm or "video_generation" in feats or caps.get("video_generation"):
        return "video-gen"
    if "image" in outm or "image_generation" in feats or caps.get("image_generation"):
        return "image-gen"
    if "audio" in outm or caps.get("audio_output_only"):
        return "tts" if ("speech_generation" in feats) else "music"
    if meta.get("modality") == "decision" or "structured_decisions" in feats:
        return "decision"
    if "video" in inm:
        return "video-language"
    if "image" in inm or "vision" in feats or caps.get("vision") or caps.get("image_input"):
        return "vision-language"
    return "language"


def flags_of(rec, total_b, active_b):
    name = rec["model"]
    low = name.lower()
    meta = rec.get("meta", {})
    desc = (meta.get("desc") or "").lower()
    if total_b and active_b and active_b * 1.01 < total_b:
        moe = True
    elif re.search(r"-a\d+(?:\.\d+)?b", low):
        moe = True
    else:
        moe = "mixture-of-experts" in desc or " moe" in desc
    quant = meta.get("quant")
    if not quant and "nvfp4" in low:
        quant = "nvfp4"
    if not quant and "-fp8" in low:
        quant = "fp8"
    return dict(
        abliterated=bool(meta.get("abliterated")),
        uncensored="uncensored" in low,
        flash="flash" in low,
        tee=bool(meta.get("tee")) or "-tee" in low or low.endswith("tee"),
        moe=moe,
        quant=quant,
        available=bool(meta.get("available", True)),
    )

# ---------------------------------------------------------------- main

def fmt_price(r):
    """(in_str, out_str, unit_suffix) for display."""
    suf = {"tok": "/Mtok", "video_second": "/s (out)", "image": "/img"}[r.get("price_unit", "tok")]
    ip = ("${:.3f}".format(r["in_price"]) if r.get("in_price") is not None else "-")
    op = ("${:.3f}".format(r["out_price"]) if r.get("out_price") is not None else "-")
    return ip, op, suf


def run(quiet=False, fns=None, fls=None):
    log = (lambda *a: None) if quiet else (lambda *a: print(*a, file=sys.stderr))
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sources, models, notes = {}, [], []

    for label, fn in [
        ("SN64 Chutes", fetch_chutes),
        ("SN53 engy", fetch_engy),
        ("SN132 Kitani", fetch_kitani),
        ("SN103 Terza", fetch_terza),
        ("SN28 SayGM", fetch_saygm),
    ]:
        try:
            t0 = time.time()
            rows, extra_notes = fn()
            for r in rows:
                r["fetched"] = ts
            models.extend(rows)
            notes.extend(extra_notes)
            sources[label] = dict(ok=True, n=len(rows), fetched=ts,
                                  secs=round(time.time() - t0, 1))
            log(f"  {label}: {len(rows)} priced models")
        except Exception as e:  # noqa: BLE001
            sources[label] = dict(ok=False, error=f"{type(e).__name__}: {e}")
            log(f"  {label}: FAILED {type(e).__name__}: {e}")
        time.sleep(PACED)

    notes += [
        "SN46 Instant: 4 models public (DeepSeek-V4.1-Flash-1017, GLM-5.3-Flash, Kimi-K3.1-Pro, Qwen3.8-27B); no public USD pricing (Bittensor-metered).",
        "SN95 Actual: api.actual.inc/v1/models requires an API key; /models is a download catalog without token prices.",
        "SN2 DaniLabs: api.danilabs.ai/v1/models requires an API key; studio.inferencelabs.com does not resolve.",
    ]

    for r in models:
        tot, act, openw, note = classify(r["model"], r.get("param_hint"))
        if act is None:
            act = active_from_name(r["model"])
        r.update(total_b=tot, active_b=act, open=openw, size_note=note,
                 level=level_of(tot), function=function_of(r.get("meta", {})),
                 flags=flags_of(r, tot, act))
        r.pop("meta", None)
        r.pop("param_hint", None)

    # Exclusions: explicitly closed, or explicitly unavailable.
    ranked = [r for r in models if r["open"] is not False and r["flags"]["available"]
              and r["in_price"] is not None]
    closed = [r for r in models if r["open"] is False]
    unavail = [r for r in models if r["flags"]["available"] is False and r["open"] is not False]
    unranked = [r for r in ranked if r["total_b"] is None]
    tok_ranked = [r for r in ranked if r.get("price_unit", "tok") == "tok" and r["total_b"] is not None]

    def in_scope(r):
        if fns and r["function"] not in fns:
            return False
        if fls and any(not r["flags"].get(f) for f in fls):
            return False
        return True

    scope_ranked = [r for r in ranked if in_scope(r)]

    lines = []
    lines.append("# Cheapest open-weight models by level, function, and flag (Bittensor subnets)")
    lines.append("")
    lines.append(f"Generated {ts}. Cheapest = lowest input $/M tokens (ties: output). "
                 "Levels by total params: Nano <8B, Small 8-32B, Mid 32-70B, Large 70-200B, Frontier >=200B.")
    if fns or fls:
        fstr = ", ".join(fns) if fns else "any"
        lstr = ", ".join(fls) if fls else "any"
        lines.append(f"Filtered: function in {{{fstr}}}, flags {{{lstr}}}.")
    lines.append("")

    # ---- section 1: cheapest per level (per-token models)
    lines.append("## Cheapest per level")
    lines.append("")
    lines.append("| Level | Model | Params | Active | Subnet | Function | Flags | $ in | $ out | Cache | Endpoint |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")

    def best_for(level, pool):
        rows = [r for r in pool if r["level"] == level]
        if not rows:
            return None
        return min(rows, key=lambda r: (r["in_price"], r["out_price"] or 0))

    for lv, _, _ in LEVELS:
        b = best_for(lv, [r for r in scope_ranked if r.get("price_unit", "tok") == "tok"
                          and r["function"] in ("language", "vision-language", "video-language")])
        if not b:
            lines.append(f"| {lv} | - | - | - | - | - | - | - | - | - | - |")
        else:
            ip, op, _ = fmt_price(b)
            lines.append("| {lv} | **{m}** | {p} | {a} | {s} | {fn} | {fl} | {i} | {o} | {c} | {e} |".format(
                lv=lv, m=b["model"],
                p="{:g}B".format(b["total_b"]),
                a=("{:g}B".format(b["active_b"]) if b["active_b"] is not None else "-"),
                s=b["subnet"], fn=b["function"],
                fl=flags_str(b),
                i=ip, o=op,
                c=("{:.3f}".format(b["cache_price"]) if b.get("cache_price") is not None else "-"),
                e=b["endpoint"]))
    lines.append("")

    # ---- section 2: cheapest per function (any price unit)
    lines.append("## Cheapest per function")
    lines.append("")
    lines.append("| Function | Model | Subnet | $ in | $ out | Unit | Level |")
    lines.append("|---|---|---|---|---|---|---|")
    f_scope = [f for f in FUNCTIONS if not fns or f in fns]
    for fn in f_scope:
        rows = [r for r in scope_ranked if r["function"] == fn]
        if not rows:
            lines.append(f"| {fn} | - | - | - | - | - | - |")
            continue
        b = min(rows, key=lambda r: ((r["in_price"] if r["in_price"] is not None else 1e9),
                                     r["out_price"] or 0))
        ip, op, suf = fmt_price(b)
        lines.append("| {fn} | **{m}** | {s} | {i} | {o} | {u} | {l} |".format(
            fn=fn, m=b["model"], s=b["subnet"], i=ip, o=op, u=suf,
            l=b["level"] if b["level"] != "unknown" else "-"))
    lines.append("")

    # ---- section 3: cheapest per flag
    lines.append("## Cheapest per flag")
    for fk in FLAG_KEYS:
        rows = [r for r in scope_ranked if r["flags"].get(fk)]
        if not rows:
            continue
        rows = sorted(rows, key=lambda r: (r["in_price"] if r["in_price"] is not None else 1e9,
                                           r["out_price"] or 0))
        lines.append("")
        lines.append(f"### {fk} ({len(rows)} models)")
        lines.append("")
        lines.append("| Model | Level | Function | Subnet | $ in | $ out | Unit |")
        lines.append("|---|---|---|---|---|---|---|")
        for b in rows[:6]:
            ip, op, suf = fmt_price(b)
            lines.append("| {m} | {l} | {fn} | {s} | {i} | {o} | {u} |".format(
                m=b["model"],
                l=b["level"] if b["level"] != "unknown" else "-",
                fn=b["function"], s=b["subnet"], i=ip, o=op, u=suf))
        if len(rows) > 6:
            lines.append(f"| ... +{len(rows) - 6} more | | | | | | |")
    lines.append("")

    # ---- notes
    lines.append("## Notes")
    for n in notes:
        lines.append(f"- {n}")
    closed_names = sorted({r["model"] for r in closed})
    if closed:
        shown = ", ".join(closed_names[:8])
        more = "..." if len(closed_names) > 8 else ""
        lines.append(f"- Closed models excluded from ranking: {len(closed)} ({shown}{more}).")
    if unavail:
        lines.append("- Unavailable models excluded from ranking: "
                     + ", ".join(sorted(f"{r['model']} @ {r['subnet']}" for r in unavail)) + ".")
    if unranked:
        lines.append("- Open-weight, size not established (unranked): "
                     + ", ".join(sorted(f"{r['model']} @ {r['subnet']}" for r in unranked)) + ".")
    lines.append("")

    # ---- appendix
    lines.append("## Appendix: all open models")
    lines.append("")
    lines.append("| Level | Model | Function | Flags | Subnet | $ in | $ out | Params | Size basis |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    order = {name: i for i, (name, _, _) in enumerate(LEVELS)}
    for r in sorted(scope_ranked, key=lambda r: (order.get(r["level"], 99),
                                                 r["in_price"] if r["in_price"] is not None else 1e9)):
        ip, op, _ = fmt_price(r)
        lines.append("| {l} | {m} | {fn} | {fl} | {s} | {i} | {o} | {p} | {n} |".format(
            l=r["level"] if r["level"] != "unknown" else "-",
            m=r["model"], fn=r["function"], fl=flags_str(r), s=r["subnet"],
            i=ip, o=op,
            p=("{:g}B".format(r["total_b"]) if r["total_b"] is not None else "-"),
            n=r["size_note"]))
    lines.append("")

    # ---- sources
    lines.append("## Sources")
    for s, v in sources.items():
        if v.get("ok"):
            lines.append(f"- {s}: OK, {v['n']} priced models, fetched {v['fetched']} ({v['secs']}s)")
        else:
            lines.append(f"- {s}: FAILED - {v.get('error')}")

    return "\n".join(lines) + "\n", sources, models


def flags_str(r):
    parts = []
    for fk in FLAG_KEYS:
        if r["flags"].get(fk):
            parts.append(fk)
    if r["flags"].get("quant"):
        parts.append(r["flags"]["quant"])
    return ", ".join(parts) if parts else "-"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", metavar="PATH", help="write markdown to PATH")
    ap.add_argument("--json", dest="json_path", metavar="PATH", help="write raw records to PATH")
    ap.add_argument("--quiet", action="store_true", help="no progress on stderr")
    ap.add_argument("--function", metavar="F1,F2",
                    help=f"restrict to functions: {','.join(FUNCTIONS)}")
    ap.add_argument("--flag", metavar="F1,F2",
                    help=f"restrict to models carrying all of these flags: {','.join(FLAG_KEYS)},quant:<x>")
    args = ap.parse_args()

    fns = None
    if args.function:
        fns = [x.strip() for x in args.function.split(",") if x.strip()]
        bad = [x for x in fns if x not in FUNCTIONS]
        if bad:
            ap.error(f"unknown function(s): {', '.join(bad)} (valid: {', '.join(FUNCTIONS)})")
    fls = None
    if args.flag:
        fls = [x.strip() for x in args.flag.split(",") if x.strip()]
        bad = [x for x in fls if x not in FLAG_KEYS and not x.startswith("quant:")]
        if bad:
            ap.error(f"unknown flag(s): {', '.join(bad)} (valid: {', '.join(FLAG_KEYS)}, quant:<value>)")
        # quant:<x> handled by post-filter below if ever extended; core flags only for now
        fls = [x for x in fls if x in FLAG_KEYS]

    md, sources, models = run(quiet=args.quiet, fns=fns, fls=fls)
    if args.markdown:
        with open(args.markdown, "w") as f:
            f.write(md)
        if not args.quiet:
            print(f"wrote {args.markdown}", file=sys.stderr)
    else:
        sys.stdout.write(md)
    if args.json_path:
        with open(args.json_path, "w") as f:
            json.dump({"sources": sources, "models": models}, f, indent=1)
    if not any(v.get("ok") for v in sources.values()):
        sys.exit(2)


if __name__ == "__main__":
    main()
