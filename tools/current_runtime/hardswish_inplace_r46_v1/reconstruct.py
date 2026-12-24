#!/usr/bin/env python3
"""Reconstruct native in-place Hardswish from the exact public Hardsigmoid source and merged client."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,struct,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row

import time,traceback


def norm(e):return{k:e[k]for k in("bytes","sha256")}
def ref(p):return dict(path=str(p),**pin(read(p)))
def payload(record):
 encoded=read(P/record["file"],record["encoded"]);raw=zlib.decompress(base64.b64decode(encoded,validate=True));assert pin(raw)==record["raw"];return raw
def exact_tree(root,expected):
 assert members(root)==sorted(expected),str(root)
 for n,e in expected.items():read(root/n,e)
ap=argparse.ArgumentParser(allow_abbrev=False)
for name in("parent","merged-client-package","parent-native","output"):ap.add_argument("--"+name,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256")
a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));read(pathlib.Path(sys.executable).resolve(),C["native_python"]);parent=pathlib.Path(a.parent).absolute();merged_package=pathlib.Path(a.merged_client_package).absolute();parent_native=pathlib.Path(a.parent_native).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,parent,merged_package));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.hardswish-inplace.public-source72.r46.v1",status="RUNNING",native_executed=False,parent_behavior_transferred=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
try:
 prior_raw=read(P/"transform/PARENT.private.json",C["parent_private"]);prior=json.loads(prior_raw);private=json.loads(read(P/"transform/SOURCE_PROOF.private.json",C["private_source"]));merge_raw=read(P/"transform/CLIENT_PARENT.private.json",C["client_parent_private"]);merge_private=json.loads(merge_raw)
 assert(prior["functions"],prior["unit_count"],prior["source_count"],prior["external_calls_after"])==(4211,52,70,22154)
 parent_source=parent/"generated/SOURCE_PROOF.json";ps=json.loads(read(parent_source))
 assert ps["schema"]=="heptatorch.hardsigmoid-inplace.native-source.r46.v1"and ps["status"]=="PASS_SOURCE_ONLY"and pathlib.Path(ps["candidate"])==parent/"generated/candidate"and pathlib.Path(ps["client14"])==parent/"generated/client14"
 assert ps["after"]==prior["after"]==C["before_source70"]and ps["client_after"]==prior["client_after"]==C["hardsigmoid_client14"]
 assert ps["before"]==prior["before"]and ps["client_before"]==prior["client_before"]and ps["ownership"]==prior["ownership"]and ps["limits"]==prior["limits"]==C["limits"]
 assert ps["complete67_parent_inverse"]and ps["complete14_client_inverse"]and ps["all_existing_ABIs_preserved"]and ps["all_original_owners_preserved"]and ps["all14limits_unchanged"]and not ps["moved_functions"]
 for root,expected in((pathlib.Path(ps["candidate"]),C["before_source70"]),(pathlib.Path(ps["client14"]),C["hardsigmoid_client14"]),(parent/"generated/reverse-parent67",prior["before"]),(parent/"generated/reverse-client-parent14",prior["client_before"])):exact_tree(root,expected)
 pm=types.ModuleType("public_hardsigmoid_parent_composition");pm.__file__=str(P/"source/composition.py");exec(compile(read(pm.__file__,C["composition"]),pm.__file__,"exec"),pm.__dict__);pm.Composition.bind=lambda self,path,e=None:read(path,e)
 pc=pm.Composition(ps["candidate"]);pb=pm.Composition(parent/"generated/reverse-parent67")
 assert len(pc.old)==4211 and len(pb.old)==4195 and len(pc.rows)==52 and len(pb.rows)==49 and pc.ownership==prior["ownership"]and pc.builder.LIMITS==pb.builder.LIMITS==C["limits"]
 assert set(pc.old)-set(pb.old)==set(prior["new_functions"])and not(set(pb.old)-set(pc.old))and len(prior["new_functions"])==16
 changed_parent={n for n in pb.old if pc.old[n]!=pb.old[n]};assert changed_parent==set(prior["changed_functions"])and len(changed_parent)==15
 rd=dict(pc.old)
 for n in prior["new_functions"]:assert pin(pc.old[n])==norm(prior["new_functions"][n]["body"]);del rd[n]
 for n in pb.old:
  assert pc.ownership[n]==pb.ownership[n]and pc.builder.signature(pc.builder.HEADER.match(pc.old[n]))==pb.builder.signature(pb.builder.HEADER.match(pb.old[n]))
  if n in changed_parent:
   assert pin(pb.old[n])==norm(prior["changed_functions"][n]["before"])and pin(pc.old[n])==norm(prior["changed_functions"][n]["after"]);rd[n]=pb.old[n]
 assert rd==pb.old and list(rd)==list(pb.old)
 read(parent_native,C["parent_dependency"]["native"])
 rebound=copy.deepcopy(prior);rebound["candidate"]=ps["candidate"];rebound["client14"]=ps["client14"];inverse=copy.deepcopy(rebound)
 for key in("candidate","client14"):inverse[key]=prior[key]
 assert enc(inverse)==prior_raw
 pp=put(O/"inputs/PARENT.rebound.json",enc(rebound));read(pp["path"],pp);put(O/"inputs/PARENT_REBINDING.json",enc(dict(original=C["parent_private"],actual_public_source=ref(parent_source),parent4211_whole_function_inverse_independently_recomputed=True,changed_fields=["candidate","client14"],whole_file_inverse_exact=True)))
 mi=dependency(merged_package,"INPUTS.json",C["merged_public_dependency"]["inputs"],True)
 assert read(merged_package/"source/merge.json")==merge_raw
 common=types.ModuleType("common");common.__file__=str(merged_package/"common.py");sys.modules["common"]=common;exec(compile(read(common.__file__,mi["files"]["common.py"]),common.__file__,"exec"),common.__dict__)
 materializer=types.ModuleType("root_client_materializer");materializer.__file__=str(merged_package/"materialize.py");exec(compile(read(materializer.__file__,mi["files"]["materialize.py"]),materializer.__file__,"exec"),materializer.__dict__)
 mp=materializer.materialize(merged_package,pathlib.Path(ps["client14"]),O/"inputs/root-client-materialized",parent_native);pubmerge=json.loads(read(mp["path"],mp))
 assert pubmerge["status"]=="PASS_COMPLETE_CLIENT14_SOURCE_MERGE"and pubmerge["complete_parent_inverse"]and pubmerge["all_three_complete_component_deltas_commute"]and pubmerge["byte_identical_to_original_root_client14"]and not pubmerge["native_execution_performed"]
 assert norm(pubmerge["source_proof"])==C["client_parent_private"]and {n:norm(e)for n,e in pubmerge["after"].items()}==C["before_client14"]and {n:norm(e)for n,e in pubmerge["before"].items()}==C["hardsigmoid_client14"]
 for path,e in common.watch.items():read(path,e);assert watch[path]["physical"]==e["physical"]
 exact_tree(pathlib.Path(pubmerge["client14"]),C["before_client14"])
 rm=copy.deepcopy(merge_private);rm["client14"]=pubmerge["client14"];rm["before"]=pubmerge["before"];rm["after"]=pubmerge["after"];rm["native"]=pubmerge["native"];rm["component_proofs"]["hardsigmoid"]=pp;rm["input_snapshot"]=copy.deepcopy(watch)
 invm=copy.deepcopy(rm)
 for key in("client14","before","after","native","component_proofs","input_snapshot"):invm[key]=merge_private[key]
 assert enc(invm)==merge_raw
 mr=put(O/"inputs/CLIENT_PARENT.rebound.json",enc(rm));put(O/"inputs/CLIENT_PARENT_REBINDING.json",enc(dict(original=C["client_parent_private"],actual_public_materialization=mp,complete14_bytes_equal=True,all_component_AST_and_full_inverse_reexecuted=True,changed_fields=["client14","before.paths","after.paths","native.path","component_proofs.hardsigmoid","input_snapshot"],whole_file_inverse_exact=True,new_physical_input_snapshot_measured=True)))
 original=read(P/"source/REQUEST.private.json",C["generator_request"]);before=json.loads(original);q=copy.deepcopy(before);q["output"]=str(O/"generated");q["parent"]=pp;q["client_parent"]=mr;q["base_native"]=pubmerge["native"];q["composition"]=dict(path=str(P/"source/composition.py"),**C["composition"])
 for label,row in C["consumed_payloads"].items():
  raw=payload(row);record=put(O/"inputs/consumed"/(label+".json"),raw)
  if label.startswith("failure-"):q["previous_failure"][label[len("failure-"):]]={**q["previous_failure"][label[len("failure-"):]],**record}
  else:q[label]={**q[label],**record}
 q["program"]=read(P/"source/GENERATE.py",C["generator_program"]).decode();inverse=copy.deepcopy(q);inverse.pop("program")
 for key in("output","parent","client_parent","base_native","composition","controls","reference","baseline","previous_failure"):inverse[key]=before[key]
 assert enc(inverse)==original and q["modules"]==before["modules"]and q["client"]==before["client"]
 put(O/"inputs/GENERATOR_REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));put(O/"inputs/REQUEST_REBINDING.json",enc(dict(original=C["generator_request"],changed_fields=["output","parent","client_parent","base_native.path","composition.path","controls.path","reference.path","baseline.path","previous_failure.*.path"],whole_request_inverse_exact=True,all_generator_native_and_client_bodies_unchanged=True)))
 assert set(q["modules"])=={"emit.py","generate.py"};q["modules"]={name:q["modules"][name]for name in("emit.py","generate.py")};transport=(json.dumps(q,sort_keys=False,indent=2,allow_nan=False)+"\n").encode();put(O/"inputs/GENERATOR_STDIN.json",transport)
 argv=[sys.executable,"-I","-B","-S",str(P/"source/GENERATE.py")];start=time.monotonic();p=subprocess.run(argv,input=transport,capture_output=True,timeout=240)
 process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"generator.stdout",p.stdout),stderr=put(O/"generator.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"GENERATOR_PROCESS.json",enc(process));assert p.returncode==0 and not p.stderr,p.stderr.decode(errors="replace")
 sr=O/"generated/SOURCE_PROOF.json";raw=read(sr);s=json.loads(raw);assert s["status"]=="PASS_SOURCE_ONLY"and(s["functions"],s["unit_count"],s["source_count"],s["cold_processes_expected"],s["external_calls_after"])==(4219,54,72,55,22246)
 assert s["before"]==C["before_source70"]and s["after"]==C["after_source72"]and s["client_before"]==C["before_client14"]and s["client_after"]==C["after_client14"]
 assert s["ownership"]==private["ownership"]and s["limits"]==C["limits"]and not s["moved_functions"]and len(s["changed_functions"])==19 and len(s["new_functions"])==8 and len(s["client_deltas"])==7
 for key in("complete70_parent_inverse","complete14_client_inverse","all_existing_ABIs_preserved","all_original_owners_preserved","all14limits_unchanged"):assert s[key]is True
 for name,row in C["changed_functions"].items():
  d=s["changed_functions"][name];assert d["owner"]==row["owner"]and d["ABI_unchanged"]
  for side in("before","after"):assert read(d[side]["path"],d[side])==read(P/row[side]["file"],row[side])
 for name,row in C["new_functions"].items():
  d=s["new_functions"][name];assert d["owner"]==row["owner"];assert read(d["body"]["path"],d["body"])==read(P/row["body"]["file"],row["body"])
 for d,row in zip(s["client_deltas"],C["client_deltas"]):
  assert d["module"]==row["module"]and d["label"]==row["label"]
  for side in("before","after"):assert read(d[side]["path"],d[side])==read(P/row[side]["file"],row[side])
 for name,expected in(("candidate",C["after_source72"]),("client14",C["after_client14"]),("reverse-parent70",C["before_source70"]),("reverse-client-parent14",C["before_client14"])):exact_tree(O/"generated"/name,expected)
 stable();result.update(status="PASS_PUBLIC_SOURCE72_PARENT70_ROOT14_INVERSE",source=ref(sr),candidate=s["candidate"],client14=s["client14"],parent_source=ref(parent_source),parent4211_whole_function_inverse_independently_recomputed=True,merged_client_source=mp,generator_process=process,counts=C["counts"],complete70_parent_and_root14_client_inverse=True,all_existing_ABIs_and_owners_preserved=True,all14limits_unchanged=True,original_generator_and_all_whole_function_bodies_unchanged=True,all_bound_bytes_and_nine_fields_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,source=result.get("source"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
