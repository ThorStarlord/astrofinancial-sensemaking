"""Inspect delivered original filing archives without redistributing raw documents."""
import hashlib,io,json,zipfile,re,subprocess,tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def tag(t):return t.rsplit("}",1)[-1]
def schema(b):
    try:
        if len(b)>25_000_000 or b"<!ENTITY" in b.upper() or b"<!DOCTYPE" in b.upper():return {"status":"bound_or_dtd"}
        root=ET.fromstring(b);children=list(root);tags={}
        for e in root.iter():tags[tag(e.tag)]=tags.get(tag(e.tag),0)+1
        # record only identity-like small text fields; no names, addresses or monetary rows
        keys={"CodigoCVM","CNPJ","DataReferencia","Versao","NumeroVersao","CodigoTipoFormulario","CodigoCompanhia","DataEntrega","NumeroProtocolo","NumeroSequencialDocumento"}
        fields={tag(e.tag):e.text.strip()[:100] for e in root.iter() if tag(e.tag) in keys and e.text and not list(e)}
        return {"root":tag(root.tag),"tags":dict(sorted(tags.items(),key=lambda x:(-x[1],x[0]))[:45]),"identity_fields":fields}
    except ET.ParseError:return {"status":"not_xml"}
def member(z,i):
    if i.file_size>40_000_000 or i.flag_bits&1:return {"disposition":"size_or_encrypted"}
    b=z.read(i);out={"bytes":len(b),"sha256":sha(b)}
    if zipfile.is_zipfile(io.BytesIO(b)):
        with zipfile.ZipFile(io.BytesIO(b)) as inner:
            out.update(format="zip",member_count=len(inner.infolist()),members=[{"name":x.filename[:160],"size":x.file_size,"encrypted":bool(x.flag_bits&1)} for x in inner.infolist()[:75]])
            # Inspect readable XML structure only, no proprietary format decryption.
            out["xml_schemas"]={}
            for x in inner.infolist():
                if x.filename.lower().endswith(".xml") and x.file_size<25_000_000 and not x.flag_bits&1:
                    out["xml_schemas"][x.filename[:160]]=schema(inner.read(x))
                    if len(out["xml_schemas"])>=15:break
    elif b.startswith(b"%PDF-"):
        out.update(format="pdf",eof_marker=b"%%EOF" in b[-4096:])
        # PDF text is only a triage signal; no financial amount is accepted without scope/page verification.
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"doc.pdf";p.write_bytes(b)
            try:
                proc=subprocess.run(["pdfinfo",str(p)],capture_output=True,timeout=25)
                out["pdfinfo_ok"]=proc.returncode==0
                mt=re.search(rb"Pages:\s+(\d+)",proc.stdout);out["pages"]=int(mt.group(1)) if mt else None
                if proc.returncode==0:
                    proc=subprocess.run(["pdftotext","-layout","-enc","UTF-8",str(p),"-"],capture_output=True,timeout=45)
                    text=proc.stdout.decode("utf-8","replace")
                    pages=text.split("\f")
                    out["pdftotext_ok"]=proc.returncode==0
                    out["consolidated_dre_candidate_pages"]=[i+1 for i,p in enumerate(pages) if re.search(r"consolidad[oa]",p,re.I) and re.search(r"(demonstra.{0,5}o.{0,12}(do )?resultado|resultado bruto|receitas? (da |de )?intermedia)",p,re.I)][:30]
                    out["text_chars"]=len(text)
            except (FileNotFoundError,subprocess.TimeoutExpired) as e:out["pdf_triage"]=type(e).__name__
    elif i.filename.lower().endswith(".xml"):out.update(format="xml",schema=schema(b))
    else:out.update(format="opaque",prefix_hex=b[:8].hex())
    return out
def inspect(r):
    out={k:r[k] for k in ("ticker","ref","id_doc","request_url")}
    try:
        with urlopen(Request(r["request_url"],headers={"User-Agent":"Public research/1.0"}),timeout=45) as h:b=h.read(30_000_001);out["status"]=h.status
        out.update(bytes=len(b),sha256=sha(b),matches_prior_delivery=sha(b)==r["sha256"])
        if len(b)>30_000_000 or not zipfile.is_zipfile(io.BytesIO(b)):out["disposition"]="not_delivered_zip";return out
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            out["members"]={i.filename:member(z,i) for i in z.infolist() if not i.is_dir() and i.file_size<=40_000_000}
        out["disposition"]="structure_inspected_not_original_fields_qualified"
    except Exception as e:out.update(disposition="unavailable",error=type(e).__name__+": "+str(e)[:180])
    return out
def main():
    r=json.loads((ROOT/"original-recovery.json").read_text())
    rows=[x for x in r["probes"] if x.get("format")=="zip"];assert len(rows)==3
    with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(inspect,rows))
    print("DOCUMENT_INSPECTION "+json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main()
