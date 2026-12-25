import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore six NLL CFG rewrites followed by ten fixed dimension regions; preserve F32/Long scope and optional exact cold65."""
import argparse,collections,copy,hashlib,json,os,stat,struct,subprocess,types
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
def parent(ns,parent_ns,root,E,restored=None):
 inventory(ns,"LOCK.json")
 assert read(parent_ns/"NAMESPACE.json",E["parent"]["namespace_lock"])==read(ns/"PARENT_NAMESPACE.json")
 inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 for rel,e in E["parent"]["entrypoints"].items():read(parent_ns/rel,e)
 if restored is None:
  P=root/"parent-source"
  result=run(root,"restore-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"restore_source.py"),"--output",str(P)])
  assert result["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"and result["count"]==E["parent"]["restored_files"]and result["bytes"]==E["parent"]["restored_bytes"]
 else:P=Path(restored).absolute()
 inv=parse(read(P/"RESTORATION.json"))
 assert inv["bundle"]==E["parent"]["source_bundle"]and inv["count"]==E["parent"]["restored_files"]
 result=run(root,"verify-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"verify_source.py"),"--package",str(P),"--inverse-output",str(root/"parent-inverse9")])
 assert result["status"]=="PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES"and result["functions"]==4374 and result["external_calls"]==24053 and not result["native_or_Torch_executed"]
 I=parse(read(P/"SOURCE_INDEX.json"));Q=parse(read(P/"PACKAGE.json"))
 assert Q["native"]==E["parent"]["native"]and Q["cold_products"]==E["parent"]["products"]and Q["limits"]==E["limits"]
 source={r:read(P/e["path"],E["parent82"][r])for r,e in I["candidate"]["source"].items()}
 client={r:read(P/e["path"],E["parent14"][r])for r,e in I["candidate"]["client"].items()}
 assert len(source)==82 and len(client)==14 and set(source)==set(E["parent82"])and set(client)==set(E["parent14"])
 for name,e in E["toolchain"].items():read(P/e["path"],e)
 return P,source,client
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def unit_callers(M,units,name):
 out={}
 for u,b,p in units:
  for n,body in p["definitions"].items():
   count=M.CALL.findall(body).count(name.encode())
   if count:out[u["name"]+"::"+n]={"function":pin(body),"call_count":count,"typed_ABI":repr(p["signatures"][n])}
 return out
def apply_complete_splices(mapping,splices,reverse=False):
 out=dict(mapping)
 for rel,d in splices.items():
  raw=out[rel];assert pin(raw)==d["after"if reverse else"before"]
  if "edits"in d:
   if reverse:
    for e in reversed(d["edits"]):
     at=e["new_offset"];a=e["after"].encode();b=e["before"].encode();assert raw[at:at+len(a)]==a
     raw=raw[:at]+b+raw[at+len(a):]
   else:
    pos=0;shift=0;parts=[]
    for e in d["edits"]:
     at=e["old_offset"];a=e["before"].encode();b=e["after"].encode()
     assert at>=pos and raw[at:at+len(a)]==a and e["new_offset"]==at+shift
     parts.extend((raw[pos:at],b));pos=at+len(a);shift+=len(b)-len(a)
    raw=b"".join(parts)+raw[pos:]
  else:
   a,b=("before_complete","after_complete")if "before_complete"in d else("whole_before","whole_after")
   assert raw==d[b if reverse else a].encode();raw=d[a if reverse else b].encode()
  assert pin(raw)==d["before"if reverse else"after"];out[rel]=raw
 return out
def typed_verifier(ns,V):
 record=parse(get(ns,V["typed_extraction"]));parts=[];cursor=0
 assert len(record["segments"])==2 and record["original_full_controller_retained_in_private_inverse"]
 for segment in record["segments"]:
  start,end=segment["start"],segment["end"];assert type(start)is int and type(end)is int and cursor<=start<end<=record["original"]["bytes"]
  assert len(segment["text"].encode())==end-start and pin(segment["text"].encode())==segment["pin"]
  parts.append(segment["text"]);cursor=end
 expected=record["wrapper_prefix"]+"".join(parts)+record["wrapper_suffix"]
 assert expected.encode()==get(ns,V["typed_verifier"])and pin(expected.encode())==record["verifier"]
 return module(ns/V["typed_verifier"]["path"],"independent_nll_six_and_dimension_typed_verifier")
def verify_scope(ns,V,G,I,old,new,units,owners,M):
 full=parse(get(ns,V["full_scope_bodies"]));assert set(full)=={"common","fixed3e"}and all(len(v)==62 for v in full.values())
 bodies={label:{n:r["whole_body"].encode()for n,r in records.items()}for label,records in full.items()}
 for label,records in full.items():
  for n,r in records.items():
   assert pin(bodies[label][n])==r["file"]
   if label=="fixed3e":assert old["definitions"][n]==bodies[label][n]and owners[n]==r["before_owner"]==r["after_owner"]
 for n,b in bodies["fixed3e"].items():
  if n not in V["changed"]:assert new["definitions"][n]==b
 guards=parse(get(ns,V["guard_scope"]));parameters=parse(get(ns,V["guard_parameters"]));prior=parse(get(ns,V["guard_prior_scope"]))
 guard_bodies={label:{n:bodies[label][n]for n in guards["complete_scope_functions"][label]}for label in bodies}
 extraction=parse(get(ns,V["guard_extraction"]));original=get(ns,V["guard_original_controller"]);verifier=get(ns,V["guard_verifier"])
 part=original[extraction["start"]:extraction["end"]].decode()
 assert part==extraction["whole_original_segment"]and original.decode()==extraction["prefix_original"]+part+extraction["suffix_original"]
 expected=extraction["wrapper_prefix"]+"".join(" "+line+"\n"for line in part.split("\n"))+extraction["wrapper_suffix"]
 assert verifier==expected.encode()and pin(original)==extraction["original"]and pin(verifier)==extraction["verifier"]
 SG=module(ns/V["guard_verifier"]["path"],"original_bounded_nll_input_long_guard_verifier")
 checked=SG.verify_scope(G,old["definitions"],guards,prior,guard_bodies,parameters)
 assert checked["complete_original_guard_region_recomputed"]and checked["functions_per_parent"]==55
 callers=parse(get(ns,V["callers"]));reference=callers["fixed3e"];actual={}
 for n in list(V["changed"])+list(V["added"]):
  actual[n]={cn:{"count":v["call_count"],"whole":v["function"],"ABI":v["typed_ABI"]}for cn,v in unit_callers(M,units,n).items()}
 assert actual==reference["unit_qualified"]
 constructors={
 "classnd3595_nll":("classnd3595_admit_optional",["classnd3595_forward_none","classnd3595_forward_reduced"]),
 "classnd3595_previous_classnll3410_nll":("classnll3410_admit",["classnll3410_forward_none","classnll3410_forward_reduced"]),
 "classnd3595_previous_classweight3471_nll":("classweight3471_admit",["classweight3471_forward_none","classweight3471_forward_reduced"])}
 results={}
 for n,(guard,targets)in constructors.items():
  assert new["definitions"][n]==old["definitions"][n]
  results[n]=I.constructor_gate_and_sites(old["definitions"][n].decode(),guard,targets)
 assert parse(enc(results))==reference["constructor_contracts"]
 for n,row in reference["existing_Long_contracts"].items():
  p=I.parse_whole(old["definitions"][n].decode())
  assert row["full_target_and_dtype_blocks"]==p["blocks"]["target"]["raw"]+p["blocks"]["dtype"]["raw"]
 for n in("getw","r43_local_getw_scan3920v1_19","r43_local_getw_alpha_view_partition_r40_v1_extra_1"):
  assert new["definitions"][n]==old["definitions"][n]and old["definitions"][n].split(b"(",1)[1]==old["definitions"]["getw"].split(b"(",1)[1]
 return {"full_scope_per_parent":62,"original55_guard_scope_recomputed":True,"all_actual_constructor_and_helper_callers":actual,"constructor_gate_and_argument_origins_recomputed":True,"existing_F32_input_Long_target_and_pre_type_reads_unchanged":True,"common_parent_bodies_retained_as_original_static_evidence_only":True}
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
def prepare_variant(ns,root,variant,E,before,client):
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14"
 p1=parse(get(ns,V["cfg_patch"]));p2=parse(get(ns,V["dimension_patch"]))
 stage1=apply_complete_splices(before,p1);after=apply_complete_splices(stage1,p2)
 assert {r:pin(b)for r,b in stage1.items()}==V["cfg82"]and {r:pin(b)for r,b in after.items()}==V["after82"]
 assert apply_complete_splices(after,p2,True)==stage1 and apply_complete_splices(stage1,p1,True)==before
 for rel,b in after.items():put(C/safe(rel),b)
 for rel,b in client.items():compile(b,rel,"exec");put(T/safe(rel),b);put(root/variant/"inverse14"/safe(rel),b)
 oldroot=root/variant/"inverse82";cfgroot=root/variant/"inverse-six-cfg"
 for rel,b in before.items():put(oldroot/safe(rel),b)
 for rel,b in stage1.items():put(cfgroot/safe(rel),b)
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";prefix="tools/current_runtime/source/"
 M=module(C/br,"original_six_nll_forward_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),oldroot/prefix,read)
 cfgraw,cfgunits,cfgsum=M.check_sources(parse(stage1[mr]),cfgroot/prefix,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/prefix,read)
 old=M.parse_source(oldraw);cfg=M.parse_source(cfgraw);new=M.parse_source(raw)
 assert oldraw==before[rr]and cfgraw==stage1[rr]and raw==after[rr]
 assert old["functions"]==cfg["functions"]==4374 and new["functions"]==V["functions"]==4375 and len(oldunits)==len(cfgunits)==len(units)==64
 owners0={n:e["name"]for e,b,p in oldunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 owners1={n:e["name"]for e,b,p in cfgunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 helper="capacity_f32_nll_dimensions_r46_v1";target="classnll3410_forward_reduced"
 assert owners0==owners1 and owners==dict(owners0,**{helper:"scan3920v1_19"})
 assert old["signatures"]==cfg["signatures"]and all(new["signatures"][n]==v for n,v in old["signatures"].items())
 G=module(ns/V["cfg_transform"]["path"],"original_six_cfg_transform");D=module(ns/V["dimensions_transform"]["path"],"original_ten_dimensions_transform");I=typed_verifier(ns,V)
 independent={}
 assert len(V["changed"])==6 and set(V["added"])=={helper}and not V["removed_imports"]
 for n,row in V["changed"].items():
  b=get(ns,row["before"]);a=get(ns,row["cfg_after"]);final=get(ns,row["after"])
  assert b==old["definitions"][n]and a==cfg["definitions"][n]and final==new["definitions"][n]and owners[n]==row["owner"]
  expected_owner="alpha_view_partition_r40_v1_extra_1"if n=="classweight3471_forward_none"else"scan3920v1_19";assert owners[n]==expected_owner
  text,proof=G.full_local_cfg_projection(b.decode());assert text.encode()==a and enc(proof)==get(ns,row["effect"])
  cursor=b.decode();stages=("forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2")
  for stage in stages:assert proof[stage]["whole_before"]==cursor;cursor=proof[stage]["whole_after"]
  assert cursor==a.decode()
  for stage in reversed(stages):assert proof[stage]["whole_after"]==cursor;cursor=proof[stage]["whole_before"]
  assert cursor==b.decode();independent[n]=I.independent_cfg_equivalence(b.decode(),a.decode())
 assert enc(independent)==get(ns,V["independent_six"])
 repl,h,effect=D.transform(G,{target:cfg["definitions"][target].decode()})
 assert repl[target].encode()==new["definitions"][target]and h.encode()==get(ns,V["added"][helper]["function"])==new["definitions"][helper]
 assert enc(effect)==get(ns,V["dimension_effect"])
 dimensions=I.independent_dimensions(cfg["definitions"][target].decode(),new["definitions"][target].decode(),h,effect)
 assert enc(dimensions)==get(ns,V["independent_ten"])
 for n,b in old["definitions"].items():
  if n not in V["changed"]:assert cfg["definitions"][n]==new["definitions"][n]==b
  elif n!=target:assert cfg["definitions"][n]==new["definitions"][n]
 assert set(new["definitions"])==set(old["definitions"])|{helper}and set(cfg["definitions"])==set(old["definitions"])
 changed=[];calls=0
 for (e0,b0,p0),(e1,b1,p1u),(e,b,p)in zip(oldunits,cfgunits,units):
  assert e0["name"]==e1["name"]==e["name"]and p0["imports"]==p1u["imports"]==p["imports"]and p0["signatures"]==p1u["signatures"]
  assert all(p["signatures"][n]==s for n,s in p0["signatures"].items())
  if e["name"]=="scan3920v1_19":assert p["exports"]==p0["exports"]+[helper]
  else:assert p["exports"]==p0["exports"]and p["signatures"]==p0["signatures"]and b1==b
  if e["name"]not in("scan3920v1_19","alpha_view_partition_r40_v1_extra_1"):assert b0==b1==b
  if b0!=b:changed.append(e["name"])
  calls+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert sorted(changed)==V["changed_units"]and len(changed)==2 and calls==V["external_calls"]==24044
 assert oldsum["module_dependencies"]==cfgsum["module_dependencies"]==summary["module_dependencies"]and summary==V["summary"]
 scope=verify_scope(ns,V,G,I,old,new,units,owners,M)
 preview=parse(get(ns,V["dual_parent_preview"]));fixed=preview["fixed3e"]
 assert set(preview)=={"fixed3e","common"}and fixed["base82"]==E["parent82"]and fixed["cfg82"]==V["cfg82"]and fixed["current82"]==V["after82"]and fixed["client14"]==E["parent14"]
 assert fixed["cfg_whole_splices"]==p1 and fixed["dimension_whole_splices"]==p2 and fixed["full_two_stage_reverse_restores_all82_bytes"]
 assert {r:pin(read(T/r))for r in client}==E["parent14"]and set(before)==set(stage1)==set(after)
 verify_history(ns,V)
 result={"status":"PASS_COMPLETE_SIX_NLL_FORWARD_AND_TEN_DIMENSIONS_SOURCE_AND_INVERSES","variant":variant,"functions":4375,"units":64,"source_files":82,"client_files":14,"external_calls":calls,"changed_old_functions":6,"new_helpers":1,"all4374_old_ABIs_and_owners_preserved":True,"all14limits_imports_and_module_edges_preserved":True,"all14clients_unchanged":True,"whole_six_CFG_and_fixed3e_inverses_exact":True,"all54_blocks_and_ten_fixed_modes_verified":True,"dptr_four_getw_and_duplicate_offset96_events_preserved":True,"full_scope":scope,"original_failure_history_preserved":True,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--variant",choices=("nll-forward-dimensions",),default="nll-forward-dimensions");ap.add_argument("--parent-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute();assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"));parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 root.mkdir(parents=True,mode=0o700);P,source,client=parent(ns,parent_ns,root,E,a.parent_restored)
 variants=[a.variant];assert set(E["variants"])=={"nll-forward-dimensions"};result={}
 for variant in variants:
  C,proof=prepare_variant(ns,root,variant,E,source,client);result[variant]={"source":proof}
  if a.build_native:result[variant]["cold"]=cold(ns,root,variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else ""),"variants":result,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
