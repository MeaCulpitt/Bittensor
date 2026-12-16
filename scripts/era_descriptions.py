#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Era-descriptions for the major slot reincarnations: hand-researched one-liners
appended as a NOTABLE ERAS block on the back faces of subnets whose previous lives
are historically significant (notable achievements, size, or story).

Keys: netuid -> list of {name, era_text} describing what that incarnation DID.
Sources: Messari, Blockworks, SubnetAlpha, official sites/repos — see each back face.
"""
ERAS = {
 # SN14 done separately already.
 38: [
   {'name':'Distributed Training','era':'Original 2025 incarnation: distributed model-training coordination (the slot’s pre-dTAO-era lineage).'},
   {'name':'Colosseum','era':'Minecraft-style agent arena: miners built AI companions, validators scored them on NPA-Bench missions; winner powered hosted worlds. Community tournaments ran into early 2026.'},
 ],
 53: [
   {'name':'EfficientFrontier (SignalPlus)','era':'Live trading-strategy arena: miners linked real CEX accounts via SignalPlus and ran options/futures/spot strategies; validators ranked on risk-adjusted returns (Calmar-like), drawdowns punished. Ran from the 2024 dTAO cohort to mid-2026.'},
   {'name':'engy','era':'Slot relaunched Jul 2026 under the SignalPlus/engy banner for energy-market optimization — FP8-vs-INT4 compute catch tests; same operators, new mission.'},
 ],
 70: [
   {'name':'Vericore','era':'First life of SN70 (Feb 2025 – Mar 2026): verifiable-compute era; deregistered Mar 20, 2026.'},
   {'name':'NexisGen','era':'Generation-2 project (Mar–Aug 2026); brief tenancy, wound down Aug 12, 2026.'},
   {'name':'Consted 2.0','era':'Third registrant (Aug–Oct 2026), another short tenancy ending Oct 26, 2026.'},
 ],
 112: [
   {'name':'TopSecret','era':'Earliest observed identity of the slot (mid-2025), before the Minotaur branding.'},
   {'name':'minotaur','era':'DEX-aggregator & swap-intent solver engine (minotaursubnet.com) — held SN112 from late 2025 to Aug 2026.'},
 ],
 119: [
   {'name':'Akihabara / Satori','era':'AI companionship & digital residency in Japan (satorilab.ai): agents, payments and residency mechanics — held the slot from late 2025 until Aug 2026.'},
 ],
 111: [
   {'name':'OneOneOne','era':'Collaborative AI research challenges (oneoneone.io, x.com/oneoneoneIO) — held the slot until mid-2026, then handed over.'},
 ],
 34: [
   {'name':'BitMind','era':'Deepfake-detection original: real-vs-fake media scoring at scale; one of the best-known pre-2026 subnet brands before pivoting to Yugos.'},
 ],
}

def fmt(eras):
    if not eras: return ''
    rows=[]
    for e in eras:
        rows.append(f'      <div class="what"><b>{e["name"]}</b> — {e["era"]}</div>')
    return '\n'.join(rows)

if __name__=='__main__':
    print('\n'.join(f'SN{k}: {len(v)} eras' for k,v in ERAS.items() if v))
