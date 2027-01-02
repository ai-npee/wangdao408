"""Insert one still-separate LaTeX sheet into a byte-prefix-preserved PDF revision."""
from __future__ import annotations
import argparse, hashlib, json, shutil
from pathlib import Path
import fitz
from pypdf import PdfReader
from pypdf.generic import ByteStringObject, TextStringObject

def source_digest(path: Path) -> str:
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def raw_rules(label_node):
    p=label_node.get_object()
    rows=p.get("/Nums",[])
    out={}
    if len(rows)%2: raise ValueError("Incomplete original page-label number tree.")
    for r,d in zip(rows[::2],rows[1::2]):
        k=int(r)
        if k in out:raise ValueError("Duplicate page-label range start")
        out[k]=d.get_object()
    for kid in p.get("/Kids",[]):
        sub=raw_rules(kid)
        if set(out)&set(sub):raise ValueError("Overlapping PDF page-label subtrees")
        out |= sub
    return out

def label_prefix(v):
    if isinstance(v,ByteStringObject):return bytes(v)
    if isinstance(v,TextStringObject):
        try: return v.get_original_bytes()
        except Exception: return bytes.fromhex("FEFF")+str(v).encode("utf-16be")
    return bytes.fromhex("FEFF")+str(v).encode("utf-16be")

def label_rule(d):
    unknown=set(d)-{"/P","/S","/St"}
    if unknown: raise ValueError(f"Unsupported nonstandard label rule keys: {unknown}")
    s=str(d["/S"]) if "/S" in d else ""
    if s not in ("","/D","/R","/r","/A","/a"):
        raise ValueError(f"Unsupported original page-label style {s!r}")
    n=int(d["/St"]) if "/St" in d else None
    p=label_prefix(d["/P"]) if "/P" in d else None
    return s,n,p

def shifted_rule_pdf(reader, n, i, new_label):
    old=reader.root_object.get("/PageLabels")
    tab={k:label_rule(v) for k,v in raw_rules(old).items()} if old is not None else {}
    if not tab:tab={0:("/D",None,None)}
    if min(tab)!=0 or max(tab)>=n:
        raise ValueError("Original page-label starts are invalid")
    out={k+(k>=i):v for k,v in tab.items()}
    out[i]=("",None,bytes.fromhex("FEFF")+new_label.encode("utf-16be"))
    if i<n and i not in tab:
        k=max(x for x in tab if x<=i)
        s,start,prefix=tab[k]
        out[i+1]=(s,(start or 1)+i-k if s else None,prefix)
    def pdfdict(d):
        s,n,p=d
        words=[]
        if s:words.extend(("/S",s))
        if n is not None:
            if n<1:raise ValueError("Page-label numerals start at 1 or greater")
            words.extend(("/St",str(n)))
        if p is not None:words.extend(("/P","<"+p.hex().upper()+">"))
        return "<< "+" ".join(words)+" >>"
    return "<< /Nums [ "+" ".join(f"{k} {pdfdict(v)}" for k,v in sorted(out.items()))+" ] >>"

def page_xrefs(r): return [(p.indirect_reference.idnum,p.indirect_reference.generation) for p in r.pages]

def add_one(source,companion,output,expected_sha,info_physical,label="开源信息与交流"):
    source=Path(source).resolve(strict=True);companion=Path(companion).resolve(strict=True)
    output=Path(output).resolve()
    if output in (source,companion) or output.exists():
        raise ValueError("Output must be a new file, never a release or original source path.")
    if source_digest(source)!=expected_sha: raise ValueError("Source has a different PDF SHA-256.")
    r=PdfReader(source,strict=True)
    if r.is_encrypted or "/AcroForm" in r.root_object or "/DSS" in r.root_object:
        raise ValueError("Encrypted/form-bearing/signed books require a separate workflow.")
    n=len(r.pages); i=info_physical-1
    if not 0<i<=n: raise ValueError("The insertion must use a confirmed physical position after the original first page.")
    oldx=page_xrefs(r); lbl=r.page_labels
    with source.open("rb") as infile, output.open("xb") as outfile:
        shutil.copyfileobj(infile,outfile,1<<20)
    with fitz.open(companion) as leaf, fitz.open(output) as d:
        if len(leaf)!=1 or leaf.is_encrypted or not d.can_save_incrementally():
            raise ValueError("Need exactly one unencrypted companion and an incrementally writable cloned source.")
        prev=d[i if i<n else n-1]; q=leaf[0]
        if prev.rotation or q.rotation:
            raise ValueError("This verified recipe only handles unrotated front, body and assembled rear leaves.")
        for box in ("mediabox","cropbox"):
            a=list(getattr(prev,box)); b=list(getattr(q,box))
            if any(abs(x-y)>.04 for x,y in zip(a,b)):
                raise ValueError(f"Companion paper format does not match original {box}: {b} vs {a}")
        boxes=(fitz.Rect(prev.mediabox),fitz.Rect(prev.cropbox))
        link_pre=[z for z in q.get_links()]
        if len(link_pre)!=3 or any(z.get("kind")!=fitz.LINK_URI for z in link_pre):
            raise ValueError("Companion must carry the repository URL, the QQ join URL, and the clickable QR code.")
        d.insert_pdf(leaf,from_page=0,to_page=0,start_at=i,links=True,annots=True,widgets=False)
        newp=d[i]
        newp.set_mediabox(boxes[0]); newp.set_cropbox(boxes[1])
        d.xref_set_key(d.pdf_catalog(),"PageLabels",shifted_rule_pdf(r,n,i,label))
        if not d.can_save_incrementally():raise ValueError("The in-memory insertion would force a rewrite.")
        d.saveIncr()
    with source.open("rb") as origin, output.open("rb") as candidate:
        while chunk:=origin.read(1<<20):
            if candidate.read(len(chunk))!=chunk:raise IOError("Original PDF byte prefix was rewritten.")
    final=PdfReader(output,strict=True)
    if page_xrefs(final)[:i]+page_xrefs(final)[i+1:]!=oldx:
        raise ValueError("Unacceptable change to previously published page objects.")
    if final.page_labels!=lbl[:i]+[label]+lbl[i:]:
        raise ValueError("Unexpected change to the effective labels of old pages.")
    if dict(final.metadata or {})!=dict(r.metadata or {}):
        raise ValueError("Unexpected change to published title/author/metadata.")
    if source_digest(source)!=expected_sha:
        raise IOError("Original source on disk changed.")
    return dict(source=str(source),source_sha=expected_sha,instance=str(output),instance_sha=source_digest(output),
                new_page=info_physical,original_pages=n,result_pages=len(final.pages),original_entire_PDF_prefix=True,
                original_page_xrefs_preserved=n,old_printed_labels_unchanged=n,info_page_xref=page_xrefs(final)[i][0],
                document_info_identical=True,engine='PyMuPDF copy-on-write incremental')

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--input",required=True,type=Path);a.add_argument("--sheet",required=True,type=Path)
    a.add_argument("--output",required=True,type=Path);a.add_argument("--input-sha",required=True)
    q=a.add_mutually_exclusive_group(required=True)
    q.add_argument("--info-physical",type=int)
    q.add_argument("--position",choices=("append","before-final"))
    p=a.parse_args()
    index=p.info_physical
    if index is None:
        n=len(PdfReader(p.input,strict=True).pages)
        index=n+(p.position=="append")
    print(json.dumps(add_one(p.input,p.sheet,p.output,p.input_sha.lower(),index),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
