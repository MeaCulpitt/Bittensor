#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Time-machine data collection pass for subnet identity history.

Sources, in priority order:
1. bittensor.ai /subnets/N/generations — authoritative per-slot incarnation registry
   (name, registration/deregistration dates + blocks, owner). JS-heavy: fetched via
   Wayback snapshot when direct fetch gives the Cloudflare interstitial.
2. Wayback CDX snapshots of taostats.io/subnets/N — observed name at each crawl date.
3. User PDFs (8 Feb + 19 Mar 2026) + live names — anchor points already in repo.

Output: research/generations_raw.json  {netuid: [ {gen, name, start, end, start_block, end_block, source} ]}
Run with OMP threads pinned; polite delays; resumable (skips netuids already present).
"""
import json, os, re, subprocess, sys, time, urllib.request, html

ROOT='/Users/agent/bittensor-subnets'
OUT=f'{ROOT}/research/generations_raw.json'
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}

def get(url, timeout=25):
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8','replace')

def strip_html(t):
    t=re.sub(r'<script.*?</script>','',t,flags=re.S)
    t=re.sub(r'<style.*?</style>','',t,flags=re.S)
    t=re.sub(r'<[^>]+>',' ',t)
    return html.unescape(re.sub(r'\s+',' ',t)).strip()

def wayback_cdx(url, limit=20):
    try:
        raw=get(f'http://web.archive.org/cdx/search/cdx?url={url}&output=json&limit={limit}&fl=timestamp,statuscode&filter=statuscode:200')
        rows=json.loads(raw)
        return [r[0] for r in rows[1:]]
    except Exception:
        return []

def wayback_fetch(ts, url):
    try:
        return get(f'http://web.archive.org/web/{ts}/{url}', timeout=30)
    except Exception:
        return ''

def parse_generations(txt, nu=None):
    """Parse bittensor.ai generations page text. Structure per entry:
       '# 4 Fugal غ Current Live subnet page Alive Oct 26, 2026 – now · 51 days so far
        blocks 9,364,303 – now Registered by 5GbydR…JqwB7m ... then 1 ownership transfer'
    """
    out=[]
    # normalize spaces but keep block structure markers
    t=txt
    pat=re.compile(
        r'#\s*(\d+)\s+(?P<name>[^#]+?)\s+(?:غ|α|β|γ|δ|ε|ζ|η|θ|ι|κ|λ|μ|ν|ξ|ο|π|ρ|σ|τ|υ|φ|χ|ψ|ω|[א-ת]|[ᚠ-ᛰ]|.)\s*'
        r'(?P<status>Current|Deregistered)?\s*(?:Live subnet page)?\s*'
        r'Alive\s*(?P<start>[A-Z][a-z]{2}\s+\d{1,2},\s*\d{4})\s*[–-]\s*(?P<end>now|[A-Z][a-z]{2}\s+\d{1,2},\s*\d{4})'
        r'(?:\s*·\s*\d+ days[^b]*)?(?:blocks?\s*(?P<b1>[\d,]+)\s*[–-]\s*(?:now|(?P<b2>[\d,]+)))?', re.I)
    for m in pat.finditer(t):
        name=m.group('name').strip()
        name=re.sub(r'\s*(Deregistered|Current)\s*$','',name).strip()
        out.append({'gen':int(m.group(1)),'name':name,
                    'start':m.group('start'),'end':m.group('end'),
                    'start_block':(m.group('b1') or '').replace(',',''),
                    'end_block':((m.group('b2') or '') if m.group('b2') else ('now' if (m.group('end') or '').lower()=='now' else '')).replace(',',''),
                    'status':(m.group('status') or '').strip()})
    if not out:  # fallback: loose pattern gen-number + Alive date range
        for m in re.finditer(r'#\s*(\d+)\s+([^\n#]{2,60}?)\s+(?:[^\w\s]|\w)+\s+Alive\s+([A-Z][a-z]{2}\s+\d{1,2},\s*\d{4})\s*[–-]\s*(now|[A-Z][a-z]{2}\s+\d{1,2},\s*\d{4})', txt):
            nm=m.group(2).strip()
            if len(nm)>1:
                out.append({'gen':int(m.group(1)),'name':nm,'start':m.group(3),'end':m.group(4),
                            'start_block':'','end_block':'','status':''})
    return out

def parse_taostats_name(txt):
    m=re.search(r'([\w.\- ττ]+)\s*\(SN\d+\)', txt[:400])
    if m: return m.group(1).strip()
    m=re.search(r'SN(\d+)\s*·?\s*([A-Za-z0-9.\- ]{2,40})', txt[:600])
    return m.group(2).strip() if m else None

def main():
    done=json.load(open(OUT)) if os.path.exists(OUT) else {}
    targets=list(range(1,139))
    todo=[n for n in targets if str(n) not in done]
    print(f'{len(done)} already collected; {len(todo)} to go', flush=True)

    for i,nu in enumerate(todo):
        rec={'generations':[], 'wayback_names':[]}
        # 1. direct bittensor.ai generations
        try:
            txt=strip_html(get(f'https://bittensor.ai/subnets/{nu}/generations'))
            if 'Just a moment' not in txt[:80]:
                rec['generations']=parse_generations(txt)
                rec['source_direct']=True
            else:
                rec['source_direct']=False
        except Exception as e:
            rec['source_direct']=f'error:{e}'
        time.sleep(0.8)
        # 2. wayback for bittensor.ai if direct failed
        if not rec.get('generations'):
            ts_list=wayback_cdx(f'bittensor.ai/subnets/{nu}/generations', limit=6)
            for ts in ts_list[-3:]:
                page=strip_html(wayback_fetch(ts, f'https://bittensor.ai/subnets/{nu}/generations'))
                gens=parse_generations(page)
                if gens:
                    rec['generations']=[dict(g, **{'via_wayback':ts}) for g in gens]
                    break
                time.sleep(0.7)
        # 3. wayback taostats name observations (max 6 crawls, spread out)
        ts_list=wayback_cdx(f'taostats.io/subnets/{nu}', limit=30)
        picks = ts_list[::max(1,len(ts_list)//5)][:5] if ts_list else []
        for ts in picks:
            page=strip_html(wayback_fetch(ts, f'https://taostats.io/subnets/{nu}'))
            nm=parse_taostats_name(page)
            if nm:
                rec['wayback_names'].append({'ts':ts,'name':nm})
            time.sleep(0.7)
        done[str(nu)]=rec
        json.dump(done, open(OUT,'w'), indent=1)
        ng=len(rec['generations']); nw=len(rec['wayback_names'])
        print(f'[{i+1}/{len(todo)}] SN{nu}: gens={ng} wb_obs={nw}{" | "+str([g["name"] for g in rec["generations"]]) if ng else ""}', flush=True)
        time.sleep(1.2)
    print('COLLECTION COMPLETE')

if __name__=='__main__':
    main()
