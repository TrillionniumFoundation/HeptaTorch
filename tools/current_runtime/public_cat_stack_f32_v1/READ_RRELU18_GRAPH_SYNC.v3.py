#!/usr/bin/env python3
"""Independently associate the already completed RReLU18 public53 responses."""
import argparse, hashlib, importlib.util, json, resource, signal, struct, time
from pathlib import Path
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new result')
 need(p.read_bytes()==b,'whole result readback')
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--root',type=Path,required=True);a.add_argument('--join-root',type=Path,required=True);a.add_argument('--output',type=Path,required=True);v=a.parse_args();R=v.root.resolve();J=v.join_root.resolve();O=v.output.resolve();O.mkdir(parents=True,exist_ok=False)
 wall,cpu=time.monotonic(),time.process_time();signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original readonly15 wall')));signal.setitimer(signal.ITIMER_REAL,15);bound=[]
 for rel,want in [('NATIVE_REQUEST.v2.json',(4516,'d12f0e7565d1379d65b4b31e31bf3b3bcb683a9d299cc1e65ceaec95a1fad79c')),('actual-native18-v2/result/REPORT.json',(1197788,'1c506a4ad2e6106ee229835f3abfc8eefeedeef1b8a652d0103524a20e8757df')),('actual-native18-v2/process/TERMINAL.json',(10815,'002eb5359bcd7867de85e35ca9fad038c9295889fff63183e06605a7abc38f33'))]:
  p=R/rel;b=p.read_bytes();need((len(b),pin(b)['sha256'])==want,'exact completed original '+rel);bound.append(dict(path=str(p),content=pin(b)))
 q=json.loads((R/'NATIVE_REQUEST.v2.json').read_bytes());r=json.loads((R/'actual-native18-v2/result/REPORT.json').read_bytes());terminal=json.loads((R/'actual-native18-v2/process/TERMINAL.json').read_bytes())
 for x in q['control_inputs']:need(pin(Path(x['path']).read_bytes())==x['content'],'exact original control before import')
 shared=J/'READ_NATIVE32_GRAPH_SYNC.v3.py';need(pin(shared.read_bytes())['sha256']=='1812a4c10178a538db8024675bcb328db0620b4cd428499dbfd6a4198912f42f','fixed exact common response decoder');S=module(shared,'rrelu_sync_common');C=module(R/'JOIN_COMMON.py','rrelu_sync_C');P=module(R/'PROC_EXIT_NATIVE_HELPERS.v2.py','rrelu_sync_P');W=module(R/'CHECK_RRELU.v2.py','rrelu_sync_W')
 for x in r['whole_inputs_before']:C.binding(Path(x['path']),x['content'])
 need(C.enc(r['whole_inputs_before'])==C.enc(r['whole_inputs_after']),'original whole inputs before/after')
 need(r['status']=='PASS_ACTUAL_NATIVE_ALL18_RRELU_CASES'and r['completed_cases']==r['passed_cases']==18 and r['completed_stages']==r['public53_successes']==52 and r['frames']==2963 and r['observed_original_resource_bounds']is True,'preserved original actual PASS population')
 need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['retry_count']==0 and not terminal['timed_out'],'original successful complete once-only terminal')
 for key in('actual_child_CPU_within_original_bound','child_reaped','stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','process_group_gone','final_readback_within_original_outer_bound','whole_controls_after_equal','whole_request_after_equal','whole_supervisor_after_equal','whole_worker_after_equal','whole_worker_result_pass'):need(terminal[key]is True,'original terminal gate '+key)
 need(not terminal['remaining_owned_descendants']and not terminal['supervisor_errors']and not terminal['cleanup']and not r['final_children'],'no residual native children')
 client=Path(q['client'])/'heptatorch';tensor=(client/'_tensor.py').read_bytes();original=(J/'gradfn-patch-v2/client/heptatorch/_tensor.py').read_bytes();context=[]
 for owner,name in [('_OwnedGraphNativeSession','_observed'),('_OwnedGraphNativeSession','_graph_probe'),('TensorSession','_sync_native_graph_owners')]:
  body=S.source_function(tensor,owner,name);need(body==S.source_function(original,owner,name),'same complete graph synchronization source');context.append(dict(owner=owner,name=name,source=body,content=pin(body.encode())))
 for raw,owner,name in [((R/'PROC_EXIT_NATIVE_HELPERS.v2.py').read_bytes(),None,'owner_audit'),(tensor,None,'_native_owned_grad_node')]:
  body=S.source_function(raw,owner,name);context.append(dict(owner=owner,name=name,source=body,content=pin(body.encode())))
 put(O/'COMPLETE_SOURCE_CONTEXT.json',enc(dict(client=pin(tensor),functions=context)))
 reference=json.loads(Path(q['reference']['path']).read_bytes());need(len(reference['cases'])==18,'same full original fixed reference');proof=[];frames=audits_count=tail_count=offset_stages=0
 for index,(row,ref)in enumerate(zip(r['cases'],reference['cases'])):
  need(row['case']==index and C.enc(row['spec'])==C.enc(ref['spec'])and row['status']=='PASS_ACTUAL_NATIVE_RRELU_CASE'and row['finished_observation_and_close']is True,'complete original ordered case')
  need(not row['numeric_differences']and not row['metadata_differences']and not row['remaining_children'],'all original differences empty and children gone')
  need(len(row['stages'])==len(ref['stages']),'complete reference stage count')
  for st,rt in zip(row['stages'],ref['stages']):need(st['label']==rt['label']and not st['differences']and not C.differences(st['observation'],rt['observation']),'complete typed original stage and RNG equals fixed reference')
  d=R/'actual-native18-v2/result'/('case-%02d.trace'%index);wire=W.audit_wire(C,P,d,row,q['image']['content']);need(C.enc(wire)==C.enc(row['wire'])and wire['all_frames_successful']is True and not wire['original_refusals'],'original whole wire checker reproduces every result')
  for p in d.iterdir():
   if p.is_file():need(pin(p.read_bytes())==row['complete_trace_files'][p.name],'complete original trace member');bound.append(dict(path=str(p),content=pin(p.read_bytes())))
  requests=P.frames((d/'requests.frames.bin').read_bytes(),b'HTOWNR01');responses=P.frames((d/'responses.frames.bin').read_bytes(),b'HTOWNS01');issued={};live=set();live_before={};lease_proof=[]
  for n,((rq,rqw),(rp,rpw))in enumerate(zip(requests,responses),1):
   live_before[n]=set(live);count=struct.unpack_from('<Q',rq,8)[0]
   if count!=1:continue
   fields=struct.unpack_from('<8Q',rq,32)
   if fields[0]==96 and fields[2]==7 and fields[3]in(0,1):
    fields,value,payload=S.complete_single(rq,rp)
    if value==0:need(payload==b'','exact absent graph edge');continue
    need(len(payload)==80,'complete owned graph Node result');values=struct.unpack('<10Q',payload);abi,lease,node,birth,logical,kind,provenance,arity,m0,m1=values
    need(abi==2 and lease>>32>0 and(lease>>24)&255==1 and node>0 and birth>0 and logical>0 and provenance>0 and arity in(0,1,2,(1<<64)-1),'same complete client owned Node ABI')
    need(fields[3]!=1 or fields[1]in live,'parent edge read from actually held source lease')
    rec=dict(frame=n,request_fields=list(fields),value=value,payload_words=list(values),request=pin(rqw),response=pin(rpw));issued[lease]=rec;live.add(lease);lease_proof.append(rec)
   elif fields[0]==41 and fields[1]in live:
    fields,value,payload=S.complete_single(rq,rp);need(value==1 and not payload,'successful original owned reference release');live.remove(fields[1])
  need(len(wire['public53_frames'])==len(row['public53']),'complete recorded and actual audit counts');mappings=[]
  for position,(n,recorded)in enumerate(zip(wire['public53_frames'],row['public53'])):
   rq,rqw=requests[n-1];rp,rpw=responses[n-1];fields,value,payload=S.complete_single(rq,rp);need(fields==(53,0,0,0,0,0,0,0)and value==1 and not payload,'exact actual public53')
   end=recorded['frame'];need(type(end)is int and n<=end<=len(requests)and recorded['label']==row['stages'][position]['label']and recorded['value']==1 and type(recorded['value'])is int and recorded['payload_hex']=='','exact recorded response and completed-counter boundary')
   need(position+1==len(row['public53'])or end<wire['public53_frames'][position+1],'disjoint ordered audit intervals');tails=[];seen=set()
   for k in range(n+1,end+1):
    rq1,qw1=requests[k-1];rp1,pw1=responses[k-1];f,vv,pp=S.complete_single(rq1,rp1);need(rq1[:8]==b'HTINSP01'and f==(96,f[1],7,2,0,0,0,0)and vv==1 and pp==b'','every intervening frame is successful source-matched action2 read probe')
    need(f[1]in live_before[n]and f[1]not in seen and issued[f[1]]['frame']<n,'one probe per previously published and still-held lease');seen.add(f[1]);tails.append(dict(frame=k,words=list(f),issued_lease=issued[f[1]],request=pin(qw1),response=pin(pw1)))
   mappings.append(dict(label=recorded['label'],actual_public53_frame=n,original_completed_counter=end,request=pin(rqw),response=pin(rpw),post_sync_frames=tails));tail_count+=len(tails);offset_stages+=int(end!=n)
  proof.append(dict(case=index,all_actual_graph_publications=lease_proof,exact_audit_mappings=mappings,original_wire=wire));frames+=wire['frames'];audits_count+=len(mappings)
 need(frames==2963 and audits_count==52,'whole18/52 original stream population');put(O/'COMPLETE_FRAME_ASSOCIATIONS.json',enc(proof))
 for x in bound:need(pin(Path(x['path']).read_bytes())==x['content'],'original full bytes unchanged after readback')
 elapsed,used=time.monotonic()-wall,time.process_time()-cpu;need(used<=10 and elapsed<=15,'original readonly resource gate')
 report=dict(schema='heptatorch.rrelu18.completed39852.exact-postsync-association.v1',status='PASS_READONLY_ALL18_52_EXACT_AUDIT_AND_SOURCE_SCOPED_PROBES',cases=18,stages=52,frames=frames,public53_successes=audits_count,post_sync_probe_frames=tail_count,original_counter_different_stages=offset_stages,CPU_seconds=used,wall_seconds=elapsed,original_report=bound[1],original_terminal=bound[2],whole_originals=bound,source_context=pin((O/'COMPLETE_SOURCE_CONTEXT.json').read_bytes()),complete_proof=pin((O/'COMPLETE_FRAME_ASSOCIATIONS.json').read_bytes()),native_executed=False,Torch_executed=False,source_VM_executed=False,original_PASS_unchanged=True,aggregate_cgroup_qualification=False)
 put(O/'REPORT.json',enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps({k:report[k]for k in('status','cases','stages','frames','post_sync_probe_frames','original_counter_different_stages','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
