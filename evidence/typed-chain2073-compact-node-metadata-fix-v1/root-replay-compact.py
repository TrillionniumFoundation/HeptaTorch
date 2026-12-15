#!/usr/bin/env python3
import hashlib,json
from pathlib import Path
source=Path('/tmp/heptatorch_runtime_2075_v1/verify_compact_actual.py')
raw=source.read_bytes()
assert len(raw)==7569 and hashlib.sha256(raw).hexdigest()=='c59b0dafc2c86a7515cfced92fa21ba647d01bf77ae500437634688788a1a614'
fixed=Path('/tmp/heptatorch_runtime_2075_v1/baseline-compact-link-fix-v1')
for name,size,sha in [
 ('review.json',220947,'61373af11c536b01a2fc2c6434083bd51d2d3fd7722630733204d772a2d44ccf'),
 ('compact-inline-before.py',20742,'dc023f7a50b8f9bce5dde90321abe2e1b7027c326d62a57ac0c9a8fae5c9a46f'),
 ('compact-inline-after.py',21297,'f03660680d002c2244ad79057dd90cc7c11edae8dec6773bf5cc2f5b5e59a420')]:
 data=(fixed/name).read_bytes()
 assert len(data)==size and hashlib.sha256(data).hexdigest()==sha,name
ns={'__name__':'root_original_compact_transport','__file__':str(source)}
exec(compile(raw,str(source),'exec',dont_inherit=True,optimize=0),ns)
ns['OUT']=Path('/tmp/heptatorch_root_v313/compact-actual')
ns['main']()
