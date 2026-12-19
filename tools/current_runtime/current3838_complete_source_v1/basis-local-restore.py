#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,re,zlib
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
parts=sorted((ROOT/'parts').glob('*.bin'));assert len(parts)==32
rows=[];compressed=bytearray()
for index,p in enumerate(parts):
 b=p.read_bytes();assert p.name==f'{index*65536:08d}.bin' and len(b)==(65536 if index<31 else 34307)
 rows.append(dict(path=p.name,**pin(b)));compressed.extend(b)
assert pin(compressed)==dict(bytes=2065923,sha256='4178ec1476647151d85e3e0f8bb89ed74dfc5a5a682e00439073dfd0eda9da58')
d=zlib.decompressobj(31);raw=d.decompress(compressed,12576480);raw+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(raw)==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
functions={m.group(1).decode():m.group(0)for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
assert len(functions)==raw.count(b'\nfn ')==3838
save(ROOT/'aggregate.hepta.gz',bytes(compressed));save(ROOT/'aggregate.hepta',raw)
index={k:pin(v)for k,v in functions.items()}
save(ROOT/'function-index.json',(json.dumps(index,sort_keys=True,indent=2)+'\n').encode())
report=dict(status='PASS_COMPLETE_ACTUAL3838_SOURCE_RECOVERY',source=pin(raw),gzip=pin(compressed),chunks=rows,functions=len(functions),gzip_CRC_and_EOF_checked=True,new_native_executed=False,Torch_executed=False)
save(ROOT/'recovery-report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({k:v for k,v in report.items()if k!='chunks'},sort_keys=True))
