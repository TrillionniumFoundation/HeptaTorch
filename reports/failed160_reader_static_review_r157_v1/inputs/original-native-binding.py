"""Bind only the actual new image and complete old observers, sources, and cold trees."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
SOURCE="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"
def _load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
derive=_load(HERE/"derive.py","singlediv80_complete_original_inverse_helper")
cold=_load(HERE/"cold-reader.py","singlediv80_whole_original_cold_reader")
need,sha,identity,read,save,load=cold.need,cold.sha,cold.identity,cold.read,cold.save,cold.load
native_modules=cold.native_modules
def config():return json.loads(read(HERE/"runtime-config.json"))
def source_spec():
 index=json.loads(read(HERE/"source-index.json"));C=config()
 need(index["schema"]=="heptatorch.f64-singlelinear160.native-source.r156.v1","separate addition/subtraction observer source")
 original=json.loads(read(HERE/"original277-source-pins.json"))
 need(len(original)==277 and identity(HERE/"original277-source-pins.json")==C["original277_manifest"],"entire original96 helper population retained")
 for name,want in original.items():need(identity(ROOT/name)==want,"whole original source "+name)
 for name,want in index["files"].items():need(identity(HERE/name)==want,"whole new observer source "+name)
 proof=json.loads(read(HERE/"whole-source-inverses.json"))
 for name,row in proof["files"].items():
  before=read(HERE/row["basis"]);after=read(HERE/name)
  need(derive.pin(before)==row["original"] and derive.pin(after)==row["effective"],"complete source inverse endpoints")
  effective,restored=derive.apply(before,[(e["before"],e["after"],e["count"]) for e in row["edits"]],"whole division observer specialization")
  need(effective.encode()==after,"complete original source inverse "+name)
 return index
def source_paths():
 index=source_spec();C=config();original=json.loads(read(HERE/"original277-source-pins.json"))
 paths={ROOT/name for name in original}|{HERE/name for name in index["files"]}|{HERE/"source-index.json"}
 reference=Path(C["reference_root"])
 paths.update(reference/"source"/name for name in C["reference_source_files"])
 paths.add(reference/"source/source-index.json")
 paths.update(Path(C["cold_root"])/name for name in C["cold_source_files"])
 paths.update(Path(name) for name in C["fixed215_source_files"]);paths.add(Path(C["environment_path"]))
 return sorted(paths)
def capture_map():
 paths=source_paths();need(len(paths)==len(set(map(str,paths))),"entire one-to-one source census")
 return {"source-%04d/%s"%(i,p.name):str(p) for i,p in enumerate(paths)}
def arguments(parser):
 for name in ("binary","build-report","parent-source"):parser.add_argument("--"+name,type=Path,required=True)
 return parser
def configure(args):
 C=config()
 for name in ("binary","build_report","parent_source"):
  p=Path(getattr(args,name)).absolute();setattr(args,name,p);need(str(p)==C["arguments"][name],"only exact new build input "+name)
 return args
def bind(args):
 configure(args);source_spec();C=config();R=Path(C["cold_root"])
 for name,want in C["cold_files"].items():need(identity(R/name)==want,"entire actual paired source/compile/EOF report "+name)
 pair=json.loads(read(R/"paired/report.json"));outer=json.loads(read(R/"report.json"))
 need(pair["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and outer["status"]=="PASS_IDENTICAL_SINGLELINEAR3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS"
      and pair["source"]==outer["source"]==C["source"] and pair["native"]==outer["native"]==C["native"]
      and pair["complete_products_identical"] and pair["complete_products_and_reports_reread_after_both_builds"]
      and pair["all_inputs_unchanged"] and outer["all_inputs_unchanged"],"whole actual completed new cold evidence")
 first=cold.bind(args.binary,args.build_report,args.parent_source)
 second=cold.bind(R/"paired/native-second/heptatorch",R/"paired/native-second/build.json",args.parent_source)
 expected=json.loads(read(R/"expected-local-products.json"))
 inventory=load(R/"cold/original-cold.py","singlediv80_original_complete94_inventory").inventory
 need(len(expected)==94 and inventory(R/"paired/native-first")==expected==inventory(R/"paired/native-second"),"all188 complete products and modes equal actual local builds")
 for report in (pair,outer):
  for path,want in report["inputs"].items():need(identity(path)==want,"every original complete cold input unchanged")
 need(first["functions"]==second["functions"]==3400 and first["native_sha256"]==second["native_sha256"]==C["native"]["sha256"]
      and first["units"]==second["units"]==29 and first["processes"]==second["processes"]==30,"all original object/link/EOF predicates on both builds")
 first.update(complete_second_cold=second,entire_paired_report=identity(R/"paired/report.json"),
  entire_outer_cold_report=identity(R/"report.json"),complete_products_per_build=94,
  all188_products_and_modes_reread=True,source_body_recomposition_and_whole_parent_inverse_repeated=True,
  previous_numeric_qualification_transferred=False)
 return first
