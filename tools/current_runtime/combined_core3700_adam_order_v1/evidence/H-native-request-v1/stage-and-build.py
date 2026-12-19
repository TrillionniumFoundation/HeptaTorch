#!/usr/bin/env python3
"""Stage the complete frozen Adam-order successor and run the original double cold gate."""
import contextlib,gzip,hashlib,importlib.util,io,json,os,stat,sys
from pathlib import Path

ROOT=Path("/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1")
PREFLIGHT_ROOT=Path("/tmp/HeptaTorch-combined-core3700-adam-order-native-preflight-H-v1")
SOURCE_ROOT=Path("/tmp/HeptaTorch-combined-core3700-adam-order-source-H-v2")
BASIS=Path("/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package")
COMMON=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/package")
ADAM_NATIVE=Path("/tmp/HeptaTorch-adam-default-step3695-native-H-v1/package")
ADAM=Path("/tmp/HeptaTorch-adam-default-step3695-source-H-v1/source-package")
MSE=Path("/tmp/HeptaTorch-combined-core3700-source-H-v3/component-MSE3697")
PATCH=SOURCE_ROOT/"patch-package"
MANIFEST={"bytes":2442,"sha256":"d83a060b928cae9179c8576061d77e4b603ec1d9c805f5e6b30e6bba14835a2c"}
PREFLIGHT_REPORT={"bytes":910,"sha256":"12d8179af0207d052e535d120a1c63b5905086bc9bcd779c3bc0618789440b9f"}
SOURCE_REPORT={"bytes":2664,"sha256":"5b4f015a7cb25f75da5a4e529053f7ff5b27603d80a2859c968e5d8099c6eede"}
SOURCE_PROOF={"bytes":1852008,"sha256":"4aa61f33a5429ef08d848a5252c43c45b8bd967dc61fe8fa35344d131d9c4a1e"}
SOURCE={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
  ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644);need(read(path)==raw,"whole create-only output reread");return pin(raw)
def save(path,value):return write(path,encode(value))

need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated cold stage")
os.umask(0o022)
preflight_raw=read(PREFLIGHT_ROOT/"report.json")
need(pin(preflight_raw)==PREFLIGHT_REPORT,"whole actual72d1 source and build-verifier report")
preflight=json.loads(preflight_raw)
need(preflight["status"]=="PASS" and preflight["source"]==SOURCE and preflight["source_proof"]==SOURCE_PROOF and
 preflight["total_build_inverses"]==16 and preflight["original_common_native_sources"]==16 and
 preflight["original_Adam_native_sources"]==22 and preflight["original_basis_native_sources"]==364 and
 preflight["proof_corruption_controls"]==8 and preflight["directory_mode_controls"]==2 and
 preflight["all_original_limits_unchanged"] and not preflight["native_executed"] and
 not preflight["Torch_executed"],"complete actual old/new physical gates, not numerical qualification")
source=PREFLIGHT_ROOT/"package";manifest_raw=read(source/"native-source-manifest.json")
need(pin(manifest_raw)==MANIFEST,"whole frozen15 native manifest");manifest=json.loads(manifest_raw)
need(manifest["source"]==SOURCE and manifest["functions"]==3700 and manifest["source_input_count"]==5,
 "exact new source and complete native source population")
wanted={**manifest["files"],"native-source-manifest.json":MANIFEST}
oldpaths=list(source.rglob("*"))
need(len(wanted)==15 and all(not p.is_symlink() for p in oldpaths) and
 {p.relative_to(source).as_posix() for p in oldpaths if p.is_file()}==set(wanted),"entire15-file closed source package")
ROOT.mkdir(exist_ok=False);package=ROOT/"package";package.mkdir()
for name,want in wanted.items():
 rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary frozen member")
 value=read(source/rel)
 need(pin(value)==want and stat.S_IMODE((source/rel).stat().st_mode)==0o644,"complete original0644 frozen source")
 target=package/rel;target.parent.mkdir(parents=True,exist_ok=True);write(target,value)
need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(wanted),"closed new15 source package")
save(ROOT/"installation.json",{"source_root":str(source),"files":wanted,"mode":420,"complete_readback":True})

artifacts=[
 ("actual-source/report.json",SOURCE_ROOT/"report.json",SOURCE_REPORT),
 ("actual-source/source-admission.json",SOURCE_ROOT/"source/source-admission.json",SOURCE_PROOF),
 ("actual-native-preflight/report.json",PREFLIGHT_ROOT/"report.json",PREFLIGHT_REPORT),
 ("actual-native-preflight/verify.stdout",PREFLIGHT_ROOT/"verify.stdout",preflight["complete_build_source_verifier"]),
 ("actual-native-preflight/verify.stderr",PREFLIGHT_ROOT/"verify.stderr",pin(b"")),
 ("actual-native-preflight/complete-physical-admission.json",PREFLIGHT_ROOT/"complete-physical-admission.json",preflight["physical_source_admission"])]
rows=[]
for relative,path,want in artifacts:
 value=read(path);need(pin(value)==want,"whole actual original preflight evidence")
 rows.append({"path":relative,"original_path":str(path),**want,"mode":stat.S_IMODE(path.stat().st_mode),"content":value.decode()})
payload=encode({"schema":"heptatorch.complete-source-preflight-custody.v1","files":rows})
compressed=gzip.compress(payload,mtime=0)
need(gzip.decompress(compressed)==payload,"complete preflight gzip decode equality")
write(ROOT/"complete-preflight-evidence.json.gz",compressed)
save(ROOT/"complete-preflight-evidence-manifest.json",{
 "schema":"heptatorch.complete-source-preflight-custody-manifest.v1","status":"PASS_WHOLE_ALL_ORIGINAL_PREFLIGHT_RECORDS",
 "gzip":pin(compressed),"raw":pin(payload),"files":[{k:v for k,v in row.items() if k!="content"} for row in rows],
 "source_records_unchanged":True,"new_numerical_qualification":False})
for relative,path,want in artifacts:need(pin(read(path))==want,"all actual source evidence unchanged")

parent=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta")
actual=Path("/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/source/aggregate.hepta")
actual_common=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build/source/aggregate.hepta")
spec=importlib.util.spec_from_file_location("adam_order3700_actual_complete_builder_verifier",package/"verify_build.py")
V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
capture=io.StringIO()
with contextlib.redirect_stdout(capture):
 verified=V.main(["--basis-native",str(BASIS),"--adam-native",str(ADAM_NATIVE),"--common-native",str(COMMON),
  "--adam-package",str(ADAM),"--mse-package",str(MSE),"--patch-package",str(PATCH),
  "--parent",str(parent),"--actual-parent",str(actual),"--actual-common",str(actual_common),
  "--source-output",str(SOURCE_ROOT/"source")])
need(json.loads(capture.getvalue())==verified and verified["status"]=="PASS_COMPLETE_CORE3700_ADAM_ORDER_BUILD_SOURCE_ONLY" and
 verified["source_files"]==15 and verified["total_build_inverses"]==16 and
 verified["original_common_native_source_files"]==16 and verified["original_Adam_native_source_files"]==22 and
 verified["original_native_source_files"]==364 and verified["patch_source_files"]==9 and
 verified["all_original_limits_and_terminal_predicates_unchanged"] and verified["all_inputs_unchanged"] and
 verified["all_source_modes_preserved"] and verified["original3675_builder_gate_still_required"] and
 len(verified["source_proof_corruption_controls"])==8 and len(verified["closed_directory_and_mode_controls"])==2,
 "whole original and new physical build checks, full inputs and all rejection controls")
save(ROOT/"native-package-admission.json",verified)
lock=json.loads(read(package/"native-builder-lock.json"))
original=BASIS/"source-package/basis-core3692/basis-core3675/basis-core3670"
need(len(lock["builder_pins"])==8,"all8 unchanged original builders")
for name,want in lock["builder_pins"].items():
 need(pin(read(original/"frozen-builder"/name))==want,"whole original frozen builder")
for name in ("compiler","linker"):
 need(pin(read(Path(lock[name])))==lock["tool_pins"][name],"whole original native tool")
S=V.module(package/"source_admission.py","adam_order3700_actual_parent_sources")
need(pin(read(parent))==manifest["production_parent"] and pin(read(actual))==S.PARENT and
 pin(read(actual_common))==S.ACTUAL_COMMON,"whole fixed Saved/common3692/common3700 parents")
for name,want in wanted.items():
 need(read(source/name)==read(package/name) and pin(read(package/name))==want and
  stat.S_IMODE((source/name).stat().st_mode)==0o644 and stat.S_IMODE((package/name).stat().st_mode)==0o644,
  "full original/new source and modes unchanged")
need(read(PREFLIGHT_ROOT/"report.json")==preflight_raw,"complete actual preflight report unchanged")
print(json.dumps({"status":verified["status"],"source":SOURCE,"source_files":15,
 "original_common_native_files":16,"original_Adam_native_files":22,"original_native_files":364,
 "patch_sources":9,"total_build_inverses":16,"corruption_controls":8,"directory_mode_controls":2}),flush=True)

argv=[sys.executable,"-I","-S","-B",str(package/"resource_build.py"),"--parent",str(parent),"--basis-native",str(BASIS),
 "--actual-parent",str(actual),"--adam-package",str(ADAM),"--mse-package",str(MSE),"--common-native",str(COMMON),
 "--patch-package",str(PATCH),"--actual-common",str(actual_common),"--builder",str(original/"frozen-builder"),
 "--compiler",lock["compiler"],"--linker",lock["linker"],"--supervisor",str(package/"native-basis-process.py"),
 "--repository","/tmp/HeptaTorch-joint-training3471-H-v1/repository","--output",str(ROOT/"native-sampled-v1")]
save(ROOT/"resource-launch-intent.json",{"argv":argv,"original_resource_timeout_seconds":3600,"original_phase_timeout_seconds":1200,
 "outer_timeout_seconds":3600,"compiler_linker_and_resource_limits_unchanged":True,
 "old_images_untouched":True,"numerical_qualification_transferred":False})
os.execv(sys.executable,argv)
