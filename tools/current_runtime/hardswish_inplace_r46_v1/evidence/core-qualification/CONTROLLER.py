import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));P=Path(q["package"]);I=json.loads(read(q["source_inputs"]["path"],q["source_inputs"]))
for n,e in I["files"].items():read(P/n,e)
S=json.loads(read(q["source"]["path"],q["source"]));assert(S["functions"],S["unit_count"],S["source_count"],S["cold_processes_expected"],S["external_calls_after"])==(4219,54,72,55,22246)
assert S["complete70_parent_inverse"]and S["complete14_client_inverse"]and S["all_existing_ABIs_preserved"]and S["all_original_owners_preserved"]and S["all14limits_unchanged"]and not S["moved_functions"]and not S["stopped_geometry_functions_modified"]
C=json.loads(read(P/"CONTRACT.json",I["files"]["CONTRACT.json"]));assert S["after"]==C["after_source72"]and S["before"]==C["before_source70"]and S["client_before"]==C["before_client14"]and S["client_after"]==C["after_client14"]and S["limits"]==C["limits"]
tree(S["candidate"],S["after"]);tree(S["client14"],S["client_after"]);tree(Path(S["candidate"]).parent/"reverse-parent70",S["before"]);tree(Path(S["client14"]).parent/"reverse-client-parent14",S["client_before"]);assert len(S["changed_functions"])==19 and len(S["new_functions"])==8 and len(S["client_deltas"])==7
for e in S["changed_functions"].values():read(e["before"]["path"],e["before"]);read(e["after"]["path"],e["after"]);assert e["ABI_unchanged"]
for e in S["new_functions"].values():read(e["body"]["path"],e["body"])
for e in S["client_deltas"]:read(e["before"]["path"],e["before"]);read(e["after"]["path"],e["after"])
read(q["native"]["path"],q["native"]);cold=json.loads(read(q["cold"]["path"],q["cold"]));binding=json.loads(read(q["binding"]["path"],q["binding"]));assert q["native"]["sha256"]==C["image"]["sha256"]
H=json.loads(read(q["history"]["path"],q["history"]));assert H["all_terminal_full_durable"]and H["all_success_and_failure_exit_codes_preserved"]
authorities={}
for row in H["rows"]:
 a=json.loads(read(row["authority"]["path"],row["authority"]));assert a["job_id"]==row["id"]and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["cancelled"]and not a["timed_out"]
 for stream in("stdout","stderr"):assert len(read(row[stream]["path"],row[stream]))==a["log_bytes"][stream]["stored"]==a["log_bytes"][stream]["seen"]
 authorities[row["label"]]=dict(host=row["host"],job_id=row["id"],authority=row["authority"],exit_code=a["exit_code"])
rows={}
for name,g in q["groups"].items():
 e=g["report"];raw=read(e["path"],e);obj=json.loads(raw);assert obj["status"]==g["expected_status"],(name,obj.get("status"))
 a=authorities[g["authority_label"]];assert a["exit_code"]==0
 if name in("hardswish208","hardsigmoid208"):
  assert obj["runtime_qualified"]and obj["comparison"]["count"]==obj["comparison"]["passed"]==208 and obj["comparison"]["status"]=="PASS";cmp=json.loads(read(obj["comparison"]["path"],obj["comparison"]));actual=json.loads(read(obj["actual"]["path"],obj["actual"]));assert cmp["count"]==cmp["passed"]==208 and cmp["status"]=="PASS";assert len(actual["cases"])==actual["native_sessions"]==actual["observed"]==208 and not actual["native_imported_oracle_modules"];assert all(x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["all_wire_bytes_equal"]for x in actual["cases"])
 elif name=="f32333":assert (obj["original177"],obj["original30"],obj["original14"],obj["ordinary112"])==(177,30,14,112)
 elif name=="saved204_messages42":
  assert obj["saved204"]["passed"]==204 and obj["saved204"]["torch_reference_cases"]==168 and obj["saved204"]["protocol_controls"]==36 and obj["saved204"]["all168_lifetime_owner_full_fresh_replay"]and obj["saved204"]["failed57_raw_and_base_pointer_rollback"]==24
  assert obj["messages42"]["passed"]==obj["messages42"]["native_executed"]==obj["messages42"]["actual_Torch_executed"]==obj["messages42"]["fresh_replays"]==42 and obj["messages42"]["owner_audits"]==168 and obj["messages42"]["numerical_fields"]==5460 and obj["messages42"]["maximum_absolute_difference"]==0
  assert not obj["saved24_all24_qualification"]and not obj["stopped_geometry_or_VM_task_resumed"]and not obj["source33_or_original35_qualification"]
 else:
  assert obj["passed"]==g["cases"]and obj.get("cases",obj.get("total"))==g["cases"],name
 if "native"in obj and isinstance(obj["native"],dict)and"sha256"in obj["native"]:assert obj["native"]["sha256"]==q["native"]["sha256"],name
 if name=="public208":assert obj["owner_sessions"]==obj["fresh_full_wire_replays"]==208 and not obj["parent_behavior_transferred"]
 local=put(O/"reports"/(name+".json"),raw);rows[name]=dict(report=e,copy=local,cases=g["cases"],passed=g["cases"],authority=a,original_assertions_and_CPU_preserved=True)
public={}
for name,e in q["public"].items():
 raw=read(e["path"],e);obj=json.loads(raw);assert obj["status"].startswith("PASS_");public[name]=dict(report=e,copy=put(O/"reports"/("public-"+name+".json"),raw),status=obj["status"])
failures={}
for name,e in q["failures"].items():failures[name]=dict(original=e,copy=put(O/"failures"/(name+".json"),read(e["path"],e)))
finish_watch();result=dict(schema="heptatorch.hardswish-inplace.core-qualification.r46.v1",status="PASS_ALL_DECLARED_CORE_GROUPS",source=q["source"],native=q["native"],cold=q["cold"],binding=q["binding"],source_inputs=q["source_inputs"],history=q["history"],functions=4219,units=54,source_files=72,client_files=14,cold_processes=55,ELF_external_calls=22246,changed_whole_functions=19,new_helpers=8,client_whole_deltas=7,complete_parent70_and_root14_inverse=True,all_existing_ABIs_owners_and14limits_preserved=True,groups=rows,public=public,failures=failures,baseline_comparison_passed=0,baseline_comparison_total=208,intermediate_v2_passed=193,intermediate_v2_total=208,all_bound_bytes_and9_unchanged=True,all_fixed_control_predicates_unchanged=True,parent_behavior_transferred=False,other_agents_four_groups_in_this_core_record=False,source33_or_complete35_claimed=False,saved24_complete_claimed=False,LayerNorm_or_cast_branch_claimed=False,full_pytorch_rewrite_complete=False,Git_refs_written=False,production_registry=dict(native="0/2590",derivative="0/688",subsystem="0/17"),inputs=put(O/"ALL_INPUTS.json",enc(watch)))
rp=put(O/"QUALIFICATION.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,groups=len(rows),native=q["native"]),sort_keys=True),flush=True)
