#!/usr/bin/env python3
"""Export only semantically marked question spans to shared workbook interface."""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,re
from annotate import ROOT,PAGES,run,block,uncomment,TRIGGER
Q=re.compile(r'\\WDQuestionBegin\{(net\.ch\d\d\.s\d\d\.(?:choice|written)\.\d{3})\}\{(choice|written)\}(.*?)\\WDQuestionEnd(?![A-Za-z@])',re.S)
A=re.compile(r'\\WDAnswerBegin\{(net\.ch\d\d\.s\d\d\.(?:choice|written)\.\d{3})\}\{(choice|written)\}(.*?)\\WDAnswerEnd(?![A-Za-z@])',re.S)
F=re.compile(r'\\WDQuestionFigureBegin\{(net\.ch\d\d\.s\d\d\.(?:choice|written)\.\d{3})\}(.*?)\\WDQuestionFigureEnd(?![A-Za-z@])',re.S)
KEY=re.compile(r'net\.ch(\d\d)\.s(\d\d)\.(choice|written)\.(\d{3})')
RAW_MARK=re.compile(r'\\WD(?:Question|Answer)(?:Begin|End)|\\WDAnswerKey(?:Begin|End)')
sha=lambda s:hashlib.sha256(s.encode('utf-8')).hexdigest()
source='\n'.join(f.read_bytes().decode('utf-8') for f in sorted(PAGES.glob('pages-*.tex')))
q=list(Q.finditer(source));a=list(A.finditer(source));f=list(F.finditer(source))
def convert_routing_choices(s):
    # Original NetRoutingChoice carries exactly one A/B/C/D option; regroup only
    # four consecutive actual calls, keeping their literal balanced arguments.
    hits=list(re.finditer(r'\\NetRoutingChoice\b',uncomment(s)));edits=[];idx=0
    while idx<len(hits):
        group=[]
        for j in range(idx,min(idx+4,len(hits))):
            m=hits[j]
            arg,end=block(s,m.end())
            if j>idx:
                between=uncomment(s[group[-1][2]:m.start()])
                # A source-page break or old local font fitting is formatting only.
                between=re.sub(r"\\NetProofPage\b", "", between)
                between=re.sub(r"\{\\wdsize\{9\.65\}\{15\.25\}|\}", "", between)
                if between.strip():break
            group.append((m.start(),arg,end))
        if len(group)==4:
            repl=r'\WDChoices'+''.join('{'+x[1]+'}' for x in group)
            edits.append((group[0][0],group[-1][2],repl));idx+=4
        else:idx+=1
    for st,en,repl in reversed(edits):s=s[:st]+repl+s[en:]
    return s,len(edits)
def reference_figure(label):
    matches=[]
    for m in re.finditer(r'\\bookfigure\b',uncomment(source)):
        file,end=block(source,m.end());caption,end=block(source,end);key,end=block(source,end)
        if key==label:matches.append((file,caption,key))
    assert len(matches)==1,(label,matches)
    file,caption,key=matches[0]
    assert (ROOT/(file+'.tex')).exists() or (ROOT/file).exists(),(file,key)
    return file,caption,key

def attach_reference_figures(body,key):
    # Only two logical exercises refer to a diagram originally in the theory
    # chapter. Include those supplied vectors in their own exercise, never the
    # explanatory prose or solution; every copied instance has a unique anchor.
    required=[]
    if r'\bookfigref{fig:ipv4-packet-format}' in body:
        actual='fig:ipv4-packet-format';dest=key+'.reference.ipv4'
        body=body.replace(r'\bookfigref{'+actual+'}',r'\bookxref{'+dest+r'}{图\,\WDNativeRef{'+actual+'}}')
        required.append((actual,dest))
    if r'\bookxref{subsec:ethernet-ieee8023}{3.6.2 节}' in body:
        actual='fig:ethernet-v2-mac-frame';dest=key+'.reference.ethernet'
        body=body.replace(r'\bookxref{subsec:ethernet-ieee8023}{3.6.2 节}',r'\bookxref{'+dest+'}{3.6.2 节}')
        required.append((actual,dest))
    if required:
        assert key in {'net.ch04.s02.written.010','net.ch04.s02.written.011'}
        additions=[]
        for actual,dest in required:
            file,caption,_=reference_figure(actual)
            additions.append(r'\NetWBReferenceFigure{'+file+'}{'+dest+'}{'+actual+'}{'+caption+'}')
        needle=r'\begin{NetPracticeSteps}';assert needle in body
        body=body.replace(needle,'\n'.join(additions)+'\n'+needle,1)
    return body,[{'native_figure':actual,'workbook_anchor':dest} for actual,dest in required]


def native_headings(src):
    """Record real native hierarchy and heading calls, not invented theme names."""
    src=uncomment(src)
    ch=sec=sub=group=0
    mode='body'
    headings={}
    for m in TRIGGER.finditer(src):
        cmd=m.group(1)
        arg,_=block(src,m.end())
        if cmd=='bookchapter':
            ch+=1;sec=sub=0;mode='body'
        elif cmd=='booksection':
            sec+=1;sub=group=0;mode='body'
            # Network's real 28 exercise sections use normal native \booksection.
            optional=re.match(r'\s*\[([^\]]+)\]',src[m.end():])
            headings[(ch,sec)]={'title':arg,'option':optional.group(1) if optional else '', 'groups':{}}
        elif cmd in ('booksubsection','NetStarSubsection'):
            sub+=1;group=0
            mode='q' if arg=='\u672c\u8282\u4e60\u9898\u7cbe\u9009' else 'body'
            if mode=='q':
                assert cmd=='booksubsection'
                headings[(ch,sec)]['exercise_subsection']=sub
        elif cmd in ('bookgroup','NetSingleHeading') and mode=='q':
            group+=1
            typ='choice' if cmd=='NetSingleHeading' or arg=='\u5355\u9879\u9009\u62e9\u9898' else 'written'
            assert typ=='choice' or arg=='\u7efc\u5408\u5e94\u7528\u9898'
            display=('\u5355\u9879\u9009\u62e9\u9898' if cmd=='NetSingleHeading' else ['','\u4e00\u3001','\u4e8c\u3001'][group]+arg)
            render=(r'\NetSingleHeading' if cmd=='NetSingleHeading' else r'\bookgroup{\WBNativeTitleLink{'+arg+'}}')
            headings[(ch,sec)]['groups'][typ]={'ordinal':group,'display':display,'render':render}
    headings={k:v for k,v in headings.items() if v['groups']}
    assert len(headings)==28 and sum(len(v['groups']) for v in headings.values())==44
    assert all(not v['option'] and 'exercise_subsection' in v for v in headings.values())
    return headings


def native_line_breaks(body,key):
    """Legal discretionary breaks for seven independently observed overflows.
    The original words, numbers, fonts, slot widths and figure calls are unchanged."""
    slot_keys={'net.ch03.s04.choice.018','net.ch03.s06.choice.026',
               'net.ch04.s01.choice.016','net.ch05.s03.choice.014'}
    rules={}
    clause_breaks={
        'net.ch03.s04.choice.018':'\u5b9e\u73b0\u8fd9\u79cd\u673a\u5236\u6240\u91c7\u53d6\u7684\u63aa\u65bd\u662f',
        'net.ch03.s06.choice.026':'\uff0c\u65e0\u7ebf\u5c40\u57df\u7f51'+r'\WDChoiceBox{}',
        'net.ch04.s01.choice.016':'\u5206\u7ec4\u6309\u987a\u5e8f\u88ab\u9012\u4ea4\u7684\u662f',
        'net.ch05.s03.choice.014':'\u5c31\u542f\u52a8'
    }
    if key in slot_keys:
        clause=clause_breaks[key]
        if key=='net.ch03.s06.choice.026':
            rules[clause]=clause[0]+r'\hfil\break '+clause[1:]
        else:
            rules[clause]=r'\hfil\break '+clause
    elif key=='net.ch04.s02.choice.065':
        rules['192.168.9.128/26']=r'\hfil\break 192.168.9.128/26'
    elif key=='net.ch04.s02.written.004':
        rules[r'\scalebox{.90}[1]{212.56.134.0/24}']=r'\hfil\break\scalebox{.90}[1]{212.56.134.0/24}'
        rules[r'\hfil\break 212.56.135.0/24']=r'\allowbreak 212.56.135.0/24'
    elif key=='net.ch05.s02.choice.016':
        rules[r'\mbox{1011 1001 1011 0110}']=r'\hfil\break\mbox{1011 1001 1011 0110}'
        rules[r'\mbox{0110 0101 1100 0101}']=r'\allowbreak\mbox{0110 0101 1100 0101}'
    for old,new in rules.items():
        assert body.count(old)==1,(key,old)
        body=body.replace(old,new,1)
    return body, list(rules)


def export(sample=False):
    native_src,meta=run(None,False)
    headings=native_headings(native_src)
    rec={m['key']:m for m in meta['question_records']}
    assert set(m.group(1) for m in q)==set(m.group(1) for m in a)
    assert len(set(m.group(1) for m in q))==len(q)==len(a)
    expected=20 if sample else 643
    assert len(q)==expected,(len(q),expected)
    figure_roles={m.group(1):m.group(2) for m in f}
    assert len(figure_roles)==len(f)==(0 if sample else 1)
    assert set(figure_roles).issubset({m.group(1) for m in q})
    assert len(re.findall(r'\\WDQuestionBegin\b',source))==len(q)==len(re.findall(r'\\WDQuestionEnd\b',source))
    assert len(re.findall(r'\\WDAnswerBegin\b',source))==len(a)==len(re.findall(r'\\WDAnswerEnd\b',source))
    all_records=[];lines=['% Generated from semantic question marks in pages/; never import answers.']
    chapter=section=kind=None;ref_records=[];layout_breaks={}
    for m in q:
        key,typ,body=m.groups()
        mat=KEY.fullmatch(key);c,s,t,n=mat.groups();assert t==typ
        c,s,n=int(c),int(s),int(n);assert rec[key]['kind']==typ
        assert not RAW_MARK.search(body) and r'\booksubsection{答案与解析}' not in body
        assert not re.search(r'\\bookquestion\s*\{\s*(?:[A-D](?:、[A-D])*)\s*\}',body)
        if c!=chapter:
            lines.append(r'\WBNativeChapter{net.ch'+f'{c:02}'+'}{'+str(c)+'}{'+meta['chapters'][c]+'}')
            chapter=c;section=None;kind=None
        if s!=section:
            key_section=f'net.ch{c:02}.s{s:02}'
            real=headings[(c,s)]; title=real['title']; nsub=real['exercise_subsection']
            lines.append(r'\WBNativeSection{'+key_section+'}{'+str(s)+'}{'+f'{c}.{s} '+title+r'}{\booksection{\WBNativeTitleLink{'+title+'}}}')
            selected='\u672c\u8282\u4e60\u9898\u7cbe\u9009'
            lines.append(r'\WBNativeSelected{'+key_section+'.selected}{'+str(nsub)+'}{'+selected+r'}{\booksubsection{\WBNativeTitleLink{'+selected+'}}}')
            section=s;kind=None
        if typ!=kind:
            realgroup=headings[(c,s)]['groups'][typ]
            lines.append(r'\WBNativeGroup{net.ch'+f'{c:02}.s{s:02}.{typ}'+'}{'+str(realgroup['ordinal'])+'}{'+realgroup['display']+'}{'+realgroup['render']+'}')
            kind=typ
        # Retain all supplied stem prose, equations, figure/table and continuation
        # macros. Only workbook-specific generic presentation transforms below.
        raw_body=body
        if key=='net.ch05.s02.choice.016':
            # This font group starts immediately before the stem in the native
            # layout and ends *before* the option row. It is not semantic text.
            start=re.search(r'\\bookquestion\b',body);assert start
            _,end=block(body,start.end());assert body[end]=='}',key
            body=body[:end]+body[end+1:]
        if key=='net.ch03.s08.choice.021':
            # Reflow long MAC addresses as intact tokens; old page-specific
            # compression is not needed in a dynamic workbook.
            body=re.sub(r'\\scalebox\{\.92\}\[1\]\{([0-9a-f-]+)\}',lambda m:r'\mbox{'+m.group(1)+'}',body)
            body=re.sub(r'\\mbox\{([0-9a-f]{2}(?:-[0-9a-f]{2}){5})\}',lambda m:r'\allowbreak\mbox{'+m.group(1)+r'}\allowbreak',body)
            # Keep the four intact MAC tokens and break only at original clause
            # punctuation; avoids CJK inter-character no-break around long boxes.
            for clause,nextword in [('如下图所示}，','主机'),('发送一个数据帧，','主机'),('发送一个确认帧，','交换机')]:
                anchor=clause+nextword;assert anchor in body,anchor
                body=body.replace(anchor,clause+r'\hfill\break '+nextword,1)
        if key=='net.ch04.s02.written.005':
            # The native one-line box overflowed the narrower exercise list.
            body=re.sub(r'\\scalebox\{\.938\}\[1\]\{([^{}]+)\}',lambda m:m.group(1),body)
        if typ=='choice':
            body,boxes=re.subn(r'（\s*\\(?:quad|,)\s*）',lambda _:r'\WDChoiceBox{}',body)
            # also allow the ASCII typography used in a handful of source choices
            body,b2=re.subn(r'\(\s*\\quad\s*\)',lambda _:r'\WDChoiceBox{}',body);boxes+=b2
            # The source also uses circled sub-question placeholders, rather than
            # a plain space: retain each actual number and add the same answer box.
            body,b3=re.subn(r'（\s*\\NetCircled\{(\d+)\}\s*）',lambda m:r'\NetCircled{'+m.group(1)+r'}\WDChoiceBox{}',body);boxes+=b3
        else:boxes=0
        body,routing=convert_routing_choices(body)
        body,reference_figures=attach_reference_figures(body,key)
        if key in figure_roles:
            assert key=='net.ch01.s02.choice.036'
            # Original side figure becomes the same vector beneath the stem,
            # before options, in the workbook's independent question block.
            body=body.replace(r'\bookxref{fig:q36-timing}{右图}',r'\bookxref{fig:q36-timing}{下图}')
            needle=r'\NetBookCompactChoices';assert needle in body
            body=body.replace(needle,figure_roles[key]+'\n'+needle,1)
        body,changed_breaks=native_line_breaks(body,key)
        if changed_breaks:layout_breaks[key]=changed_breaks
        body=body.strip()
        assert body
        lines.append(r'\begin{wbproblem}{'+key+'}{'+typ+'}{'+rec[key]['actual_print_label']+'}')
        lines.append(body)
        lines.append(r'\end{wbproblem}')
        ref_keys=sorted(set(re.findall(r'\\(?:bookxref|bookfigref|booksubfigref|booktabref|bookeqref|bookexref)\{([^{}]+)\}',body)))
        ref_records.extend((key,k) for k in ref_keys)
        inputs=sorted(set(re.findall(r'\\input\{([^{}]+)\}',body)))
        for p in inputs:
            if p.startswith('figures/'):assert (ROOT/(p+'.tex')).exists() or (ROOT/p).exists(),(key,p)
        all_records.append({'key':key,'type':typ,'printed_number':rec[key]['actual_print_label'],'start':rec[key]['start_file'],'last':rec[key]['end_file'],'source_span_sha256':sha(raw_body),'workbook_span_sha256':sha(body),'choice_boxes':boxes,'four_choice_sets_regrouped':routing,'references':ref_keys,'inputs':inputs,'reference_figure_dependencies':reference_figures,'external_question_figure':key in figure_roles})
    # Figure references are verified against candidate source and the conditional
    # workbook compile's resolved labels. Never silently manufacture missing images.
    generated='\n'.join(lines)+'\n'
    assert '\\WDAnswer' not in generated and '\\begin{answer' not in generated
    out=ROOT/'workbook'/'workbook-content.tex';out.write_text(generated,encoding='utf-8',newline='\n')
    audit={'question_count':len(q),'answer_key_matches':len(a),'keys_unique':True,'types':dict(Counter(m.group(2) for m in q)),'source':'marked source only','generated_sha256':sha(generated),'records':all_records,'choice_boxes':sum(x['choice_boxes'] for x in all_records),'four_choice_sets_regrouped':sum(x['four_choice_sets_regrouped'] for x in all_records),'cross_source_page_spans':sum(x['start']!=x['last'] for x in all_records),'reference_count':len(ref_records),'external_question_figures':len(figure_roles)}
    audit['layout_only_native_breaks']=layout_breaks
    audit['native_headings']={f'{c}.{s}':v for (c,s),v in headings.items()}
    (ROOT/'workbook'/'export-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in audit.items() if k!='records'},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--sample',action='store_true');a0=ap.parse_args();export(a0.sample)

