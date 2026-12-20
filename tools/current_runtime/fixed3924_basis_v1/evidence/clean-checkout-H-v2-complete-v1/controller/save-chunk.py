from pathlib import Path
import base64,hashlib,json,os,sys
q=json.loads(sys.argv[1]);spec=json.loads(sys.argv[2])
b=base64.b64decode(q['data_base64'],validate=True)
assert q['version']==spec['version'] and q['path']==spec['path']
assert q['next_offset']==q['offset']+len(b)
assert q['chunk_sha256']==hashlib.sha256(b).hexdigest()
assert q['size']==spec['bytes']
assert bool(q['eof'])==(q['next_offset']==spec['bytes'])
d=Path(spec['chunks']);d.mkdir(parents=True,exist_ok=True)
p=d/('%012d.bin'%q['offset']);j=d/('%012d.json'%q['offset'])
raw=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode()
for path,data in ((p,b),(j,raw)):
 if path.exists():assert path.read_bytes()==data
 else:
  with path.open('xb')as out:out.write(data);out.flush();os.fsync(out.fileno())
  assert path.read_bytes()==data
print(json.dumps(dict(offset=q['offset'],next_offset=q['next_offset'],bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),eof=q['eof'],path=str(p))))

