import hashlib,json,os,pathlib,stat,sys,types
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,index):
 root=pathlib.Path(root);assert sorted(p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file())==sorted(index)
 return {n:read(root/n,e)for n,e in index.items()}
put("PREPARE.py",q["program"].encode());put("REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
put("SOURCE_GENERATION_HISTORY.json",enc(q["source_generation_history"]))
S=json.loads(read(q["source"]["path"],q["source"]));T=pathlib.Path(q["source"]["path"]).parent
assert (S["functions"],S["unit_count"],S["source_files"],S["external_calls_after"])==(4328,64,82,q["expected_external_calls"])
assert all(S[n]for n in("complete80_parent_inverse","complete14_client_inverse","whole_function_inverse","all_existing_owners_unchanged","all_existing_ABIs_preserved","all14limits_unchanged"))
C=tree(S["candidate"],S["after"]);CL=tree(S["client14"],S["client_after"]);P=json.loads(read(S["parent"]["path"],S["parent"]))
B=tree(P["candidate"],P["after"]);PL=tree(P["client14"],P["client_after"]);assert len(B)==80 and len(CL)==14 and [n for n in PL if CL[n]!=PL[n]]==["heptatorch/_tensor.py"]
assert S["complete13_client_unchanged"]and not S["complete14_client_unchanged"]
assert tree(S["reverse_parent"],S["before"])==B and tree(S["reverse_client"],S["client_before"])==PL
for label,spec in S["donors"].items():
 donor=json.loads(read(spec["path"],spec));inverse=S["donor_inverses"][label]
 assert tree(inverse["source"],donor["after"])==tree(donor["candidate"],donor["after"])
 assert tree(inverse["client14"],donor["client_after"])==tree(donor["client14"],donor["client_after"])
previous=json.loads(read(S["previous_composition"]["path"],S["previous_composition"]));inv=S["previous_composition_inverse"]
assert tree(inv["source"],previous["after"])==tree(previous["candidate"],previous["after"]) and tree(inv["client14"],previous["client_after"])==tree(previous["client14"],previous["client_after"])
bp=pathlib.Path(P["candidate"])/"tools/current_runtime/build.py";bm=types.ModuleType("builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
rn="tools/current_runtime/source/runtime.hepta";defs=bm.parse_source(C[rn])["definitions"];old=bm.parse_source(B[rn])["definitions"];rev=C[rn]
for n,row in S["new_functions"].items():
 b=read(row["body"]["path"],row["body"]);assert defs[n]==b and n not in old and rev.count(b)==1;rev=rev.replace(b,b"",1)
for n,row in S["changed_functions"].items():
 before=read(row["before"]["path"],row["before"]);after=read(row["after"]["path"],row["after"]);assert old[n]==before and defs[n]==after and rev.count(after)==1;rev=rev.replace(after,before,1)
assert rev==B[rn] and set(defs)==set(old)|set(S["new_functions"])
for n in set(old)-set(S["changed_functions"]):assert old[n]==defs[n]
cold=json.loads(read(q["cold"]["path"],q["cold"]));assert cold["status"]=="PASS_NATIVE_BUILD_ONLY"and cold["source"]==q["source"]and(cold["functions"],cold["units"],cold["processes"],cold["external_calls"])==(4328,64,65,q["expected_external_calls"])
for authority in(q["source_authority"],q["cold_authority"]):assert authority["exit_code"]==0 and authority["output_complete"]and authority["output_durable"]and authority["terminal_publication_confirmed"]
read(cold["native"]["path"],cold["native"]);read(cold["build"]["path"],cold["build"])
driver=read(q["driver"]["path"],q["driver"]);dp=put("frozen_observer_qualification_v2.py",driver);assert pin(driver)==dict(bytes=6447,sha256="27f7cace1071156d8f2db28b57453f517d1e08a958a21cdc8d10fb7065ed728d")
binding=dict(schema="heptatorch.hardswish.combined-program-binding.r46.v1",client14=S["client14"],after=S["client_after"],native=cold["native"],native_source=q["source"],cold=q["cold"],full80_source_and14_client_inverse_verified=True,precision_numeric_cast_donors=S["donors"],complete13_client_unchanged=True,complete14_client_unchanged=False,client_changed=S["client_changed"],complete_donor_inverses=True,complete82_source_bound=True,complete65_cold_bound=True,source_authority=q["source_authority"],cold_authority=q["cold_authority"],native_behavior_qualified=False,stopped_geometry_task_resumed=False)
bindp=put("PROGRAM_INPUTS.json",enc(binding));requests={};inverse={}
for name,desc in q["original_requests"].items():
 oldraw=read(desc["path"],desc);original=json.loads(oldraw);new=json.loads(oldraw);new["source"]=bindp;new["output"]=q["actual_outputs"][name]
 ref=original["controls"]["reference"];rb=read(q["reference_copies"][name]["path"],q["reference_copies"][name]);assert pin(rb)=={k:ref[k]for k in("bytes","sha256")};rp=put("restored/"+name+"-REFERENCE.json",rb);new["controls"]["reference"]["path"]=rp["path"]
 assert not pathlib.Path(new["output"]).exists();undo=json.loads(json.dumps(new));undo["source"]=original["source"];undo["output"]=original["output"];undo["controls"]["reference"]["path"]=ref["path"];assert undo==original
 for v in new["controls"].values():read(v["path"],v)
 read(original["comparator"]["path"],original["comparator"])
 for v in original["owner_dependencies"]:read(v["path"],v)
 requests[name]=put("requests/"+name+".json",enc(new));inverse[name]=dict(original=desc,original_bytes=put("original-requests/"+name+".json",oldraw),changes=["source","output","controls.reference.path"],complete_request_inverse=True,controls_identical=True,comparator_identical=True,original_driver_unchanged=True)
for path,e in list(watch.items()):read(path,e)
ip=put("ALL_INPUTS.json",enc(watch));rp=put("REPORT.json",enc(dict(status="PASS_SOURCE_AND_BINDING_ONLY",source=q["source"],cold=q["cold"],program=bindp,driver=dp,requests=requests,inverses=inverse,all_inputs=ip,numerical_execution_not_yet_performed=True)))
print(json.dumps(dict(report=rp,program=bindp,driver=dp,requests=requests)),flush=True)
