#!/usr/bin/env python3
"""Complete shared3168 source admission; no cold build, native image, or Torch."""
import argparse,json,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 binding=adapter.install();spec=binding.source_spec()
 import paired_readback
 paths=binding.source_paths()
 before={str(p):binding.identity(p) for p in paths}
 production={str(binding.ROOT/p):binding.identity(binding.ROOT/p) for p in spec["complete_composition_producers"]}
 for path,expected in spec["complete_composition_producers"].items():binding.need(production[str(binding.ROOT/path)]==expected,"every whole production source")
 binding.need(binding.HERE==adapter.BASE and binding.SUCCESSOR_HERE==HERE and binding.ROOT==HERE.parents[1],"unchanged original reference root and explicit successor root")
 binding.need(binding.SOURCE=="d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09" and binding.PARENT=="78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88","whole exact3168 and3167 source identities")
 binding.need(len(binding.FIELDS)==len(set(binding.FIELDS)) and all(k in binding.FIELDS for k in ("parent-source","parameter-nan-source","parent3152","strided-source","binary-source","parent3150","parent3147","parent3146","parent3143","parent3131","parent3125","chain-parent","saved-donor","seed-parent","base3112")),"complete fifteen source arguments")
 compiled={}
 for name in spec["own_sources"]:
  path=HERE/name
  if path.suffix==".py":
   raw=binding.read(path);compile(raw,str(path),"exec",dont_inherit=True,optimize=0);compiled[name]=binding.derive.pin(raw)
 transitions=[("basis3125-inverse.json","basis-paired2806.py","basis-paired3125.py"),("basis3131-inverse.json","basis-paired3125.py","basis-paired3131.py"),("basis3143-inverse.json","basis-paired3131.py","basis-paired3143.py"),("basis3146-inverse.json","basis-paired3143.py","basis-paired3146.py"),("basis3147-inverse.json","basis-paired3146.py","basis-paired3147.py"),("basis3150-inverse.json","basis-paired3147.py","basis-paired3150.py"),("paired-build-inverse.json","basis-paired3150.py","paired-build-derived.py"),("launcher-origin.json","basis-launcher3150.py","build.py")]
 folder=binding.ROOT/"tools/current_runtime/current_f64_sgd_empty_v1";inverses=[]
 for proof_name,source_name,target_name in transitions:
  proof=json.loads(binding.read(folder/proof_name));raw=binding.read(folder/source_name)
  binding.need(binding.derive.pin(raw)=={k:proof["basis"][k] for k in ("bytes","sha256")},"complete old paired producer identity")
  text,inverse=binding.derive.apply(raw,[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"complete paired producer inverse")
  binding.need(text.encode()==binding.read(folder/target_name) and binding.derive.pin(text.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"each complete actual paired producer")
  compile(text,str(folder/target_name),"exec",dont_inherit=True,optimize=0)
  inverses.append(dict(source=source_name,target=target_name,proof=inverse))
 final_driver,final_folder,all_extension_inverses=paired_readback.extension_builders(binding.ROOT,binding,binding.read(folder/"paired-build-derived.py"),{})
 binding.need(final_driver.encode()==binding.read(final_folder/"paired-build-derived.py") and final_folder==binding.ROOT/Path(binding.COMPOSER).parent,"two complete successor builders plus all original layers")
 compile(final_driver,str(final_folder/"paired-build-derived.py"),"exec",dont_inherit=True,optimize=0)
 rejected=False
 try:binding.profile(types.SimpleNamespace(execution_lock=HERE/"execution-lock.json",execution_lock_sha256=binding.identity(HERE/"execution-lock.json")["sha256"]))
 except ValueError:rejected=True
 binding.need(rejected,"unobserved profile cannot confer native admission")
 after={path:binding.identity(path) for path in before}
 binding.need(before==after and production=={path:binding.identity(path) for path in production},"all full source inputs unchanged")
 binding.need("torch" not in sys.modules,"no Torch during source admission")
 result=dict(schema="heptatorch.current3168.shared-native.source.v1",status="PASS_COMPLETE_SHARED_SOURCE_ONLY",original_sources=len(spec["original_sources"]),sources=before,production=production,compiled=compiled,binding_inverse=binding.BINDING_DERIVATION,paired_reader_inverse=paired_readback.DERIVATION,complete_seven_builder_and_launcher_inverses=inverses,complete_two_successor_builder_and_launcher_inverses=all_extension_inverses,unobserved_profile_rejected=True,all_complete_inputs_unchanged=True,actual_native_executed=False,actual_Torch_executed=False,complete_cold_readback_executed=False,qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
 binding.save(a.output/"report.json",result)
 print(json.dumps(dict(status=result["status"],sources=len(before),production=len(production),whole_builder_inverses=len(inverses),elapsed_seconds=result["elapsed_seconds"])),flush=True)
if __name__=="__main__":main()
