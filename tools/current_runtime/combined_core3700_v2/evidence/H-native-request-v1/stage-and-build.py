#!/usr/bin/env python3
import contextlib,hashlib,importlib.util,io,json,os,stat,sys
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1")
PREFLIGHT_ROOT=Path("/tmp/HeptaTorch-combined-core3700-source-H-v3")
BASIS=Path("/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package")
ADAM_NATIVE=Path("/tmp/HeptaTorch-adam-default-step3695-native-H-v1/package")
ADAM=Path("/tmp/HeptaTorch-adam-default-step3695-source-H-v1/source-package")
MSE=PREFLIGHT_ROOT/"component-MSE3697"
MANIFEST={"bytes":2580,"sha256":"8eaacf34b84e081edfb1dde43e460a38c2fd91fa19597ca8f4bb7152415030d2"}
PREFLIGHT_REPORT={"bytes":5584,"sha256":"b087e4ef8aa18a1e79858901c3d42af985870494a1aace801f02f586ccd9f742"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def save(path,value):
 with path.open("x") as out:out.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated cold stage")
proof=read(PREFLIGHT_ROOT/"report.json");need(pin(proof)==PREFLIGHT_REPORT,"whole actual source and builder-verifier result")
preflight=json.loads(proof)
need(preflight["status"]=="PASS" and preflight["returncode"]==0 and preflight["complete_controller_inverses"]==14 and
 preflight["functions"]==3700 and preflight["global_patch_capacity"]==32768 and preflight["external_call_sites"]<=32768 and
 preflight["all_original_limits_unchanged"] and preflight["all16_inputs_and_modes_unchanged"] and
 not preflight["native_executed"] and not preflight["Torch_executed"],"complete actual focused source and original build gates")
source=PREFLIGHT_ROOT/"package";raw=read(source/"native-source-manifest.json")
need(pin(raw)==MANIFEST,"whole frozen16 manifest");manifest=json.loads(raw)
wanted={**manifest["files"],"native-source-manifest.json":MANIFEST}
oldpaths=list(source.rglob("*"))
need(len(wanted)==16 and all(not p.is_symlink() for p in oldpaths) and
 {p.relative_to(source).as_posix() for p in oldpaths if p.is_file()}==set(wanted),"entire16-file source package")
ROOT.mkdir(exist_ok=False);package=ROOT/"package";package.mkdir()
for name,want in wanted.items():
 rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary frozen member")
 value=read(source/rel);need(pin(value)==want and stat.S_IMODE((source/rel).stat().st_mode)==0o644,"complete original0644 package file")
 target=package/rel;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as out:out.write(value)
 target.chmod(0o644);need(read(target)==value,"complete actual copied source")
need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(wanted),"closed new16 source package")
artifacts=[
 ("source/source-admission.json",preflight["source_proof"]),
 ("verify.stdout",preflight["complete_build_source_verifier"]),
 ("report.json",PREFLIGHT_REPORT),
 ("component-source-copy-admission.json",{"bytes":5430,"sha256":"d3f307e40c045434f65a630f18419ad425bafe0269f65d6ad883c9e716e3990d"}),
 ("installation.json",{"bytes":2811,"sha256":"61324f3be5e982f082e24dbaba0268aed7b2ee0ad60c0af485c123d6df1bf1ce"})]
for phase in preflight["phases"]:
 for stream in ("stdout","stderr"):
  rel=phase["name"]+"."+stream
  if rel not in {r[0] for r in artifacts}:artifacts.append((rel,phase[stream]))
rows=[]
for relative,want in artifacts:
 value=read(PREFLIGHT_ROOT/relative);need(pin(value)==want,"whole original preflight evidence")
 rows.append({"path":relative,**want,"mode":stat.S_IMODE((PREFLIGHT_ROOT/relative).stat().st_mode),"content":value.decode()})
payload=(json.dumps({"schema":"heptatorch.complete-source-preflight-custody.v1","files":rows},sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
import gzip
compressed=gzip.compress(payload,mtime=0)
need(gzip.decompress(compressed)==payload,"complete preflight gzip decode equality")
with (ROOT/"complete-preflight-evidence.json.gz").open("xb") as stream:stream.write(compressed)
need(read(ROOT/"complete-preflight-evidence.json.gz")==compressed,"whole preflight evidence archive reread")
save(ROOT/"complete-preflight-evidence-manifest.json",{"schema":"heptatorch.complete-source-preflight-custody-manifest.v1","status":"PASS_WHOLE_ALL_ORIGINAL_PREFLIGHT_RECORDS","gzip":pin(compressed),"raw":pin(payload),"files":[{k:v for k,v in r.items() if k!="content"} for r in rows],"source_root":str(PREFLIGHT_ROOT),"source_records_unchanged":True,"new_numerical_qualification":False})
for relative,want in artifacts:need(pin(read(PREFLIGHT_ROOT/relative))==want,"all actual source evidence unchanged")
parent=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta")
actual=Path("/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/source/aggregate.hepta")
spec=importlib.util.spec_from_file_location("core3700_actual_complete_builder_verifier",package/"verify_build.py")
V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
capture=io.StringIO()
with contextlib.redirect_stdout(capture):
 verified=V.main(["--basis-native",str(BASIS),"--adam-native",str(ADAM_NATIVE),"--adam-package",str(ADAM),
  "--mse-package",str(MSE),"--parent",str(parent),"--actual-parent",str(actual),"--source-output",str(PREFLIGHT_ROOT/"source")])
need(json.loads(capture.getvalue())==verified and verified["status"]=="PASS_COMPLETE_CORE3700_BUILD_SOURCE_ONLY" and
 verified["total_build_inverses"]==14 and verified["all_original_limits_and_terminal_predicates_unchanged"] and
 len(verified["source_proof_corruption_controls"])==7 and len(verified["closed_directory_and_mode_controls"])==2,
 "whole original and new build source checks, actual physical inputs and rejection controls")
save(ROOT/"native-package-admission.json",verified)
lock=json.loads(read(package/"native-builder-lock.json"))
original=BASIS/"source-package/basis-core3692/basis-core3675/basis-core3670"
need(len(lock["builder_pins"])==8,"all8 unchanged original builders")
for name,want in lock["builder_pins"].items():need(pin(read(original/"frozen-builder"/name))==want,"whole original frozen builder")
for name in ("compiler","linker"):need(pin(read(Path(lock[name])))==lock["tool_pins"][name],"whole original native tool")
S=V.module(package/"source_admission.py","core3700_actual_parent_sources")
need(pin(read(parent))==manifest["production_parent"] and pin(read(actual))==S.PARENT,"whole fixed Saved and common3692 parents")
for name,want in wanted.items():
 need(read(source/name)==read(package/name) and pin(read(package/name))==want and
 stat.S_IMODE((source/name).stat().st_mode)==0o644 and stat.S_IMODE((package/name).stat().st_mode)==0o644,"full original/new source and modes unchanged")
need(read(PREFLIGHT_ROOT/"report.json")==proof,"complete observed source preflight unchanged")
print(json.dumps({"status":verified["status"],"source":manifest["source"],"source_files":16,
 "original_Adam_native_files":22,"original_native_files":364,"total_build_inverses":14,
 "corruption_controls":len(verified["source_proof_corruption_controls"]),"directory_mode_controls":len(verified["closed_directory_and_mode_controls"])}),flush=True)
argv=[sys.executable,"-I","-S","-B",str(package/"resource_build.py"),"--parent",str(parent),"--basis-native",str(BASIS),
 "--actual-parent",str(actual),"--adam-package",str(ADAM),"--mse-package",str(MSE),"--builder",str(original/"frozen-builder"),
 "--compiler",lock["compiler"],"--linker",lock["linker"],"--supervisor",str(package/"native-basis-process.py"),
 "--repository","/tmp/HeptaTorch-joint-training3471-H-v1/repository","--output",str(ROOT/"native-sampled-v1")]
save(ROOT/"resource-launch-intent.json",{"argv":argv,"original_resource_timeout_seconds":3600,"original_phase_timeout_seconds":1200})
os.execv(sys.executable,argv)
