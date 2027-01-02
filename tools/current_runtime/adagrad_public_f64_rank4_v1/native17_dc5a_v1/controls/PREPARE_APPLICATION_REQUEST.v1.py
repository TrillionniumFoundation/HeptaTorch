#!/usr/bin/env python3
"""Fix one legal F64 Adagrad17/153 request after exact dc5a native65/MACHINE64 admission."""
import ast, hashlib, json, resource, signal, os
from pathlib import Path
D=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-native17-r71-v1")
C=D/'controls'
I=D/'inputs'
F=I
M=D/'machine-admission-v2/NATIVE_MACHINE_IMAGE_BINDING.json'
IMAGE=Path("/home/qq/HeptaTorch-work/root-dc5a9f6b-native-r70-v1/native65/cold/heptatorch")
CLIENT=Path('/home/qq/HeptaTorch-work/source-adagrad-f64-on2817-r71-v1/complete113-v1/client')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
PINS={
 C/'CHECK_NATIVE_ADAGRAD_F64_17.v1.py':(26698,"f1cb8374bf605487e6333e1b70551115d0ef35a75786c109a0234032250e2abc"),
 C/'RUN_NATIVE_ADAGRAD_F64_17_ONCE.v1.py':(4531,"b3bb245b1b983477f0ba5d14c47321eda29723ff7ced31919d76c435f256916c"),
 C/'PROC_EXIT_PIPE_SUPERVISOR.v3.py':(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"),
 C/'PROC_EXIT_NATIVE_HELPERS.v2.py':(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"),
 C/'ADAGRAD_F64_SCENARIOS.v1.py':(6302,"850a8a12c1f45148bb1e90826b5d5c116f70de1245432289d415597d44a616e2"),
 I/'CLIENT16_MANIFEST.json':(2064,"5b08ab1192dc45d680f57f8f7253a294c2214943523bc7c01c39b5826fd8595b"),
 F/'PLAN.json':(45852,"6d75c1168b18614e83ad70e5e6d10f78ce8779fde5bf5d5de5b748203b16b797"),
 F/'FIXED_REFERENCE_REPORT.json':(1164561,"1fe8fd0ae96ff06011fefa94ac71aa32836d0ff7c227ce1663d0c3a71e4ac6c7"),
 F/'FIXED_REFERENCE_TERMINAL.json':(2831,"2f2993818414457c1f075ad0741b1626fbff5ecf74fd476d0796a671d1276aa9"),
 M:(277833,"1618460e266dc486e7fac18fb171139f517f27b09087dbeb3fec73440793bf05"),
}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 raw={}
 for p,want in PINS.items():
  b=p.read_bytes();need((len(b),pin(b)['sha256'])==want,'complete fixed request input '+str(p));raw[p]=b
  if p.suffix=='.py':ast.parse(b);compile(b,str(p),'exec')
 binding=json.loads(raw[M]);need(binding['complete_machine64_actual_admission']is True and binding['machine64_source_and_image_bound']is True,'completed actual machine gate')
 need(binding['image']['path']==str(IMAGE)and(binding['image']['content']['bytes'],binding['image']['content']['sha256'])==(16445440,'a907a4356f84bd83bc5d597b2918f18f3fe0028bb523b60c6834c68fde9c1c26'),'same new image')
 need(binding['source_counts']==dict(functions=4727,blocks=45815,instructions=217659,units_planned=64),'same new full source')
 plan=json.loads(raw[F/'PLAN.json']);reference=json.loads(raw[F/'FIXED_REFERENCE_REPORT.json']);terminal=json.loads(raw[F/'FIXED_REFERENCE_TERMINAL.json'])
 need(len(plan['cases'])==17 and plan['expected_cases']==17 and plan['expected_stages']==153 and reference['status']=='PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153'and reference['completed_cases']==reference['passed_cases']==17 and reference['completed_stages']==153,'same complete original17 reference')
 need(terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True,'original actual reference completed')
 worker=C/'CHECK_NATIVE_ADAGRAD_F64_17.v1.py';out=D/'actual-native17-v1/result';process=D/'actual-native17-v1/process'
 need(not out.exists()and not process.exists(),'new unexecuted application identity only')
 args=['--client',str(CLIENT),'--client-manifest',str(I/'CLIENT16_MANIFEST.json'),'--image',str(IMAGE),'--binding',str(M),'--binding-sha256',PINS[M][1],'--image-bytes','16445440','--image-sha256','a907a4356f84bd83bc5d597b2918f18f3fe0028bb523b60c6834c68fde9c1c26','--plan',str(F/'PLAN.json'),'--reference',str(F/'FIXED_REFERENCE_REPORT.json'),'--reference-terminal',str(F/'FIXED_REFERENCE_TERMINAL.json'),'--scenarios',str(C/'ADAGRAD_F64_SCENARIOS.v1.py'),'--output',str(out)]
 request=dict(schema='heptatorch.adagrad-f64.native17-request.v1',kind='candidate-native',limits=LIMITS,cohort=dict(cases=17,stages=153),worker=dict(path=str(worker),content=pin(raw[worker])),control_inputs=[dict(path=str(p),content=pin(b))for p,b in raw.items()],arguments=args,worker_report_path=str(out/'REPORT.json'),expected_worker_status='PASS_ACTUAL_NATIVE_ADAGRAD_F64_17_ALL153_FIXED_TORCH_STAGES',source_runtime=binding['runtime']['content'],source_profile=binding['profile']['content'],actual_machine_report=binding['machine64_complete_report']['content'],actual_image=binding['image']['content'],prior_application_qualification_inherited=False,Torch_execution_requested=False,damaged_Owner_tests=False,malformed_wire_tests=False)
 body=enc(request);path=D/'APPLICATION_REQUEST.v1.json'
 with path.open('xb')as f:need(f.write(body)==len(body),'whole immutable request write')
 need(path.read_bytes()==body and all(p.read_bytes()==b for p,b in raw.items()),'complete request and input reread')
 print(json.dumps(dict(status='PASS_PREPARED_NEW_NATIVE17_REQUEST_ONLY',request=pin(body),output=str(out),native_started=False,Torch_started=False)),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
