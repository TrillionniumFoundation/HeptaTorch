#!/usr/bin/env python3
"""Pure exact workflow/input relation check; never launches a formal stage."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
D=Path("/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1")
OLD=D/"formal-ci-v3";NEW=D/"formal-ci-v4"
OP="tools/current_runtime/frame_disp8_e157_formal_ci_v2";NP="tools/current_runtime/frame_disp8_e157_formal_ci_v3"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(root,n):return(root/n).read_bytes()
def dumpfn(b):return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
def assign(b,n):
 nodes=[x for x in ast.parse(b).body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id==n];need(len(nodes)==1,"unique constant "+n);return ast.literal_eval(nodes[0].value)
def save(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=NEW/name
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only evidence")
 need(p.read_bytes()==b,"complete evidence inverse");return pin(b)
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(10,10)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"10CPU15wall256MiB original pure preparation")
 signal.alarm(15);start=time.monotonic();cpu=time.process_time()
 oldm=read(OLD,"CHECKOUT_INPUTS.json");newm=read(NEW,"CHECKOUT_INPUTS.json");om=json.loads(oldm);nm=json.loads(newm)
 need(pin(oldm)=={"bytes":65463,"sha256":"3ac0330a90d7d20ee94247b392b98b2d31c131f79882b72ecc8d0e6aff6c5f49","git_blob_sha":"eab469a072527d15eac802c09dadfe303553e749"},"complete actual failed-run checkout")
 need(pin(newm)=={"bytes":65731,"sha256":"1609b9fd64161a9b7704a84fcb4c8b4727f89513ed75f60ced02b3fffdfdf0e7","git_blob_sha":"f34e2c037183fe3ddd6fd34272241f83193eabb8"},"complete prepared v3 checkout")
 oldrows={r["path"]:r for r in om["files"]};newrows={r["path"]:r for r in nm["files"]}
 existing={k:v for k,v in oldrows.items()if not k.startswith(OP+"/")}
 need(len(existing)==197 and all(newrows.get(k)==v for k,v in existing.items()),"all197 exact published dependency paths and complete pins unchanged")
 need(len(newrows)==218 and nm["existing_file_count"]==197 and nm["new_control_file_count"]==21,"full new218 population")
 own={k[len(NP)+1:]:v for k,v in newrows.items()if k.startswith(NP+"/")};need(len(own)==21,"exact new21 controls")
 for name,r in own.items():need(pin(read(NEW,name))=={k:r[k]for k in("bytes","sha256","git_blob_sha")},"whole new actual controller "+name)
 need(set(own)=={k[len(OP)+1:]for k in oldrows if k.startswith(OP+"/")}|{"HEADER_JOIN.py"},"one explicit new header dependency")
 commonold=read(OLD,"COMMON.py");commonnew=read(NEW,"COMMON.py")
 need(commonold.decode().replace(OP,NP)==commonnew.decode(),"whole common one namespace edit")
 for n in("LIMITS","SOURCE","IMAGE","COMPILER","COUNTS","PROFILE","INPUTS_PIN"):need(assign(commonold,n)==assign(commonnew,n),"full original constant "+n)
 function_changes={}
 for name in("COMMON.py","RESTORE_INPUTS.py","CHECK_SOURCE.py","PREPARE_STAGE.py","RUN_STAGE.py","LAUNCH_STAGE.py","CHECK_FINAL.py","CHECK_PREFLIGHT.py","EMIT_RESULT_LOG.py"):
  before=read(OLD,name);after=read(NEW,name);a,b=dumpfn(before),dumpfn(after);diff=sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))
  need(diff==(["machine","main","paired"]if name=="CHECK_FINAL.py"else[]),"all complete actual function changes declared "+name);function_changes[name]=diff
 header=read(NEW,"HEADER_JOIN.py");need(pin(header)=={"bytes":11855,"sha256":"1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a","git_blob_sha":"69d901a5acd11e43e84e2be423018687c55bbd8e"},"actual51-refusal tested helper")
 before=read(OLD,"WORKFLOW.yml");after=read(NEW,"WORKFLOW.yml");text=before.decode();edits=[]
 for a,b in((OP,NP),("heptatorch-disp8-e157-original17-65-paired-once-v2","heptatorch-disp8-e157-original17-65-paired-once-v3"),("heptatorch-disp8-e157-formal-v2-","heptatorch-disp8-e157-formal-v3-"),("disp8-e157-original17-65-machine64-paired-v2-complete-","disp8-e157-original17-65-machine64-paired-v3-complete-"),("paired once v2","paired once v3"),(str(len(oldm)),str(len(newm))),(pin(oldm)["sha256"],pin(newm)["sha256"])):
  count=text.count(a);need(count>0 and a!=b,"workflow declared edit");text=text.replace(a,b);edits.append({"before":a,"after":b,"count":count})
 need(text.encode()==after,"complete workflow only identity and whole-manifest binding changes")
 back=after.decode()
 for e in reversed(edits):need(back.count(e["after"])==e["count"],"whole workflow inverse count");back=back.replace(e["after"],e["before"])
 need(back.encode()==before,"entire original workflow inverse")
 workflow=json.loads(after);oldworkflow=json.loads(before)
 need(workflow["on"]=={"push":{"branches":["main"],"paths":[NP+"/TRIGGER.json"]}}and workflow["concurrency"]["cancel-in-progress"]is False,"one distinct trigger only")
 need(workflow["permissions"]==oldworkflow["permissions"]and workflow["jobs"]["complete"]["timeout-minutes"]==75,"unchanged permission/time envelope")
 need(len(workflow["jobs"]["complete"]["steps"])==len(oldworkflow["jobs"]["complete"]["steps"])==17,"same original full step count")
 need("github.run_attempt == 1"in workflow["jobs"]["complete"]["if"],"first attempt only")
 sparse=workflow["jobs"]["complete"]["steps"][1]["with"]["sparse-checkout"].splitlines()
 for row in nm["files"]:need(any(("/"+row["path"]).startswith(p)for p in sparse if p.endswith("/")),"all actual inputs covered by sparse checkout")
 relation={"schema":"heptatorch.disp8.formal-v2-v3.complete-workflow-binding-relation.v1","before":{**pin(before),"text":before.decode()},"after":{**pin(after),"text":after.decode()},"edits":edits,"whole_inverse_equal":True,"actual_original_run":53235896912,"actual_original_conclusion":"failure","new_run_started":False,"all_original_resources_and_permissions_unchanged":True,"old197_dependencies_unchanged":True,"new218_checkout":pin(newm),"whole_function_changes":function_changes,"new_exact_header_helper":pin(header),"original_stage_algorithms_changed":False}
 rh=save("COMPLETE_FORMAL_V2_V3_WORKFLOW_BINDING.json",relation)
 p=json.loads(read(NEW,"ACTUAL_COMPLETE_PREFLIGHT_REPORT.json"));need(p["status"]=="PASS_COMPLETE_FIXED_INPUT_CAPSULES_AND_CONTROL_PREFLIGHT"and p["checkout_files"]==218 and p["manifest"]==pin(newm),"actual complete preflight report same new manifest")
 need(len(p["all_original_capsules_complete"])==2 and len(p["synthetic_helper_controls"])==36 and len(p["all_new_controller_syntax"])==10,"all original preflight checks and new helper")
 report={"schema":"heptatorch.disp8.formal-v3.exact-prepared-control-admission.v1","status":"PASS_EXACT218_BINDINGS_FULL_SOURCE_AND_WORKFLOW_INVERSES","complete_workflow_relation":rh,"actual_preflight":pin(read(NEW,"ACTUAL_COMPLETE_PREFLIGHT_REPORT.json")),"existing_input_count":197,"new_control_count":21,"whole_function_changes":function_changes,"all_original_resources_and14caps_unchanged":True,"actual_local_tree_is_not_Git_checkout":True,"original_failure_preserved":True,"new_formal_execution_started":False,"SOURCE_Core_qualification":False,"default_promotion":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"bounded full inverse verification");ph=save("PREPARED_CONTROL_ACCEPTANCE.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":ph,"relation":rh},sort_keys=True))
if __name__=="__main__":main()
