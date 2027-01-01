#!/usr/bin/env python3
"""Read full fixed controls and exercise the actual binding helpers; no compiler, linker or HIA model is run."""
import argparse,ast,copy,hashlib,json,os,resource,subprocess,sys,time,types
from pathlib import Path
DRIVER={"bytes":15859,"sha256":"173717e02bc1da223c9e6a7046c3ed789f3c5234d0370e7ab398e10d88019e69"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--controls",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--workflow",type=Path)
 a=p.parse_args();start=time.monotonic();cpu=time.process_time();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python")
 root=a.controls.absolute();body=(root/"MOV32_CI.py").read_bytes();need(pin(body)==DRIVER,"entire current driver")
 M=types.ModuleType("_mov32_bindings_under_test");M.__file__=str(root/"MOV32_CI.py");exec(compile(body,M.__file__,"exec"),M.__dict__)
 C=M.C;inputs={};data={};syntax=[]
 for path in sorted(root.rglob("*")):
  if not path.is_file()or path.suffix not in(".py",".json"):continue
  b,row=C.read(path);n=path.relative_to(root).as_posix();inputs[n]=row;data[n]=b
  if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec",dont_inherit=True,optimize=0);syntax.append(n)
  else:C.parse(b)
 f=lambda n:data["frozen/"+n]
 relation=C.parse(f("CONTROL_SOURCE_RELATIONS.json"));expected={"ENTRY.py":"ORIGINAL_ENTRY.py","SUPERVISED65.py":"ORIGINAL_SUPERVISED65.py","MACHINE64.py":"ORIGINAL_MACHINE64.py","CI.template.py":"ORIGINAL_CI.py"}
 need(set(relation)==set(expected),"all four full derivations")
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
 parent=f("ORIGINAL_PROFILE.json");candidate=f("MOV32_PROFILE.json");before=f("ORIGINAL_BUILD.py");after=f("MOV32_BUILD.py")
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
 need(set(portable)=={"ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"},"all actual portable controls")
 for name,b in portable.items():ast.parse(b);compile(b,name,"exec",dont_inherit=True,optimize=0)
 workflow_checks=None
 if a.workflow:
  raw,row=C.read(a.workflow);w=C.parse(raw);need(w["on"]=={"push":{"branches":["main"],"paths":[M.PREFIX+"/TRIGGER.v1.json"]}},"single trigger-only push")
  need(w["concurrency"]["cancel-in-progress"]is False and "schedule"not in w["on"],"no cancellation or periodic execution")
  job=w["jobs"]["cold-build"];need("github.run_attempt == 1"in job["if"],"only first attempt")
  shells=[]
  for step in job["steps"]:
   if "run"in step:
    r=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
    need(r.returncode==0 and not r.stdout and not r.stderr,"whole workflow bash syntax")
    shells.append({"step":step["name"],"bytes":len(step["run"].encode()),"exit_code":r.returncode})
  workflow_checks={"workflow":row,"shells":shells,"first_attempt_only":True,"only_explicit_trigger_file":True}
 for row in inputs.values():C.same(row)
 result={"schema":"heptatorch.mov32.ci-independent-preflight.v1","status":"PASS_COMPLETE_CONTROL_INVERSES_AND_BINDING_REJECTIONS","input_files":inputs,"AST_compiled":syntax,"complete_four_control_inverses":inverse,"actual_profile_binding_positive":positive,"updated_profile_metadata_negative_controls":tests,"two_real_builder_relation_blocks":both,"real_relation_negative_controls":relation_controls,"portable_paths":{n:pin(b)for n,b in portable.items()},"workflow":workflow_checks,"elapsed_seconds":time.monotonic()-start,"process_cpu_seconds":time.process_time()-cpu,"observed_RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"observed_RLIMIT_AS":list(resource.getrlimit(resource.RLIMIT_AS)),"observed_nice":os.getpriority(os.PRIO_PROCESS,0),"native_executed":False,"HIA_model_executed":False,"actual_systemd_service_started":False,"aggregate_cgroup_qualification":False,"full_SOURCE_admission":None,"runtime_qualified":False}
 b=enc(result);(out/"REPORT.json").write_bytes(b);print(json.dumps({"status":result["status"],"report":pin(b),"metadata_refusals":len(tests),"relation_refusals":len(relation_controls),"elapsed_seconds":result["elapsed_seconds"]},sort_keys=True))
if __name__=="__main__":main()
