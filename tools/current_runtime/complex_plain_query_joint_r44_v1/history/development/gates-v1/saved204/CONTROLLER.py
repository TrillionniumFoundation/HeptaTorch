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
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));r=dict(status="RUNNING",schema="heptatorch.cumulative-copy-saved204.r43.v1")
try:
 S=json.loads(read(q["parent_source"]["path"],q["parent_source"]));assert S["status"]=="PASS_COMPLETE_SOURCE_AND_DUAL60_INVERSE"and S["functions"]==4016 and S["source_external_calls"]==31102 and S["original934_positions_retained"]
 for row in S["source60"].values():read(row["path"],row)
 for row in S["dual_inverses"].values():
  inv=json.loads(read(row["path"],row));assert inv["status"]=="PASS_EXACT_ALL60_INVERSE"and len(inv["files"])==60
 T=json.loads(read(q["source"]["path"],q["source"]));assert T["status"]=="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE"and T["functions"]==4048 and T["source_external_calls"]==20487 and T["complete60_inverse"]and T["capacity_parent60_inverse"]and T["direct60_inverse"]and T["whole_function_inverse"]and T["all_owner_positions_retained"]and T["original934_positions_retained"]and T["all_exports_and_imports_unchanged"]
 capacity_lineage=json.loads(read(q["capacity_source"]["path"],q["capacity_source"]));assert T["capacity_parent_source"]==q["capacity_source"]and capacity_lineage["status"]=="PASS_SOURCE_ONLY"and capacity_lineage["functions"]==4048 and capacity_lineage["external_calls_after"]==20484 and capacity_lineage["complete60_inverse"]and capacity_lineage["whole_function_inverse"]and capacity_lineage["all_original_owner_positions_unchanged"]and capacity_lineage["all_original_exports_unchanged"]and capacity_lineage["only_new_helper_exports"]and len(capacity_lineage["new_helpers"])==32 and capacity_lineage["all14_limits_unchanged"]and T["limits"]==q["expected_limits"]
 inverse_root=Path(T["source_inverse_directory"]);assert {p.relative_to(inverse_root).as_posix()for p in inverse_root.rglob("*")if p.is_file()}==set(capacity_lineage["after"])
 for rel,e in capacity_lineage["after"].items():read(inverse_root/rel,e)
 source_files={n:{k:v[k]for k in("bytes","sha256")}for n,v in T["source60"].items()}
 assert capacity_lineage["before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in S["source60"].items()}
 candidate=Path(q["candidate"]);assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(source_files)and len(source_files)==60
 for rel,row in source_files.items():read(candidate/rel,row)
 C=json.loads(read(q["cold"]["path"],q["cold"]));assert C["status"]=="PASS_ONE_COLD_BUILD"and C["native_compiler_and_linker_processes"]==43 and C["actual_elf_external_calls"]==20487
 product=C["products"]["cold1"];image=Path(product["directory"])/"heptatorch";ip=product["whole_products"]["heptatorch"];read(image,ip)
 cp=json.loads(read(S["client14_proof"]["path"],S["client14_proof"]));assert cp["status"]=="PASS_EXACT14_INVERSE"and cp["whole14_inverse"]and len(cp["modules"])==14
 for row in cp["modules"].values():read(row["path"],row)
 client=Path(q["client"]);assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 for name,row in cp["modules"].items():read(client/name,row)
 clientpins={Path(n).name:{k:v[k]for k in("bytes","sha256")}for n,v in cp["modules"].items()};assert len(clientpins)==14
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
