#!/usr/bin/env python3
"""Check compiled PDFs and actual blue/bold font usage; run with PDF Python."""
import json
import re
from pathlib import Path
import pdfplumber

ROOT=Path(__file__).resolve().parents[1]
out={}
for mode in ['clean','marked']:
    log=(ROOT/f'output/manuscript_{mode}.log').read_text()
    assert not re.search(r'Overfull|undefined|Missing character',log,re.I)
    with pdfplumber.open(ROOT/f'output/manuscript_{mode}.pdf') as doc:
        counts=[]
        for i,page in enumerate(doc.pages,1):
            blue=[c for c in page.chars if c.get('non_stroking_color')==(0,0,1)]
            # Nimbus Roman "Medi" is the embedded Times bold face; bold math uses
            # the Computer Modern CMBX, CMMIB and CMBSY families.
            bold=[c for c in blue if re.search(r'Medi|CMBX|CMMIB|CMBSY|Bold',c['fontname'])]
            counts.append(dict(page=i,blue_chars=len(blue),blue_bold_chars=len(bold)))
        out[mode]=dict(pages=len(doc.pages),page_colors=counts)
assert out['clean']['pages']==out['marked']['pages']==23
assert all(out['marked']['page_colors'][i]['blue_bold_chars']>1000 for i in [17,18,19])
(ROOT/'analysis/pdf_checks.json').write_text(json.dumps(out,indent=2)+'\n')
print('23-page clean/marked PDFs passed logs and actual embedded-font checks.')
