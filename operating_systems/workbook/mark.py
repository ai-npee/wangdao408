"""Attach zero-ink semantic role markers to the original OS source without changing any source bytes.
Run from this volume root. --sections 1 marks the first exercise section for the native/workbook proof.
Without --sections this marks every exercise section. Removing only marked lines recovers every original file.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MARK=re.compile(rb'^\\WD(?:Question|Answer|AnswerKey)(?:Begin|End)[^\r\n]*% WD-SEM\r?\n', re.M)
BASE=ROOT/'pages'
def strip_markers(b): return MARK.sub(b'',b)
def digest(b): return hashlib.sha256(b).hexdigest()
def plan():
    files=sorted(BASE.glob('pages-*.tex'))
    lines=[]; locations=[]; original={}
    for f in files:
        b=strip_markers(f.read_bytes())
        original[f]=b
        for i,l in enumerate(b.decode('utf-8').splitlines(keepends=True),1):
            lines.append(l); locations.append((f,i))
    # All originals are CRLF and command boundaries are at the beginning of a line.
    chapter=section=0; ch_title=sec_title=group=phase=None
    groups=collections.Counter(); roles=[]; key_spans=[]; open_key=None; open_role=None
    kindmap={'单项选择题':'choice','综合应用题':'written'}
    open_wrappers=[]; pending_wrapper=None
    def close_role(i):
        nonlocal open_role
        if open_role:
            open_role['end']=i
            assert i>open_role['start'],open_role
            open_role=None
    def close_key(i):
        nonlocal open_key
        if open_key:
            key_spans.append((open_key[0],i,open_key[1]))
            open_key=None
    for i,l in enumerate(lines):
        # The four wrappers which start immediately before a new question must stay with that question.
        if l.startswith(r'\begin{ospairexercise}') and i+1<len(lines) and lines[i+1].startswith(r'\bookquestion{'):
            close_role(i)
            pending_wrapper=i
        m=re.match(r'\\(bookchapter|booksection|osfootnotelevelsection|booksubsection|bookgroup|osproblemgroup|osplainquestiongroup)(?:\[[^\]]*\])?\{([^}]+)\}',l)
        if m:
            h,t=m.groups()
            close_role(i)
            if h=='bookchapter':
                close_key(i);chapter+=1;section=0;ch_title=t;phase=None
            elif h in ('booksection','osfootnotelevelsection'):
                close_key(i);section+=1;sec_title=t;phase=None
            elif h=='booksubsection':
                close_key(i)
                phase='Q' if t=='本节习题精选' else 'A' if t=='答案与解析' else None
                if phase=='A':open_key=(i,f'os.ch{chapter:02d}.s{section:02d}')
            elif h in ('bookgroup','osproblemgroup','osplainquestiongroup') and phase in ('Q','A'):
                assert t in kindmap,(locations[i],t)
                group=t
        elif re.match(r'\\end\{os(?:questions|answers)\}',l):
            close_role(i)
        m=re.match(r'\\(bookquestion|osanswer|oskeepanswer)\{',l)
        if m:
            role='Q' if m[1]=='bookquestion' else 'A'
            assert phase==role and group in kindmap,(locations[i],phase,group)
            start=pending_wrapper if pending_wrapper is not None else i
            pending_wrapper=None
            close_role(start)
            kind=kindmap[group]
            pair=(chapter,section,kind,role);groups[pair]+=1
            n=groups[pair]
            key=f'os.ch{chapter:02d}.s{section:02d}.{kind}.{n:03d}'
            # Original anchor identity is retained independently of the stable semantic ID.
            label=re.search(r'\\label\{((?:ex|ans):[^}]+)\}',l)
            open_role=dict(role=role,key=key,type=kind,number=n,start=start,cmd=i,
                chapter=chapter,section=section,chapter_title=ch_title,section_title=sec_title,
                group=group,label=label[1] if label else None)
            roles.append(open_role)
    close_role(len(lines));close_key(len(lines))
    for r in roles:
        if not r['label']:
            label=re.search(r'\\label\{((?:ex|ans):[^}]+)\}', ''.join(lines[r['start']:r['end']]))
            if label:r['label']=label[1]
    q={r['key']:r for r in roles if r['role']=='Q'};a={r['key']:r for r in roles if r['role']=='A'}
    assert len(q)==len(a)==760 and q.keys()==a.keys(),(len(q),len(a),q.keys()-a.keys())
    for k,qr in q.items():
        ar=a[k]
        if ar['label'] and qr['label']:assert ar['label'][4:]==qr['label'][3:],(k,qr['label'],ar['label'])
    assert collections.Counter(r['type'] for r in q.values())=={'choice':650,'written':110}
    return files,lines,locations,original,roles,key_spans
def emit(limit=None):
    files,lines,loc,original,roles,keys=plan()
    section_ids=list(dict.fromkeys((r['chapter'],r['section']) for r in roles))
    chosen=set(section_ids[:limit] if limit else section_ids)
    events=collections.defaultdict(list)
    def add(i,order,line):events[i].append((order,line+'% WD-SEM\r\n'))
    rs=[]
    for r in roles:
        if (r['chapter'],r['section']) not in chosen:continue
        role='Question' if r['role']=='Q' else 'Answer'
        add(r['start'],3,f'\\WD{role}Begin{{{r["key"]}}}{{{r["type"]}}}')
        add(r['end'],0,f'\\WD{role}End')
        rs.append({k:v for k,v in r.items() if k not in ('start','end','cmd')}|{
            'start_file':loc[r['start']][0].name,'start_line':loc[r['start']][1],
            'end_file':loc[r['end']-1][0].name,'end_line':loc[r['end']-1][1]})
    for start,end,key in keys:
        m=re.fullmatch(r'os.ch(\d+).s(\d+)',key)
        if (int(m[1]),int(m[2])) in chosen:
            add(start,2,f'\\WDAnswerKeyBegin{{{key}}}')
            add(end,1,r'\WDAnswerKeyEnd')
    out=collections.defaultdict(list)
    for i,l in enumerate(lines):
        f,_=loc[i]
        out[f].extend(x[1] for x in sorted(events[i]))
        out[f].append(l)
    out[files[-1]].extend(x[1] for x in sorted(events[len(lines)]))
    changed=0
    for f in files:
        b=''.join(out[f]).encode('utf8')
        assert strip_markers(b)==original[f],f
        if f.read_bytes()!=b:
            f.write_bytes(b);changed+=1
    sha={f.name:digest(b) for f,b in original.items()}
    report=dict(version=1,sections=len(chosen),questions=sum(r['role']=='Q' for r in rs),
                answers=sum(r['role']=='A' for r in rs),original_files=sha,roles=rs)
    (ROOT/'workbook'/'semantic-ledger.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    main=ROOT/'main.tex';b=main.read_bytes()
    marker=b'\\usepackage{wdbook-semantics}% WD-SEM\r\n'
    if marker not in b:
        b=b.replace(b'\\begin{document}\r\n',marker+b'\\begin{document}\r\n',1)
        assert marker in b
        main.write_bytes(b)
    print(f'Q={report["questions"]} A={report["answers"]} sections={len(chosen)} changed={changed} originals_verified={len(sha)}')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sections',type=int);args=p.parse_args();emit(args.sections)
