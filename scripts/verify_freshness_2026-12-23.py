#!/usr/bin/env python3
"""Verify the 2026-12-23 census freshness fixes are internally consistent."""
import json
from pathlib import Path

RES = Path("/Users/agent/bittensor-subnets/research")

live = json.loads((RES / "live_names.json").read_text())
snap = json.loads((RES / "chain_truth_2026-12-23.json").read_text())

assert len(live) == 143, f"live_names has {len(live)} entries, want 143"
assert sorted(int(k) for k in live) == list(range(143)), "live_names netuid set wrong"

bad = [f"{n}: live={live[n]!r} chain={v['name']!r}"
       for n, v in snap.items() if n != "_meta" and live[n] != v["name"]]
assert not bad, "name mismatches vs chain snapshot:\n" + "\n".join(bad)

rows = [k for k in snap if k != "_meta"]
assert len(rows) == 143 and snap["_meta"]["rows"] == 143
print("OK: live_names == chain snapshot for all 143 netuids; snapshot intact.")
