import base64,hashlib,json,os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
record=Path(sys.argv[1]);j=json.loads(record.read_bytes())
name=sys.argv[2]
if name not in ('source-admission','whole-comparison'):raise ValueError('bounded source name')
raw=base64.b64decode(j['data_base64'],validate=True)
if len(raw)!=j['next_offset']-j['offset'] or hashlib.sha256(raw).hexdigest()!=j['chunk_sha256']:raise ValueError('whole exact range SHA')
target=root/'ranges'/('%s-%08d.bin'%(name,j['offset']))
if target.exists():
 if target.read_bytes()!=raw:raise ValueError('existing bytes differ')
else:
 with target.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
if target.read_bytes()!=raw:raise ValueError('range disk readback')
receipt=dict(name=name,path=str(target),offset=j['offset'],next_offset=j['next_offset'],eof=j['eof'],remote_version=j['version'],remote_size=j['size'],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),stored_and_full_readback=True)
(root/'ranges'/('%s-%08d.ack.json'%(name,j['offset']))).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
