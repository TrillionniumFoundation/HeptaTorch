import ast,collections,copy,difflib,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 inputs[str(p)]=dict(path=str(p),**pin(b),physical=ph);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def members(root):
 root=Path(root);return {p.relative_to(root).as_posix():read(p)for p in sorted(root.rglob("*"))if p.is_file()}
def change(before,edits):
 x=before
 for e in edits:
  a=e["before"].encode();b=e["after"].encode();assert a!=b and x.count(a)==1,(a[:100],x.count(a));x=x.replace(a,b,1)
 after=x
 for e in reversed(edits):
  a=e["before"].encode();b=e["after"].encode();assert x.count(b)==1;x=x.replace(b,a,1)
 assert x==before
 return after
def line_edits(a,b):
 ed=[dict(before=a.decode(),after=b.decode())];assert change(a,ed)==b;return ed

import subprocess,time
def bind_stateful_source(reader,source_pin,candidate,client,limits):
 U=json.loads(reader(source_pin["path"],source_pin));assert U["status"]=="PASS_SOURCE_ONLY"and U["schema"]=="heptatorch.cumulative-complex-sum-stateful-sgd.full-source-inverse.r44.v1"and U["summary"]["functions"]==4065 and U["source_external_calls"]==20560 and U["unit_count"]==42
 assert U["complete60_inverse"]and U["whole_function_inverse"]and U["whole_runtime_inverse"]and U["all14_limits_unchanged"]and U["all_other4047_function_bodies_and_owners_unchanged"]and U["all_original_global_exports_retained"]and U["all_original_monolithic_positions_unchanged"]and U["all_unmoved_relative_positions_unchanged"]and U["all13_source_ACK_modules_unchanged"]and U["limits"]==limits
 assert U["changed_functions"]==["sgd_scalar64_command_v1"]and U["owner_moves"]=={"sgd_scalar64_command_v1":{"before":"scan3920v1_28","after":"scan3920v1_24"}}and len(U["new_helpers"])==17 and all(e["owner"]=="scan3920v1_24"for e in U["new_helpers"].values())
 P=json.loads(reader(U["parent_source"]["path"],U["parent_source"]));assert P["status"]=="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE"and P["functions"]==4048 and P["source_external_calls"]==20487 and P["complete60_inverse"]and P["capacity_parent60_inverse"]and P["direct60_inverse"]and P["whole_function_inverse"]and P["all_owner_positions_retained"]and P["original934_positions_retained"]and P["all_exports_and_imports_unchanged"]and P["limits"]==limits
 A=json.loads(reader(P["capacity_parent_source"]["path"],P["capacity_parent_source"]));assert A["status"]=="PASS_SOURCE_ONLY"and A["functions"]==4048 and A["external_calls_after"]==20484 and A["complete60_inverse"]and A["whole_function_inverse"]and A["all_original_owner_positions_unchanged"]and A["all_original_exports_unchanged"]and A["only_new_helper_exports"]and len(A["new_helpers"])==32 and A["all14_limits_unchanged"]
 parent_files={n:{k:v[k]for k in("bytes","sha256")}for n,v in P["source60"].items()};assert U["before"]==parent_files
 for root,expected in((Path(U["physical_reverse60"]),parent_files),(Path(P["source_inverse_directory"]),A["after"])):
  assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected)and len(expected)==60
  for rel,e in expected.items():reader(root/rel,e)
 files=U["after"];candidate=Path(candidate);assert len(files)==60 and {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(files)
 for rel,e in files.items():reader(candidate/rel,e)
 cp=json.loads(reader(U["client14_proof"]["path"],U["client14_proof"]));assert cp["status"]=="PASS_SINGLE_OPTIM_MODULE_EXACT14_INVERSE"and cp["whole14_inverse"]and cp["other13_modules_unchanged"]and cp["changed_modules"]==["heptatorch/optim.py"]and U["client14_changed_modules"]==["heptatorch/optim.py"]and U["all_other13_client_modules_unchanged"]
 previous_cp=json.loads(reader(cp["parent_client14_proof"]["path"],cp["parent_client14_proof"]));assert cp["parent_client14_proof"]==P["client14_proof"]and previous_cp["status"]=="PASS_EXACT14_INVERSE"and previous_cp["whole14_inverse"]
 assert cp["modules_before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in previous_cp["modules"].items()}
 assert set(cp["modules_after"])==set(cp["modules_before"])and len(cp["modules_after"])==14 and [n for n in cp["modules_before"]if cp["modules_before"][n]!=cp["modules_after"][n]]==["heptatorch/optim.py"]
 client=Path(client);assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules_after"])
 for rel,e in cp["modules_after"].items():reader(client/rel,e)
 reader(cp["optimizer_derivation"]["path"],cp["optimizer_derivation"])
 return U,P,cp,files
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));report=dict(status="RUNNING",full_pytorch_rewrite_complete=False)
try:
 P=O/"package";P.mkdir();D=Path(q["donor"]);original={}
 put(O/"CONTROLLER_BEFORE.py",q["previous_controller"].encode());put(O/"CONTROLLER_DERIVATION.json",enc(q["controller_derivation"]))
 assert change(q["previous_controller"].encode(),q["controller_derivation"])==q["controller"].encode()
 for row in q["donor_files"]:
  rel=row["path"];raw=read(D/rel,row);assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"]
  original[rel]=raw;put(P/"original"/rel,raw)
  if rel.startswith("tests/"):put(P/rel,raw)
 oldrun=original["tests/run.py"];newrun=q["runner"].encode();assert change(oldrun,q["runner_edits"])==newrun;compile(newrun,"cumulative_run103.py","exec")
 # This is a newly created, isolated control copy; replace only its outer binding runner.
 (P/"tests/run.py").unlink();put(P/"tests/run.py",newrun)
 oldqual=original["tests/qualify44.py"];newqual=change(oldqual,q["qualifier_edits"]);assert newqual==q["qualifier"].encode();compile(newqual,"cumulative_qualify44.py","exec")
 (P/"tests/qualify44.py").unlink();put(P/"tests/qualify44.py",newqual)
 put(P/"QUALIFIER_DERIVATION.json",enc(dict(before=pin(oldqual),after=pin(newqual),edits=q["qualifier_edits"],whole_program_inverse=True,all44_numeric_lifetime_query_owner_replay_predicates_unchanged=True)))
 C=Path(q["cold_root"]);candidate=C/"candidate";source,parent4,cp,current_files=bind_stateful_source(read,q["source"],candidate,q["client"],q["expected_limits"])
 cold=json.loads(read(q["cold"]["path"],q["cold"]));assert cold["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and cold["external_calls"]==20560 and cold["functions"]==4065 and cold["units"]==42
 cold_report=json.loads(read(cold["cold_report"]["path"],cold["cold_report"]));assert cold_report["status"]=="PASS_ONE_COLD_BUILD"and cold_report["native_compiler_and_linker_processes"]==43 and cold_report["actual_elf_external_calls"]==20560 and cold_report["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]
 actual=members(candidate);assert {k:pin(v)for k,v in actual.items()}==source["after"]and len(actual)==60
 prior_root=Path(source["physical_reverse60"]);prior_bytes=members(prior_root);assert {k:pin(v)for k,v in prior_bytes.items()}==source["before"]and len(prior_bytes)==60
 composition_raw=read(q["composition"]["path"],q["composition"]);m=types.ModuleType("complete_source_binding");m.__file__=q["composition"]["path"];exec(compile(composition_raw,m.__file__,"exec"),m.__dict__)
 c=m.Composition(candidate);prior=m.Composition(prior_root);assert len(c.old)==4065 and len(prior.old)==4048 and len(c.rows)==len(prior.rows)==42 and c.builder.LIMITS==source["limits"]==q["expected_limits"]
 assert set(c.old)-set(prior.old)==set(source["new_helpers"])and set(prior.old)<=set(c.old)
 actual_changed=[name for name in prior.old if c.old[name]!=prior.old[name]];assert actual_changed==["sgd_scalar64_command_v1"]
 actual_moves={n:{"before":prior.ownership[n],"after":c.ownership[n]}for n in prior.old if prior.ownership[n]!=c.ownership[n]};assert actual_moves==source["owner_moves"]
 for name,e in source["new_helpers"].items():assert pin(c.old[name])==e["body"]and c.ownership[name]==e["owner"]=="scan3920v1_24"
 abi=lambda raw:(tuple(re.findall(rb":(readbuf|mutbuf|u64)",raw.split(b" -> ",1)[0])),raw.split(b" -> ",1)[1].split(b" effects",1)[0])
 assert abi(c.old["sgd_scalar64_command_v1"])==abi(prior.old["sgd_scalar64_command_v1"])
 native_derivation={}
 for name in prior.old:
  if name not in actual_changed:assert c.old[name]==prior.old[name]
  else:
   bp=put(P/"native-delta"/(name+".before.hepta"),prior.old[name]);ap=put(P/"native-delta"/(name+".after.hepta"),c.old[name]);ed=line_edits(prior.old[name],c.old[name]);assert change(prior.old[name],ed)==c.old[name];native_derivation[name]=dict(before=bp,after=ap,edits=ed,whole_inverse=True)
 export_proof={};before_global=set();after_global=set()
 for name,(entry,raw,parsed)in c.rows.items():
  oldparsed=prior.rows[name][2];before_global.update(oldparsed["exports"]);after_global.update(parsed["exports"])
  if name not in source["unit_derivations"]:assert raw==prior.rows[name][1]
  else:
   d=source["unit_derivations"][name];assert pin(raw)==d["after"]and pin(prior.rows[name][1])==d["before"]and d["whole_unit_inverse"]
  export_proof[name]=dict(before=oldparsed["exports"],after=parsed["exports"],imports_before={n:repr(v)for n,v in oldparsed["imports"].items()},imports_after={n:repr(v)for n,v in parsed["imports"].items()})
 assert after_global==before_global|set(source["new_helpers"])
 external=sum(sum(target.decode()in parsed["imports"]for target in c.builder.CALL.findall(raw))for entry,raw,parsed in c.rows.values());assert external==20560
 inverse={"four_query_parent":dict(report=q["source"],directory=source["physical_reverse60"],files={n:pin(b)for n,b in prior_bytes.items()},exact_complete60=True)}
 admission=dict(schema="heptatorch.cumulative-stateful-sgd-group.source-admission.r44.v1",status="PASS_SOURCE_ONLY",complete60_inverse=True,whole_function_inverse=True,all_existing_public_ABIs_unchanged=True,exact_declared_owner_and_new_helper_exports=True,original934_positions_retained=parent4["original934_positions_retained"],all4047_other_existing_owner_positions_unchanged=True,whole_runtime_inverse=source["whole_runtime_inverse"],after={k:pin(v)for k,v in actual.items()},external_calls_after=20560,functions=4065,units=42,source_proof=q["source"],inverse_reports=inverse,exports=export_proof,existing_owner_moves=actual_moves,all_owner_moves=actual_moves,added_functions=sorted(source["new_helpers"]),changed_functions=actual_changed,native_derivation=native_derivation,native_executed=False,full_pytorch_rewrite_complete=False)
 ap=put(P/"CUMULATIVE_SOURCE_ADMISSION.json",enc(admission))
 client=Path(q["client"]);front=members(client);assert {k:pin(v)for k,v in front.items()}==cp["modules_after"]
 E=json.loads(original["EXPECTED.json"]);before_expected=copy.deepcopy(E);E["source60"]={k:pin(v)for k,v in actual.items()};E["client14"]={k:pin(v)for k,v in front.items()};E["external_calls"]=20560
 whole=cold["products"]["cold1"]["whole_products"];E["native"]=whole["heptatorch"];E["objects42"]={k:v for k,v in whole.items()if k.endswith(".o")};E["whole_products"]=whole
 assert len(E["objects42"])==42 and E["limits"]==c.builder.LIMITS
 assert E["native"]["sha256"]==q["expected_native_sha256"]
 put(P/"CUMULATIVE_EXPECTED.json",enc(E))
 inverse_expected=copy.deepcopy(E);inverse_expected.pop("whole_products")
 for k in("source60","client14","external_calls","native","objects42"):inverse_expected[k]=before_expected[k]
 assert inverse_expected==before_expected
 expected_text_edit=[dict(before=original["EXPECTED.json"].decode(),after=enc(E).decode())];assert change(original["EXPECTED.json"],expected_text_edit)==enc(E)
 put(P/"RUNNER_DERIVATION.json",enc(dict(status="PASS_COMPLETE_OUTER_BINDING_INVERSE",before=pin(oldrun),after=pin(newrun),edits=q["runner_edits"],whole_inverse_exact=True,expected_before=before_expected,expected_after=E,expected_changed_keys=["source60","client14","external_calls","native","objects42","whole_products"],expected_whole_inverse=True,expected_text_edits=expected_text_edit,original_workers_and_plans_and_all_comparisons_unchanged=True)))
 put(P/"README.md",b"Same original group44, protocol43 and original16 on the cumulative Copy/group image. The original published capsule is preserved verbatim under original/. Only outer source/native/client bindings change; full program/index inverses are recorded.\n")
 I=json.loads(original["QUALIFICATION_INPUTS.json"]);oldI=copy.deepcopy(I);I["files"]={p:pin(b)for p,b in members(P).items()};ip=put(P/"QUALIFICATION_INPUTS.json",enc(I))
 for rel,b in original.items():
  assert read(P/"original"/rel)==b
  if rel.startswith("tests/")and rel not in("tests/run.py","tests/qualify44.py"):assert read(P/rel)==b
 put(O/"PREPARED.json",enc(dict(status="PASS_ORIGINAL103_BINDINGS_ONLY",package=str(P),inputs=ip,source_admission=ap,source=q["source"],cold=q["cold"],image=E["native"],client14=E["client14"],original_qualification_index=oldI,source_original_files=len(original),all_workers_oracles_plans_unchanged=True)))
 argv=["/usr/bin/python3","-I","-S","-B",str(P/"tests/run.py"),"--cold",str(C),"--client",str(client),"--output",str(O/"actual"),"--inputs-sha256",ip["sha256"]]
 request=put(O/"EXECUTION.json",enc(dict(argv=argv,timeout_seconds=600,automatic_retry=False)))
 start=time.monotonic()
 with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:
  process=subprocess.run(argv,stdout=so,stderr=se,timeout=600);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 receipt=put(O/"PROCESS.json",enc(dict(exit_code=process.returncode,seconds=time.monotonic()-start,stdout=dict(path=str(O/"stdout"),**pin(read(O/"stdout"))),stderr=dict(path=str(O/"stderr"),**pin(read(O/"stderr"))),automatic_retry=False)))
 assert process.returncode==0,read(O/"stderr").decode()[-4000:]
 result=json.loads(read(O/"actual/REPORT.json"));assert result["status"]=="PASS_F64_GROUP_PUBLIC103"and result["count"]==result["passed"]==103 and result["actual_atomic_rejection_checks"]==94 and result["all_actual_103_lifetime_and_independent_wire_owner_replay"]and result["all_bound_inputs_bytes_and_nine_fields_unchanged"]
 for p,row in inputs.items():assert pin(Path(p).read_bytes())=={k:row[k]for k in("bytes","sha256")}and row["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}
 report.update(status="PASS_SAME_IMAGE_ORIGINAL_GROUP103",count=103,passed=103,rejections=94,actual=dict(path=str(O/"actual/REPORT.json"),**pin(read(O/"actual/REPORT.json"))),package=str(P),inputs=ip,source=q["source"],cold=q["cold"],image=E["native"],client14=E["client14"],process=receipt,original_program_inverse=True,all_inputs_unchanged=True)
except BaseException as e:report.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,error=report.get("error"),actual=report.get("actual"))),flush=True);sys.exit(0 if report["status"].startswith("PASS")else 2)
