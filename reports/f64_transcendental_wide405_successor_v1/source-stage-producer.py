import sys,json,hashlib,ast,stat,shutil,traceback,subprocess
from pathlib import Path
data=json.loads(sys.stdin.read())
root=Path("/data/heptatorch-26f138-wide2448-successor-v1")
basis=Path("/data/heptatorch-26f138-f64trans2448-relu776-v1/repository")
repo=root/"repository";package=repo/"tests/f64_transcendental_wide405_successor_v1"
def need(x,m):
 if not x:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("xb") as stream:stream.write((json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def census(directory):
 result={}
 for p in sorted(directory.rglob("*")):
  st=p.lstat()
  need(not stat.S_ISLNK(st.st_mode),"no source symlink")
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"whole ordinary unique source")
  result[str(p.relative_to(directory))]=dict(**ident(p.read_bytes()),mode=stat.S_IMODE(st.st_mode))
 return result
root.mkdir(exist_ok=False)
report=dict(schema="heptatorch.exact2448.wide405-unary5.source-stage.v1",status="FAIL",native_executed=False,Torch_executed=False,original_files_modified=False)
try:
 save(root/"requested-files.json",data["files"])
 (root/"stage-producer.py").write_text(data["stage_source"])
 before=census(basis)
 need(len(before)==606,"entire frozen2448 original repository population")
 shutil.copytree(basis,repo,copy_function=shutil.copy2)
 need(census(repo)==before,"complete unchanged copied repository")
 package.mkdir(exist_ok=False)
 for name,body in data["files"].items():
  need(Path(name).name==name,"flat new package")
  raw=body.encode()
  need(ident(raw)==data["identities"][name],"requested source full bytes")
  with (package/name).open("xb") as stream:stream.write(raw)
 ast_rows={}
 for p in sorted(package.glob("*.py")):
  raw=p.read_bytes();ast.parse(raw,filename=str(p));compile(raw,str(p),"exec")
  ast_rows[p.name]=ident(raw)
 sys.path.insert(0,str(package))
 import entry
 need(entry.HERE==package,"installed only independent new package")
 for relative,pin in entry.PINS.items():entry.base.read(repo/relative,pin)
 body,proof=entry.derive(repo)
 ast.parse(body);compile(body,str(repo/"tests/wide_neg/run.py"),"exec")
 support=entry.support_proofs()
 wrapper=json.loads((package/"wrapper-edits.json").read_bytes())
 for name,row in wrapper["files"].items():
  original=(package/row["basis"]).read_bytes()
  need(ident(original)["sha256"]==row["original_sha256"],"complete wrapper basis")
  value=original.decode()
  for edit in row["edits"]:
   need(value.count(edit["before"])==edit["count"],"complete wrapper forward count")
   value=value.replace(edit["before"],edit["after"])
  need(value.encode()==(package/name).read_bytes() and ident(value.encode())["sha256"]==row["derived_sha256"],"whole derived wrapper")
  for edit in reversed(row["edits"]):
   need(value.count(edit["after"])==edit["count"],"complete wrapper inverse count")
   value=value.replace(edit["after"],edit["before"])
  need(value.encode()==original,"entire original wrapper restored")
  row["whole_source_inverse_recomputed"]=True
 source_proof=dict(schema="heptatorch.exact2448.wide405-unary5.complete-source-inverses.v1",
  driver=proof,support=support,wrappers=wrapper,original_negation_values_and_cases_unchanged=True,
  protocol_control_contract_explicitly_versioned=True,old2350_failure_not_reclassified=True)
 save(package/"source-inverse.json",source_proof)
 preflight=root/"preflight";preflight.mkdir();derivations=preflight/"derivations";derivations.mkdir()
 planned=entry.planned(repo)
 executed={};producers={}
 for name,raw in planned.items():
  path=derivations/name
  with path.open("xb") as stream:stream.write(raw)
  executed[name]=dict(path=str(path),**ident(raw));producers[str(path)]=ident(raw)
 source_census=census(repo)
 for relative,row in source_census.items():producers[str(repo/relative)]={k:row[k] for k in ("bytes","sha256")}
 paired=Path("/data/heptatorch-26f138-f64trans2448-candidate01/paired-v1/report.json")
 source_package=Path("/data/heptatorch-26f138-f64trans2448-candidate01/source/tools/current_runtime/transcendental_f64_v1")
 before_build=entry.image.recheck(paired,source_package)
 need(before_build["source_sha256"]==entry.image.SOURCE and before_build["native_sha256"]==entry.image.IMAGE
  and before_build["counts"]==dict(native_products=284,native_processes=92,coordinator_processes=4),"whole exact2448 paired source admission")
 before_path=preflight/"complete-build-before.json";save(before_path,before_build)
 top=json.loads(paired.read_bytes());build=Path(top["builds"]["native-first"]["path"])
 config=dict(schema=entry.image.CONFIG_SCHEMA,repository=str(repo),source_package=str(source_package),
  build_directory=str(build),paired_build_report=str(paired),complete_build_before=dict(path=str(before_path),**ident(before_path.read_bytes())),
  derivations_directory=str(derivations),executed_derivations=executed,producers=producers)
 config_path=preflight/"config.json";save(config_path,config)
 admission,profile,driver,reference,native=entry.install(config_path)
 inputs=driver.Inputs();built=profile.admit_build(build,inputs.bind)
 need(len(driver.CASES)==405 and len(driver.unary_controls.CASES)==5,"entire original405 and exact new5 slots")
 need(driver.unary_controls.ORIGINAL_CONTROL_INDICES==(404,) and list(driver.unary_controls.OP_NAMES)==[11,12,13,14,15],"exact five requested F64 control operations")
 need(driver.unary_controls.ROOT==repo and driver.ROOT==repo,"complete actual independent source ROOT")
 inputs.recheck()
 helpers=[]
 for name,extra in (("run.py",[]),("read.py",[]),("admission.py",[]),("entry.py",["--admission-config",str(config_path)])):
  argv=[sys.executable,"-I","-S","-B",str(package/name),*extra,"--help"]
  result=subprocess.run(argv,cwd=repo,capture_output=True,timeout=120)
  need(result.returncode==0 and not result.stderr,"actual complete help "+name)
  helpers.append(dict(argv=argv,exit_code=result.returncode,stdout=ident(result.stdout),stderr=ident(result.stderr)))
 need(census(basis)==before,"all frozen original606 files remain unchanged")
 need(census(repo)==source_census,"every full staged source remains unchanged")
 need(entry.image.recheck(paired,source_package)==before_build,"complete paired image unchanged during source admission")
 report.update(status="PASS_COMPLETE_SOURCE_INVERSES_AST_AND_EXACT2448_ADMISSION_ONLY",
  original_repository=str(basis),original_repository_inventory=before,repository=str(repo),source_inventory=source_census,
  complete_staged_files=len(source_census),complete_original_copied_files=len(before),
  python_AST_and_compile=ast_rows,complete_driver_inverse=proof,support_inverses=support,wrapper_inverses=wrapper,
  original_cases=len(driver.CASES),fresh_unary_reference_population=len(driver.unary_controls.CASES),
  complete_2448_build=dict(path=str(before_path),**ident(before_path.read_bytes())),
  build_counts=before_build["counts"],build_inputs=before_build["complete_files_rechecked"],build_reports=before_build["complete_reports_rechecked"],
  complete_help=helpers,original_failure_not_reclassified=True,previous_PASS_transferred=False)
except BaseException as error:
 report.update(error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 if repo.exists():report["retained_partial_source_inventory"]=census(repo)
finally:
 save(root/"source-stage.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","complete_staged_files","complete_original_copied_files","original_cases","fresh_unary_reference_population","build_counts","error")}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
