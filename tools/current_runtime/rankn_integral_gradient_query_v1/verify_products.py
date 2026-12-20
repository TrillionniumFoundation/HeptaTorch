"""Independently verify the integral getter, cold products and recorded tensor observations.
No compiler, native image or Torch process is started by this reader.
"""
import argparse,hashlib,json,os,stat,struct,sys,time,types
from pathlib import Path
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
SOURCE="4bb0f09a806906949c0283e813a1f4b6528819fd367429c5614a365fe276669d"
IMAGE="95b376ddb8c290af71c10d347d3368e943611d922c26044bda98bbc333fe3d9b"
OLD="108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e"
H=Path("/var/tmp/HeptaTorch-rankn-integral-gradient-root-v2")
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--binary-root",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
R=a.root.resolve();B=a.binary_root.resolve();F=R/"hia-inline-candidate-and-cold-v2";C=F/"candidate";S=C/"tools/current_runtime/source";N=F/"cold-first-v1/native";bound={};at=time.monotonic();assert not a.report.exists()and not sys.flags.optimize
def read(p,digest=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before
 row=dict(bytes=len(b),sha256=sha(b),physical=before)
 if digest:assert row["sha256"]==digest,(str(p),row["sha256"],digest)
 if str(p)in bound:assert bound[str(p)]==row
 bound[str(p)]=row;return b
def J(p,digest=None):return json.loads(read(p,digest))
def module(name,path,digest=None):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path,digest),str(path),"exec"),m.__dict__);return m
M=module("integral_pinned_builder",C/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
I=module("integral_pinned_stack_inspector",C/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
assert M.LIMITS==LIMITS
m=J(S/"manifest.json","e596839ad1d7315956773a63bbca67c3a54c0a535622102eb31b304407f4b37d")
b=J(N/"build.json","cca5155333c73093a770bf6eaf2db29eb41106355d6ad6bd554bf4dd0c93a0f8")
d=J(C/"source-materialization.json","b1f4ddc525721b07af5fcb63c0539b43572ee986ff4d70b64b45cb3600b65384")
q=J(F/"request.json","978c518fce777638c4405bddf4317b62b7257d05e8248c7455aa888242eb9d88")
source,units,summary=M.check_sources(m,S,read)
assert sha(source)==SOURCE and len(source)==11945530 and len(units)==31 and summary["functions"]==summary["complete_core_bodies_matched"]==3757
assert q["basis_source_sha256"]==OLD and len(q["changes"])==1 and q["helpers"]==[]
x=q["changes"][0];assert x["name"]=="gradient_get_public";before=x["before"].encode();after=x["after"].encode()
assert sha(before)==x["before_sha256"]=="128a0219a48696c22b720e02589d7948852879989836ca93e1908221118f3872"
assert sha(after)==x["after_sha256"]=="df29f877dd6fe80c73337ddb538abc5ae8a9973c7bcac16f4241b8d60b01a6ed"
assert source.count(after)==1;old=source.replace(after,before);assert sha(old)==OLD and len(old)==11943621
op=M.parse_source(old);np=M.parse_source(source);assert set(op["definitions"])==set(np["definitions"])
assert [n for n in op["definitions"]if op["definitions"][n]!=np["definitions"][n]]==["gradient_get_public"]
assert op["definitions"]["gradient_get_public"]==before and np["definitions"]["gradient_get_public"]==after
assert read(C/"delta/before/gradient_get_public.hepta")==before and read(C/"delta/after/gradient_get_public.hepta")==after
assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["all_inputs_unchanged"]and not b["objects_reused"]
assert not b["runtime_qualified"]and not b["full_pytorch_rewrite_complete"]and b["limits"]==LIMITS
assert len(b["inputs"])==37 and len(b["processes"])==32 and len(b["units"])==31
for path,pin in b["inputs"].items():
 target=F/Path(path).relative_to(H);assert len(read(target,pin["sha256"]))==pin["bytes"]
assert all(b[k]==v for k,v in summary.items())
deltas={x["name"]:x for x in d["unit_deltas"]};assert set(deltas)=={"scan3920v1_24"}
objects=[];views=[];unit_details=[];calls=0
assert read(N/"runtime.hepta")==source and read(N/"manifest.json")==read(S/"manifest.json")
for index,(entry,raw,u)in enumerate(units):
 name=entry["name"];inv=raw
 oldpin=next(v for p,v in d["inputs"].items()if p.endswith("/source/"+entry["path"]))
 if name in deltas:
  delta=deltas[name];prefix=delta["after_prefix"].encode();assert inv.startswith(prefix);inv=inv[len(prefix):]
  assert inv.count(after)==1;inv=delta["before_prefix"].encode()+inv.replace(after,before)
  assert sha(inv)==delta["before_sha256"]and sha(raw)==delta["after_sha256"]and delta["added_functions"]==[]
 assert len(inv)==oldpin["bytes"]and sha(inv)==oldpin["sha256"],name
 assert read(N/(name+".hepta"))==raw
 receipt=b["units"][index];process=b["processes"][index];assert receipt["name"]==process["name"]==name
 obj=read(N/(name+".o"),receipt["object_sha256"]);assert len(obj)==receipt["object_bytes"]<=LIMITS["object_bytes"]
 assert receipt["source_sha256"]==sha(raw)and receipt["compiler_exit"]==receipt["compiler_stderr_bytes"]==0
 for k in ["functions","blocks","instructions"]:assert receipt[k]==u[k]
 assert process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]
 assert process["input_bytes"]==len(raw)and process["input_sha256"]==sha(raw)and process["stdout_bytes"]==len(obj)and process["stdout_sha256"]==sha(obj)
 assert read(N/(name+".stderr"))==b""and process["stderr_bytes"]==0 and process["stderr_sha256"]==sha(b"")
 if name not in deltas:assert sha(obj)==entry["expected_object_sha256"]
 else:assert "expected_object_sha256"not in entry
 count=sum(t.decode()not in u["definitions"]for body in u["definitions"].values()for t in M.CALL.findall(body));calls+=count
 objects.append(obj);views.append(I.inspect(raw,obj))
 unit_details.append(dict(name=name,whole_unit_inverse=True,source_sha256=sha(raw),object_sha256=sha(obj),instructions=u["instructions"],blocks=u["blocks"],functions=u["functions"],signatures=len(u["signatures"]),external_calls=count))
assert calls==32554<=32768
budget=I.longest(views);stack={k:v for k,v in budget.items()if k!="per_function_path_bytes"}
assert stack==b["stack"]and stack["maximum_path_bytes"]==361760 and stack["required_stack_bytes"]==365856
assert stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
link=b"HIACGS01"+struct.pack("<3Q",31,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
assert read(N/"link.request.bin")==link and len(link)<=LIMITS["link_bytes"]
image=read(N/"heptatorch",IMAGE);assert len(image)==13864960<=LIMITS["image_bytes"]and b["native_bytes"]==len(image)and b["native_sha256"]==IMAGE
process=b["processes"][-1];assert process["name"]=="link"and process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]
assert process["input_bytes"]==len(link)and process["input_sha256"]==sha(link)and process["stdout_bytes"]==len(image)and process["stdout_sha256"]==IMAGE
assert read(N/"link.stderr")==b""and process["stderr_bytes"]==0
for name,digest in [("stack-module-compiler","b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),("stack-linker-session","63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")]:
 assert read(F/"cold-first-v1/toolchain"/name,digest)==read(N/"toolchain"/name,digest)
cold=J(F/"cold-first-v1/terminal.json");assert cold["exit_code"]==0 and not cold["timed_out"]and cold["stdout_EOF"]and cold["stderr_EOF"]and cold["all_inputs_physically_unchanged"]and J(F/"cold-first-v1/request.json")["inputs"]==cold["inputs_after"]
for k in ("stdout","stderr"):
 raw=read(F/"cold-first-v1"/(k+".bin"));assert len(raw)==cold[k]["bytes"]and sha(raw)==cold[k]["sha256"]
assert cold["stderr"]["bytes"]==0
failure=J(R/"hia-prepare-signature-failure-v1/terminal.json");assert failure["exit_code"]!=0
S3=R/"selection-native-gradient-v3";API=module("integral_recorded_native_api",S3/"bindings/python/heptatorch/_native.py")
def streams(folder):
 reports=[]
 for path in sorted(folder.rglob("transport.json")):
  t=J(path);base=path.parent;assert t["clean_eof"]and t["exit_code"]==0 and t["process_stopped"]and not t["automatic_request_retry"]and t["cleanup_errors"]==[]
  assert t["binary_before"]==t["binary_after"]
  parts={}
  for name in ("frames.jsonl","requests.frames.bin","responses.frames.bin"):
   raw=read(base/name);assert len(raw)==t[name]["bytes"]and sha(raw)==t[name]["sha256"];parts[name]=raw
  assert read(base/"stderr.bin")==read(base/"stdout-after-responses.bin")==b""
  frames=[json.loads(x)for x in parts["frames.jsonl"].splitlines()];assert len(frames)==t["completed_frames"]==t["attempted_frames"]
  offq=offr=0
  for i,e in enumerate(frames):
   assert e["frame"]==i+1;nq=e["request"]["bytes"];nr=e["response"]["bytes"];req=parts["requests.frames.bin"][offq:offq+nq];res=parts["responses.frames.bin"][offr:offr+nr];offq+=nq;offr+=nr
   assert len(req)==nq and len(res)==nr and sha(req)==e["request"]["sha256"]and sha(res)==e["response"]["sha256"]
   assert req[:8]==b"HTOWNR01"and struct.unpack_from("<Q",req,8)[0]+16==len(req)
   assert res[:8]==b"HTOWNS01"and struct.unpack_from("<Q",res,8)[0]+16==len(res)
   try: API._parse_response(res[16:]);assert e["status"]==0
   except API.NativeError as err:assert err.status==e["status"]
  assert offq==len(parts["requests.frames.bin"])and offr==len(parts["responses.frames.bin"])
  reports.append(dict(path=str(base),frames=len(frames),native_sha256=t["binary_before"]["sha256"]))
 return reports
def check_report(folder,passed,total,controls=None,expected_status=None):
 r=J(folder/"report.json");assert r["passed_cases"]==passed and r["cases"]==total and r["all_inputs_physically_unchanged"]
 assert J(folder/"inputs-before.json")==J(folder/"inputs-after.json")
 assert r["status"]==(expected_status or ("PASS"if passed==total else"FAIL"))
 if controls is not None:assert r["controls"]==r["passed_controls"]==controls
 for term in r["terminals"]:assert term["clean_eof"]and term["exit_code"]==0
 transport=streams(folder);assert len(transport)==r["sessions"]and sum(x["frames"]for x in transport)==r["frames"]
 return r,transport
runs=[];transports=[]
for root,passed in [("selection-baseline-v1",102),("selection-integral-routing-v2",102),("selection-native-gradient-v3",108)]:
 folder=R/root/"native-v1";r,trs=check_report(folder,passed,114,29);transports+=trs
 term=J(R/root/"native-terminal.json");assert term["exit_code"]==1 and not term["timed_out"]and term["stdout_EOF"]and term["stderr_EOF"]and term["stderr"]["bytes"]==0
 for k in("stdout","stderr"):assert sha(read(R/root/("native-"+k+".txt")))==term[k]["sha256"]
 runs.append(dict(name=root,passed=passed,total=114,controls=29,frames=r["frames"],sessions=r["sessions"]))
ref=R/"selection-baseline-v1/torch-v1";tr=J(ref/"report.json");assert tr["passed_cases"]==114 and tr["passed_controls"]==29 and tr["torch_version"]=="2.15.0+cpu"and tr["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
cases=J(S3/"native-v1/cases-result.json");reference=J(ref/"cases-result.json");assert len(cases)==len(reference)==114
def geometry(x):
 if x is None:return None
 if isinstance(x,list):return[geometry(y)for y in x]
 return{k:x[k]for k in("dtype","shape","strides","storage_offset","requires_grad","is_leaf","words")if k in x}
failures=[]
for actual,wanted in zip(cases,reference,strict=True):
 assert actual["id"]==wanted["id"]and wanted["status"]=="PASS"
 if actual["status"]!="PASS":failures.append(actual["id"]);continue
 for key in("base_before","input_before","outputs","base_gradient","retained_gradients"):
  if key in actual or key in wanted:assert geometry(actual.get(key))==geometry(wanted.get(key)),(actual["id"],key)
 assert actual["all_outputs_alias_base"]and actual["base_and_outputs_unchanged"]and actual["audit"]
assert set(failures)=={"float64_select_transpose","float64_select_offset","float64_select_overlap","float64_narrow_transpose","float64_narrow_offset","float64_unbind_transpose"}
for x,y in zip(J(S3/"native-v1/controls-result.json"),J(ref/"controls-result.json"),strict=True):
 assert x["id"]==y["id"]and x["status"]==y["status"]=="PASS"and x.get("exception")==y.get("exception")
for name in("selection-integral-routing-v2","selection-native-gradient-v3"):
 r,trs=check_report(R/name/"rankn-focused-v2",6,6,expected_status="PASS_NATIVE_RANKN_INTEGRAL_ALIAS_CHUNK_AND_CLEANUP");transports+=trs;runs.append(dict(name=name+"/rankn-focused-v2",passed=6,total=6,frames=r["frames"]))
for backend in("native","torch"):
 folder=S3/("empty-gradient-"+backend+"-v1");r=J(folder/"report.json");assert r["passed_cases"]==r["cases"]==26 and r["status"]=="PASS_INTEGRAL_EMPTY_GRADIENT_QUERIES"and r["all_inputs_physically_unchanged"]
 assert J(folder/"inputs-before.json")==J(folder/"inputs-after.json")
 if backend=="native":
  trs=streams(folder);assert len(trs)==26 and sum(x["frames"]for x in trs)==500;transports+=trs
 rows=J(folder/"results.json");assert len(rows)==26 and all(x["status"]=="PASS"and x["repeated_empty_reads"]==3 and x["all_values_geometry_ownership_unchanged"]for x in rows)
 runs.append(dict(name="empty-gradient-"+backend,passed=26,total=26,frames=r["frames"]))
for n,t in zip(J(S3/"empty-gradient-native-v1/results.json"),J(S3/"empty-gradient-torch-v1/results.json"),strict=True):
 assert n["id"]==t["id"];x=n["observation"];y=dict(t["observation"]);y["dtype"]=y["dtype"].removeprefix("torch.")
 assert all(x[k]==y[k]for k in("dtype","shape","strides","offset","requires","is_leaf","words"))
br,trs=check_report(B/"actual-v1",32,32,12);transports+=trs;assert br["image"]["sha256"]==IMAGE and br["frames"]==1240 and br["sessions"]==44
bt=J(B/"terminal.json");assert bt["exit_code"]==0 and not bt["timed_out"]and bt["stdout_EOF"]and bt["stderr_EOF"]and bt["stderr"]["bytes"]==0
runs.append(dict(name="binary-regression",passed=32,total=32,controls=12,frames=1240))
for root in("selection-baseline-v1","selection-integral-routing-v2","selection-native-gradient-v3"):
 assert sha(read(R/root/"cases-v1.json"))=="cd99a6c049a92c186f924c221d72170c58e73dee6de252a4656b0bc55a68c536"
assert sha(read(B/"cases.json"))=="70bc7258add51cb0cc63c256d396d665b00e663f8a6f6ceee56ee7494136da29"
for path,row in bound.items():assert ph(Path(path))==row["physical"]and sha(Path(path).read_bytes())==row["sha256"]
ledger=a.report.with_name(a.report.stem+"-checked-inputs.json");assert not ledger.exists();ledger.write_bytes(enc(bound))
result=dict(schema="heptatorch.rankn-integral-gradient.independent-products.v1",status="PASS",source_sha256=SOURCE,native_sha256=IMAGE,whole_runtime_inverse=True,all_31_unit_inverses=True,changed_functions=["gradient_get_public"],added_functions=[],unchanged_units_and_objects=30,functions=3757,external_calls=calls,limits=LIMITS,stack=stack,unit_details=unit_details,producer_inputs=37,native_tools=32,cold_build_elapsed_seconds=cold["elapsed_seconds"],complete_link_request_bytes=len(link),recorded_runs=runs,native_sessions_replayed=len(transports),raw_frames_parsed=sum(x["frames"]for x in transports),native_108_complete_geometry_and_word_comparisons=True,retained_six_failures=failures,checked_inputs=len(bound),checked_input_ledger=dict(bytes=ledger.stat().st_size,sha256=sha(ledger.read_bytes())),all_checked_inputs_physically_unchanged=True,native_executed=False,torch_executed=False,compiler_executed=False,default_promoted=False,source33_qualified=False,original35_qualified=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-at)
a.report.write_bytes(enc(result));print(json.dumps({k:v for k,v in result.items()if k!="unit_details"},sort_keys=True))
