"""Derive the complete v13 failure reader, preserving original checks and honest start reconciliation."""
from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
old=(R/'CHECK_COMPLETE_FAILED_RUN.v12.py').read_bytes()
assert pin(old)=={"bytes":5772,"sha256":"04b733a6006e42604fd50737f1dc6ae91d48749bdb2ffb5e7f8f98a5b0244c7f"}
old_start="start,status,streams=[read(A/n)for n in ['H_START.raw.json','H_STATUS_01.raw.json','H_STREAMS_01.raw.json']]\nassert start['job']['id']==status['job_id']==streams['job_id']==JOB and start['reused']is False and start['launch']['ok']is True"
new_start="""start=read(W/'source-start-reconciliation/H_START_RECONCILED_01.raw.json')
status,streams=[read(A/n)for n in ['H_STATUS_01.raw.json','H_STREAMS_01.raw.json']]
assert start['job']['id']==status['job_id']==streams['job_id']==JOB
assert start['reused']is True and start['retried_launch']is False and start['launch']is None
assert start['job']['launch_state']=='launched'and start['job']['launch_error']is None
assert start['job']['request_digest']=='43e12472b1ef97c6c41fbbf0c0944ea3942faa12279582949d7b9e8e61393262'
assert start['status']=={k:v for k,v in status.items()if k!='audit_recorded'}
timeout=(W/'source-start-reconciliation/H_START_TIMEOUT_01.raw.txt').read_bytes()
assert pin(timeout)==dict(bytes=123,sha256='1ecaff253b64969266baca1a580b42f3238b03ccba0214e0d47a51df43541cd0')
assert b'MCP request timed out'in timeout"""
changes=[
('listed v12 failure files','listed v13 failure files'),
("AR=H+'/r56-current110-source147-actual-v12';PR=H+'/r56-current110-source147-proposal-v12'","AR=H+'/r56-current110-source147-actual-v13';PR=H+'/r56-current110-source147-proposal-v13'"),
("JOB='1a2cc17f3d2-13a23-46cb'","JOB='1a2cc87c8d3-13a23-4e20'"),
(old_start,new_start),
("A/'H_UNIT_SERVICE.raw.json'","A/'H_UNIT_SERVICE_02.raw.json'"),
("service['properties']['InvocationID']=='032cea1e88784d8091ba300bd7b05aef'","service['properties']['InvocationID']=='dc43ad79a575497ea53349cbd889239c'"),
("source_invocation='032cea1e88784d8091ba300bd7b05aef'","source_invocation='dc43ad79a575497ea53349cbd889239c'"),
('heptatorch.source147.v12.complete-failed-run-readback.v1','heptatorch.source147.v13.complete-failed-run-readback.v1')]
raw=old;edits=[]
for a,b in changes:
 a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));i=raw.index(a);after=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(after)));raw=after
back=raw
for e in reversed(edits):
 i=e['offset'];a,b=e['before'].encode(),e['after'].encode();assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old;ast.parse(raw)
put(R/'CHECK_COMPLETE_FAILED_RUN.v13.py',raw)
put(R/'COMPLETE_FAILURE_CHECKER_WHOLE_INVERSE.v13.json',enc(dict(schema='heptatorch.source147.v13.complete-failure-checker-derivation.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_file_whole_reads_terminal_streams_resources_27_files_oom_and_child_predicates_unchanged=True,admission_evidence_difference='The first start RPC returned a timeout. The original raw error is preserved. The same exact authorized key was officially reconciled as reused=true, retried_launch=false, launch_state=launched, with the complete immutable request digest and actual terminal status. No unobserved reused=false or launcher acknowledgement is manufactured.')))
print(json.dumps(dict(checker=pin(raw),edits=len(edits),source_executed_again=False)))
