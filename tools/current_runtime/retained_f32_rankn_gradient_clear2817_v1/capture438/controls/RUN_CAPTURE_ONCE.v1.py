#!/usr/bin/env python3
"""One exact lawful first438 retained-view clear prefix and complete before/after Owner capture under the unchanged original v3 supervisor."""
import argparse,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only record')
 need(p.read_bytes()==b,'complete record readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);ap.add_argument('--directory',type=Path,required=True);a=ap.parse_args();a.directory.mkdir(parents=True,exist_ok=False)
 result=dict(status='FAIL',started=False,retry_count=0,aggregate_cgroup_qualification=False)
 try:
  raw=a.request.read_bytes();put(a.directory/'REQUEST.json',raw);need(pin(raw)['sha256']==a.request_sha256,'whole frozen request');q=json.loads(raw)
  need(q['schema']=='heptatorch.f32-nonleaf-seed.exact-first438-clear92-capture-request.v1'and q['limits']==LIMITS and q['cohort']==dict(cases=1,stages=1),'fixed legal scope and original limits');need(q['kind']=='candidate-native','new distinct execution role')
  helper=Path(__file__).with_name('PROC_EXIT_PIPE_SUPERVISOR.v3.py');hb=helper.read_bytes();need((len(hb),pin(hb)['sha256'])==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),'whole unchanged v3 supervisor')
  controls={}
  for row in q['control_inputs']:
   p=Path(row['path']);b=p.read_bytes();need(pin(b)==row['content'],'whole fixed control');controls[str(p)]=b
  worker=Path(q['worker']['path']);code=worker.read_bytes();need(pin(code)==q['worker']['content'],'whole fixed worker')
  sp=importlib.util.spec_from_file_location('join_original_pipe_supervisor',helper);S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S);need(S.LIMITS==LIMITS,'unchanged original resources')
  os.nice(max(0,19-os.nice(0)));flags=['-I','-B']if q['kind']=='reference'else['-I','-S','-B']
  overall=time.monotonic();result=S.supervise([sys.executable]+flags+[str(worker),'--request',str(a.request),'--request-sha256',a.request_sha256],a.directory,outer_seconds=150,CPU_seconds=90)
  result['kind']=q['kind'];result['request']=pin(raw);result['whole_worker_after_equal']=worker.read_bytes()==code;result['whole_request_after_equal']=a.request.read_bytes()==raw;result['whole_supervisor_after_equal']=helper.read_bytes()==hb;result['whole_controls_after_equal']=all(Path(n).read_bytes()==b for n,b in controls.items())
  rp=Path(q['worker_report_path']);result['whole_worker_result_pass']=False
  if rp.exists():
   rb=rp.read_bytes();r=json.loads(rb);result['worker_report']=pin(rb);result['worker_status']=r.get('status');result['completed_cases']=r.get('completed_cases');result['passed_cases']=r.get('passed_cases');result['completed_stages']=r.get('completed_stages')
   result['whole_worker_result_pass']=r.get('status')==q['expected_worker_status']and r.get('completed_cases')==r.get('passed_cases')==q['cohort']['cases'] and r.get('completed_stages')==q['cohort']['stages']
  result['complete_final_readback_elapsed_seconds']=time.monotonic()-overall;result['final_readback_within_original_outer_bound']=result['complete_final_readback_elapsed_seconds']<=150
  result['status']='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'if result['protocol_pass']and result['whole_worker_result_pass']and all(result[k]for k in('whole_worker_after_equal','whole_request_after_equal','whole_supervisor_after_equal','whole_controls_after_equal','final_readback_within_original_outer_bound'))else'FAIL';result['aggregate_cgroup_qualification']=False;result['full_Owner_qualification']=False
 except BaseException as e:result['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());result['status']='FAIL'
 put(a.directory/'TERMINAL.json',enc(result));print(json.dumps({k:result.get(k)for k in('status','kind','exit_code','elapsed_seconds','actual_child_CPU_seconds','stdout_EOF','stderr_EOF','cleanup_complete','worker_status','completed_cases','passed_cases','completed_stages','failure')}),flush=True)
 return 0 if result['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
