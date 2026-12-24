import copy,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(path=str(p),**pin(b),physical=ph);assert str(p)not in watched or watched[str(p)]==row;watched[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def edit(raw,es):
 x=raw
 for e in es:
  a,b=e["before"].encode(),e["after"].encode();assert x.count(a)==e["count"];x=x.replace(a,b)
 final=x
 for e in reversed(es):
  a,b=e["before"].encode(),e["after"].encode();assert x.count(b)==e["count"];x=x.replace(b,a)
 assert x==raw;return final
def bind_stateful_baseline(reader,source_pin,candidate,client,limits):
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

def bind_final29bee_source(reader,source_pin,candidate,client,limits):
 import types
 H=json.loads(reader(q["training_handoff"]["path"],q["training_handoff"]))
 assert H["schema"]=="heptatorch.f64.training-dag.whole-function-handoff.r45.v1" and H["status"]=="PASS_WHOLE_FUNCTIONS_AND_ACTUAL_TRAINING8"
 assert H["functions"]==4065 and H["units"]==42 and H["external_calls"]==20555 and H["all_ABIs_owners_imports_exports_positions_unchanged"] and H["all_other_functions_unchanged"]
 assert H["candidate"]==str(candidate) and H["active_client14"]==str(client) and H["base"]==q["baseline_source"] and H["final"]==source_pin and len(H["patches"])==10
 U,P,cp,basefiles=bind_stateful_baseline(reader,q["baseline_source"],q["baseline_candidate"],client,limits)
 V=json.loads(reader(source_pin["path"],source_pin));assert V["status"]=="PASS_SOURCE_ONLY" and V["functions"]==4065 and V["unit_count"]==42 and V["external_calls_after"]==20555 and V["complete60_inverse"] and V["whole_runtime_inverse"] and V["all_ABIs_imports_exports_owners_positions_unchanged"] and V["all_other_function_bodies_unchanged"] and V["limits"]==limits
 files=H["final_source60"];assert files==V["after"] and H["base_source60"]==basefiles and len(files)==60
 candidate=Path(candidate);assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(files)
 actual={rel:reader(candidate/rel,e)for rel,e in files.items()};previous={rel:reader(Path(q["baseline_candidate"])/rel,e)for rel,e in basefiles.items()}
 comp=types.ModuleType("exact_current_source_composition");comp.__file__=q["composition"]["path"];exec(compile(reader(comp.__file__,q["composition"]),comp.__file__,"exec"),comp.__dict__)
 c=comp.Composition(candidate);base=comp.Composition(q["baseline_candidate"])
 assert c.builder.LIMITS==base.builder.LIMITS==limits and len(c.old)==len(base.old)==4065 and list(c.old)==list(base.old) and c.ownership==base.ownership and len(c.rows)==len(base.rows)==42
 changed={n for n in base.old if base.old[n]!=c.old[n]};assert changed==set(H["patches"])
 for name,pp in H["patches"].items():
  before=reader(pp["before"]["path"],pp["before"]);after=reader(pp["after"]["path"],pp["after"])
  assert base.old[name]==before and c.old[name]==after
  assert before.split(b" {",1)[0].split(b"\n",1)[0]==after.split(b" {",1)[0].split(b"\n",1)[0]
 for name in c.rows:
  bp=base.rows[name][2];ap=c.rows[name][2]
  assert list(ap["definitions"])==list(bp["definitions"]) and ap["exports"]==bp["exports"] and ap["imports"]==bp["imports"]
 inverse={};unit_derivations={}
 for rel,raw in actual.items():
  restored=raw
  if rel.endswith(".hepta"):
   for name,pp in H["patches"].items():
    after=c.old[name];before=base.old[name]
    if after in restored:
     assert restored.count(after)==1;restored=restored.replace(after,before,1)
   assert restored==previous[rel],rel
  elif rel.endswith("/manifest.json"):
   cm=json.loads(raw);bm=json.loads(previous[rel]);normalized=copy.deepcopy(cm)
   assert set(cm)==set(bm) and set(cm["runtime"])==set(bm["runtime"]) and cm["runtime"]["path"]==bm["runtime"]["path"]
   normalized["name"]=bm["name"];normalized["runtime"]=bm["runtime"]
   assert len(cm["units"])==len(bm["units"])==42
   for ca,ba in zip(normalized["units"],bm["units"]):
    assert set(ca)==set(ba);ca["sha256"]=ba["sha256"]
   assert normalized==bm
   restored=previous[rel]
  else:assert raw==previous[rel],rel
  inverse[rel]=dict(bytes=len(restored),sha256=hashlib.sha256(restored).hexdigest())
  if "/source/units/" in rel and raw!=previous[rel]:unit_derivations[Path(rel).stem]=dict(before=basefiles[rel],after=files[rel],whole_unit_inverse=True)
 assert inverse==basefiles
 ext=sum(sum(t.decode()in parsed["imports"]for t in c.builder.CALL.findall(raw))for entry,raw,parsed in c.rows.values());assert ext==20555
 R=json.loads(reader(q["root_cold_report"]["path"],q["root_cold_report"]));assert R["status"]=="PASS_NATIVE_F64_MATMUL_DAG_OPERANDS_COLD_BUILD" and R["native"]==H["native"] and R["functions"]==4065 and R["units"]==42 and R["native_processes"]==43 and R["actual_external_calls"]==20555 and R["all_inputs_bytes_and_nine_fields_unchanged"]
 for path,row in R["inputs"].items():
  reader(path,row);assert row["physical"]=={k:str(getattr(Path(path).lstat(),k))for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
 authority=json.loads(reader(q["root_cold_authority"]["path"],q["root_cold_authority"]));assert authority["job_id"]=="1a2a46f85cb-d253-1552c" and authority["state"]=="succeeded" and authority["exit_code"]==0 and authority["output_complete"] and authority["output_durable"] and authority["terminal_publication_confirmed"] and not authority["timed_out"] and not authority["cancelled"]
 S=dict(V);S.update(after=files,before=basefiles,physical_reverse60=q["baseline_candidate"],source_external_calls=20555,client14_proof=U["client14_proof"],new_helpers={},owner_moves={},changed_functions=sorted(changed),unit_derivations=unit_derivations,whole_function_inverse=True,training_handoff=q["training_handoff"],baseline_source=q["baseline_source"],complete60_inverse=True)
 return S,P,cp,files
def bind_stateful_source(reader,source_pin,candidate,client,limits):
 import types
 m=types.ModuleType("fixed_source6_saved_binding");m.__file__=q["current_binding"]["path"];exec(compile(reader(m.__file__,q["current_binding"]),m.__file__,"exec"),m.__dict__)
 return m.saved(reader,q,source_pin,candidate,client,limits)

put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));r=dict(status="RUNNING",schema="heptatorch.cumulative-copy-saved204.r43.v1")
try:
 previous_saved=json.loads(read(q["parent_source"]["path"],q["parent_source"]));assert previous_saved["status"]=="PASS_COMPLETE_SOURCE_AND_DUAL60_INVERSE"and previous_saved["functions"]==4016 and previous_saved["source_external_calls"]==31102 and previous_saved["original934_positions_retained"]
 for row in previous_saved["source60"].values():read(row["path"],row)
 for row in previous_saved["dual_inverses"].values():
  inv=json.loads(read(row["path"],row));assert inv["status"]=="PASS_EXACT_ALL60_INVERSE"and len(inv["files"])==60
 S,parent4,proof,source_files=bind_stateful_source(read,q["source"],q["candidate"],q["client"],q["expected_limits"])
 capacity=json.loads(read(parent4["capacity_parent_source"]["path"],parent4["capacity_parent_source"]));assert capacity["before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in previous_saved["source60"].items()}
 candidate=Path(q["candidate"]);client=Path(q["client"])
 C=json.loads(read(q["cold"]["path"],q["cold"]));assert C["status"]=="PASS_PUBLIC_COLD50_REBOUND"and C["native_compiler_and_linker_processes"]==50 and C["actual_elf_external_calls"]==21866 and C["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]
 product=C["products"]["cold1"];image=Path(product["directory"])/"heptatorch";ip=product["whole_products"]["heptatorch"];read(image,ip)
 clientpins={Path(n).name:{k:v[k]for k in("bytes","sha256")}for n,v in proof["modules_after"].items()};assert len(clientpins)==14
 P=Path(q["payload"]);M=json.loads(read(q["members"]["path"],q["members"]));original={n:read(P/n,p)for n,p in M.items()};assert {p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(M)
 changed=dict(original);derivations=[]
 expected=json.loads(original["expected.json"]);oldexpected=copy.deepcopy(expected);expected["image"]=ip;assert {k:v for k,v in expected.items()if k!="image"}=={k:v for k,v in oldexpected.items()if k!="image"};changed["expected.json"]=enc(expected)
 run=edit(original["run_controls.py"],q["runner_edits"]);compile(run,"run_controls.py","exec");changed["run_controls.py"]=run
 derivations.append(dict(path="run_controls.py",edits=q["runner_edits"],all_original204_comparisons_unchanged=True))
 for phase in expected["phase_order"]:
  pref="phases/"+phase+"/";old=original[pref+"controller.py"];new=edit(old,q["child_edits"]);compile(new,pref+"controller.py","exec");changed[pref+"controller.py"]=new
  template=json.loads(original[pref+"template.json"]);assert template["controller"].encode()==old and template["program"].encode()==original[pref+"probe.py"]and len(template["client_pins"])==13
  derived=copy.deepcopy(template);derived.update(controller=new.decode(),client_pins=clientpins,image_pin=ip)
  assert derived["program"]==template["program"]and derived["cases"]==template["cases"]and derived["derivation"]==template["derivation"]and derived["reference"]==template["reference"]
  reverse=copy.deepcopy(derived)
  for k in("controller","client_pins","image_pin"):reverse[k]=template[k]
  assert reverse==template and enc(reverse)==original[pref+"template.json"]
  changed[pref+"template.json"]=enc(derived);derivations.append(dict(path=pref+"controller.py",edits=q["child_edits"],only_source_and_real_cold_admission_changed=True));derivations.append(dict(path=pref+"template.json",before=template,after=derived,changed_keys=["controller","client_pins","image_pin"],whole_inverse=True))
 oldproto=json.loads(original["protocol36/REQUEST.json"]);newproto=copy.deepcopy(oldproto);newproto["image_sha256"]=ip["sha256"];changed["protocol36/REQUEST.json"]=enc(newproto)
 assert {k:v for k,v in oldproto.items()if k!="image_sha256"}=={k:v for k,v in newproto.items()if k!="image_sha256"}
 assert changed["protocol36/probe.py"]==original["protocol36/probe.py"]
 allowed={"run_controls.py","expected.json","protocol36/REQUEST.json"}|{f"phases/{name}/{leaf}"for name in expected["phase_order"]for leaf in("controller.py","template.json")}
 assert {n for n in original if original[n]!=changed[n]}==allowed and set(original)==set(changed)
 for n,b in original.items():put(O/"original_payload"/n,b)
 for n,b in changed.items():put(O/"payload"/n,b)
 inverse={n:(original[n]if n in allowed else b)for n,b in changed.items()};assert inverse==original
 for n,b in inverse.items():assert pin(b)==M[n]
 proof=put(O/"BINDING_DERIVATION.json",enc(dict(status="PASS_COMPLETE_PAYLOAD_INVERSE_AND_EXACT14_SOURCE_BINDING",before=M,after={n:pin(b)for n,b in changed.items()},changed=sorted(allowed),derivations=derivations,expected_before=oldexpected,expected_after=expected,protocol_request_before=oldproto,protocol_request_after=newproto,complete_inverse=True,all_probe_reference_cases_comparisons_lifetime_fullowner_wire_unchanged=True,client14_proof=S["client14_proof"],original_client13_retained_as_history=True)))
 req=dict(payload=str(O/"payload"),cold=str(q["cold_root"]),output=str(O/"actual"),source_report=q["source"],cold_report=q["cold"],candidate=str(candidate),client=str(client),image=str(image))
 put(O/"run-request.json",enc(req));start=time.monotonic()
 with(O/"run.stdout").open("xb")as so,(O/"run.stderr").open("xb")as se:p=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(O/"payload/run_controls.py")],input=enc(req),stdout=so,stderr=se,timeout=2400)
 process=put(O/"PROCESS.json",enc(dict(exit_code=p.returncode,seconds=time.monotonic()-start,stdout=pin(read(O/"run.stdout")),stderr=pin(read(O/"run.stderr")))));ar=O/"actual/REPORT.json";actual=json.loads(read(ar))
 assert p.returncode==0 and actual["status"]=="PASS_ALL204_SAVED_COPY_CONTROLS"and actual["passed"]==204 and actual["saved_error_text_parity"]and actual["failed57_raw_and_base_pointer_rollback"]==24,actual
 assert len(actual["phases"])==7 and sum(x["cases"]for x in actual["phases"])==168 and actual["protocol"]["passed"]==36
 for phase in actual["phases"]:assert phase["passed"]==phase["cases"]and not phase["failed"]and phase["all_lifetime_and_full_wire_owner_replay"]
 for p,row in watched.items():assert pin(Path(p).read_bytes())=={k:row[k]for k in("bytes","sha256")}and row["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}
 r.update(status="PASS_CUMULATIVE_SAME_IMAGE204_AND_EXACT14_CLIENT",cases=204,passed=204,torch_cases=168,protocol_controls=36,actual=dict(path=str(ar),**pin(ar.read_bytes())),source=q["source"],cold=q["cold"],image=dict(path=str(image),**ip),client14_proof=S["client14_proof"],binding=proof,process=process,all168_lifetime_owner_wire_pass=True,all24_failed57_raw_and_pointer_rollback=True,all_inputs_nine_fields_unchanged=True,full_pytorch_rewrite_complete=False,inputs=watched)
except BaseException as e:r.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=rp,error=r.get("error"),cases=r.get("cases"),passed=r.get("passed"),actual=r.get("actual"))),flush=True);sys.exit(0 if r["status"].startswith("PASS")else 2)
