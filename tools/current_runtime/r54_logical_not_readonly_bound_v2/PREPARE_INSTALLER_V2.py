"""Retarget the whole original installer preparer to the actual logical-not route."""
import hashlib,json,runpy
from pathlib import Path
ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
original=(ROOT/'original/PREPARE_ACTUAL_READONLY_INSTALLER.py').read_bytes()
value=original;steps=[]
def change_once(old,new):
 global value
 a,b=old.encode(),new.encode();assert value.count(a)==1
 at=value.index(a);after=value[:at]+b+value[at+len(a):]
 steps.append(dict(offset=at,before=old,after=new,input=pin(value),output=pin(after)));value=after
def every(old,new):
 while old.encode()in value:
  at=value.index(old.encode());line_start=value.rfind(b'\n',0,at)+1;line_end=value.find(b'\n',at)+1
  old_line=value[line_start:line_end].decode();new_line=old_line.replace(old,new)
  change_once(old_line,new_line)
every('r54-unified-page-stack','r54-logical-not')
every('r54.unified-page-stack','r54.logical-not')
every('1a2c7f6322b-49c7-25351','1a2c85d6857-49c7-268a2')
change_once('fact["actual_watched_input_rows_checked"]==865','fact["actual_watched_input_rows_checked"]==792')
change_once('r54-logical-not-readonly-machine-controls-v1', 'r54-logical-not-readonly-machine-controls-v2')
change_once('r54-logical-not-readonly-exact35-controls-install-v1', 'r54-logical-not-readonly-exact35-controls-install-v2')
back=value
for e in reversed(steps):
 a,b,at=e['before'].encode(),e['after'].encode(),e['offset'];assert back[at:at+len(b)]==b;back=back[:at]+a+back[at+len(b):]
assert back==original
candidate=ROOT/'PREPARE_LOGICAL_NOT_READONLY_INSTALLER.py'
with candidate.open('xb')as f:f.write(value)
inverse=dict(before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps)
with(ROOT/'ROOT_INSTALLER_PREPARER_WHOLE_INVERSE.json').open('xb')as f:f.write((json.dumps(inverse,sort_keys=True,indent=2)+'\n').encode())
runpy.run_path(str(candidate),run_name='__main__')
