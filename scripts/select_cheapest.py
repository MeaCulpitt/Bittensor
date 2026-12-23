#!/usr/bin/env python3
"""Select the cheapest appropriate model for a prompt, across funded subnets.

Per-prompt router on top of llm_price_by_level.py: pulls the same five live
catalogs (Chutes SN64, engy SN53, Kitani SN132, Terza SN103, SayGM SN28),
classifies the prompt, and picks the cheapest model that can serve it from
the subnets you have funds at (prepaid balance / API key).

Prompt classification (deterministic, no LLM in the loop):
  function  --video-in / video cues        -> video-language
           --image-in / image cues         -> vision-language
           otherwise                       -> language
  output    --out image|video|audio|music  -> image-gen | video-gen | tts | music
           ("generate an image/video/..." in the prompt -> same mapping)
  level     --level nano|small|mid|large|frontier (any level when omitted)

Funds:
  --funded chutes,engy,kitani,terza,saygm  (or SN64,..., or `all`). Current user
  default is CHUTES ONLY (funded subnets as of 2026-12-23) — update the
  DEFAULT_FUNDED set below or pass --funded explicitly. When no funded subnet
  can serve the prompt, the cheapest overall candidate is printed for
  comparison and the exit code is 3.

Usage:
  python3 scripts/select_cheapest.py "Summarize this paper" --funded chutes,kitani
  python3 scripts/select_cheapest.py "What's in this photo?" --image-in --json sel.json
  python3 scripts/select_cheapest.py --prompt-file p.txt --out image
Exit 0 with a selection; 2 if every source fails; 3 if nothing funded matches.
"""
import argparse
import json
import re
import sys

import llm_price_by_level as lpl

PROVIDERS = {"chutes": 64, "engy": 53, "kitani": 132, "terza": 103, "saygm": 28}
SN_NAME = {64: "Chutes (SN64)", 53: "engy (SN53)", 132: "Kitani (SN132)",
           103: "Terza (SN103)", 28: "SayGM (SN28)"}

# User's funded subnets (prepaid balance / API key) — 2026-12-23: Chutes only.
# Update here as funding changes, or override per call with --funded.
DEFAULT_FUNDED = {PROVIDERS["chutes"]}

OUT_FN = {"image": "image-gen", "video": "video-gen", "audio": "tts", "music": "music"}


def parse_funded(s):
    out = set()
    for tok in (s or "").replace(" ", "").lower().split(","):
        if not tok:
            continue
        if tok in PROVIDERS:
            out.add(PROVIDERS[tok])
            continue
        m = re.fullmatch(r"(?:sn)?(\d+)", tok)
        if m:
            out.add(int(m.group(1)))
            continue
        raise ValueError(f"unknown funded provider: {tok!r} (valid: {', '.join(sorted(PROVIDERS))} or SN<n>)")
    return out


def classify(args, prompt):
    p = prompt or ""
    out_fn = None
    if args.out:
        out_fn = OUT_FN[args.out]
    else:
        m = re.search(r"\b(?:generate|create|make|render|draw)\s+(?:an?\s+|the\s+)?(image|picture|photo|video|audio|song|voiceover|voice)\b",
                      p, re.I)
        if m:
            w = m.group(1).lower()
            out_fn = {"image": "image-gen", "picture": "image-gen", "photo": "image-gen",
                      "video": "video-gen", "audio": "tts", "song": "music",
                      "voiceover": "tts", "voice": "tts"}.get(w)
    fn = "language"
    if out_fn is None:
        if args.video_in or re.search(r"\b(video (clip|file|footage)|screen recording)\b", p, re.I):
            fn = "video-language"
        elif args.image_in or re.search(
                r"\b(this (image|picture|photo|screenshot|chart|diagram)|attached (image|picture|photo)|"
                r"(image|picture|photo|screenshot) (attached|below|here)|look at this)\b", p, re.I):
            fn = "vision-language"
    return fn, out_fn


def fmt_price(r):
    suf = {"tok": "$/Mtok", "video_second": "$/s", "image": "$/image"}.get(r.get("price_unit", "tok"), "$")
    ip = "${:.3f}".format(r["in_price"]) if r.get("in_price") is not None else "-"
    op = ("${:.3f}".format(r["out_price"]) if r.get("out_price") is not None else "-")
    return ip, op, suf


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", nargs="?", help="prompt text ('-' = stdin), or use --prompt-file")
    ap.add_argument("--prompt-file", metavar="PATH", help="read prompt from PATH")
    ap.add_argument("--image-in", action="store_true", help="the prompt carries an image")
    ap.add_argument("--video-in", action="store_true", help="the prompt carries video")
    ap.add_argument("--out", choices=["image", "video", "audio", "music"],
                    help="the prompt asks for this output (overrides language functions)")
    ap.add_argument("--level", choices=["nano", "small", "mid", "large", "frontier"],
                    help="required size level (any level when omitted)")
    ap.add_argument("--funded", metavar="LIST",
                    help="funded subnets: chutes,engy,kitani,terza,saygm (or SN64,..., or all); "
                         "default: " + ",".join(k for k, v in sorted(PROVIDERS.items(), key=lambda kv: kv[1])
                                                if v in DEFAULT_FUNDED))
    ap.add_argument("--json", dest="json_path", metavar="PATH", help="write selection + runners to PATH")
    args = ap.parse_args()

    prompt = args.prompt
    if args.prompt_file:
        with open(args.prompt_file) as f:
            prompt = f.read().strip()
    elif prompt == "-":
        prompt = sys.stdin.read().strip()
    prompt = (prompt or "").strip()

    fn, out_fn = classify(args, prompt)
    if args.funded is None:
        funded = set(DEFAULT_FUNDED)
    elif args.funded.strip().lower() == "all":
        funded = None
    else:
        try:
            funded = parse_funded(args.funded)
        except ValueError as e:
            ap.error(str(e))

    _, sources, models = lpl.run(quiet=True)
    if not any(v.get("ok") for v in sources.values()):
        print("all sources failed", file=sys.stderr)
        sys.exit(2)

    if out_fn:
        pool = [r for r in models if r["function"] == out_fn and r["open"] is not False
                and r["flags"]["available"] and r["in_price"] is not None]
    else:
        pool = [r for r in models if r["function"] == fn and r.get("price_unit", "tok") == "tok"
                and r["open"] is not False and r["flags"]["available"] and r["in_price"] is not None]
        if args.level:
            pool = [r for r in pool if r["level"] == args.level.title()]

    key = lambda r: (r["in_price"], r["out_price"] or 0)  # noqa: E731
    pool_funded = [r for r in pool if funded is None or r["sn"] in funded]
    pick = min(pool_funded, key=key) if pool_funded else None
    fallback = min(pool, key=key) if (pool and pick is None) else None
    runners = sorted(pool_funded if pool_funded else pool, key=key)[1:4]

    funded_str = ", ".join(sorted(SN_NAME[s] for s in funded)) if funded else "all subnets (--funded all)"
    ip, op, suf = fmt_price(pick) if pick else fmt_price(fallback)

    lines = []
    if pick:
        lines.append(f"SELECTED: {pick['model']}  —  {pick['subnet']}")
        lines.append(f"  serves: {out_fn or fn}" + (f" at level {args.level}" if args.level else ""))
        lines.append(f"  price:  {ip} in / {op} out  ({suf})"
                     + (f" / cache ${pick['cache_price']:.3f}" if pick.get("cache_price") is not None else ""))
        lines.append(f"  endpoint: {pick['endpoint']}")
        lines.append(f"  funded scope: {funded_str}")
        for r in runners:
            rip, rop, _ = fmt_price(r)
            lines.append(f"  runner-up: {r['model']} ({r['subnet']}) {rip}/{rop}")
    elif fallback:
        lines.append(f"NO FUNDED MATCH for {out_fn or fn}"
                     + (f" at level {args.level}" if args.level else ""))
        lines.append(f"  funded scope: {funded_str}")
        fi, fo, fs = fmt_price(fallback)
        lines.append(f"  cheapest overall: {fallback['model']} ({fallback['subnet']}) {fi}/{fo} ({fs})"
                     " — fund there to use it")
    else:
        lines.append(f"NO MODEL at all for {out_fn or fn} in any live catalog")

    print("\n".join(lines))

    if args.json_path:
        with open(args.json_path, "w") as f:
            json.dump({
                "prompt": prompt,
                "serves": out_fn or fn,
                "level": args.level,
                "funded": sorted(funded) if funded else None,
                "selected": {k: pick[k] for k in ("model", "subnet", "sn", "function", "level",
                                                   "in_price", "out_price", "cache_price",
                                                   "price_unit", "endpoint", "flags")} if pick else None,
                "fallback_overall": fallback["model"] if fallback else None,
                "runners": [r["model"] + " @ " + r["subnet"] for r in runners],
                "sources": sources,
            }, f, indent=1)
        print(f"wrote {args.json_path}", file=sys.stderr)

    sys.exit(0 if pick else 3)


if __name__ == "__main__":
    main()
