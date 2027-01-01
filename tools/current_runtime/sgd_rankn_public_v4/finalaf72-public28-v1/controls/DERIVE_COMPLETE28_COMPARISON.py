#!/usr/bin/env python3
"""Freeze an explicit all28 readback revision of the original comparison."""
import ast,hashlib,json,os,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
before=(ROOT/"frozen/ORIGINAL_COMPARE_FIXED22_23.py").read_bytes()
assert pin(before)==dict(bytes=8122,sha256="39598203933b4614df1ea496a1cca047823df6a9c0c6a62894472b22cc75ffc7",git_blob_sha="a738963d847d32abc142d05ceb2441def7f5ec5c")
text=before.decode();edits=[]
def change(old,new,n=1):
    global text
    assert text.count(old)==n,(old[:100],text.count(old),n)
    edits.append(dict(before=old,after=new,occurrences=n))
    text=text.replace(old,new)
def freeze(rel):
    raw=(ROOT/rel).read_bytes();p=pin(raw);return (p["bytes"],p["sha256"])
sources={i:freeze(f"actual/case-{i:02d}-v1/result/REPORT.json")for i in range(28)}
terminals={i:freeze(f"actual/case-{i:02d}-v1/process/TERMINAL.json")for i in range(28)}
batch=freeze("actual/BATCH_REPORT.json")
source_old=re.search(r"SOURCE=\{[\s\S]*?\}\nREF=",text)[0][:-len("REF=")]
change(source_old,"SOURCE="+repr(sources)+"\nTERMINALS="+repr(terminals)+"\nBATCH="+repr(batch)+"\n")
change("def main():\n",(ROOT/"controls/CAPTURE_READBACK_HELPER.py").read_text()+"\ndef main():\n")
change('population_cases=[22, 23],all_28_source_cases_passed=False','population_cases=list(range(28)),all_28_source_cases_passed=False')
change('schema="heptatorch.rankn-sgd.actual-captured-hia-torch-comparison.v1"','schema="heptatorch.finalaf72.all28.complete-captured-readback.v1"')
change('inputs=[],comparisons=[],mismatches=[])','inputs=[],comparisons=[],mismatches=[],complete_capture_audits=[])\n    common=None\n    bb=fixed(a.root/"actual/BATCH_REPORT.json",BATCH);batch=json.loads(bb)')
change('refroot=a.root/"fixed-torch-reference-v1/actual-v1"','refroot=a.root/"reference/actual-v1"')
change('a.root/"controls/CASES.json"','a.root/"frozen/CASES.json"')
change('a.root/("case-%02d-v4/result/REPORT.json"%i)','a.root/("actual/case-%02d-v1/result/REPORT.json"%i)')
change('need(src["status"]=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY" and len(src["observations"])==16,"complete actual source cohort")','need(src["status"] in ("PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY","FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND") and len(src["observations"])==16,"complete actual source observations with recorded resource outcome")')
change("{'bytes': 15790613, 'sha256': '6fdffc6e34994abceaf78287c45052f66b2172f836828ad9aaf47818971634ed'}","{'bytes': 15733074, 'sha256': 'af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129'}",2)
change('need(src["cpu_seconds"]<=90 and src["elapsed_seconds"]<=120 and all(src["observed_original_resource_admission"].values()),"original measured source limits")','need(src["complete_input_bindings_before"]==src["complete_input_bindings_after"],"every complete source input unchanged over original run")\n        need(src["final_full_package_population"]==113 and src["final_complete_runtime_functions"]==4524,"exact complete final source population")\n        if common is None:common=bind_common_inputs(src["complete_input_bindings_before"])\n        else:need(common==src["complete_input_bindings_before"],"identical complete source inputs for all28 cases")\n        audit=audit_capture(a.root,i,src,TERMINALS[i]);d["complete_capture_audits"].append(audit)\n        print(json.dumps(dict(case=i,complete_capture_audit=True,original_status=src["status"],decoded_bytes=audit["decoded_bytes"])),flush=True)')
change('d["status"]="PASS_ALL_CAPTURED_FIELDS_OF_FIXED_POPULATION" if not d["mismatches"] else "FAIL_ACTUAL_CAPTURED_DIFFERENCES"','d["status"]="PASS_COMPLETE_CAPTURED_FIELDS_WITH_RECORDED_RESOURCE_FAILURES" if not d["mismatches"] else "FAIL_ACTUAL_CAPTURED_DIFFERENCES"')
change('d["all_28_source_cases_passed"]=(d["population_cases"]==list(range(28)) and not d["mismatches"])','d["original_resource_passed_cases"]=[r["case"]for r in d["complete_capture_audits"]if r["original_case_resource_passed"]]\n    d["original_resource_failed_cases"]=[r["case"]for r in d["complete_capture_audits"]if not r["original_case_resource_passed"]]\n    d["all_28_source_cases_passed"]=(not d["original_resource_failed_cases"] and not d["mismatches"])\n    need(batch["complete_cases"]==28 and batch["passed_cases"]==len(d["original_resource_passed_cases"]) and batch["retries"]==0,"original complete batch retains resource outcome")\n    for k in ("complete_files","decoded_carriers","decoded_bytes","encoded_bytes","public_traces","snapshot_traces","endpoint_bindings"):\n        d["total_"+k]=sum(r[k]for r in d["complete_capture_audits"])\n    d["original_batch_status"]=batch["status"];d["original_batch"]=pin(bb)\n    need(bind_common_inputs(common)==common,"all complete source inputs unchanged after entire readback")\n    d["complete_source_inputs_rechecked"]=116\n    d["CPU_seconds"]=time.process_time();d["actual_resource_limits"]=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))')
after=text.encode();ast.parse(text)
reverse=text
for e in reversed(edits):
    assert reverse.count(e["after"])==e["occurrences"]
    reverse=reverse.replace(e["after"],e["before"])
assert reverse.encode()==before
path=ROOT/"controls/COMPARE_COMPLETE28_CAPTURED.py";save(path,after)
relation=dict(schema="heptatorch.finalaf72.complete28-comparison-explicit-derivation.v1",before=pin(before),after=pin(after),complete_before=before.decode(),complete_after=text,edits=edits,whole_forward_reverse_equal=True,original_field_comparison_loop_unchanged=True,original_resource_failures_remain_failed=True,no_HIA_or_Torch_rerun=True)
save(ROOT/"controls/COMPLETE_COMPARISON_DERIVATION.json",enc(relation))
original_request=json.loads((ROOT/"requests/case-00.json").read_text())
q=dict(schema="heptatorch.finalaf72.complete28.readonly-comparison.v1",worker=dict(path=str(path),**{k:pin(after)[k]for k in("bytes","sha256")}),arguments=["--root",str(ROOT),"--output",str(ROOT/"comparison-v1/result")],limits=original_request["limits"],native_executed=False,Torch_executed=False)
qb=enc(q);save(ROOT/"requests/comparison-v1.json",qb)
save(ROOT/"controls/COMPARISON_FROZEN_INPUTS.json",enc(dict(sources=sources,terminals=terminals,batch=batch,original_control=pin(before),new_control=pin(after),request=pin(qb),new_HIA_execution=False,new_Torch_execution=False)))
print(json.dumps(dict(controller=pin(after),request=pin(qb),inverse=pin(enc(relation)),edits=len(edits),new_identity="comparison-v1"),sort_keys=True))
