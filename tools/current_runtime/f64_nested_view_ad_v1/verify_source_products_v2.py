"""Verify the frozen nested-view source and cold products; executes no native image or compiler."""
import argparse,hashlib,json,os,pathlib,stat,struct,sys,time,types
O=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-nested-view-v1")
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
C=R/"candidate-v2";S=C/"tools/current_runtime/source";B=R/"basis-a4-inputs-v1";BS=B/"candidate/tools/current_runtime/source";N=R/"cold-candidate-v2-v1/native"
M=types.ModuleType("pinned_builder");M.__file__=str(C/"tools/current_runtime/build.py")
exec(compile(read(pathlib.Path(M.__file__),"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),M.__file__,"exec"),M.__dict__)
I=types.ModuleType("pinned_inspector")
exec(compile(read(C/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),"<inspector>","exec"),I.__dict__)
assert M.LIMITS==LIMITS and not sys.flags.optimize
m=J(S/"manifest.json","f381e12e8f2b9a7654b2a6a544da49cdb48cc570e29cf2f46a9735e0c07cd86e")
oldm=J(BS/"manifest.json","14ec922d17d1c0591317868ca6dcce8681725c87c84d996493760e795b739b6d")
b=J(N/"build.json","c06d91402a474e1f6602616c67585c4396c87110a427141d877dd0c532afcf72")
oldb=J(B/"native/build-original.json","3cf3ba7d2d9538dc517d06fd7ea6cfde7b0bb10848b7dc61fb0fb4926f1e67e4")
q=J(R/"source-request-v2.json","495159419e06a46f364e799436a0095f99f34b3600f6e235da51d3961096b599");d=J(C/"source-materialization.json")
source,units,summary=M.check_sources(m,S,read)
old=read(BS/"runtime.hepta","5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018")
assert sha(source)=="6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7" and len(source)==11955363
assert len(units)==31 and summary["functions"]==summary["complete_core_bodies_matched"]==3758
changes=q["changes"];helpers=q["helpers"];assert len(changes)==3 and len(helpers)==1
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
for name in ["f64clonejoin_previous_backward","f64binaryad_retain","f64permview_source_v1","f64reshape_alias_v1","gradient_get_public","halfgraph2914_previous_unary","f64ad_compute","f64mmad2806_previous_f64ad_node_valid","f64mmad2806_previous_f64ad_vjp_word","typedclone2711_previous_tensor_row_release","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"]:assert oldp["definitions"][name]==newp["definitions"][name]
assert b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["all_inputs_unchanged"] and not b["objects_reused"]
assert b["limits"]==LIMITS and len(b["inputs"])==37 and len(b["units"])==31 and len(b["processes"])==32
assert not b["runtime_qualified"] and not b["full_pytorch_rewrite_complete"]
for path,pin in b["inputs"].items():assert len(read(mapped(path),pin["sha256"]))==pin["bytes"]
assert all(b[k]==v for k,v in summary.items())

deltas={x["name"]:x for x in d["unit_deltas"]};assert set(deltas)=={"scan3920v1_03","scan3920v1_16","scan3920v1_27"}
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
assert calls==32573<=32768
budget=I.longest(views);stack={k:v for k,v in budget.items() if k!="per_function_path_bytes"}
assert stack==b["stack"] and stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"] and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
link=b"HIACGS01"+struct.pack("<3Q",31,4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
assert read(N/"link.request.bin")==link and len(link)<=LIMITS["link_bytes"]
image=read(N/"heptatorch","daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0")
assert len(image)==13881344<=LIMITS["image_bytes"] and b["native_sha256"]==sha(image) and b["native_bytes"]==len(image)
process=b["processes"][-1]
assert process["name"]=="link" and process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
assert process["input_sha256"]==sha(link) and process["input_bytes"]==len(link) and process["stdout_sha256"]==sha(image) and process["stdout_bytes"]==len(image)
assert read(N/"link.stderr")==b"" and process["stderr_bytes"]==0 and process["stderr_sha256"]==sha(b"")
for name,key in [("stack-module-compiler","compiler_sha256"),("stack-linker-session","linker_sha256")]:assert read(N/"toolchain"/name,b[key])==read(B/"toolchain"/name,b[key])

assert definitions==3786 and summary["global_exports"]==3769
assert next(x for x in rows if x["name"]=="scan3920v1_03")["instructions"]==8177
expected=json.loads(json.dumps(oldm));expected["name"]="f64_bounded_nested_view_ad_v2"
expected["runtime"]={**expected["runtime"],**{k:newp[k] for k in ["functions","blocks","instructions"]},"sha256":sha(source)}
for e in expected["units"]:
 if e["name"] in deltas:
  e["sha256"]=deltas[e["name"]]["after_sha256"];e.pop("expected_object_sha256",None)
 else:e["expected_object_sha256"]=oldobjects[e["name"]]["object_sha256"]
assert expected==m
render=lambda x:(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
assert render(oldm)==read(BS/"manifest.json") and render(expected)==read(S/"manifest.json")
manifest_inverse=json.loads(json.dumps(m));manifest_inverse["name"]=oldm["name"];manifest_inverse["runtime"]=oldm["runtime"]
for entry,previous in zip(manifest_inverse["units"],oldm["units"]):
 assert (entry["name"],entry["path"])==(previous["name"],previous["path"])
 entry["sha256"]=previous["sha256"]
 if "expected_object_sha256"in previous:entry["expected_object_sha256"]=previous["expected_object_sha256"]
 else:entry.pop("expected_object_sha256",None)
assert render(manifest_inverse)==read(BS/"manifest.json")
whole_manifest_inverse=True

closure=J(R/"reference/declared-inputs-v1/closure.json")
assert closure["status"]=="PASS_COMPLETE_DECLARED_INPUT_BYTE_MODE_RECOVERY"and closure["declared_unique_paths"]==338
for entry in closure["rows"]:
 p=R/entry["recovery_member"];raw=read(p,entry["sha256"])
 assert len(raw)==entry["bytes"]and stat.S_IMODE(ph(p)[2])==entry["mode"]
 if R==O:
  original=pathlib.Path(entry["original_path"])
  assert ph(original)==entry["original_physical"]
  assert read(original)==raw
for receipt in closure["receipts"]:
 path=R/receipt["path"]
 assert len(read(path,receipt["sha256"]))==receipt["bytes"]
 after=R/receipt["path"].replace("-before.json","-after.json")
 assert read(after)==read(path)
before=J(R/"cold-candidate-v2-v1/inputs-before.json")
assert before==J(R/"cold-candidate-v2-v1/inputs-after.json")and len(before)==37
assert sha(read(R/"reference/interpreter/python3.14"))=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"

def sdk(value):
 if value.get("structuredContent")is not None:return value["structuredContent"]
 return json.loads(next(x["text"]for x in value["content"]if x["type"]=="text"))
fresh={}
for path in sorted(R.glob("durable-reobservations-v1-batch-*.json")):
 packet=J(path)
 for entry in packet["items"]:
  state=sdk(entry["status_sdk"]);streams=sdk(entry["streams_sdk"])
  assert state["job_id"]==streams["job_id"]==entry["id"]and entry["id"]not in fresh
  assert state["state"]==("succeeded"if entry["expected_exit"]==0 else"failed")
  assert state["exit_code"]==entry["expected_exit"]and state["output_complete"]and state["terminal_publication_confirmed"]and not state["timed_out"]
  for channel in ["stdout","stderr"]:
   stream=streams[channel];raw=bytes.fromhex(stream["bytes_hex"])
   assert stream["offset"]==0 and stream["eof"]and stream["next_offset"]==stream["size"]==len(raw)
   assert raw.decode()==stream["text"]
   assert state["log_bytes"][channel]["stored"]==state["log_bytes"][channel]["seen"]==len(raw)
   assert state["log_synced"][channel]and not state["log_truncated"][channel]and state["log_errors"][channel]is None
  fresh[entry["id"]]=dict(name=entry["name"],exit_code=state["exit_code"],stdout_bytes=streams["stdout"]["size"],stderr_bytes=streams["stderr"]["size"],streams=streams)
assert len(fresh)==29
for key in ["1a29563d9dd-d253-eb8","1a295683f9b-d253-ee1","1a295683b0c-d253-ee0","1a2956835f1-d253-edf","1a295682fee-d253-edc","1a29558c880-d253-e3b"]:
 assert fresh[key]["exit_code"]==0 and fresh[key]["stderr_bytes"]==0
for key in ["1a295566391-d253-e0e","1a2955667a6-d253-e10"]:
 assert fresh[key]["exit_code"]==1 and fresh[key]["stdout_bytes"]==0 and "SyntaxError"in fresh[key]["streams"]["stderr"]["text"]
assert fresh["1a29558c3b2-d253-e3a"]["exit_code"]==fresh["1a2955ee374-d253-e7b"]["exit_code"]==1
loss=J(R/"operator-capture-reconnect-observation-v1.json")
assert not loss["complete_original_raw_capture"]
assert read(R/"operator-capture-v1.part-00.bin")==read(R/"operator-capture-v1.part-01.bin")==b""
read(R/"job-observations-v1.json","94e274c899cdb87198abed65597c2f3b33c1c13af8e373b955c2aa2b7242af76")

results=[]
for folder,want in [("focused-old-a4-v2",0),("focused-new-v1",24),("focused-new-v2",24),("focused-torch-v2",24)]:
 result=J(R/folder/"report.json")
 assert result["cases"]==24 and result["passed"]==want and result["status"]==("PASS"if want==24 else"FAIL")
 assert result["all_inputs_physically_unchanged"]and result["fixture"]=={"bytes":103782,"sha256":"27deb3b65307cab35ce8855e6f019f856414dd0f8f6fd679176e728f3009f4f2"}
 read(R/folder/"cases-result.json")
 results.append(dict(name=folder,passed=want,total=24,frames=result["frames"],sessions=result["sessions"]))
for folder in ["selection-new-v1","selection-new-v2"]:
 result=J(R/folder/"report.json")
 assert result["status"]=="PASS"and result["passed_cases"]==result["cases"]==114 and result["passed_controls"]==result["controls"]==29 and result["all_inputs_physically_unchanged"]
 assert result["fixture"]=={"bytes":157940,"sha256":"cd99a6c049a92c186f924c221d72170c58e73dee6de252a4656b0bc55a68c536"}
 read(R/folder/"cases-result.json")
 results.append(dict(name=folder,passed=114,total=114,controls=29,sessions=result["sessions"],frames=result["frames"]))
oldreg=J(R/"regression226-new-v1/report.json")
assert oldreg["status"]=="FAIL"and oldreg["passed"]==225 and oldreg["total"]==226
oldfocus=J(R/"regression226-new-v1/actual/regressions168/focused20/report.json","1a0e268ee3fe0f3fe312852c06451fb8f13179de06cd5688b79aacf13d0c1286")
failures=[x for x in oldfocus["cases"]if x["status"]!="PASS"]
assert oldfocus["passed"]==19 and oldfocus["total"]==20 and len(failures)==1 and failures[0]["name"]=="unsupported-contiguous-view-parent"
assert "unsupported or invalid reshape was accepted"in failures[0]["error"]
r=J(R/"regression226-new-v2/report.json","cb1d196197890ff518062c73e7b8a3dfae3cc8feafa1e69888bbbf80bc12c5d9")
assert r["status"]=="PASS"and r["passed"]==r["total"]==r["expected_total"]==226
assert r["original_inputs_physically_unchanged"]and r["copied_inputs_physically_unchanged"]
for stage in r["stages"]:
 assert stage["controller_exit"]==0 and stage["passed"]==stage["total"]==stage["expected_total"]
 receipt=J(R/"regression226-new-v2/actual"/stage["name"]/"report.json",stage["report"]["sha256"])
 assert receipt["status"]=="PASS"and receipt["passed"]==receipt["total"]==stage["expected_total"]
 terminal=stage["terminal"];assert terminal["exit_code"]==0 and not terminal["timed_out"]and terminal["process_stopped"]and terminal["all_inputs_unchanged"]
 for channel in ["stdout","stderr"]:
  raw=read(R/"regression226-new-v2/processes"/stage["name"]/(channel+".bin"),terminal[channel]["sha256"]);assert len(raw)==terminal[channel]["bytes"]
 assert terminal["stderr"]["bytes"]==0
regspec=R/"regression226-new-v2/inputs"
original_spec=read(regspec/"regression-inputs-original.json")
rebound=read(regspec/"regression-root/frozen/regression-inputs.json")
bindings=J(regspec/"regression-path-inverse.json")["bindings"]
for row in reversed(bindings):
 assert rebound.count(row["after"].encode())==1
 rebound=rebound.replace(row["after"].encode(),row["before"].encode())
assert rebound==original_spec
focus=J(R/"regression226-new-v2/actual/regressions168/focused20/report.json","e29484a93b36eaee0da44bfa5b4e25094a77d700eb25716f430c6c645a17bbd9")
assert focus["passed"]==focus["total"]==20 and all(x["status"]=="PASS"for x in focus["cases"])
assert read(R/"regression226-new-v1/inputs/frozen/regressions/focused20/run.py")==read(R/"regression226-new-v2/inputs/frozen/regressions/focused20/run.py","c0db8b0977afa47f899922a4984cbe6d41f39a8bb92f90aa3146dceec08c7364")
results.append(dict(name="regression226-new-v1",passed=225,total=226,preserved_failure=failures[0]["name"]))
results.append(dict(name="regression226-new-v2",passed=226,total=226,focused20=20))
root=R/"root-regressions-new-v2";rr=J(root/"report.json")
assert rr["status"]=="PASS_FROZEN_FINITE_MATRIX"and rr["actual_new_native_sessions"]==76 and rr["original_inputs_physically_unchanged"]and rr["copied_inputs_physically_unchanged"]
for name,count in [("queries26",26),("focus6",6),("binary32-and-12",32)]:
 x=rr["matrices"][name];assert x["passed_cases"]==x["cases"]==count and not x["failures"]
 if name=="binary32-and-12":assert x["passed_controls"]==x["controls"]==12
for stage in rr["stages"]:
 term=stage["terminal"];assert stage["controller_exit"]==term["exit_code"]==0 and not term["timed_out"]and term["process_stopped"]and term["all_inputs_unchanged"]
 for channel in ["stdout","stderr"]:
  raw=read(root/"processes"/stage["name"]/(channel+".bin"),term[channel]["sha256"]);assert len(raw)==term[channel]["bytes"]
 assert term["stderr"]["bytes"]==0
for edit in J(root/"adaptations.json"):
 before=read(mapped(edit["before"]),edit["before_sha256"])
 after=read(mapped(edit["after"]),edit["after_sha256"])
 if edit["kind"]=="runner":
  inverse=after.decode()
  for item in reversed(edit["edits"]):
   assert item["new"]in [str(O/"cold-candidate-v2-v1/native/heptatorch"),sha(image),str(len(image)),sha(source)]
   assert inverse.count(item["new"])==item["count"]
   inverse=inverse.replace(item["new"],item["old"])
  assert inverse.encode()==before
 else:
  assert edit["kind"]=="profile"
  x=json.loads(before);y=json.loads(after)
  assert set(edit["changed_fields"])<=set(["image","source_sha256","path"])
  for name in edit["changed_fields"]:y[name]=x[name]
  assert render(y)==before
results.append(dict(name="root-regressions-new-v2",queries=26,focus=6,binary_cases=32,binary_controls=12,sessions=76,frames=1859))

comparison=J(R/"native-torch-comparison-v2/report.json","b78b90854ef3bf264ec6eba7997ec525b3371b49f21eb57ee621cf74e2ba5aea")
assert comparison["status"]=="PASS_EXACT_RECORDED_TENSOR_BYTES_AND_PORTABLE_METADATA"and not comparison["differences"]
assert comparison["cases"]==24 and comparison["comparisons"]==1644 and comparison["tensor_observations"]==202 and comparison["tensor_bytes"]==20008
for path,pin in comparison["inputs"].items():assert len(read(mapped(path),pin["sha256"]))==pin["bytes"]
census=J(R/"reference/declared-inputs-v1/final-session-census.json")
session_total=frame_total=0
for name,value in census.items():
 for item in value["rows"]:
  transport=J(R/item["path"])
  assert transport["exit_code"]==0 and transport["clean_eof"]and transport["process_stopped"]and not transport["cleanup_errors"]
  assert transport["binary_before"]==transport["binary_after"]=={"bytes":len(image),"sha256":sha(image)}
  assert transport["completed_frames"]==item["frames"]
 assert value["sessions"]==len(value["rows"])and value["frames"]==sum(x["frames"]for x in value["rows"])
 session_total+=value["sessions"];frame_total+=value["frames"]
assert session_total==469 and frame_total==12818
for path,pin in list(bound.items()):
 path=pathlib.Path(path);assert ph(path)==pin["physical"]and sha(path.read_bytes())==pin["sha256"]

report=dict(schema="heptatorch.f64.nested.independent-source-products.v1",status="PASS",root=str(R),elapsed_seconds=time.monotonic()-t,
 source_sha256=sha(source),manifest_sha256=sha(read(S/"manifest.json")),native_sha256=sha(image),build_sha256=sha(read(N/"build.json")),basis_source_sha256=sha(old),
 whole_runtime_inverse=True,all_31_unit_inverses=True,whole_manifest_inverse=whole_manifest_inverse,unchanged_units_and_objects=28,changed_functions=changed,added_functions=[x["name"]for x in helpers],
 projected_functions=summary["functions"],actual_local_definitions=definitions,global_exports=summary["global_exports"],external_calls=calls,external_calls_limit=32768,unit03_instructions=8177,
 stack=stack,limits=LIMITS,unit_details=rows,complete_link_request_bytes=len(link),cold_producer_inputs=37,tool_processes=32,actual_cold_builds_for_this_source=1,
 recorded_tests=results,final_native_sessions=session_total,final_native_frames=frame_total,Torch_comparisons=1644,Torch_tensor_observations=202,Torch_tensor_bytes=20008,
 checked_inputs=bound,all_checked_inputs_physically_unchanged=True,original_cold_physical_identity_rechecked=R==O,restored_copies_are_new_physical_objects=R!=O,
 complete_declared_input_recovery_paths=338,fresh_durable_task_observations=29,missing_pre_reset_raw_SDK_capture_explicitly_retained=True,
 native_executed_by_this_verifier=False,compiler_executed_by_this_verifier=False,strict_pair_qualified=False,source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False)
with a.report.open("x")as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write("\n");out.flush();os.fsync(out.fileno())
print(json.dumps({k:v for k,v in report.items()if k not in ["checked_inputs","unit_details"]},sort_keys=True))
