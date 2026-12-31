#!/usr/bin/env python3
"""Read one complete immutable binary proof extent, retaining exact bytes."""
import base64,hashlib,json,pathlib,sys
p=pathlib.Path('/tmp/heptatorch-precision-typemeta-projection-v2/model-actual-v2/COMPLETE_UINT16_MODEL.jsonl.gz')
offset=int(sys.argv[1]);count=int(sys.argv[2])
def version(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
before=version(p.stat());assert before[2]==2851768 and 0<=offset<before[2] and 0<count<=98304
h=hashlib.sha256()
with p.open('rb')as f:
 while b:=f.read(1048576):h.update(b)
assert h.hexdigest()=='32fffee525e0b90122e17d67b0791cc54758c5a00b4d7c0b5d3741df30589ca0'
with p.open('rb')as f:f.seek(offset);data=f.read(count);following=f.read(1)
assert len(data)==min(count,before[2]-offset)
after=version(p.stat());assert after==before
record={'schema':'heptatorch.complete-binary-proof-extent.v1','path':str(p),'whole_bytes':before[2],'whole_sha256':h.hexdigest(),'physical_before':before,'physical_after':after,'offset':offset,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'data_base64':base64.b64encode(data).decode(),'following_byte_hex':following.hex(),'EOF':not following}
print(json.dumps(record,sort_keys=True,separators=(',',':')))
