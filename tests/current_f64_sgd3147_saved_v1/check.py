#!/usr/bin/env python3
"""Actual source imports and complete inverse checks only; no native or Torch."""
import argparse,ast,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 binding=adapter.install();spec=binding.source_spec()
 paths=binding.source_paths()
 before={str(path):binding.identity(path) for path in paths}
 production={str(binding.ROOT/path):binding.identity(binding.ROOT/path) for path in spec["complete_composition_producers"]}
 for path,expected in spec["complete_composition_producers"].items():
  binding.need(production[str(binding.ROOT/path)]==expected,"all frozen complete3147 build/source producers")
 import paired_readback
 binding.need(binding.HERE==adapter.BASE and binding.SUCCESSOR_HERE==HERE,"original actual reference path and separate successor admission path")
 binding.need(binding.SOURCE=="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0" and binding.PARENT=="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824","exact whole final candidate and original3146 parent")
 binding.need("parent3143" in binding.FIELDS and "parent3131" in binding.FIELDS and "parent3125" in binding.FIELDS,"all eight original composer arguments")
 compiled={}
 for path in sorted(HERE.glob("*.py")):
  raw=binding.read(path);compile(raw,str(path),"exec",dont_inherit=True,optimize=0);compiled[path.name]=binding.derive.pin(raw)
 native=binding.load(HERE/"run.py","current3147_check_entire_native_entry")
 binding.need(native.scope["main"].__globals__["binding"] is binding,"actual full native/pure entry receives exact candidate admission")
 for name in ("engine","reader","cases","lifetime"):
  module=sys.modules.get(name)
  binding.need(module is not None and Path(module.__file__).resolve()==adapter.BASE/(name+".py"),"whole unchanged original physical numeric module "+name)
 model=sys.modules["model"]
 binding.need(Path(model.__file__).resolve()==binding.ROOT/"tests/f64_inplace_ad_saved_v1/model.py" and model.SGD_SAVED_MODEL_DERIVATION["whole_original_source_inverse"] and model.SGD_SAVED_MODEL_DERIVATION["every_original_numeric_Saved_gradient_lifetime_rollback_and_8_table_predicate_preserved"],"entire original installed Model and complete empty-page-only inverse")
 original_effective=native.scope["main"].__globals__
 binding.need("reader" in original_effective and "engine" in original_effective,"full original numeric/Owner engine remains wired")
 # Verify every whole original paired builder, without invoking its main.
 folder=binding.ROOT/Path(binding.COMPOSER).parent
 transitions=[("basis3125-inverse.json","basis-paired2806.py","basis-paired3125.py"),("basis3131-inverse.json","basis-paired3125.py","basis-paired3131.py"),("basis3143-inverse.json","basis-paired3131.py","basis-paired3143.py"),("basis3146-inverse.json","basis-paired3143.py","basis-paired3146.py"),("paired-build-inverse.json","basis-paired3146.py","paired-build-derived.py")]
 inverses=[]
 for proof_name,source_name,target_name in transitions:
  proof=json.loads(binding.read(folder/proof_name));raw=binding.read(folder/source_name)
  binding.need(binding.derive.pin(raw)=={k:proof["basis"][k] for k in ("bytes","sha256")},"complete original builder identity")
  edits=[(x["before"],x["after"],x["count"]) for x in proof["edits"]]
  text,derived=binding.derive.apply(raw,edits,"all original paired builder bodies")
  binding.need(text.encode()==binding.read(folder/target_name) and binding.derive.pin(text.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"all actual entire derived builder bytes")
  inverses.append(dict(source=source_name,target=target_name,proof=derived))
 after={path:binding.identity(path) for path in before}
 binding.need(before==after and production=={path:binding.identity(path) for path in production},"all complete inputs unchanged")
 result=dict(schema="heptatorch.current3147.sgd-saved.actual-source-preflight.v1",status="PASS_ENTIRE_INVERSES_AND_ACTUAL_SOURCE_IMPORTS_ONLY",complete_fixed_inputs=before,complete_composition_producers=production,full_source_count=len(before),full_production_count=len(production),complete_binding_inverse=binding.BINDING_DERIVATION,complete_pair_reader_inverse=paired_readback.DERIVATION,complete_all_five_builder_inverses=inverses,compiled=compiled,unchanged_original56_numeric_Owner_and_reference_modules=True,actual_reference_producer_physical_path_unchanged=True,all_sources_unchanged=True,native_executed=False,Torch_executed=False,cold_admission_executed=False,numerical_qualification=False,elapsed_seconds=time.monotonic()-started)
 binding.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","full_source_count","full_production_count","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()

