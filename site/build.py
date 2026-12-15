#!/usr/bin/env python3
"""Build the static investor site from the census data layer.

Reads:
  research/live_token_flow_2026-12-14.json  (chain snapshot, 139 rows)
  research/live_descs.json                  (owner-provided one-liners)
  research/categories.json                  (category tags + comparison groups)

Writes site/dist/*.html  (self-contained, no backend, no remote assets)

Surfaces (per claude-design): subnets/groups are Compare/Explore (dense tables),
how-it-works is Learn (one idea per section), index is a compact stats header.
"""
import json, html, os, re
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH = os.path.join(ROOT, "research")
DIST = os.path.join(ROOT, "site", "dist")

flow = json.load(open(os.path.join(RESEARCH, "live_token_flow_2026-12-14.json")))
descs = json.load(open(os.path.join(RESEARCH, "live_descs.json")))
cats = json.load(open(os.path.join(RESEARCH, "categories.json")))

ROWS = {r["netuid"]: r for r in flow["rows"]}
SNAPSHOT = flow["snapshot_utc"]
BLOCK = flow["block"]
TAO_USD = Decimal(str(flow["tao_usd_reference"]))
GROUPS = cats["comparison_groups"]
ASSIGN = {a["netuid"]: a for a in cats["assignments"]}
CATS = {c["name"]: c for c in cats["categories"]} if isinstance(cats["categories"], list) else cats["categories"]

# third-party momentum/risk overlay (taomarketcap harvest; chain data still controls)
TMC_PATH = os.path.join(RESEARCH, "taomarketcap_table_2026-12-15.json")
TMC, TMC_AT = {}, ""
if os.path.exists(TMC_PATH):
    _tmc = json.load(open(TMC_PATH))
    TMC = {r["subnet"]: r for r in _tmc["table"]}
    TMC_AT = _tmc.get("harvested_utc", "2026-12-15")[:16].replace("T", " ")

def d(x):
    try: return Decimal(str(x))
    except Exception: return Decimal(0)

def fmt_num(x, dec=2):
    v = d(x)
    if v == 0: return "0"
    if abs(v) >= 1000: return f"{v:,.0f}"
    if abs(v) >= 1: return f"{v:,.{dec}f}"
    return f"{v:.6f}".rstrip("0").rstrip(".")

def fmt_price(x):
    v = d(x)
    if v >= 1: return f"{v:,.4f}"
    s = f"{v:.10f}".rstrip("0")
    if "." in s and len(s.split(".")[1]) > 6: s = f"{v:.6f}".rstrip("0")
    return s

def fmt_usd(x):
    v = d(x)
    if v >= Decimal("1e9"): return f"${v/Decimal('1e9'):.2f}B"
    if v >= Decimal("1e6"): return f"${v/Decimal('1e6'):.1f}M"
    if v >= Decimal("1e3"): return f"${v/Decimal('1e3'):.0f}K"
    return f"${v:,.0f}"

def esc(x): return html.escape(str(x)) if x is not None else ""

TOTAL_TAO_DAY = sum(d(r["emission_tao_per_day"]) for r in ROWS.values())

DATA_NOTE = (f"Prices and flows: chain snapshot {SNAPSHOT[:19]}Z, block {BLOCK:,} "
             f"(Taostats payload). USD figures estimated at TAO = ${TAO_USD}. "
             "One-line descriptions are owner-provided claims, not verified fact."
             + (f" Δ24h and dereg-risk badges: taomarketcap (third-party) harvest {TMC_AT} UTC — chain data controls." if TMC else ""))

# ---------------------------------------------------------------- shared chrome
CSS = """
:root{
  --bg:#0b0e13; --surface:#12161d; --surface2:#171c25; --border:#232a35;
  --ink:#e6e9ee; --muted:#8b94a3; --accent:#e8b339; --accent-dim:#8a6a1f;
  --good:#5fbf7f; --bad:#d9705f; --mono:ui-monospace,"SF Mono","Cascadia Mono",Menlo,Consolas,monospace;
  --sans:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
}
*{box-sizing:border-box}
html{color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);
     font-size:15px;line-height:1.55}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
header.site{border-bottom:1px solid var(--border);padding:14px 24px;display:flex;
     align-items:baseline;gap:22px;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);z-index:5}
header.site .brand{font-weight:700;letter-spacing:.02em;font-size:16px;color:var(--ink)}
header.site .brand span{color:var(--accent)}
nav a{color:var(--muted);margin-right:16px;font-size:14px}
nav a:hover,nav a[aria-current]{color:var(--ink);text-decoration:none}
.badge{margin-left:auto;font-family:var(--mono);font-size:11px;color:var(--muted);
     border:1px solid var(--border);border-radius:4px;padding:3px 8px}
main{max-width:1180px;margin:0 auto;padding:28px 24px 64px}
h1{font-size:26px;letter-spacing:-.01em;margin:0 0 6px}
h2{font-size:19px;margin:38px 0 10px;letter-spacing:-.01em}
h2 .no{color:var(--accent);font-family:var(--mono);font-size:14px;margin-right:8px}
h3{font-size:15px;margin:22px 0 6px}
p{margin:8px 0;max-width:74ch}
.lede{color:var(--muted);max-width:74ch}
footer.site{border-top:1px solid var(--border);color:var(--muted);font-size:12px;
     padding:18px 24px;max-width:1180px;margin:0 auto}
.statstrip{display:flex;gap:0;border:1px solid var(--border);border-radius:6px;
     overflow:hidden;margin:20px 0;flex-wrap:wrap}
.statstrip .cell{padding:12px 18px;border-right:1px solid var(--border);flex:1;min-width:150px}
.statstrip .cell:last-child{border-right:none}
.statstrip .k{font-family:var(--mono);font-size:20px;color:var(--ink)}
.statstrip .l{font-size:12px;color:var(--muted);margin-top:2px}
table{border-collapse:collapse;width:100%;font-size:13px}
th{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);
   text-align:right;padding:8px 10px;border-bottom:1px solid var(--border);white-space:nowrap}
th:first-child,td:first-child{text-align:left}
th.l,td.l{text-align:left}
th.sortable{cursor:pointer;user-select:none}
th.sortable:hover{color:var(--ink)}
th .arrow{color:var(--accent)}
td{padding:7px 10px;border-bottom:1px solid var(--border);text-align:right;
   font-family:var(--mono);font-size:12.5px;white-space:nowrap}
td.l{font-family:var(--sans);font-size:13px}
td .sym{color:var(--muted);margin-left:4px}
td .desc{color:var(--muted);max-width:340px;overflow:hidden;text-overflow:ellipsis;
   display:block;font-family:var(--sans);font-size:12px}
tr:hover td{background:var(--surface)}
.tag{display:inline-block;font-family:var(--mono);font-size:10.5px;color:var(--muted);
   border:1px solid var(--border);border-radius:3px;padding:1px 6px;white-space:nowrap}
.tag.root{color:var(--accent);border-color:var(--accent-dim)}
.tag.risk{color:var(--bad);border-color:var(--bad);cursor:help}
td.up{color:var(--good)}
td.down{color:var(--bad)}
.controls{display:flex;gap:12px;align-items:center;margin:16px 0;flex-wrap:wrap}
.controls input,.controls select{background:var(--surface);color:var(--ink);
   border:1px solid var(--border);border-radius:5px;padding:7px 10px;font-size:13px;
   font-family:var(--sans)}
.controls input{width:240px}
.controls .count{color:var(--muted);font-size:12px;font-family:var(--mono);margin-left:auto}
.groupcard{border:1px solid var(--border);border-radius:8px;background:var(--surface);
   margin:18px 0;overflow:hidden}
.groupcard .ghead{padding:14px 18px;border-bottom:1px solid var(--border)}
.groupcard .gname{font-weight:700;font-size:16px}
.groupcard .gnote{color:var(--muted);font-size:13px;margin-top:6px;max-width:88ch}
.groupcard table{margin:0}
.groupcard td,.groupcard th{padding-left:18px;padding-right:18px}
.flow{list-style:none;counter-reset:f;padding:0;margin:14px 0;max-width:74ch}
.flow li{counter-increment:f;position:relative;padding:10px 0 10px 44px;
   border-bottom:1px dashed var(--border)}
.flow li::before{content:counter(f);position:absolute;left:0;top:10px;width:26px;height:26px;
   border:1px solid var(--accent-dim);border-radius:50%;color:var(--accent);
   font-family:var(--mono);font-size:13px;display:flex;align-items:center;justify-content:center}
.flow b{color:var(--ink)}
.callout{border:1px solid var(--accent-dim);border-left:3px solid var(--accent);
   border-radius:6px;padding:12px 16px;margin:16px 0;background:var(--surface);max-width:74ch}
.callout .t{font-family:var(--mono);font-size:11px;text-transform:uppercase;
   letter-spacing:.08em;color:var(--accent);margin-bottom:4px}
dl.gloss{columns:2;column-gap:36px;margin:12px 0}
dl.gloss dt{font-weight:700;margin-top:10px;font-size:13.5px}
dl.gloss dd{margin:2px 0 0;color:var(--muted);font-size:13px;break-inside:avoid}
@media (max-width:760px){dl.gloss{columns:1}.controls input{width:100%}
  td .desc{max-width:160px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""

def chrome(title, active, body, extra=""):
    nav = [("index.html","Home"),("how-it-works.html","How it works"),
           ("subnets.html","Subnets"),("groups.html","Comparison groups")]
    navhtml = "".join(
        f'<a href="{h}"{" aria-current=page" if h==active else ""}>{t}</a>' for h,t in nav)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head>
<body>
<header class="site">
  <div class="brand">Bittensor <span>Subnet Census</span></div>
  <nav>{navhtml}</nav>
  <div class="badge">chain snapshot {SNAPSHOT[:10]} · block {BLOCK:,}</div>
</header>
<main>{body}</main>
<footer class="site">{esc(DATA_NOTE)} · Built from the verified census — see repo for sources and confidence levels.
Official resources: <a href="https://www.bittensor.com/docs">docs</a> ·
<a href="https://www.bittensor.com/whitepaper">whitepaper</a> ·
<a href="https://www.bittensor.com/about">The Bittensor Paradigm</a> ·
<a href="https://www.bittensor.com/explore">endorsed explorers</a>.{extra}</footer>
</body></html>"""

# ---------------------------------------------------------------- index
def build_index():
    n = len(ROWS)
    cells = [
        (f"{n}", "live subnets (netuid 0–138)"),
        (fmt_num(TOTAL_TAO_DAY, 1), "TAO emitted per day, network-wide"),
        (f"${TAO_USD}", "TAO/USD at snapshot"),
        (fmt_usd(sum(d(r['market_cap_usd_est']) for r in ROWS.values())) , "combined alpha market cap (est.)"),
        (f"{len(GROUPS)}", "direct-competitor groups"),
    ]
    strip = "".join(f'<div class="cell"><div class="k">{k}</div><div class="l">{l}</div></div>' for k,l in cells)
    body = f"""
<h1>What every Bittensor subnet does, what it costs, and how they compare</h1>
<p class="lede">A census of all {n} live subnets built from chain data: one verified profile per subnet,
live prices and emission flows, and honest comparisons — only between subnets that are
obvious direct competitors.</p>
<div class="statstrip">{strip}</div>
<h2>Start here</h2>
<p><a href="how-it-works.html">How Bittensor works →</a> — the machine in plain language: who provides,
who pays, what's sold, and how the numbers on this site are produced.</p>
<p><a href="subnets.html">Subnet directory →</a> — all {n} subnets with price, market cap, volume,
emission share and TAO/day. Sortable, filterable by category.</p>
<p><a href="groups.html">Comparison groups →</a> — the {len(GROUPS)} sets of subnets that actually
compete with each other (compute networks, inference serving, trading signals, …). Everything
else is described and priced, but never ranked against strangers.</p>
<div class="callout"><div class="t">Trust model</div>
Chain data (prices, pools, emissions, neuron counts) comes from the subnet chain itself.
Product descriptions come from subnet owners and are labeled as claims. Nothing on this
site launders a guess into a fact — confidence levels live in the repo's profiles.</div>
"""
    open(os.path.join(DIST,"index.html"),"w").write(chrome("Bittensor Subnet Census","index.html",body))

# ---------------------------------------------------------------- subnets table
JS_TABLE = """
(function(){
 const tbl=document.getElementById('dir'); if(!tbl) return;
 const q=document.getElementById('q'), cat=document.getElementById('cat'),
       cnt=document.getElementById('count');
 let sortKey=null, sortDir=1;
 function rows(){return Array.from(tbl.tBodies[0].rows);}
 function apply(){
   const term=(q.value||'').toLowerCase(), c=cat.value;
   let shown=0;
   rows().forEach(r=>{
     const okC = !c || r.dataset.cat===c;
     const okQ = !term || r.dataset.search.includes(term);
     r.style.display = okC&&okQ ? '' : 'none';
     if(okC&&okQ) shown++;
   });
   cnt.textContent = shown+' / '+rows().length+' subnets';
 }
 function sortBy(th){
   const key=th.dataset.k;
   sortDir = (sortKey===key)? -sortDir : 1; sortKey=key;
   const sorted=rows().slice().sort((a,b)=>{
     const av=a.cells[th.cellIndex].dataset.v, bv=b.cells[th.cellIndex].dataset.v;
     const na=parseFloat(av), nb=parseFloat(bv);
     if(!isNaN(na)&&!isNaN(nb)) return (na-nb)*sortDir;
     return String(av).localeCompare(String(bv))*sortDir;
   });
   sorted.forEach(r=>tbl.tBodies[0].appendChild(r));
   tbl.querySelectorAll('th').forEach(h=>{const a=h.querySelector('.arrow'); if(a)a.remove();});
   const s=document.createElement('span'); s.className='arrow'; s.textContent=sortDir>0?' ▲':' ▼';
   th.appendChild(s); apply();
 }
 tbl.querySelectorAll('th.sortable').forEach(th=>th.addEventListener('click',()=>sortBy(th)));
 q.addEventListener('input',apply); cat.addEventListener('change',apply); apply();
})();
"""

def build_subnets():
    catnames = sorted({a["category"] for a in cats["assignments"]})
    opts = '<option value="">All categories</option>' + "".join(
        f'<option value="{esc(c)}">{esc(c)}</option>' for c in catnames)
    head = ["#","Name","Category","Alpha price (TAO)","Δ 24h","Mkt cap (est.)","24h volume (TAO)",
            "Emission share","TAO / day","Pool (TAO)","What it does (owner claim)"]
    ths = "".join(
        f'<th class="sortable{" l" if i in (0,1,2,10) else ""}" data-k="{i}">{h}</th>'
        for i,h in enumerate(head))
    trs=[]
    for r in sorted(ROWS.values(), key=lambda r:r["netuid"]):
        n=r["netuid"]; a=ASSIGN.get(n,{})
        desc=(descs.get(str(n)) or "").strip()
        search=f'{n} {r["name"]} {desc} {a.get("category","")}'.lower()
        catcell=(f'<span class="tag root">root</span>' if a.get("category")=="root"
                 else f'<span class="tag">{esc(a.get("category") or "unclassified")}</span>')
        t=TMC.get(n,{})
        risk=(f'<span class="tag risk" title="taomarketcap deregistration-risk flag (third-party, {esc(TMC_AT)} UTC)">dereg risk</span>'
              if t.get("deregistration_risk") else "")
        chg=t.get("price_difference_day")
        if chg is None:
            chgcell='<td data-v="">—</td>'
        else:
            c=d(chg)
            cls="up" if c>0 else ("down" if c<0 else "")
            chgcell=f'<td data-v="{c}" class="{cls}">{c:+.1f}%</td>'
        trs.append(
          f'<tr data-cat="{esc(a.get("category") or "")}" data-search="{esc(search)}">'
          f'<td>{n}</td>'
          f'<td class="l"><a href="subnets.html#{n}">{esc(r["name"])}</a>'
          f'<span class="sym">{esc(r["symbol"])}</span> {risk}</td>'
          f'<td class="l">{catcell}</td>'
          f'<td data-v="{r["alpha_price_tao"]}">{fmt_price(r["alpha_price_tao"])}</td>'
          f'{chgcell}'
          f'<td data-v="{r["market_cap_usd_est"]}">{fmt_usd(r["market_cap_usd_est"])}</td>'
          f'<td data-v="{r["tao_volume_24h"]}">{fmt_num(r["tao_volume_24h"],1)}</td>'
          f'<td data-v="{r["emission_share_percent"]}">{fmt_num(Decimal(r["emission_share_percent"]),4)}%</td>'
          f'<td data-v="{r["emission_tao_per_day"]}">{fmt_num(r["emission_tao_per_day"],2)}</td>'
          f'<td data-v="{r["tao_in_pool"]}">{fmt_num(r["tao_in_pool"],0)}</td>'
          f'<td class="l"><span class="desc" title="{esc(desc)}">{esc(desc) or "—"}</span></td></tr>')
    body=f"""
<h1>Subnet directory</h1>
<p class="lede">All {len(ROWS)} live subnets from the chain snapshot. Click a column to sort;
filter by category or search names and descriptions. Alpha = the subnet's own token;
emission share = its cut of the network's ~{fmt_num(TOTAL_TAO_DAY,0)} TAO/day.
Δ24h and dereg-risk badges: taomarketcap (third-party), harvested {esc(TMC_AT)} UTC — chain data controls.</p>
<div class="controls">
  <input id="q" type="search" placeholder="Search name, description…">
  <select id="cat">{opts}</select>
  <span class="count" id="count"></span>
</div>
<div style="overflow-x:auto"><table id="dir"><thead><tr>{ths}</tr></thead>
<tbody>{''.join(trs)}</tbody></table></div>
"""
    page = chrome("Subnet directory","subnets.html",body)
    page = page.replace("</body>", f"<script>{JS_TABLE}</script></body>")
    open(os.path.join(DIST,"subnets.html"),"w").write(page)

# ---------------------------------------------------------------- groups
def build_groups():
    parts=['<h1>Comparison groups</h1>',
      '<p class="lede">Subnets are only compared with obvious direct competitors — same customer '
      'need, same structure. Categories are browsing tags; these groups are the ranking sets. '
      'A subnet outside a group is described and priced, but never ranked.</p>']
    for g in GROUPS:
        members=g["members"]
        trs=[]
        for n in members:
            r=ROWS.get(n)
            if not r: continue
            a=ASSIGN.get(n,{})
            trs.append(
              f'<tr><td>{n}</td><td class="l"><b>{esc(r["name"])}</b> '
              f'<span class="sym">{esc(r["symbol"])}</span></td>'
              f'<td class="l"><span class="tag">{esc(a.get("category") or "")}</span></td>'
              f'<td data-v="{r["alpha_price_tao"]}">{fmt_price(r["alpha_price_tao"])}</td>'
              f'<td data-v="{r["market_cap_usd_est"]}">{fmt_usd(r["market_cap_usd_est"])}</td>'
              f'<td data-v="{r["tao_volume_24h"]}">{fmt_num(r["tao_volume_24h"],1)}</td>'
              f'<td data-v="{r["emission_share_percent"]}">{fmt_num(Decimal(r["emission_share_percent"]),4)}%</td>'
              f'<td data-v="{r["emission_tao_per_day"]}">{fmt_num(r["emission_tao_per_day"],2)}</td></tr>')
        head=("<tr><th class='l'>#</th><th class='l'>Subnet</th><th class='l'>Tag</th>"
              "<th>Alpha (TAO)</th><th>Mkt cap</th><th>Vol 24h (TAO)</th>"
              "<th>Emission</th><th>TAO/day</th></tr>")
        parts.append(f"""
<div class="groupcard" id="{esc(g['group'])}">
 <div class="ghead"><div class="gname">{esc(g['group'])}</div>
 <div class="gnote">{esc(g.get('note',''))}</div></div>
 <div style="overflow-x:auto"><table><thead>{head}</thead><tbody>{''.join(trs)}</tbody></table></div>
</div>""")
    nog = cats.get("deliberately_not_grouped")
    if nog:
        txt = nog if isinstance(nog,str) else "; ".join(nog if isinstance(nog,list) else [str(x) for x in nog])
        parts.append(f'<div class="callout"><div class="t">Deliberately not grouped</div>{esc(txt)}</div>')
    body="".join(parts)
    open(os.path.join(DIST,"groups.html"),"w").write(chrome("Comparison groups","groups.html",body))

# ---------------------------------------------------------------- how it works
def build_how():
    S=[]
    def sec(no,title,inner): S.append(f'<h2 id="s{no}"><span class="no">{no:02d}</span>{title}</h2>{inner}')
    def p(t): S.append(f"<p>{t}</p>")

    sec(1,"The one-paragraph version", """
<p>Bittensor is a blockchain (the <b>subtensor</b> chain, one block every ~12 seconds) that
coordinates and pays for useful work done off-chain. Each <b>subnet</b> is an independent
incentive market: an owner defines what miners must produce and how validators score it, and
the chain mints <b>TAO</b> and pays participants in proportion to measured value. Every subnet
has its own token (<b>alpha</b>) traded against TAO in a protocol-owned pool.</p>
<ul class="flow">
<li><b>Owners</b> register a subnet and define its mechanism — the commodity it sells and the scoring rule.</li>
<li><b>Miners</b> produce the commodity: inference, GPU hours, predictions, data, compression…</li>
<li><b>Validators</b> score miners on chain and set the weights that decide who gets paid.</li>
<li><b>Stakers</b> back validators with TAO and earn a share of their emissions.</li>
<li><b>Consumers</b> sit outside the chain and buy the subnet's service — their payments are the subnet's real revenue, when it has any.</li>
</ul>""")

    sec(2,"TAO: supply, halvings, recycling", """
<p>TAO has a hard cap of <b>21 million</b>. Base emission was 1 TAO per block, halving at
total-issuance thresholds (10.5M, 15.75M, …) rather than block counts. The <b>first halving
hit in December 2025</b>, so the network now emits 0.5 TAO per block — about
<b>3,600 TAO per day</b> across all subnets combined. Every subnet's alpha token has its own
21M cap and the same halving curve, starting from that subnet's launch.</p>
<p>Part of the TAO spent on the network (registration burns, fees) is <b>recycled</b>: subtracted
from issuance and re-emitted later, which pushes halvings out. Truly burned tokens stay counted
in issuance forever.</p>""")

    sec(3,"Subnets are markets, not apps", """
<p>A subnet is a netuid plus an owner plus a mechanism. Owners hold neuron slots
(default cap 256, never below 64); registering on a full subnet <b>evicts the lowest-ranked
non-immune neuron</b>, and new neurons get an immunity period before they can be pruned.
Creating a subnet costs TAO that <b>doubles with each registration</b> and decays back over
about two weeks; the entire payment is injected into the new subnet's pool as its starting
liquidity. A subnet must then be explicitly activated before it earns anything.</p>""")

    sec(4,"The money flow: two stages", """
<ol class="flow">
<li><b>Per block — chain to subnet.</b> Minted TAO is split across subnets by each subnet's
price-EMA demand share, filtered through an <b>emission gate</b> that shrinks weak-demand
shares. The subnet's TAO enters its pool as liquidity, with a matching amount of alpha
injected price-neutrally. Young subnets' EMAs start near zero — this blunts launch pumps.</li>
<li><b>Per tempo — subnet to participants.</b> Each subnet runs an epoch (default
<b>tempo = 360 blocks ≈ 72 minutes</b>, owner-settable). At the epoch boundary, Yuma Consensus
turns validator weights into shares, and the subnet's accumulated alpha is split by the
owner-set emission vector — default <b>18% owner / 41% miners / 41% validators+stakers</b>
(miner slot ≥ 33%, validator ≤ 50%). Payout lands on whoever holds the neuron at epoch end.</li>
</ol>
<p>The root network (netuid 0) has no miners and no alpha: root TAO stake counts toward every
validator's weight network-wide and earns a baseline dividend taken off the top of each
subnet's validator slot.</p>""")

    sec(5,"Yuma Consensus, in plain English", """
<p>Validators holding permits (they must have enough stake behind them — top-K by stake
weight, default 128) publish weights over miners each epoch. Per-miner consensus is the
<b>stake-weighted median</b> of those weights, and any weight above consensus is
<b>clipped down</b> — no single validator can inflate a miner. Ranks are converted into each
miner's share of the miner slot. Validators who recognized good miners <b>early</b> earn more
when consensus catches up: bonds are EMA-smoothed and multiplied by incentive to produce
dividends. Inactive validators (no weight update for 5,000 blocks) are excluded entirely.</p>""")

    sec(6,"Pools and the alpha price", """
<p>Each subnet's token trades against TAO in a <b>weighted pool</b> (Balancer-style, weights
start 50/50). The pool's liquidity is <b>protocol-owned</b> — there are no external LP
positions unless a subnet enables them. Staking is a swap: staking TAO buys alpha at the pool
price; the position is alpha-denominated and floats with price, earning the validator's
staking emissions minus their take. Unstaking swaps back. <b>No unbonding period.</b></p>
<p>As a subnet matures, protocol pool injections are capped; the un-injectable TAO is swapped
for alpha <b>on the subnet's own pool</b> — a chain-driven buyback that accumulates
protocol-owned alpha.</p>
<div class="callout"><div class="t">The reflexive loop — the two numbers that matter</div>
Price (EMA) → emission share → TAO and alpha flow into the pool → deeper pool and buybacks →
price. This is why <b>emission share</b> and <b>alpha price</b> are the headline figures on
every page of this site.</div>""")

    sec(7,"Miner registration economics", """
<p>Subnets charge a single floating registration price: it <b>decays with a 360-block
half-life</b>, <b>bumps ×1.26 with every registration</b>, and is clamped between a minimum
burn and a maximum burn set by the owner. The burned share is swapped into the pool and the
alpha is <b>removed from supply</b> — a true burn. Owners can lock part of the payment as
collateral instead, earnable back by mining. The price is the spam throttle: it settles where
the marginal registrant's expected return meets supply, and an idle subnet rests at its
minimum.</p>""")

    sec(8,"Where a subnet's value comes from", """
<p>Three distinct channels — most subnets mix them, some have only the first:</p>
<ol class="flow">
<li><b>Emissions</b> (guaranteed, dilutive): the subnet's share of ~3,600 TAO/day, paid as
alpha. Value to holders depends on demand absorbing that supply.</li>
<li><b>Real customer revenue</b> (the differentiator): consumers pay for the service — GPU
hours, inference, data, signals. Whether that revenue is real, who pays, and what it funds is
per-subnet research; it is the census's core job.</li>
<li><b>Protocol mechanics</b>: pool reserves grow with emissions; mature subnets get chain
buybacks; the owner's default 18% cut depends on the owner — some burn or recycle it.</li>
</ol>""")

    sec(9,"What an investor is actually buying — and the risks", """
<p><b>Alpha exposure</b> — buy and hold the subnet token: a pure price bet on the loop above.
<b>Staking</b> — delegate to a validator: earn its emission share minus take, and note that
stake weight decides validator permits, so staking concentrates influence. <b>Root TAO
staking</b> — dividends across every subnet at once.</p>
<p>Risks, stated plainly: <b>pruning</b> (eviction at capacity, EMA-zero emission shares),
<b>gate shrinkage</b> as demand shifts, <b>owner-set parameters</b> (tempo, splits, validator
take), <b>halvings</b> on the supply side, miner sell pressure from emissions, pool depth vs
order size, and the gap between owner claims and verified usage.</p>""")

    sec(10,"Glossary", """
<dl class="gloss">
<dt>netuid</dt><dd>A subnet's on-chain ID (0 = root network).</dd>
<dt>TAO</dt><dd>The root chain's native token; 21M cap, halvings at issuance thresholds.</dd>
<dt>alpha</dt><dd>A subnet's own token, paired with TAO in a protocol-owned pool.</dd>
<dt>owner</dt><dd>The coldkey that registered a subnet; defines its mechanism and parameters.</dd>
<dt>miner / validator / staker</dt><dd>Produce the commodity / score miners / back validators with TAO.</dd>
<dt>coldkey / hotkey</dt><dd>Key that owns funds / key that operates on subnets.</dd>
<dt>tempo / epoch</dt><dd>Blocks between payout distributions (default 360 ≈ 72 min).</dd>
<dt>Yuma Consensus</dt><dd>The stake-weighted median weighting that turns validator scores into pay.</dd>
<dt>emission share / gate</dt><dd>A subnet's cut of network emissions, filtered by a sigmoid on demand.</dd>
<dt>take</dt><dd>The share a validator keeps from staker dividends.</dd>
<dt>bonds</dt><dd>EMA-smoothed credit for validators who score good miners early.</dd>
<dt>pruning / immunity</dt><dd>Eviction of low-ranked neurons / grace period protecting new ones.</dd>
<dt>recycling vs burning</dt><dd>Spent TAO re-emitted later vs removed from issuance counting.</dd>
<dt>buyback</dt><dd>Chain swapping a mature subnet's surplus TAO into its own alpha on its pool.</dd>
</dl>""")

    body = ("""
<h1>How Bittensor works</h1>
<p class="lede">The machine in plain language — who provides, who pays, what's sold, and how
the numbers on this site are produced. Mechanics below are from the official Bittensor
documentation; live values come from the chain snapshot linked in the footer.</p>
""" + "".join(S))
    open(os.path.join(DIST,"how-it-works.html"),"w").write(chrome("How Bittensor works","how-it-works.html",body))

# ---------------------------------------------------------------- run
os.makedirs(DIST, exist_ok=True)
build_index(); build_subnets(); build_groups(); build_how()
print("built:", sorted(os.listdir(DIST)))
print("total TAO/day:", fmt_num(TOTAL_TAO_DAY,4))
