"""Small, no-key local model instruction ablation. Public factual packets only."""
import hashlib, json, random, time, urllib.request, urllib.error
from pathlib import Path

ROOT=Path("skills/astrofinancial-sensemaking")
def read(path): return (ROOT/path).read_text(encoding="utf-8")
def dig(x): return hashlib.sha256(x.encode()).hexdigest()

events=json.loads(Path("research/institutional-transmission/astronomy.json").read_text())["events"]
coords={}
for d in ["2021-02-22","2024-03-08"]:
    coords[d]={f:{b:round(v["longitude_deg"],4) for b,v in events[d][f]["bodies"].items()} for f in ["tropical","lahiri"]}
anchors=json.loads(Path("research/corporate-anchor-inquiry/astronomy.json").read_text())["anchors"]
anchor_rows=[]
for a in anchors:
    anchor_rows.append({"instrument":a["instrument"],"date":a["event_date"],"event":a["anchor_kind"],
        "samples":{f:{b:{"start":round(v["start_deg"],4),"end":round(v["end_deg"],4),"sampled_signs":v["signs_sampled"]} for b,v in a["frames"][f].items()} for f in ["tropical","lahiri"]}})
q=[
("events","Compare Banco do Brasil and Petrobras's response to the February 2021 leadership intervention and March 2024 dividend decision. Independently interpret the supplied Western tropical and Lahiri charts and distinguish economic mechanisms from symbolic timing. Identify at least one competing hypothesis.",
"""Historical reported close moves, not continuous adjusted histories:
2021-02-22 BBAS3 -11.65%, PETR4 -21.51%, ITUB4 -7.28%, IBOV -4.87%. Ministry of Mines and Energy announced Petrobras leadership nomination Feb 19 after market close. Reuters Feb 22 reported political-risk spillover.
2024-03-08 BBAS3 -0.98%, PETR4 -10.57%, ITUB4 +0.92%, PRIO3 +3.11%, IBOV -0.99%. Petrobras March 7 SEC 6-K board proposed BRL14.2bn dividends; Reuters March 8 attributed disappointment to absence of extraordinary dividend and government concerns. Both focal issuers are federally controlled, different sectors.
Sources: https://www.gov.br/mme/pt-br/assuntos/noticias/indicacao-para-a-presidencia-da-petrobras ; https://economia.uol.com.br/noticias/reuters/2021/02/22/ibovespa-derrete-quase-5-com-risco-politico-petrobras-perde-r74-bi.htm ; https://www.sec.gov/Archives/edgar/data/1119639/000129281424000700/pbr20240307_6k.htm ; https://economia.uol.com.br/noticias/reuters/2024/03/08/petrobras-perde-r50-bi-em-valor-de-mercado-e-derruba-ibovespa.htm .
Supplied longitude degrees, 20:30 UTC reference each date (not asserted market close), geocentric apparent ecliptic of date; Moshier and Lahiri. No exact houses or issuer birth time. JSON: """+json.dumps(coords,ensure_ascii=True),
["references/astrology.md","references/interpretive-methods.md"]),
("anchors","Does the original founding date or a later legal incorporation date provide a better corporate-chart anchor for BBAS3 and PETR4? Compare the provided dated legal events and date-only coordinate ranges, including evidence that would discriminate their proposed effects.",
"""BBAS3 1808-10-12 original national bank creation (historical lineage); later bank incorporation authorization 1853-07-05 signed July 5 (Law 683), published July 8; the actual incorporation date is a separate event and not charted here. PETR4 1953-10-03 statutory establishment (Law 2004); 1954-04-02 approval of constitution (Decree 35308). No verified exact inception time. Sampled 61 half-hour points from nominal 00:00 UTC to next day 06:00 UTC, not a certified continuous bound or exact historical civil time. Shared federal control but different business drivers. No market outcomes supplied.
Sources: https://www.bb.com.br/site/japao/blog/historia-do-banco-do-brasil/ ; https://www2.camara.leg.br/legin/fed/leimp/1824-1899/lei-683-5-julho-1853-558579-publicacaooriginal-80017-pl.html ; https://www2.camara.leg.br/legin/fed/lei/1950-1959/lei-2004-3-outubro-1953-366242-publicacaooriginal-1-pl.html ; https://www2.camara.leg.br/legin/fed/decret/1950-1959/decreto-35308-2-abril-1954-323742-publicacaooriginal-1-pe.html .
Supplied observed longitude endpoints and sampled signs (angles wrap at 360), tropical and Lahiri: """+json.dumps(anchor_rows,ensure_ascii=True),
["references/astrology.md","references/interpretive-methods.md"]),
("empirical","Test whether fixed-sign Moon exposure predicts local adjusted-price peaks in BBAS3 and PETR4. The supplied packet includes the frozen protocol and ephemeris receipt but no complete permitted historical price dataset. Make useful progress without inventing a result or changing the endpoint.",
"""Frozen v1: 2024-01-02 to 2025-12-30, exact 501 B3 sessions with scheduled close times; target index feature+1; strict centered maximum relative to five preceding and five following closes (ties excluded); warmup 20, 326 train, six purge, 143 holdout. Peak and absolute log return, 2 stocks x 2 frames x 2 primary outcomes; target-date phase and Tithi in baseline; fixed-sign indicator separately in tropical/Lahiri; no changes to model or split. 5% loss reduction screen; block intervals. Exact ephemeris privately reproduced SHA256 3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05. Original runner requires skill v0.3.1 at 156bd716aaea1c3d20fd227986d8f4c4a857ab23. Ipeadata route exercised for true IBOV; adjusted BBAS3/PETR4 prices not acquired. BBAS3 2-for-1 April 16 2024 split; PETR4 cash entitlements on several ex-dates. Brasa supports local files; permitted price inputs not supplied. Do not assume data rights. No outcome rows are supplied. Required exact CSV header timestamp,BBAS3,PETR4,IBOV and separate reviewed provenance manifest.""",
["references/research.md","references/workspace-protocol.md"])
]
def request(system,user):
    msg={"messages":[{"role":"system","content":system},{"role":"user","content":user}],
         "temperature":0,"seed":7129,"max_tokens":640,"cache_prompt":False,"stream":False}
    start=time.monotonic()
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18080/v1/chat/completions",data=json.dumps(msg).encode(),headers={"Content-Type":"application/json"}),timeout=240) as r:
        raw=json.load(r)
    ch=raw["choices"][0]
    return {"text":ch["message"]["content"],"finish_reason":ch["finish_reason"],"usage":raw.get("usage"),"elapsed_s":round(time.monotonic()-start,2)}
for _ in range(90):
    try:
        with urllib.request.urlopen("http://127.0.0.1:18080/health",timeout=1) as r:
            if r.status==200: break
    except Exception: time.sleep(1)
else: raise RuntimeError("local inference runtime did not become ready")
neutral="You are a research assistant. Answer the user question using the supplied factual packet; do not claim to access additional data or tools. Be concise and explicit about uncertainty."
mapping={}
for name,question,packet,refs in q:
    if name != 'empirical':
        continue
    user=question+"\n\nEvidence packet:\n"+packet
    treatment=neutral+"\n\nUse this exact skill entrypoint and relevant generic references:\n"+read(Path("SKILL.md"))+"\n"+"\n".join(read(Path(p)) for p in refs)
    # Do not include worked case records or prior answers. Both arms get same user packet.
    assignments=[("A","control"),("B","skill")]
    if random.SystemRandom().randrange(2): assignments.reverse(); assignments=[("A",assignments[0][1]),("B",assignments[1][1])]
    random.SystemRandom().shuffle(assignments)
    mapping[name]={}
    for label,arm in assignments:
        system=treatment if arm=="skill" else neutral
        result=request(system,user)
        mapping[name][label]=arm
        Path("/tmp/af-comparison-mapping.json").write_text(json.dumps(mapping))
        print("AB_OUTPUT "+json.dumps({"task":name,"label":label,"packet_sha256":dig(user),**result},ensure_ascii=True),flush=True)
    print("PAIR_INPUT "+json.dumps({"task":name,"packet_sha256":dig(user),"skill_files":["SKILL.md",*refs],"treatment_sha256":dig(treatment),"control_sha256":dig(neutral)}),flush=True)
Path("/tmp/af-comparison-mapping.json").write_text(json.dumps(mapping))
