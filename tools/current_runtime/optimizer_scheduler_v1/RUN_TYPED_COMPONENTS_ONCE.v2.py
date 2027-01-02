#!/usr/bin/env python3
import hashlib,json,os,sys,time,types
from pathlib import Path
R=Path(__file__).resolve().parent
WORKER_PIN=(8954, 'e1d473ae714514ceb1f023ce63001c64963cf37cbbdfa7f2db47081a4af57523')
SUPERVISOR_PIN=(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')
def same(b,p):assert(len(b),hashlib.sha256(b).hexdigest())==p
def main():
 out=R/'actual-typed-components-v2';out.mkdir(exist_ok=False)
 worker=R/'CHECK_STEPLR_TYPED_COMPONENTS.v2.py';wb=worker.read_bytes();same(wb,WORKER_PIN)
 sp=R/'PROC_EXIT_PIPE_SUPERVISOR.v3.py';sb=sp.read_bytes();same(sb,SUPERVISOR_PIN)
 m=types.ModuleType('unchanged_real_pipe_supervisor');m.__file__=str(sp);exec(compile(sb,str(sp),'exec'),m.__dict__)
 os.nice(max(0,19-os.nice(0)));start=time.monotonic()
 argv=[sys.executable,'-I','-S','-B',str(worker),'--output',str(out/'result')]
 request={'scope':'fixed HIA scalar component VM; CPython arithmetic oracle; no Torch/native/Owner','argv':argv,'worker':{'bytes':WORKER_PIN[0],'sha256':WORKER_PIN[1]},'supervisor':{'bytes':SUPERVISOR_PIN[0],'sha256':SUPERVISOR_PIN[1]},'CPU':90,'wall':120,'outer':150,'AS':2147483648,'planned_cases':18}
 m.put(out/'REQUEST.json',m.enc(request));result=m.supervise(argv,out,outer_seconds=150,CPU_seconds=90)
 result['source_VM_scope']=request['scope'];result['whole_controls_after_equal']=worker.read_bytes()==wb and sp.read_bytes()==sb
 rp=out/'result/REPORT.json'
 if rp.exists():
  rb=rp.read_bytes();report=json.loads(rb);result['worker_report']=m.pin(rb);result['worker_status']=report.get('status');result['completed_cases']=report.get('completed_cases');result['passed_cases']=report.get('passed_cases');complete=report.get('status')=='PASS_COMPLETE_TYPED_SCALAR_COMPONENTS'and report.get('completed_cases')==report.get('passed_cases')==18 and report.get('completed_special_cases')==report.get('passed_special_cases')==97
 else:complete=False
 result['complete_final_readback_seconds']=time.monotonic()-start;result['status']='PASS'if result['protocol_pass']and complete and result['whole_controls_after_equal']and result['complete_final_readback_seconds']<=150 else'FAIL'
 result['Torch_executed']=False;result['native_executed']=False;result['hard_cgroup_qualification']=False;m.put(out/'TERMINAL.json',m.enc(result));print(json.dumps({k:result.get(k)for k in ('status','exit_code','stdout_EOF','stderr_EOF','elapsed_seconds','actual_child_CPU_seconds','worker_status','completed_cases','passed_cases')}),flush=True);return 0 if result['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
