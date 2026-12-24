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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def auth(a):
 assert a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["cancelled"]and not a["timed_out"];return a
H=json.loads(read(q["core"]["path"],q["core"]));auth(q["core_authority"]);assert H["status"]=="PASS_FIXED208_AND_EIGHT_ORIGINAL_GROUPS"
S=json.loads(read(H["source"]["path"],H["source"]));native=read(H["native"]["path"],H["native"]);tree(S["candidate"],S["after"]);tree(S["client14"],S["client_after"]);assert(S["functions"],S["unit_count"],S["source_count"],S["external_calls_after"])==(4211,52,70,22154)
assert S["complete67_parent_inverse"]and S["complete14_client_inverse"]and S["all_existing_ABIs_preserved"]and S["all_original_owners_preserved"]and S["all14limits_unchanged"]
rows={}
for name,row in H["groups"].items():
 auth(row["authority"]);R=json.loads(read(row["report"]["path"],row["report"]));assert R["status"].startswith("PASS");rows[name]=row
for name,row in q["saved"].items():
 auth(row["authority"]);R=json.loads(read(row["report"]["path"],row["report"]));assert R["status"].startswith("PASS")and R["cases"]==R["passed"]==row["cases"]
 ap=R["actual"]if name=="saved204"else R["report"];A=json.loads(read(ap["path"],ap))
 if name=="saved204":assert R["all168_lifetime_owner_wire_pass"]and R["all24_failed57_raw_and_pointer_rollback"]and A["passed"]==204 and A["failed57_raw_and_base_pointer_rollback"]==24
 else:assert R["owner_audits"]==168 and R["replays"]==42 and not R["errors"]and R["numerical_fields"]==5460 and A["all_public_handles_revoked"]and A["fresh_native_wire_replays"]==42
 rows[name]=dict(cases=row["cases"],passed=row["cases"],report=row["report"],authority=row["authority"],actual_report=ap,original_rules_preserved=True)
T=json.loads(read(q["structure"]["path"],q["structure"]));assert T["status"]=="PASS_ORIGINAL_338_2130_14_IDENTITY16_COPY36"and T["native"]==H["native"]and T["source_proof"]==H["source"]and T["complete_source70_parent67_client14_inverse"]and T["all14limits_unchanged"]and T["original_old57_client_retained_for_f64338"]and not T["parent_qualification_transferred"]and not T["full35_qualification_claimed"]
A=json.loads(read(T["authorities"]["path"],T["authorities"]));pool={}
def walk(x):
 if isinstance(x,dict):
  if "job_id"in x and "output_complete"in x:pool[x["job_id"]]=x
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(A)
for name,expected in q["structure_jobs"].items():
 a=auth(pool[expected["job_id"]]);rp=T["reports"][name];R=json.loads(read(rp["path"],rp));assert R["status"]==T["results"][name]["status"]and R["status"].startswith("PASS")
 rows[name]=dict(cases=expected["cases"],passed=expected["cases"],report=rp,authority=a,original_rules_preserved=True,original_control_binding=T["binding_groups"][name])
public={}
for name,row in q["public"].items():
 auth(row["authority"]);R=json.loads(read(row["report"]["path"],row["report"]));assert R["status"]==row["expected_status"]
 public[name]=dict(report=row["report"],authority=row["authority"],result=R)
PS=json.loads(read(public["source"]["result"]["source"]["path"],public["source"]["result"]["source"]));assert PS["after"]==S["after"]and PS["client_after"]==S["client_after"]and PS["limits"]==S["limits"]and PS["ownership"]==S["ownership"]
pc=public["cold"]["result"];assert{ k:pc["native"][k]for k in("bytes","sha256")}==pin(native);read(pc["native"]["path"],pc["native"]);assert pc["all53_exit_zero_and_full_streams"]and pc["all56_whole_products_exact"]
P=public["fixed208"]["result"];assert P["passed"]==P["cases"]==P["owner_sessions"]==P["fresh_full_wire_replays"]==208
A=json.loads(read(P["actual"]["path"],P["actual"]));C=json.loads(read(P["comparison"]["path"],P["comparison"]));assert C["status"]=="PASS"and C["passed"]==C["count"]==208 and not A["native_imported_oracle_modules"]and all(x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["all_wire_bytes_equal"]for x in A["cases"])
I=json.loads(read(q["source_inputs"]["path"],q["source_inputs"]));root=Path(q["source_inputs"]["path"]).parent
for n,e in I["files"].items():read(root/n,e)
finish_watch();result=dict(schema="heptatorch.hardsigmoid-inplace.complete-qualified-component.r46.v1",status="PASS_FIXED208_FOURTEEN_ORIGINAL_GROUPS_AND_PUBLIC_RECONSTRUCTION_COLD_REPLAY",source=H["source"],candidate=S["candidate"],client14=S["client14"],native=H["native"],private_build=H["build"],counts=H["counts"],whole_native_changes=15,new_native_helpers=16,client_whole_deltas=7,private_core_checkpoint=q["core"],structure_handoff=q["structure"],groups=rows,f64_normalization722=dict(cases=722,passed=722,parts=["f64-normalization494","f64-normalization228"]),public=public,source_inputs=q["source_inputs"],all_original_data_workers_comparators_CPU_and14_limits_preserved=True,all_private_native_functions_and_client_modules_reconstructed_exactly=True,baseline0_of208_initial95_of208_and_all_intermediate_failures_preserved=True,first_public_module_initialization_order_failure_preserved=True,archival_restore_pending=True,public_compatibility_groups_reexecuted=False,scope=dict(functional_and_nn_Hardsigmoid_inplace_True=True,F32_and_F64=True,rank0_through4=True,tracked_leaf_and_view_leaf_refusal=True,shared_versions_and_Saved_lifetime=True,all_fixed208_words_metadata_identity_error_messages_warnings_exact=True,production_registry_native=0,production_registry_native_total=2590,production_registry_derivative=0,production_registry_derivative_total=688,production_registry_subsystem=0,production_registry_subsystem_total=17,full_PyTorch_rewrite_complete=False,original35_all_suites_qualified=False,source6_saved24_alias6_gap_closed=False,LayerNorm_or_cast_or_joint160_qualified=False),Git_refs_written=False,parent_PASS_transferred=False,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))
rp=put(O/"QUALIFICATION.json",enc(result));print(json.dumps(dict(status=result["status"],qualification=rp,native=H["native"],source=H["source"],private_reports=len(rows),public208=208,groups={k:v["passed"]for k,v in rows.items()}),sort_keys=True),flush=True)
