#!/usr/bin/env python3
"""Preserve Nov26 cumulative marks, add new changes, and prove clean equivalence."""
from pathlib import Path
import re
import shutil
import json
import subprocess
import difflib
from review_periods import ROOT

MACRO=r'''\usepackage{xcolor}
\DeclareRobustCommand{\revisionmark}[1]{{\ifmmode\color{blue}\boldsymbol{#1}\else\leavevmode\color{blue}\bfseries\boldmath #1\fi}}
\pdfstringdefDisableCommands{\def\revisionmark#1{#1}}
'''


def wrap(s):
    return r'\revisionmark{'+s+'}'


def strip_marks(text):
    token=r'\revisionmark{'
    while token in text:
        i=text.index(token);j=i+len(token);depth=1;k=j
        while depth:
            if text[k]=='{' and (k==0 or text[k-1]!='\\'):depth+=1
            elif text[k]=='}' and (k==0 or text[k-1]!='\\'):depth-=1
            k+=1
        text=text[:i]+text[j:k-1]+text[k:]
    return text


def argument(line,command):
    prefix='\\'+command+'{'
    assert line.startswith(prefix),line
    i=len(prefix);depth=1;j=i
    while depth:
        if line[j]=='{' and line[j-1]!='\\':depth+=1
        elif line[j]=='}' and line[j-1]!='\\':depth-=1
        j+=1
    return prefix+wrap(line[i:j-1])+'}'+line[j:]


def main():
    clean=ROOT/'clean_source';marked=ROOT/'marked_source'
    shutil.copytree(clean,marked,dirs_exist_ok=True)
    prev=ROOT/'previous_manuscript'
    oldclean=(prev/'clean_source/main.tex').read_text()
    oldmarked=(prev/'main.tex').read_text()
    # Existing cumulative marks are carried over for every unchanged line.
    maps={}
    for line in oldmarked.splitlines():
        stripped=strip_marks(line)
        if stripped in oldclean.splitlines() and stripped not in maps:maps[stripped]=line
    baseline=subprocess.check_output(['git','show','d6c9ca4:revise1/main.tex'],text=True,cwd=ROOT.parent)
    original_lines=set(baseline.splitlines())
    new=(clean/'main.tex').read_text();lines=[];count=0
    in_equation=False
    for line in new.splitlines():
        if line in maps:
            lines.append(maps[line]);continue
        if line.startswith(r'\begin{equation}'):in_equation=True
        if line.startswith(r'\end{equation}'):in_equation=False
        if line not in original_lines and line.strip() and not line.startswith('%'):
            if line[0].isalpha():
                line=wrap(line);count+=1
            elif any(line.startswith('\\'+cmd+'{') for cmd in ['caption','section','subsection']):
                cmd=next(cmd for cmd in ['caption','section','subsection'] if line.startswith('\\'+cmd+'{'))
                line=argument(line,cmd);count+=1
        lines.append(line)
    markedtext='\n'.join(lines)+'\n'
    # splitlines adds a terminal LF only when absent; clean is normalized here.
    if not new.endswith('\n'):markedtext=markedtext[:-1]
    assert strip_marks(markedtext)==new
    markedtext=markedtext.replace('\\begin{document}',MACRO+'\n\\begin{document}',1)
    (marked/'main.tex').write_text(markedtext)
    for name in ['overall_statistics.tex','orbit_class_statistics.tex','most_observed_objects.tex']:
        prevmarked=(prev/'tables'/name).read_text()
        assert strip_marks(prevmarked)==(clean/'tables'/name).read_text(),name
        (marked/'tables'/name).write_text(prevmarked)
    table=(clean/'tables/period_candidates.tex').read_text()
    tablelines=[]
    for line in table.splitlines():
        if ' & ' in line:
            ending=r'\\' if line.endswith(r'\\') else ''
            body=line[:-2] if ending else line
            line=' & '.join(wrap(cell.strip()) if cell.strip() else cell for cell in body.split('&'))+ending
        elif line.startswith(r'\caption{'):line=argument(line,'caption')
        elif line.startswith(r'\multicolumn'): # mark only final argument
            match=re.match(r'(\\multicolumn\{9\}\{[lr]\})\{(.*)\}(.*)',line)
            if match:line=match[1]+'{'+wrap(match[2])+'}'+match[3]
        elif line.startswith(r'\noindent '):line=r'\noindent '+wrap(line[len(r'\noindent '):])
        tablelines.append(line)
    markedtable='\n'.join(tablelines)+'\n'
    # Cell spacing is intentional but exact clean comparison needs whitespace normalization.
    normalize=lambda s:re.sub(r'\s+','',s)
    assert normalize(strip_marks(markedtable))==normalize(table)
    (marked/'tables/period_candidates.tex').write_text(markedtable)
    manifest=dict(baseline='d6c9ca4',previous_markup_preserved=True,
        new_marked_lines=count,clean_equivalence=True,
        table_equivalence='exact for non-LC tables; whitespace-normalized for new table',
        baseline_diff='analysis/from_submission.diff')
    (ROOT/'analysis/marking_validation.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (ROOT/'analysis/from_submission.diff').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),new.splitlines(True),fromfile='submitted/main.tex',tofile='20261127/main.tex')))
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':main()
