import base64,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent;T=R/'model-transport';T.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
report=json.loads((R/'actual-model/REPORT.json').read_bytes());raw=(R/'actual-model/COMPLETE_PROOF.json.gz').read_bytes();assert pin(raw)==report['proof']['compressed']
parts=[]
for index,offset in enumerate(range(0,len(raw),480000)):
 b=raw[offset:offset+480000];r=dict(schema='heptatorch.complete-binary-transport-part.v1',index=index,offset=offset,raw=pin(b),data_base64=base64.b64encode(b).decode());body=enc(r);name='part-%03d.json'%index;(T/name).write_bytes(body);assert (T/name).read_bytes()==body;parts.append(dict(name=name,**pin(body),git_blob_sha=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()))
recovered=b''.join(base64.b64decode(json.loads((T/p['name']).read_bytes())['data_base64'],validate=True)for p in parts);assert recovered==raw
manifest=dict(schema='heptatorch.cursor-elision-two-body.complete-proof-transport.v1',compressed=pin(raw),decoded=report['proof']['decoded'],parts=parts,all_original289_cases_preserved=True,whole_compressed_inverse_verified=True);(T/'MANIFEST.json').write_bytes(enc(manifest))
print(json.dumps(dict(parts=len(parts),compressed=pin(raw),decoded=report['proof']['decoded']),sort_keys=True))
