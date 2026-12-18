"""Explicit3395 admission through all complete original dense paired-product readers.

No ELF is predicted. A separate complete readback records an observed execution
profile; native and pure entrypoints require its complete caller-pinned bytes.
"""
import argparse,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
import derive
SUCCESSOR_HERE=Path(__file__).resolve().parent
ROOT=SUCCESSOR_HERE.parents[1]
HERE=ROOT/"tests/unified3131_sgd_saved_v2"
SOURCE="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795"
PARENT="bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548"
COMPOSER="tools/current_runtime/training_f32_joint3395_v1/compose.py"
FIELDS=("binary","build-report","aggregate","paired-report","build-repository","execution-lock")
_ARGS=None
def need(value,message):return derive.need(value,message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"whole ordinary input "+str(path))
 h=hashlib.sha256();size=0
 with path.open("rb") as stream:
  for block in iter(lambda:stream.read(1<<20),b""):h.update(block);size+=len(block)
 b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")) and size==a.st_size,"whole stable input "+str(path))
 return dict(bytes=size,sha256=h.hexdigest())
def read(path,expected=None):
 before=identity(path);raw=Path(path).read_bytes()
 need(identity(path)==before and sha(raw)==before["sha256"],"complete stable reader")
 need(expected is None or sha(raw)==expected,"fixed entire input "+str(path));return raw
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 raw=read(path);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;spec.loader.exec_module(m);need(read(path)==raw,"whole imported source unchanged");return m

def source_spec():
 value=json.loads(read(SUCCESSOR_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.training-f32-joint3395.shared-native.source-lock.v1" and value["source"]==dict(bytes=11117635,sha256=SOURCE),"one explicitly fixed new candidate source")
 previous=json.loads(read(SUCCESSOR_HERE/"basis-source-lock3271.json","6966f199d2e75abbb1b722c584b24402da5c56e305d3a30c79d05bf1473a8621"))
 need(value["original_sources"]==previous["original_sources"],"the entire original training helper census is retained without omissions")
 for path,want in value["original_sources"].items():need(identity(ROOT/path)==want,"every complete frozen original helper "+path)
 observer_raw=read(SUCCESSOR_HERE/"observer-source-lock.json","2d3e7ac8e71f3286894ebba51f6349841d603ae32bbd3437c117dab13cad8c8a")
 observer=json.loads(observer_raw);prefix=SUCCESSOR_HERE.relative_to(ROOT).as_posix()+"/"
 expected={prefix+name:want for name,want in observer["files"].items()}
 expected[prefix+"observer-source-lock.json"]=dict(bytes=len(observer_raw),sha256=sha(observer_raw))
 need(value["admission_sources"]==expected,"the complete unchanged fifteen-file actual observer and all three reader inverses")
 for path,want in value["admission_sources"].items():need(identity(ROOT/path)==want,"every complete unmodified admission source "+path)
 for path,want in value["own_sources"].items():need(identity(SUCCESSOR_HERE/path)==want,"every complete shared binding source "+path)
 need(value["observed_profile"]==dict(bytes=1210,sha256="5eab42505342109fe43c55ae745e47d2a8cc837551d6e70c7de933c1885dbd7d"),"actual root observation is frozen without predicting an ELF")
 return value
def arguments(parser):
 for name in FIELDS:parser.add_argument("--"+name,type=Path,required=True)
 parser.add_argument("--execution-lock-sha256",required=True)
 return parser
def configure(args):
 global _ARGS
 for name in FIELDS:
  value=Path(getattr(args,name.replace("-","_"))).absolute()
  setattr(args,name.replace("-","_"),value)
 _ARGS=args;return args

def source_paths():
 spec=source_spec()
 paths={ROOT/p for p in spec["original_sources"]}|{ROOT/p for p in spec["admission_sources"]}|{SUCCESSOR_HERE/p for p in spec["own_sources"]}
 paths.add(SUCCESSOR_HERE/"source-lock.json")
 if _ARGS is not None:
  observed=profile(_ARGS);proof=_observed_capture(observed)
  paths.update(Path(p) for p in proof["actual"]["inputs"])
  paths.update(Path(p) for p in proof["all_observer_sources"])
  paths.update((Path(observed["complete_readback"]["path"]),_ARGS.execution_lock))
 return sorted(paths)
def capture_map():
 paths=source_paths();need(len(paths)==len(set(map(str,paths))),"whole one-to-one actual source population")
 return {"source-%04d/%s"%(i,path.name):str(path) for i,path in enumerate(paths)}
def native_modules():
 path=ROOT/"tests/f64_clone_autograd_smoke_v1/binding.py"
 read(path,"b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b")
 return load(path,"unified3131_original_complete_native_primitives").native_modules()

def native_admission():
 spec=source_spec()
 module=load(SUCCESSOR_HERE/"admission.py","training_f32_joint3395_unchanged_complete_admission")
 need(module.SOURCE==dict(bytes=11117635,sha256=SOURCE),"entire actual admission has the same candidate")
 module.validate_inverse()
 return module

def _check_profile(value):
 frozen=json.loads(read(SUCCESSOR_HERE/"execution-lock.json","5eab42505342109fe43c55ae745e47d2a8cc837551d6e70c7de933c1885dbd7d"))
 need(value==frozen,"the complete actually observed3395 execution profile, without projections")
 need(value["schema"]=="heptatorch.training-f32-joint3395.observed-pair.v1" and value["status"]=="PASS_OBSERVED_COMPLETE_PAIR" and value["functions"]==3395 and value["math_profile"]=="avx2_ha" and value["source"]==dict(bytes=11117635,sha256=SOURCE),"explicit actual new source and math profile")
 need(value["native_application_executed"] is False and value["Torch_executed"] is False and value["numerical_qualification_transferred"] is False,"cold qualification remains separate from every numerical population")
 return value

def _observed_capture(observed):
 expected=observed["complete_readback"];path=Path(expected["path"])
 raw=read(path,expected["sha256"]);need(len(raw)==expected["bytes"],"entire original root admission proof")
 proof=json.loads(raw);actual=proof["actual"]
 need(proof["schema"]=="heptatorch.training-f32-joint3395.complete-paired-readback.v1" and proof["status"]=="PASS_COMPLETE_ACTUAL_PAIR_READBACK" and proof["all_original_source_products_modes_and_processes_read"] is True,"complete original observed product and source census")
 need(proof["native_application_executed"] is False and proof["Torch_executed"] is False and proof["numerical_qualification_transferred"] is False,"no parent numerical qualification transferred")
 need(actual["source"]==observed["source"] and actual["native"]==observed["native"] and actual["report"]==observed["paired_report"] and actual["units_per_build"]==observed["units"] and actual["products_per_build"]==observed["products"] and actual["cold_builds_repeated"] is False,"actual complete root proof matches the frozen image")
 for mapping in (actual["inputs"],proof["all_observer_sources"]):
  for name,want in mapping.items():
   path=Path(name);need(path.is_absolute(),"every captured original path is explicitly absolute")
   need(identity(path)==want,"every complete physical original admission input "+name)
 return proof

def profile(args):
 source_spec()
 need(args.execution_lock_sha256=="5eab42505342109fe43c55ae745e47d2a8cc837551d6e70c7de933c1885dbd7d","explicit whole actual execution-profile pin")
 original=_check_profile(json.loads(read(args.execution_lock,args.execution_lock_sha256)))
 value=dict(original)
 value["native_first"]=dict(ELF=original["native"],report=original["builds"]["native-first"])
 value["native_second"]=dict(ELF=original["native"],report=original["builds"]["native-second"])
 value["native_units"]=original["units"];value["native_processes"]=original["units"]+1
 value["complete_original_observed_profile"]=original
 return value

def bind_with_profile(args,observed):
 configure(args);source_spec();need(observed==profile(args),"the complete actual profile supplied to the shared reader")
 original=native_admission();paired=args.paired_report.parent
 need(args.binary==paired/"native-first/heptatorch" and args.build_report==paired/"native-first/build.json" and args.aggregate==paired/"composed/aggregate.hepta" and args.paired_report==paired/"report.json" and args.build_repository==original.REPO,"all explicit original actual cold paths; equal bytes at alternate paths are not substituted")
 need(identity(args.binary)==observed["native"] and identity(args.build_report)==observed["builds"]["native-first"] and identity(args.aggregate)==observed["source"] and identity(args.paired_report)==observed["paired_report"],"all actual complete first image and report identities")
 historical=_observed_capture(observed)
 admitted=original.admit(paired,args.execution_lock,args.execution_lock_sha256)
 need(admitted["source"]==observed["source"] and admitted["native"]==observed["native"] and admitted["report"]==observed["paired_report"] and admitted["units_per_build"]==observed["units"] and admitted["products_per_build"]==observed["products"],"fresh complete original root admission agrees with the original observation")
 captured={str(p) for p in source_paths()}
 need(set(admitted["inputs"])<=captured,"every actual current root-admission input is covered by the full producer capture")
 return dict(functions=3395,source_sha256=SOURCE,native_sha256=admitted["native"]["sha256"],units=admitted["units_per_build"],processes=admitted["units_per_build"]+1,
  complete_current3395_paired_cold_admission=admitted,complete_original_shared_binding_inverse=BINDING_DERIVATION,
  original_observer_complete_proof=dict(path=observed["complete_readback"]["path"],bytes=observed["complete_readback"]["bytes"],sha256=observed["complete_readback"]["sha256"],inputs=len(historical["actual"]["inputs"])),
  scope="Actual3395 complete source admission with four whole parent identities, complete Q60/3392/3348 inverses, all34 original producer files, original ScalarType routing, dense29 partition, and both complete94-product fresh cold trees. The original parent producers were not regenerated here. Every numerical population remains independent.")
def bind(args):
 observed=profile(args);value=bind_with_profile(args,observed)
 value["frozen_execution_profile"]=dict(identity=identity(args.execution_lock),complete_observed_profile=observed)
 value["all_actual_source_paths"]={str(p):identity(p) for p in source_paths()}
 return value
