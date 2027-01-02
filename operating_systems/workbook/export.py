"""Extract only the native semantic question spans into the shared workbook interface."""
from pathlib import Path
import collections, hashlib, json, re
ROOT=Path(__file__).resolve().parents[1]
LEDGER=ROOT/'workbook'/'semantic-ledger.json'
SPAN=re.compile(r'^\\WDQuestionBegin\{([^}]+)\}\{([^}]+)\}% WD-SEM\s*\n(.*?)^\\WDQuestionEnd% WD-SEM\s*$',re.M|re.S)
def args_at(s,pos,n):
    # Read complete TeX groups, treating escaped braces as ordinary text.
    args=[]
    for _ in range(n):
        while pos<len(s) and s[pos].isspace():pos+=1
        if pos>=len(s) or s[pos]!='{':return None
        start=pos+1;pos=start;depth=1
        while pos<len(s) and depth:
            if s[pos]=='\\':pos+=2;continue
            if s[pos]=='{':depth+=1
            elif s[pos]=='}':depth-=1
            pos+=1
        if depth:return None
        args.append(s[start:pos-1])
    return args,pos
def collect_rows(body,macro,arity,labels=False):
    # Collapse four adjacent legacy option rows using the shared width-aware choice layout.
    pat=re.compile(r'(?m)^\\'+macro+r'\b')
    cursor=0;out=[]
    while (match:=pat.search(body,cursor)):
        start=match.start(); pos=start; rows=[]
        while len(rows)<4:
            m=re.match(r'\\'+macro+r'\b',body[pos:])
            if not m:break
            parsed=args_at(body,pos+m.end(),arity)
            if not parsed:break
            args,pos=parsed
            rows.append(args)
            while pos<len(body) and body[pos].isspace():pos+=1
        if len(rows)==4 and ((not labels) or [r[0]for r in rows]==list('ABCD')):
            vals=[r[-1] for r in rows]
            if labels:vals=[r'\bookkai{'+v+'}' for v in vals]
            out.extend((body[cursor:start],r'\WDChoices'+''.join('{'+x+'}'for x in vals)+'\n'))
            cursor=pos
        else:
            # Advance only past current token; preserve Roman statements and other row variants.
            out.append(body[cursor:match.end()]);cursor=match.end()
    out.append(body[cursor:])
    return ''.join(out)
def normalize(body,key):
    body=collect_rows(body,'oslongchoice',2,True)
    body=collect_rows(body,'oschoicewrapped',1)
    # Native two-row legacy choice calls are combined unless a genuine fifth option follows.
    pat=re.compile(r'(?m)^\\oschoicehalfstart\b')
    cursor=0;out=[]
    while (m:=pat.search(body,cursor)):
        first=args_at(body,m.end(),2)
        if not first:raise ValueError(key)
        a,pos=first
        while pos<len(body) and body[pos].isspace():pos+=1
        nextm=re.match(r'\\oschoicehalfnext\b',body[pos:])
        if not nextm:raise ValueError(key)
        second=args_at(body,pos+nextm.end(),2)
        if not second:raise ValueError(key)
        b,end=second
        # Genuine fifth option E is left native in number, but normalized to a full-width row.
        tail=body[end:]
        fifth=re.match(r'\s*\\wdrow\{\\wdoptionbox\{379bp\}',tail)
        if fifth:
            parsed=args_at(tail,fifth.end(),1)
            if not parsed or tail[parsed[1]:parsed[1]+1]!='}':raise ValueError(key)
            e=parsed[0][0]
            replacement=r'\WDChoices'+''.join('{'+v+'}'for v in a+b)+'\n'+r'\WDOptRowOne{E}{'+e+'}\n'
            end+=parsed[1]+1
        else:
            replacement=r'\WDChoices'+''.join('{'+v+'}'for v in a+b)+'\n'
        out.extend((body[cursor:m.start()],replacement));cursor=end
    out.append(body[cursor:]);body=''.join(out)
    # Only the three verified source-specific manual option layouts are rewritten.
    manual={
      'os.ch03.s01.choice.007': (r'\noindent\hspace*{40bp}\makebox[195bp][l]{A.\enspace 100K}B.\enspace 190K\par'+'\n'+r'\noindent\hspace*{40bp}\makebox[195bp][l]{C.\enspace 330K}D.\enspace 410K\par',
        r'\WDChoices{100K}{190K}{330K}{410K}'),
      'os.ch03.s01.choice.041': (r'\noindent\hspace*{40bp}\makebox[195bp][l]{A.\enspace\bookkai{以块（页）或段为单位}}B.\enspace\bookkai{以字节或字为单位}\par'+'\n'+r'\noindent\hspace*{40bp}\makebox[195bp][l]{C.\enspace\bookkai{随存储器的管理方案不同而异}}D.\enspace\bookkai{以用户的逻辑记录为单位}\par',
        r'\WDChoices{\bookkai{以块（页）或段为单位}}{\bookkai{以字节或字为单位}}{\bookkai{随存储器的管理方案不同而异}}{\bookkai{以用户的逻辑记录为单位}}'),
      'os.ch03.s01.choice.034': (r'\noindent\hspace*{40bp}\bookcircled{1}\enspace\makebox[80bp][l]{A.\enspace 1}\makebox[98bp][l]{B.\enspace 0}\makebox[97bp][l]{C.\enspace IP}D.\enspace CS\par'+'\n'+r'\noindent\hspace*{40bp}\bookcircled{2}\enspace\makebox[80bp][l]{A.\enspace\bookkai{绝对}}\makebox[98bp][l]{B.\enspace\bookkai{名义}}\makebox[97bp][l]{C.\enspace\bookkai{逻辑}}D.\enspace\bookkai{实}\par',
        r'\par\bookcircled{1}\WDChoices{1}{0}{IP}{CS}'+'\n'+r'\par\bookcircled{2}\WDChoices{\bookkai{绝对}}{\bookkai{名义}}{\bookkai{逻辑}}{\bookkai{实}}'),
      'os.ch02.s03.choice.031': (r'\par\noindent\hspace*{41bp}\llap{\bookcircled{1}\enspace}\begingroup\setcounter{wdoption}{0}\wdoptionbox{94bp}{\(n+1\)}\wdoptionbox{94bp}{\(n\)}\wdoptionbox{94bp}{\(n-1\)}\wdoptionbox{94bp}{1}\endgroup\par'+'\n'+r'\noindent\hspace*{41bp}\llap{\bookcircled{2}\enspace}\begingroup\setcounter{wdoption}{0}\wdoptionbox{94bp}{\(n+1\)}\wdoptionbox{94bp}{\(n\)}\wdoptionbox{94bp}{\(n-1\)}\wdoptionbox{94bp}{1}\endgroup\par',
        r'\par\bookcircled{1}\WDChoices{\(n+1\)}{\(n\)}{\(n-1\)}{1}'+'\n'+r'\par\bookcircled{2}\WDChoices{\(n+1\)}{\(n\)}{\(n-1\)}{1}')
    }
    if key in manual:
        old,new=manual[key]
        if old not in body:raise ValueError('manual option source differs: '+key)
        body=body.replace(old,new,1)
    if key=='os.ch03.s02.written.019':
        # Preserve the actual necessary source footnote inside the measured question box.
        # TeX footnote insertions cannot escape a saved workbook box, which otherwise leaves
        # a dangling Hfootnote link and omits the source note. Keep its real marker and text.
        target=re.search(r'\\osnumberedfootnote\b',body)
        if not target:raise ValueError('missing source question footnote: '+key)
        parsed=args_at(body,target.end(),1)
        if not parsed:raise ValueError('malformed source question footnote: '+key)
        values,end=parsed
        body=body[:target.start()]+r'\textsuperscript{\oscircled{1}}'+body[end:]
        body=body.rstrip()+'\n'+r'\par\smallskip{\small\noindent\oscircled{1}\enspace '+values[0]+r'\par}'+'\n'
    if key=='os.ch02.s03.written.014':
        for sequence in (r'\(\mathrm P_1,\mathrm P_2,\mathrm P_3,\mathrm P_4,\mathrm P_5,\mathrm P_6\)',r'\(a,b,c,d,e,f,g,h\)'):
            if sequence not in body:raise ValueError('source changed: '+key)
            body=body.replace(sequence,sequence.replace(',',r',\allowbreak '),1)
    body=re.sub(r'\\enlargethispage\{[.0-9a-z]+\}', '', body)
    return body

def native_map(source):
    """Derive original visible heading hierarchy and exact question-group macro from
    canonical native source, not from the new workbook's running counters."""
    chapters={}; sections={}
    ch=sec=sub=0; role=None; sk=None
    heading=re.compile(r'(?m)^\s*\\(bookchapter|booksection|osfootnotelevelsection|booksubsection|osmarkedsubsection|osfootnotesection|bookgroup|osproblemgroup|osplainquestiongroup)(\[[^]]*\])?\{')
    for m in heading.finditer(source):
        cmd,opt=m.groups()
        args,end=args_at(source,m.end()-1,3 if cmd=='osfootnotelevelsection' else 1)
        t=args[0]
        if cmd=='bookchapter':
            ch+=1;sec=sub=0;role=None
            chapters[f'os.ch{ch:02d}']=t
        elif cmd in ('booksection','osfootnotelevelsection'):
            sec+=1;sub=0;role=None;sk=f'os.ch{ch:02d}.s{sec:02d}'
            sections[sk]={'title':t,'macro':cmd,'option':opt or '', 'args':args,'groups':{}}
        elif cmd in ('booksubsection','osmarkedsubsection','osfootnotesection'):
            sub+=1;role=None
            if t=='本节习题精选':
                sections[sk].update(subnumber=sub,subtitle=t,submacro=cmd)
                role='Q'
        elif role=='Q':
            kind={'单项选择题':'choice','综合应用题':'written'}[t]
            groups=sections[sk]['groups'];groups[kind]={'title':t,'macro':cmd,'number':len(groups)+1}
    sections={k:v for k,v in sections.items() if 'subnumber' in v}
    assert len(chapters)==5 and len(sections)==16 and all(x['groups'] for x in sections.values())
    return chapters,sections

def build():
    ledger=json.loads(LEDGER.read_text(encoding='utf8'))
    source=''.join(p.read_text(encoding='utf8') for p in sorted((ROOT/'pages').glob('pages-*.tex')))
    native_chapters,native_sections=native_map(source)
    expected={r['key']:r for r in ledger['roles'] if r['role']=='Q'}
    assert len(expected)==ledger['questions']
    found={};out=[];chapter=section=group=None
    for m in SPAN.finditer(source):
        key,kind,body=m.groups();r=expected[key];assert key not in found and kind==r['type']
        assert not re.search(r'\\(?:WDAnswer|os(?:keep)?answer|booksubsection|booksection|bookchapter|bookgroup|osproblemgroup|osplainquestiongroup)\b',body),key
        assert not re.search(r'\\label\{ans:',body),key
        # The native question stem is retained; only replace layout-level repeated option commands.
        # Original inline options and attached vector figures remain source-identical.
        body=re.sub(r'^% Source[^\n]*\n','',body,flags=re.M)
        body=re.sub(r'^\\(?:newpage|clearpage)\s*\n','',body,flags=re.M)
        body=normalize(body,key)
        if kind=='choice':
            # Only original full-width answer placeholders, never function calls such as wait().
            body=re.sub(r'\uFF08(?:\\enspace|\\quad|\\qquad|[ \t\u3000])*\uFF09',lambda _:r'\WDChoiceBox{}',body)
            # Actual two-part choice questions retain the circled subitem identifier.
            body=re.sub(r'\uFF08(\\bookcircled\{[12]\})\uFF09',lambda m:m[1]+r'\WDChoiceBox{}',body)
            # Preserve each actual original full-width choice slot as an indivisible unit.
            # These two measured native paragraphs need a legal line break immediately
            # before the slot instead of pushing the hbox outside the original text block.
            if key in {'os.ch01.s02.choice.013','os.ch02.s01.choice.016'}:
                body=body.replace(r'\WDChoiceBox{}',r'\allowbreak\WDChoiceBox{}')
        ck=f'os.ch{r["chapter"]:02d}';sk=f'{ck}.s{r["section"]:02d}';gk=f'{sk}.{kind}'
        if chapter!=ck:
            assert native_chapters[ck]==r['chapter_title']
            out.append(f'\\WBNativeChapter{{{ck}}}{{{r["chapter"]}}}{{{native_chapters[ck]}}}')
            chapter=ck
        if section!=sk:
            ns=native_sections[sk];title=ns['title'];assert title==r['section_title']
            link=r'\WBNativeTitleLink{'+title+'}'
            call='\\'+ns['macro']+ns['option']+'{'+link+'}'
            if ns['macro']=='osfootnotelevelsection':
                call+=''.join('{'+arg+'}'for arg in ns['args'][1:])
            out.append(f'\\WBNativeSection{{{sk}}}{{{r["section"]}}}{{{title}}}{{{call}}}')
            subcall='\\'+ns['submacro']+'{\\WBNativeTitleLink{'+ns['subtitle']+'}}'
            out.append(f'\\WBNativeSelected{{{sk}.selected}}{{{ns["subnumber"]}}}{{{ns["subtitle"]}}}{{{subcall}}}')
            section=sk
        if group!=gk:
            ng=native_sections[sk]['groups'][kind];title=ng['title'];assert title==r['group']
            visible=(['一、','二、'][ng['number']-1]+title) if ng['macro']=='bookgroup' else title
            call='\\'+ng['macro']+'{\\WBNativeTitleLink{'+title+'}}'
            out.append(f'\\WBNativeGroup{{{gk}}}{{{ng["number"]}}}{{{visible}}}{{{call}}}')
            group=gk
        out.extend((f'\\begin{{wbproblem}}{{{key}}}{{{kind}}}{{{r["number"]:02d}.}}',body.strip(),r'\end{wbproblem}'))
        found[key]=hashlib.sha256(body.encode('utf8')).hexdigest()
    assert found.keys()==expected.keys(),(len(found),len(expected))
    dest=ROOT/'workbook'/'workbook-content.tex'
    dest.write_text('\n'.join(out)+'\n',encoding='utf8')
    report={'questions':len(found),'types':dict(collections.Counter(r['type'] for r in expected.values())),
            'body_sha256':found,'generated_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
    (ROOT/'workbook'/'export-ledger.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'exported {len(found)} questions; no answer-role or answer labels')
if __name__=='__main__':build()
