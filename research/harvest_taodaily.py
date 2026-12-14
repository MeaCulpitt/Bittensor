"""KT-Subnets: harvest taodaily.io subnet-profile pages for all 139 live netuids.
Fields per netuid: name, alpha price USD/TAO, mcap, 24h change, net flow, volume, buy/sell pressure,
burn rate, earning miners, validators, root proportion, sentiment. Saves incremental JSONL."""
import json, time, re

OUT = '/Users/agent/bittensor-subnets/research/taodaily_profiles.jsonl'
names = json.load(open('/Users/agent/bittensor-subnets/research/live_names.json'))
done = set()
try:
    for line in open(OUT):
        try:
            done.add(json.loads(line)['netuid'])
        except Exception:
            pass
except FileNotFoundError:
    pass
print('resuming: %d already harvested' % len(done), flush=True)

todo = [int(k) for k in names if int(k) not in done]
for n, nu in enumerate(todo):
    goto_url(f'https://taodaily.io/subnet-profile/?sn={nu}')
    wait_for_load()
    time.sleep(6)
    try:
        expr = '''
(() => {
  const t = document.body.innerText;
  const g = (label) => { const i = t.indexOf(label); if (i < 0) return null; return t.slice(i, i+70).split('\\n')[1] || null; };
  const nm = (t.match(/SUBNET PROFILE\\n([\\s\\S]{0,60}?)\\nSN%d/) || [])[1] || null;
  return JSON.stringify({
    name_page: nm,
    alpha_usd: g('ALPHA PRICE'), alpha_tao: (t.match(/([0-9.]+) τ[\\s\\S]{0,10}?vs 24h/) || [])[1] || null,
    mcap: g('MARKET CAP'), chg24: (t.match(/24H CHANGE\\n([^\\n]+)/) || [])[1] || null,
    flow: g('NET FLOW · 24H'), vol: g('VOLUME · 24H'),
    burn: g('BURN RATE'), miners: g('EARNING MINERS'), valis: (t.match(/VALIDATORS\\n(\\d+)/) || [])[1],
    root_prop: g('ROOT PROPORTION'), sentiment: g('SENTIMENT'), liq_rank: g('LIQUIDITY & POSITION')
  });
})()
''' % nu
        d = json.loads(js(expr))
    except Exception as e:
        d = {'error': str(e)[:80]}
    rec = {'netuid': nu, 'name': names[str(nu)] if str(nu) in names else None, **d}
    with open(OUT, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(nu, json.dumps({k: v for k, v in rec.items() if k not in ('netuid','name')})[:160], flush=True)
