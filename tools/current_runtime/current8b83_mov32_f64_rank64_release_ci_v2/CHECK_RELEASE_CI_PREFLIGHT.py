#!/usr/bin/env python3
"""Read full fixed controls and exercise the actual binding helpers; no compiler, linker or HIA model is run."""
import argparse,ast,copy,hashlib,json,os,resource,subprocess,sys,time,types
from pathlib import Path
DRIVER={"bytes":21831,"sha256":"b7dd0eb9a273ca8c3ad784c0122da1809cafd3b9900c75b0563928a2c4616c23"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--controls",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--workflow",type=Path)
 a=p.parse_args();start=time.monotonic();cpu=time.process_time();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python")
 root=a.controls.absolute();body=(root/"RELEASE_CI.py").read_bytes();need(pin(body)==DRIVER,"entire current driver")
 M=types.ModuleType("_mov32_bindings_under_test");M.__file__=str(root/"RELEASE_CI.py");exec(compile(body,M.__file__,"exec"),M.__dict__)
 C=M.C;inputs={};data={};syntax=[]
 for path in sorted(root.rglob("*")):
  if not path.is_file()or path.suffix not in(".py",".json"):continue
  b,row=C.read(path);n=path.relative_to(root).as_posix();inputs[n]=row;data[n]=b
  if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec",dont_inherit=True,optimize=0);syntax.append(n)
  else:C.parse(b)
 f=lambda n:data["frozen/"+n]
 relation=C.parse(f("CONTROL_SOURCE_RELATIONS.json"));expected={"ENTRY.py":"PREVIOUS_ENTRY.py","SUPERVISED65.py":"PREVIOUS_SUPERVISED65.py","MACHINE64.py":"PREVIOUS_MACHINE64.py","CI.template.py":"PREVIOUS_CI.template.py","ADMIT_CURRENT_CI.py":"PREVIOUS_ADMIT_CURRENT_CI.py"}
 need(set(relation)==set(expected),"all five full derivations")
 inverse=[]
 for name,parent_name in expected.items():
  r=relation[name];before=f(parent_name);after=f(name)
  need(pin(before)==r["before"]and pin(after)==r["after"]and before==r["before_utf8"].encode()and after==r["after_utf8"].encode(),"full original and final control "+name)
  v=before
  for e in r["edits"]:
   x=e["before"].encode();y=e["after"].encode();need(v.count(x)==e["count"],"exact original edit occurrence");v=v.replace(x,y)
  need(v==after,"whole forward control "+name)
  for e in reversed(r["edits"]):
   x=e["before"].encode();y=e["after"].encode();need(v.count(y)==e["count"],"exact inverse edit occurrence");v=v.replace(y,x)
  need(v==before,"whole inverse control "+name)
  inverse.append({"name":name,"before":pin(before),"after":pin(after),"full_exact_edits":len(r["edits"])})
 parent=f("REFERENCE_PREMOV32_PROFILE.json");candidate=f("MOV32_PROFILE.json");before=f("ORIGINAL_BUILD.py");after=f("MOV32_BUILD.py")
 positive=M.binding_relation(parent,candidate,before,after)
 tests=[]
 def refuse(label,raw=candidate,old=before,new=after):
  try:M.binding_relation(parent,raw,old,new)
  except(ValueError,KeyError,TypeError)as e:tests.append({"case":label,"rejected":True,"error_type":type(e).__name__,"error":str(e)});return
  raise ValueError("mutant accepted: "+label)
 original=C.parse(candidate)
 def mutate(label,path,value):
  q=copy.deepcopy(original);v=q
  for k in path[:-1]:v=v[k]
  v[path[-1]]=value;refuse(label,enc(q))
 mutate("compiler length type float",("toolchain","compiler","bytes"),716800.0)
 mutate("compiler length mismatch",("toolchain","compiler","bytes"),716801)
 mutate("compiler digest mismatch",("toolchain","compiler","sha256"),"0"*64)
 mutate("compiler extra metadata",("toolchain","compiler","unexpected"),False)
 mutate("builder length type float",("builder","bytes"),18797.0)
 mutate("builder path redirect",("builder","path"),"tools/current_runtime/other.py")
 mutate("builder digest mismatch",("builder","sha256"),"0"*64)
 mutate("unrelated linker digest",("toolchain","linker","sha256"),"0"*64)
 mutate("source population",("source_counts","functions"),4541)
 mutate("source population type",("source_counts","functions"),4540.0)
 mutate("image cap",("original14_limits","image_bytes"),16777217)
 mutate("stack reserve",("original14_limits","stack_reserve_bytes"),0)
 mutate("compiler count",("original_tool_calls","compiler"),63)
 mutate("per-tool budget",("original_tool_calls","per_call_timeout_seconds"),121)
 mutate("whole-stage budget",("original_supervised_gate","timeout_seconds"),601)
 mutate("whole memory budget",("original_supervised_gate","memory_max_bytes"),8589934592)
 mutate("runtime qualification",("runtime_qualified",),True)
 mutate("runtime bool vs integer",("runtime_qualified",),0)
 mutate("full rewrite qualification",("full_pytorch_rewrite_complete",),True)
 mutate("unexpected native qualification",("expected_native_sha256",),"0"*64)
 mutate("unexpected source-origin inheritance",("source_origin_index",),{})
 file_name=next(iter(original["files"]))
 mutate("one complete source pin",("files",file_name,"sha256"),"0"*64)
 mutate("new unapproved top-level field",("new_field",),0)
 refuse("builder extra byte",new=after+b"\n")
 refuse("builder old compiler",new=before)
 refuse("wrong entire predecessor",old=before+b"\n")
 # Execute the two real builder-relation blocks without either controller's main/native entry.
 source82=before.replace(b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n',b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n',1)
 need(pin(source82)=={"bytes":18797,"sha256":"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"},"fixed entire source82 builder")
 sup_tree=ast.parse(f("SUPERVISED65.py"));machine_tree=ast.parse(f("MACHINE64.py"))
 def segment(tree,begin,end):
  for node in ast.walk(tree):
   seq=getattr(node,"body",None)
   if not isinstance(seq,list):continue
   first=last=None
   for i,n in enumerate(seq):
    if isinstance(n,ast.Assign):
     names=[t.id for t in n.targets if isinstance(t,ast.Name)]
     if begin in names:first=i
     if end in names:last=i
   if first is not None and last is not None and last>=first:return seq[first:last+1]
  raise ValueError("exact real relation segment")
 sup=segment(sup_tree,"old_constant","builder_edits");mach=segment(machine_tree,"before_constant","builder_edits")
 def run_relation(which,original,derived):
  env={"pin":pin,"need":need}
  if which=="producer":env.update(original_builder_raw=original,builder_raw=derived);nodes=sup
  else:env.update(original_builder=original,derived_builder=derived);nodes=mach
  exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact-"+which+"-relation>","exec"),env)
  return env["builder_edits"]
 # Run the two exact production population predicates without starting either main entry.
 population_controls=[]
 machine_counts=[n for n in machine_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="EXPECTED_COUNTS"for t in n.targets)]
 need(len(machine_counts)==1,"one complete machine population binding")
 machine_population=ast.literal_eval(machine_counts[0].value)
 need(type(machine_population["external_calls"])is int and machine_population["external_calls"]==26770,"fixed actual8b83 imported-call population")
 expected_sup=ast.parse("assert imported_calls==26770").body[0]
 sup_population=[n for n in ast.walk(sup_tree)if isinstance(n,ast.Assert)and any(isinstance(q,ast.Name)and q.id=="imported_calls"for q in ast.walk(n))]
 need(len(sup_population)==1 and ast.dump(sup_population[0],include_attributes=False)==ast.dump(expected_sup,include_attributes=False),"one exact native producer population assertion")
 admission_tree=ast.parse(f("ADMIT_CURRENT_CI.py"))
 admission_population=[n for n in ast.walk(admission_tree)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and any(isinstance(q,ast.Subscript)and isinstance(q.value,ast.Name)and q.value.id=="machine"and isinstance(q.slice,ast.Constant)and q.slice.value=="imported_call_occurrences"for q in ast.walk(n))]
 expected_admission=ast.parse('need(proof==outer["machine"]["machine_proof_readback"]and machine["imported_call_occurrences"]==26770 and machine["stack"]["required_stack_bytes"]==470272 and machine["original_limits"]==CAPS,"whole original machine proof and current bounded stack")').body[0]
 need(len(admission_population)==1 and ast.dump(admission_population[0],include_attributes=False)==ast.dump(expected_admission,include_attributes=False),"one exact final-admission population predicate; adjacent proof/stack/cap joins retained")
 for which,node in(("native",sup_population[0]),("final",admission_population[0])):
  for value in(26770,26768,26769,26771,0,-1):
   env={"need":need,"imported_calls":value,"proof":{"original":"fixture"},"outer":{"machine":{"machine_proof_readback":{"original":"fixture"}}},"machine":{"imported_call_occurrences":value,"stack":{"required_stack_bytes":470272},"original_limits":C.CAPS},"CAPS":C.CAPS}
   rejected=False
   try:exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),"<exact-"+which+"-population>","exec"),env)
   except(AssertionError,ValueError):rejected=True
   need(rejected==(value!=26770),"exact production population rejection "+which+" "+str(value))
   population_controls.append({"entry":which,"value":value,"accepted":not rejected,"whole_original_AST_statement_executed":True})
 both={name:run_relation(name,source82,after)for name in("producer","reader")}
 need(both["producer"]==both["reader"]and [x["role"]for x in both["producer"]]==["linker","compiler"],"independent complete double relation agrees")
 relation_controls=[]
 for name in("producer","reader"):
  for label,old,new in(("linker only",source82,before),("compiler only",source82,after.replace(b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n',b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n',1)),("foreign body",source82,after+b"\n")):
   try:run_relation(name,old,new)
   except(AssertionError,ValueError)as e:relation_controls.append({"entry":name,"case":label,"rejected":True,"error_type":type(e).__name__})
   else:raise ValueError("real relation mutant accepted: "+name+" "+label)
 mapped={M.PREFIX+"/"+n:b for n,b in data.items()}
 a2=types.SimpleNamespace();portable=M.formal_contents(a2,Path("/tmp/exact-mov32-test/preparation/package"),Path("/tmp/exact-mov32-test/preparation/formal"),mapped)
 need(set(portable)=={"ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py","ADMIT_CURRENT_CI.py"},"all actual portable controls")
 for name,b in portable.items():ast.parse(b);compile(b,name,"exec",dont_inherit=True,optimize=0)
 # Replay the entire new driver relation, including the installed-package copy and new final reader.
 dr=C.parse(data["COMPLETE_DRIVER_DERIVATION.json"]);need(dr["before_utf8"].encode()==f("PREVIOUS_MOV32_CI.py")and dr["after_utf8"].encode()==body and pin(body)==dr["after"]and pin(f("PREVIOUS_MOV32_CI.py"))==dr["before"],"whole original/new driver")
 v=dr["before_utf8"]
 for e in dr["edits"]:
  need(v.count(e["before"])==e["count"],"driver exact forward count");v=v.replace(e["before"],e["after"])
 need(v.encode()==body,"entire actual driver forward")
 for e in reversed(dr["edits"]):
  need(v.count(e["after"])==e["count"],"driver exact reverse count");v=v.replace(e["after"],e["before"])
 need(v==dr["before_utf8"],"entire actual driver reverse")
 root_relation=C.parse(f("REFERENCE_PROFILE_BUILDER_RELATION.json"))
 need(root_relation["before_profile_complete_utf8"].encode()==parent and root_relation["after_profile_complete_utf8"].encode()==candidate and root_relation["before_builder_complete_utf8"].encode()==before and root_relation["after_builder_complete_utf8"].encode()==after,"complete explicit unexecuted reference and actual8b83 compiler-binding bodies")
 small=b"complete byte-image equality fixture\\0";expected_pin=pin(small)
 image_positive=M.whole_installed_image(small,small,expected_pin);image_controls=[]
 cases=[("fresh bytes",small+b"x",small,expected_pin),("installed bytes",small,small+b"x",expected_pin),("expected length",small,small,{**expected_pin,"bytes":len(small)+1}),("expected length type",small,small,{**expected_pin,"bytes":float(len(small))}),("expected hash",small,small,{**expected_pin,"sha256":"0"*64}),("extra expected field",small,small,{**expected_pin,"extra":False}),("mutable fresh",bytearray(small),small,expected_pin),("mutable installed",small,bytearray(small),expected_pin),("missing expected field",small,small,{"bytes":len(small)})]
 for name,left,right,wanted in cases:
  try:M.whole_installed_image(left,right,wanted)
  except(ValueError,KeyError,TypeError)as e:image_controls.append({"case":name,"rejected":True,"error_type":type(e).__name__})
  else:raise ValueError("actual image-equality mutant accepted: "+name)
 workflow_checks=None
 if a.workflow:
  raw,row=C.read(a.workflow);w=C.parse(raw);need(w["on"]=={"push":{"branches":["main"],"paths":[M.PREFIX+"/TRIGGER.v2.json"]}},"single trigger-only push")
  need(w["concurrency"]["cancel-in-progress"]is False and "schedule"not in w["on"],"no cancellation or periodic execution")
  job=w["jobs"]["cold-build"];need("github.run_attempt == 1"in job["if"],"only first attempt")
  shells=[]
  for step in job["steps"]:
   if "run"in step:
    r=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
    need(r.returncode==0 and not r.stdout and not r.stderr,"whole workflow bash syntax")
    shells.append({"step":step["name"],"bytes":len(step["run"].encode()),"exit_code":r.returncode})
  stages={step.get("id"):step for step in job["steps"]if step.get("id")in("source","toolchain","native","machine")}
  need(set(stages)=={"source","toolchain","native","machine"},"all four original stages")
  for name,step in stages.items():
   command=step["run"]
   for literal in("sudo systemd-run","--wait --pipe --collect","--property=MemoryMax=4294967296","--property=RuntimeMaxSec=600s","--property=KillMode=control-group","--property=LimitCPU=infinity","--property=Nice="+("0"if name in("source","native")else"19")):need(literal in command,"exact original service property "+name+literal)
   need("RELEASE_CI.py" in command and " "+name+" "in command.replace("\\\n"," ")and "heptatorch-current110-"+name in command,"fixed real stage invocation")
  finals=[step for step in job["steps"]if step.get("id")=="final"];need(len(finals)==1 and "RELEASE_CI.py" in finals[0]["run"]and " final "in finals[0]["run"]and "--cpu 90 --wall 120 --as-bytes 2147483648"in finals[0]["run"],"actual final full-image gate and original readback budget")
  workflow_checks={"workflow":row,"shells":shells,"first_attempt_only":True,"only_explicit_trigger_file":True,"all_four_original_stage_service_caps_retained":True,"whole_fresh_image_gate_scheduled":True}
 for row in inputs.values():C.same(row)
 result={"schema":"heptatorch.mov32.ci-independent-preflight.v1","status":"PASS_COMPLETE_CONTROL_INVERSES_AND_BINDING_REJECTIONS","input_files":inputs,"AST_compiled":syntax,"complete_five_control_inverses":inverse,"complete_driver_relation":pin(data["COMPLETE_DRIVER_DERIVATION.json"]),"whole_image_positive":image_positive,"whole_image_rejection_controls":image_controls,"actual_profile_binding_positive":positive,"updated_profile_metadata_negative_controls":tests,"two_real_builder_relation_blocks":both,"exact_native_and_final_population_controls":population_controls,"real_relation_negative_controls":relation_controls,"portable_paths":{n:pin(b)for n,b in portable.items()},"workflow":workflow_checks,"elapsed_seconds":time.monotonic()-start,"process_cpu_seconds":time.process_time()-cpu,"observed_RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"observed_RLIMIT_AS":list(resource.getrlimit(resource.RLIMIT_AS)),"observed_nice":os.getpriority(os.PRIO_PROCESS,0),"native_executed":False,"HIA_model_executed":False,"actual_systemd_service_started":False,"aggregate_cgroup_qualification":False,"full_SOURCE_admission":None,"runtime_qualified":False}
 b=enc(result);(out/"REPORT.json").write_bytes(b);print(json.dumps({"status":result["status"],"report":pin(b),"metadata_refusals":len(tests),"relation_refusals":len(relation_controls),"elapsed_seconds":result["elapsed_seconds"]},sort_keys=True))
if __name__=="__main__":main()
