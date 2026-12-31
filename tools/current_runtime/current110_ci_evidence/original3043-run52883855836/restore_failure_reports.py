"""Restore the exact complete original failure reports and member inventory."""
import base64,hashlib,json,os,sys,zlib
from pathlib import Path
source=Path(sys.argv[1]);destination=Path(sys.argv[2])
entries=(
('COMPLETE_MEMBER_INVENTORY.gzip-envelope.json','COMPLETE_MEMBER_INVENTORY.jsonl',2154492,'bc5294e7ee3fc50e698c1d2867dba55216cb097302c69161ea13812433481fe3'),
('original3043-matching/COMPLETE_RESULT_REPORT.gzip-envelope.json','MATCHING_ORIGINAL_OUTER_REPORT.json',889873,'8c9d365d042277333933799ad6b4528daf23f903eee72ada4c1d31d54110133a'),
('original3043-canonical/COMPLETE_RESULT_REPORT.gzip-envelope.json','CANONICAL_ORIGINAL_OUTER_REPORT.json',889586,'3e29dc9be36692329352334bd991d219b78e34afa179e1c030bc3b97309fe18a'))
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
decoded=[]
for name,target,size,digest in entries:
 p=source/name
 if p.is_symlink():raise ValueError('symlink envelope')
 raw=p.read_bytes()
 if pin(raw)!=dict(bytes=size,sha256=digest):raise ValueError('complete fixed envelope identity')
 e=json.loads(raw);packed=base64.b64decode(e['data_base64'],validate=True)
 if pin(packed)!=dict(bytes=e['compressed_bytes'],sha256=e['compressed_sha256']):raise ValueError('entire compressed stream')
 if not 0<=e['decoded_bytes']<=10485760:raise ValueError('fixed decoded extent')
 d=zlib.decompressobj(31);body=d.decompress(packed,e['decoded_bytes']+1)
 if not d.eof or d.unused_data or d.unconsumed_tail or d.flush():raise ValueError('one complete bounded gzip stream')
 if pin(body)!=dict(bytes=e['decoded_bytes'],sha256=e['decoded_sha256']):raise ValueError('complete original decoded bytes')
 decoded.append((target,body))
destination.mkdir(parents=True,exist_ok=False)
rows=[]
for target,body in decoded:
 p=destination/target
 with p.open('xb')as f:f.write(body);f.flush();os.fsync(f.fileno())
 if p.read_bytes()!=body:raise ValueError('complete restored bytes differ')
 rows.append(dict(name=target,**pin(body)))
print(json.dumps(dict(schema='heptatorch.original3043.exact-restoration.v1',files=rows,original_JSON_reserialized=False,existing_output_overwritten=False,full3043_qualification=None),sort_keys=True))
