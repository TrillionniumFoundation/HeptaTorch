import hashlib,importlib.util,json,resource,stat,time,traceback
from pathlib import Path
BASE=Path("/tmp/HeptaTorch-unified3056-existing-source-readback-v1")
ROOT=BASE/"repository"
P=ROOT/"tools/current_runtime/typed_training_unified_inplace_v1/produce.py"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
def ident(p):
 a=p.lstat();b=p.read_bytes();z=p.lstat()
 assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 assert tuple(getattr(a,k) for k in FIELDS)==tuple(getattr(z,k) for k in FIELDS)
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(z.st_mode),physical={k:getattr(z,k) for k in FIELDS})
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
mapping={"mutation2925":"source-v1","clone2946":"f64clone-source-v1","elementary2962":"f64elementary-source-v1","half2975":"half-elementary-source-v1","scalar2986":"half-scalar-source-v2","training2990":"half-gradient-version-source-v1"}
original=Path("/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1")
result=dict(schema="heptatorch.unified3056.original-source-report-reader.v1",status="RUNNING",native_executed=False,source_composers_executed=False,numerical_qualification_granted=False,scope="Read six retained actual complete source admissions through the new validator without rewriting originals; not a reproduction of the complete eight-stage source chain.",read_only_AS_limit_bytes=256<<20,rows=[])
started=time.monotonic()
try:
 spec=importlib.util.spec_from_file_location("fixed3056_source_validator",P)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 lock,raw=m.load_lock()
 result["current_producer_inputs"]={str(x.relative_to(ROOT)):ident(x) for x in (P,P.with_name("producer-lock.json"),P.with_name("PRODUCE.md"))}
 for row in lock["stages"]:
  if row["name"] not in mapping:continue
  folder=mapping[row["name"]]
  inputs=[original/folder/"aggregate.hepta",original/folder/"source-admission.json"]
  before={str(p):ident(p) for p in inputs}
  actual=m.validate_source(ROOT,original,dict(row,name=folder),lock)
  after={str(p):ident(p) for p in inputs}
  assert before==after
  result["rows"].append(dict(stage=row["name"],actual_output_folder=folder,complete_original_inputs=before,full_source_report_validation=actual,all_inputs_unchanged=True))
 assert len(result["rows"])==6
 assert result["current_producer_inputs"]=={str(x.relative_to(ROOT)):ident(x) for x in (P,P.with_name("producer-lock.json"),P.with_name("PRODUCE.md"))}
 result.update(status="PASS_SIX_EXISTING_COMPLETE_SOURCE_REPORT_VALIDATIONS_ONLY",unvalidated_source_admission_reports=["canonical2971","joint3056"],all_original_files_unchanged=True)
except BaseException:
 result.update(status="FAIL_EXISTING_SOURCE_REPORT_VALIDATION_RETAINED",traceback=traceback.format_exc())
 raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started
 dump(BASE/"report-v2.json",result)
 print(json.dumps(result,sort_keys=True))
