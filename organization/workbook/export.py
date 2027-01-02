#!/usr/bin/env python3
"""Deterministic question-only export from the marked native organization pages."""
from pathlib import Path
import argparse, collections, json, re, hashlib, bisect

BASE=Path(__file__).resolve().parent.parent
QMARK=re.compile(r"\\WDQuestionBegin\{([^{}]+)\}\{([^{}]+)\}([\s\S]*?)\\WDQuestionEnd\b")
AMARK=re.compile(r"\\WDAnswerBegin\{([^{}]+)\}\{([^{}]+)\}([\s\S]*?)\\WDAnswerEnd\b")
KEY=re.compile(r"org\.ch(\d\d)\.s(\d\d)\.(choice|written)\.(\d{3})$")
HEADING=re.compile(r'(?<!\\)\\(bookchapter|booksection|orgsectionwithnote|orgsectionfntarget|booksubsection|orgsubsectionwithnote|bookgroup|orgquestiongroup)\b')
CHOICE_SLOT='\uFF08\\quad\uFF09'
CJK_CHAPTER='\u7b2c'
CJK_CHAPTER_SUFFIX='\u7ae0'
TYPE_NAMES={'choice':'\u5355\u9879\u9009\u62e9\u9898','written':'\u7efc\u5408\u5e94\u7528\u9898'}
def args(s,i,n=1,optional=False):
    def group(i,left='{',right='}'):
        while i<len(s) and s[i].isspace():i+=1
        assert s[i]==left,(i,s[i:i+50])
        st=i;i+=1;depth=1
        while i<len(s):
            if s[i] in (left,right) and s[i-1]!='\\':
                depth+=1 if s[i]==left else -1
                if not depth:return s[st+1:i],i+1
            i+=1
        raise ValueError('unbalanced TeX argument')
    while i<len(s) and s[i].isspace():i+=1
    if optional and s[i]=='[':_,i=group(i,'[',']')
    result=[]
    for _ in range(n):
        value,i=group(i);result.append(value)
    return result,i
def mask_comments(s):
    return re.sub(r'(?<!\\)%[^\r\n]*',lambda m:' '*len(m.group()),s)
def discard_source_comments(s):
    return re.sub(r'(?m)^[ \t]*% Source page:[^\r\n]*(?:\r?\n|$)','',s)
def special_choices(s):
    # Ten source-proven manually grouped option sets. Strip only the row wrappers
    # after verifying their entirety consists of exactly four option cells.
    start=re.search(r"\\setcounter\{wdoption\}\{0\}\s*(?=\\wdrow\{)",s)
    if not start:return s,0
    i=start.end();vals=[]
    while True:
        m=re.match(r'\s*\\wdrow\b',s[i:])
        if not m:break
        row,i=args(s,i+m.end())
        row=row[0];j=0
        while j<len(row):
            m=re.match(r'\s*\\wdoptionbox\b',row[j:])
            if not m:
                assert row[j:].strip()=='',row[j:j+40]
                break
            pieces,j=args(row,j+m.end(),2)
            vals.append(pieces[1])
    assert len(vals)==4 and not s[i:].strip(),"Unexpected substantive material trailing manual choice set"
    return s[:start.start()]+r'\WDChoices'+''.join('{'+v+'}' for v in vals)+'\n',1
def export(out,section):
    filelist=sorted((BASE/'pages').glob('pages-*.tex'))
    assert len(filelist)==327
    raw='';starts=[]
    for file in filelist:
        starts.append(len(raw));s=file.read_bytes().decode('utf-8-sig')
        raw+=s+('' if s.endswith('\n') else '\n')
    masked=mask_comments(raw)
    # Recover the original counters and rendering macros from heading events.
    # Knowledge and answer subsections are counted but never copied into the workbook.
    chapters={}; sections={}; selected={}; groups={}; ch=sc=sub=gn=0
    active=False
    for m in HEADING.finditer(masked):
        macro=m.group(1)
        title,_=args(raw,m.end(),optional=True)
        title=title[0]
        if macro=='bookchapter':
            ch+=1; sc=sub=gn=0; active=False; chapters[ch]=title
        elif macro in ('booksection','orgsectionwithnote','orgsectionfntarget'):
            sc+=1;sub=gn=0;active=False
            count={'booksection':1,'orgsectionwithnote':2,'orgsectionfntarget':3}[macro]
            values,end=args(raw,m.end(),n=count,optional=True)
            option_match=re.match(r'\s*(\[[^]]*\])',raw[m.end():])
            option=option_match.group(1) if option_match else ''
            draw='\\'+macro+option+'{\\WBNativeTitleLink{'+values[0]+'}}'+''.join('{'+v+'}' for v in values[1:])
            sections[ch,sc]=(title,draw)
        elif macro in ('booksubsection','orgsubsectionwithnote'):
            sub+=1;gn=0;active=title=='本节习题精选'
            if active:
                assert (ch,sc) not in selected and macro=='booksubsection'
                star=bool(re.search(r'\\renewcommand\{\\thesubsection\}\{\*\\orgnormalionum\}\s*$',masked[max(0,m.start()-150):m.start()]))
                draw=r'\booksubsection{\WBNativeTitleLink{'+title+'}}'
                if star:
                    draw=(r'\begingroup\let\orgnormalionum\thesubsection'
                          r'\renewcommand{\thesubsection}{*\orgnormalionum}'+draw+r'\endgroup')
                selected[ch,sc]=(sub,title,draw,star)
        else:
            if macro=='bookgroup':gn+=1
            if active:
                group_type=next((k for k,v in TYPE_NAMES.items() if title==v),None)
                assert group_type and (ch,sc,group_type) not in groups,(ch,sc,macro,title)
                draw='\\'+macro+r'{\WBNativeTitleLink{'+title+'}}'
                if macro=='orgquestiongroup':draw=r'\stepcounter{wdgroup}'+draw
                groups[ch,sc,group_type]=(gn if macro=='bookgroup' else 0,title,draw)
    assert len(chapters)==7 and len(selected)==27 and len(groups)==43
    assert {f'{c}.{s}.{v[0]}' for (c,s),v in selected.items()}==set('1.2.7 1.3.2 2.1.5 2.2.5 2.3.5 3.1.5 3.2.4 3.3.3 3.4.3 3.5.8 3.6.6 4.1.6 4.2.3 4.3.5 4.4.4 5.1.4 5.2.5 5.3.6 5.4.4 5.5.4 5.6.6 5.7.5 6.1.5 6.2.3 7.1.3 7.2.5 7.3.4'.split())
    assert [k for k,v in selected.items() if v[3]]==[(7,1)]
    assert sum(v[0]==0 for v in groups.values())==11
    questions=list(QMARK.finditer(raw)); answers=list(AMARK.finditer(raw))
    qkeys=[m.group(1) for m in questions]; akeys=[m.group(1) for m in answers]
    assert len(qkeys)==len(set(qkeys))==len(akeys)==len(set(akeys)) and set(qkeys)==set(akeys)
    assert len(questions)==len(re.findall(r'\\WDQuestionBegin\b',raw))==len(re.findall(r'\\WDQuestionEnd\b',raw))
    assert len(answers)==len(re.findall(r'\\WDAnswerBegin\b',raw))==len(re.findall(r'\\WDAnswerEnd\b',raw))
    amap={m.group(1):m.group(2) for m in answers}
    result=['% Generated from annotated native pages; do not edit.\n']
    lc=ls=lt=None;counts=collections.Counter();manifest=[];manual=0;choice_slots=0
    for m in questions:
        key,typ,body=m.groups(); k=KEY.fullmatch(key);assert k and typ==k.group(3)==amap[key]
        ch,sc,number=int(k.group(1)),int(k.group(2)),int(k.group(4))
        if section and (ch,sc)!=section:continue
        if ch!=lc:
            result.append(r'\WBNativeChapter{org.ch%02d}{%d}{%s}'%(ch,ch,chapters[ch])+'\n')
            lc=ch;ls=lt=None
        if (ch,sc)!=ls:
            title,draw=sections[ch,sc]
            skey='org.ch%02d.s%02d'%(ch,sc)
            toc_title=title
            result.append(r'\WBNativeSection{%s}{%d}{%s}{%s}'%(skey,sc,toc_title,draw)+'\n')
            sub,title,draw,star=selected[ch,sc]
            result.append(r'\WBNativeSelected{%s.selected}{%d}{%s}{%s}'%(skey,sub,title,draw)+'\n')
            ls=(ch,sc);lt=None
        if typ!=lt:
            gn,title,draw=groups[ch,sc,typ]
            result.append(r'\WBNativeGroup{org.ch%02d.s%02d.%s}{%d}{%s}{%s}'%(ch,sc,typ,gn or 1,title,draw)+'\n')
            lt=typ
        body=discard_source_comments(body)
        prefix=''
        full_layout=re.match(r'\s*\\par\\noindent\\begin\{minipage\}\{\\linewidth\}\s*',body)
        side_layout=re.match(r'\s*\\noindent\\begin\{minipage\}\[t\]\{\.56\\linewidth\}\\vspace\{0bp\}\s*',body)
        if full_layout:
            assert key=='org.ch02.s02.written.003'
            body=body[full_layout.end():].replace(r'\end{minipage}\par','',1)
        if side_layout:
            assert key=='org.ch05.s03.written.004'
            prefix=r'\begin{minipage}[t]{.56\linewidth}\vspace{0bp}\OrgInlineProblemLabel{\WBLabelLocal}'+'\n'
            body=body[side_layout.end():]
        begin=re.match(r'\s*\\bookquestion\b',body);assert begin,key
        stem,i=args(body,begin.end())
        stem=stem[0]
        label=re.match(r'\s*\\label\{([^{}]+)\}',body[i:]);assert label,key
        oldlabel=label.group(1)
        tail=body[i+label.end():]
        if typ=="choice":
            opt=re.search(r'\\(?:bookchoices\b|setcounter\{wdoption\}\{0\})',tail)
            assert opt,key
            front,options=tail[:opt.start()],tail[opt.start():]
            slot=stem.count(CHOICE_SLOT)+front.count(CHOICE_SLOT)
            assert slot>=1 and not options.count(CHOICE_SLOT),key
            choice_slots+=slot
            stem=stem.replace(CHOICE_SLOT,r'\WDChoiceBox{}')
            # Two verified stems need a legal break opportunity before a fullwidth
            # answer slot on the true original 420bp content width.
            if key in ('org.ch03.s02.choice.019','org.ch07.s02.choice.011'):
                assert stem.count(r'\WDChoiceBox{}')==1 and slot==1,key
                stem=stem.replace(r'\WDChoiceBox{}',r'\allowbreak\WDChoiceBox{}')
            tail=front.replace(CHOICE_SLOT,r'\WDChoiceBox{}')+options
            tail,n=special_choices(tail);manual+=n
            assert (len(re.findall(r'\\(?:bookchoices|WDChoices)\b',tail))==1),key
        # Native literal labels, figures, code, sub-parts and full table syntax remain in stem.
        # A role parser never imports ordinary prose or answer blocks.
        val=prefix+stem+'\n\\par\n'+tail.strip()+'\n'
        stack=[]
        for em in re.finditer(r'\\(begin|end)\{([^{}]+)\}',mask_comments(val)):
            action,name=em.groups()
            if action=='begin':stack.append(name)
            else:
                assert stack and stack.pop()==name,(key,action,name)
        assert not stack,(key,stack)

        assert not re.search(r'\\(?:WDAnswer(?:Begin|End|KeyBegin|KeyEnd)|organswer|bookanswer|orgsolution)\b',val),key
        # No source role markers can enter the generated workbook.
        assert not re.search(r'\\WDQuestion(?:Begin|End)\b',val),key
        result.append(r'\begin{wbproblem}{%s}{%s}{%02d.}'%(key,typ,number)+'\n'+val+r'\end{wbproblem}'+'\n')
        counts[typ]+=1
        manifest.append({'key':key,'original_label':oldlabel,'number':number,'type':typ,'start_print':bisect.bisect_right(starts,m.start()),'stem_source_sha256':hashlib.sha256(m.group(3).encode()).hexdigest()})
    total=sum(counts.values())
    if section is None:assert total==683 and counts=={'choice':604,'written':79} and manual==10
    elif section==(1,2):assert total==14 and counts=={'choice':14}
    output=''.join(result)+'\\WBFlush\n'
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(output.encode('utf-8'))
    receipt={'questions':total,'types':dict(counts),'manual_option_sets':manual,'choice_slots':choice_slots,'source_role_pairs':len(qkeys),'sha256':hashlib.sha256(output.encode()).hexdigest(),'records':manifest}
    print(json.dumps(receipt,ensure_ascii=True))
    return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=BASE/'workbook'/'workbook-content.tex')
    p.add_argument('--section',nargs=2,type=int)
    a=p.parse_args();export(a.output,tuple(a.section) if a.section else None)
