import hashlib,json,os,stat
from pathlib import Path
roots=[Path('/tmp/heptatorch-fixed-python312-install-c10d-v1'),Path('/tmp/heptatorch-full35-generator-tool-c10d-v1/build-v1')]
result={'schema':'heptatorch.final3485.deployment-known-paths-readonly.v1','native_executed':False,'Torch_imported':False,'qualified':False,'roots':{}}
for root in roots:
 rows={}
 if root.exists():
  for directory,dirs,files in os.walk(root,followlinks=False):
   relative=Path(directory).relative_to(root)
   if len(relative.parts)>=3:dirs[:]=[]
   for name in sorted(files):
    p=Path(directory)/name;s=p.lstat();r={'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode),'nlink':s.st_nlink,'regular':stat.S_ISREG(s.st_mode)}
    rows[p.relative_to(root).as_posix()]=r
 result['roots'][str(root)]={'exists':root.exists(),'depth':3,'files':rows,'complete_snapshot_verified':False}
print(json.dumps(result,sort_keys=True,separators=(',',':')))
