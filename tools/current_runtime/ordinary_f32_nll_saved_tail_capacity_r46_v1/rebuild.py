import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore fixed3e and the published Next23 stage, then three NLL Saved tails; verify source and optional exact cold65."""
import argparse,ast,collections,copy,hashlib,json,os,stat,struct,subprocess,types
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(s):
 p=PurePosixPath(s)
 assert isinstance(s,str)and s and not p.is_absolute()and p.as_posix()==s and "\\"not in s and "\x00"not in s and all(x not in("",".","..")for x in p.parts)
 return p
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  identity=tuple(getattr(a,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def inventory(ns,name,expected=None):
 lock=parse(read(ns/name,expected));files=lock["files"]
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(files)|{name}
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 for rel,e in files.items():safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return lock
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def run(root,label,argv,timeout=900,parse_output=True):
 p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=timeout)
 put(root/"processes"/(label+".stdout"),p.stdout);put(root/"processes"/(label+".stderr"),p.stderr)
 put(root/"processes"/(label+".json"),enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}))
 assert p.returncode==0 and not p.stderr,label
 return parse(p.stdout)if parse_output else {"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}
def parent(ns,parent_ns,next23_ns,root,E,restored=None):
 inventory(ns,"LOCK.json")
 dependency=E["next23"];inventory(next23_ns,"LOCK.json",dependency["lock"])
 assert read(next23_ns/"LOCK.json",dependency["lock"])==read(ns/"NEXT23_LOCK.json")
 X=module(next23_ns/"rebuild.py","fixed_published_Next23_runner")
 for rel,e in dependency["entrypoints"].items():safe(rel);read(next23_ns/rel,e)
 PE=parse(read(next23_ns/"SOURCE_INDEX.json",dependency["index"]))
 assert PE["parent"]==E["parent"]and PE["parent82"]==E["parent82"]and PE["parent14"]==E["parent14"]
 assert PE["limits"]==E["limits"]and PE["toolchain"]==E["toolchain"]
 assert read(parent_ns/"NAMESPACE.json",E["parent"]["namespace_lock"])==read(ns/"PARENT_NAMESPACE.json")
 inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 P,base,client=X.parent(next23_ns,parent_ns,root/"previous23",PE,restored)
 C,proof=X.prepare_variant(next23_ns,root/"previous23","bounded-cfg-eight",PE,base,client)
 assert proof["status"]=="PASS_COMPLETE_SOURCE_INVERSE_AND_WHOLE_EFFECT_PROOF"and proof["functions"]==4374 and not proof["native_Torch_compiler_linker_executed"]
 V=PE["variants"]["bounded-cfg-eight"]
 before={r:read(C/r,e)for r,e in V["after82"].items()}
 assert {r:pin(b)for r,b in before.items()}==E["stage1_82"]and {r:pin(b)for r,b in base.items()}==E["parent82"]
 assert {r:pin(read(root/"previous23"/"bounded-cfg-eight"/"inverse82"/r))for r in base}==E["parent82"]
 assert {r:pin(b)for r,b in client.items()}==E["parent14"]
 inventory(next23_ns,"LOCK.json",dependency["lock"]);inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 return P,before,client,base,X,PE
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def unit_callers(M,units,name):
 out={}
 for u,b,p in units:
  for n,body in p["definitions"].items():
   count=M.CALL.findall(body).count(name.encode())
   if count:out[u["name"]+"::"+n]={"function":pin(body),"call_count":count,"typed_ABI":repr(p["signatures"][n])}
 return out
def verify_scope(ns,V,G,old,new,units,owners,M,base,base_units,stage1_units,next23_ns,PE):
 scope=parse(get(ns,V["scope"]));modes=scope["mode_mapping"];expected_modes={"classnd3595_previous_classnll3410_nll":0,"classnd3595_previous_classweight3471_nll":1,"classnd3595_nll":2}
 assert modes==expected_modes==G.MODES and scope["status"]=="BOUNDED_F32_NLL_CONSTRUCTORS_AND_EXISTING_LONG_TARGETS_ONLY"
 for flag in("entry_prefixes_complete_byte_identical","original_admission_tnew_and_math_prefixes_unchanged","private_helper_only_three_fixed_mode_callers","original_saved_create_put_before_failure_check_preserved","original_long_target_not_labelled_dtype0","all_arbitrary_opaque_read_call_return_values_preserved","no_F64_highrank_or_other_entry_expansion"):assert scope[flag]
 original_T=PE["variants"]["bounded-cfg-eight"]["transform"]
 T=module(next23_ns/original_T["path"],"fixed_six_stage_Next23_transform");read(next23_ns/original_T["path"],original_T)
 before={n:old["definitions"][n].decode()for n in modes};wrappers,helper,effect=G.transform(T,before)
 assert enc(effect)==get(ns,V["effect"])and helper.encode()==get(ns,V["added"][G.NAME]["function"])==new["definitions"][G.NAME]
 extraction=parse(get(ns,V["typed_verifier_extraction"]));verifier=get(ns,V["typed_verifier"])
 assert verifier.decode()==extraction["wrapper_prefix"]+extraction["whole_original_segment"]+extraction["wrapper_suffix"]
 assert extraction["end"]-extraction["start"]==len(extraction["whole_original_segment"].encode())and pin(verifier)==extraction["verifier"]
 I=module(ns/V["typed_verifier"]["path"],"independent_typed_NLL_tail_verifier")
 typed=I.independent_tail_proof(before,wrappers,helper,modes)
 assert enc(typed)==get(ns,V["typed_bisimulation"])
 constructors={}
 for n,mode in modes.items():
  row=V["changed"][n];assert owners[n]==row["owner"]=="scan3920v1_19"
  assert old["definitions"][n]==get(ns,row["before"])and new["definitions"][n]==get(ns,row["after"])==wrappers[n].encode()
  original=scope["three_original_caller_scopes"][n]["fixed3e"]
  assert original["owner"]==owners[n]and original["ABI"]==repr(base["signatures"][n])and original["whole"]==pin(base["definitions"][n])
  assert original["direct_calls"]==[t.decode()for t in M.CALL.findall(base["definitions"][n])]
  expected={cn:{"function":v["whole"],"call_count":v["count"],"typed_ABI":v["typed_ABI"]}for cn,v in original["all_actual_unit_callers"].items()}
  c0=unit_callers(M,base_units,n);c1=unit_callers(M,stage1_units,n);c2=unit_callers(M,units,n)
  assert c0==expected and c1==c2
  constructors[n]={"original":c0,"after_next23":c1,"after_saved_tail":c2,"literal_mode":mode}
 helper_callers=unit_callers(M,units,G.NAME)
 assert set(helper_callers)=={"scan3920v1_19::"+n for n in modes}and all(v["call_count"]==1 for v in helper_callers.values())
 assert {"constructors":constructors,"helper":helper_callers}==parse(get(ns,V["all_unit_callers"]))
 for n in("classnd3595_admit","classnd3595_previous_classnll3410_admit"):
  assert base["definitions"][n]==old["definitions"][n]==new["definitions"][n]
  parsed=I.parse_whole(new["definitions"][n].decode());I.prefix_guard(parsed,"valid_f32","target")
  assert {"start","target","dtype"}<=set(parsed["dominators"]["labels"])
  prior_scope=parse(read(next23_ns/PE["variants"]["bounded-cfg-eight"]["scope"]["path"],PE["variants"]["bounded-cfg-eight"]["scope"]))
  contract=prior_scope["existing_Long_target_contracts"][n]
  assert parsed["blocks"]["target"]["raw"]+parsed["blocks"]["dtype"]["raw"]==contract["full_target_and_dtype_blocks"]
  assert contract["accepted_target_dtype"]==2 and contract["accepted_requires"]==0
 for n in("classnll3410_nll","classweight3471_nll"):
  parsed=I.parse_whole(new["definitions"][n].decode());I.prefix_guard(parsed,"valid_f32","rank")
  assert {"start","rank"}<=set(parsed["dominators"]["spatial"])and {"start","rank"}<=set(parsed["dominators"]["previous"])
 parsed=I.parse_whole(new["definitions"]["classnd3595_cross_entropy"].decode());I.prefix_guard(parsed,"classnd3595_admit_optional","log_softmax")
 assert {"start","log_softmax"}<=set(parsed["dominators"]["nll"])
 assert typed["entry_abi_unchanged"]and typed["only_added_operations_are_total_const_compare_and_literal_mode_forwarding"]
 return {"three_literal_weight_modes":modes,"all_Saved_write_then_failure_checks_preserved":True,"complete_typed_bisimulation_recomputed":True,"all_actual_unit_qualified_callers":constructors,"helper_callers":helper_callers,"existing_F32_and_Long_target_contracts_preserved":True,"all_original_constructor_prefixes_unchanged":True}
def verify_history(ns,V):
 hist=parse(get(ns,V["history"]));assert hist["no_original_failure_erased"]and not hist["behavior_qualified"]
 assert len(hist["records"])==V["history_records"]and sum(r["exit_code"]!=0 for r in hist["records"])==V["history_failures"]
 for row in hist["records"]:
  assert row["complete"]and row["durable"]and row["terminal"]
  if "public_stderr"in row:get(ns,row["public_stderr"])
 if "count_repair"in V:
  repair=parse(get(ns,V["count_repair"]));a=repair["public_before"];b=repair["public_after"]
  assert a["input_count_at_snapshot"]==740 and b["input_count_at_snapshot"]==739
  work=dict(a);work["input_count_at_snapshot"]=739;assert work==b
  work=dict(b);work["input_count_at_snapshot"]=740;assert work==a
  assert repair["snapshot_entries"]==739 and repair["only_original_changed_field"]=="input_count_at_snapshot"
  assert repair["original_history_complete"]and repair["whole_original_inverse_verified_privately"]
def apply_patch(before,patch,reverse=False):
 result=dict(before)
 for rel,row in patch.items():
  safe(rel);raw=result[rel]
  assert pin(raw)==row["after"if reverse else"before"]
  if "whole_before"in row:
   assert raw==row["whole_after"if reverse else"whole_before"].encode()
   result[rel]=row["whole_before"if reverse else"whole_after"].encode()
  else:
   edits=sorted(row["edits"],key=lambda e:e["new_offset"]if reverse else e["old_offset"]);parts=[];pos=0
   for e in edits:
    at=e["new_offset"if reverse else"old_offset"];a=e["after"if reverse else"before"].encode();b=e["before"if reverse else"after"].encode()
    assert type(at)is int and at>=pos and at<=len(raw)and raw[at:at+len(a)]==a
    if not a:assert not reverse and e["kind"]=="new_same_owner_helper"and at==len(raw)
    parts.extend((raw[pos:at],b));pos=at+len(a)
   parts.append(raw[pos:]);result[rel]=b"".join(parts)
  assert pin(result[rel])==row["before"if reverse else"after"]
 return result
def prepare_variant(ns,root,variant,E,before,client,base,next23_ns,PE):
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14";patch=parse(get(ns,V["patch"]))
 assert set(patch)<=set(before)and {r:pin(b)for r,b in before.items()}==E["stage1_82"]
 after=apply_patch(before,patch);assert {r:pin(b)for r,b in after.items()}==V["after82"]and apply_patch(after,patch,True)==before
 for rel,b in after.items():put(C/safe(rel),b)
 for rel,b in client.items():compile(b,rel,"exec");put(T/safe(rel),b)
 inverse_root=root/variant/"inverse-next23";base_root=root/variant/"inverse82"
 for rel,b in before.items():put(inverse_root/safe(rel),b)
 for rel,b in base.items():put(base_root/safe(rel),b)
 for rel,b in client.items():put(root/variant/"inverse14"/safe(rel),b)
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";prefix="tools/current_runtime/source/"
 M=module(C/br,"fixed_NLL_saved_tail_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 baseraw,baseunits,basesum=M.check_sources(parse(base[mr]),base_root/prefix,read)
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),inverse_root/prefix,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/prefix,read)
 bp=M.parse_source(baseraw);old=M.parse_source(oldraw);new=M.parse_source(raw)
 assert baseraw==base[rr]and oldraw==before[rr]and raw==after[rr]and bp["functions"]==old["functions"]==4374 and new["functions"]==V["functions"]==4375
 oldowners={n:e["name"]for e,b,p in oldunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 baseowners={n:e["name"]for e,b,p in baseunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 helper="capacity_f32_nll_saved_tail_r46_v1"
 assert oldowners==baseowners and owners==dict(oldowners,**{helper:"scan3920v1_19"})
 assert bp["signatures"]==old["signatures"]and all(new["signatures"][n]==s for n,s in old["signatures"].items())
 assert set(new["definitions"])==set(old["definitions"])|{helper}
 read(ns/V["transform"]["path"],V["transform"]);G=module(ns/V["transform"]["path"],"original_NLL_saved_tail_transform")
 assert set(V["changed"])==set(G.MODES)and set(V["added"])=={G.NAME}and not V["removed_imports"]
 for n,b in old["definitions"].items():
  if n not in V["changed"]:assert new["definitions"][n]==b
 assert {n for n,b in bp["definitions"].items()if new["definitions"][n]!=b}==set(V["all_changed_against_fixed3e"])
 scope=verify_scope(ns,V,G,old,new,units,owners,M,bp,baseunits,oldunits,next23_ns,PE)
 originals={e["name"]:p for e,b,p in oldunits};old_bodies={e["name"]:b for e,b,p in oldunits};base_bodies={e["name"]:b for e,b,p in baseunits}
 changed=[];overall=[];calls=0
 for e,b,p in units:
  prior=originals[e["name"]];assert p["imports"]==prior["imports"]
  assert all(p["signatures"][n]==s for n,s in prior["signatures"].items())
  if e["name"]=="scan3920v1_19":assert p["exports"]==prior["exports"]+[helper]and len(p["signatures"])==len(prior["signatures"])+1
  else:assert b==old_bodies[e["name"]]and p["exports"]==prior["exports"]and p["signatures"]==prior["signatures"]
  if b!=old_bodies[e["name"]]:changed.append(e["name"])
  if b!=base_bodies[e["name"]]:overall.append(e["name"])
  calls+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert changed==["scan3920v1_19"]and sorted(overall)==V["changed_units_against_fixed3e"]and len(overall)==4
 assert calls==V["external_calls"]==24034 and summary["module_dependencies"]==oldsum["module_dependencies"]==basesum["module_dependencies"]
 assert summary==V["summary"]and {r:pin(read(T/r))for r in client}==E["parent14"]and set(after)==set(before)==set(base)
 preview=parse(get(ns,V["dual_parent_preview"]))
 assert set(preview)=={"fixed3e","common"}and preview["fixed3e"]["original82"]==E["parent82"]and preview["fixed3e"]["stage1_82"]==E["stage1_82"]and preview["fixed3e"]["stage2_82"]==V["after82"]
 assert preview["fixed3e"]["stage2_whole_edits"]==patch and preview["fixed3e"]["client14"]==E["parent14"]
 verify_history(ns,V)
 result={"status":"PASS_COMPLETE_ORDERED_NLL_SAVED_TAIL_SOURCE_AND_INVERSES","variant":variant,"functions":4375,"units":64,"source_files":82,"client_files":14,"external_calls":calls,"saved_tail_changed_functions":3,"previous23_changed_functions":8,"overall_changed_old_functions":8,"new_helpers":1,"all4374_old_ABIs_and_owners_preserved":True,"all14limits_and_imports_and_module_edges_preserved":True,"all14clients_unchanged":True,"whole_next23_82_inverse_exact":True,"whole_fixed3e_82_inverse_exact":True,"parent144_payload2113_nine_inverses_and_next23_all23_proofs_verified":True,"all_three_modes_typed_effects_guards_and_callers_recomputed":True,"original_failure_history_preserved":True,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
 put(root/variant/"SOURCE_VERIFICATION.json",enc(result));return C,result
def cold(ns,root,variant,E,P,C):
 V=E["variants"][variant];O=root/variant/"cold"
 argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(P/E["toolchain"]["compiler"]["path"]),"--linker",str(P/E["toolchain"]["linker"]["path"]),"--output",str(O)]
 run(root,variant+"-cold",argv,900,False)
 B=parse(read(O/"build.json"));assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["limits"]==E["limits"]and B["functions"]==B["complete_core_bodies_matched"]==V["functions"]and not B["objects_reused"]and len(B["units"])==64 and len(B["processes"])==65
 procs={r["name"]:r for r in B["processes"]};entries={u["name"]:u for u in parse(read(C/"tools/current_runtime/source/manifest.json"))["units"]};objects=[];relocations=0;products={}
 for u in B["units"]:
  n=u["name"];b=read(O/(n+".o"),V["products"][n+".o"]);raw=read(C/"tools/current_runtime/source"/entries[n]["path"]);assert read(O/(n+".hepta"))==raw and read(O/(n+".stderr"))==b""
  r=procs[n];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
  assert r["input_bytes"]==len(raw)and r["input_sha256"]==pin(raw)["sha256"]and r["stdout_bytes"]==len(b)and r["stdout_sha256"]==pin(b)["sha256"]
  assert pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}
  shoff=struct.unpack_from("<Q",b,40)[0];stride,count=struct.unpack_from("<HH",b,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",b,shoff+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  objects.append(b);products[n+".o"]=pin(b)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);assert read(O/"link.request.bin")==request
 native=read(O/"heptatorch",V["native"]);products["heptatorch"]=pin(native);assert products==V["products"]and relocations==V["external_calls"]
 r=procs["link"];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(O/"link.stderr")==b""
 assert r["input_bytes"]==len(request)and r["input_sha256"]==pin(request)["sha256"]and r["stdout_bytes"]==len(native)and r["stdout_sha256"]==pin(native)["sha256"]
 for name,e in E["toolchain"].items():assert read(P/e["path"],e)==read(O/"toolchain"/Path(e["path"]).name,e)
 result={"status":"PASS_EXACT_ALL65_COLD_PRODUCTS_ONLY","variant":variant,"functions":V["functions"],"external_calls":relocations,"native":pin(native),"products":65,"native_or_Torch_behavior_executed":False,"behavior_qualified":False,"cumulative_capacity_blocker_closed":False}
 put(root/variant/"COLD_VERIFICATION.json",enc(result));return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--parent-namespace");ap.add_argument("--next23-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute();assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"))
 parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 next23_ns=Path(a.next23_namespace).absolute()if a.next23_namespace else ns.parent/E["next23"]["namespace"]
 root.mkdir(parents=True,mode=0o700);P,before,client,base,X,PE=parent(ns,parent_ns,next23_ns,root,E,a.parent_restored)
 variant="nll-saved-tail";assert set(E["variants"])=={variant}
 C,proof=prepare_variant(ns,root,variant,E,before,client,base,next23_ns,PE);result={variant:{"source":proof}}
 if a.build_native:result[variant]["cold"]=cold(ns,root,variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(next23_ns,"LOCK.json",E["next23"]["lock"]);inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else""),"variants":result,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"independent_image_gains_not_added":True,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
