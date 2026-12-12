#!/usr/bin/env python3
"""Explicit1433 source/build and unchanged fixed-reference admission.
The original1409 local/reference verifier is retained as source provenance only.
"""
import ast,difflib,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;B=HERE.parents[3]
OLD=HERE.with_name("rankn_i64_dims_reduce_qualification_v3")
OLD_CONTRACT="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef"
OLD_ADMIT="c08b6b4151e7ad7f006240b412d672b08bbd5d9fe4bbc00a7a338c0d86910717"
SOURCE="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
SOURCE_CONTRACT="a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a"
NATIVE="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
BUILD="4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea"
D=B/"rankn152-singleton-copy1433-draft-v1/native-build-recovery-v3"
OBS_SHA="519576b0560600e3a3cb604a536720b44586a1190113f579e9620c56c828f48f"
REF_REPORT="cc283851f888156d663c6fb35c9343a6fe936788e0d10293cb9dc0eb9afd03d8"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load_original():
 raw=(OLD/"admit.py").read_bytes();need(sha(raw)==OLD_ADMIT,"complete original source/reference verifier")
 spec=importlib.util.spec_from_file_location("finite1433_original_dims152_admit",OLD/"admit.py")
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(raw,str(OLD/"admit.py"),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
BASE=load_original()
read=BASE.read;module=BASE.module;file_digest=BASE.file_digest;finish_inputs=BASE.finish_inputs
def body(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 need(len(nodes)==1,"one complete Python definition "+name)
 return ast.get_source_segment(text,nodes[0])
def verify_contract(c):
 need(type(c)is dict and c["schema"]=="heptatorch.singleton1433.finite99-source-contract.v1","explicit finite contract")
 need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1433,
  units=27,build_sha256=BUILD,native_sha256=NATIVE),"exact current candidate identity")
 need(c["original_reference_cases"]==135318 and c["original_selected_cases"]==96 and c["supplemental_cases"]==3
  and c["native_cases"]==99 and c["protocol_refusals"]==117 and c["late_failure_transactions"]==8
  and c["snapshot_fields"]==17 and c["native_processes"]==100,"all explicit denominators")
 need(c["original_producer_contract_sha256"]==OLD_CONTRACT
  and c["original_reference_observations_sha256"]==OBS_SHA
  and c["supplemental_reference_observations_sha256"]=="5423c4f58078177c9e29083945add45df4ed57b4fe637768938ce33289ab3abd"
  and c["original_selected_raw_sha256"]=="010806e5b84c31a445242e7482c8afe9159852b0cc5047f80bc731469a9b9a66",
  "unchanged complete selected references")
 need(c["native_timeout_seconds"]==c["pure_timeout_seconds"]==1800 and c["cpu_quota_percent"]==200
  and c["memory_max_bytes"]==4294967296 and c["session_timeout_seconds"]==120,"fixed finite execution budgets")
 need(c["native_qualification_transferred"]is c["full135318_native_qualified"]is c["OOM_qualified"]is False
  and c["all_original_gate_functions_byteidentical"]is True and c["authority_outside_native_record"]is True,
  "explicit unqualified domains and complete unchanged gate")
 return True
def verify_derivation(derivation,ledger):
 need(derivation["schema"]=="heptatorch.singleton1433.finite99-whole-module-inverse.v1","complete inverse schema")
 need(set(derivation["changed_modules"])=={"admit.py","qualify.py","read_record.py","evidence.py"},"exact changed complete modules")
 for name,row in derivation["changed_modules"].items():
  before=read(row["before_path"],row["before_sha256"],ledger)
  after=read(HERE/name,row["after_sha256"],ledger)
  need(len(before)==row["before_bytes"]and len(after)==row["after_bytes"],"complete inverse lengths")
  need("".join(difflib.restore(row["ndiff"],1)).encode()==before
   and "".join(difflib.restore(row["ndiff"],2)).encode()==after,"complete original/new module inverse "+name)
 for name,row in derivation["byteidentical_files"].items():
  before=read(row["before_path"],row["sha256"],ledger);after=read(HERE/name,row["sha256"],ledger)
  need(before==after and len(before)==row["bytes"],"whole unchanged source "+name)
 for item in derivation["preserved_functions"]:
  before=read(item["before_path"],item["before_sha256"],ledger).decode()
  after=read(HERE/item["after_name"],item["after_sha256"],ledger).decode()
  need(body(before,item["function"])==body(after,item["function"]),"whole preserved function "+item["function"])
 model=read(derivation["selection_model"]["path"],derivation["selection_model"]["sha256"],ledger).decode()
 selected=read(HERE/"selection.py",derivation["selection_module_sha256"],ledger).decode()
 for name in("need","sha","meta","read","select_rows"):
  need(body(model,name)==body(selected,name),"original complete selection/helper "+name)
 supplement=derivation["supplement_block"]
 need(model.count(supplement)==1 and selected.count(supplement)==1,"complete actual three-reference binding block retained")
 return True
def verify_local(expected):
 ledger={};c=json.loads(read(HERE/"source-contract.json",expected,ledger));verify_contract(c)
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
  ==set(c["local_inputs"])|{"source-contract.json"},"complete finite source census")
 for name,row in c["local_inputs"].items():
  data=read(HERE/name,row["sha256"],ledger)
  need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],"full source bytes/mode "+name)
 deriv=json.loads(read(HERE/"derivation.json",c["local_inputs"]["derivation.json"]["sha256"],ledger))
 verify_derivation(deriv,ledger)
 old,prior=BASE.verify_local(OLD_CONTRACT)
 for path,row in prior.items():
  need(path not in ledger or ledger[path]==row,"old source not rebound");ledger[path]=row
 prior_pure=module(HERE.with_name("rankn_i64_dims_reduce_pure_v5")/"read_record.py",
  "finite1433_original_complete_pure_source","f99bd65a696899cc29770054f84fb0a1d44687864c824f99475beefee23f7312",ledger)
 need(c["original_pure_contract_sha256"]=="d2b37fd48762a5f05d3af592a6b7c6b77eeb282188e955b2440475c731e975d4","complete frozen pure source ancestry")
 pure_contract=prior_pure.verify_sources(c["original_pure_contract_sha256"])
 read(prior_pure.HERE/"source-contract.json",c["original_pure_contract_sha256"],ledger)
 for name,row in pure_contract["local_inputs"].items():
  raw=read(prior_pure.HERE/name,row["sha256"],ledger);need(len(raw)==row["bytes"],"every original pure source input")
 need(c["original_gate_sha256"]==old["local_inputs"]["gate.py"]["sha256"]=="63911ae068ddfae1272c15b14cafdee9582ca982dd693cae8bac5cab3e8e4df0",
  "entire original17-field numeric/Owner/protocol gate")
 return c,ledger
def admit(expected):
 c,ledger=verify_local(expected)
 current=module(HERE/"current_admit.py","finite1433_current_source_cold",c["local_inputs"]["current_admit.py"]["sha256"],ledger)
 profile,current_inputs=current.admit()
 need(profile["source_sha256"]==SOURCE and profile["native_sha256"]==NATIVE and profile["functions"]==1433,
  "current own source/cold proof")
 for path,row in current_inputs.items():
  raw=read(path,row["sha256"],ledger);need(len(raw)==row["bytes"],"every actual current admission input")
 return profile,ledger,c
def reference_binding(c,ledger):
 old,prior=BASE.verify_local(OLD_CONTRACT)
 for path,row in prior.items():
  need(path not in ledger or ledger[path]==row,"original reference sources immutable");ledger[path]=row
 original,recipes,fixed=BASE.reference_binding(old,ledger)
 selection=module(HERE/"selection.py","finite1433_exact_selected_references",c["local_inputs"]["selection.py"]["sha256"],ledger)
 selected,proof=selection.select_all()
 chosen={row["row"]["spec"]["index"]:row["row"]for row in selected[:96]};seen=set();count=0
 for group in BASE.reference_groups(fixed):
  for row in group:
   count+=1;index=row["spec"]["index"]
   if index in chosen:need(row==chosen[index],"entire selected record matches original validated stream");seen.add(index)
 need(count==135318 and seen==set(chosen)and len(seen)==96,"all original135318 provenance, exactly96 selected")
 supplement_root=B/"rankn152-singleton-three-fixed-reference-v1"
 actual={p.relative_to(supplement_root).as_posix()for p in supplement_root.rglob("*")if p.is_file()}
 need(actual==set(c["supplement_reference_files"]),"whole supplemental reference evidence census")
 for name,row in c["supplement_reference_files"].items():
  path=supplement_root/name;record=file_digest(path,row["sha256"],row["bytes"])
  need(record["mode"]==row["mode"]and(str(path)not in ledger or ledger[str(path)]==record),"full supplemental bytes/modes")
  ledger[str(path)]=record
 source_inputs=json.loads(read(supplement_root/"source-input-manifest.json",ledger=ledger))
 for path,row in source_inputs.items():
  captured=read(supplement_root/row["snapshot"],row["sha256"],ledger)
  need(len(captured)==row["bytes"]and captured==read(path,row["sha256"],ledger)
   and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"every actual supplemental captured/current source")
 capsule=json.loads(read(supplement_root/"reference-capsule/reference-inputs.json",ledger=ledger))
 need(capsule["observed"]["version"]=="2.15.0+cpu"
  and capsule["observed"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
  and capsule["checks"]==proof["supplemental_reference"]["custody"]["original_eleven_checks"]
  and capsule["full_installation_provenance_verified"]is True,"independent supplemental fixed-wheel full custody")
 for path,row in selection.WATCH.items():
  record=file_digest(path,row["sha256"],row["bytes"])
  need(str(path)not in ledger or ledger[str(path)]==record,"full selected source input identity");ledger[str(path)]=record
 return dict(schema="heptatorch.singleton1433.finite99-reference-binding.v1",original_reference=original,
  **proof),recipes,selected
