"""Verify the frozen binary source and cold products; executes no native image or compiler."""
import argparse,hashlib,json,os,pathlib,stat,struct,sys,time,types
O=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1")
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
def sha(b):return hashlib.sha256(b).hexdigest()
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=pathlib.Path,required=True);p.add_argument("--report",type=pathlib.Path,required=True)
a=p.parse_args();R=a.root.resolve(strict=True);assert not a.report.exists();t=time.monotonic();bound={}
def read(p,pin=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before
 row={"bytes":len(b),"sha256":sha(b),"physical":before}
 if pin:assert row["sha256"]==pin,(str(p),row["sha256"],pin)
 if str(p) in bound:assert bound[str(p)]==row
 bound[str(p)]=row;return b
def J(p,pin=None):return json.loads(read(p,pin))
def mapped(p):return R/pathlib.Path(p).relative_to(O)
C=R/"candidate-v2";S=C/"tools/current_runtime/source";B=R/"basis-f65-inputs/basis";BS=B/"candidate/tools/current_runtime/source";N=R/"cold-candidate-v2-v1/native"
M=types.ModuleType("pinned_builder");M.__file__=str(C/"tools/current_runtime/build.py")
exec(compile(read(pathlib.Path(M.__file__),"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),M.__file__,"exec"),M.__dict__)
I=types.ModuleType("pinned_inspector")
exec(compile(read(C/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),"<inspector>","exec"),I.__dict__)
assert M.LIMITS==LIMITS and not sys.flags.optimize
m=J(S/"manifest.json","1ebf06667138b66d7bdb66af983f90e1e999b4e3f1deddcb66aeb33431e87b37")
oldm=J(BS/"manifest.json","3032efe198823102b4e2f30cbf0559b5dc8f0872a5f8d4612afff01fd69f14ef")
b=J(N/"build.json","4f580321f539d301ee2bddf2ae46a324f890d99a608afbb3065071a785ca50dc")
oldb=J(B/"native/build-original.json","eb75731e72946a024c9ce26681430086875f0500350eb41ca7a657780efd61d2")
q=J(R/"candidate-v1-request.json","ecd2d693f55c22f0172a2de029b9898001353f8cda9850b6ebc653308fd559ca");d=J(C/"source-materialization.json")
source,units,summary=M.check_sources(m,S,read)
old=read(BS/"runtime.hepta","f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903")
assert sha(source)=="108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e" and len(source)==11943621
assert len(units)==31 and summary["functions"]==summary["complete_core_bodies_matched"]==3757
changes=q["changes"];helpers=q["helpers"];assert len(changes)==4 and len(helpers)==5
oldp=M.parse_source(old);newp=M.parse_source(source);added=b"".join(x["body"].encode() for x in helpers)
assert source.endswith(added);inverse=source[:-len(added)]
for x in reversed(changes):
 before=x["before"].encode();after=x["after"].encode()
 assert sha(before)==x["before_sha256"] and sha(after)==x["after_sha256"]
 assert oldp["definitions"][x["name"]]==before and newp["definitions"][x["name"]]==after
 assert read(C/"delta/before"/(x["name"]+".hepta"))==before and read(C/"delta/after"/(x["name"]+".hepta"))==after
 assert inverse.count(after)==1;inverse=inverse.replace(after,before)
for x in helpers:
 body=x["body"].encode();assert sha(body)==x["sha256"] and newp["definitions"][x["name"]]==body
 assert read(C/"delta/added"/(x["name"]+".hepta"))==body
assert inverse==old
assert set(newp["definitions"])-set(oldp["definitions"])=={x["name"] for x in helpers}
changed=[n for n in oldp["definitions"] if newp["definitions"][n]!=oldp["definitions"][n]]
assert set(changed)=={x["name"] for x in changes}
for name in ["f64clonejoin_previous_backward","f64binaryad_retain"]:assert oldp["definitions"][name]==newp["definitions"][name]
assert b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["all_inputs_unchanged"] and not b["objects_reused"]
assert b["limits"]==LIMITS and len(b["inputs"])==37 and len(b["units"])==31 and len(b["processes"])==32
assert not b["runtime_qualified"] and not b["full_pytorch_rewrite_complete"]
for path,pin in b["inputs"].items():assert len(read(mapped(path),pin["sha256"]))==pin["bytes"]
assert all(b[k]==v for k,v in summary.items())

deltas={x["name"]:x for x in d["unit_deltas"]};assert set(deltas)=={"scan3920v1_02","scan3920v1_03","scan3920v1_18","scan3920v1_19"}
prior={x["name"]:x for x in oldm["units"]};oldobjects={x["name"]:x for x in oldb["units"]}
objects=[];views=[];rows=[];calls=0;definitions=0
assert read(N/"runtime.hepta")==source and read(N/"manifest.json")==read(S/"manifest.json")
for index,(e,raw,u) in enumerate(units):
 name=e["name"];oldraw=read(BS/prior[name]["path"],prior[name]["sha256"]);inv=raw
 if name in deltas:
  delta=deltas[name];prefix=delta["after_prefix"].encode();assert inv.startswith(prefix);inv=inv[len(prefix):]
  for x in reversed([x for x in helpers if x["unit"]==name]):
   body=x["body"].encode();assert inv.count(body)==1;inv=inv.replace(body,b"")
  for x in reversed(changes):inv=inv.replace(x["after"].encode(),x["before"].encode())
  inv=delta["before_prefix"].encode()+inv
  assert sha(oldraw)==delta["before_sha256"] and sha(raw)==delta["after_sha256"]
 assert inv==oldraw and read(N/(name+".hepta"))==raw
 receipt=b["units"][index];process=b["processes"][index];assert receipt["name"]==process["name"]==name
 obj=read(N/(name+".o"),receipt["object_sha256"]);assert len(obj)==receipt["object_bytes"]<=LIMITS["object_bytes"]
 assert receipt["source_sha256"]==sha(raw) and receipt["compiler_exit"]==receipt["compiler_stderr_bytes"]==0
 for key in ["functions","blocks","instructions"]:assert receipt[key]==u[key]
 assert process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
 assert process["input_sha256"]==sha(raw) and process["input_bytes"]==len(raw)
 assert process["stdout_sha256"]==sha(obj) and process["stdout_bytes"]==len(obj)
 assert read(N/(name+".stderr"))==b"" and process["stderr_bytes"]==0 and process["stderr_sha256"]==sha(b"")
 if name not in deltas:assert sha(obj)==oldobjects[name]["object_sha256"]==e["expected_object_sha256"]
 else:assert "expected_object_sha256" not in e
 views.append(I.inspect(raw,obj));objects.append(obj)
 count=sum(target.decode() not in u["definitions"] for body in u["definitions"].values() for target in M.CALL.findall(body))
 calls+=count;definitions+=len(u["definitions"])
 rows.append({"name":name,"source_sha256":sha(raw),"object_sha256":sha(obj),"source_bytes":len(raw),"object_bytes":len(obj),"functions":u["functions"],"signatures":len(u["signatures"]),"blocks":u["blocks"],"instructions":u["instructions"],"external_calls":count,"whole_unit_inverse":True,"unchanged_object":name not in deltas})
assert calls==32547<=32768
budget=I.longest(views);stack={k:v for k,v in budget.items() if k!="per_function_path_bytes"}
assert stack==b["stack"] and stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"] and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
link=b"HIACGS01"+struct.pack("<3Q",31,4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
assert read(N/"link.request.bin")==link and len(link)<=LIMITS["link_bytes"]
image=read(N/"heptatorch","07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003")
assert len(image)==13864960<=LIMITS["image_bytes"] and b["native_sha256"]==sha(image) and b["native_bytes"]==len(image)
process=b["processes"][-1]
assert process["name"]=="link" and process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
assert process["input_sha256"]==sha(link) and process["input_bytes"]==len(link) and process["stdout_sha256"]==sha(image) and process["stdout_bytes"]==len(image)
assert read(N/"link.stderr")==b"" and process["stderr_bytes"]==0 and process["stderr_sha256"]==sha(b"")
for name,key in [("stack-module-compiler","compiler_sha256"),("stack-linker-session","linker_sha256")]:assert read(N/"toolchain"/name,b[key])==read(B/"toolchain"/name,b[key])
cold=J(R/"cold-candidate-v2-v1/terminal.json")
assert cold["exit_code"]==0 and not cold["timed_out"] and cold["inputs_physically_unchanged"] and cold["stdout_EOF"] and cold["stderr_EOF"] and cold["stderr"]["bytes"]==0
before=J(R/"cold-candidate-v2-v1/inputs-before.json");after=J(R/"cold-candidate-v2-v1/inputs-after.json");assert before==after
for x in before:
 path=pathlib.Path(x["path"])
 if path.is_relative_to(O):path=mapped(path)
 else:
  assert path==pathlib.Path("/usr/bin/python3.14")
  if R!=O:path=R/"reference/interpreter/python3.14"
 assert len(read(path,x["sha256"]))==x["bytes"]
 if R==O:assert ph(path)==x["physical"]
assert sha(read(R/"reference/interpreter/python3.14"))=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"

results=[]
for name,passed,total,exit_code,kind in [("baseline-fe23-v1",21,32,1,"original32"),("baseline-f65-v1",21,32,1,"original32"),("candidate-07fa-v1",32,32,0,"original32"),("focused40-f65-v1",10,40,1,"focused40"),("focused40-07fa-v1",40,40,0,"focused40")]:
 folder=R/"runs"/name;terminal=J(folder/"terminal.json");r=J(folder/"actual/report.json")
 assert terminal["exit_code"]==exit_code and not terminal["timed_out"] and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr"]["bytes"]==0 and terminal["inputs_physically_unchanged"]
 assert J(folder/"inputs-before.json")==J(folder/"inputs-after.json") and r["all_inputs_physically_unchanged"]
 assert r["status"]==("PASS" if exit_code==0 else "FAIL")
 if kind=="original32":assert r["passed_cases"]==passed and r["cases"]==total and r["passed_controls"]==r["controls"]==12
 else:assert r["passed"]==passed and r["total"]==total
 assert read(folder/"stderr.txt")==b"";read(folder/"stdout.txt",terminal["stdout"]["sha256"])
 results.append({"name":name,"passed":passed,"total":total,"native_controls_passed":12 if kind=="original32" else 0,"exit_code":exit_code,"frames":r["frames"],"sessions":r["sessions"]})
r=J(R/"regression219-07fa-v1/report.json")
assert r["status"]=="PASS" and r["passed"]==r["total"]==219 and r["all_inputs_physically_unchanged"] and r["all_originals_physically_unchanged"]
for stage in r["stages"]:
 assert stage["exit_code"]==0 and stage["stdout_EOF"] and stage["stderr_EOF"] and stage["stderr"]["bytes"]==0 and not stage["timed_out"]
 assert stage["passed"]==stage["total"]==stage["expected_total"]
 receipt=J(R/"regression219-07fa-v1/actual"/stage["stage"]/"report.json",stage["report"]["sha256"])
 assert receipt["status"]=="PASS" and receipt["passed"]==receipt["total"]==stage["expected_total"]
results.append({"name":"regression219-07fa-v1","passed":219,"total":219,"stages":[{"name":x["stage"],"passed":x["passed"]} for x in r["stages"]]})
for path,pin in list(bound.items()):
 path=pathlib.Path(path);assert ph(path)==pin["physical"] and sha(path.read_bytes())==pin["sha256"]
report={"schema":"heptatorch.f64.binary.independent-source-products.v1","status":"PASS","root":str(R),"elapsed_seconds":time.monotonic()-t,"source_sha256":sha(source),"manifest_sha256":sha(read(S/"manifest.json")),"native_sha256":sha(image),"build_sha256":sha(read(N/"build.json")),"basis_source_sha256":sha(old),"whole_runtime_inverse":True,"all_31_unit_inverses":True,"unchanged_units_and_objects":27,"changed_functions":changed,"added_functions":[x["name"] for x in helpers],"projected_functions":summary["functions"],"actual_local_definitions":definitions,"global_exports":summary["global_exports"],"external_calls":calls,"external_calls_limit":32768,"stack":stack,"limits":LIMITS,"unit_details":rows,"complete_link_request_bytes":len(link),"cold_producer_inputs":37,"tool_processes":32,"actual_cold_builds":1,"recorded_tests":results,"checked_inputs":bound,"all_checked_inputs_physically_unchanged":True,"original_cold_physical_identity_rechecked":R==O,"restored_copies_are_new_physical_objects":R!=O,"native_executed_by_this_verifier":False,"compiler_executed_by_this_verifier":False,"strict_pair_qualified":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
with a.report.open("x") as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write("\n");out.flush();os.fsync(out.fileno())
print(json.dumps({k:v for k,v in report.items() if k not in ["checked_inputs","unit_details"]},sort_keys=True))
