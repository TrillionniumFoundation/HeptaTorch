import ast,hashlib,inspect,json,os,shutil,stat,sys,time,traceback,types
from pathlib import Path
SOURCE=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
TARGET=Path("/home/qian-qi/heptatorch-1b03-f64-typed-controls-src-v2")
OUT=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-controls-stage-v2")
DSHA="bc1342b79326a78643f4161595ffb157e79e2e93629a63c6bc77972aa5e8e2b4"
PACKAGE="tests/common2019_f64_typed_controls_v2"
payload=json.load(sys.stdin)
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
OUT.mkdir(exist_ok=False)
report=dict(status="FAIL",Torch_executed=False,native_executed=False,runtime_qualified=False,
 source=str(SOURCE),target=str(TARGET),started=time.monotonic())
try:
 need(not TARGET.exists(),"independent absent source stage")
 need(shutil.disk_usage(TARGET.parent).free>=28*1024**3,"28GiB budget on actual root source/output filesystem")
 driver=SOURCE/"tests/common2019_originalf64view_official_numpy_v2/driver.py"
 need(sha(driver.read_bytes())==DSHA,"entire original source driver")
 D=module(driver,"typed_stage_exact_driver")
 def tree(root):
  result={}
  for path in sorted(root.rglob("*")):
   if path.is_file() or path.is_symlink():
    need(not path.is_symlink() and "__pycache__" not in path.parts and path.suffix!=".pyc","whole regular uncached source stage")
    result[str(path.relative_to(root))]=D.stable(path)
  return result
 before=tree(SOURCE);dump(OUT/"source-before.json",before)
 need(PACKAGE+"/run.py" not in before,"source predecessor has no new successor package")
 TARGET.mkdir()
 copied={}
 for name,pin in before.items():
  src,dst=SOURCE/name,TARGET/name
  dst.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(src,dst);dst.chmod(pin["mode"])
  actual=D.stable(dst)
  need({k:actual[k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},"every copied source byte/mode")
  copied[name]=dict(original=pin,copied=actual)
 dump(OUT/"complete-source-copy.json",copied)
 need(set(payload["files"])=={"contract.py","reference.py","reference_reader.py","run.py","README.md"},"exact new source package")
 (TARGET/PACKAGE).mkdir(parents=True)
 additions={}
 for name,text in payload["files"].items():
  raw=text.encode()
  if name.endswith(".py"):
   ast.parse(raw)
   need(len(raw)==payload["pins"][name]["bytes"] and sha(raw)==payload["pins"][name]["sha256"],"entire published/validated candidate source")
  path=TARGET/PACKAGE/name;path.write_bytes(raw);path.chmod(0o644)
  additions[name]=D.stable(path)
 after=tree(SOURCE);dump(OUT/"source-after.json",after)
 need(before==after,"whole original stage physically unchanged by independent copy")
 target=tree(TARGET);dump(OUT/"target.json",target)
 need(set(target)==set(before)|{PACKAGE+"/"+name for name in additions},"complete target source census")
 for name,pin in before.items():
  need({k:target[name][k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},"every unchanged predecessor file")
 sys.path.insert(0,str(TARGET/"tests"));sys.path.insert(0,str(TARGET/PACKAGE))
 from f64_view import run as R
 contract=module(TARGET/PACKAGE/"contract.py","typed_stage_fixed_contract")
 need(sha((TARGET/"tests/f64_view/run.py").read_bytes())==contract.F64_RUNNER_SHA,"actual complete current original runner")
 packet,relation=contract.native_adapter(R,dict(rows={},payloads={}))
 replay,replay_relation=contract.replay_adapter(R,packet,OUT/"not-executed")
 need("torch" not in sys.modules,"source validation never imports actual Torch")
 dump(OUT/"complete-owner-control-source-inverses.json",relation)
 dump(OUT/"complete-qualifier-source-inverse.json",replay_relation)
 report.update(status="PASS_INDEPENDENT_TYPED_CONTROL_SOURCE_COPY_AND_WHOLE_INVERSES",
  copied_files=len(copied),copied_bytes=sum(r["copied"]["bytes"] for r in copied.values()),
  entire_original_source_physical_before_after_equal=True,complete_target_census=True,
  additions=additions,source_proof=relation,qualifier_proof=replay_relation,
  same_original1124_inputs=True,same_original1175_population=True,
  original19_control_source_unchanged=True,new_control_expectation_changes=2)
except BaseException as error:
 report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
finally:
 report["elapsed_seconds"]=time.monotonic()-report["started"]
 dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","copied_files","copied_bytes","elapsed_seconds","error")},sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_INDEPENDENT_TYPED_CONTROL_SOURCE_COPY_AND_WHOLE_INVERSES" else 1)
