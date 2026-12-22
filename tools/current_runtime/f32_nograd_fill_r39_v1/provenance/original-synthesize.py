import difflib,hashlib,importlib.util,json,re,sys
from pathlib import Path
root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1");d=root/"native-fill-nograd-v2";d.mkdir(exist_ok=False);cfg=json.load(sys.stdin)
spec=importlib.util.spec_from_file_location("reader",root/"frozen-v2/source/runner.py");reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def sha(b):return hashlib.sha256(b).hexdigest()
base=Path("/var/tmp/HeptaTorch-grad-owned-dag-r39-v2/candidate");src=base/"tools/current_runtime/source";dest=d/"candidate";watch={}
def bind(p,h=None):
 b,row=reader.read(p);assert h is None or row["sha256"]==h
 if str(p)in watch:assert watch[str(p)]==row
 watch[str(p)]=row;return b
builder=bind(base/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
inspector=bind(base/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
mr=bind(src/"manifest.json","8301a48322f2012b4484369f8da0e576253b250d567d3d2793b72bf05ad4efd5");manifest=json.loads(mr)
assert len(manifest["units"])==34
spec=importlib.util.spec_from_file_location("builder",base/"tools/current_runtime/build.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
runtime,units,baseline_check=B.check_sources(manifest,src,bind);assert sha(runtime)=="c150dda5dd26fab1cdccf85219633a565522e9bbb5b901201398327861fb069e"
prior= B.parse_source(runtime);assert prior["functions"]==3878
old,new,helper=[cfg[k].encode()for k in("old","new","helper")];name="u1524_rankn_fill_tensor";hn="native_f32_nograd_fill_admit_v1"
assert(len(old),sha(old))==(4052,"e563c669b667910251ebabd89900ac6dc6e2208063d400a4a29af03161950e60")
assert(len(new),sha(new))==(4064,"84882ff09e5ef20b0750f7267dfad6bd7893fd8e66f22d7046c373efc14e61f1")
assert(len(helper),sha(helper))==(3119,"d402652f35964fd86f9dd87a3eccedac4e42904d389c469a744ea6e71fad2d58")
assert prior["definitions"][name]==old and runtime.count(old)==1 and hn not in prior["definitions"]
oldcall=b'v4:u64 = call(v0,v1) {"function":"u1524_rankn_fill_admit"}'
newcall=b'v4:u64 = call(v0,v1,v3) {"function":"native_f32_nograd_fill_admit_v1"}'
assert old.count(oldcall)==1 and new==old.replace(oldcall,newcall)
newruntime=runtime.replace(old,new)+helper;parsed=B.parse_source(newruntime);defs=parsed["definitions"]
assert len(defs)==3879 and set(defs)==set(prior["definitions"])|{hn}
assert[n for n in prior["definitions"]if prior["definitions"][n]!=defs[n]]==[name]
assert sha(defs["ranknmmad3128_previous_gradient_get_public"])=="d46815347e5695bcbe33ffae531d24a3071ff37f5f65c4767e8a321d0ef95590"
placement_raw=bind(root/"native-fill-placement-v1/report.json");placement=json.loads(placement_raw);assignment=cfg["assignment"]
assert placement["source_runtime_sha256"]==sha(runtime)and placement["source_manifest_sha256"]==sha(mr)
assert assignment==placement["selected"]["assignment"]
original={manifest["runtime"]["path"]:runtime};where={};allbodies={}
for entry,raw,p in units:
 original[entry["path"]]=raw
 for f,b in p["definitions"].items():
  if entry["name"]not in B.SUPPORT or f in p["exports"]:where[f]=entry["name"];allbodies[f]=b
loc=dict(where);loc.update(assignment);allbodies.update(defs)
moved=[{"function":f,"from":where[f],"to":u,"old_bytes":len(prior["definitions"][f]),"old_sha256":sha(prior["definitions"][f]),"new_bytes":len(defs[f]),"new_sha256":sha(defs[f]),"body_changed":prior["definitions"][f]!=defs[f]}for f,u in sorted(assignment.items())if f!=hn]
assert len(moved)==4 and sum(x["body_changed"]for x in moved)==1
changed={manifest["runtime"]["path"]:newruntime};affected=[];inverse=[];unitrecords=[]
def external(f):
 m=B.HEADER.match(allbodies[f]);return b"fn "+m[1]+b"("+m[2]+b") -> ("+m[3]+b") effects("+m[4]+b") external()\n"
for entry,raw,p in units:
 u=entry["name"];rel=entry["path"];oldorder=list(p["definitions"])
 members={f for f in defs if loc[f]==u}if u not in B.SUPPORT else set(oldorder)
 order=[f for f in oldorder if f in members]+sorted(members-set(oldorder))
 first=raw.index(p["definitions"][oldorder[0]]);prefix=raw[:first]
 assert raw==prefix+b"".join(p["definitions"][f]for f in oldorder)
 if u in B.SUPPORT or (order==oldorder and all(allbodies[f]==p["definitions"][f]for f in order)):out=raw
 else:
  assert u not in B.SUPPORT
  imports={t.decode()for f in order for t in B.CALL.findall(allbodies[f])}-set(order)
  out=raw[:raw.index(b"\n")+1]+b"exports("+",".join(order).encode()+b")\n"+b"".join(external(f)for f in sorted(imports))+b"".join(allbodies[f]for f in order)
  affected.append(rel)
 changed[rel]=out
 candidate_unit=B.parse_source(out,unit=True)
 restored=raw if u in B.SUPPORT else prefix+b"".join(old if f==name else allbodies[f]for f in oldorder)
 assert restored==raw,rel
 inverse.append({"path":rel,"before_bytes":len(raw),"before_sha256":sha(raw),"after_bytes":len(out),"after_sha256":sha(out),"recovered_bytes":len(restored),"recovered_sha256":sha(restored),"complete_bytes_equal":True,"old_order":oldorder,"new_order":order,"imports_removed":sorted(set(p["imports"])-set(candidate_unit["imports"])),"imports_added":sorted(set(candidate_unit["imports"])-set(p["imports"]))})
 unitrecords.append({"name":u,"definitions":candidate_unit["functions"],"functions":len(candidate_unit["signatures"]),"blocks":candidate_unit["blocks"],"instructions":candidate_unit["instructions"],"source_bytes":len(out)})
assert set(affected)=={"units/scan3920v1_11.hepta","units/scan3920v1_22.hepta"}
restored_runtime=newruntime[:-len(helper)].replace(new,old);assert restored_runtime==runtime
put(dest/"tools/current_runtime/build.py",builder);put(dest/"tools/stack_budget/inspect_stack.py",inspector)
for rel,b in changed.items():put(dest/"tools/current_runtime/source"/rel,b)
candidate=json.loads(mr);candidate["name"]+="-f32-no-grad-fill-nonleaf-view-v1";candidate["runtime"]["sha256"]=sha(newruntime)
for key in("functions","blocks","instructions"):candidate["runtime"][key]=parsed[key]
for entry in candidate["units"]:
 entry["sha256"]=sha(changed[entry["path"]])
 if entry["path"]in affected:entry.pop("expected_object_sha256",None)
candidate.pop("expected_native_sha256",None);candidate_raw=js(candidate);put(dest/"tools/current_runtime/source/manifest.json",candidate_raw)
_,checkedunits,checked=B.check_sources(candidate,dest/"tools/current_runtime/source",lambda p,h:reader.read(p,{"bytes":p.stat().st_size,"sha256":h})[0])
external_calls=sum(1 for e,raw,p in checkedunits for body in p["definitions"].values()for target in B.CALL.findall(body)if target.decode()in p["imports"])
assert external_calls<=32768
baseline_external_calls=sum(1 for e,raw,p in units for body in p["definitions"].values()for target in B.CALL.findall(body)if target.decode()in p["imports"])
diff="".join("".join(difflib.unified_diff(original[rel].decode().splitlines(True),value.decode().splitlines(True),fromfile="before/"+rel,tofile="after/"+rel))for rel,value in changed.items()if value!=original[rel])
diff+="".join(difflib.unified_diff(mr.decode().splitlines(True),candidate_raw.decode().splitlines(True),fromfile="before/manifest.json",tofile="after/manifest.json"))
put(d/"source.patch",diff.encode());put(d/"old-function.hepta",old);put(d/"new-function.hepta",new);put(d/"new-helper.hepta",helper);put(d/"synthesize.py",cfg["source"].encode());put(d/"request.json",js(cfg))
proof={"runtime_before":{"bytes":len(runtime),"sha256":sha(runtime)},"runtime_after":{"bytes":len(newruntime),"sha256":sha(newruntime)},"runtime_exact_inverse":True,"semantically_changed_existing":[name],"new_functions":[hn],"unchanged_existing":3877,"moved_complete_functions":moved,"units":inverse}
put(d/"inverse-proof.json",js(proof));put(d/"placement-report.json",placement_raw);put(d/"inputs-before.json",js(watch))
after={}
for path,row in watch.items():
 _,now=reader.read(Path(path),row);assert now==row;after[path]=now
put(d/"inputs-after.json",js(after))
report={"schema":"heptatorch.native-f32-nograd-fill-source-inverse.r38.v1","status":"PASS_COMPLETE_FUNCTION_INVERSE_AND_SOURCE_CHECK","base":str(base),"baseline_runtime_sha256":sha(runtime),"baseline_manifest_sha256":sha(mr),"new_runtime":{"bytes":len(newruntime),"sha256":sha(newruntime)},"functions":3879,"functions_changed":[name],"functions_unchanged":3877,"new_functions":[hn],"moved_complete_functions":moved,"changed_unit_files":affected,"units":34,"source_external_calls":external_calls,"source_external_call_limit":32768,"placement_estimated_external_calls":placement["selected"]["source_external_calls"],"baseline_actual_external_calls":baseline_external_calls,"support_units_preserved_full_bytes":True,"all_original_source_files_recovered":True,"original_bytes_and_nine_fields_unchanged":True,"native_compiled":False,"native_qualified":False,"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False,"old_function":{"bytes":len(old),"sha256":sha(old)},"new_function":{"bytes":len(new),"sha256":sha(new)},"new_helper":{"bytes":len(helper),"sha256":sha(helper)},"manifest":{"bytes":len(candidate_raw),"sha256":sha(candidate_raw)},"source_check":checked,"unit_metrics":unitrecords,"limits":B.LIMITS,"patch":{"bytes":len(diff.encode()),"sha256":sha(diff.encode())},"inverse_proof":{"bytes":len(js(proof)),"sha256":sha(js(proof))},"scope":"F32 requires_grad rank<=4 nonleaf or view only when no_grad==1; full existing so_audit success before admission; valid_f32 checks F32 descriptor, while full gradient binding/count checks are from so_audit; original word/type/version/address/store/bump bytes unchanged"}
put(d/"source-report.json",js(report));print(json.dumps({"source_report":reader.read(d/"source-report.json")[1],"runtime":report["new_runtime"],"manifest":report["manifest"],"functions":3879,"units":34,"external_calls":external_calls,"changed_units":affected},sort_keys=True),flush=True)
cold=d/"cold-v1";cold.mkdir(exist_ok=False);controller=cfg["controller"];put(cold/"controller.py",controller.encode())
compiler="/var/tmp/HeptaTorch-joint-call-partition-r36-v1/cold-v1/native/toolchain/stack-module-compiler";linker="/var/tmp/HeptaTorch-joint-call-partition-r36-v1/cold-v1/native/toolchain/stack-linker-session"
control={"root":str(cold),"basis":str(dest),"expected_units":34,"python":"/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12","compiler":compiler,"linker":linker,"pins":{str(dest/"tools/current_runtime/build.py"):sha(builder),str(dest/"tools/stack_budget/inspect_stack.py"):sha(inspector),str(dest/"tools/current_runtime/source/manifest.json"):sha(candidate_raw),str(dest/"tools/current_runtime/source/runtime.hepta"):sha(newruntime),compiler:"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",linker:"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}}
put(cold/"controller-input.json",js(control));exec(compile(controller,str(cold/"controller.py"),"exec"),{"INPUT":control})
