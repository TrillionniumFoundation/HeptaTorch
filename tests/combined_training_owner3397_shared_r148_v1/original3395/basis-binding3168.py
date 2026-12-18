"""Explicit whole3168 fifteen-source composition and both complete original cold builds.

No ELF is predicted. A separate complete readback records an observed execution
profile; native and pure entrypoints require its complete caller-pinned bytes.
"""
import argparse,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
import derive
SUCCESSOR_HERE=Path(__file__).resolve().parent
ROOT=SUCCESSOR_HERE.parents[1]
HERE=ROOT/"tests/unified3131_sgd_saved_v2"
SOURCE="d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09"
PARENT="78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88"
COMPOSER="tools/current_runtime/f64_training_union_v2/compose.py"
FIELDS=('binary', 'build-report', 'parent-source', 'parameter-nan-source', 'parent3152', 'strided-source', 'binary-source', 'parent3150', 'parent3147', 'parent3146', 'parent3143', 'parent3131', 'parent3125', 'chain-parent', 'saved-donor', 'seed-parent', 'base3112', 'aggregate', 'paired-report', 'build-repository', 'execution-lock')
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
 need(value["schema"]=="heptatorch.current3168.complete-native.source-lock.v1" and value["source"]==dict(bytes=10356583,sha256=SOURCE),"one explicitly fixed candidate source")
 for path,pin in value["original_sources"].items():need(identity(ROOT/path)==pin,"every complete frozen original helper "+path)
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
 spec=source_spec();paths={ROOT/p for p in spec["original_sources"]}|{SUCCESSOR_HERE/p for p in spec["own_sources"]}
 if _ARGS is not None:
  import paired_readback
  paths.update(paired_readback.source_paths(_ARGS,sys.modules[__name__],spec["complete_composition_producers"]))
  paths.add(_ARGS.execution_lock)
  input_lock=json.loads(read(_ARGS.build_repository/Path(COMPOSER).parent/"inputs-lock.json"))
  for relative,expected in input_lock["files"].items():
   path=_ARGS.build_repository/relative
   need(identity(path)==expected,"every fixed complete composition producer")
   paths.add(path)
 return sorted(paths)
def capture_map():
 paths=source_paths();need(len(paths)==len(set(map(str,paths))),"whole one-to-one actual source population")
 return {"source-%04d/%s"%(i,path.name):str(path) for i,path in enumerate(paths)}
def native_modules():
 path=ROOT/"tests/f64_clone_autograd_smoke_v1/binding.py"
 read(path,"b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b")
 return load(path,"unified3131_original_complete_native_primitives").native_modules()
def original_binding(args):
 path=ROOT/"tests/f64_clone_autograd_smoke_v1/binding.py"
 raw=read(path,"b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b")
 edits=[
  ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"','SOURCE = "'+SOURCE+'"',1),
  ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"','PARENT = "'+PARENT+'"',1),
  ('report["functions"]==2724','report["functions"]==3168',1),
  ('functions=2724','functions=3168',1),
  ('source=directory.parent/"aggregate.hepta"','source=ACTUAL_AGGREGATE',1),
  ('composer=load(ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py","f64clone_smoke_whole_composition")',
   'composer=load(BUILD_REPOSITORY/"'+COMPOSER+'","union_current_whole3168_composition")',1),
  ('generated,proof=composer.compose(parent_source)',
   'generated,proof=composer.compose(parent_source,PARAMETER_NAN_SOURCE,PARENT3152,STRIDED_SOURCE,BINARY_SOURCE,PARENT3150,PARENT3147,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)',1)]
 text,proof=derive.apply(raw,edits,"whole original native source/object/stream/ELF/cold reader")
 module=types.ModuleType("unified3131_complete_original_cold");module.__file__=str(path)
 module.__dict__.update(BUILD_REPOSITORY=args.build_repository,ACTUAL_AGGREGATE=args.aggregate,PARAMETER_NAN_SOURCE=args.parameter_nan_source,PARENT3152=args.parent3152,STRIDED_SOURCE=args.strided_source,BINARY_SOURCE=args.binary_source,PARENT3150=args.parent3150,PARENT3147=args.parent3147,PARENT3146=args.parent3146,PARENT3143=args.parent3143,PARENT3131=args.parent3131,PARENT3125=args.parent3125,CHAIN_PARENT=args.chain_parent,
                       SAVED_DONOR=args.saved_donor,SEED_PARENT=args.seed_parent,BASE3112=args.base3112)
 exec(compile(text,str(path)+":explicit-fifteen-complete-sources","exec",dont_inherit=True,optimize=0),module.__dict__)
 return module,proof
def profile(args):
 value=json.loads(read(args.execution_lock,args.execution_lock_sha256))
 need(value["schema"]=="heptatorch.current3168.complete-native.observed-paired-cold.v1"
      and value["status"]=="FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE"
      and value["source"]==dict(bytes=10356583,sha256=SOURCE)
      and value["observed_by_complete_reader"] is True,"actual completed cold objects must be independently observed, never predicted")
 return value
def bind_with_profile(args,observed):
 configure(args);spec=source_spec()
 need(identity(args.binary)==observed["native_first"]["ELF"] and identity(args.build_report)==observed["native_first"]["report"],"whole observed first native image/report")
 need(identity(args.aggregate)==observed["source"],"whole fixed aggregate, never substituted predecessor")
 original,inverse=original_binding(args)
 first=original.bind(args.binary,args.build_report,args.parent_source)
 need(first["functions"]==3168 and first["source_sha256"]==SOURCE
      and first["units"]==observed["native_units"] and first["processes"]==observed["native_processes"]
      and observed["native_processes"]==observed["native_units"]+1,"all actual candidate units and complete compiler/linker streams")
 import paired_readback
 pair=paired_readback.paired_readback(args,original,first,sys.modules[__name__],observed,spec["complete_composition_producers"])
 first["complete_current3168_paired_cold_admission"]=pair
 first["whole_original_cold_reader_inverse"]=inverse
 first["whole_original_3131_binding_inverse"]=BINDING_DERIVATION
 first["whole_original_paired_reader_inverse"]=paired_readback.DERIVATION
 first["scope"]="Actual3168 full fifteen-input composition and both entire fresh cold trees; no older numerical qualification is transferred"
 return first
def bind(args):
 observed=profile(args);value=bind_with_profile(args,observed)
 value["frozen_execution_profile"]=dict(identity=identity(args.execution_lock),complete_observed_profile=observed)
 value["all_actual_source_paths"]={str(p):identity(p) for p in source_paths()}
 return value
