#!/usr/bin/env python3
"""Read only bounded known reference/archive locations; never import Torch."""
import hashlib,json,os,stat,sys
from pathlib import Path
OUT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-locate-v1')
PYTHON=Path('/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12')
EXPECTED='4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d'
ROOTS=[('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1',5),
       ('/home/qq/.cache/uv',4)]
def pin(path):
 h=hashlib.sha256();n=0
 with path.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
before=pin(PYTHON);assert before=={'bytes':31062600,'sha256':EXPECTED}
OUT.mkdir(parents=True,exist_ok=False)
rows=[];errors=[];count=0;truncated=False
for root,depth in ROOTS:
 todo=[(Path(root),0)]
 while todo:
  directory,level=todo.pop()
  try:entries=sorted(os.scandir(directory),key=lambda e:e.name)
  except OSError as e:errors.append({'path':str(directory),'type':type(e).__name__,'message':str(e)});continue
  for entry in entries:
   count+=1
   if count>30000:truncated=True;break
   s=entry.stat(follow_symlinks=False);p=Path(entry.path)
   if str(p).startswith(ROOTS[0][0]) or entry.name.endswith(('.whl','.tar.xz','.tar.gz','.zip')) or entry.name in ('torch','site-packages'):
    rows.append({'path':str(p),'bytes':s.st_size,'mode':s.st_mode,'mtime_ns':s.st_mtime_ns,'inode':s.st_ino,'device':s.st_dev,
                 'symlink_target':os.readlink(p) if stat.S_ISLNK(s.st_mode) else None})
   if stat.S_ISDIR(s.st_mode) and level<depth:todo.append((p,level+1))
  if truncated:break
 if truncated:break
assert pin(PYTHON)==before
report={'schema':'heptatorch.scalar-result.fixed-reference-location.v1','argv':sys.orig_argv,'executable':sys.executable,
        'python':before,'roots':ROOTS,'scanned_entries':count,'truncated':truncated,'rows':rows,'errors':errors,
        'Torch_executed':False,'native_executed':False}
raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(OUT/'REPORT.json').write_bytes(raw)
print(json.dumps({'output':str(OUT/'REPORT.json'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
                  'scanned_entries':count,'retained_rows':len(rows),'errors':len(errors),'truncated':truncated,'Torch_executed':False}),flush=True)
