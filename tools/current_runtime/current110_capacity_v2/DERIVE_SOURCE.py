#!/usr/bin/env python3
"""Derive an independent leaf40 candidate; complete source checks, no native tools."""
import hashlib,json,os,resource,signal,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/heptatorch-r56-baseline/runtime/current110")
TEMP=Path("/dev/shm/heptatorch-precision-capacity-ci-v2")
TARGET="u1524_rankn_leaf_state_valid"
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
UNIT="source82/tools/current_runtime/source/units/scan3920v1_00.hepta"
MANIFEST="source82/tools/current_runtime/source/manifest.json"
PROTECTED=("gradient_get_public","normalization_cast_capture_r46_v1","r45_leaf_view_route","rankn_cast_ad_view_backward_r46_v1","rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value","retained_enable","retainedlayout_leaf_valid","scanad3845_basic")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def put(n,b):
 p=ROOT/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output");return pin(b)
def tagged(x):
 if isinstance(x,bytes):return {"type":"bytes","hex":x.hex()}
 if isinstance(x,tuple):return {"type":"tuple","items":[tagged(v)for v in x]}
 if isinstance(x,list):return [tagged(v)for v in x]
 if isinstance(x,dict):return {k:tagged(v)for k,v in x.items()}
 return x
need(not __import__("sys").flags.optimize,"assertions enabled")
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(1536*1024*1024,1536*1024*1024))
signal.alarm(90)
start=time.monotonic();cpu=time.process_time()
entry=(ROOT/"original/current110.py").read_bytes()
need(pin(entry)=={"bytes":11424,"sha256":"8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91"},"original canonical entry")
E=types.ModuleType("_fixed_source_entry");E.__file__=str(ROOT/"original/current110.py")
exec(compile(entry,E.__file__,"exec"),E.__dict__)
context=E.load(BASE);P=context["profile"];M=context["builder"]
source={n:context["data"][n]for n in P["files"]}
need(len(source)==110 and M.LIMITS==P["original14_limits"]and len(M.LIMITS)==14,"complete110 and original14")
raw_profile=context["data"]["PROFILE.json"]
before=(ROOT/"source/FUNCTION.before.hepta").read_bytes();after=(ROOT/"source/FUNCTION.after.hepta").read_bytes()
need(pin(before)=={"bytes":12384,"sha256":"22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929"},"complete original body")
need(pin(after)=={"bytes":6586,"sha256":"0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4"},"new independent body")
current=dict(source);steps=[]
for name in (RUNTIME,UNIT):
 raw=source[name];need(raw.count(before)==1,"unique whole original body")
 at=raw.index(before);new=raw[:at]+after+raw[at+len(before):]
 need(new[:at]+before+new[at+len(after):]==raw,"whole source reverse")
 current[name]=new;steps.append({"path":name,"before":pin(raw),"after":pin(new),"offset":at,"before_span":before.decode(),"after_span":after.decode(),"whole_forward_checked":True,"whole_reverse_checked":True})
manifest=json.loads(source[MANIFEST]);new_manifest=json.loads(source[MANIFEST])
need(len(manifest["units"])==64,"original64")
new_manifest["runtime"].update(sha256=pin(current[RUNTIME])["sha256"],blocks=44443,instructions=210257)
u=[x for x in new_manifest["units"]if x["name"]=="scan3920v1_00"];need(len(u)==1,"one unit00")
u[0]["sha256"]=pin(current[UNIT])["sha256"]
current[MANIFEST]=enc(new_manifest)
steps.append({"path":MANIFEST,"before":pin(source[MANIFEST]),"after":pin(current[MANIFEST]),"before_whole_utf8":source[MANIFEST].decode(),"after_whole_utf8":current[MANIFEST].decode(),"changed_leaf_count":4})
need({n for n in source if source[n]!=current[n]}=={RUNTIME,UNIT,MANIFEST},"only three source members")
prefix=BASE/"source82/tools/current_runtime/source"
def checked(data):
 def bind(path,expected=None):
  n=Path(path).relative_to(BASE).as_posix()
  need(n in data,"complete source binding")
  raw=data[n];need(expected is None or pin(raw)["sha256"]==expected,"exact source pin")
  return raw
 return M.check_sources(json.loads(data[MANIFEST]),prefix,bind)
oldrt,oldunits,oldsummary=checked(source)
newrt,newunits,newsummary=checked(current)
need(all(oldsummary[k]==v for k,v in P["source_counts"].items()),"baseline source census")
need(all(newsummary[k]==v for k,v in {"functions":4470,"blocks":44443,"instructions":210257,"units_planned":64}.items()),"candidate source census")
old=M.parse_source(oldrt);new=M.parse_source(newrt)
need(old["signatures"]==new["signatures"]and old["calls"]==new["calls"],"all4470 ABI and callee sets")
need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}=={TARGET},"one complete changed body")
protected={n:pin(old["definitions"][n])for n in PROTECTED}
need(all(new["definitions"][n]==old["definitions"][n]for n in PROTECTED),"ten protected whole bodies")
need(oldsummary["module_dependencies"]==newsummary["module_dependencies"]and oldsummary["global_exports"]==newsummary["global_exports"],"complete module DAG and exports")
units=[]
for (oe,ob,op),(ne,nb,np)in zip(oldunits,newunits):
 need(oe["name"]==ne["name"]and op["imports"]==np["imports"]and op["exports"]==np["exports"]and op["signatures"]==np["signatures"]and op["calls"]==np["calls"],"all64 ordered ABI/export/call relation")
 need((ob!=nb)==(oe["name"]=="scan3920v1_00"),"one changed unit")
 units.append({"name":oe["name"],"before":pin(ob),"after":pin(nb),"before_counts":{k:op[k]for k in("functions","blocks","instructions")},"after_counts":{k:np[k]for k in("functions","blocks","instructions")},"all_ABI_exports_calls_equal":True})
calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(raw))for e,raw,u in newunits)
need(calls==26562,"complete imported-call occurrence count")
patch={"schema":"heptatorch.capacity-leaf40.complete-source-patch.v2","baseline_profile":pin(raw_profile),"source_changes":steps,"unchanged107":[{"path":n,**pin(b)}for n,b in sorted(source.items())if n not in(RUNTIME,UNIT,MANIFEST)],"protected10":protected,"original14_limits":M.LIMITS,"before_source":oldsummary,"after_source":newsummary,"old_v1_after_identity_recovered":False,"old_v1_validation_inherited":False,"native_build":None,"machine_readback":None}
put("SOURCE_PATCH.json",enc(patch));put("source/MANIFEST.after.json",current[MANIFEST])
need((ROOT/"source/UNIT00.after.hepta").read_bytes()==current[UNIT],"entire derived unit equals frozen new body")
TEMP.mkdir(exist_ok=True)
with(TEMP/"runtime.after.hepta").open("xb")as f:f.write(current[RUNTIME])
facts={"schema":"heptatorch.capacity-leaf40.source-structure.v2","all110_complete_members_verified":True,"source_changes":3,"unchanged_members":107,"old_summary":oldsummary,"new_summary":newsummary,"all64":units,"protected10":protected,"all4470_functions":{n:{"before":pin(old["definitions"][n]),"after":pin(new["definitions"][n]),"signature":tagged(old["signatures"][n]),"callees":sorted(old["calls"][n])}for n in sorted(old["definitions"])},"native_executed":False}
put("COMPLETE_STRUCTURAL_COMPARISON.json",enc(facts))
E.recheck(context)
r={"status":"PASS_NEW_V2_COMPLETE_SOURCE_STRUCTURE_ONLY","baseline_package":str(BASE),"baseline_profile":pin(raw_profile),"source_patch":pin((ROOT/"SOURCE_PATCH.json").read_bytes()),"source_changes":[{"path":n,"before":pin(source[n]),"after":pin(current[n])}for n in(RUNTIME,UNIT,MANIFEST)],"source_summary":newsummary,"functions":4470,"protected_functions":10,"imported_calls":calls,"runtime_qualified":False,"native_executed":False,"semantic_checker_executed":False,"elapsed_seconds":time.monotonic()-start,"cpu_seconds":time.process_time()-cpu,"maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
put("SOURCE_DERIVATION_ACTUAL.json",enc(r))
print(json.dumps(r,sort_keys=True))
