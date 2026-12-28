"""Execute the portable integral SOURCE on a fresh checkout under the original observed budget."""
import argparse,ast,copy,hashlib,json,os,re,stat,subprocess,sys,time,traceback,types,zlib
from pathlib import Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(value):
    return {key: value[key] for key in ("bytes", "sha256")}

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    need(type(name) is str, "relative name type")
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and "\\" not in name and path.as_posix() == name, "normalized relative path")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path")

def read(path, expected=None):
    path = Path(path)
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, field) == getattr(after, field) == getattr(current, field)
             for field in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "whole file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(raw)
        target.flush()
        os.fsync(target.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory")
    result = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member")
        if stat.S_ISREG(mode):
            result.add(path.relative_to(root).as_posix())
    return result

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail)

def module(name, body, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(body, str(path), "exec"), result.__dict__)
    return result



PASS="PASS_FRESH_PORTABLE_INTEGRAL_SOURCE_ONLY"
SOURCE_STATUS="PASS_INTEGRAL_LEAF_DIAGNOSTICS_AND_GRAPH_REQUEST_SOURCE_ONLY"

def source_package(repo,cfg,fixed):
 root=repo/relative(cfg["source"]["namespace"])
 need(members(root)==set(cfg["source"]["files"]),"complete frozen source package membership")
 bodies={}
 for n,e in cfg["source"]["files"].items():
  raw=read(root/relative(n),e);bodies[n]=raw;fixed[str(root/relative(n))]=pin(raw)
 return root,bodies

def verify_materialization(V,out,cfg,bodies,receipt):
 observed=parse(V.local_pin(out,receipt["stdout"]))
 need(observed["status"]=="PASS_COMPLETE_PORTABLE_PARENT110_AND_RECORDED_SOURCE"and observed["package_files"]==124
      and observed["original_members"]==110 and observed["original_member_bytes"]==32814725,"complete original parent reader")
 need(observed["source_index"]==cfg["expected_source_index"]and observed["source_reexecuted"]is False
      and observed["native_executed"]is False and observed["compiler_executed"]is False,"archive-only result")
 root=out/"inputs";parent=parse(bodies["controls/PARENT_SOURCE_INDEX.json"])
 cm=parse(bodies["controls/CONTROL_MANIFEST.json"]);control_names=set(cm["files"])|{"CONTROL_MANIFEST.json"}
 need(members(root/"controls")==control_names and len(control_names)==80,"all80 frozen controls")
 for n in control_names:need(read(root/"controls"/relative(n))==bodies["controls/"+n],"whole frozen relocated control")
 for group,directory,count in GROUPS:
  need(len(parent[group])==count and members(root/"parent110"/directory)==set(parent[group]),"all110 parent membership")
  for n,e in parent[group].items():read(root/"parent110"/directory/relative(n),e)
 command=["/usr/bin/python3","-I","-S","-B",str(root/"controls/SOURCE.py"),"--base-assembly",str(root/"parent110"),
          "--base-index",str(root/"controls/PARENT_SOURCE_INDEX.json"),"--output",str(root/"proposal")]
 need(observed["fresh_source_cli"]==command and observed["materialization"]==dict(path=str(root),files=190,all_original_bytes_verified=True),"exact fresh materialization and SOURCE CLI")
 need(not(root/"proposal").exists(),"SOURCE has not executed in archive stage")
 return dict(reader_output=receipt["stdout"],parent_index=entry(root/"controls/PARENT_SOURCE_INDEX.json"),
             files=190,all110_and80_complete=True,source_command=command)

def verify_source(V,out,cfg,bodies):
 root=out/"inputs/proposal";candidate=root/"candidate";base=out/"inputs/parent110"
 raw=read(root/"STATIC_SOURCE_INDEX.json");I=parse(raw);expected=parse(bodies["actual-source/STATIC_SOURCE_INDEX.json"])
 before=parse(bodies["controls/PARENT_SOURCE_INDEX.json"]);R=parse(read(root/"REPORT.json"));H=parse(read(root/"HANDOFF.json"))
 need(R["status"]==H["status"]==SOURCE_STATUS and H["report"]==entry(root/"REPORT.json"),"complete original SOURCE terminal")
 need(R["source_index"]==H["source_index"]==entry(root/"STATIC_SOURCE_INDEX.json")
      and R["assembly"]==H["assembly"]==str(candidate),"one complete resulting SOURCE endpoint")
 need(I["parent_index"]==dict(path=str(out/"inputs/controls/PARENT_SOURCE_INDEX.json"),**cfg["parent_source_index"]),"exact original parent index")
 projected=copy.deepcopy(I);projection=[]
 for group,directory,count in GROUPS:
  need(len(I[group])==len(before[group])==count and set(I[group])==set(expected[group])==set(before[group]),"all110 source names")
  need(members(candidate/directory)==set(I[group])and members(base/directory)==set(before[group]),"exact complete source membership")
  for n,e in I[group].items():
   path=candidate/directory/relative(n);need(e["path"]==str(path),"fresh output path")
   read(path,e);need(ident(e)==ident(expected[group][n]),"every output byte matches original ef9b")
   read(base/directory/relative(n),before[group][n])
   projection.append(dict(json_path="/"+group+"/"+n+"/path",before=expected[group][n]["path"],after=e["path"]))
   projected[group][n]["path"]=expected[group][n]["path"]
 projection.append(dict(json_path="/parent_index/path",before=expected["parent_index"]["path"],after=I["parent_index"]["path"]))
 projected["parent_index"]["path"]=expected["parent_index"]["path"]
 need(projected==expected and len(projection)==111,"only111 exact locator fields differ")
 need(I["limits"]==before["limits"]==cfg["limits"]and len(I["limits"])==14
      and {k:I[k]for k in COUNT_KEYS}==cfg["counts"]==R["counts_after"],"all original64/14 and complete source counts")
 for k in cfg["required_source_predicates"]:need(R[k]is True,"complete SOURCE invariant "+k)
 need(R["original_native_ssa_limit"]==2047 and R["unchanged_function_count"]==4458
      and R["changed_functions"]==["gradient_get_public"],"one exact getter and original SSA2047")
 need(R["changed_owners"]==["tools/current_runtime/source/units/scan3920v1_28.hepta"],"original owner unchanged")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"source-only scope "+k)
 for record in(I,R,H):need(record.get("actual_cold")is None and record.get("actual_native")is None,"no cold/native transfer")
 inv=V.packed_json(root,R["full_source_inverse"])
 need(inv["schema"]=="r47.integral-leaf-diagnostics.complete110-inverse.v1"and inv["before_index"]==before
      and inv["after_index"]==I and inv["whole_forward_inverse"]is True,"complete110 inverse contract")
 for group,directory,count in GROUPS:
  rows=inv["groups"][group];need(len(rows)==count and set(rows)==set(I[group]),"whole inverse population")
  for n,row in rows.items():
   a=read(candidate/directory/relative(n),I[group][n]);b=read(base/directory/relative(n),before[group][n])
   need(row["after_utf8"].encode()==a and row["before_utf8"].encode()==b
        and row["after"]==pin(a)and row["before"]==pin(b),"whole original source inverse")
 del inv
 units=parse(V.local_pin(root,R["unit_proof"]))
 need(len(units["units"])==64 and units["limits"]==cfg["limits"]
      and units["all_import_export_ABI_and_DAG_unchanged"]is True,"complete original64 ABI and DAG record")
 proofs={R["full_source_inverse"]["file"]["path"]:R["full_source_inverse"]}
 def walk(value):
  if isinstance(value,dict):
   if value.get("codec")=="zlib"and {"file","decoded"}<=set(value):
    p=value["file"]["path"]
    if p not in proofs:V.packed_json(root,value);proofs[p]=value
   elif {"path","bytes","sha256"}<=set(value):
    p=Path(value["path"])
    if p.is_absolute()and root in p.parents:read(p,value)
   for v in value.values():walk(v)
  elif isinstance(value,list):
   for v in value:walk(v)
 walk(R);walk(H)
 graph=parse(V.local_pin(root,R["graph_model_report"]))
 need(graph["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and graph["comparison_count"]==40 and len(graph["negative_controls"])==4,"unchanged graph40/4 model")
 walk(graph)
 for name,e in R["all_inputs"].items():
  p=Path(name);need(out/"inputs"in p.parents,"every declared SOURCE read is relocated");read(p,e)
 need(len(proofs)>=7,"all complete SOURCE packed proofs")
 need(read(out/"inputs/controls/SOURCE.py")==bodies["controls/SOURCE.py"],"original entire SOURCE program unchanged")
 return dict(report=entry(root/"REPORT.json"),handoff=entry(root/"HANDOFF.json"),source_index=entry(root/"STATIC_SOURCE_INDEX.json"),
             original_recorded_source_index=cfg["expected_source_index"],assembly=str(candidate),complete110_inverse_read=True,
             all110_output_bytes_equal_original_ef9b=True,only_locator_projection=projection,packed_proofs=proofs,
             unit_proof=R["unit_proof"],all_declared_inputs_relocated_and_read=True,actual_cold=None,actual_native=None)

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 repo,out,code=absolute(a.repository),absolute(a.output),absolute(__file__).parent
 for p in(repo,out,code):no_links(p)
 need(repo.is_dir()and not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents,"fresh output outside repository")
 out.mkdir(parents=True)
 R=dict(schema="r47.portable-integral-source-ci.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
        historical_qualification_transferred=False,actual_cold=None,actual_native=None)
 fixed={}
 try:
  lock=parse(read(code/"LOCK.json"));manifest=parse(read(code/"MANIFEST.json",lock["manifest"]))
  need(members(code)==set(manifest["files"])|{"MANIFEST.json","LOCK.json"},"complete CI control membership")
  for n,e in manifest["files"].items():
   b=read(code/relative(n),e);fixed[str(code/relative(n))]=pin(b)
   if n.endswith(".py"):ast.parse(b,filename=n)
  need(pin(read(code/"RUN.py"))==lock["entry"],"fixed complete coordinator")
  fixed[str(code/"LOCK.json")]=pin(read(code/"LOCK.json"));fixed[str(code/"MANIFEST.json")]=pin(read(code/"MANIFEST.json"))
  cfg=parse(read(code/"INPUTS.json"))
  need(cfg["source_seconds"]==180 and cfg["prepare_seconds"]==60 and cfg["memory_bytes"]==2147483648
       and cfg["stage_count"]==2 and cfg["stage_budget_sum_seconds"]==240,"original SOURCE and bounded preparation profiles")
  for name,e in cfg["original_controls"].items():read(code/relative(name),e)
  for name,e in cfg["preserved_ci22"].items():fixed[str(repo/relative(name))]=pin(read(repo/relative(name),e))
  workflow=repo/relative(cfg["workflow"]["path"]);fixed[str(workflow)]=pin(read(workflow,cfg["workflow"]))
  V=module("_integral_ci_original_verifiers",read(code/"ORIGINAL_VERIFIERS.py"),code/"ORIGINAL_VERIFIERS.py")
  S=module("_integral_ci_original_cgroup_runner",read(code/"ORIGINAL_CGROUP_RUNNER.py"),code/"ORIGINAL_CGROUP_RUNNER.py")
  source,bodies=source_package(repo,cfg,fixed)
  need(pin(bodies["actual-source/STATIC_SOURCE_INDEX.json"])==cfg["expected_source_index"]
       and pin(bodies["controls/PARENT_SOURCE_INDEX.json"])==cfg["parent_source_index"]
       and pin(bodies["controls/SOURCE.py"])==cfg["original_source_program"],"complete recorded endpoints and SOURCE")
  identity={k:os.environ.get(v,"")for k,v in(("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
  need(re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])
       and re.fullmatch("[0-9a-f]{40}",identity["commit"])and identity["repository"]=="TrillionniumFoundation/HeptaTorch","actual GitHub identity")
  head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,timeout=15,check=True)
  need(not head.stderr and head.stdout.decode().strip()==identity["commit"],"actual complete checkout commit")
  need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"cgroup v2")
  need(subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10).returncode==0,"original systemd runner")
  R["identity"]=identity;R["initial_capacity"]=capacity(out);put(out/"INPUTS.json",read(code/"INPUTS.json"))
  prepared=None
  for stage,seconds in(("integral-parent110",60),("integral-source",180)):
   row=dict(name=stage,status="PREPARING",timeout_seconds=seconds,memory_max_bytes=2147483648,actual_execution=False)
   try:
    if stage=="integral-source"and prepared is None:row["status"]="SKIPPED_DEPENDENCY"
    else:
     command=(["/usr/bin/python3","-I","-S","-B",str(source/"READ_PACKAGE.py"),"--materialize",str(out/"inputs")]
              if stage=="integral-parent110"else prepared["source_command"])
     row["control"]=put(out/"controls"/(stage+".json"),dict(command=command,cwd=str(repo),stdin=None,
         timeout_seconds=seconds,memory_max_bytes=2147483648,identity=identity))
     row["actual_execution"]=True
     receipt,actual=S.run_bounded(stage,command,None,seconds,2147483648,repo,out,code,identity)
     row.update(receipt=receipt,exit_code=actual["exit_code"])
     V.verify_receipt(receipt,out,command,seconds,2147483648,repo,identity)
     if stage=="integral-parent110":
      prepared=verify_materialization(V,out,cfg,bodies,actual);row["integration"]=prepared
     else:row["integration"]=verify_source(V,out,cfg,bodies)
     row["status"]="PASS"
   except BaseException as e:row.update(status="FAIL",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
   finally:
    row["finished_time_ns"]=time.time_ns();R["stages"].append(row);put(out/"stage-results"/(stage+".json"),row)
  need(len(R["stages"])==2,"two complete stage dispositions")
  for name,e in fixed.items():read(Path(name),e)
  R["all_fixed_inputs_and_original_ci22_unchanged"]=True
  R["original_SOURCE_program_unchanged"]=True
  R["status"]=PASS if all(row["status"]=="PASS"for row in R["stages"])else"FAIL_FRESH_PORTABLE_INTEGRAL_SOURCE"
  if R["status"]==PASS:
   R["source_index"]=R["stages"][-1]["integration"]["source_index"]
   R["all_original64_and14_preserved"]=True
 except BaseException as e:R.update(status="FAIL_PORTABLE_INTEGRAL_SOURCE_CI_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity(out)
  try:
   rows=[dict(relative_path=n,**entry(out/relative(n)))for n in sorted(members(out))if n not in("ARTIFACT_INDEX.json","FINAL_REPORT.json")]
   R["artifacts"]=put(out/"ARTIFACT_INDEX.json",dict(schema="r47.portable-integral-source.complete-output-index.v1",files=rows,
       file_count=len(rows),total_bytes=sum(x["bytes"]for x in rows),excludes=["ARTIFACT_INDEX.json","FINAL_REPORT.json"],
       includes_failures=True,raw_outputs_preserved=True))
  except BaseException as e:R.update(status="FAIL_PORTABLE_INTEGRAL_SOURCE_ARTIFACT_COLLECTION",collection_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
  report=put(out/"FINAL_REPORT.json",R)
  print(json.dumps(dict(status=R["status"],report=report,stage_dispositions=len(R["stages"]),native_executed=False),sort_keys=True),flush=True)
 return 0 if R["status"]==PASS else 1
if __name__=="__main__":raise SystemExit(main())
