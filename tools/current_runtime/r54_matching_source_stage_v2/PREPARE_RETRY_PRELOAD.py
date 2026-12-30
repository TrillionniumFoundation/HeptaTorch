"""Freeze bounded create-only input parts for the complete SOURCE27 installer."""
import base64,hashlib,json,os,zlib
from pathlib import Path
HERE=Path(__file__).parent
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
ROOT=H+'/r54-matching-inspection-source-retry-inputs-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def main():
 stage={p.name:p.read_bytes()for p in(HERE/'stage').iterdir()if p.is_file()};assert len(stage)==27
 proofs={'stage/'+p.name:p.read_text()for p in(HERE/'inverses').glob('*.json')}
 for n in('SHARED_HELPER_WHOLE_SOURCE_INVERSE.json','STATIC_REQUEST_WHOLE_METADATA_INVERSE.json'):proofs['shared/'+n]=(HERE/'prepared'/n).read_text()
 proofs['physical/PHYSICAL_GATE_WHOLE_INVERSE.json']=(HERE/'prepared/PHYSICAL_GATE_WHOLE_INVERSE.json').read_text();assert len(proofs)==18
 contract=(QUERY/'PRODUCER_CONTRACT.json').read_bytes();assert pin(contract)==dict(bytes=89649,sha256='e3fe11663dff0116e82aae9f3dc87d658650e7070b729a2e6e0f950443784fcb')
 raw=enc(dict(stage={n:b.decode()for n,b in sorted(stage.items())},proofs=proofs,query_contract=contract.decode()));packed=zlib.compress(raw,9);text=base64.b64encode(packed)
 assert zlib.decompress(base64.b64decode(text,validate=True))==raw
 rows=[];payloads=[];local={}
 for i,at in enumerate(range(0,len(text),131072)):
  name='BUNDLE.part%02d.base64'%i;b=text[at:at+131072];r=dict(path=ROOT+'/'+name,**pin(b));rows.append(r);local[r['path']]=put('preload/'+name,b)['path'];payloads.append(dict(name=name,row=r,utf8=b.decode()))
 assert len(rows)==8
 originals={}
 for n in('START.raw.json','STATUS.raw.json','STREAMS.raw.json'):
  b=(HERE/'inputs'/n).read_bytes();name='FAILED_SOURCE_'+n;r=dict(path=ROOT+'/'+name,**pin(b));originals[n]=r;local[r['path']]=put('preload/'+name,b)['path'];payloads.append(dict(name=name,row=r,utf8=b.decode()))
 assert len(payloads)==11
 package=dict(schema='r54.matching-inspection.source-retry-complete-preload.v2',directory=ROOT,parent=H,expected_version='absent',create_only=True,no_overwrite_or_delete=True,files=payloads,file_count=11,complete_bytes=sum(x['row']['bytes']for x in payloads),closed_names=sorted(x['name']for x in payloads),bundle=dict(parts=rows,base64=pin(text),compressed=pin(packed),decoded=pin(raw)),failed_source_original_MCP_copies=originals,model_executed=False,H_executed=False,full_SOURCE_admission=None)
 put('SOURCE_INSTALL_BUNDLE.decoded.json',raw);put('PRELOAD_COMPLETE_INPUTS.json',enc(package));put('PRELOAD_LOCAL_PATHS.json',enc(local))
 print(json.dumps(dict(files=11,base64=pin(text),decoded=pin(raw),package=pin(enc(package))),sort_keys=True))
if __name__=='__main__':main()
