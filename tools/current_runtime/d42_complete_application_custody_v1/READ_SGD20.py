"""Re-read fixed d42 lowp SGD20 observations and all original wire; no tensor execution."""
import argparse, hashlib, json, os, resource, signal, stat, time, types
from pathlib import Path
IMAGE=(16662528,'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134')
PINS={
 'd42bfcd2/sgd/preparation-v1/actual-v1/result/REPORT.json':(3040673,'c276f915933c295aa109acf1741f7fef633c4f4de33a1d9b13f549b5ed9d3214'),
 'd42bfcd2/sgd/actual-native20-v1/process/TERMINAL.json':(12548,'39e0a81e08d8282f60aae85358620258ed807abd167d5594ca2aa695fce58f70'),
 'd42bfcd2/prepared-v1/controls/CHECK_NATIVE_SGD20.py':(43717,'775054c30bcbd0f4a68a69d38a491abaa05ca7ca830355f6ee550109fad626dc'),
 'basis-v1/basis/sgd/CASES.json':(60041,'6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d'),
 'basis-v1/basis/sgd/FIXED_REFERENCE_REPORT.json':(1396372,'7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def eq(a,b):return enc(a)==enc(b)
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'ordinary input');return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--originals',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();need(a.originals.is_dir()and not a.output.exists(),'fresh readback output');inputs={}
 def read(rel):
  p=a.originals/rel;ph=physical(p);b=p.read_bytes();need(ph==physical(p)and len(b)==int(ph[4]),'stable whole input')
  if rel in PINS:need((len(b),pin(b)['sha256'])==PINS[rel],'exact role '+rel)
  inputs[rel]=dict(content=pin(b),physical_decimal_strings=ph);return b
 raw={k:read(k)for k in PINS};rp='d42bfcd2/sgd/preparation-v1/actual-v1/result/';wp='d42bfcd2/prepared-v1/controls/CHECK_NATIVE_SGD20.py'
 report=json.loads(raw[rp+'REPORT.json']);term=json.loads(raw['d42bfcd2/sgd/actual-native20-v1/process/TERMINAL.json']);plan=json.loads(raw['basis-v1/basis/sgd/CASES.json']);ref=json.loads(raw['basis-v1/basis/sgd/FIXED_REFERENCE_REPORT.json'])
 need(report['status']=='PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES','original completed140 report')
 need(term['status']=='PASS_NATIVE_LOWP_SGD20_COMPLETE140_AND_TERMINAL'and term['exit_code']==0,'original complete terminal')
 for k in ('stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','final_readback_within_original_outer_bound','actual_child_CPU_within_original_bound','child_reaped','complete140_worker_pass','process_group_gone','protocol_pass','subreaper_verified','whole_image_binding_after_equal','whole_request_after_equal','whole_worker_after_equal'):need(term[k]is True,'original terminal '+k)
 need(term['timed_out']is False and term['retry_count']==0 and term['actual_child_CPU_seconds']<=90 and term['elapsed_seconds']<=150,'original actual resource gate')
 need(report['observed_original_resource_bounds']is True and report['observed_aggregate_CPU_seconds']<=90 and report['wall_seconds']<=120,'original aggregate worker resource gate')
 for k in ('Torch_executed','source_VM_executed','aggregate_cgroup_qualification','full_PyTorch','hard_resource_qualification','inherited_application_qualification'):need(report[k]is False,'original limited scope '+k)
 need(report['source_job11116']=='UNKNOWN'and report['native_executed']is True,'original native scope and unknown historical job')
 worker=types.ModuleType('_original_sgd_readonly');worker.__file__=str(a.originals/wp);exec(compile(raw[wp],worker.__file__,'exec'),worker.__dict__)
 worker.check_reference(plan,ref)
 need(len(report['cases'])==20,'complete twenty native cases')
 frames=observations=audits=updates=0;rows=[]
 for i,(row,spec,wantcase)in enumerate(zip(report['cases'],plan['cases'],ref['cases'])):
  need(row['case']==spec['case']==wantcase['case']==i and eq(row['spec'],spec),'exact case input identity')
  need(row['status']=='PASS_NATIVE_LOWP_ALL_SEVEN_FIXED_TORCH_STATES'and row['finish_ok']is True and row['phase']=='completed','actual complete case')
  rel=rp+'case-%02d.RESULT.json'%i;need(eq(json.loads(read(rel)),row),'entire aggregate/per-case identity')
  need(len(row['groups'])==4 and tuple(x['label']for x in row['observations'])==worker.LABELS,'four fresh groups and all seven states')
  handles=set()
  for j,g in enumerate(row['groups']):
   need(g['index']==j and tuple(g['labels'])==worker.GROUPS[j],'exact original group order')
   for role in ('parameter','gradient'):
    worker.compare_full(g['initial'][role],wantcase['initial'][role],str(i)+'/initial/'+role)
    handle=g['initial_identities'][role]['public_handle'];need(type(handle)is int and handle not in handles,'four distinct fresh tensor pairs');handles.add(handle)
   if j==0:
    for role in ('parameter','gradient'):worker.compare_full(g['assignment'][role],wantcase['assignment'][role],str(i)+'/assignment/'+role)
    need(wantcase['assignment']['same_grad_object']is True,'fixed assignment identity')
  for obs,want in zip(row['observations'],wantcase['observations']):
   label=obs['label'];need(label==want['label']and eq(obs['exception'],want.get('exception'))and obs['step_returned']is True and obs['return_is_none']is True,'same actual step result')
   need(eq(obs['config_words'],plan['configs']['plain'if label=='undefined-gradient'else label]),'all exact six u64 scalar words')
   if 'before'in want:
    for role in ('parameter','gradient','momentum'):worker.compare_full(obs['before'][role],want['before'][role],label+'/before/'+role)
   for role in ('parameter','gradient','momentum'):worker.compare_full(obs['after'][role],want[role],label+'/after/'+role)
   for role in ('parameter','gradient'):need(eq(obs['identity_before'][role],obs['identity_after'][role]),'stable exact parameter/gradient identities')
   if obs['momentum_handle_before']:
    need(eq(obs['identity_before']['momentum'],obs['identity_after']['momentum'])and obs['same_buffer_object']is True,'same continuing buffer object')
   if obs['momentum_handle_after']:
    need(obs['momentum_handle_after']==obs['identity_after']['momentum']['public_handle']and obs['momentum_handle_after']not in (obs['identity_after']['parameter']['public_handle'],obs['identity_after']['gradient']['public_handle']),'actual distinct momentum identity')
   if label=='undefined-gradient':need(obs['grad_bound']is want['grad_bound']is False and obs['after']['momentum']is None and obs['optimizer_state_keys']==[],'exact undefined-gradient state')
   else:need(obs['gradient_object_preserved']is want['grad_object_preserved']is True and obs['same_buffer_object']is want['same_buffer_object']and eq(obs['optimizer_state_keys'],want['optimizer_state_keys']),'exact optimizer and object semantics')
   observations+=1
  trace=a.originals/(rp+'case-%02d'%i);files={}
  for p in sorted(trace.iterdir()):
   need(p.is_file()and not p.is_symlink(),'complete ordinary trace files');files[p.name]=pin(read(p.relative_to(a.originals).as_posix()))
  need(eq(files,row['complete_saved_files']),'all saved streams complete content')
  replay=worker.audit_sgd_trace(trace,dict(bytes=IMAGE[0],sha256=IMAGE[1]),row['observations']);need(eq(replay,row['wire']),'every original pure wire audit result matches')
  need([x['frame']for x in row['public53']]==replay['public53_frames'],'all actual public53 stage joins')
  for k in ('child_reaped','direct_children_unchanged','pid_absent','process_group_absent'):need(row['terminal'][k]is True,'actual child final gate '+k)
  need(row['terminal']['exit_code']==0,'actual child zero exit')
  frames+=replay['frames'];audits+=len(replay['public53_frames']);updates+=len(replay['sgd_version5']);rows.append(dict(case=i,whole_case=pin(read(rel)),frames=replay['frames'],public53=replay['public53_frames'],actual_version5_commands=len(replay['sgd_version5']),all_seven_fixed_reference_states_equal=True,complete_streams=files))
 need(frames==report['frames']==14816 and observations==report['completed_states']==140 and audits==report['public53_successes']==300 and updates==report['actual_version5_commands']==120,'complete actual populations')
 for rel,q in inputs.items():
  p=a.originals/rel;need(physical(p)==q['physical_decimal_strings']and pin(p.read_bytes())==q['content'],'all final whole bytes/entity unchanged')
 result=dict(schema='heptatorch.d42.sgd20.restored-complete-readback.v1',status='PASS_READONLY_ALL140_STATES_AND14816_FRAMES',cases=rows,inputs=inputs,completed_cases=20,states=observations,frames=frames,public53=audits,actual_version5_commands=updates,native_executed=False,Torch_executed=False,HIA_VM_executed=False,original_audit_and_compare_functions_called_without_main=True,aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456))
 need(result['CPU_seconds']<=10 and result['wall_seconds']<=15,'read-only original bound');a.output.mkdir(parents=True);b=enc(result);(a.output/'REPORT.json').write_bytes(b);need((a.output/'REPORT.json').read_bytes()==b,'complete report');print(json.dumps({k:result[k]for k in('status','completed_cases','states','frames','public53','CPU_seconds','wall_seconds')}))
if __name__=='__main__':main()
