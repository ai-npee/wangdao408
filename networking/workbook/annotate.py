#!/usr/bin/env python3
"""Mark existing networking source without retyping any question or answer.
Native TeX tokens and file bytes are unchanged apart from injectible semantic marks.
Question and answer identity comes from actual exercise-section and type headings.
"""
from pathlib import Path
from bisect import bisect_right
from collections import Counter
import argparse,hashlib,json,re
ROOT=Path(__file__).resolve().parent.parent
PAGES=ROOT/'pages'
MARK=re.compile(r'\\WD(?:Question|Answer)Begin\{net\.ch\d\d\.s\d\d\.(?:choice|written)\.\d{3}\}\{(?:choice|written)\}|\\WD(?:Question|Answer)End(?![A-Za-z@])|\\WDAnswerKeyBegin\{net\.ch\d\d\.s\d\d\}|\\WDAnswerKeyEnd(?![A-Za-z@])|\\WDQuestionFigureBegin\{net\.ch\d\d\.s\d\d\.(?:choice|written)\.\d{3}\}|\\WDQuestionFigureEnd(?![A-Za-z@])')
TRIGGER=re.compile(r'\\(bookchapter|booksection|booksubsection|NetStarSubsection|bookgroup|NetSingleHeading|bookquestion|NetOpenQuestion|setcounter)\b')
def sha(b):return hashlib.sha256(b).hexdigest()
def uncomment(s):
    out=[]
    for line in s.splitlines(keepends=True):
        at=None
        for i,c in enumerate(line):
            if c=='%':
                j=i-1
                while j>=0 and line[j]=='\\':j-=1
                if (i-j-1)%2==0: at=i;break
        if at is None:out.append(line)
        else:out.append(line[:at]+''.join(c if c in '\r\n' else ' ' for c in line[at:]))
    return ''.join(out)
def block(t,start):
    while start<len(t) and t[start].isspace():start+=1
    if start<len(t) and t[start]=='[':
        start=t.index(']',start)+1
        while start<len(t) and t[start].isspace():start+=1
    if start==len(t) or t[start]!='{':return '',start
    st=start+1;dep=1;start+=1
    while start<len(t) and dep:
        if t[start]=='\\':start+=2;continue
        if t[start]=='{':dep+=1
        if t[start]=='}':dep-=1
        start+=1
    assert dep==0, "unbalanced heading parameter"
    return t[st:start-1],start
def stable(ch,sec,kind,number):return f'net.ch{ch:02}.s{sec:02}.{kind}.{number:03}'
def sectionkey(ch,sec):return f'net.ch{ch:02}.s{sec:02}'
def run(only=None,write=False):
    files=sorted(PAGES.glob('pages-*.tex'))
    assert len(files)==303
    raw={f:f.read_bytes() for f in files}
    original={f:MARK.sub('',b.decode('utf-8')) for f,b in raw.items()}
    offsets=[];chunks=[];point=0
    for f in files:
        offsets.append(point);s=original[f];chunks.append(s)
        point+=len(s)
        # Introduce a synthetic newline only if an original file lacked one.
        if not s.endswith(('\n','\r')):chunks.append('\n');point+=1
    src=''.join(chunks);clean=uncomment(src)
    edits={f:[] for f in files};questions={};answers={};chapter_names={};section_names={};keys=[];counters=Counter()
    ch=sec=0;mode='body';kind=None;active=None;ak=None
    def locate(pt):
        i=min(len(files)-1,bisect_right(offsets,pt)-1)
        return files[i],min(pt-offsets[i],len(original[files[i]]))
    def selected(ch,sec):return only is None or (ch,sec)==only
    def insert(pt,txt):
        f,j=locate(pt);edits[f].append((j,txt))
    def close(pt):
        nonlocal active
        if active:
            cat,key,pc,ps=active
            record=(questions if cat=='q' else answers)[key]
            # Original p25 placed two consecutive questions together in a minipage
            # with Q36's figure in the adjacent minipage. Exclude those wrappers
            # from the logical question spans and give the figure its real key.
            if cat=='q':
                frag=src[record['start_offset']:pt]
                if key=='net.ch01.s02.choice.035':
                    layout=re.search(r'\\noindent\\begin\{minipage\}\[t\]\{300bp\}\s*\\vspace\{0pt\}\\wdnormal\s*$',frag)
                    assert layout,key;pt=record['start_offset']+layout.start()
                elif key=='net.ch01.s02.choice.037':
                    layout=re.search(r'\\end\{minipage\}\\hfill\\begin\{minipage\}\[t\]\{110bp\}',frag)
                    assert layout,key
                    fm=re.search(r'\\NetUnnumbered\{figures/q36_timing\}\{fig:q36-timing\}',frag)
                    assert fm and fm.start()>layout.start(),key
                    owner='net.ch01.s02.choice.036'
                    questions[owner]['external_figure']={'target':'fig:q36-timing','file':'figures/q36_timing'}
                    if selected(pc,ps):
                        insert(record['start_offset']+fm.start(),r'\WDQuestionFigureBegin{'+owner+'}')
                        insert(record['start_offset']+fm.end(),r'\WDQuestionFigureEnd')
                    pt=record['start_offset']+layout.start()
                elif key=='net.ch05.s02.choice.015':
                    layout=re.search(r'\{\\wdsize\{9\.6\}\{15\.25\}\s*$',frag)
                    assert layout,key;pt=record['start_offset']+layout.start()
            f,j=locate(pt)
            record['end_file']=f.name;record['end_line']=original[f][:j].count('\n')+1
            record['end_offset']=pt
            if selected(pc,ps):insert(pt,r'\WDQuestionEnd' if cat=='q' else r'\WDAnswerEnd')
            active=None
    def close_ak(pt):
        nonlocal ak
        if ak:
            k,pc,ps=ak
            if selected(pc,ps):insert(pt,r'\WDAnswerKeyEnd')
            ak=None
    for m in TRIGGER.finditer(clean):
        cmd=m.group(1);arg,end=block(clean,m.end());pt=m.start()
        if cmd=='bookchapter':
            close(pt);close_ak(pt);ch+=1;sec=0;mode='body';kind=None;chapter_names[ch]=arg
        elif cmd=='booksection':
            close(pt);close_ak(pt);sec+=1;mode='body';kind=None;section_names[(ch,sec)]=arg
        elif cmd in ('booksubsection','NetStarSubsection'):
            close(pt);close_ak(pt);kind=None
            if arg=='本节习题精选':mode='q'
            elif arg=='答案与解析':
                mode='a';k=sectionkey(ch,sec);ak=(k,ch,sec);keys.append(k)
                if selected(ch,sec):insert(pt,r'\WDAnswerKeyBegin{'+k+'}')
            else:mode='body'
        elif cmd in ('bookgroup','NetSingleHeading'):
            close(pt)
            if cmd=='NetSingleHeading' or arg=='单项选择题':kind='choice'
            elif arg=='综合应用题':kind='written'
            else:kind=None
        elif cmd in ('bookquestion','NetOpenQuestion'):
            close(pt)
            assert mode in ('q','a') and kind in ('choice','written'), (ch,sec,mode,kind,cmd)
            ck=mode,ch,sec,kind;counters[ck]+=1;n=counters[ck];key=stable(ch,sec,kind,n)
            f,j=locate(pt);rec={'key':key,'chapter':ch,'section':sec,'kind':kind,'number':n,'actual_print_label':f'{n:02}.','start_file':f.name,'start_line':original[f][:j].count('\n')+1,'start_offset':pt,'command':cmd}
            cat=questions if mode=='q' else answers
            assert key not in cat,key;cat[key]=rec;active=(mode,key,ch,sec)
            if selected(ch,sec):insert(pt,(r'\WDQuestionBegin' if mode=='q' else r'\WDAnswerBegin')+'{'+key+'}{'+kind+'}')
        elif cmd=='setcounter' and arg=='wdquestion':
            v,_=block(clean,end)
            assert v=='0' and not active and counters[(mode,ch,sec,kind)]==0, (ch,sec,mode,kind,v)
    close(len(src));close_ak(len(src))
    assert len(questions)==len(answers)==643 and set(questions)==set(answers)
    assert Counter(r['kind'] for r in questions.values())=={'choice':564,'written':79}
    assert len(keys)==28 and len(set(keys))==28
    # Exact markers inserted without adding whitespace. Removing them must reproduce
    # the current unmarked canonical source byte for byte.
    recorded=[];changed=[]
    for f in files:
        s=original[f];groups={}
        for pos,txt in edits[f]:groups.setdefault(pos,[]).append(txt)
        for pos,txts in sorted(groups.items(),reverse=True):s=s[:pos]+''.join(txts)+s[pos:]
        assert MARK.sub('',s).encode('utf-8')==original[f].encode('utf-8')
        if s.encode('utf-8')!=raw[f] and write:
            f.write_bytes(s.encode('utf-8'));changed.append(f.name)
        recorded.append({'file':f.name,'native_unmarked_sha256':sha(original[f].encode('utf-8')),'marked_sha256':sha(s.encode('utf-8')),'marker_count':len(edits[f])})
    meta={'scope':'all' if only is None else '.'.join(map(str,only)), 'native_page_count':len(files), 'questions':len(questions),'answers':len(answers),'kinds':dict(Counter(r['kind'] for r in questions.values())),'answerkeys':keys,'chapters':chapter_names,'sections':{f'{ch}.{sec}':title for (ch,sec),title in section_names.items()},'question_records':list(questions.values()),'answer_records':list(answers.values()),'file_manifest':recorded,'changed_files':changed}
    return src,meta
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--only');ap.add_argument('--write',action='store_true');a=ap.parse_args();scope=tuple(map(int,a.only.split('.'))) if a.only else None
 src,meta=run(scope,a.write)
 if a.write:
    out=ROOT/'workbook'/('semantic-audit.json' if scope is None else 'semantic-audit-'+a.only+'.json');out.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 print('questions',meta['questions'],'answers',meta['answers'],'types',meta['kinds'],'changed files',len(meta['changed_files']),'scope',meta['scope'])

