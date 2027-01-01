#!/usr/bin/env python3
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
W=H/'CHECK_CAPTURED_FIRST_STEP.v1.py'
S=H/'native12-active-v1/PROC_EXIT_PIPE_SUPERVISOR.v3.py'
def main():
 wb=W.read_bytes();sb=S.read_bytes()
 assert(len(wb),hashlib.sha256(wb).hexdigest())==(8291, 'b88c4cf00a18b17e94052794842b46d35ed58abbcf9ff16b7652ea72111ab240')
 assert(len(sb),hashlib.sha256(sb).hexdigest())==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')
 sp=importlib.util.spec_from_file_location('original_supervisor',S);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
 d=H/'first-step-original-VM-process-v1';d.mkdir(exist_ok=False);os.nice(max(0,19-os.nice(0)));started=time.monotonic();argv=[sys.executable,'-I','-S','-B',str(W)]
 M.put(d/'REQUEST.json',M.enc(dict(argv=argv,worker=M.pin(wb),supervisor=M.pin(sb),limits=M.LIMITS,native_requested=False,VM_requested=True,Torch_requested=False,only_original_legal_snapshot=True,damaged_Owner=False,malformed_wire=False,retry_count=0)))
 r=M.supervise(argv,d,outer_seconds=150,CPU_seconds=90);r['inputs_after_equal']=W.read_bytes()==wb and S.read_bytes()==sb
 p=H/'first-step-original-VM-v1/REPORT.json'
 if p.is_file():
  raw=p.read_bytes();v=json.loads(raw);r['worker_report']=M.pin(raw);r['worker_status']=v['status'];r['complete_worker_pass']=v['status']=='PASS_DIAGNOSED_ORIGINAL_LEGAL_FIRST_STEP_REJECTION'
 else:r['complete_worker_pass']=False
 r['final_elapsed_seconds']=time.monotonic()-started;r['aggregate_cgroup_qualification']=False
 r['status']='PASS_ORIGINAL_LEGAL_FIRST_STEP_DIAGNOSTIC_AND_TERMINAL'if r['protocol_pass']and r['complete_worker_pass']and r['inputs_after_equal']and r['final_elapsed_seconds']<=150 else'FAIL'
 M.put(d/'TERMINAL.json',M.enc(r));print(json.dumps({k:r.get(k)for k in('status','exit_code','elapsed_seconds','actual_child_CPU_seconds','stdout_EOF','stderr_EOF','cleanup_complete','worker_status')},sort_keys=True),flush=True)
 return int(r['status']!='PASS_ORIGINAL_LEGAL_FIRST_STEP_DIAGNOSTIC_AND_TERMINAL')
if __name__=='__main__':raise SystemExit(main())
