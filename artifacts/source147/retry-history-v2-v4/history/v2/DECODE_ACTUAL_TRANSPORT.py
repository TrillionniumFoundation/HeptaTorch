#!/usr/bin/env python3
"""Reassemble exact version-pinned MCP bytes, preserving every original receipt."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent;A=ROOT/'actual-install'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def create(p,b):
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b)
 return dict(path=str(p),**pin(b))
parts=[];receipts=[];errors=[];offset=0
before=read(A/'REPORT_ZLIB.before.raw.json');after=read(A/'REPORT_ZLIB.after.raw.json')
assert before==after
for start in range(0,before['size'],65536):
 original=A/('REPORT_ZLIB.page.%08d.raw.json'%start)
 selected=original
 if start in(196608,262144):
  original_raw=original.read_bytes()
  assert original_raw==b'remote helper on ai395-lan failed with 255\nstdout:\n\nstderr:\nConnection closed by 10.77.0.2 port 22'
  errors.append(dict(path=str(original),**pin(original_raw)))
  selected=A/('REPORT_ZLIB.page.%08d.retry1.raw.json'%start)
 p=read(selected);b=base64.b64decode(p['data_base64'],validate=True)
 assert p['path']==before['path'] and p['version']==before['version'] and p['size']==before['size']
 assert p['offset']==start==offset and len(b)==min(65536,before['size']-offset)
 assert p['chunk_sha256']==pin(b)['sha256'] and p['next_offset']==offset+len(b)
 assert p['eof']is(p['next_offset']==before['size'])
 offset=p['next_offset'];parts.append(b);receipts.append(dict(path=str(selected),**pin(selected.read_bytes())))
zb=b''.join(parts);assert pin(zb)==dict(bytes=593336,sha256='30ea13931f3aaa97d36cea287af9724b18fef4730e61ca8dc299e9a553a86255')
assert before['size']==len(zb)and before['sha256']==pin(zb)['sha256']
d=zlib.decompressobj();rb=d.decompress(zb,4812965)
assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(rb)==dict(bytes=4812964,sha256='2f974dc8fe6d981e0db1cfcbd39fddc94c1161991eb00601927d88312f609351')
ri=read(A/'REPORT.before.raw.json');assert ri==read(A/'REPORT.after.raw.json')and ri['size']==len(rb)and ri['sha256']==pin(rb)['sha256']
for name,target in(('HANDOFF','HANDOFF.json'),('SOURCE_ARGS','SOURCE_EXECUTION_ARGS.json')):
 p=read(A/(name+'.page.00000000.raw.json'));b=base64.b64decode(p['data_base64'],validate=True);info=read(A/(name+'.after.raw.json'))
 assert p['offset']==0 and p['eof']is True and p['next_offset']==p['size']==len(b)==info['size']
 assert p['chunk_sha256']==info['sha256']==pin(b)['sha256'] and p['version']==info['version'] and p['path']==info['path']
 assert (A/target).read_bytes()==b
 if name=='HANDOFF':assert read(A/(name+'.before.raw.json'))==info
outputs=[create(A/'REPORT.json.zlib',zb),create(A/'REPORT.json',rb)]
env=dict(schema='heptatorch.exact-binary-envelope.v1',original=pin(zb),decoded=pin(rb),encoding='base64',base64=base64.b64encode(zb).decode())
outputs.append(create(A/'REPORT.json.zlib.envelope.json',(json.dumps(env,sort_keys=True,indent=2)+'\n').encode()))
result=dict(schema='heptatorch.current110.source147.exact-actual-transport-review.v2',status='PASS_COMPLETE_RAW_TRANSPORT_ONLY',pages=len(parts),raw_receipts=receipts,preserved_failed_reads=errors,outputs=outputs,whole_original_report=pin(rb),all_file_info_integers_preserved=True,SOURCE_admission=None)
create(A/'TRANSPORT_REVIEW.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=result['status'],pages=len(parts),preserved_failed_reads=len(errors),report=pin(rb))))
