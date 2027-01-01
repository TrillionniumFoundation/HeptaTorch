#!/usr/bin/env python3
"""Freeze two distinct lawful low-precision Adam cohorts; launch neither here."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-admission-v1")
F64=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1")
B=Path("/workspace/library-files/heptatorch-execution-cp175")
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create")
 need(p.read_bytes()==b,"whole readback")
def row(p):return dict(path=str(p),content=pin(p.read_bytes()))
for n in ("CHECK_EXISTING_PUBLIC_LOWP12.v1.py","RUN_EXISTING_PUBLIC_LOWP12_ONCE.v1.py","REFERENCE_ADAM_LOWP12.v1.py","RUN_REFERENCE_ADAM_LOWP12_ONCE.v1.py","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py","ORIGINAL_PUBLIC_TRACE_READER.py","DECLARE_ADAM_LOWP12.v1.py"):ast.parse((ROOT/n).read_bytes())
relations={}
for n,actual in (("BOUNDARY_WORKER_COMPLETE_INVERSE.json","CHECK_EXISTING_PUBLIC_LOWP12.v1.py"),("BOUNDARY_OUTER_COMPLETE_INVERSE.json","RUN_EXISTING_PUBLIC_LOWP12_ONCE.v1.py"),("REFERENCE_WORKER_COMPLETE_INVERSE.json","REFERENCE_ADAM_LOWP12.v1.py"),("REFERENCE_OUTER_COMPLETE_INVERSE.json","RUN_REFERENCE_ADAM_LOWP12_ONCE.v1.py")):
 d=json.loads((ROOT/n).read_bytes());before=d["before"];after=d["after"];s=before
 for e in d["edits"]:
  need(s.count(e["before"])==e.get("count",1),"declared exact forward edit count");s=s.replace(e["before"],e["after"])
 need(s==after==(ROOT/actual).read_text(),"entire forward relation")
 for e in reversed(d["edits"]):
  need(s.count(e["after"])==e.get("count",1),"declared exact inverse edit count");s=s.replace(e["after"],e["before"])
 need(s==before,"entire inverse relation");relations[n]=dict(edits=len(d["edits"]),complete_forward=True,complete_inverse=True)
plan=ROOT/"PREDECLARED_ADAM_LOWP12.json";manifest=ROOT/"CLIENT14_MANIFEST.json"
native=ROOT/"actual-existing-public12-v1"
q=dict(schema="heptatorch.adam-lowprecision.legal-boundary-request.v1",kind="baseline-native",limits=LIMITS,cohort=dict(cases=12,stages=12),worker=row(ROOT/"CHECK_EXISTING_PUBLIC_LOWP12.v1.py"),worker_report_path=str(native/"result/REPORT.json"),expected_worker_status="PASS_ACTUAL_12_LEGAL_BOUNDARIES_WITH_LOWP_UNIMPLEMENTED",control_inputs=[row(ROOT/n)for n in("RUN_EXISTING_PUBLIC_LOWP12_ONCE.v1.py","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py","ORIGINAL_PUBLIC_TRACE_READER.py","CLIENT14_MANIFEST.json","PREDECLARED_ADAM_LOWP12.json")],arguments=["--client",str(F64/"client-source-v1/client"),"--client-manifest",str(manifest),"--client-manifest-sha256",pin(manifest.read_bytes())["sha256"],"--image",str(F64/"nativefce3c16f-f64-inline-local-v1/cold/heptatorch"),"--binding",str(F64/"image-binding-v1/NATIVE_IMAGE_BINDING.json"),"--plan",str(plan),"--plan-sha256",pin(plan.read_bytes())["sha256"],"--output",str(native/"result")],scope=dict(ordinary_valid_API_only=True,optimizer_update_requested=False,damaged_Owner_or_malformed_wire=False,lowprecision_compatibility=False))
put(ROOT/"REQUEST_EXISTING_PUBLIC12.v1.json",enc(q))
ref=ROOT/"actual-reference12-v1"
q=dict(schema="heptatorch.adam-lowprecision.reference-request.v1",kind="reference",limits=LIMITS,cohort=dict(cases=12,stages=108),worker=row(ROOT/"REFERENCE_ADAM_LOWP12.v1.py"),worker_report_path=str(ref/"result/REPORT.json"),expected_worker_status="PASS_ACTUAL_FIXED_TORCH_ALL12_ADAM_LOWP_LIFECYCLES_ONLY",control_inputs=[row(ROOT/n)for n in("RUN_REFERENCE_ADAM_LOWP12_ONCE.v1.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py","PREDECLARED_ADAM_LOWP12.json")],arguments=["--site",str(B/"precision/lowprecision-rankn-sgd-v5/reference-download/site-v2"),"--manifest",str(B/"precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json"),"--plan",str(plan),"--output",str(ref/"result")],scope=dict(ordinary_valid_Torch_API_only=True,HIA_execution=False,damaged_Owner_or_malformed_wire=False))
put(ROOT/"REQUEST_REFERENCE12.v1.json",enc(q))
put(ROOT/"CONTROLS_PREPARATION_REPORT.json",enc(dict(status="PASS_ACTUAL_AST_AND_COMPLETE_SOURCE_RELATIONS_ONLY",relations=relations,new_execution_started=False)))
for n in ["CHECK_EXISTING_PUBLIC_LOWP12.v1.py","RUN_EXISTING_PUBLIC_LOWP12_ONCE.v1.py","BOUNDARY_WORKER_COMPLETE_INVERSE.json","BOUNDARY_OUTER_COMPLETE_INVERSE.json","DECLARE_ADAM_LOWP12.v1.py","PREDECLARED_ADAM_LOWP12.json","CLIENT14_MANIFEST.json","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py","ORIGINAL_PUBLIC_TRACE_READER.py","REFERENCE_ADAM_LOWP12.v1.py","REFERENCE_WORKER_COMPLETE_INVERSE.json","RUN_REFERENCE_ADAM_LOWP12_ONCE.v1.py","REFERENCE_OUTER_COMPLETE_INVERSE.json","REQUEST_EXISTING_PUBLIC12.v1.json","REQUEST_REFERENCE12.v1.json","CONTROLS_PREPARATION_REPORT.json"]:
 print(json.dumps(dict(path=n,**pin((ROOT/n).read_bytes()))))
