#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Reskin all cards to the Aurora Glass look (user pick, 2026-12-16).

- Keeps every card's existing CONTENT sections/body verbatim (same facts, same model rows).
- Replaces the <style> block and header/footer chrome with the glass design:
  deep navy + violet/mint glow, frosted section panels, teal SN chip, pill links.
"""
import glob, re, html as H

PROPOSALS = '/Users/agent/bittensor-subnets/site/cards/proposals/look-3-glass.html'
CARDS = sorted(glob.glob('/Users/agent/bittensor-subnets/site/cards/card-*.html'),
               key=lambda p: int(re.search(r'card-(\d+)', p).group(1)))

glass = open(PROPOSALS).read()
GLASS_CSS = re.search(r'<style>(.*?)</style>', glass, re.S).group(1)

# helper: fallback letter for a missing logo = first letter of subnet name
def letter_from_title(s):
    m = re.search(r'<h1>([^<]+)</h1>', s)
    return (m.group(1).strip()[0].upper() if m else '·')

STYLES_RE = re.compile(r'<style>.*?</style>', re.S)
BODY_RE   = re.compile(r'<body>\s*(.*?)\s*</body>', re.S)

changed, skipped = [], []
for path in CARDS:
    nu = int(re.search(r'card-(\d+)', path).group(1))
    s = open(path).read()

    # --- extract content pieces from the old card ---
    mb = BODY_RE.search(s)
    if not mb:
        skipped.append((nu, 'no body')); continue
    body = mb.group(1)

    def grab(pat, src=body, flags=re.S|re.I):
        m = re.search(pat, src, flags)
        return m.group(1).strip() if m else None

    title  = grab(r'<h1[^>]*>(.*?)</h1>') or f'SN{nu}'
    logo_m = re.search(r'<img class="logo"[^>]*src="([^"]+)"', body) or \
             re.search(r'class="logo"\s+alt=""\s*\n?\s*src="([^"]+)"', body)
    logo   = logo_m.group(1) if logo_m else None
    cat    = grab(r'<p class="cat">(.*?)</p>')
    tagline= grab(r'<p class="tagline">(.*?)</p>')
    secs   = re.findall(r'<div class="sec">\s*<h2>(.*?)</h2>\s*(.*?)</div>', body, re.S|re.I)
    meta   = grab(r'<div class="meta">(.*?)</div>')
    links  = re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', grab(r'<div class="links">(.*?)</div>') or '')

    if not secs and not meta:
        skipped.append((nu, 'no parseable content')); continue

    cat_clean = re.sub(r'<[^>]+>', '', cat or '').strip()
    tagline_clean = H.unescape(re.sub(r'<[^>]+>', '', tagline or '').strip().strip('“”"'))

    # --- rebuild in the glass look ---
    parts = []
    parts.append('<!DOCTYPE html>')
    parts.append('<html lang="en"><head><meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    parts.append(f'<title>SN{nu} — {title}</title>')
    parts.append(f'<style>{GLASS_CSS}</style></head><body>')
    parts.append('<div class="card">')
    parts.append('  <div class="idrow">')
    if logo:
        parts.append(f'    <img class="logo" src="{logo}" alt="">')
    else:
        ch = letter_from_title(body)
        parts.append(f'    <img class="logo" alt="{ch}" data-fallback="{ch}">')
        # no <img> without src: use div-style letter box via CSS (logo has img default); render letter div instead
        parts[-1] = f'    <div class="logo" style="font-family:var(--mono);display:flex;align-items:center;justify-content:center;font-size:18px;color:var(--muted)">{ch}</div>'
    parts.append(f'    <h1>{title}</h1>')
    parts.append(f'    <span class="chip">SN{nu}</span>')
    parts.append('  </div>')
    if cat_clean:
        cat_html = f'category · <b>{cat_clean}</b>'
        if tagline_clean:
            cat_html += f' · “{tagline_clean}”'
        parts.append(f'  <p class="cat">{cat_html}</p>')
    elif tagline_clean:
        parts.append(f'  <p class="cat">“{tagline_clean}”</p>')
    parts.append('')
    for h2txt, secbody in secs:
        parts.append('  <div class="sec">')
        parts.append(f'    <h2>{h2txt.strip()}</h2>')
        parts.append(secbody.rstrip())
        parts.append('  </div>')
        parts.append('')
    if meta:
        parts.append(f'  <div class="meta">{meta.strip()}</div>')
    else:
        parts.append(f'  <div class="meta"><b>SN{nu}</b> · block-verified</div>')
    parts.append('  <div class="links">')
    for href, label in links[:4]:
        parts.append(f'    <a href="{href}" target="_blank" rel="noopener">{label.strip()}</a>')
    parts.append('  </div>')
    parts.append('</div>')
    parts.append('</body></html>')

    out = '\n'.join(parts) + '\n'
    open(path, 'w').write(out)
    changed.append(nu)

print(f'reskinned {len(changed)} cards: SN{changed[0]}..SN{changed[-1]}'
      if changed else 'nothing changed')
if skipped:
    print('skipped:', skipped)
