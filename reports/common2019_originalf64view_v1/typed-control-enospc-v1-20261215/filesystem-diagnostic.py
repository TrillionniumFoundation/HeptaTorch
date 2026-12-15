from pathlib import Path
import json,os,shutil
p=Path('/data/heptatorch-1b03-f64-typed-controls-run-v1')
v=[]
for q in sorted(p.rglob('*')):
 if q.is_file():
  s=q.stat()
  v.append({'path':str(q.relative_to(p)),'size':s.st_size})
print(json.dumps({'root_free':shutil.disk_usage('/').free,'data_free':shutil.disk_usage('/data').free,'files':v},sort_keys=True))
