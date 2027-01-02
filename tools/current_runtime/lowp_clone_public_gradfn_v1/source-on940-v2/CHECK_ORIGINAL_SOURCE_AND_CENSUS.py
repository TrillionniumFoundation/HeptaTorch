import hashlib,json,re,resource,signal,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/lowp-clone-public-gradfn-v1")
result=root/"result-on-940-v1";out=root/"original-source-gate-on940-v1";out.mkdir()
started=time.monotonic();cpu=time.process_time()
entry=(result/"ENTRY.py").read_bytes()
assert len(entry)==11421 and hashlib.sha256(entry).hexdigest()=="93354f1fcd8e11ebff9f9d48e1de0b939818e0eac76b8f69c35d5865b9969b4c"
E=types.ModuleType("fixed_original_ENTRY");E.__file__=str(result/"ENTRY.py");exec(compile(entry,E.__file__,"exec"),E.__dict__)
c=E.load(result/"package");r=E.check(c)
assert r["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and r["all_inputs_unchanged"] is True
assert {k:r["source"][k]for k in("functions","blocks","instructions","units_planned")}=={"functions":4727,"blocks":45807,"instructions":217601,"units_planned":64}
manifest=json.loads(c["data"][c["profile"]["source_manifest"]]);unitrows=[]
for unit in manifest["units"]:
 rel="source82/tools/current_runtime/source/"+unit["path"];raw=c["data"][rel];q=c["builder"].parse_source(raw,unit=True)
 calls=re.findall(rb'\bcall\([^\n]*\) \{"function":"([A-Za-z0-9_]+)"\}',raw)
 allattributes=re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}',raw)
 assert calls==allattributes,"every complete call attribute accounted"
 imports=set(q["imports"]);assert all(n.decode()in imports or n.decode()in q["definitions"]for n in calls)
 unitrows.append({"name":unit["name"],"path":rel,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"definitions":len(q["definitions"]),"external_declarations":len(q["imports"]),"exports":len(q["exports"]),"call_instructions":len(calls),"imported_call_instructions":sum(n.decode()in imports for n in calls)})
assert len(unitrows)==64 and sum(x["call_instructions"]for x in unitrows)>50000
E.recheck(c)
census={"schema":"heptatorch.lowp-clone-public-gradfn.on940.actual64-source-census.v1","status":"PASS_COMPLETE64_SOURCE_CALL_CENSUS","units":unitrows,"unit_count":64,"all_defined_functions":sum(x["definitions"]for x in unitrows),"all_call_instructions":sum(x["call_instructions"]for x in unitrows),"imported_call_instructions":sum(x["imported_call_instructions"]for x in unitrows),"all_inputs_rechecked":True,"native_or_machine_execution":False}
report={"schema":"heptatorch.lowp-clone-public-gradfn.on940.original10CPU-source-gate.v1","status":"PASS_ORIGINAL_COMPLETE113_SOURCE_GATE","original_report":r,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"limits":{"cpu_seconds":10,"worker_wall_seconds":15,"outer_wall_seconds":20,"address_space_bytes":268435456},"original_ENTRY_complete_body_unchanged_except_PROFILE_pin":True,"native_tools_executed":False,"model_executed":False,"imported_call_instructions":census["imported_call_instructions"]}
assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
for name,obj in (("REPORT.json",report),("CENSUS64.json",census)):
 raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb")as f:assert f.write(raw)==len(raw)
 assert p.read_bytes()==raw
print(json.dumps({"status":report["status"],"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"],"maxrss_KiB":report["maxrss_KiB"],"imported_call_instructions":census["imported_call_instructions"],"all_defined_functions":census["all_defined_functions"]}))
