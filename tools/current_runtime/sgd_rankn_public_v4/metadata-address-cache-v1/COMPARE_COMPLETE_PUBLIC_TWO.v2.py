#!/usr/bin/env python3
"""Read complete old/new actual public evidence; never run a model or native code."""
import argparse,gzip,hashlib,json,os,resource,signal,time
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return {k:getattr(s,'st_'+k)for k in('dev','ino','size','mtime_ns','ctime_ns')}
def read(p,w=None):
 before=physical(p);b=p.read_bytes();need(physical(p)==before and not p.is_symlink(),'complete stable regular source evidence')
 if w:
  h=pin(b)
  for k in ('bytes','sha256','git_blob_sha'):
   if k in w:need(h[k]==w[k],'whole original evidence '+str(p)+' '+k)
 return b,{'path':str(p),'physical':before,**pin(b)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for x in ('old','new','output'):p.add_argument('--'+x,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'new independent comparison identity');a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
 started=time.monotonic();cpu=time.process_time();rows=[];bindings=[];complete_files=0;decoded_bytes=0;equal_buffers=0
 for case in (22,23):
  op=a.old/('case-%02d-v1'%case);np=a.new/('case-%02d-v1'%case)
  reports=[];terminals=[]
  for root in (op,np):
   raw,row=read(root/'result/REPORT.json');bindings.append(row);reports.append(json.loads(raw))
   raw,row=read(root/('process/TERMINAL.json' if root==op else 'TERMINAL.json'));bindings.append(row);terminals.append(json.loads(raw))
  old,new=reports;ot,nt=terminals
  need(old['case']==new['case']==case and old['status']=='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'and new['status']=='PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY','retain old resource failure and new complete semantic pass')
  need(ot['actual_child_CPU_seconds']>90 and nt['actual_child_CPU_seconds']<=90 and nt['exit_code']==0 and nt['retry_count']==0 and nt['stdout_eof']and nt['stderr_eof']and nt['child_reaped']and nt['process_group_gone']and not nt['timed_out'],'original strict new total-child resource gate')
  need(old['spec']==new['spec']and old['snapshots']==new['snapshots'],'all actual fixed cases and complete metadata/value snapshots equal')
  need(len(old['observations'])==len(new['observations'])==16,'all original16 public frames')
  for before,after in zip(old['observations'],new['observations']):
   for k in ('label','result','exception','reply_words','state_status','all_before','all_after'):need(before[k]==after[k],'whole public observable '+k)
  need(new['complete_input_bindings_before']==new['complete_input_bindings_after']and new['final_full_package_population']==113 and new['final_complete_runtime_functions']==4525,'complete new input lifecycle')
  files=[{x['path']:x for x in r['files']}for r in reports];need(len(files[0])==len(old['files'])and len(files[1])==len(new['files'])and set(files[0])==set(files[1]),'same complete evidence population with no duplicate paths')
  members=[];equal_case=0
  for name in sorted(files[0]):
   need(not Path(name).is_absolute()and '..'not in Path(name).parts,'normalized original evidence member')
   values=[];identities=[]
   for root,pins in ((op,files[0]),(np,files[1])):
    raw,row=read(root/'result'/name,pins[name]);bindings.append(row);complete_files+=1;decoded=raw
    if 'decoded'in pins[name]:
     decoded=gzip.decompress(raw);need(pin(decoded)==pins[name]['decoded'],'whole inner gzip CRC/SHA/Git/EOF');decoded_bytes+=len(decoded)
    values.append(decoded);identities.append({'compressed':pin(raw),'decoded':pin(decoded)})
   is_trace=name.endswith('.json.gz')
   if not is_trace:need(values[0]==values[1],'all complete original request/response/Owner/scratch and fixture bytes');equal_case+=1;equal_buffers+=1
   members.append({'path':name,'old':identities[0],'new':identities[1],'complete_raw_and_inner_EOF':True,'complete_bytes_equal':not is_trace,'trace_statistics_allowed_to_change':is_trace})
  old_steps=sum(x['steps']for x in old['observations']);new_steps=sum(x['steps']for x in new['observations'])
  row={'case':case,'all16_public_observables_equal':True,'all_complete_snapshots_equal':True,'all_nontrace_complete_payloads_equal':equal_case,'member_count_each':len(members),'members':members,'old_total_child_CPU_seconds':ot['actual_child_CPU_seconds'],'new_total_child_CPU_seconds':nt['actual_child_CPU_seconds'],'old_public_steps':old_steps,'new_public_steps':new_steps,'old_candidate_source':old['source']['candidate'],'new_candidate_source':new['source']['candidate'],'new_retry_count':nt['retry_count']};rows.append(row)
 for row in bindings:need(physical(Path(row['path']))==row['physical'],'all original/candidate physical identities unchanged after complete audit')
 report={'schema':'heptatorch.guard-address-complete-public22-23-independent-byte-comparison.v1','status':'PASS_ALL32_PUBLIC_FRAMES_AND_COMPLETE_BUFFER_SNAPSHOTS','cases':rows,'complete_input_bindings':bindings,'whole_files_read':complete_files,'whole_inner_gzip_decoded_bytes':decoded_bytes,'all_equal_nontrace_files':equal_buffers,'CPU_seconds':time.process_time()-cpu,'elapsed_seconds':time.monotonic()-started,'read_only_audit_limits':{'CPU':30,'wall':45,'AS':268435456,'nice':19},'source_VM_executed':False,'native_executed':False,'Torch_executed':False,'old_failures_changed':False,'runtime_qualification':False,'full_SOURCE_admission':None}
 need(report['CPU_seconds']<=30 and report['elapsed_seconds']<=45,'complete independent readonly audit budget');b=enc(report);(a.output/'REPORT.json').write_bytes(b);print(json.dumps({'status':report['status'],'report':pin(b),'CPU_seconds':report['CPU_seconds'],'elapsed_seconds':report['elapsed_seconds'],'files':complete_files,'decoded_bytes':decoded_bytes,'equal_buffers':equal_buffers,'steps':[{k:x[k]for k in ('case','old_public_steps','new_public_steps')}for x in rows]},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
