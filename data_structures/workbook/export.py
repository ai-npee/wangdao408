"""Generate data-structures workbook from native question-role marks only.

Never reads an answer block, separate question bank, or original scan. The exact
native source remains intact. Only author-role metadata and workbook layout
wrappers are transformed; copied shared figures are original local TeX artwork.
"""
from pathlib import Path
import re, argparse, collections, hashlib, json
ROOT=Path(__file__).resolve().parent.parent
QRE=re.compile(r'\\WDQuestionBegin\{([^{}]+)\}\{([^{}]+)\}%\s*(.*?)\\WDQuestionEnd%',re.S)

def arg(s,i):
    while i<len(s) and s[i].isspace():i+=1
    if i>=len(s) or s[i]!='{':raise ValueError('argument missing')
    a=i+1;i+=1;depth=1
    while i<len(s):
        if s[i]=='\\':i+=2;continue
        if s[i]=='{':depth+=1
        elif s[i]=='}':
            depth-=1
            if not depth:return s[a:i],i+1
        i+=1
    raise ValueError('unclosed group')

def command(s,name,n):
    if not s.startswith('\\'+name):raise ValueError(name)
    pos=len(name)+1; args=[]
    for i in range(n):
        a,pos=arg(s,pos);args.append(a)
    return args,pos

def normalize_manual_options(body):
    """Unify simple 4-option native rows; keep compound subquestion/figure layouts."""
    lines=body.splitlines(keepends=True);out=[];i=0;converted=0
    while i<len(lines):
        if lines[i].strip()!=r'\setcounter{wdoption}{0}':out.append(lines[i]);i+=1;continue
        j=i+1;opts=[]
        while j<len(lines):
            t=lines[j].strip(); found=[]
            if t.startswith(r'\wdrow{'):
                try:
                    (x,),end=command(t,'wdrow',1)
                    if t[end:].strip():break
                    while x.strip():
                        x=x.lstrip();a,k=command(x,'wdoptionbox',2);found.append(a[1]);x=x[k:]
                except ValueError:break
            elif t.startswith(r'\DSWrapChoice{'):
                try:
                    (x,),end=command(t,'DSWrapChoice',1)
                    if t[end:].strip():break
                    found=[x]
                except ValueError:break
            else:break
            opts+=found;j+=1
        if len(opts)==4:
            out.append(r'\WDChoices'+''.join('{'+v+'}' for v in opts)+'\n');i=j;converted+=1
        else:out.append(lines[i]);i+=1
    return ''.join(out),converted

def main():
    pa=argparse.ArgumentParser();pa.add_argument('--output',type=Path,default=ROOT/'workbook'/'workbook-content.tex');pa.add_argument('--audit',type=Path);args=pa.parse_args()
    source=''.join(p.read_text(encoding='utf8') for p in sorted((ROOT/'pages').glob('pages-*.tex')))
    # Read the real native heading sequence, including title-footnote and
    # printed-star helpers. Exercise counters are from this sequence, never
    # renumbered from the smaller question-only table of contents.
    chapters={};sections={};selected={};groups={};qhead={};section_inline_notes={}
    ch=sec=sub=grp=0; group_title=group_macro=None
    heading_re=r'\\(bookchapter|booksection|DSExtraSectionNote|DSSectionInlineNote|booksubsection|DSSubsectionNote|DSSubsectionPrintedStar|bookgroup|bookplainquestiongroup|WDQuestionBegin)(?:\[[^\]]*\])?\{([^{}]*)\}'
    for m in re.finditer(heading_re,source):
        macro,title=m.groups()
        if macro=='bookchapter':
            ch+=1;sec=sub=grp=0;chapters[ch]=title
        elif macro in ('booksection','DSExtraSectionNote','DSSectionInlineNote'):
            sec+=1;sub=grp=0
            sections[(ch,sec)]=(title,macro=='DSExtraSectionNote' or '[extra]' in m.group())
            if macro=='DSSectionInlineNote':
                note_args,_=command(source[m.start():],macro,5)
                assert note_args[0]==title
                section_inline_notes[(ch,sec)]=note_args
        elif macro in ('booksubsection','DSSubsectionNote','DSSubsectionPrintedStar'):
            sub+=1;grp=0
            if title=='本节试题精选':selected[(ch,sec)]=(sub,title)
        elif macro in ('bookgroup','bookplainquestiongroup'):
            grp+=1;group_title=title;group_macro=macro
        else:
            q=re.fullmatch(r'ds\.ch(\d\d)\.s(\d\d)\.(choice|multi|written)\.(\d{3})',title)
            assert q and (ch,sec)==(int(q[1]),int(q[2])) and selected[(ch,sec)][0]==sub,title
            kind='choice' if q[3]=='multi' else q[3]
            head=(grp,group_title,group_macro)
            assert groups.setdefault((ch,sec,kind),head)==head,title
            qhead[title]=head
    assert len(chapters)==8 and len(sections)==32 and len(selected)==30 and len(groups)==57 and len(qhead)==805
    assert {k for k,v in groups.items() if v[2]=='bookplainquestiongroup'}=={(2,1,'choice'),(3,4,'choice'),(8,1,'choice')}
    records=[m.groups() for m in QRE.finditer(source)];assert len(records)==805 and len({k for k,t,b in records})==805
    answers=set(re.findall(r'\\WDAnswerBegin\{([^{}]+)\}\{([^{}]+)\}',source));assert {(k,t) for k,t,b in records}==answers
    kinds=collections.Counter(t for k,t,b in records);assert kinds=={'choice':640,'multi':1,'written':164}
    # True original side diagrams can follow a neighboring question visually.
    # Explicit source figure role links each drawing to its real referencing stem;
    # do not duplicate it into the adjacent unrelated question.
    figs=collections.defaultdict(list)
    for m in re.finditer(r'\\WDQuestionFigureBegin\{([^{}]+)\}%\s*(.*?)\\WDQuestionFigureEnd%',source,re.S):
        key,fig=m.groups();figs[key].append(fig.strip())
    assert len(figs)==3 and sum(len(v) for v in figs.values())==3
    out=[];prev_ch=prev_sec=prev_group=None;stats=collections.Counter();shared=[];keys=[];position_updates=[];option_figure_moves=[];restored_side=[];side_inside_moves=[]
    side_fallback=set()
    for k,t,b in records:
        mm=re.fullmatch(r'ds\.ch(\d\d)\.s(\d\d)\.(choice|multi|written)\.(\d{3})',k);assert mm and mm[3]==t
        ch,sec,num=int(mm[1]),int(mm[2]),int(mm[4]);group='choice' if t=='multi' else t;sk=f'ds.ch{ch:02}.s{sec:02}'
        if ch!=prev_ch:
            out.append(r'\WBNativeChapter{ds.ch'+f'{ch:02}'+'}{'+str(ch)+'}{'+chapters[ch]+'}')
            prev_ch=ch;prev_sec=prev_group=None
        if sec!=prev_sec:
            st,extra=sections[(ch,sec)]
            # Preserve the original section title and authentic inline
            # title footnote. This is a source heading note, not an answer.
            if (ch,sec) in section_inline_notes:
                note=section_inline_notes[(ch,sec)]
                render=r'\DSSectionInlineNote{'+note[0]+r'}{\WBNativeTitleLink{'+note[1]+r'}}{\WBNativeTitleLink{'+note[2]+'}}{'+note[3]+'}{'+note[4]+'}'
            else:
                render=r'\booksection'+('[extra]' if extra else '')+r'{\WBNativeTitleLink{'+st+'}}'
            out.append(r'\WBNativeSection{'+sk+'}{'+str(sec)+'}{'+st+'}{'+render+'}')
            subnum,subtitle=selected[(ch,sec)]
            out.append(r'\WBNativeSelected{'+sk+'.selected}{'+str(subnum)+'}{'+subtitle+r'}{\booksubsection{\WBNativeTitleLink{'+subtitle+'}}}')
            prev_sec=sec;prev_group=None
        if group!=prev_group:
            gn,gt,gm=groups[(ch,sec,group)]
            visible=gt if gm=='bookplainquestiongroup' else ('一、' if gn==1 else '二、')+gt
            out.append(r'\WBNativeGroup{'+sk+'.'+group+'}{'+str(gn)+'}{'+visible+'}{'+chr(92)+gm+r'{\WBNativeTitleLink{'+gt+'}}}')
            prev_group=group
        # Remove only source-page comments and old narrow side-layout wrappers;
        # the native page files and their visual appearance are untouched.
        b=re.sub(r'^% Source page:[^\n]*\n','',b,flags=re.M)
        is_side=('\\DSSideUnnumbered{' in b or k in figs) and k not in side_fallback
        if is_side:
            # Restore true native side-panel composition, rather than moving
            # its figure under the question. The actual source left widths
            # and right figure widths are retained. For cross-item original
            # minipages, close the true owner's panel before attaching its
            # independent original diagram; its next unrelated question is
            # still exported without any copied figure.
            lead=re.match(r'\s*\\begin\{dssidetext\}\[([^]]+)\]\s*',b)
            left=re.search(r'\\begin\{dssidetext\}\[([^]]+)\]',b)
            assert left,k
            if k in figs:
                assert b.count(r'\begin{dssidetext}')==1 and r'\end{dssidetext}' not in b,k
                b+='\n'+r'\end{dssidetext}%'+ '\n'
                for f in figs[k]:
                    (width,label,art),_=command(f,'DSSideUnnumbered',3)
                    assert re.search(r'\\bookxref\{'+re.escape(label)+r'\}',b),k
                    b+=f+'\n'
                    shared.append({'question':k,'actual_original_figure_label':label,'figure_used_once':True})
            fig=re.search(r'\\DSSideUnnumbered\{',b);assert fig,k
            argv,used=command(b[fig.start():],'DSSideUnnumbered',3)
            if k in {'ds.ch05.s04.choice.013','ds.ch06.s04.choice.040'}:
                # Native source placed the right picture after C and put D
                # on the following row/folio. In a measured workbook panel,
                # D can remain in its true left option column, below C.
                close=b.index(r'\end{dssidetext}')
                end=fig.start()+used
                tail=b[end:].strip()
                assert tail.startswith(r'\DSWrapChoice') and tail.count(r'\DSWrapChoice')==1,k
                b=b[:close]+tail+'\n'+b[close:end]+'\n'
                side_inside_moves.append({'question':k,'figure_label':argv[1],'reason':'place original D after C within original left panel'})
            if lead:
                # wbproblem normally renders its native exercise number
                # before the stem. Open the original left minipage from
                # that label hook so the number stays INSIDE the panel.
                out.append(r'\DSNativeSideLead{'+k+'}{'+left[1]+'}')
                b=b[:lead.start()]+b[lead.end():]
                b=b.replace(r'\end{dssidetext}',r'\DSEndNativeSideLead',1)
            restored_side.append({'question':k,'figure_label':argv[1],'left_width':left[1],'right_width':argv[0],'label_inside_panel':bool(lead),'source_position_words_preserved':True})
        else:
            b=re.sub(r'\\begin\{dssidetext\}(?:\[[^\]]*\])?\s*','',b)
            b=re.sub(r'\\end\{dssidetext\}%?\s*','\n',b)
            b,x=normalize_manual_options(b);stats['manual_text_option_sets_unified']+=x
            if k in figs:
                for f in figs[k]:
                    (width,label,art),_=command(f,'DSSideUnnumbered',3)
                    assert re.search(r'\\bookxref\{'+re.escape(label)+r'\}',b),k
                    b+='\n'+f+'\n'
                    shared.append({'question':k,'actual_original_figure_label':label,'figure_used_once':True})
            # The original side-panel artwork is now below its stem in the workbook.
            # Change only the matching visible positional reference, not any fact or
            # original native source. Keep A-D continuous when a figure originally
            # interrupted the side-panel option flow.
            side_figs=[]
            for sm in re.finditer(r'\\DSSideUnnumbered\{',b):
                argv,used=command(b[sm.start():],'DSSideUnnumbered',3)
                side_figs.append((sm.start(),sm.start()+used,argv[1]))
            for _,_,figlabel in side_figs:
                for oldword,newword in [('右图','下图'),('右侧','下方'),('右边','下方')]:
                    old=r'\bookxref{'+figlabel+'}{'+oldword+'}'
                    if old in b:
                        nright=b.count(old);b=b.replace(old,r'\bookxref{'+figlabel+'}{'+newword+'}')
                        position_updates.append({'question':k,'figure_label':figlabel,'old':oldword,'new':newword,'count':nright})
            if t in ('choice','multi') and side_figs:
                opts=re.compile(r'\\(?:bookchoices|DSGraphChoices|WDChoices|DSWrapChoice(?:s)?|wdrow|wdoptionbox|DSNarrowFour|DSNarrowTwo)\b')
                move=[]
                # Re-find offsets because the right/below word replacements have changed
                # no ASCII length but Unicode positions remain safely recomputed.
                for sm in re.finditer(r'\\DSSideUnnumbered\{',b):
                    argv,used=command(b[sm.start():],'DSSideUnnumbered',3);stop=sm.start()+used
                    if opts.search(b[:sm.start()]) and opts.search(b[stop:]):
                        move.append((sm.start(),stop,b[sm.start():stop],argv[1]))
                for start,stop,_,lbl in reversed(move):b=b[:start]+b[stop:]
                for _,_,figure,lbl in move:
                    b+='\n'+figure+'\n';option_figure_moves.append({'question':k,'figure_label':lbl,'reason':'keep original A–D choices contiguous'})
        if t in ('choice','multi'):
            # Verified 662 true original bracket spaces, including five stem
            # continuations outside the lead macro. Never match plain function ().
            blank=re.compile(r'[（(][ \t]*(?:\\(?:quad|enspace|qquad)(?![A-Za-z])|\\[,;:! ]|[ \t])+[）)]')
            b,nblank=blank.subn(lambda m:r'\WDChoiceBox{}',b)
            stats['choice_blank_boxes']+=nblank
            # Eight circled placeholders are actual sub-item answer blanks;
            # preserve original circled numeral and give each its own square.
            circle=re.compile(r'[（(][ \t]*\\bookcircled\{(\d+)\}[ \t]*[）)]')
            b,ncircle=circle.subn(lambda m:r'\bookcircled{'+m[1]+r'}\WDChoiceBox{}',b)
            stats['circled_choice_blank_boxes']+=ncircle
            if k=='ds.ch08.s02.choice.009':
                # Long original pair of inline mathematical sequences needs
                # an allowed line break before the indivisible native blank.
                old=r'则采用的是\WDChoiceBox{}'
                assert b.count(old)==1,k
                b=b.replace(old,r'则采用的是\allowbreak\WDChoiceBox{}')
            if k=='ds.ch08.s06.multi.004':
                # Added full-width native blank after each original circle
                # can need a legal line break before the second answer cue.
                # Keep both cue and blank together; do not shorten the stem.
                old=r'的是\bookcircled{2}\WDChoiceBox{}'
                assert b.count(old)==1,k
                b=b.replace(old,r'的是\linebreak[3]\bookcircled{2}\WDChoiceBox{}')
                old3=r'的有\bookcircled{3}\WDChoiceBox{}'
                assert b.count(old3)==1,k
                b=b.replace(old3,r'的有\hfill\break\bookcircled{3}\WDChoiceBox{}')
                note='（注：多选题）'
                assert b.count(note)==1,k
                b=b.replace(note,r'\mbox{'+note+'}')
        assert not re.search(r'\\(?:WDAnswer\w*|bookanswer|DSAnswerStep|DSAnswerGraphic|DSAnswerFigure)\b|\\begin\{(?:answer|answerkey|dsanswersteps)\}',b),k
        assert not re.search(r'\\input\{[^{}]*answer[^{}]*\}',b,re.I),k
        assert not re.search(r'\\(?:bookxref|bookfigref|ref)\{(?:ans|a):',b),k
        stack=[]
        for m in re.finditer(r'\\(begin|end)\{([^{}]+)\}',b):
            z,e=m.groups()
            if z=='begin':stack.append(e)
            else:assert stack and stack.pop()==e,(k,e,stack)
        assert not stack,(k,stack)
        out += [r'\begin{wbproblem}{'+k+'}{'+t+'}{'+f'{num:02}.'+'}',b.strip(),r'\end{wbproblem}'];keys.append(k)
    assert len(shared)==3 and stats['choice_blank_boxes']==662 and stats['circled_choice_blank_boxes']==8,(shared,stats)
    data='\n'.join(out)+'\n';args.output.write_text(data,encoding='utf8')
    report={'questions':len(keys),'types':dict(kinds),'native_headings':{'chapters':len(chapters),'sections_with_exercises':len(selected),'question_subsections':[[f'{c}.{s}.{sub}',title] for (c,s),(sub,title) in selected.items()],'groups':len(groups),'plain_groups':[f'{c}.{s}.{g}' for (c,s,g),(_,_,m) in groups.items() if m=='bookplainquestiongroup'],'actual_title_notes_preserved':[[f'{c}.{sec}',a[3],a[4]] for (c,sec),a in section_inline_notes.items()]},'original_side_figures_attached_once_to_true_referencing_item':shared,'plain_choice_blank_boxes':stats['choice_blank_boxes'],'circled_choice_blank_boxes':stats['circled_choice_blank_boxes'],'actual_choice_blank_boxes':stats['choice_blank_boxes']+stats['circled_choice_blank_boxes'],'position_word_updates':position_updates,'original_side_layouts_restored':restored_side,'original_left_option_contiguity_repairs':side_inside_moves,'side_figures_reordered_to_keep_options_contiguous':option_figure_moves,'native_source_questions_only':True,'manual_text_option_sets_unified':stats['manual_text_option_sets_unified'],'output_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}
    if args.audit:args.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
