#!/usr/bin/env python3
"""Package manuscript, reproducibility scripts, audits and the revision report."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT/'main.tex').read_text()
files = {'main.tex','compile_local.tex','raa.cls','raa.bst','README.md','WORKLOG.md',
         'PLAN.md','REVISION_LOG.md','CHANGES_DETAILED.md','REVISION_DETAILS.html'}
files.update(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', text))
files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'tables').glob('*.tex'))
files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'scripts').rglob('*.py'))
files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'analysis').iterdir()
             if p.is_file() and p.name != 'package_manifest.json')
files.update(['audit/baseline_manifest.json','audit/comparison.json','audit/compare_baseline.py'])
files.update(['reference/CODEX_REVISION_BRIEF.md','reference/finals2000A.all',
              'reference/GOTTA_Prototype__Known_Asteroid_Extraction_and_Statistical_Performance_Evaluation.zip'])
manifest = {n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in sorted(files)}
(ROOT/'analysis/package_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
files.add('analysis/package_manifest.json')
out = ROOT/'build/revise1_source.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in sorted(files):
        z.write(ROOT/name,'revise1/'+name)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for name, sha in manifest.items():
        assert hashlib.sha256(z.read('revise1/'+name)).hexdigest() == sha
print(f'Packaged and verified {len(files)} files: {out.stat().st_size:,} bytes')
