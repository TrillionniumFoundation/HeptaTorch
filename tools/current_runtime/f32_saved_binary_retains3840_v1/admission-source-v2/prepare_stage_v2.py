"""Derive a fresh readonly J stage; preserve all old inputs and the 9528 failure."""
from pathlib import Path
import ast,base64,gzip,hashlib,json
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def main():
 package=ROOT/'package-v2';context_raw=(ROOT/'context.json').read_bytes();context=json.loads(context_raw)
 assert pin(context_raw)==dict(bytes=3706,sha256='93dfe2481ea64fb16765b71db27ce9231dafb09792410de7d20f11f1d09197f9')
 files=[]
 for p in sorted(package.rglob('*')):
  if not p.is_file():continue
  b=p.read_bytes();assert p.stat().st_mode&0o777==0o644
  files.append(dict(path=p.relative_to(package).as_posix(),mode=0o644,**pin(b),content=base64.b64encode(b).decode()))
 assert len(files)==78
 raw=encode(dict(schema='heptatorch.saved3840.admission-source-transfer.v1',files=files,binding=context));packed=gzip.compress(raw,mtime=0);stdin=base64.b64encode(packed).decode();assert len(stdin)<1048576
 old=(ROOT/'stage_and_admit.py').read_text();value=old;changes=[]
 def replace(before,after):
  nonlocal value
  assert value.count(before)==1,(before,value.count(before));value=value.replace(before,after);changes.append(dict(before=before,after=after,count=1))
 replace("ROOT=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v1')","ROOT=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v2')")
 for label,new in [('GZIP',pin(packed)),('RAW',pin(raw)),('SOURCE_GATE',pin((ROOT/'source-check-v2.json').read_bytes()))]:
  line=next(x for x in value.splitlines()if x.startswith(label+'='))
  replace(line,label+'='+repr(new))
 before=" binding_raw=encode(context);binding_path=build.parent/'portable-admission-inputs.json';put(binding_path,binding_raw);put(ROOT/'bound-inputs.json',binding_raw)"
 after=" binding_raw=encode(context);binding_path=build.parent/'portable-admission-inputs.json';need(read(binding_path,dict(bytes=3706,sha256='93dfe2481ea64fb16765b71db27ce9231dafb09792410de7d20f11f1d09197f9'))==binding_raw,'entire unchanged binding from actual9528');put(ROOT/'bound-inputs.json',binding_raw)"
 replace(before,after);ast.parse(value);reversed_value=value
 for e in reversed(changes):
  assert reversed_value.count(e['after'])==e['count'];reversed_value=reversed_value.replace(e['after'],e['before'])
 assert reversed_value==old
 put(ROOT/'stage_and_admit_v2.py',value.encode());put(ROOT/'stage-inverse-v2.json',encode(dict(original=pin(old.encode()),derived=pin(value.encode()),changes=changes,original_inner_timeout_seconds=1200,original_outer_timeout_seconds=1800,original9420_not_reexecuted=True,existing_physical_binding_only_read=True)))
 put(ROOT/'stage-payload-pins-v2.json',encode(dict(gzip=pin(packed),uncompressed=pin(raw),stdin_bytes=len(stdin),source_files=78,source_gate=pin((ROOT/'source-check-v2.json').read_bytes()),binding=pin(context_raw))))
 put(ROOT/'stage-payload-v2.json.gz',packed);put(ROOT/'stage-stdin-v2.txt',stdin.encode())
 req=json.loads((ROOT/'request.json').read_bytes());assert req['timeout_seconds']==1800 and req['args'][:4]==['-I','-S','-B','-c']
 req['args'][-1]=value;req['stdin']=stdin;req['idempotency_key']='heptatorch-saved3840-complete-readonly-admission-v2-'+pin(value.encode())['sha256'][:16]
 put(ROOT/'request-v2.json',encode(req))
 rows=[]
 for p in sorted(package.rglob('*')):
  if p.is_file():rows.append(('package/'+p.relative_to(package).as_posix(),p))
 for name in ['source-check-v2.json','direct-parent-request-inverse-v2.json','stage_and_admit.py','stage_and_admit_v2.py','stage-inverse-v2.json','stage-payload-pins-v2.json','context.json','request-v2.json','prepare_stage_v2.py']:rows.append((name,ROOT/name))
 out=[]
 for name,p in rows:
  b=p.read_bytes();out.append(dict(path=name,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),base64=base64.b64encode(b).decode()))
 put(ROOT/'publication-rows-v2.json',encode(out));print(json.dumps(dict(files=len(out),stage=pin(value.encode()),request=pin(encode(req)),key=req['idempotency_key'],source_gate=pin((ROOT/'source-check-v2.json').read_bytes()),payload=pin(packed)),sort_keys=True))
if __name__=='__main__':main()
