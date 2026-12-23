import hashlib,json,os,re,stat,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/leaf_view_low_high_rebase_joint_r45_v1_r2";S=R/"build/source-leaf-view-low-high-joint-r45-v1-r3";O=R/"build/source-leaf-view-low-high-rebase-joint-r45-v1-r2";data=json.load(sys.stdin)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def nine(p):
 st=p.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;return[st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_uid,st.st_gid,st.st_size,st.st_mtime_ns,st.st_ctime_ns]
watch={}
def read(p,expected=None):
 n=nine(p);b=p.read_bytes();assert nine(p)==n
 if expected:assert pin(b)==expected,str(p)
 watch[str(p)]=(b,n);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return pin(b)
def save(p,v):return put(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
assert not P.exists()and not O.exists();P.mkdir(mode=0o700)
oldg=read(R/"tools/current_runtime/f64_leaf_view_rebase_r45_v1_r4/generate.py");assert oldg==data["generator_before"].encode();newg=oldg
for e in data["generator_edits"]:
 a,b=e["before"].encode(),e["after"].encode();assert newg.count(a)==1;newg=newg.replace(a,b,1)
assert newg==data["generator"].encode();inverse=newg
for e in reversed(data["generator_edits"]):
 a,b=e["before"].encode(),e["after"].encode();assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
assert inverse==oldg
put(P/"generator-before.py",oldg);put(P/"generate.py",newg);put(P/"prepare.py",data["prepare"].encode())
save(P/"GENERATOR_DERIVATION.json",{"original":pin(oldg),"derived":pin(newg),"changes":data["generator_edits"],"whole_exact_forward_and_inverse":True})
runtime=read(S/"tools/current_runtime/source/runtime.hepta",{"bytes":13390219,"sha256":"e87ac9217210d98bc07d036e276d7392036c2fca6595b77588eabc36aea9d367"})
mr=read(S/"tools/current_runtime/source/manifest.json",{"bytes":8178,"sha256":"2293ae5b5f2405d16280458f1cc755d5f8801c82ac172282433bdc443673aa7e"})
defs={re.match(rb"fn (\w+)\(",b).group(1).decode():b for b in re.findall(rb"(?m)^fn [^\n]+\n.*?^end\n",runtime,re.S)};assert len(defs)==4014
manifest=json.loads(mr);owners={}
br=read(S/"tools/current_runtime/build.py",{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
B=types.ModuleType("original_fixed_module_parser");B.__file__=str(S/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
for entry in manifest["units"]:
 raw=read(S/"tools/current_runtime/source"/entry["path"]);assert pin(raw)["sha256"]==entry["sha256"]
 if entry["name"]in B.SUPPORT:continue
 part=B.parse_source(raw,unit=True)
 for name in part["definitions"]:
  assert name not in owners;owners[name]=entry["name"]
assert set(owners)==set(defs)
changed=sorted(data["changes"]);added=sorted(data["helpers"]);rows={};target=dict(defs);changes=[]
assert changed==["f64cloneview_parent_v1","f64history_view_valid_v1","f64mmad2806_clone_valid","f64permview_relation_v1","f64permview_valid_v1","publicinspect_lookup_v1","publicinspect_typed_body_v1","to_view_refresh"]
new_owners={n:owners["f64permview_relation_v1"]for n in added}
for name in changed:
 item=data["changes"][name];ob=defs[name];assert ob==item["before"]["text"].encode()and len(ob)==item["before"]["bytes"]
 if "sha256"in item["before"]:assert pin(ob)["sha256"]==item["before"]["sha256"]
 nb=ob
 for a,b in item["edits"]:
  a,b=a.encode(),b.encode();assert nb.count(a)==1;nb=nb.replace(a,b,1)
 assert nb==item["after"].encode();inverse=nb
 for a,b in reversed(item["edits"]):
  a,b=a.encode(),b.encode();assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
 assert inverse==ob
 rows[name]={"before":{**put(P/"patch/before"/(name+".hepta"),ob),"path":"patch/before/"+name+".hepta"},"after":{**put(P/"patch/after"/(name+".hepta"),nb),"path":"patch/after/"+name+".hepta"},"owner":owners[name]}
 target[name]=nb;changes.append({"name":name,"before":pin(ob),"after":pin(nb),"edits":item["edits"],"whole_inverse":True})
for name in added:
 assert name not in defs;nb=data["helpers"][name].encode();assert nb.startswith(("fn "+name+"(").encode())and nb.endswith(b"end\n")
 rows[name]={"before":None,"after":{**put(P/"patch/after"/(name+".hepta"),nb),"path":"patch/after/"+name+".hepta"},"owner":new_owners[name]};target[name]=nb
header=runtime[:runtime.index(next(iter(defs.values())))];candidate=header+b"".join(target[n]for n in target)
assert list(target)[-5:]==added and target["f64ad_geometry"]==defs["f64ad_geometry"]and target["f64history_geometry_v1"]==defs["f64history_geometry_v1"]
save(P/"FUNCTION_DERIVATION.json",{"complete_changed_bodies":changes,"original_global_geometry_bodies_unchanged":True,"new_helpers":{n:pin(target[n])for n in added}})
save(P/"PATCH.json",{"basis_runtime_sha256":pin(runtime)["sha256"],"basis_manifest_sha256":pin(mr)["sha256"],"changed_functions":changed,"added_functions":added,"functions":rows,"moves":data["moves"],"new_owners":new_owners,"expected_target_runtime":pin(candidate),"expected_functions":4019,"scope":"Compose strict low-rank F64 private history/rebase and full acyclic root census onto the qualified joint19 low/high leaf-view basis. Three shared public-query/refresh functions use exact reversible hunks. New full cold build and same-image native qualification required.","leaf_view_geometry":{"basis":"r45 owner r3","parent_requires_full_leafview_validation":True,"shared_storage_and_version_checked_by_complete_to_view_base_node":True,"child_and_parent_address_subset_loop_unchanged":True,"all_old_geometry_paths_preserved":True,"no_unconditional_admission":True,"native_memory_write_injection":False}})
capacity=R/"build/clone-valid-field-prefix-capacity-r45-v2";capindex=read(capacity/"TRANSFER_MANIFEST.json",{"bytes":2179,"sha256":"804cb1366688d8c50c4e036977b5d88c9640e60f8a9ea0ef9ec5797f3afca8b0"});put(P/"capacity/TRANSFER_MANIFEST.json",capindex)
for rel,expected in json.loads(capindex)["files"].items():
 assert Path(rel).name==rel;put(P/"capacity"/rel,read(capacity/rel,expected))
save(P/"SUPERSEDED_FIRST_ROOT_HELPER_DERIVATION.json",data["root_helper_derivation"])
layout=R/"build/rebase-capacity-layout-audit-r45-v1"
for rel,expected in data["layout_files"].items():
 assert Path(rel).name==rel;put(P/"layout"/rel,read(layout/rel,expected))
moved="scanad3845_previous_ranknmmad3128_audit_f64";assert pin(defs[moved])=={"bytes":538,"sha256":"54af12b46dc9ad68d0ca8bdd9b639fe4d2541a5525c1d9645dacb770da0e78d1"}and target[moved]==defs[moved]and owners[moved]=="scan3920v1_04"
assert data["moves"]=={"scanad3845_previous_ranknmmad3128_audit_f64":{"after":"scan3920v1_05","before":"scan3920v1_04"},"dview_trim_preserve":{"before":"scan3920v1_01","after":"scan3920v1_14"},"native_incoming_preserve_prepare":{"before":"scan3920v1_01","after":"scan3920v1_14"},"sd_expand_gradient_layout":{"before":"scan3920v1_01","after":"scan3920v1_02"},"sd_validate_metadata":{"before":"scan3920v1_01","after":"scan3920v1_02"}}
strict=R/"build/rebase-untracked-owning-leaf-split-r45-v2"
for rel,expected in data["strict_proof_files"].items():
 assert not Path(rel).is_absolute()and ".."not in Path(rel).parts
 put(P/"strict-root"/rel,read(strict/rel,expected))
for n,row in data["strict_handoff"]["functions"].items():
 assert target[n]==read(strict/row["after"]["path"],{k:row["after"][k]for k in("bytes","sha256")})
agent_candidate=read(strict/"candidate-runtime.hepta",data["strict_handoff"]["candidate_runtime"])
agent_defs={re.match(rb"fn (\w+)\(",b).group(1).decode():b for b in re.findall(rb"(?m)^fn [^\n]+\n.*?^end\n",agent_candidate,re.S)}
shared=set(data["shared_functions"])
assert shared=={"publicinspect_lookup_v1","publicinspect_typed_body_v1","to_view_refresh"}
for n in set(changed+added)-shared:assert agent_defs[n]==target[n]
assert {n for n in defs if target[n]!=defs[n]}==set(changed)
for n in shared:
 assert data["changes"][n]["before"]["text"].encode()==defs[n]
assert len(target)==4019
save(P/"SHARED_FUNCTION_HUNK_COMPOSITION.json",{"shared_functions":data["shared_functions"],"all_root_nonshared_changed_and_added_bodies_match_independent_candidate":True,"all_other_joint19_whole_bodies_unchanged":True,"each_shared_full_hunk_forward_and_inverse_verified":True,"shared_lookup_order":"Retain full high-rank route; low-rank full root admission only on its existing fallback; original creation/version rejection remains."})
save(P/"STRICT_ROOT_COMPOSITION.json",{"complete_root_nonshared_function_bodies_match_independent_4007_candidate":True,"candidate_order":list(target),"independent_candidate_order":list(agent_defs),"runtime":pin(candidate),"independent_runtime":pin(agent_candidate),"added_helpers":added,"moved_unchanged_bodies":{n:pin(defs[n])for n in data["moves"]},"source_interpreter_controls85":True,"native_runtime_qualified":False})
for n,row in data["strict_handoff"]["owner_moves"].items():
 assert owners[n]==row["before"]and target[n]==defs[n]and pin(defs[n])=={k:row[k]for k in("bytes","sha256")}
save(P/"WHOLE_MOVE_DERIVATION.json",{"body":pin(defs[moved]),"before_and_after_bytes_identical":True,"move":data["moves"],"all_other_original_owners_preserved_by_generator":True})
phase=P/"generation-supervision";phase.mkdir(mode=0o700)
sp=R/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";sb=read(sp,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"});M=types.ModuleType("leafview_children_generation_supervisor");M.__file__=str(sp);exec(compile(sb,str(sp),"exec"),M.__dict__)
argv=[sys.executable,"-I","-S","-B",str(P/"generate.py"),"--basis",str(S),"--output",str(O),"--package-output",str(P/"static")]
save(phase/"invocation.json",{"argv":argv,"timeout_seconds":300});os.chdir(phase)
with(phase/"stdout").open("xb")as out,(phase/"stderr").open("xb")as err:receipt=M.supervise(argv,out,err,300)
save(phase/"supervision.json",receipt)
assert receipt["timed_out"]is False and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
for path,(raw,n)in watch.items():assert Path(path).read_bytes()==raw and nine(Path(path))==n
rp=save(P/"PREPARE_REPORT.json",{"status":"PASS_SOURCE_GENERATION"if receipt["exit_code"]==0 else"SOURCE_GENERATION_FAILURE_PRESERVED","expected_target_runtime":pin(candidate),"original_inputs_unchanged":True,"inputs":{p:{**pin(b),"physical9":n}for p,(b,n)in watch.items()},"generator_forward_inverse":True,"changed_bodies_forward_inverse":True,"new_owners":new_owners,"global_geometry_unchanged":True,"exit_code":receipt["exit_code"]})
print((phase/"stdout").read_text());print((phase/"stderr").read_text(),file=sys.stderr);print(json.dumps({"exit_code":receipt["exit_code"],"report":rp,"new_owners":new_owners}),flush=True);raise SystemExit(receipt["exit_code"])
