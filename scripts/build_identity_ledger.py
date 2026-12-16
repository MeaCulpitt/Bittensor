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
    """A change row is noise only if BOTH endpoints are useless or identical.
    Rows shaped None->RealName (or RealName->None) carry a real boundary endpoint:
    the named side is a genuine observation; keep it for chain-building."""
    no, nn = norm(old), norm(new)
    if no and no == nn: return True   # case/format flip
    if not old and not new: return True
    if not old:  # None -> X : keep unless X is placeholder
        return bool(PLACEHOLDER.match(new or ''))
    if not new:  # X -> None : keep unless X is placeholder
        return bool(PLACEHOLDER.match(old or ''))
    if PLACEHOLDER.match(old) and PLACEHOLDER.match(new): return True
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
        f=(old or '').strip(); t=(new or '').strip()
        wayback.setdefault(str(nu), []).append({'when': date, 'from': f, 'to': t})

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
    seen_firsts = set()          # dedupe repeated None->X observations of the same name
    for w in wayback.get(nu, []):
        key = (norm(w['from']), norm(w['to']), w['when'])
        if key in seen_pairs: continue
        seen_pairs.add(key)
        dup_chain = any(norm(e.get('name','')) == norm(w['to']) and e['tier']=='CHAIN' for e in evs)
        if not w['from']:
            # first-observation row (None -> X): dates the appearance of X.
            nk=norm(w['to'])
            if nk in seen_firsts: continue                 # same name re-observed later
            if any(norm(e.get('name','')) == nk and e['tier']=='CHAIN' for e in evs):
                continue                                   # chain node already anchors it
            evs.append({'tier':'WAYBACK','kind':'first-seen','when':w['when'],
                        'from':'(first observed)','to':w['to']})
            seen_firsts.add(nk)
            continue
        # rename rows: keep unless to-name duplicates an already-recorded event
        nk_to=norm(w['to']); nk_from=norm(w['from'])
        if nk_to in seen_firsts and not any(norm(x.get('to',''))==nk_from for x in wayback.get(nu,[]) if x is not w):
            # we've already recorded this name appearing; skip duplicate observation
            continue
        other_wayback_into_from = any(norm(x.get('to','')) == nk_from
                                      for x in wayback.get(nu,[]) if x is not w)
        if dup_chain and not other_wayback_into_from:
            continue
        evs.append({'tier':'WAYBACK','kind':'rename','when':w['when'],
                    'from':w['from'],'to':w['to']})
        seen_firsts.add(nk_to)
    if evs:
        ledger[nu] = {'events': evs}

json.dump(ledger, open(f'{ROOT}/research/identity_ledger.json','w'), indent=1)
n_multi = sum(1 for v in ledger.values() if len(v['events'])>0)
n_rich = sum(1 for v in ledger.values() if len(v['events'])>1)
print(f'ledger written: {len(ledger)} subnets ({n_rich} with >1 event)')
