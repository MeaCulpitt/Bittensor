#!/usr/bin/env python3
"""Cheapest open-weight LLM inference by size level, across Bittensor subnets.

Inventory of open-source LLM inference subnets (seed, Dec 2026):
  SN64  Chutes   chutes.ai            public JSON model+price API
  SN53  engy     api.engy.ai          public /v1/models + pricing table
  SN132 Kitani   api.kitani.ai        public /v1/models with $/M embedded
  SN103 Terza    terza.si             public model catalog with live miner quotes
Inventory members without anonymous pricing (noted in output, not ranked):
  SN46  Instant  instantnetwork.ai    models public, pricing Bittensor-metered
  SN95  Actual   api.actual.inc       /v1/models requires API key
  SN2   DaniLabs api.danilabs.ai      /v1/models requires API key

Models are classified by total parameter count:
  Nano <8B | Small 8-32B | Mid 32-70B | Large 70-200B | Frontier >=200B
Size comes from (1) the curated table below (source-commented), then
(2) explicit sizes in the model name (e.g. "27B", "8x22b", "2.4T"),
else the model is unranked ("unknown size").

"Cheapest" = lowest input $/M tokens; ties broken by output $/M.
Only models marked closed (closed prefix / cloud-only flag) are excluded
from ranking; open-weight status is not assumed-closed when unknown.

Usage:
  python3 scripts/llm_price_by_level.py [--markdown OUT.md] [--json OUT.json] [--quiet]
Exit 0 unless every priced source fails (exit 2). Cron-friendly: one
provider failing degrades to a note, never a crash.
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
            endpoint="chutes.ai  model=" + m["id"],
            source="https://chutes.ai/api/models",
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
    """SN53 engy: /v1/models (list) + engy.ai/pricing HTML table ($/M, 'Engy:' column)."""
    models = json.loads(http_get("https://api.engy.ai/v1/models"))
    live_ids = {m.get("id") for m in models.get("data", [])}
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
        price_cells = [x for x in c[1:] if "Engy: $" in x]
        if len(price_cells) < 2:
            if name.lower().startswith("minimax-h3"):
                skipped.append(name + " (per-second video model, not per-token)")
            continue
        if name not in live_ids:
            skipped.append(name + " (in table, not in /v1/models)")
            continue
        out.append(dict(
            subnet="engy (SN53)", sn=53,
            model=name,
            in_price=engy_price(price_cells[0]),
            out_price=engy_price(price_cells[1]),
            cache_price=None,
            endpoint="api.engy.ai/v1  model=" + name,
            source="https://engy.ai/pricing",
        ))
    out = [o for o in out if o["in_price"] is not None]
    notes = []
    if skipped:
        notes.append("engy: skipped from per-token table: " + "; ".join(skipped) + ".")
    return out, notes


def fetch_kitani():
    """SN132 Kitani: /v1/models with suggested_*_price_per_million embedded."""
    d = json.loads(http_get("https://api.kitani.ai/v1/models"))
    out = []
    for m in d.get("data", []):
        inp = m.get("suggested_input_price_per_million")
        if inp is None:
            continue
        out.append(dict(
            subnet="Kitani (SN132)", sn=132,
            model=m["id"],
            in_price=float(inp),
            out_price=float(m["suggested_output_price_per_million"])
                      if m.get("suggested_output_price_per_million") is not None else None,
            cache_price=None,
            endpoint="api.kitani.ai/v1  model=" + m["id"],
            source="https://api.kitani.ai/v1/models",
        ))
    return out, []


def fetch_terza():
    """SN103 Terza: /api/public/model-catalog, live per-miner quotes in $/M tokens.
    Chat models only (category 'text' + feature 'chat'); cheapest group per model."""
    d = json.loads(http_get("https://terza.si/api/public/model-catalog"))
    models = d if isinstance(d, list) else d.get("models", d.get("data", []))
    out = []
    n_non_chat, n_unpriced = 0, 0
    for m in models:
        name = m.get("displayName") or m.get("id")
        best = None
        cats, feats = set(), set()
        for g in m.get("groups", []):
            cap = g.get("capabilities", {})
            od = cap.get("offer_details") or {}
            cats |= set(od.get("categories") or [])
            feats |= set(od.get("features") or [])
            if g.get("pricingUnit") != "per_million_tokens":
                continue
            ip, op = g.get("inputPricePerM"), g.get("outputPricePerM")
            if ip is None:
                continue
            if best is None or ip < best[0]:
                best = (ip, op, g.get("tier"), g.get("label"), (g.get("miner") or {}).get("uid"))
        if not ("text" in cats and "chat" in feats):
            n_non_chat += 1
            continue
        if best is None:
            n_unpriced += 1
            continue
        ip, op, tier, label, uid = best
        out.append(dict(
            subnet="Terza (SN103)", sn=103,
            model=name,
            in_price=float(ip), out_price=float(op) if op is not None else None,
            cache_price=None,
            endpoint="terza.si  model=" + name + (f"  [{label or tier} @miner{uid}]" if uid else ""),
            source="https://terza.si/api/public/model-catalog",
        ))
    notes = []
    if n_non_chat:
        notes.append(f"Terza: {n_non_chat} non-chat models (image/video/TTS/music) excluded.")
    if n_unpriced:
        notes.append(f"Terza: {n_unpriced} chat models currently unpriced.")
    return out, notes

# ------------------------------------------------------- size classification

# (normalized-prefix, total_B, active_B, open_weight, note)
# Checked longest-first; sources: provider/HF model cards, Dec 2026.
SIZE_TABLE = [
    ("deepseek-v4.1-flash", 552, 16, True, "HF DeepSeek-V4.1-Flash: 552B MoE, 8-16B active"),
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
    ("minimax-h3",          33.1, None, True, "HF MiniMax-H3: 33.1B, omni/video model (not chat)"),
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
    "gpt-4", "gpt-5", "gpt-6",  # gpt-oss handled by SIZE_TABLE first
)

LEVELS = [("Nano", 0, 8), ("Small", 8, 32), ("Mid", 32, 70), ("Large", 70, 200), ("Frontier", 200, float("inf"))]


def normalize(name):
    n = name.split("/")[-1].lower()
    for tag in ("-uncensored-tee", "-uncensored", "-abliterated", "-heretic", "-tee", "-fp8", "-nvfp4", "-int4", "-it"):
        n = n.replace(tag, "")
    return n.strip(" -.")


def level_of(total_b):
    if total_b is None:
        return "unknown"
    for name, lo, hi in LEVELS:
        if lo <= total_b < hi:
            return name
    return "unknown"


def classify(name):
    """-> (total_B, active_B, open: bool|None, note). open=False only when closed."""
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

# ---------------------------------------------------------------- main

def run(quiet=False):
    log = (lambda *a: None) if quiet else (lambda *a: print(*a, file=sys.stderr))
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sources, models, notes = {}, [], []

    for label, fn in [
        ("SN64 Chutes", fetch_chutes),
        ("SN53 engy", fetch_engy),
        ("SN132 Kitani", fetch_kitani),
        ("SN103 Terza", fetch_terza),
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
        tot, act, openw, note = classify(r["model"])
        r.update(total_b=tot, active_b=act, open=openw, size_note=note, level=level_of(tot))

    # open=False (explicitly closed/cloud-only) is the only exclusion;
    # open=None (open-weight status not established) still gets ranked by name size.
    ranked = [r for r in models if r["open"] is not False and r["total_b"] is not None and r["in_price"] is not None]
    closed = [r for r in models if r["open"] is False]
    unknown = [r for r in models if r["open"] is not False and r["total_b"] is None]

    def best_for(level):
        rows = [r for r in ranked if r["level"] == level]
        if not rows:
            return None
        return min(rows, key=lambda r: (r["in_price"], r["out_price"] or 0))

    lines = []
    lines.append("# Cheapest open-weight LLM by size level (Bittensor subnets)")
    lines.append("")
    lines.append(f"Generated {ts}. Cheapest = lowest input $/M tokens (ties: output). "
                 "Levels by total params: Nano <8B, Small 8-32B, Mid 32-70B, Large 70-200B, Frontier >=200B.")
    lines.append("")
    lines.append("| Level | Model | Subnet | $/M in | $/M out | Cache $/M | Params | Active | Endpoint |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for lv, _, _ in LEVELS:
        b = best_for(lv)
        if not b:
            lines.append(f"| {lv} | - | - | - | - | - | - | - | - |")
        else:
            lines.append("| {lv} | **{m}** | {s} | ${i:.3f} | {o} | {c} | {p} | {a} | {e} |".format(
                lv=lv, m=b["model"], s=b["subnet"], i=b["in_price"],
                o=("${:.3f}".format(b["out_price"]) if b["out_price"] is not None else "-"),
                c=("{:.3f}".format(b["cache_price"]) if b["cache_price"] is not None else "-"),
                p="{:g}B".format(b["total_b"]),
                a=("{:g}B".format(b["active_b"]) if b["active_b"] is not None else "-"),
                e=b["endpoint"]))
    lines.append("")
    lines.append("## Notes")
    for n in notes:
        lines.append(f"- {n}")
    closed_names = sorted({r["model"] for r in closed})
    if closed:
        shown = ", ".join(closed_names[:8])
        more = "..." if len(closed_names) > 8 else ""
        lines.append(f"- Closed models excluded from ranking: {len(closed)} ({shown}{more}).")
    if unknown:
        lines.append("- Open-weight, size not established (unranked): " +
                     ", ".join(sorted(f"{r['model']} @ {r['subnet']}" for r in unknown)) + ".")
    lines.append("")
    lines.append("## Appendix: all ranked models")
    lines.append("")
    lines.append("| Level | Model | Subnet | $/M in | $/M out | Params | Size basis |")
    lines.append("|---|---|---|---|---|---|---|")
    order = {name: i for i, (name, _, _) in enumerate(LEVELS)}
    for r in sorted(ranked, key=lambda r: (order[r["level"]], r["in_price"])):
        lines.append("| {l} | {m} | {s} | ${i:.3f} | {o} | {p}B | {n} |".format(
            l=r["level"], m=r["model"], s=r["subnet"], i=r["in_price"],
            o=("${:.3f}".format(r["out_price"]) if r["out_price"] is not None else "-"),
            p="{:g}".format(r["total_b"]), n=r["size_note"]))
    lines.append("")
    lines.append("## Sources")
    for s, v in sources.items():
        if v.get("ok"):
            lines.append(f"- {s}: OK, {v['n']} priced models, fetched {v['fetched']} ({v['secs']}s)")
        else:
            lines.append(f"- {s}: FAILED - {v.get('error')}")

    return "\n".join(lines) + "\n", sources, models


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", metavar="PATH", help="write markdown to PATH")
    ap.add_argument("--json", dest="json_path", metavar="PATH", help="write raw records to PATH")
    ap.add_argument("--quiet", action="store_true", help="no progress on stderr")
    args = ap.parse_args()

    md, sources, models = run(quiet=args.quiet)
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
