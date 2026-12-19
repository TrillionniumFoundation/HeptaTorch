#!/usr/bin/env python3
"""Prepare two original public consumers; no process is launched here."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
ACTUAL=dict(bytes=21160,sha256='32c8a6fed10170f670f4ad9c0f9a47c045332b2434b374a82bbc25d4b59609fc')
BOOTSTRAP='''from pathlib import Path
import hashlib,json,os,sys
guard=Path(sys.argv[1]);raw=guard.read_bytes();assert len(raw)==int(sys.argv[2])and hashlib.sha256(raw).hexdigest()==sys.argv[3]
lock=(guard.parent/'stage-lock.json').read_bytes();assert len(lock)==int(sys.argv[4])and hashlib.sha256(lock).hexdigest()==sys.argv[5]
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(guard),*sys.argv[6:]])
'''
def main():
 raw=(ROOT/'H-binding-actual-v1/original/report.json').read_bytes();assert pin(raw)==ACTUAL;v=json.loads(raw)
 assert v['status']=='PASS_WHOLE71_SOURCE_MATERIALIZATION_AND_ACTUAL3838_CONSUMER_BINDING'
 assert v['actual_admission']==dict(bytes=3249894,sha256='58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f')
 assert v['original_phase_seconds']==1200 and v['original_outer_seconds']==3600
 assert not any(v[k]for k in('native_executed','Torch_executed','reference_reexecuted','original84_qualified','reshape36_qualified'))
 stage=Path('/tmp/HeptaTorch-joint3838-public84-reshape36-binding-H-v1/actual/bound')
 specs=[('ad84',5985,'925821a8d4d9c5061c043ed7e1b798ead93b648d0d075a2f61bda8a1ef9b65f9','/tmp/HeptaTorch-leaf-view-ad84-reference-originals-H-v1/complete-originals.tar.gz','/tmp/HeptaTorch-joint3838-public84-native-H-v1'),('reshape36',6275,'a456b7b8495d2cc8894c8e4657d6f2bed3367a6e512d0150824aee8e3e3b0363','/tmp/HeptaTorch-f64-reshape113-reference-complete-originals-H-v2/complete-originals.tar.gz','/tmp/HeptaTorch-joint3838-reshape36-native-H-v1')]
 out=ROOT/'H-native-requests-v1';out.mkdir(exist_ok=False)
 for name,n,sha,reference,output in specs:
  guard=stage/name/'package/guard.py';lock=v['stage_locks'][name];args=[]
  for key in('source_root','source_package','build_root','basis'):
   value=v['source_roots'][key];assert Path(value).is_absolute()and'..'not in Path(value).parts;args+=['--'+key.replace('_','-'),value]
  args+=['--reference-archive',reference,'--output',output]
  request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',BOOTSTRAP,str(guard),str(n),sha,str(lock['bytes']),lock['sha256'],*args],cwd='/tmp',timeout_seconds=3600,idempotency_key='heptatorch-joint3838-'+name+'-original-full-gate-v1-'+hashlib.sha256(enc(args)).hexdigest()[:16])
  d=out/name;d.mkdir();(d/'request.json').write_bytes(enc(request));(d/'bootstrap.py').write_text(BOOTSTRAP)
  (d/'provenance.json').write_bytes(enc(dict(status='PREPARED_NOT_LAUNCHED',suite=name,source_binding_actual=ACTUAL,source_binding_job='1a28f26cacc-774e-91f8',admission=v['actual_admission'],stage_lock=lock,guard=dict(bytes=n,sha256=sha),source=v['source'],native=v['native'],original_phase_seconds=1200,original_outer_seconds=3600,reference_reexecuted=False,expectations_changed=False,numerical_qualified=False)))
  print(json.dumps(dict(suite=name,request=pin(enc(request)),idempotency_key=request['idempotency_key']),sort_keys=True))
if __name__=='__main__':main()
