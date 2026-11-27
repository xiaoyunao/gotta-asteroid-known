#!/usr/bin/env python3
"""Package sources and the exact inputs needed to reproduce this revision."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
files=[]
for directory in ['clean_source','marked_source','scripts','analysis','final_data',
                  'handoff/input','handoff/audit','handoff/code_review','handoff/style_reference']:
    files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file()
                 and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.aux','.out','.log'])
for name in ['README.md','PLAN.md','WORKLOG.md','TASK.md','REVISION_LOG.md','CHANGES_DETAILED.md',
             'paper_period_results.csv','figure_selection.csv',
             'handoff/README.md','handoff/MANIFEST.sha256','handoff/COLLABORATOR_CLARIFICATIONS_20261127.txt',
             'previous_manuscript/main.tex','previous_manuscript/clean_source/main.tex',
             'previous_manuscript/REVISION_NOTES_20261126.md']:
    files.append(ROOT/name)
for directory in ['previous_manuscript/tables','previous_manuscript/clean_source/tables']:
    files.extend((ROOT/directory).glob('*.tex'))
files=sorted(set(files))
manifest={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
          for p in files if p.name!='package_manifest.json'}
(ROOT/'analysis/package_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
files=sorted(set(files+[ROOT/'analysis/package_manifest.json']))
archive=ROOT/'output/GOTTA_lightcurve_revision_20261127_source.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,'lightcurve_revision_20261127/'+p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name,sha in manifest.items():
        assert hashlib.sha256(z.read('lightcurve_revision_20261127/'+name)).hexdigest()==sha
print(f'Packaged and hash-verified {len(files)} files; {archive.stat().st_size:,} bytes.')
