from pathlib import Path
import os,json
os.chdir(Path(__file__).resolve().parent)
all_results={}
for name in ['geo','midcourse','tour']:
 ns={'display':print};exec(Path(name+'.py').read_text(),ns)
 all_results.update(ns['results'])
Path('results.json').write_text(json.dumps(all_results,allow_nan=False))
