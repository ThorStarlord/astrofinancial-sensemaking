"""Recover original CVM locators and attempt public single-document downloads."""
import csv,io,json,zipfile,re,hashlib,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"material-transmission"))
from acquire import fetch
ROOT=Path(__file__).resolve().parents[1]
IDS={"BBAS3":("00000000000191","1023"),"ITUB4":("60872504000123","19348"),"PETR4":("33000167000101","9512"),"PRIO3":("10629105000168","22187")}
SAMPLE={("BBAS3",f"{y}-03-31") for y in (2011,2015,2020)}|{("BBAS3","2025-09-30"),("PETR4","2010-12-31"),("PETR4","2025-06-30"),("PRIO3","2020-03-31")}
def unresolved(r):
    return len(r["filing_versions"])>1 or not r["consolidated_versions_any_last_exercise"] or any(n!=1 for n in r["v1_direct"].values()) or any(n!=1 for n in r["v1_ytd"].values())
def locators(record):
    a=record["archive"];kind,y=a.split("_");prior=record["result"];raw,receipt=fetch(prior["receipt"]["url"])
    assert receipt["sha256"]==prior["receipt"]["sha256"],"archive vintage changed"
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=f"{kind}_cia_aberta_{y}.csv";data=z.read(name)
    assert hashlib.sha256(data).hexdigest()==prior["receipt"]["members"][name]["sha256"]
    rows=list(csv.DictReader(io.StringIO(data.decode("latin1")),delimiter=";"));out=[]
    for r in prior["results"]:
        if not unresolved(r):continue
        cnpj,cvm=IDS[r["ticker"]]
        hits=[x for x in rows if re.sub(r"\D","",x["CNPJ_CIA"])==cnpj and x["CD_CVM"].lstrip("0")==cvm and x["DT_REFER"]==r["ref"] and x["VERSAO"]=="1"]
        assert len(hits)==1,(r["ticker"],r["ref"],len(hits))
        h=hits[0];assert h["DT_RECEB"][:10]==r["first_receipt"]
        link=h["LINK_DOC"];p=urlparse(link)
        assert p.scheme in ("http","https") and p.hostname in ("www.rad.cvm.gov.br","rad.cvm.gov.br","cvmweb.cvm.gov.br")
        assert h["ID_DOC"].isdigit() and h["ID_DOC"] in link
        out.append({"archive":a,"ticker":r["ticker"],"ref":r["ref"],"receipt":h["DT_RECEB"],"id_doc":h["ID_DOC"],"link":link,"reason":"revised" if len(r["filing_versions"])>1 else "consolidated_absent" if not r["consolidated_versions_any_last_exercise"] else "ambiguous"})
    return {"archive":a,"receipt":receipt,"locators":out}
def probe(row):
    result={"ticker":row["ticker"],"ref":row["ref"],"id_doc":row["id_doc"],"source_link":row["link"]}
    # Use HTTPS when the documented link is HTTP. Do not follow non-CVM redirects.
    from urllib.request import build_opener,HTTPRedirectHandler
    class Redirect(HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            p=urlparse(newurl)
            if p.scheme!="https" or p.hostname not in ("www.rad.cvm.gov.br","rad.cvm.gov.br","cvmweb.cvm.gov.br","www.gov.br","conteudo.cvm.gov.br"):raise ValueError("redirect outside permitted CVM hosts")
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    url=row["link"].replace("http://","https://",1);result["request_url"]=url
    try:
        with build_opener(Redirect).open(Request(url,headers={"User-Agent":"Public research/1.0"}),timeout=18) as r:
            data=r.read(30_000_001);result.update(status=r.status,final_url=r.url,content_type=r.headers.get("Content-Type"),bytes=len(data))
        if len(data)>30_000_000:result["disposition"]="size_bound";return result
        result["sha256"]=hashlib.sha256(data).hexdigest()
        if zipfile.is_zipfile(io.BytesIO(data)):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                result["format"]="zip";result["members"]=[{"name":i.filename[:200],"size":i.file_size} for i in z.infolist()[:60]];result["member_count"]=len(z.infolist())
            result["disposition"]="archive_delivered_unqualified_contents"
        elif data.startswith(b"%PDF-"):result.update(format="pdf",disposition="pdf_delivered_unqualified_contents")
        elif data.lstrip().startswith(b"<"):result.update(format="markup",disposition="markup_not_verified_document")
        else:result.update(format="other",disposition="bytes_not_verified_document")
    except HTTPError as e:result.update(status=e.code,disposition="http_error")
    except (URLError,TimeoutError,OSError,ValueError) as e:result.update(disposition="unavailable",error=type(e).__name__+": "+str(e)[:160])
    return result
def main():
    prior=json.loads((ROOT/"thematic-realization"/"vintage-audit-result.json").read_text())
    with ThreadPoolExecutor(max_workers=3) as pool:archives=list(pool.map(locators,prior["records"]))
    rows=[x for a in archives for x in a["locators"]];assert len(rows)==28
    selected=[r for r in rows if (r["ticker"],r["ref"]) in SAMPLE];assert len(selected)==7
    with ThreadPoolExecutor(max_workers=2) as pool:probes=list(pool.map(probe,selected))
    print("ORIGINAL_RECOVERY "+json.dumps({"archives":archives,"probes":probes},sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main()
