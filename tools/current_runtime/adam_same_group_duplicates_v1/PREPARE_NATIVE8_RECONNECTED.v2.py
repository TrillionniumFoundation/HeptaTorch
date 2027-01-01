#!/usr/bin/env python3
"""Freeze a new native duplicate8 request from the recovered original reference without executing either cohort."""
import ast,hashlib,json,shutil
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=BASE/"root-adam-duplicate8-v1"
CONTROLS=ROOT/"native-controls-v1"
FIXED=json.loads(r'''{"/workspace/library-files/heptatorch-execution-cp175/root-adam-duplicate8-v1/native-controls-v1/CHECK_NATIVE_ADAM_DUPLICATE8.v2.py":{"sha":"430f6f0f55650524a069681cf7bb89e84c51711c","bytes":25164,"sha256":"8c8a32dd12878e0ca772c55b06cf81df5c0ab9d5cc95badd05b968fca167eb73"},"/workspace/library-files/heptatorch-execution-cp175/root-adam-duplicate8-v1/native-controls-v1/RUN_NATIVE8_ONCE.v1.py":{"sha":"7bf7ebc84c3cdba51a1bb7458b35eb88c71ad445","bytes":4531,"sha256":"b4da7b1c686018de4d61338516310413ef4d2333562038adb2a53c7958add2c2"},"/workspace/library-files/heptatorch-execution-cp175/root-adam-duplicate8-v1/native-controls-v1/COMPLETE_NATIVE8_CLOUD_RELATION.json":{"sha":"c0c841218765bcc827bcc8755266e3e82417352a","bytes":73042,"sha256":"7ba5cba4eb95a2445409706a7a2007b410803729e8f1c2bd8daee332c7efa38c"},"/workspace/library-files/heptatorch-execution-cp175/root-adam-duplicate8-v1/native-controls-v1/COMPLETE_NATIVE8_REFERENCE_STATUS_RELATION.v2.json":{"sha":"2ed457491fe71207668153ca6055b35689ec55ec","bytes":53474,"sha256":"0c04fd78a472823dde9923cd9289b28d0ed9653db7d9be51334ab60e8940dee3"}}''')
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists(): assert p.read_bytes()==b,str(p)
 else:
  with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
for name,w in FIXED.items():
 p=Path(name);b=p.read_bytes();q=pin(b)
 assert q["bytes"]==w["bytes"]and q["sha256"]==w["sha256"]and q["git_blob_sha"]==w["sha"],name
 if p.suffix==".py":ast.parse(b)
original=ROOT/"native-controls-v1/CHECK_NATIVE_ADAM_DUPLICATE8.v1.py"
if original.exists():
 b=original.read_bytes()
 if len(b)==25164 and pin(b)["sha256"]=="09d9c1f3a4a5290a75653c03b4ee72722dfac495e5d3b38bd7ea58e4a91271b7":
  assert b.endswith(b"\n\n");original.write_bytes(b[:-1])
 assert pin(original.read_bytes())["sha256"]=="a9927846f0865e50343b6a91a3361cbe3be94d1c374ccb0a6261e51db05dc42b"
old=BASE/"precision/adam-f64-rank64-native20-v1"
for name,w in {"PROC_EXIT_NATIVE_HELPERS.v2.py":(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"),"PROC_EXIT_PIPE_SUPERVISOR.v2.py":(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")}.items():
 b=(old/"native-controls-v1"/name).read_bytes();assert(len(b),pin(b)["sha256"])==w
 put(CONTROLS/name,b);ast.parse(b)
reference=ROOT/"actual-reference8-v1/result/REPORT.json";rb=reference.read_bytes()
assert(len(rb),pin(rb)["sha256"])==(1237672,"5ff5c908f3cf40a5915ea01b8733bf0d7b287fd8c8b009091021ba0b4f51a11e")
r=json.loads(rb);assert r["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL8_ADAM_DUPLICATE_LIFECYCLES_ONLY"and r["completed_cases"]==r["passed_cases"]==8 and r["completed_stages"]==72
assert all(x["status"]=="PASS_ACTUAL_FIXED_TORCH_DUPLICATE_ADAM_LIFECYCLE_ONLY"and len(x["stages"])==9 for x in r["cases"])
terminal=ROOT/"actual-reference8-v1/TERMINAL.json";tb=terminal.read_bytes()
assert(len(tb),pin(tb)["sha256"])==(3312,"b6c31effd766af20ebffb6283f0224c7af94393c645330a11d1f90bc5580e61a")
t=json.loads(tb);assert t["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and t["exit_code"]==0 and t["worker_report"]==pin(rb)
fixed_reference=ROOT/"fixed-inputs-v1/FIXED_REFERENCE8_REPORT.json";put(fixed_reference,rb)
qraw=(old/"NATIVE20_REQUEST.v1.json").read_bytes()
assert(len(qraw),pin(qraw)["sha256"])==(6612,"309d2cd4074127135b827c23ecd948a978882c4dc561413e70ede59e5fafb262")
q=json.loads(qraw);old_controls=q["control_inputs"]
worker=CONTROLS/"CHECK_NATIVE_ADAM_DUPLICATE8.v2.py";outer=CONTROLS/"RUN_NATIVE8_ONCE.v1.py"
plan=ROOT/"PREDECLARED_ADAM_DUPLICATE8.json";assert(len(plan.read_bytes()),pin(plan.read_bytes())["sha256"])==(26735,"202f4dd39a69edf8885cc8753f831407864ef71f3289718b4ba7046a7b5ed8c9")
args=q["arguments"]
for key,value in {"--plan":str(plan),"--reference":str(fixed_reference),"--output":str(ROOT/"actual-native8-v2/result")}.items():args[args.index(key)+1]=value
q.update(schema="heptatorch.adam-duplicates.native8-request.v1",arguments=args,cohort=dict(cases=8,stages=72),kind="candidate-native",worker=dict(path=str(worker),content=pin(worker.read_bytes())),worker_report_path=str(ROOT/"actual-native8-v2/result/REPORT.json"),expected_worker_status="PASS_ACTUAL_NATIVE_ADAM_DUPLICATE8_ALL72_FIXED_TORCH_STAGES")
excluded={"RUN_NATIVE_ADAM_F64_RANK64_20_ONCE.v1.py","PREDECLARED_F64_RANK64_20.json","FIXED_REFERENCE20_REPORT.json","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py"}
controls=[Path(x["path"])for x in old_controls if Path(x["path"]).name not in excluded]
controls.extend([worker,outer,CONTROLS/"PROC_EXIT_NATIVE_HELPERS.v2.py",CONTROLS/"PROC_EXIT_PIPE_SUPERVISOR.v2.py",CONTROLS/"COMPLETE_NATIVE8_CLOUD_RELATION.json",CONTROLS/"COMPLETE_NATIVE8_REFERENCE_STATUS_RELATION.v2.json",plan,fixed_reference,terminal])
assert len(controls)==len(set(controls))
q["control_inputs"]=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
for p in controls:
 if p.suffix==".py":ast.parse(p.read_bytes())
request=ROOT/"NATIVE8_REQUEST.v2.json";put(request,enc(q))
assert not(ROOT/"actual-native8-v2").exists()
proof=dict(schema="heptatorch.adam-duplicate8.reconnected-native-preparation.v2",status="PASS_COMPLETE_FIXED_CONTROLS_AND_PYTHON_AST",original_reference_report=pin(rb),original_reference_terminal=pin(tb),worker=pin(worker.read_bytes()),outer=pin(outer.read_bytes()),request=pin(request.read_bytes()),controls=len(controls),cases=8,stages=72,native_executed=False,Torch_reexecuted=False,all_original_resource_limits=q["limits"],request_path=str(request))
put(ROOT/"NATIVE8_PREPARATION.v2.json",enc(proof))
deliver=[p for p in CONTROLS.iterdir()if p.is_file()]+[request,ROOT/"NATIVE8_PREPARATION.v2.json",fixed_reference,reference,terminal,ROOT/"actual-reference8-v1/stdout.original.log",ROOT/"actual-reference8-v1/stderr.original.log"]
manifest=[]
for p in deliver:
 b=p.read_bytes();z=pin(b);manifest.append(dict(local_path=str(p),relative=str(p.relative_to(ROOT)),sha=z["git_blob_sha"],bytes=z["bytes"],sha256=z["sha256"]))
put(ROOT/"NATIVE8_PREPARED_DELIVERY.v2.json",enc(manifest))
print(json.dumps(proof))
