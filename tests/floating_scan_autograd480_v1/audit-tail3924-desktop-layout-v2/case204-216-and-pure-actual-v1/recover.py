#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,stat
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);a=p.parse_args();h=Path(__file__).resolve().parent
 raw=(h/'original-index.json').read_bytes();assert pin(raw)=={"bytes":6941,"sha256":"2ab4ff08ebe9f3a9e59e7a4227fe08bba22419139cec39210790c7a19aaeb701"}
 index=json.loads(raw);a.output.mkdir(parents=True,exist_ok=False);rows=[]
 for r in index['files']:
  name=Path(r['path']);assert not name.is_absolute() and '..'not in name.parts and name.as_posix()==r['path']
  stored=(h/r['stored_path']).read_bytes();assert pin(stored)==r['stored']
  b=base64.b64decode(stored.strip(),validate=True) if r['encoding']=='base64' else stored
  assert pin(b)=={k:r[k] for k in ('bytes','sha256')}
  target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(b)
  target.chmod(r['mode']);assert target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==r['mode'];rows.append(r['path'])
 print(json.dumps(dict(status='PASS_COMPLETE14_ORIGINAL_CASE_FILES',files=len(rows),cases=2,native_executed=False,reference_reexecuted=False),sort_keys=True))
if __name__=='__main__':main()
