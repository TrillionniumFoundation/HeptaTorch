#!/usr/bin/env python3
"""Prepare one exact rank5/17/64 layout cohort against a completed native binding."""
import argparse, ast, hashlib, json
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
PARENT=BASE/"owner/adam-lowprecision-rankn-v1/native12-active-v1"
REFERENCE=BASE/"root-lowp-highrank-reference-v1"
CLIENT=BASE/"owner/adam-lowprecision-rankn-v1/client-v1"
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"complete write readback")
def fixed(p,n,digest):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==(n,digest),"fixed complete input "+str(p));return b
def relation(before,edits,label):
 after=before.decode()
 for old,new,count in edits:
  need(after.count(old)==count,label+" exact forward edit");after=after.replace(old,new)
 reverse=after
 for old,new,count in reversed(edits):
  need(reverse.count(new)==count,label+" exact inverse edit");reverse=reverse.replace(new,old)
 need(reverse.encode()==before,label+" full inverse")
 raw=after.encode()
 return raw,dict(label=label,before=pin(before),after=pin(raw),before_utf8=before.decode(),after_utf8=after,edits=[dict(before=o,after=n,occurrences=c)for o,n,c in edits],complete_forward_and_inverse=True)
def function_bodies(raw):
 tree=ast.parse(raw);lines=raw.decode().splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--binding",type=Path,required=True);ap.add_argument("--source-sha256",required=True);ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 parent_worker=fixed(PARENT/"CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py",25227,"5488e7b1e70dc901443b619aeb67222e8c6accf7c2ceb7c4b051921808af88b4")
 parent_outer=fixed(PARENT/"RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py",4595,"4b87c8b2070e7798070f08061aeba6f26cbeedb1fc7582db5bd17aa78ea0c369")
 helper=fixed(PARENT/"PROC_EXIT_NATIVE_HELPERS.v2.py",43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
 supervisor=fixed(PARENT/"PROC_EXIT_PIPE_SUPERVISOR.v3.py",15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0")
 plan_raw=fixed(REFERENCE/"PLAN.json",36315,"458f52f26abf72fd98914d629c58420904a69f011d6823d7c99dbefe6d4f9dbd")
 ref_path=REFERENCE/"actual-reference-v1/result/REPORT.json"
 ref_raw=fixed(ref_path,1745961,"962d6d659260e5d91fa79e98aa0f478914837ce3c26c39b84903d172e028d9c7")
 client_manifest=fixed(CLIENT/"CLIENT14_MANIFEST.json",2683,"37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987")
 plan=json.loads(plan_raw);reference=json.loads(ref_raw)
 need(plan["ranks"]==[5,17,64]and plan["dtype_codes"]==[5,6],"fixed layout domain")
 need(len(plan["cases"])==12 and [x["case"]for x in plan["cases"]]==list(range(12)),"all twelve predeclared cases")
 need({(x["dtype"],x["optimizer"],x["rank"])for x in plan["cases"]}=={(d,o,r)for d in(5,6)for o in("Adam","AdamW")for r in(5,17,64)},"exact dtype optimizer rank Cartesian population")
 need(reference["completed_cases"]==reference["passed_cases"]==12 and reference["completed_stages"]==108,"all fixed reference stages")
 binding_raw=a.binding.read_bytes();binding=json.loads(binding_raw)
 need(binding["schema"]=="heptatorch.adam-lowprecision.native65-image-binding.v1"and binding["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","completed exact native binding")
 need(binding["runtime"]["content"]["sha256"]==a.source_sha256 and binding["source_units"]==64 and binding["completed_native_processes"]==65 and binding["objects_reused"]is False,"explicit new full source native identity")
 image=binding["image"]["content"];profile=binding["profile"]["content"];runtime=binding["runtime"]["content"]
 need(pin(Path(binding["image"]["path"]).read_bytes())==image,"whole completed image")
 need(0<image["bytes"]<=16777216 and binding["native_application_execution_inherited"]is False,"original image cap and fresh application")
 rank_map={r:[x["case"]for x in plan["cases"]if x["rank"]==r]for r in(5,17,64)}
 old_rank_line='  need([x["case"]for x in plan["cases"]]==selected and [x["case"]for x in plan["cases"]if x["rank"]==5]==[2,5,8,11],"all fixed cases and all four actual rank5 cases")'
 new_rank_line='  need([x["case"]for x in plan["cases"]]==selected and {r:[x["case"]for x in plan["cases"]if x["rank"]==r]for r in(5,17,64)}=='+repr(rank_map)+',"all fixed layout cases and exact rank populations")'
 edits=[
 ('"""Actual lowprecision Adam12 including rank5 against all complete fixed12 reference cases; no VM or Torch."""','"""Actual fixed rank5/17/64 layout Adam12 against all108 reference stages."""',1),
 ('PLAN_PIN=(13069,"8e8d68bce985a8d16146be6e759f7c3b799d1410b4068080b3d276baf42c89dd")','PLAN_PIN=(36315,"458f52f26abf72fd98914d629c58420904a69f011d6823d7c99dbefe6d4f9dbd")',1),
 ('REFERENCE_PIN=(637098,"0a066036b0dc9371252716c3d19b866fe280237acf72ff809d8e69e4b7c0d945")','REFERENCE_PIN=(1745961,"962d6d659260e5d91fa79e98aa0f478914837ce3c26c39b84903d172e028d9c7")',1),
 ('IMAGE_PIN=(16650240,"5dc99a474065ced265ad861fff6f8201c23cce618569a467e86e1e0d809fafa9")','IMAGE_PIN=('+str(image["bytes"])+',"'+image["sha256"]+'")',1),
 ('PROFILE_PIN=(29401,"9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d")','PROFILE_PIN=('+str(profile["bytes"])+',"'+profile["sha256"]+'")',1),
 ('binding["runtime"]["content"]["sha256"]=="bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b" and binding["runtime"]["content"]["bytes"]==16091283','binding["runtime"]["content"]["sha256"]=="'+runtime["sha256"]+'" and binding["runtime"]["content"]["bytes"]=='+str(runtime["bytes"]),1),
 ('heptatorch.adam-lowprecision.actual-native-rankn12.v1','heptatorch.adam-lowprecision.actual-native-rankn-layout12.v1',1),
 ('PASS_ACTUAL_FIXED_TORCH_ALL12_ADAM_LOWP_LIFECYCLES_ONLY','PASS_ACTUAL_FIXED_TORCH_ALL12_ADAM_LOWP_RANKN_LAYOUT_LIFECYCLES_ONLY',1),
 ('plan["ranks"]==[0,4,5]','plan["ranks"]==[5,17,64]',1),
 (old_rank_line,new_rank_line,1),
 ('report["covered_ranks"]=[0,4,5];report["rank17_rank64_numerical_qualification"]=False','report["covered_ranks"]=[5,17,64];report["full_rank17_rank64_qualification"]=False',1),
 ('PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN12_ALL108_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES',2),
 ('FAIL_ACTUAL_NATIVE_ADAM_LOWP_RANKN12','FAIL_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12',1)]
 worker,worker_relation=relation(parent_worker,edits,"worker")
 outer,outer_relation=relation(parent_outer,[('"""One fixed lowprecision Adam12 native cohort including rank5 under the unchanged original pipe/subreaper supervisor."""','"""One fixed rank5/17/64 layout Adam12 native cohort under the unchanged original supervisor."""',1),("heptatorch.adam-lowprecision.native-rankn12-request.v1","heptatorch.adam-lowprecision.native-rankn-layout12-request.v1",1)],"outer")
 old_bodies,new_bodies=function_bodies(parent_worker),function_bodies(worker)
 unchanged=[name for name in old_bodies if name!="main"]
 need(set(old_bodies)==set(new_bodies)and all(old_bodies[n]==new_bodies[n]for n in unchanged),"all original numerical, lifecycle, comparison and transport function bodies unchanged")
 for name,b in [("CHECK_LAYOUT12_NATIVE.py",worker),("RUN_LAYOUT12_NATIVE_ONCE.py",outer),("PROC_EXIT_NATIVE_HELPERS.v2.py",helper),("PROC_EXIT_PIPE_SUPERVISOR.v3.py",supervisor)]:
  compile(b,str(a.output/name),"exec");put(a.output/name,b)
 relation_raw=enc(dict(schema="heptatorch_layout12_native_complete_control_relation_v1",worker=worker_relation,outer=outer_relation,unchanged_function_bodies=unchanged,all_original_budgets_unchanged=True,native_executed=False))
 put(a.output/"COMPLETE_CONTROL_RELATIONS.json",relation_raw)
 control_paths=[a.output/n for n in("CHECK_LAYOUT12_NATIVE.py","RUN_LAYOUT12_NATIVE_ONCE.py","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v3.py","COMPLETE_CONTROL_RELATIONS.json")]
 control_paths += [REFERENCE/"PLAN.json",ref_path,CLIENT/"CLIENT14_MANIFEST.json",a.binding,Path(__file__).resolve()]
 actual=a.output/"actual-native-layout12-v1"
 arguments=["--client",str(CLIENT/"client"),"--client-manifest",str(CLIENT/"CLIENT14_MANIFEST.json"),"--image",binding["image"]["path"],"--binding",str(a.binding),"--binding-sha256",pin(binding_raw)["sha256"],"--plan",str(REFERENCE/"PLAN.json"),"--reference",str(ref_path),"--output",str(actual/"result")]
 q=dict(schema="heptatorch.adam-lowprecision.native-rankn-layout12-request.v1",kind="candidate-native",limits=LIMITS,cohort=dict(cases=12,stages=108),worker=dict(path=str(a.output/"CHECK_LAYOUT12_NATIVE.py"),content=pin(worker)),arguments=arguments,control_inputs=[dict(path=str(p),content=pin(p.read_bytes()))for p in control_paths],worker_report_path=str(actual/"result/REPORT.json"),expected_worker_status="PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES",runtime=runtime,image=image,scope=dict(covered_ranks=[5,17,64],ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,reference_reexecution=False,old_qualification_inherited=False))
 put(a.output/"REQUEST.json",enc(q))
 report=dict(status="PASS_PREPARED_EXACT_LAYOUT12_NATIVE_CONTROLS",request=pin(enc(q)),runtime=runtime,image=image,reference=pin(ref_raw),plan=pin(plan_raw),unchanged_function_bodies=unchanged,control_count=len(control_paths),native_executed=False)
 put(a.output/"PREPARATION_REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
