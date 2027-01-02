"""One-command native + question-only Wangdao 408 compiler.

Only text roles inside annotated native pages are admitted by per-book exporters.
All eight PDF outputs are staged and checked before the destination is populated.
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, hashlib, json, os, re, shutil
import subprocess, sys, tempfile, uuid
from pathlib import Path
from xml.sax.saxutils import escape
import fitz

ROOT=Path(__file__).resolve().parent
BOOKS={
 "data_structures": ("data-structures.tex","数据结构","ds",641,164,421),
 "networking": ("book.tex","计算机网络","net",564,79,314),
 "operating_systems": ("main.tex","操作系统","os",650,110,381),
 "organization": ("organization.tex","计算机组成原理","org",604,79,351),
}
def sha(path):
 with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def checked(cmd,cwd,env,log):
 proc=subprocess.run([str(c) for c in cmd],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 Path(log).write_bytes(proc.stdout)
 if proc.returncode:
  raise RuntimeError(f"{cmd[0]} failed ({proc.returncode}); {log}\n"+proc.stdout[-3500:].decode("utf-8","replace"))
 return proc.stdout
def compile_tex(entry,cwd,out,env,minimum=2):
 out.mkdir(parents=True,exist_ok=True)
 for i in range(1,5):
  checked(["xelatex","-no-shell-escape","-halt-on-error","-file-line-error","-interaction=nonstopmode","-recorder",f"-output-directory={out}",entry],cwd,env,out/f"pass-{i}.txt")
  log=(out/(Path(entry).stem+".log")).read_text(encoding="utf-8",errors="replace")
  if "Missing character:" in log:raise RuntimeError(f"Missing glyphs in {out}")
  if i>=minimum and not re.search(r"Rerun to get|Please rerun LaTeX|Label\(s\) may have changed",log):break
 else:
  if re.search(r"Rerun to get|Please rerun LaTeX|Label\(s\) may have changed",log):raise RuntimeError(f"Unstable references in {out}")
 pdf=out/(Path(entry).stem+".pdf")
 if not pdf.is_file():raise RuntimeError(f"Missing compiled PDF {pdf}")
 return pdf,log,i
def role_sets(book,mode):
 entry,title,abbr,nchoice,nwritten,np=BOOKS[book]
 pages=ROOT/book/"pages"
 source="\n".join(f.read_text(encoding="utf-8-sig") for f in sorted(pages.glob("pages-*.tex")))
 # Allow both equivalent source forms, forbid count equality with mismatched keys.
 def scan(role,cmd):
  a=re.findall(r"\\WD"+cmd+r"Begin\{([^{}]+)\}\{([^{}]+)\}",source)
  b=re.findall(r"\\begin\{"+role+r"\}\{([^{}]+)\}\{([^{}]+)\}",source)
  return a+b
 q=scan("question","Question");a=scan("answer","Answer")
 if len(q)!=nchoice+nwritten or len(a)!=len(q) or len(set(q))!=len(q) or len({k for k,t in q})!=len(q) or set(q)!=set(a):
  raise ValueError(f"{book}: incomplete/mismatched role pairs {len(q)}/{len(a)}; expected {nchoice+nwritten}")
 for k,t in q:
  if not re.fullmatch(fr"{abbr}\.ch\d{{2}}\.s\d{{2}}\.(?:choice|multi|fill|short|written|design)\.\d{{3}}",k) or k.split(".")[-2]!=t:
   raise ValueError(f"{book}: wrong stable key {k}/{t}")
 if sum(t in ("choice","multi") for k,t in q)!=nchoice or sum(t=="written" for k,t in q)!=nwritten:
  raise ValueError(f"{book}: actual choice/written counts disagree with baseline")
 if mode in ("all","workbook"):
  generated=ROOT/book/"workbook"/"workbook-content.tex"
  data=generated.read_text(encoding="utf-8-sig")
  items=re.findall(r"\\begin\{wbproblem\}\{([^{}]+)\}\{([^{}]+)\}",data)
  native_counts={"data_structures":(8,30,30,57),"networking":(6,28,28,44),"operating_systems":(5,16,16,28),"organization":(7,27,27,43)}
  actual=tuple(len(re.findall(r"\\WBNative"+suffix+r"\{",data)) for suffix in ("Chapter","Section","Selected","Group"))
  if actual!=native_counts[book]:raise ValueError(f"{book}: native headings {actual} must equal real original {native_counts[book]}")
  if len(items)!=len(q) or set(items)!=set(q) or len(set(items))!=len(items):
   raise ValueError(f"{book}: workbook export key set differs from native")
  if re.search(r"\\(?:WDAnswer\w*|bookanswer|organswer|oskeepanswer|osanswer|orgsolution)\b|\\begin\{answer(?:key)?\}",data):
   raise ValueError(f"{book}: rejected answer material in generated question-only source")
 return dict(q)
def take_group(s,i):
 while i<len(s) and s[i].isspace():i+=1
 if i>=len(s) or s[i]!="{":raise ValueError("missing group")
 start=i+1;depth=1;i+=1
 while i<len(s):
  if s[i]=="\\":i+=2;continue
  if s[i]=="{":depth+=1
  elif s[i]=="}":
   depth-=1
   if not depth:return s[start:i],i+1
  i+=1
 raise ValueError("unclosed group")
def native_ref_file(aux,out):
 text=aux.read_text(encoding="utf-8",errors="strict")
 rows=[]
 for m in re.finditer(r"\\newlabel\s*",text):
  try:k,z=take_group(text,m.end());v,z=take_group(text,z);value,z=take_group(v,0)
  except ValueError:continue
  if not re.fullmatch(r"[A-Za-z0-9:._/-]+",k):continue
  if value.strip():rows.append(r"\WDSetNativeRef{"+k+"}{"+value+"}")
 out.write_text("\n".join(rows)+"\n",encoding="utf-8")
 return len(rows)
def info_merge(body,sheet,out,run):
 checked([sys.executable,ROOT/"project-info"/"insert-one-page.py","--input",body,"--sheet",sheet,"--output",out,"--input-sha",sha(body),"--info-physical","2"],ROOT,os.environ.copy(),run/"insertion.json")
 return out
def compare_pdfs(a,b):
 """Compare existing published/native rebuilt PDF, excluding byte-level date metadata."""
 with fitz.open(a) as old,fitz.open(b) as new:
  if len(old)!=len(new):raise ValueError(f"Native physical page count changed: {a}: {len(old)}→{len(new)}")
  mismatch=[]
  for i,(p,q) in enumerate(zip(old,new),1):
   if p.get_text()!=q.get_text() or p.get_pixmap(alpha=False).samples!=q.get_pixmap(alpha=False).samples:
    mismatch.append(i)
  if mismatch:raise ValueError(f"Native visual/text regression: {a}, pages {mismatch}")
  if old.get_toc()!=new.get_toc():raise ValueError(f"Native bookmark regression: {a}")
  def normalized(page):
   return [(z.get("kind"),str(z.get("from")),z.get("nameddest"),z.get("page"),z.get("uri"),str(z.get("to"))) for z in page.get_links()]
  for i,(p,q) in enumerate(zip(old,new),1):
   if normalized(p)!=normalized(q):raise ValueError(f"Native link regression {a}, page {i}")
  return len(old)
def verify_native_slots(d,names,expected,baselines=None):
 """Verify each semantic placement has an actual full-width native bracket pair.
 Ordinary function parentheses are not counted because only named slot anchors are accepted.
 """
 slots={k:v for k,v in names.items() if re.fullmatch(r"wb\.slot\.\d+",k)}
 if set(slots)!={f"wb.slot.{i}" for i in range(1,expected+1)}:
  raise ValueError(f"Native slot anchor set {len(slots)} != {expected}")
 bypage={}
 for k,v in slots.items():bypage.setdefault(v["page"],[]).append((k,v))
 for pg,entries in bypage.items():
  page=d[pg];chars=[c for b in page.get_text("rawdict")["blocks"] for l in b.get("lines",[]) for span in l["spans"] for c in span.get("chars",[])]
  for k,v in entries:
   x,y=v["to"];y=page.rect.height-y
   i=int(k.rsplit(".",1)[1])
   def same_line(c):
    delta=c["origin"][1]-y
    if baselines is not None:return abs(delta-baselines[i])<.5
    return 4<delta<=22
   left=[c for c in chars if c["c"]=="（" and abs(c["origin"][0]-x)<.75 and same_line(c)]
   if len(left)!=1:raise ValueError(f"{k}: no unique actual left native bracket on page {pg+1} (got {len(left)})")
   a=left[0];w=a["bbox"][2]-a["bbox"][0]
   right=[c for c in chars if c["c"]=="）" and abs(c["origin"][1]-a["origin"][1])<.35 and abs((c["origin"][0]-a["origin"][0])-2*w)<.85]
   if len(right)!=1:raise ValueError(f"{k}: no actual right native bracket with full-em blank on page {pg+1}")
   b=right[0]
   ink=[c for c in chars if abs(c["origin"][1]-a["origin"][1])<.35 and a["origin"][0]+w-.15<c["origin"][0]<b["origin"][0]-.15 and c["c"].strip()]
   if ink:raise ValueError(f"{k}: the expected native answer gap is not blank")
 return len(slots)

def verify_pdf(path,keys=None,expected_pages=None,expected_choice_slots=None,slot_baselines=None):
 with fitz.open(path) as d:
  if expected_pages is not None and len(d)!=expected_pages:raise ValueError(f"{path}: {len(d)} pages vs {expected_pages}")
  names=d.resolve_names();wanted={"wb."+k for k in (keys or {})}
  if keys is not None:
   actual={k for k in names if re.fullmatch(r"wb\.(?:ds|net|os|org)\.ch\d{2}\.s\d{2}\.(?:choice|multi|fill|short|written|design)\.\d{3}",k)}
   if actual!=wanted:raise ValueError(f"{path}: named question anchors missing={sorted(wanted-actual)[:8]} extra={sorted(actual-wanted)[:8]}")
  urls={z.get("uri") for z in d[1].get_links() if z.get("kind")==fitz.LINK_URI}
  if urls!={"https://github.com/ai-npee/wangdao408","https://qm.qq.com/q/saxNRxmHaC"} or len(d[1].get_links())!=3:
   raise ValueError(f"{path}: missing correct info links")
  if "496182293" not in d[1].get_text():raise ValueError(f"{path}: wrong group")
  if keys is not None:
   for p in d:
    if "[原书引用]" in p.get_text():raise ValueError(f"{path}: unresolved source reference on page {p.number+1}")
   problems=len(actual)
   from collections import Counter
   placements=Counter(names[k]["page"] for k in actual)
   if placements and max(placements.values())>3:raise ValueError(f"{path}: over three question starts on one page")
   slots=verify_native_slots(d,names,expected_choice_slots,slot_baselines) if expected_choice_slots is not None else None
  else:problems=None;slots=None;placements={}
  invalid=[]
  for page in d:
   for z in page.get_links():
    if z.get("kind") in (fitz.LINK_GOTO,fitz.LINK_NAMED):
     if not 0<=z.get("page",-1)<len(d):invalid.append((page.number+1,z))
     if z.get("kind")==fitz.LINK_NAMED and z.get("nameddest") not in names:invalid.append((page.number+1,z))
  if invalid:raise ValueError(f"{path}: broken internal links {len(invalid)}")
  return {"pages":len(d),"question_anchors":problems,"choice_slots":slots,"max_question_starts_in_page":max(placements.values(),default=0),"bookmarks":len(d.get_toc()),"named_targets":len(names),"links":sum(len(p.get_links()) for p in d),"sha256":sha(path)}
def freeze_native_inputs(body,cwd,run):
 """Bind real FLS project inputs before reusing a completed native compilation."""
 fls=body.with_suffix(".fls")
 records={}
 for row in fls.read_text(encoding="utf-8",errors="replace").splitlines():
  if not row.startswith("INPUT "):continue
  f=Path(row[6:])
  if not f.is_absolute():f=cwd/f
  f=f.resolve()
  try:rel=f.relative_to(ROOT)
  except ValueError:continue
  if rel.parts[0]=="build":continue
  if f.is_file():
   if f.stat().st_mtime_ns>body.stat().st_mtime_ns:
    raise ValueError(f"Native input changed after compilation; no resume: {rel}")
   records[rel.as_posix()]=sha(f)
 if not records:raise ValueError("Cannot resume without project source records")
 path=run/"native-input-freeze.json"
 proof={"pdf_sha256":sha(body),"inputs":records}
 if path.is_file() and json.loads(path.read_text(encoding="utf-8"))!=proof:
  raise ValueError("Native input freeze changed; no resume")
 path.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf-8")
 return proof

def book_job(book,mode,run,sheet,env,baseline,resume=False):
 entry,title,abbr,choice,written,pages=BOOKS[book];cwd=ROOT/book;stage=run/book
 if resume:
  if not stage.is_dir():raise ValueError(f"Resume stage missing: {stage}")
  retry=stage/("retry-"+uuid.uuid4().hex[:8]);retry.mkdir()
 else:
  stage.mkdir();retry=stage
 if mode in ("workbook","all"):
  checked([sys.executable,"workbook/export.py"],cwd,env,stage/"export.log")
 keys=role_sets(book,mode)
 if resume:
  body=stage/"native"/(Path(entry).stem+".pdf")
  if not body.is_file():raise ValueError(f"Resume native body missing: {body}")
  log=body.with_suffix(".log").read_text(encoding="utf-8",errors="replace")
  passes=len(list((stage/"native").glob("pass-*.txt")))
  freeze_native_inputs(body,cwd,stage)
 else:
  body,log,passes=compile_tex(entry,cwd,stage/"native",env,minimum=3)
  freeze_native_inputs(body,cwd,stage)
 if f"WDSEM|TOTAL|Q={len(keys)}|A={len(keys)}" not in log.replace("\r","").replace("\n",""):
  raise ValueError(f"{book}: missing TeX role total")
 results=[]
 if mode in ("all","book"):
  target=stage/("王道"+title+".pdf")
  if resume and target.is_file():
   # Preserve the first verified ordinary build, including the info-page insertion receipt.
   pass
  else:info_merge(body,sheet,target,stage)
  receipt=verify_pdf(target,expected_pages=pages)
  if baseline:
   base=Path(baseline)/f"{title}.pdf"
   if not base.exists():base=Path(baseline)/f"王道{title}.pdf"
   receipt["baseline_visual_pages"]=compare_pdfs(base,target)
  receipt.update({"book":book,"mode":"book","file":str(target),"compile_passes":passes})
  results.append(receipt)
 if mode in ("all","workbook"):
  pre=(cwd/entry).read_text(encoding="utf-8-sig").split(r"\begin{document}",1)[0]
  if not pre or r"\documentclass" not in pre:raise ValueError(f"Invalid native driver {book}")
  refs=retry/"native-references.tex"
  number_of_refs=native_ref_file(body.with_suffix(".aux"),refs)
  adapter=cwd/"workbook"/"adapter.sty"
  if not adapter.is_file():raise ValueError(f"Missing workbook adapter {adapter}")
  driver=retry/"workbook-main.tex"
  driver.write_text("\\def\\WDWorkbookMode{1}\n"+pre+
   "\n\\usepackage{wdbook-workbook}\n\\usepackage{workbook/adapter}\n"+
   r"\input{"+refs.as_posix()+"}\n"+
   r"\begin{document}"+"\n"+
   r"\WDWorkbookCover"+"\n"+r"\WBTableOfContents"+"\n"+r"\WDWorkbookStart"+"\n"+
   r"\input{workbook/workbook-content.tex}"+"\n"+
   r"\end{document}"+"\n",encoding="utf-8")
  wb,wb_log,wp=compile_tex(driver,cwd,retry/"workbook",env,minimum=3)
  if f"WB: total-problems={len(keys)}" not in wb_log:raise ValueError(f"{book}: queue total differs")
  with fitz.open(wb) as wbdoc,fitz.open(body) as native:
   if wbdoc[0].get_text()!=native[0].get_text() or wbdoc[0].get_pixmap(alpha=False).samples!=native[0].get_pixmap(alpha=False).samples:
    raise ValueError(f"{book}: native cover changed; do not invent a workbook cover")
  target=retry/("[做题本] 王道"+title+".pdf")
  info_merge(wb,sheet,target,retry/"workbook")
  expected_choice_slots=len(re.findall(r"\\WDChoiceBox\b",(cwd/"workbook"/"workbook-content.tex").read_text(encoding="utf-8-sig")))
  if any(t in ("choice","multi") for t in keys.values()) and expected_choice_slots==0:
   raise ValueError(f"{book}: missing standardized native bracket source")
  if f"WDSLOT|TOTAL|{expected_choice_slots}" not in wb_log.replace("\r","").replace("\n",""):
   raise ValueError(f"{book}: actual native slot log total differs")
  raw_slots=re.findall(r"(?m)^WDSLOT\|(\d+)\|([^|\r\n]+)\|([0-9.]+)pt",wb_log)
  baselines={int(i):float(pt)*72/72.27 for i,k,pt in raw_slots}
  if len(raw_slots)!=expected_choice_slots or set(baselines)!=set(range(1,expected_choice_slots+1)):
   raise ValueError(f"{book}: actual per-slot baseline records missing")
  from collections import Counter
  generated=(cwd/"workbook"/"workbook-content.tex").read_text(encoding="utf-8-sig")
  qblocks=re.findall(r"\\begin\{wbproblem\}\{([^{}]+)\}\{[^{}]+\}\{[^{}]*\}(.*?)\\end\{wbproblem\}",generated,re.S)
  expected_owners={k:len(re.findall(r"\\WDChoiceBox\b",body0)) for k,body0 in qblocks}
  if Counter(k for i,k,pt in raw_slots)!=Counter({k:v for k,v in expected_owners.items() if v}):
   raise ValueError(f"{book}: actual slot owners differ from real question source")
  receipt=verify_pdf(target,keys=keys,expected_choice_slots=expected_choice_slots,slot_baselines=baselines)
  overfull=[float(v) for v in re.findall(r"(?m)^Overfull \\[hv]box \(([0-9.]+)pt",wb_log)]
  if any(v>.1 for v in overfull):
   raise ValueError(f"{book}: unresolved overfull diagnostics {overfull}")
  receipt.update({"book":book,"mode":"workbook","file":str(target),"compile_passes":wp,"native_reference_values":number_of_refs})
  results.append(receipt)
 (retry/"validated-receipts.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
 return results
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--book",choices=["all",*BOOKS],default="all")
 p.add_argument("--mode",choices=["all","book","workbook"],default="all")
 p.add_argument("--font-directory",type=Path)
 p.add_argument("--output-directory",type=Path,default=ROOT/"dist")
 p.add_argument("--baseline-dir",type=Path)
 p.add_argument("--jobs",type=int,default=2)
 p.add_argument("--resume-run",type=Path)
 a=p.parse_args()
 if a.resume_run:
  run=a.resume_run.resolve(strict=True)
  if run.parent!=(ROOT/"build").resolve() or not run.name.startswith("semantic-"):raise ValueError("Resume path must be an existing semantic build folder")
  if a.book=="all":raise ValueError("Resume one explicitly specified frozen volume at a time")
 else:
  run=ROOT/"build"/("semantic-"+uuid.uuid4().hex[:10]);run.mkdir(parents=True)
 e=os.environ.copy();e["PYTHONUTF8"]="1";e["TEXINPUTS"]=".;"
 if a.resume_run:
  sheet=run/"info"/"book-info.pdf"
  if not sheet.is_file():raise ValueError("Resume info sheet missing")
 else:sheet,_,_=compile_tex("book-info.tex",ROOT/"project-info",run/"info",e)
 fonts=a.font_directory or (Path(e["WD_FONT_DIRECTORY"]) if e.get("WD_FONT_DIRECTORY") else ROOT/"build-fonts")
 if fonts.is_dir():
  fonts=fonts.resolve()
  for f in ("Serif","Mono"):
   for var in ("Regular","Bold","Italic","BoldItalic"):
    if not (fonts/f"Liberation{f}-{var}.ttf").is_file():raise ValueError(f"Missing Liberation Fonts: {f}-{var}")
  fc=run/"font-cache";fc.mkdir(exist_ok=True)
  conf=run/"fontconfig.xml"
  sf=Path(e.get("SystemRoot","C:/Windows"))/"Fonts"
  font_xml=f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{escape(fonts.as_posix())}</dir><dir>{escape(sf.as_posix())}</dir><cachedir>{escape(fc.as_posix())}</cachedir></fontconfig>'
  if a.resume_run:
   if not conf.is_file() or conf.read_text(encoding="utf-8")!=font_xml:raise ValueError("Original fontconfig context differs; no resume")
  else:conf.write_text(font_xml,encoding="utf-8")
  e["FONTCONFIG_FILE"]=str(conf)
 for family in ("Liberation Serif","Liberation Mono"):
  raw=checked(["fc-match","-f","%{family}|%{file}",family],ROOT,e,run/((a.book+"-resume-" if a.resume_run else "")+family.replace(" ","-")+".txt")).decode("utf-8").strip()
  actual,file=raw.split("|",1)
  if actual!=family:raise RuntimeError(f"Original family {family} missing. Provide --font-directory containing Liberation TTFs.")
  if fonts.is_dir() and Path(file).resolve().parent!=fonts:raise ValueError(f"Font directory not selected: {raw}")
 e["TEXINPUTS"]=".;../shared;"
 chosen=list(BOOKS) if a.book=="all" else [a.book]
 receipts=[];failures={}
 partial_path=run/("partial-receipts-"+a.book+"-"+uuid.uuid4().hex[:8]+".json" if a.resume_run else "partial-receipts.json")
 with cf.ThreadPoolExecutor(max_workers=max(1,min(a.jobs,4))) as pool:
  tasks={pool.submit(book_job,b,a.mode,run,sheet,e,a.baseline_dir,bool(a.resume_run)):b for b in chosen}
  for fut in cf.as_completed(tasks):
   try:
    for receipt in fut.result():receipts.append(receipt);print(json.dumps(receipt,ensure_ascii=False),flush=True)
   except Exception as err:
    failures[tasks[fut]]=repr(err)
    print(f"{tasks[fut]} failed: {err}",file=sys.stderr,flush=True)
   partial_path.write_text(json.dumps({"verified":receipts,"failures":failures},ensure_ascii=False,indent=2),encoding="utf-8")
 if failures:
  raise RuntimeError(f"Some volumes failed; no final outputs overwritten. Verified stages retained: {partial_path}")
 # All requested builds passed. Stage every file before replacing any existing result.
 out=a.output_directory.resolve()
 out.mkdir(parents=True,exist_ok=True)
 suffix="-"+uuid.uuid4().hex[:8] if a.resume_run else ""
 previous=run/("previous-outputs"+suffix);previous.mkdir()
 staged=run/("ready"+suffix);staged.mkdir()
 for r in receipts:
  src=Path(r["file"]);dest=staged/src.name;shutil.copy2(src,dest)
  if sha(dest)!=r["sha256"]:raise IOError(f"Stage copy mismatch: {src}")
 for src in staged.iterdir():
  dest=out/src.name
  if dest.exists():shutil.copy2(dest,previous/dest.name)
  shutil.copy2(src,dest)
  if sha(dest)!=sha(src):raise IOError(f"Output copy mismatch: {dest}")
 for r in receipts:r["output"]=str(out/Path(r["file"]).name)
 (run/("receipts"+suffix+".json")).write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding="utf-8")
 print(f"Validated {len(receipts)} PDFs. Receipts: {run/('receipts'+suffix+'.json')}")
if __name__=="__main__":main()
