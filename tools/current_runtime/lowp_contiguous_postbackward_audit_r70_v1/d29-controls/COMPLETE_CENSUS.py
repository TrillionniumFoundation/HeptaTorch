import hashlib,json,re,resource,signal,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
start=time.monotonic();cpu=time.process_time()
R=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/postbackward-audit-on-dc48-v1")
P=R/"result-v1/package";OP=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/complete113-v1/package")
br=(P/"tools/current_runtime/build.py").read_bytes();assert hashlib.sha256(br).hexdigest()=="64e525f4977b0f942df1c47b09044d4b998f1e35df0c7c964f53dd63c4db8b3d"
B=types.ModuleType("fixed_builder");B.__file__=str(P/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def census(package,expected):
 source=package/"source82/tools/current_runtime/source";m=json.loads((source/"manifest.json").read_bytes());runtime=(source/"runtime.hepta").read_bytes();assert hashlib.sha256(runtime).hexdigest()==expected
 rows=[]
 for e in m["units"]:
  b=(source/e["path"]).read_bytes();assert hashlib.sha256(b).hexdigest()==e["sha256"];q=B.parse_source(b,unit=True)
  imported=0;allcalls=0
  for body in q["definitions"].values():
   targets=B.CALL.findall(body);allcalls+=len(targets);imported+=sum(n.decode()in q["imports"]for n in targets)
  rows.append({"name":e["name"],"path":e["path"],"source":pin(b),"defined":q["functions"],"imports":len(q["imports"]),"declarations":len(q["signatures"]),"blocks":q["blocks"],"instructions":q["instructions"],"imported_call_instructions":imported,"all_call_instructions":allcalls})
 return{"runtime":pin(runtime),"units":rows,"imported_call_instructions":sum(r["imported_call_instructions"]for r in rows),"all_call_instructions":sum(r["all_call_instructions"]for r in rows),"all_defined":sum(r["defined"]for r in rows)},B.parse_source(runtime)["definitions"]
old,of=census(OP,"dc48e98f983949d8e3a25a4d311a8bd6898a54bd5eef4664a7f963668610874f")
new,nf=census(P,"d29aab03376124b40e58b67b0856703b7217281cfa08a5da024aa501677a1f30")
patch_raw=(R/"PATCH.v1.json").read_bytes();assert pin(patch_raw)["sha256"]=="bde6d2fbdba5a20634d2bdc7c26eaae93af05dac0316772dfe40ee5a84b5f8e0"
patch=json.loads(patch_raw);assert len(patch["changes"])==1 and not patch["new_functions"]
c=patch["changes"][0];assert c["name"]=="halfclone2806_global_dtype_audit"
assert of[c["name"]]==c["before"].encode()and nf[c["name"]]==c["after"].encode()
assert c["after"].replace(c["blocks"],"").replace(c["after_line"],c["before_line"])==c["before"]
assert list(of)==list(nf)and len(nf)==4726
assert all(of[n]==nf[n]for n in of if n!=c["name"])
oldids=set(re.findall(rb"^  ([A-Za-z0-9_]+):",c["before"].encode(),re.M))|set(re.findall(rb"\b([A-Za-z0-9_]+):[A-Za-z0-9_]+",b"\n".join(l for l in c["before"].encode().splitlines()if l.startswith(b"block "))))
newids=re.findall(rb"\b([A-Za-z0-9_]+):[A-Za-z0-9_]+",c["blocks"].encode())
assert len(newids)==len(set(newids))and not oldids.intersection(newids)
calls={n:[x.decode()for x in B.CALL.findall(body)]for n,body in nf.items()}
seen=set()
def visit(n,active):
 assert n in nf
 assert n not in active,("call cycle",n)
 if n in seen:return
 seen.add(n)
 for target in calls[n]:visit(target,active+[n])
for n in("halfclone2806_binding_valid","normalization_cast_graph_r46_v1"):visit(n,[])
assert c["name"]not in seen,"new callees cannot recurse into global caller"
protected=("backward_command","seed64_f32_view_backward_v1","seed64_f32_view_checked_v1","seed64_f32_view_contribution_v1","native_half_cast_fill_audit_r47_v1","normalization_cast_maybe_direct_r46_v1","normalization_cast_backward_r46_v1","native_half_contiguous_view_graph_r70_v1")
assert all(of[n]==nf[n]for n in protected)
for a,b in zip(old["units"],new["units"]):
 assert a["name"]==b["name"]
 if a["name"]!="scan3920v1_11":assert a==b
 assert b["declarations"]<=256 and b["blocks"]<=2560 and b["instructions"]<=8192
r={"schema":"heptatorch.lowp-contiguous.bound-leaf-on-dc48.complete64-census-and-scope.v1","status":"PASS_COMPLETE64_CENSUS_AND_COMPLETE_DECLARED_SOURCE_RELATION","old":old,"new":new,"complete_single_body_forward_inverse":True,"all4725_other_bodies_unchanged":True,"all63_other_units_unchanged":True,"all8_protected_bridge_contiguous_bodies_unchanged":True,"no_new_SSA_name_collisions":True,"new_callee_closure_count":len(seen),"complete_new_callee_closure":sorted(seen),"complete_closure_edges":{n:calls[n]for n in sorted(seen)},"all14_caps":B.LIMITS,"native_executed":False,"VM_executed":False,"arbitrary_corrupt_Owner_firsttrap_proven":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"limits":{"CPU_seconds":10,"wall_seconds":15,"address_space_bytes":268435456}}
assert r["CPU_seconds"]<=10 and r["wall_seconds"]<=15
out=R/"COMPLETE64_CENSUS_AND_SCOPE.json";raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with out.open("xb")as f:assert f.write(raw)==len(raw)
assert out.read_bytes()==raw
print(json.dumps({"path":str(out),"pin":pin(raw),"old_imported":old["imported_call_instructions"],"new_imported":new["imported_call_instructions"],"closure_count":len(seen),"CPU_seconds":r["CPU_seconds"],"wall_seconds":r["wall_seconds"]}))
