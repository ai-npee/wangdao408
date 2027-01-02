\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{wdbook}[2026/12/17 v0.1 Shared 408 reconstruction]
\DeclareOption{book}{}\DeclareOption{print}{}\DeclareOption{original}{}
\ProcessOptions\relax
\LoadClass[UTF8,scheme=plain,fontset=fandol,twoside,openany,10pt]{ctexbook}
\RequirePackage[paperwidth=541bp,paperheight=754bp,inner=57bp,outer=64bp,top=75.5bp,bottom=58bp,noheadfoot]{geometry}
\RequirePackage{amsmath,amssymb,tabularx,booktabs,xcolor,tikz,enumitem,fancyvrb,etoolbox}
\usetikzlibrary{arrows.meta,positioning,calc,decorations.pathreplacing}
\RequirePackage[unicode,hidelinks,bookmarksnumbered=true]{hyperref}
\IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{}}
\IfFontExistsTF{Liberation Mono}{\setmonofont{Liberation Mono}}{}
\definecolor{wdgray}{gray}{.855}\definecolor{wdcodebg}{gray}{.905}
\newcommand\wdsize[2]{\fontsize{#1bp}{#2bp}\selectfont}
\newcommand\wdnormal{\wdsize{10.2}{15.2}\setlength\parindent{20.6bp}\setlength\parskip{0pt}\setlength\abovedisplayskip{2bp}\setlength\belowdisplayskip{2bp}\setlength\abovedisplayshortskip{1bp}\setlength\belowdisplayshortskip{1bp}}
\AtBeginDocument{\pagestyle{empty}\raggedbottom\wdnormal\emergencystretch=1.2em\relax}
\newcommand\booktitle[1]{\gdef\wdtitle{#1}\hypersetup{pdftitle={2027 年#1考研复习指导}}}
\def\wdtitle{}\def\wdchapter{}\def\wdopener{0}\newif\ifwdheader\wdheaderfalse
\newcommand\wdnum{\colorbox{wdgray}{\makebox[28.5bp][c]{\rule[-3.65bp]{0pt}{14.25bp}\sffamily\wdsize{10}{13}\thepage}}}
\AddToHook{shipout/foreground}{\ifwdheader\ifnum\value{page}=\wdopener\relax\else
\begingroup\setlength\unitlength{1bp}\setlength\fboxsep{0pt}\wdsize{10.2}{14}\ifodd\value{page}
\put(55,-61.9){\rule{423bp}{.7bp}}\put(56.5,-57.3){\makebox[420bp][c]{第\,\thechapter\,章\quad\wdchapter}}\put(448,-57.1){\wdnum}
\else
\put(63.75,-61.9){\rule{423bp}{.7bp}}\put(65,-57.3){\makebox[420bp][c]{2027\,年\wdtitle 考研复习指导}}\put(65.25,-57.1){\wdnum}
\fi\endgroup\fi\fi}
\newcounter{wdpoint}[subsection]\newcounter{wdgroup}[subsection]\newcounter{wdquestion}[wdgroup]\newcounter{wdsubfig}
\renewcommand\thefigure{\arabic{chapter}.\arabic{figure}}
\renewcommand\thesection{\arabic{chapter}.\arabic{section}}
\renewcommand\thesubsection{\thesection.\arabic{subsection}}
\newcommand\bookproof[7]{\clearpage\setcounter{page}{#1}\setcounter{chapter}{#2}\gdef\wdchapter{#3}\setcounter{section}{#4}\setcounter{subsection}{#5}\setcounter{wdpoint}{#6}\setcounter{figure}{#7}\global\wdheadertrue\wdnormal}
\newcommand\bookkai[1]{{\kaishu #1}}\newcommand\bookbold[1]{{\bfseries #1}}\newcommand\bookhei[1]{{\heiti #1}}
\newenvironment{booktext}{\par\ignorespaces}{\par}
\newcommand\bookfootnote[1]{\footnote{#1}}
\newcommand\bookbookmarkmodule[2]{\clearpage\pdfbookmark[0]{#1}{#2}}
\newcommand\bookmaketoc{\tableofcontents}
\newcommand\bookinput[2]{\ifnum#1<1 \ClassError{wdbook}{Invalid start}{}\fi\ifnum#2<#1 \ClassError{wdbook}{Inverted page range}{}\fi\wdload{#1}{#2}}
\def\wdload#1#2{\edef\wdfile{pages/pages-\ifnum#1<100 0\fi\ifnum#1<10 0\fi\number#1.tex}\input{\wdfile}\ifnum#1<#2 \edef\wdnext{\noexpand\wdload{\number\numexpr#1+1\relax}{#2}}\expandafter\wdnext\fi}
\newcommand\bookchapter[1]{\clearpage\refstepcounter{chapter}\xdef\wdopener{\arabic{page}}\global\wdheadertrue\gdef\wdchapter{#1}\addcontentsline{toc}{chapter}{第\thechapter 章\quad #1}\noindent\begin{tikzpicture}[remember picture,overlay,x=1bp,y=-1bp]\begin{scope}[shift={(current page.north west)}]\fill[wdgray](0,77.2)rectangle(541,167.2);\draw[black!35,line width=.35bp](0,172)--(541,172);\node[anchor=base west,inner sep=0pt] at (57,120){\heiti\wdsize{16}{18}第\enspace{\itshape\rmfamily\wdsize{53}{53}\thechapter}\enspace 章};\node[inner sep=0pt]at(266.8,148){\bfseries\wdsize{23.5}{26}#1};\end{scope}\end{tikzpicture}\par\nobreak\vspace{106bp}}
\newcommand\bookrole[1]{\par\addvspace{4.5bp}\noindent\hspace*{16bp}{\heiti 【#1】}\par\nobreak\vspace{2.5bp}}
\newcommand\booksection[2][]{\par\addvspace{9bp}\refstepcounter{section}\addcontentsline{toc}{section}{\protect\numberline{\thesection}#2}\noindent\tikz[baseline=(wdsec.base)]\node[fill=wdgray,circle,minimum size=26.5bp,inner sep=0pt](wdsec){\bfseries\wdsize{14.5}{17}\ifstrequal{#1}{extra}{*}{}\thesection};\hspace{10bp}{\heiti\wdsize{14}{18}#2}\hspace{6bp}{\color{black!50}\leaders\hrule height5bp depth-3.8bp\hfill}\null\par\nobreak\vspace{5bp}}
\newcommand\booksubsection[1]{\par\addvspace{6bp}\refstepcounter{subsection}\addcontentsline{toc}{subsection}{\protect\numberline{\thesubsection}#1}\noindent\hspace*{20.6bp}{\wdsize{12}{16}\bfseries\thesubsection\quad{\mdseries\heiti #1}}\par\nobreak\vspace{3bp}}
\newCJKfontfamily\wdsemikai[AutoFakeBold=2]{FandolKai-Regular.otf}
\newcommand\bookpoint[2][]{\par\addvspace{2.5bp}\refstepcounter{wdpoint}\noindent\hspace*{20.6bp}{\bfseries\ifstrequal{#1}{extra}{*}{}\arabic{wdpoint}．{\wdsemikai #2}}\par\nobreak\vspace{1.7bp}}
\newcommand\bookgroup[1]{\par\addvspace{3bp}\refstepcounter{wdgroup}\noindent\hspace*{20.6bp}{\bfseries\wdsemikai\chinese{wdgroup}、#1}\par\nobreak\vspace{2bp}}
\newcommand\booktrack[1]{\par\addvspace{2bp}\noindent\hspace*{20.6bp}\begin{tikzpicture}[x=1bp,y=1bp,baseline=0bp]\fill[black!50,rounded corners=1bp](0,-1.8)--(34,-1.8)--(36,7)--(2,7)--cycle;\node[inner sep=0pt,text=white,anchor=base]at(18,0){\heiti\wdsize{7.3}{8}考点追踪};\fill[black!42](40,0)--(40,6)--(44,3)--cycle;\fill[black!21](44,0)--(44,6)--(48,3)--cycle;\end{tikzpicture}\hspace{3bp}{\heiti\wdsize{7.6}{10}#1}\par\nobreak\vspace{.4bp}}
\newenvironment{bookmap}{\par\begingroup\centering\wdsize{7.7}{10}}{\par\endgroup}
\newcommand\wdcnitem{（\chinese{enumi}）}
\newenvironment{bookoutline}{\begin{enumerate}[label=\wdcnitem,nosep,leftmargin=46bp,labelwidth=31bp,labelsep=0bp,align=right]}{\end{enumerate}}
\newcommand\bookdetail[1]{\par\noindent #1}
\newenvironment{booksteps}{\begin{enumerate}[nosep,label=\arabic*）,leftmargin=36bp,labelwidth=15.4bp,labelsep=0pt,align=left]}{\end{enumerate}}
\newenvironment{bookbullets}{\begin{itemize}[nosep,label=\textbullet,leftmargin=31bp,labelwidth=10.4bp,labelsep=0pt,align=left]}{\end{itemize}}
\newcommand\bookquestion[1]{\par\refstepcounter{wdquestion}\noindent\hspace*{20.6bp}\makebox[20.4bp][l]{\bfseries\ifnum\value{wdquestion}<10 0\fi\arabic{wdquestion}.}#1\par\nobreak}
\newcommand\bookfigure[3]{\par\addvspace{4bp}\begingroup\centering\setcounter{wdsubfig}{0}\refstepcounter{figure}\label{#3}\noindent\input{#1}\par\nobreak\vspace{2bp}{\wdsize{9}{12}图\,\thefigure\quad #2\par}\endgroup\addvspace{3bp}}
\newcommand\bookfigref[1]{图\,\ref{#1}}\newcommand\booknextfigref{图\,\thechapter.\number\numexpr\value{figure}+1\relax}
\newcommand\booksubfig[1]{\stepcounter{wdsubfig}(\alph{wdsubfig})\enspace #1}
\newcommand\booksubfigref[2]{\bookfigref{#1}(\@alph{#2})}
\newcounter{wdoption}
\newcommand\wdoptionbox[2]{\stepcounter{wdoption}\makebox[#1][l]{\makebox[16bp][l]{\Alph{wdoption}.}#2}}
% Opt-in for atypically long choices in mode=vertical; reserve the 16bp label.
\newcommand\bookwrappedoption[1]{\parbox[t]{363bp}{\raggedright\noindent#1}}
% Fixed-page fallback for exceptional one-line code: preserve baseline and font height.
\newcommand\bookfitoption[1]{\resizebox{363bp}{\height}{#1}}
\newcommand\wdrow[1]{\par\noindent\hspace*{41bp}#1\par}
\newcommand\bookchoices[5][mode=auto]{\setcounter{wdoption}{0}\begingroup\def\wdmode{#1}\ifstrequal{#1}{mode=auto}{\def\wdmode{mode=four}\@for\wdcandidate:={#2},{#3},{#4},{#5}\do{\settowidth{\@tempdima}{\wdcandidate}\ifdim\@tempdima>76bp\def\wdmode{mode=two}\fi}\@for\wdcandidate:={#2},{#3},{#4},{#5}\do{\settowidth{\@tempdima}{\wdcandidate}\ifdim\@tempdima>164bp\def\wdmode{mode=vertical}\fi}}{}\ifdefstring{\wdmode}{mode=four}{\wdrow{\wdoptionbox{94bp}{#2}\wdoptionbox{94bp}{#3}\wdoptionbox{94bp}{#4}\wdoptionbox{94bp}{#5}}}{\ifdefstring{\wdmode}{mode=two}{\wdrow{\wdoptionbox{179bp}{#2}\wdoptionbox{200bp}{#3}}\wdrow{\wdoptionbox{179bp}{#4}\wdoptionbox{200bp}{#5}}}{\wdrow{\wdoptionbox{379bp}{#2}}\wdrow{\wdoptionbox{379bp}{#3}}\wdrow{\wdoptionbox{379bp}{#4}}\wdrow{\wdoptionbox{379bp}{#5}}}}\endgroup}
\newcommand\bookthreechoices[3]{\setcounter{wdoption}{0}\wdrow{\wdoptionbox{126bp}{#1}\wdoptionbox{126bp}{#2}\wdoptionbox{126bp}{#3}}}
\RequirePackage{framed}
\newenvironment{bookcode}{\VerbatimEnvironment\par\begingroup\setlength{\topsep}{0pt}\setlength{\partopsep}{0pt}\setlength{\fboxsep}{0pt}\setlength{\FrameSep}{0pt}\setlength{\OuterFrameSep}{0pt}\def\FrameCommand{\colorbox{wdcodebg}}\begin{MakeFramed}{\advance\hsize-\width\FrameRestore}\begin{Verbatim}[xleftmargin=43bp,formatcom=\wdsize{8.5}{10.5}]}{\end{Verbatim}\end{MakeFramed}\endgroup\par}
\endinput
