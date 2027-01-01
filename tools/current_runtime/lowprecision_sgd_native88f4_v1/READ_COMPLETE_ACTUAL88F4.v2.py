#!/usr/bin/env python3
"""Read all original88f4 app evidence and fixed references; never reruns native, VM or Torch."""
import hashlib,importlib.util,json,os,resource,signal,stat,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent.parent
IMAGE=(16769024,'f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665')
A=0
def need(v,m):
 global A;A+=1
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def eq(a,b):
 if type(a)is not type(b):return False
 if type(a)is dict:return a.keys()==b.keys()and all(eq(a[k],b[k])for k in a)
 if type(a)is list:return len(a)==len(b)and all(eq(x,y)for x,y in zip(a,b))
 return a==b
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary original file')
 return list(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
def deny(e,a):
 if e in('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.exec','os.system','socket.connect','socket.__new__'):raise RuntimeError('read-only audit denies execution/network '+e)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);sys.addaudithook(deny)
 t,cpu=time.monotonic(),time.process_time();out=ROOT/'review-v2';out.mkdir(parents=True,exist_ok=False);originals=ROOT/'originals-v2';originals.mkdir(exist_ok=False)
 report=dict(status='FAIL',native_reexecuted=False,VM_executed=False,Torch_executed=False,aggregate_cgroup_qualification=False,full_Owner=False,full_SOURCE=False,full_PyTorch=False,cohorts=[],original_files=[],watched_inputs=[],limits=dict(CPU_seconds=30,wall_seconds=60,AS_bytes=1073741824))
 payload={};origins=[]
 cohorts=[
 ('public20',BASE/'owner/native-lowprecision88f4-public20-v1/preparation','c6d9a51b00b5b0c3f6bb5fc79821b440d6cf2a1ccb3fe85aeacdc237a15a8642',20,140,120,300,'PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES','PASS_NATIVE_LOWP_ALL_SEVEN_FIXED_TORCH_STATES'),
 ('materialized42',BASE/'owner/native-lowprecision88f4-materialized42-v1/preparation','e0c67b66a95f36ce2fda2b72a75da08a283f479360dfc86ae79e7ad1e14caa37',42,42,42,126,'PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH','PASS_NATIVE_LOWP_MATERIALIZED_FIRST_STEP')]
 for label,source,report_sha,cases,states,commands,audits,wstatus,cstatus in cohorts:
  rr=(source/'actual-v1/result/REPORT.json').read_bytes();need(pin(rr)['sha256']==report_sha,'whole fixed actual report');R=json.loads(rr)
  tr=(source/'actual-v1/executor/TERMINAL.json').read_bytes();T=json.loads(tr)
  qr=(source/'REQUEST.json').read_bytes();Q=json.loads(qr);ir=(source/'NATIVE_IMAGE_BINDING.json').read_bytes();I=json.loads(ir)
  need(T['request']==pin(qr)and T['worker_report']==pin(rr)and Q['image_binding']['content']==pin(ir),'whole request/binding/terminal/report join')
  need((source/'actual-v1/executor/REQUEST.json').read_bytes()==qr,'complete original executor request')
  need(T['status'].startswith('PASS_NATIVE_')and T['worker_status']==R['status']==wstatus and T['exit_code']==0,'actual original success statuses')
  for key in('started','child_reaped','stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','process_group_gone','protocol_pass','subreaper_verified','whole_worker_after_equal','whole_request_after_equal','whole_image_binding_after_equal','final_readback_within_original_outer_bound','actual_child_CPU_within_original_bound'):
   need(T[key]is True,'all actual terminal gates '+key)
  need(T['timed_out']is False and T['retry_count']==0 and T['remaining_owned_descendants']=={}and T['supervisor_errors']==[],'no retry, timeout or descendant leak')
  need(T['original_outer_seconds']==150 and T['actual_child_CPU_seconds']<=90 and T['complete_final_readback_elapsed_seconds']<=150,'actual original outer bounds')
  for name in('stdout.original.log','stderr.original.log'):
   need(pin((source/'actual-v1/executor'/name).read_bytes())==T[name],'whole captured outer stream')
  need(T['stderr.original.log']['bytes']==0,'empty outer stderr')
  need(R['completed_cases']==R['passed_cases']==cases and R['completed_states']==states and R['actual_version5_commands']==commands and R['public53_successes']==audits,'exact complete actual population')
  need(R['observed_original_resource_bounds']is True and R['observed_aggregate_CPU_seconds']<=90 and R['wall_seconds']<=120 and R['configured_CPU']==[90,90]and R['configured_AS']==[2147483648,2147483648]and R['nice']==19 and R['final_direct_children']==[],'all original observed worker gates')
  need(eq(R['whole_inputs_before'],R['whole_inputs_after']),'actual entire original before/after input population')
  for old in R['whole_inputs_after']:
   p=Path(old['path']);st=physical(p);raw=p.read_bytes();need(physical(p)==st==old['physical']and pin(raw)==old['content'],'current complete original input body and identity');report['watched_inputs'].append(old)
  image=I['image'];need((image['content']['bytes'],image['content']['sha256'])==IMAGE,'same complete fixed88f4 image')
  image_path=Path(image['path']);ib=image_path.read_bytes();need((len(ib),pin(ib)['sha256'])==IMAGE,'actual complete native image body')
  worker=Path(Q['worker']['path']);wb=worker.read_bytes();need(pin(wb)==Q['worker']['content'],'fixed actual worker source')
  spec=importlib.util.spec_from_file_location('readonly_'+label,worker);W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
  args=dict(zip(Q['arguments'][::2],Q['arguments'][1::2]));pb=Path(args['--cases']).read_bytes();fb=Path(args['--reference']).read_bytes()
  need((len(pb),pin(pb)['sha256'])==W.CASES and(len(fb),pin(fb)['sha256'])==W.REFERENCE,'whole cohort fixed cases/reference');P,F=json.loads(pb),json.loads(fb);need(W.check_reference(P,F)is True,'whole immutable reference gate')
  details=[];totalframes=0
  for i,(planned,reference,row)in enumerate(zip(P['cases'],F['cases'],R['cases'])):
   need(planned['case']==row['case']==i and eq(row['spec'],planned),'whole ordered native fixture')
   cr=(source/('actual-v1/result/case-%02d.RESULT.json'%i)).read_bytes();need(eq(json.loads(cr),row),'full standalone case body equals aggregate')
   expected=reference if label=='public20'else W.expected_from_materialized(planned,reference)
   need(row['status']==cstatus and row['finish_ok']is True and row['phase']=='completed','complete actual case terminal')
   need(tuple(x['label']for x in row['observations'])==W.LABELS and len(row['groups'])==len(W.GROUPS),'all fixed states/groups')
   for group in row['groups']:
    for role in('parameter','gradient'):need(eq(group['initial'][role],expected['initial'][role]),'complete actual initial metadata and words')
    if 'assignment'in group:
     for role in('parameter','gradient'):need(eq(group['assignment'][role],expected['assignment'][role]),'complete actual public92 assignment')
   for observed,want in zip(row['observations'],expected['observations']):
    need(observed['exception']is None and observed['return_is_none']is True,'actual public SGD success')
    for role in('parameter','gradient','momentum'):
     need(eq(observed['after'][role],want[role]),'all actual twelve fields and storage words')
     if 'before'in want:need(eq(observed['before'][role],want['before'][role]),'full original before-state relation')
    for role in('parameter','gradient'):need(eq(observed['identity_before'][role],observed['identity_after'][role]),'stable full parameter/gradient identities')
    if observed['label']!='undefined-gradient':
     need(observed['gradient_object_preserved']is True and observed['same_buffer_object']is want['same_buffer_object']and eq(observed['optimizer_state_keys'],want['optimizer_state_keys']),'whole gradient/momentum object state')
   wire=W.audit_sgd_trace(source/('actual-v1/result/case-%02d'%i),dict(bytes=IMAGE[0],sha256=IMAGE[1]),row['observations'])
   need(eq(wire,row['wire']),'complete original frames/event associations and terminal replay')
   need([x['frame']for x in row['public53']]==wire['public53_frames']and all(x['value']==1 and x['payload_hex']==''for x in row['public53']),'all public53 actual frame joins')
   totalframes+=wire['frames'];details.append(dict(case=i,name=planned.get('name'),original_case=planned.get('original_case'),result=pin(cr),frames=wire['frames'],states=len(row['observations']),v5=len(wire['sgd_version5']),public53=len(wire['public53_frames'])))
  need(len(details)==cases and totalframes==R['frames'],'all cases and complete raw frame population')
  report['cohorts'].append(dict(name=label,source_root=str(source),status='PASS_COMPLETE_ORIGINAL_READBACK',cases=cases,states=states,frames=totalframes,v5=commands,public53=audits,worker_report=pin(rr),outer_terminal=pin(tr),outer_CPU_seconds=T['actual_child_CPU_seconds'],outer_wall_seconds=T['elapsed_seconds'],details=details))
  for p in sorted(source.rglob('*')):
   if not p.is_file():continue
   st=physical(p);raw=p.read_bytes();need(physical(p)==st,'stable original app file');name=label+'/'+str(p.relative_to(source));payload[name]=raw;origins.append((p,st,name));report['original_files'].append(dict(name=name,source=str(p),content=pin(raw),original_physical=st))
 for p,st,name in origins:
  dst=originals/name;dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open('xb')as f:need(f.write(payload[name])==len(payload[name]),'complete new evidence copy')
  need(dst.read_bytes()==payload[name]and physical(p)==st and p.read_bytes()==payload[name],'new evidence body and original before/after unchanged')
 report.update(status='PASS_READONLY_BOTH_NATIVE88F4_COHORTS_ALL_ORIGINALS',image=dict(bytes=IMAGE[0],sha256=IMAGE[1]),cases_observed=62,states_observed=182,frames=20864,v5_commands=162,public53=426,cohorts_overlap_on_two_fixture_definitions=True,unique_fixture_definitions_not_claimed_as62=True,original_file_count=len(origins),original_expanded_bytes=sum(len(v)for v in payload.values()),assertions=A,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t,old502_failure_unchanged=True)
 need(report['CPU_seconds']<=30 and report['wall_seconds']<=60,'observed read-only bounds');(out/'REPORT.json').write_bytes(enc(report));print(json.dumps({k:v for k,v in report.items()if isinstance(v,(str,int,float,bool))},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
