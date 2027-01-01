#!/usr/bin/env python3
"""Fix one legal Adagrad20/180 application request after exact native65/MACHINE64 admission."""
import ast, hashlib, json, resource, signal, os
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/adagrad-bcf7293-native20-v1'
C=D/'control-derivation-v1/controls'
I=D/'client-inputs-v1'
F=I/'fixed'
M=D/'machine-binding-v2/NATIVE_MACHINE_IMAGE_BINDING.json'
IMAGE=B/'source/adam-lowp-rankn-bcf7293-native65-machine64-v1/nativebcf7293-lowp-adam-rankn-local-v1/cold/heptatorch'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
PINS={
 C/'CHECK_NATIVE_ADAGRAD20.bcf7293.v1.py':(22324,'6a52d73ac98a4d435cd7c8578d4ad3a864a4bf87308f9991a58ad08839384976'),
 C/'RUN_NATIVE_ADAGRAD20_ONCE.v2.py':(4523,'2edb854f55a94155e70327874083be3c3ce5efee8ab740dc11384659c0a14556'),
 C/'PROC_EXIT_PIPE_SUPERVISOR.v3.py':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),
 C/'PROC_EXIT_NATIVE_HELPERS.v2.py':(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
 C/'ADAGRAD_SCENARIOS.v1.py':(6220,'0ec679df8c6311df6006202e9379a55021218c380f58bcbbabdc8b1dfc0ed3d5'),
 I/'CLIENT14_MANIFEST.json':(1787,'dedcd7368ab0e491a3316a6f9480beeff2bf854973c918a70d94758ca5ab25b7'),
 F/'PLAN.json':(48903,'2309633184a8c78e11fd3bd8465032b00d2eb945367934d681e51f12195a4e9e'),
 F/'FIXED_REFERENCE_REPORT.json':(1454466,'4ad4d27e520bfc59ca55dac60c6b67a0dbaaefe51723cd65bd9bc9bb3d50b8dc'),
 F/'FIXED_REFERENCE_TERMINAL.json':(2243,'dc50391622f3ed5cf821f0c9d413c99c07e560b7e33f2896f0d04d466534cfb7'),
 M:(307776,'296ec30242681a2671316a52844b6a406369d13886e49742048e331643ba3692'),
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
 need(binding['image']['path']==str(IMAGE)and(binding['image']['content']['bytes'],binding['image']['content']['sha256'])==(16650240,'5dc99a474065ced265ad861fff6f8201c23cce618569a467e86e1e0d809fafa9'),'same new image')
 need(binding['source_counts']==dict(functions=4626,blocks=44972,instructions=212856,units_planned=64),'same new full source')
 plan=json.loads(raw[F/'PLAN.json']);reference=json.loads(raw[F/'FIXED_REFERENCE_REPORT.json']);terminal=json.loads(raw[F/'FIXED_REFERENCE_TERMINAL.json'])
 need(len(plan['cases'])==20 and plan['expected_stages']==180 and reference['status']=='PASS_COMPLETE_FIXED_TORCH_ADAGRAD20_180_OBSERVATIONS'and reference['observed_stages']==180,'same complete original20 reference')
 need(terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True,'original actual reference completed')
 worker=C/'CHECK_NATIVE_ADAGRAD20.bcf7293.v1.py';out=D/'actual-native20-v1/result';process=D/'actual-native20-v1/process'
 need(not out.exists()and not process.exists(),'new unexecuted application identity only')
 args=['--client',str(I/'client'),'--client-manifest',str(I/'CLIENT14_MANIFEST.json'),'--image',str(IMAGE),'--binding',str(M),'--binding-sha256',PINS[M][1],'--image-bytes','16650240','--image-sha256','5dc99a474065ced265ad861fff6f8201c23cce618569a467e86e1e0d809fafa9','--plan',str(F/'PLAN.json'),'--reference',str(F/'FIXED_REFERENCE_REPORT.json'),'--scenarios',str(C/'ADAGRAD_SCENARIOS.v1.py'),'--output',str(out)]
 request=dict(schema='heptatorch.adagrad.native20-request.v1',kind='candidate-native',limits=LIMITS,cohort=dict(cases=20,stages=180),worker=dict(path=str(worker),content=pin(raw[worker])),control_inputs=[dict(path=str(p),content=pin(b))for p,b in raw.items()],arguments=args,worker_report_path=str(out/'REPORT.json'),expected_worker_status='PASS_ACTUAL_NATIVE_ADAGRAD20_ALL180_FIXED_TORCH_STAGES',source_runtime=binding['runtime']['content'],source_profile=binding['profile']['content'],actual_machine_report=binding['machine64_complete_report']['content'],actual_image=binding['image']['content'],prior_application_qualification_inherited=False,Torch_execution_requested=False,damaged_Owner_tests=False,malformed_wire_tests=False)
 body=enc(request);path=D/'APPLICATION_REQUEST.v1.json'
 with path.open('xb')as f:need(f.write(body)==len(body),'whole immutable request write')
 need(path.read_bytes()==body and all(p.read_bytes()==b for p,b in raw.items()),'complete request and input reread')
 print(json.dumps(dict(status='PASS_PREPARED_NEW_NATIVE20_REQUEST_ONLY',request=pin(body),output=str(out),native_started=False,Torch_started=False)),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
