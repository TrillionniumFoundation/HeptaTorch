#!/usr/bin/env python3
"""Freeze source relationships to the unchanged original v3 application supervisor."""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;B=Path('/workspace/library-files/heptatorch-execution-cp175');O=B/'root-integrated-runtime-v5/training4-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 for name,sha in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py','26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),('PROC_EXIT_NATIVE_HELPERS.v2.py','1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')]:
  raw=(O/name).read_bytes();assert pin(raw)['sha256']==sha;put(D/name,raw)
 old=(O/'RUN_TRAINING4_ONCE.py').read_bytes();assert pin(old)['sha256']=='683012aaec10f1a0269c82c126745f739e1fe04f962a3b12e067d2812f26a4ce';text=old.decode();edits=[('heptatorch.integrated-training4.once-request.v1','heptatorch.D5.sum-boundary.once-request.v1'),("q['cohort']==dict(cases=4,stages=52)","q['cohort']in(dict(cases=20,stages=60),dict(cases=12,stages=36),dict(cases=4,stages=12))"),("r.get('completed_cases')==r.get('passed_cases')==4 and r.get('completed_stages')==52","r.get('completed_cases')==r.get('passed_cases')==q['cohort']['cases'] and r.get('completed_stages')==q['cohort']['stages']")]
 for a,b in edits:assert text.count(a)==1;text=text.replace(a,b)
 reverse=text
 for a,b in reversed(edits):assert reverse.count(b)==1;reverse=reverse.replace(b,a)
 assert reverse.encode()==old;new=text.encode();compile(new,str(D/'RUN_SUM_BOUNDARY_ONCE.py'),'exec');put(D/'RUN_SUM_BOUNDARY_ONCE.py',new)
 relation=dict(schema='heptatorch.D5.sum-boundary.complete-outer-source-relation.v1',before=dict(path=str(O/'RUN_TRAINING4_ONCE.py'),source=old.decode(),**pin(old)),after=dict(source=text,**pin(new)),edits=[dict(before=a,after=b)for a,b in edits],whole_inverse=True,supervisor_v3_unchanged=True,original_90_120_150_2GiB_nice19_unchanged=True)
 put(D/'COMPLETE_OUTER_RELATION.json',(json.dumps(relation,sort_keys=True,indent=2)+'\n').encode())
 controls={}
 for p in sorted(D.glob('*.py')):raw=p.read_bytes();compile(raw,str(p),'exec');controls[p.name]=pin(raw)
 put(D/'SOURCE_PREFLIGHT.json',(json.dumps(dict(status='PASS_COMPLETE_PYTHON_SOURCE_PREFLIGHT',controls=controls,native_executed=False,Torch_executed=False,source_VM_executed=False),sort_keys=True,indent=2)+'\n').encode());print(json.dumps(dict(status='PASS_PREPARED_CONTROLS_ONLY',control_count=len(controls))))
if __name__=='__main__':main()
