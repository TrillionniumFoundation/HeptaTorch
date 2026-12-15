"""Bind all four complete Saved-domain supplements and every original input."""
import hashlib,json,os,stat
from pathlib import Path
HOME=Path("/home/qian-qi")
PROOF=HOME/"heptatorch-1b03-saved-domain-correction-v1"
OUT=HOME/"heptatorch-1b03-saved-domain-complete-publication-v3"
BUILD=HOME/"heptatorch-1b03-typed-vjp-src/common216-v2-b"
SUITES={"sum17":("sum17-v1",17),"bool27":("bool27-v1",27),"integral24":("integral24-v1",24),"generator131":("generator131-v2",131)}
def need(ok,label):
 if not ok:raise ValueError(label)
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink(),"ordinary input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"entire stable input "+str(p))
 return raw
def pin(p):
 raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def unchanged(value):
 return value is True or(isinstance(value,dict)and value and all(v is True for v in value.values()))
subjects=[PROOF,OUT/"source",OUT/"authority",BUILD/"native",BUILD/"source",OUT/"transport-selfcheck",HOME/"heptatorch-1b03-saved-domain-complete-publication-v1",HOME/"heptatorch-1b03-saved-domain-complete-publication-v2"]
required=[];bound={};summary={}
for suite,(leaf,cases)in SUITES.items():
 path=PROOF/leaf/"report.json";raw=read(path);value=json.loads(raw)
 need(value["suite"]==suite and value["status"]=="PASS_ORIGINAL_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN","complete original replay "+suite)
 need(value["counts"]["cases"]==cases and value["complete_build_before_after_equal"]and value["new_producer_before_after_equal"]and unchanged(value["original_inputs_unchanged"]),"whole original case/binding/source predicates "+suite)
 need(not value["native_executed"]and not value["Torch_executed"]and not value["original_numerical_PASS_relabelled"]
      and not value["historical_FAIL_relabelled"]and value["additional_source_applicability_only"],"explicit supplement-only scope")
 d=value["corrected_domain"]
 need(d["all_true_Saved_fields_checked"]and d["all_original_complete_Owner_predicates_reexecuted"]
      and d["all_original_captured_domains_preserved"]and not d["Weak_used_as_Saved"],"complete original Owner before corrected roles")
 required.append(dict(path=str(path),status=value["status"],sha256=hashlib.sha256(raw).hexdigest()))
 summary[suite]=dict(status=value["status"],counts=value["counts"],corrected_domain=d,whole_report=pin(path),
     complete117_build_and_source_before_after_equal=True,original_inputs_unchanged=True,
     no_live_Saved_in_observed_set=d["live_Saved_rows_across_observations"]==0)
 for name,identity in value["inputs"].items():
  p=Path(name);need(p.is_absolute()and p.resolve(strict=True)==p,"exact original absolute input")
  actual=pin(p);need(actual["bytes"]==identity["bytes"]and actual["sha256"]==identity["sha256"],"complete original input pin")
  if name in bound:need(bound[name]==actual,"same original input across complete replays")
  bound[name]=actual
failed=PROOF/"generator131-v1/report.json";failure=json.loads(read(failed))
need(failure["status"]=="FAIL"and failure["error"]["type"]=="ModuleNotFoundError","preserve actual first import-context failure")
required.append(dict(path=str(failed),status="FAIL",sha256=pin(failed)["sha256"]))
for name,identity in failure["inputs"].items():
 p=Path(name);actual=pin(p);need(actual["bytes"]==identity["bytes"]and actual["sha256"]==identity["sha256"],"whole failed attempt inputs")
 if name in bound:need(bound[name]==actual,"unchanged original failed/success input")
 bound[name]=actual
initial_subjects=set(subjects)
selected=set(initial_subjects)
for name in sorted(bound):
 p=Path(name)
 if p not in selected and not any(parent in selected for parent in p.parents):selected.add(p)
for name in bound:
 p=Path(name)
 need(p in selected or any(parent in selected for parent in p.parents),"every original bound input remains selected")
expected=initial_subjects|{Path(name) for name in bound if Path(name)not in initial_subjects and not any(parent in initial_subjects for parent in Path(name).parents)}
need(selected==expected,"exact original selection semantics; no input removed or invented")
seen=[];includes=[]
for p in sorted(selected,key=lambda x:str(x)):
 need(p.exists()and p.resolve(strict=True)==p,"original input exists at exact path")
 need(not any(parent in selected for parent in p.parents),"no overlapping complete archive inputs")
 seen.append(p);includes.append("machine/"+str(p)[1:])
all_files={}
for p in seen:
 rows=[p]if p.is_file()else[p,*p.rglob("*")]
 for q in rows:
  if q.is_file():all_files[str(q)]=q.stat().st_size
raw_bytes=sum(all_files.values());available=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize
need(available>=max(20*(1<<30),2*raw_bytes+12*(1<<30)),"entire raw+tar archive and tenGiB retained reserve")
plan=dict(roots={"machine":"/"},includes=includes,required_reports=required)
dump(OUT/"plan.json",plan)
proof=dict(schema="heptatorch.common2019.saved-domain.complete-input-proof.v1",
 status="PASS_EXACT_COMPLETE_FOUR_ORIGINAL_REPLAY_INPUT_PLAN",bound_inputs=bound,
 rootselections=[str(p)for p in seen],required_reports=required,
 preplan_selected_original_files=len(all_files),preplan_selected_original_bytes=raw_bytes,available_bytes=available,
 missing_or_overlapping_inputs_allowed=False,all_prior_supplement_failures_preserved=True,
 native_executed=False,Torch_executed=False,old_numerical_results_relabelled=False)
dump(OUT/"authority/archive-input-proof.json",proof)
final=dict(schema="heptatorch.common2019.saved-domain.actual-complete-summary.v1",
 status="PASS_ALL_FOUR_COMPLETE_ORIGINAL_REPLAYS_AND_CORRECT_SAVED_DOMAIN",
 source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
 native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
 correct_helper_sha256="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b",
 suites=summary,roles=dict(Tensor=dict(kind=1,word=4),Saved=dict(kind=5,word=5),Weak=dict(kind=4,used_for_Saved=False)),
 no_live_Saved_count_zero_maximum_is_empty_set_convention=True,
 first_generator_import_failure_preserved=pin(failed),original35_count_increment=0,
 original_numerical_PASS_relabelled=False,historical_FAIL_relabelled=False,
 additional_source_applicability_only=True,native_executed=False,Torch_executed=False,
 full_pytorch_rewrite_complete=False,independent_CI_qualified=False)
dump(OUT/"authority/qualification-summary.json",final)
print(json.dumps(dict(status=proof["status"],selections=len(includes),bound_inputs=len(bound),
 preplan_selected_original_files=len(all_files),preplan_selected_original_bytes=raw_bytes,available_bytes=available,
 plan=pin(OUT/"plan.json"),input_proof=pin(OUT/"authority/archive-input-proof.json"),
 qualification_summary=pin(OUT/"authority/qualification-summary.json")),sort_keys=True),flush=True)
