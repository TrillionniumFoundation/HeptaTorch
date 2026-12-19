#!/usr/bin/env python3
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
index=json.loads((a.directory/'parts-index.json').read_bytes());h=hashlib.sha256();total=0
with a.output.open('xb') as out:
 for r in index['parts']:
  b=(a.directory/r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'];out.write(b);h.update(b);total+=len(b)
assert total==index['archive']['bytes'] and h.hexdigest()==index['archive']['sha256']
print(json.dumps(dict(status='PASS_COMPLETE_XZ_REASSEMBLY',bytes=total,sha256=h.hexdigest())))
