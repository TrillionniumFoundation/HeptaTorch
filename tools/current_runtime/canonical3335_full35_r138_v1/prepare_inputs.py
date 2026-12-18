#!/usr/bin/env python3
"""Restore declared original35 inputs without unrelated historical artifacts.

Every original consumer remains a later required gate. This restores complete
Git blobs, SHA256/modes, all original221 inputs and all2829 validation files.
"""
import argparse,ast,concurrent.futures,hashlib,json,os,shutil,stat,subprocess,sys,threading,traceback,types,urllib.request,urllib.parse
from pathlib import Path,PurePosixPath
REF="2d3671e70f3cb322a9e9c24e3b266601300be361"
TREE=dict(bytes=11882267,sha256="9dd85e55ceefa85ab1a65bba7bdb19329586a5f963d35541193ce57c69720f04")
REPOSITORY="TrillionniumFoundation/HeptaTorch"
SEEDS={"tools/current_runtime/canonical972_admission/metadata/original-inputs.json":{"bytes":28713,"sha256":"a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"},"tools/current_runtime/successor_admission/frozen-observer-inputs.json":{"bytes":12046,"sha256":"362dcee9af9f509f04074107a9c297aa235a2ea365ac497912f5387faf9067d2"},"tools/current_runtime/successor_admission/frozen-inputs.json":{"bytes":3038,"sha256":"352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"},"tools/current_runtime/successor_admission/frozen-validation-tree.json":{"bytes":743177,"sha256":"95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd"},"tests/sum_f32_review/source-manifest.json":{"bytes":2424,"sha256":"a97c262047f17c50a9ad77815754644e1df19350ec2511f274997b4711dda974"},"tests/current_runtime_resources/sources.json":{"bytes":42049,"sha256":"863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"},"tests/current_runtime_cat4/cases.json":{"bytes":2810,"sha256":"f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e"},"validation/current-generator-candidate/manifest.json":{"bytes":4252,"sha256":"b1b1c5d41d7cda5976fdeb0d534de738b1177de522f76f7751bffc8b6598cf1e"},"tools/current_runtime/successor_admission/execution_inputs.py":{"bytes":9106,"sha256":"45b530679f92f8943e3802cecc5cc1aac3ea80884b0a3936db05d4ed803e0c30"}}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def save(path,value):path.write_bytes((json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def physical(path):
 before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and path.resolve(strict=True)==path,"ordinary independent input "+str(path))
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"input changed "+str(path))
 return raw,dict(**pin(raw),mode=stat.S_IMODE(before.st_mode))
def canonical(name):
 p=PurePosixPath(name)
 need(isinstance(name,str) and name and not p.is_absolute() and p.as_posix()==name and ".." not in p.parts and "\\" not in name,"literal safe relative path")
 return name
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--git-tree",type=Path,required=True);a=p.parse_args()
 os.umask(0o022);root=a.root.absolute()
 need(root.resolve()==root and not root.exists(),"fresh isolated closure root");root.mkdir()
 repo=root/"repository";repo.mkdir();validation=root/"validation-source";validation.mkdir();transport=root/"transport";transport.mkdir()
 whole,_=physical(a.git_tree);need(pin(whole)==TREE,"complete verified original Git tree")
 inventory=json.loads(whole);need(inventory["ref"]==REF and inventory["files"]==len(inventory["rows"])==55374,"complete original Git tree population")
 tree={canonical(r["path"]):r for r in inventory["rows"]}
 need(len(tree)==55374 and sum(r["bytes"] for r in tree.values())==9410388132,"complete Git metadata")
 need(not any(Path(n).name=="AGENTS.md" for n in tree),"review original repository instructions")
 mutex=threading.Lock();results={};reasons={};required={}
 caches=[Path("/data/heptatorch-original35-declared-inputs-r137-v2/repository"),Path("/data/heptatorch-root-shared-profiles-r126-v1/repository"),Path("/data/heptatorch-canonical-original35-inputs-r131-v3/repository")]
 report=dict(schema="heptatorch.original35.declared-input-closure.r137.v1",status="RUNNING_SOURCE_MATERIALIZATION",ref=REF,git_tree=TREE,
  original_groups=35,original_cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175,native_executed=False,Torch_executed=False,
  original35_qualified=False,all_repository_files_required=False,historical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(root/"report.json",report)
 def add(name,reason,expected=None):
  canonical(name);need(name in tree and tree[name]["mode"] in ("100644","100755"),"fixed ordinary Git input "+name)
  reasons.setdefault(name,[])
  if reason not in reasons[name]:reasons[name].append(reason)
  if expected is not None:
   prior=required.setdefault(name,{})
   for key,value in (expected if isinstance(expected,dict) else dict(sha256=expected)).items():
    need(key not in prior or prior[key]==value,"consistent independent pin "+name);prior[key]=value
 def fetch_one(name,row,ref,destination,label):
  mode=0o755 if row["mode"]=="100755" else 0o644
  def check(raw):
   need(len(raw)==row["bytes"] and blob(raw)==row["git_blob"],"complete Git blob "+name)
   if label=="repository":
    need(all((pin(raw)[k] if k in ("bytes","sha256") else mode)==v for k,v in required.get(name,{}).items()),"declared independent pin "+name)
  copied_from=None;raw=None
  if label=="repository":
   for cache in caches:
    try:b,_=physical(cache/name);check(b);raw=b;copied_from=str(cache/name);break
    except (OSError,ValueError):pass
  records=[]
  if raw is None:
   url="https://raw.githubusercontent.com/"+REPOSITORY+"/"+ref+"/"+urllib.parse.quote(name if label=="repository" else "validation/"+name,safe="/")
   directory=transport/hashlib.sha256((label+"/"+name).encode()).hexdigest();directory.mkdir()
   for attempt in range(1,4):
    captured=bytearray();error=None
    try:
     request=urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-original35-declared-closure"})
     with urllib.request.urlopen(request,timeout=180) as response:
      while chunk:=response.read(65536):captured.extend(chunk)
     b=bytes(captured);check(b)
    except Exception:error=traceback.format_exc();(directory/("attempt-%d.partial"%attempt)).write_bytes(captured)
    observation=dict(attempt=attempt,raw=pin(captured),complete=error is None,error=error)
    save(directory/("attempt-%d.json"%attempt),observation);records.append(observation)
    if error is None:raw=b;break
   need(raw is not None,"three whole transport attempts failed "+name)
  check(raw);target=destination/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as stream:stream.write(raw)
  target.chmod(mode);readback,entry=physical(target);need(readback==raw and entry["mode"]==mode,"whole materialized bytes/mode "+name)
  result=dict(**entry,git_blob=row["git_blob"],ref=ref,source=copied_from or "immutable-Git-raw",transport=records)
  with mutex:results[label+"/"+name]=result
  return name,result
 def download(names,destination=repo,ref=REF,label="repository",rows=tree):
  names=sorted(names);need(not any((destination/n).exists() for n in names),"fresh selected files")
  if not names:return
  need(shutil.disk_usage(root).free>sum(rows[n]["bytes"] for n in names)+2*(1<<30),"two GiB reserve")
  failures=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
   futures={pool.submit(fetch_one,n,rows[n],ref,destination,label):n for n in names}
   for i,future in enumerate(concurrent.futures.as_completed(futures),1):
    try:future.result()
    except Exception:failures.append(dict(path=futures[future],error=traceback.format_exc()))
    if i%100==0 or i==len(names):
     print(json.dumps(dict(phase="complete-file-materialization",role=label,completed=i,total=len(names),failures=len(failures))),flush=True)
     with mutex:save(root/"materialized-progress.json",results)
  save(root/("transport-failures-"+label+".json"),failures);need(not failures,"whole transport failed; failures retained")
 for name,want in SEEDS.items():add(name,"frozen-declaration-seed",want)
 download(reasons)
 data=lambda name:json.loads(physical(repo/name)[0])

 original=data("tools/current_runtime/canonical972_admission/metadata/original-inputs.json")
 need(len(original["original_files"])==205 and (original["original_group_count"],original["original_case_count"],original["additional_f64_view_cases"],original["additional_f64_view_sessions"])==(35,16365,1124,1175),"whole original denominators")
 for name,digest in original["original_files"].items():add(name,"original205",digest)
 add("tests/current_runtime_original35/observer.py","additional-original-constructor","b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509")
 for manifest,count in [("tools/current_runtime/successor_admission/frozen-observer-inputs.json",90),("tools/current_runtime/successor_admission/frozen-inputs.json",23)]:
  values=data(manifest);need(len(values)==count,"whole frozen helper census")
  for name,digest in values.items():add(name,manifest,digest)
 for name,row in data("tests/current_runtime_resources/sources.json")["files"].items():add(name,"original194-resource-inputs",row)
 for name,row in data("tests/sum_f32_review/source-manifest.json")["files"].items():add("tests/sum_f32_review/"+name,"original12-sum-inputs",row)
 for case in data("tests/current_runtime_cat4/cases.json")["cases"]:
  for suffix in ("input","output"):
   row=case[suffix];add("tests/fixtures/"+case["name"]+"."+suffix+".hex","original4-cat-fixtures",dict(bytes=row["file_bytes"],sha256=row["file_sha256"],mode=row["mode"]))
 add("validation/current-generator-candidate/complete.tar.xz","original31-generator-archive",dict(bytes=16984,sha256="9fcbeccffeaa4aad12e5662cb35739baf94f880ba54944ceea62b052e1ba47c2"))
 for name,digest in {"continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json":"2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8","continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json":"4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc"}.items():add(name,"original-historical-intent",digest)
 for original_name,name in data("validation/current-generator-candidate/manifest.json")["canonical_mapping"].items():
  if not original_name.startswith("source/"):add(name,"original31-generator-canonical-mapping")
 prefixes={"tools/current_runtime/successor_admission/","tools/current_runtime/successor_image16_v1/","tools/current_runtime/source/","tools/current_runtime/entropy_linker/","tools/stack_budget/","compatibility/",".github/workflows/"}
 for name in list(reasons):
  pieces=name.split("/")
  if pieces[0]=="tests" and len(pieces)>=3:prefixes.add("/".join(pieces[:2])+"/")
  if pieces[:2]==["tools","current_runtime"] and len(pieces)>=4:prefixes.add("/".join(pieces[:3])+"/")
 for name in tree:
  if any(name.startswith(prefix) for prefix in prefixes):add(name,"whole-selected-source-package")
 for name in ["tests/qualify_current_runtime.py","tests/check_current_runtime_admission.py","tools/seal_current_ci_evidence.py","tests/current_runtime_original35/observer.py"]:
  add(name,"original-coordinator-and-gates")
 for name in tree:
  if name.startswith("tools/current_runtime/") and len(name.split("/"))==3 and Path(name).suffix in (".py",".json",".hepta"):add(name,"direct-original-runtime-dependency")
 print(json.dumps(dict(phase="selected-original-source-packages",files=len(reasons),bytes=sum(tree[n]["bytes"] for n in reasons))),flush=True)
 download(set(reasons)-{n.removeprefix("repository/") for n in results if n.startswith("repository/")})
 execution=physical(repo/"tools/current_runtime/successor_admission/execution_inputs.py")[0]
 module=types.ModuleType("original35_fixed_execution_contract");module.__file__=str(repo/"tools/current_runtime/successor_admission/execution_inputs.py")
 exec(compile(execution,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 def bind(path,digest=None):
  raw,_=physical(Path(path));need(digest is None or pin(raw)["sha256"]==digest,"whole original execution dependency "+str(path));return raw
 execution_pins=module.collect(repo,bind);need(len(execution_pins)==221,"all original221 execution dependencies")
 for name,want in execution_pins.items():add(name,"original-collect221",want)
 # Literal discovery supplements the declared inventories. It grants no source
 # admission and cannot replace any later original consumer or actual import.
 scanned=set();unresolved={};syntax_errors={}
 for iteration in range(32):
  download(set(reasons)-{n.removeprefix("repository/") for n in results if n.startswith("repository/")})
  additions_before=len(reasons)
  for name in sorted(set(reasons)-scanned):
   scanned.add(name);path=repo/name
   if path.suffix not in (".py",".json") or path.stat().st_size>2*(1<<20):continue
   raw=bind(path);values=[]
   try:
    if path.suffix==".py":
     parsed=ast.parse(raw);values=[n.value for n in ast.walk(parsed) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
    else:
     def strings(value):
      if isinstance(value,str):yield value
      elif isinstance(value,dict):
       for k,v in value.items():yield k;yield from strings(v)
      elif isinstance(value,list):
       for v in value:yield from strings(v)
     values=list(strings(json.loads(raw)))
   except (ValueError,SyntaxError,UnicodeDecodeError):syntax_errors[name]=traceback.format_exc();continue
   for value in values:
    if not value or "\n" in value or len(value)>512 or value.startswith("/") or "\\" in value or ".." in PurePosixPath(value).parts:continue
    candidates={value,(PurePosixPath(name).parent/value).as_posix()}
    for candidate in candidates:
     if candidate in tree:add(candidate,"whole-source-literal:"+name)
    if value.endswith((".py",".json",".hepta",".xz",".gz",".hex",".bin")) and "/" in value and not any(c in tree for c in candidates):
     unresolved.setdefault(name,[]).append(value)
  if len(reasons)==additions_before:break
 else:raise ValueError("literal source closure did not stabilize")
 for name,want in required.items():
  raw,row=physical(repo/name)
  need(all((pin(raw)[k] if k in ("bytes","sha256") else row["mode"])==v for k,v in want.items()),"declared original pins after closure "+name)
 validation_tree=data("tools/current_runtime/successor_admission/frozen-validation-tree.json")
 need(validation_tree["commit"]=="a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a" and validation_tree["validation_tree_sha1"]=="1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544","exact frozen validation source")
 validation_rows={canonical(r["path"]):dict(bytes=r["size"],mode=r["mode"],git_blob=r["sha"]) for r in validation_tree["entries"] if r["type"]=="blob"}
 need(len(validation_rows)==2829 and sum(r["bytes"] for r in validation_rows.values())==708963896,"whole original2829 validation population")
 download(validation_rows,validation,validation_tree["commit"],"validation",validation_rows)

 git=shutil.which("git");need(git is not None,"Git metadata available");processes=[]
 for label,args in [
  ("init",["init","--quiet"]),("remote",["remote","add","origin","https://github.com/"+REPOSITORY+".git"]),
  ("promisor",["config","remote.origin.promisor","true"]),("filter",["config","remote.origin.partialclonefilter","blob:none"]),
  ("fetch",["fetch","--no-tags","--depth=1","--filter=blob:none","origin",REF]),
  ("index",["read-tree",REF]),("head",["update-ref","--no-deref","HEAD",REF]),("names",["ls-files","-z"])]:
  argv=[git,"-c","gc.auto=0","-c","maintenance.auto=false",*args]
  result=subprocess.run(argv,cwd=repo,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
  d=root/"processes"/label;d.mkdir(parents=True);(d/"stdout").write_bytes(result.stdout);(d/"stderr").write_bytes(result.stderr)
  row=dict(argv=argv,cwd=str(repo),exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),stdout_EOF=True,stderr_EOF=True)
  save(d/"process.json",row);processes.append(row);need(result.returncode==0,"whole metadata-only Git step "+label)
  if label=="names":need(set(result.stdout.decode().split("\0"))-{""}==set(tree),"complete original tracked name census")
 def assignments(name):
  parsed=ast.parse(bind(repo/name));values={}
  for n in parsed.body:
   if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
    try:values[n.targets[0].id]=ast.literal_eval(n.value)
    except (ValueError,TypeError):pass
  return values,parsed
 seal,_=assignments("tools/seal_current_ci_evidence.py");coord,parsed=assignments("tests/qualify_current_runtime.py")
 ledger=data("compatibility/full-acceptance.json")["current_runtime_integration"];plan=data(ledger["qualification_plan"])
 need(tuple(seal["GROUPS"])==tuple(coord["GROUPS"])==tuple(ledger["required_suites"]),"original ordered35")
 cases=seal["REQUIRED_CASES"]
 need(cases==ledger["required_cases"]==plan["required_suites"] and len(cases)==35 and sum(cases.values())==16365==seal["REQUIRED_CASES_TOTAL"],"whole original16365 denominator")
 manifest=data("tools/current_runtime/source/manifest.json")
 need(manifest["runtime"]["functions"]==800 and len(manifest["units"])==15,"unmodified historical source fixture, not new native qualification")
 final={}
 for key,record in sorted(results.items()):
  path=root/(key if key.startswith("repository/") else "validation-source/"+key.removeprefix("validation/"))
  raw,row=physical(path)
  need(row=={k:record[k] for k in ("bytes","sha256","mode")} and blob(raw)==record["git_blob"],"every materialized source unchanged")
  final[key]=record
 save(root/"materialized-files.json",final);save(root/"selection-reasons.json",reasons)
 save(root/"unresolved-source-literals.json",unresolved);save(root/"source-discovery-parse-errors.json",syntax_errors);save(root/"original-execution221.json",execution_pins)
 report.update(status="PASS_DECLARED_ORIGINAL_SOURCE_AND_FIXTURE_MATERIALIZATION_ONLY",
  repository=str(repo),validation_source=str(validation),repository_files=len(reasons),repository_bytes=sum(tree[n]["bytes"] for n in reasons),
  original_observers=206,frozen_observer_helpers=90,frozen_build_helpers=23,original_execution_inputs=221,
  validation_files=2829,validation_bytes=708963896,validation_commit=validation_tree["commit"],validation_tree_sha1=validation_tree["validation_tree_sha1"],
  materialized_files=pin((root/"materialized-files.json").read_bytes()),selection_reasons=pin((root/"selection-reasons.json").read_bytes()),
  unresolved_source_literals=pin((root/"unresolved-source-literals.json").read_bytes()),source_discovery_parse_errors=pin((root/"source-discovery-parse-errors.json").read_bytes()),
  all_materialized_Git_bytes_modes_verified=True,all_declared_original_SHA256_pins_verified=True,whole_original221_collect_executed=True,
  original33_source_gate_executed=False,original_consumers_still_required=True,metadata_only_Git_processes=processes,cases=cases)
 save(root/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","repository_files","repository_bytes","original_observers","original_execution_inputs","validation_files","validation_bytes","materialized_files")},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":
 try:code=main()
 except BaseException:
  error=traceback.format_exc()
  try:
   root=Path(sys.argv[sys.argv.index("--root")+1]);path=root/"report.json"
   value=json.loads(path.read_bytes()) if path.exists() else {}
   value.update(status="FAIL_DECLARED_ORIGINAL_INPUT_MATERIALIZATION",error=error,original35_qualified=False,native_executed=False,Torch_executed=False)
   save(path,value)
  except BaseException:pass
  raise
 raise SystemExit(code)
