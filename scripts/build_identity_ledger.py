#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Merge all three identity-history sources into one cleaned ledger per netuid.

Inputs:
- research/subnet_name_history/name_changes.json  (wayback windows: {date, changes:[{netuid,old,new}]})
- research/generations_raw.json                    (bittensor.ai chain-tier generations per slot)
- research/identity_history_snapshots.json         (user PDFs; demoted to corroboration)

Output: research/identity_ledger.json
{ netuid: { 'events': [ {when, name, tier, kind, start, end, blocks?, note?} ] } }

Tiers:
  CHAIN    — bittensor.ai generation boundary (exact dates + blocks)
  WAYBACK  — name observed changing between two archive crawls (window-bounded)
Cleanup rules:
- drop case-only flips, whitespace-only diffs
- drop placeholder names: Unknown/Pending/Reserved/deprecated/for sale/(unset/new)/Loading/parked etc.
- collapse consecutive duplicates after normalization
"""
import json, re, unicodedata

ROOT = '/Users/agent/bittensor-subnets'
PLACEHOLDER = re.compile(
    r'^(unknown|pending|reserved|deprecated|for sale.*|unset/new|loading|parked.*|wait.*|'
    r'no name on record|available|beqar|pending\.\.\.|____________|awaiting.*)$', re.I)
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'

def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).strip().lower()
    return re.sub(r'[^a-z0-9]', '', s)

def is_noise_change(old, new):
    if not old or not new: return True
    if PLACEHOLDER.match(old) or PLACEHOLDER.match(new): return True
    if norm(old) == norm(new): return True   # case/format flip
    return False

# ---------- load wayback events ----------
wb = json.load(open(f'{ROOT}/research/subnet_name_history/name_changes.json'))
wayback = {}   # netuid -> [{when, from, to}]
for e in wb['events']:
    date = e.get('date', '')
    for c in e.get('changes') or []:
        nu = c['netuid']
        old, new = c.get('old'), c.get('new')
        if is_noise_change(old, new):
            continue
        wayback.setdefault(str(nu), []).append({'when': date, 'from': old.strip(), 'to': new.strip()})

# ---------- load bittensor.ai generations ----------
gens = json.load(open(f'{ROOT}/research/generations_raw.json'))

def month_day(iso_or_us):
    """'2026-03-20' or 'Mar 20, 2026' -> 'Mar 20' (keep year if available)."""
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})$', iso_or_us or '')
    if m:
        y, mo, dd = m.groups()
        mi = int(mo)-1
        mon = MONTHS.split()[mi] if 0 <= mi < 12 else mo
        return f'{mon} {int(dd)}, {y}'
    return iso_or_us or ''

ledger = {}
all_nu = set(list(wayback.keys()) + list(gens.keys()))
for nu in sorted(all_nu, key=lambda x: int(x)):
    evs = []
    g = gens.get(nu, {})
    # CHAIN-tier generation boundaries
    for gen in sorted(g.get('generations', []), key=lambda x: x['gen']):
        start = month_day(gen.get('start',''))
        end = month_day(gen.get('end','')) if str(gen.get('end','')).lower() != 'now' else 'now'
        nm = gen['name'].strip()
        if norm(nm) in ('nonameonrecord','noname'): continue
        evs.append({
            'tier': 'CHAIN', 'kind': 'slot-generation', 'gen': int(gen['gen']),
            'name': nm, 'start': start, 'end': end,
            'start_block': gen.get('start_block',''), 'end_block': gen.get('end_block',''),
            'status': gen.get('status','')
        })
    # WAYBACK-tier renames within/between generations
    seen_pairs = set()
    for w in wayback.get(nu, []):
        key = (norm(w['from']), norm(w['to']), w['when'])
        if key in seen_pairs: continue
        seen_pairs.add(key)
        # skip if this rename is already implied by a CHAIN boundary with same names
        # EXCEPTION: keep the rename INTO the current generation's name when the wayback
        # chain shows interim names (it dates the rename-to-current within a window).
        dup_chain = any(norm(e.get('name','')) == norm(w['to']) and e['tier']=='CHAIN' for e in evs)
        # keep rename-into-current-name only if some other wayback row points INTO this from-name
        other_wayback_into_from = any(norm(x.get('to','')) == norm(w['from'])
                                      for x in wayback.get(nu,[]) if x is not w)
        if dup_chain and not other_wayback_into_from:
            continue
        evs.append({'tier':'WAYBACK','kind':'rename','when':w['when'],
                    'from':w['from'],'to':w['to']})
    if evs:
        ledger[nu] = {'events': evs}

json.dump(ledger, open(f'{ROOT}/research/identity_ledger.json','w'), indent=1)
n_multi = sum(1 for v in ledger.values() if len(v['events'])>0)
n_rich = sum(1 for v in ledger.values() if len(v['events'])>1)
print(f'ledger written: {len(ledger)} subnets ({n_rich} with >1 event)')
