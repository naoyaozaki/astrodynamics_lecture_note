"""Build a standalone transfer demo from a notebook's exported JSON.
Usage: python build_demo.py trajectory.json trajectory.html
"""
import json,sys
from pathlib import Path
records=json.loads(Path(sys.argv[1]).read_text())
if not isinstance(records,list) or not all('xy' in r and 'name' in r for r in records):
    raise ValueError('Expected a list of named paths with xy coordinates in au.')
for r in records:
    if not all(len(p)==2 and all(isinstance(v,(int,float)) for v in p) for p in r['xy']):
        raise ValueError('Each trajectory sample must have two numeric coordinates.')
page=Path(__file__).with_name('template.html').read_text().replace('DATA',json.dumps(records,allow_nan=False).replace('</',r'<\/'))
Path(sys.argv[2]).write_text(page)
print('Saved',sys.argv[2])
