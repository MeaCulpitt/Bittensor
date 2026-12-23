#!/usr/bin/env python3
"""Census freshness diff 2026-12-23: chain truth vs live_names.json + chain_truth_2026-12-14."""
import json, re, sys
from pathlib import Path

REPO = Path("/Users/agent/bittensor-subnets")
RES = REPO / "research"

AS_OF = "2026-12-23T23:42:59Z"
BLOCK = 9788739

# (netuid, name, github_repo, emission_share_percent, market_cap_usd, price_usd, price_change_1_day)
ROWS = [
(0,"Root",None,0,1159151649,167.9228,0),
(1,"Apex","https://github.com/macrocosm-os/apex",0.233,4607723,0.8291,-0.21),
(2,"DaniLabs","https://github.com/DaniLabsAI/subnet",0.039,2694449,0.4913,0.05),
(3,"Teutonic","https://github.com/unarbos/teutonic",2.536,20920609,3.3609,0),
(4,"Targon","https://github.com/manifold-inc/targon",6.038,47776746,7.6101,-4.91),
(5,"Hone","https://github.com/hone-subnet-org/hone-subnet",1.313,9721038,1.9355,0.43),
(6,"Numinous","https://github.com/numinouslabs/numinous",0.009,2052124,0.3268,0.41),
(7,"Tensorader","https://github.com/Tensorader/subnet",0.01,102017,0.3977,-6.48),
(8,"Vanta","https://github.com/taoshidev/vanta-network",4.908,37687528,6.3684,-0.6),
(9,"iota","https://github.com/macrocosm-os/iota",3.089,22980534,4.0552,1.35),
(10,"Pareton","https://github.com/Pareton-ai/pareton",0.048,2773207,0.4962,-6.38),
(11,"TrajectoryRL","https://github.com/trajectoryRL/trajectoryRL",0.823,8788250,1.611,10),
(12,"Horde","https://github.com/backend-developers-ltd/ComputeHorde/",0.012,1718578,0.3429,-1.48),
(13,"Data Universe","https://github.com/macrocosm-os/data-universe",0.119,3944187,0.673,0.09),
(14,"Cacheon","https://github.com/latent-to/cacheon",0.157,3938309,0.7257,-0.52),
(15,"ORO","https://github.com/ORO-AI/oro",1.346,5167230,2.0172,1.59),
(16,"Unknown",None,0,40360,0.0969,-12.65),
(17,"404—GEN","https://github.com/404-Repo/404-gen-subnet",0.33,6080937,0.9442,0.31),
(18,"Zeus","https://github.com/Orpheus-AI/Zeus",0.024,2612265,0.4268,-0.03),
(19,"blockmachine","https://github.com/taostat/blockmachine/",0.571,6793305,1.1816,-0.56),
(20,"Witness","https://github.com/witnessvision/witness_subnet/",0.003,1282996,0.2474,-0.01),
(21,"AdTAO","https://github.com/ippcteam/SN21-adtao",0.01,2024156,0.3434,-0.48),
(22,"Desearch","https://github.com/datura-ai/desearch",0.029,2536313,0.4721,1.29),
(23,"Trishool","https://github.com/TrishoolAI/trishool-phase2",0.056,2974681,0.5577,-0.65),
(24,"ms.computer","https://github.com/misscomputer/mscomputer-miner",1.015,9170584,1.5774,-1.98),
(25,"UR","https://github.com/urfoundation/sn",0.033,2714618,0.4773,0.68),
(26,"Pocket","https://github.com/pocketerlily/pocket-tao",1.315,797068,1.9744,0.16),
(27,"Komms","https://github.com/Komms-protocol/komms-docs",0.005,1471854,0.2855,-0.79),
(28,"SayGM","https://github.com/taostat/gm-miner",2.16,15443415,2.8749,-4.33),
(29,"ho\u03c4floa\u03c4","https://github.com/coldint/hotfloat",0.004,1680437,0.2763,-0.01),
(30,"Endure Network","https://github.com/Endure-Network/endure-subnet",0.037,2663386,0.4802,0.08),
(31,"rec4ll","https://github.com/rec4ll-main",0.07,1167276,0.5838,1.32),
(32,"ItsAI","https://github.com/It-s-AI/llm-detection",0.013,2434010,0.3663,-0.09),
(33,"SN33",None,0.039,2662643,0.4955,-0.29),
(34,"Yugos","https://github.com/BitMind-AI/yugos",1.125,10450718,1.7185,-1.05),
(35,"TTedu","https://github.com/telureo/ttedu-subnet",0,1044281,3.2308,-2.33),
(36,"Weir","https://github.com/weircompute/weir-subnet",0.621,706301,1.2516,0.65),
(37,"Aurelius","https://github.com/Aurelius-Protocol/Aurelius-Protocol",0.017,2025334,0.3897,-0.04),
(38,"ChronoLLM","https://github.com/chronollm/sn38",0.069,1502930,0.5715,-0.08),
(39,"Kokoah","https://github.com/kokoahdotcom/kokoah-subnet",0.944,7674861,1.5326,-2.64),
(40,"Ralph","https://github.com/RalphLabsAI/ralph",0.001,301008,0.1931,-0.09),
(41,"Almanac","https://github.com/corvxai/almanac",0.585,6733532,1.2542,-4.26),
(42,"CADmind","https://github.com/cadmindai/cadmind-einstein",0.012,2011585,0.3539,-0.16),
(43,"Graphite","https://github.com/GraphiteAI/Graphite-Subnet",0.016,2260587,0.4081,-1.55),
(44,"Autonomy","https://github.com/score-technologies/turbovision",3.083,25152514,4.0282,-0.76),
(45,"AlphaRidge.ai","https://github.com/Team-Rizzo/alpharidge-ai",0.004,1356721,0.2624,-0.7),
(46,"Instant","https://github.com/Subnet46/sn46-validator",0.008,1716887,0.3233,-0.6),
(47,"Optia",None,0.015,96608,0.4228,4.51),
(48,"Quantum Compute","https://github.com/qbittensor-labs/quantum-compute",0.647,7418140,1.2514,-1.59),
(49,"Nepher Robotics","https://github.com/nepher-ai/nepher-subnet",0.001,545388,0.1915,-0.55),
(50,"Synth","https://github.com/mode-network/synth-subnet",0.125,4074594,0.6862,-0.2),
(51,"lium.io","https://github.com/Datura-ai/lium-io",12.736,92910487,17.4432,2.63),
(52,"Dojo","https://github.com/tensorplex-labs/dojo",0.318,4819362,0.9273,0.01),
(53,"engy","https://github.com/hanlinai/engy",3.384,32971575,5.3263,10.96),
(54,"Yanez","https://github.com/yanez-compliance/MIID-subnet",0.063,3408962,0.5675,2.08),
(55,"NIOME","https://github.com/genomesio/subnet-niome",0.002,1276793,0.219,-0.21),
(56,"Gradients","https://github.com/gradients-ai/G.O.D",1.755,14435477,2.4213,-0.05),
(57,"Roa","roa-network/roa-subnet",0.07,110199,0.7854,-3.94),
(58,"Attune","https://github.com/robotensor/attune-subnet",0.909,2063206,1.5694,-0.53),
(59,"Unknown",None,0.045,319503,0.507,-0.45),
(60,"Bitsec.ai","https://github.com/Bitsec-AI/sandbox",0.008,1766018,0.3185,-3.33),
(61,"RedTeam","https://github.com/RedTeamSubnet/RedTeam",0.128,4124092,0.6861,-0.75),
(62,"Ridges","https://github.com/ridgesai/ridges",0.391,6092671,1.004,0.03),
(63,"Enigma","https://github.com/qbittensor-labs/enigma",0.059,3275851,0.546,-0.02),
(64,"Chutes","https://github.com/chutesai/chutes",7.187,62208607,9.2602,-0.15),
(65,"True Performance Network","https://github.com/taofu-labs/true-performance-network",0.002,1265551,0.2358,-1.13),
(66,"Arbos","https://github.com/Arbos-Life/arbos-subnet",0.335,5592646,1.0013,-0.44),
(67,"Harnyx","https://github.com/harnyx/harnyx",0.015,759322,0.3731,-4.91),
(68,"NOVA","https://github.com/metanova-labs/nova/",1.709,13864850,2.3604,-0.37),
(69,"Herald","https://github.com/HeraldMedia/herald",0.113,1298743,0.6592,-0.28),
(70,"Fugal","https://github.com/fugal-ai/fugal-subnet",0.01,126650,0.3468,-6.09),
(71,"Leadpoet","https://github.com/leadpoet/leadpoet",0.005,1473147,0.2811,-6.13),
(72,"coldev","https://github.com/natixnetwork/streetvision-subnet",0.004,1426886,0.2682,-0.42),
(73,"Elenost",None,0.005,1316675,0.2803,-0.04),
(74,"Gittensor","https://github.com/entrius/gittensor/tree/main",0.409,5329286,1.0453,1.03),
(75,"Hippius","https://github.com/thenervelab/thebrain",1.953,15012256,2.6892,0.45),
(76,"Ormas","https://github.com/heroncovelabs/ormas-subnet",0.014,211513,0.3832,-2.92),
(77,"Liquidity","https://github.com/creativebuilds/sn77",0.097,3857751,0.6227,-4.81),
(78,"Sentinel","https://github.com/Ayoshiss/sentinel-subnet",0.017,80642,0.5972,-0.26),
(79,"MVTRX","https://github.com/taos-im/sn-79",0.031,2457476,0.4644,-1.39),
(80,"OpenRoboto","https://github.com/openroboto-ai/openroboto-subnet",1.189,5121579,1.7692,-3.7),
(81,"Reliquary","https://github.com/reliquadotai/reliquary",0.216,4219974,0.8229,0.92),
(82,"Noah","https://github.com/Vora-Inc/NOAH",0.988,1045897,1.5729,-3.64),
(83,"CliqueAI","https://github.com/toptensor/CliqueAI",0.308,3893669,0.9158,-0.21),
(84,"Soren","https://github.com/sorenlabsio/soren",1.362,627878,2.0418,-0.7),
(85,"Vidaio","https://github.com/vidaio-subnet/vidaio-subnet",0.032,2524069,0.4636,-0.37),
(86,"RacksDock","https://github.com/Racksdock",0.103,396363,0.6561,-0.9),
(87,"Provenonce",None,0.023,801550,0.4244,-0.84),
(88,"Investing","https://github.com/mobiusfund/investing",0.013,2041383,0.3521,-4.36),
(89,"InfiniteQuant","https://github.com/DeltaCompute24/InfiniteQuant-Subnet",0.024,2139040,0.4295,0.91),
(90,"KubeTEE","https://github.com/KubeTEE-AI/kubetee-subnet",0.826,1988140,1.4416,0.69),
(91,"cascade","https://github.com/TensorLink-AI/cascade",0.017,844058,0.4293,14.57),
(92,"REAX","https://github.com/reaxlabs/reax-subnet",2.017,2571923,3.0065,-0.77),
(93,"Bitcast","https://github.com/bitcast-network/bitcast",1.494,10242714,2.1265,0.37),
(94,"Cathedral","https://github.com/cathedralai/cathedral-sandbox",0.066,1221435,0.5865,2.89),
(95,"Actual","https://github.com/actual-computer/actual-subnet-95",0,3749446,1.2667,-4.45),
(96,"Verathos","https://github.com/verathos-ai/verathos",0.003,392636,0.2425,-2.37),
(97,"Ingot","https://github.com/DendriteLabs/ingot",1.03,4425072,1.7599,6.04),
(98,"NeverPlayAlone","https://github.com/neverplayalone/neverplayalone_subnet",0.002,946975,0.2209,-0.01),
(99,"Axonry","https://github.com/AxOrganization/axonry",0.868,703682,1.5558,2.65),
(100,"Cortex","https://github.com/CortexLM/cortex",0.009,753044,0.3298,-4.91),
(101,"Tag101","https://github.com/tag101-ai/tag101",0.036,1495770,0.4745,-0.89),
(102,"ConnitoAI","https://github.com/Connito-AI/Connito",0.01,699336,0.3487,-0.53),
(103,"Terza Inference","https://github.com/terza-labs/terza-miner",0.001,115169,0.1975,0.19),
(104,"TAOstatus","https://github.com/taostatus/taostatus-subnet",0,3134650,0.6581,-0.18),
(105,"Beam","https://github.com/orgs/Beam-Network/repositories",0.041,1587540,0.4879,-5.13),
(106,"Nodexo","https://github.com/nodexo-ai/nodexo",0.003,1231004,0.2606,-0.13),
(107,"Minos","https://github.com/minos-protocol/minos_subnet",2.551,8447773,3.318,-3.09),
(108,"ChipForge","https://github.com/TatsuProject/ChipForge_SN108",0.004,143956,0.3082,9.67),
(109,"Unknown",None,0,22726,0.7255,0),
(110,"Green Compute",None,2.657,12904509,3.4787,-5.73),
(111,"Claims","https://github.com/DeSciClaims/Claims",0.042,2348041,0.4985,-0.26),
(112,"THOR",None,0.733,4319704,1.3285,-3.22),
(113,"Elo","https://github.com/elobrowser/subnet113",1.212,639712,1.8529,-0.59),
(114,"bitts.io","https://github.com/DendriteHQ/SOMA",2.041,7460309,2.8255,-0.94),
(115,"MoirAI","https://github.com/moirai115/MoirAI",0.004,673226,0.2686,-4.72),
(116,"Carbon","https://github.com/carbonphysicsai/Carbon",1.489,1479187,2.1489,-1.9),
(117,"everyframe.studio","https://github.com/everyframe-studios/everyframe-miner",0.089,1964903,0.5971,-2.38),
(118,"HeyDitto","https://github.com/orgs/ditto-assistant/repositories",0.017,1298935,0.3835,-2.33),
(119,"CapabilityForge Next","https://github.com/capabilityforge-next/capabilityforge",0.004,639250,0.2663,-3.65),
(120,"Affine","https://github.com/AffineFoundation/affine",5.411,33041663,6.9091,-1.23),
(121,"sundae_bar","https://github.com/sundae-bar/bittensor-subnet",0.037,1683085,0.4779,-0.26),
(122,"CookingTAO","https://github.com/CookingTao",0.012,460495,0.3572,-0.15),
(123,"MANTIS","https://github.com/Barbariandev/MANTIS",0.002,1084914,0.2352,3.94),
(124,"Swarm","https://github.com/swarm-subnet/swarm",0.482,5156668,1.1153,1.5),
(125,"Refinery","https://github.com/Barbariandev/refinery",0.004,994205,0.2721,-0.05),
(126,"Attelier","https://github.com/attelierai/attelierai_subnet/",0.035,890031,0.4724,-0.1),
(127,"Zils","https://github.com/ooo-hq/zils",0.007,1108959,0.3258,1.39),
(128,"ByteLeap","https://github.com/byteleapai/byteleap-Miner",0.025,2107906,0.4309,-0.04),
(129,"Microtensor","https://github.com/microtensor-io/microtensor-subnet",0.128,189977,0.7538,-4.64),
(130,"Atlas","https://github.com/atlas-compute/atlas-compute",1.06,410647,1.7723,-2.52),
(131,"Unidroid","https://github.com/Unidroid-AI/unidroid-subnet",0.729,268940,1.4181,-2.28),
(132,"kitani","https://github.com/kitani-inc/kitani-subnet",0.102,161286,0.7989,-8.82),
(133,"signet","https://github.com/Signtech-Lab/signet-subnet",0.026,103540,0.5716,-3.2),
(134,"Chain Insights",None,0.002,61831,1.1179,-4.06),
(135,"Layer 1","https://github.com/layer1compute/layer1",3.929,774208,5.1554,-4.39),
(136,"Livedreams",None,0.346,195342,1.6449,7.75),
(137,"Prexon AI","https://github.com/prexon-ai/prexon-subnet",0.02,71975,0.8465,2.44),
(138,"Unknown",None,0,30699,0.7131,0),
(139,"Tisney",None,0.006,109799,1.1807,9.84),
(140,"Honmono","https://github.com/Honmono-ai/honmono-subnet",0,245547,5.1002,0.9),
(141,"TensorArx",None,0.677,252691,4.1386,2.49),
(142,"RADiant","https://github.com/RADiant-subnet/RADiant-subnet",0,31321,0.6787,0.38),
]

FIELDS = ["name", "github_repo", "emission_share_percent", "market_cap_usd", "price_usd", "price_change_1_day"]

def main():
    cur = {r[0]: dict(zip(FIELDS, r[1:])) for r in ROWS}
    assert len(cur) == 143, f"expected 143 rows, got {len(cur)}"
    assert sorted(cur) == list(range(143)), "netuid continuity broken"
    seen = set()
    for r in ROWS:
        assert r[0] not in seen, f"duplicate netuid {r[0]}"
        seen.add(r[0])

    live = json.loads((RES / "live_names.json").read_text())
    live = {int(k): v for k, v in live.items()}
    base = json.loads((RES / "chain_truth_2026-12-14.json").read_text())
    meta = base.pop("_meta")

    # ---- write today's snapshot (census WoW convention) ----
    snap = {"_meta": {"source": "taostats MCP getSubnets", "as_of": AS_OF, "block": BLOCK, "rows": 143}}
    for n in sorted(cur):
        snap[str(n)] = {
            "name": cur[n]["name"],
            "github_repo": cur[n]["github_repo"],
            "emission_share_percent": cur[n]["emission_share_percent"],
            "market_cap_usd": cur[n]["market_cap_usd"],
            "price_usd": cur[n]["price_usd"],
        }
    (RES / "chain_truth_2026-12-23.json").write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n")

    report = {}

    # (a) new netuids
    report["new_netuids"] = {str(n): cur[n] for n in sorted(set(cur) - set(live))}

    # (b) renames: current chain name != canonical live name
    report["renames"] = {
        str(n): {"live": live[n], "chain": cur[n]["name"]}
        for n in sorted(set(cur) & set(live))
        if live[n] != cur[n]["name"]
    }

    # (c) emission movers > 2pp vs 2026-12-14 baseline (9-day delta)
    movers = {}
    cur_str = {str(n): v for n, v in cur.items()}
    for n in sorted(set(cur_str) & set(base), key=int):
        b = float(base[n].get("emission_share_percent") or 0)
        c = float(cur_str[n]["emission_share_percent"] or 0)
        if abs(c - b) > 2.0:
            movers[str(n)] = {
                "name_base": base[n].get("name"), "name_now": cur_str[n]["name"],
                "pp_2026-12-14": b, "pp_2026-12-23": c, "delta_pp": round(c - b, 3),
            }
    report["emission_movers_gt2pp"] = dict(sorted(movers.items(), key=lambda kv: -abs(kv[1]["delta_pp"])))

    # (d) github_repo changed vs baseline
    gh_changed = {}
    for n in sorted(set(cur_str) & set(base), key=int):
        bg, cg = base[n].get("github_repo"), cur_str[n]["github_repo"]
        if bg != cg:
            gh_changed[str(n)] = {"base_2026-12-14": bg, "chain_now": cg,
                                  "name_base": base[n].get("name"), "name_now": cur_str[n]["name"]}
    report["github_vs_baseline"] = gh_changed

    # (d2) github_repo on chain vs URL recorded in research/net<N>.md
    md_mismatch = {}
    for n, c in sorted(cur.items()):
        if not c["github_repo"]:
            continue
        p = RES / f"net{n}.md"
        if not p.exists():
            md_mismatch[str(n)] = {"reason": "no profile file", "chain_now": c["github_repo"]}
            continue
        txt = p.read_text(errors="replace")
        urls = set(re.findall(r"https?://(?:www\.)?github\.com/[^\s\)\]\"'>]+", txt))
        # normalize trailing punctuation/slashes
        norm = lambda u: u.rstrip(".,;)").rstrip("/")
        cu = norm(c["github_repo"].split("#")[0])
        if not any(norm(u).startswith(cu.split("/tree/")[0]) or cu.startswith(norm(u)) for u in urls):
            md_mismatch[str(n)] = {"profile_urls": sorted(urls)[:4], "chain_now": c["github_repo"]}
    report["github_vs_profile_md"] = md_mismatch

    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
