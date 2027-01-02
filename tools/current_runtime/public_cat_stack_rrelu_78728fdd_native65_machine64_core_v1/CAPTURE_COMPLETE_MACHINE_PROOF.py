#!/usr/bin/env python3
import base64,hashlib,json,os,stat,zlib
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/source/public-cat-stack-rrelu-78728fdd-native65-machine64-v1')
O=D/'machine-core-proof-v1'
R=D/'machine-v1/controls/result/REPORT.json'
T=D/'machine-process-v1/TERMINAL.json'
def need(b,s):
 if not b: raise AssertionError(s)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def fields(s):
 return {n:str(getattr(s,n)) for n in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
seen=[]
def read(p,n,h):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'regular')
 b=p.read_bytes();z=p.lstat();need(fields(a)==fields(z),'stable physical entity')
 need(len(b)==n and hashlib.sha256(b).hexdigest()==h,'complete exact original')
 seen.append(dict(path=str(p),content=pin(b),physical_fields_decimal=fields(z)))
 return b
def put(n,b):
 p=O/n
 with p.open('xb') as f: f.write(b)
 need(p.read_bytes()==b,'complete output readback')
 return dict(path=str(p),content=pin(b))
r=json.loads(read(R,195696,'f0ede135aec45919594a50697badbeb9871896c3b52aa1bb2e38d63fc94088a1'))
t=json.loads(read(T,896,'664ca38061420c26c822db5aa4de52d35e762e4663125f36c7b5ff9070a8ff39'))
need(t['exit_code']==0 and t['wait_returned'] is True and t['stdout_EOF'] is True and t['stderr_EOF'] is True,'actual complete terminal')
z=read(Path(r['complete_machine_proof']['compressed']['path']),422271,'f69b81dd6b84a6b1ed9f333e6c9f71b1bb03712be466e7d84fb175ba29fd374c')
q=zlib.decompressobj()
b=q.decompress(z,4183412)
need(q.eof and not q.unused_data and not q.unconsumed_tail,'single complete zlib stream')
b+=q.flush()
need(len(b)==4183411 and hashlib.sha256(b).hexdigest()=='0fc7797147fd3b3ae03576ab107bd72f3d9e4100be82591d8759fe09f7ce4de0','complete decoded proof')
json.loads(b)
carrier=dict(schema='heptatorch.complete-original-machine-proof-zlib-carrier.v1',encoding='canonical-base64',original_compressed=pin(z),original_decoded=pin(b),base64=base64.b64encode(z).decode())
need(base64.b64decode(carrier['base64'],validate=True)==z,'full carrier inverse')
O.mkdir(exist_ok=False)
c=put('COMPLETE64_MACHINE_STACK_PROOF.zlib.json',(json.dumps(carrier,sort_keys=True,indent=2)+'\n').encode())
for s in seen:
 p=Path(s['path']);need(fields(p.lstat())==s['physical_fields_decimal'] and pin(p.read_bytes())==s['content'],'original whole recheck')
report=dict(schema='heptatorch.current78728fdd-machine-proof-complete-custody.v1',status='PASS_COMPLETE_ORIGINAL_MACHINE_PROOF_AND_CARRIER_INVERSE',inputs=seen,carrier=c,zlib_EOF=True,unused_data_bytes=0,unconsumed_tail_bytes=0,decoded_proof=pin(b),original_JSON_bytes_preserved=True,actual_machine_terminal_observed=True,compiler_executed=False,linker_executed=False,native_executed=False,model_replayed=False,full_SOURCE_admission=False,aggregate_cgroup_qualification=False)
a=put('REPORT.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=report['status'],report=a,carrier=c),sort_keys=True))
