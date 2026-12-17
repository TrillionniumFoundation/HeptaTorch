#!/usr/bin/env python3
"""Complete shared3150 source admission; no cold build, native image, or Torch."""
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
 binding.need(binding.SOURCE=="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3" and binding.PARENT=="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0","whole exact3150 and3147 source identities")
 binding.need(len(binding.FIELDS)==len(set(binding.FIELDS)) and all(k in binding.FIELDS for k in ("parent-source","parent3147","parent3146","parent3143","parent3131","parent3125","chain-parent","saved-donor","seed-parent","base3112")),"complete nine source arguments")
 compiled={}
 for name in spec["own_sources"]:
  path=HERE/name
  if path.suffix==".py":
   raw=binding.read(path);compile(raw,str(path),"exec",dont_inherit=True,optimize=0);compiled[name]=binding.derive.pin(raw)
 transitions=[("basis3125-inverse.json","basis-paired2806.py","basis-paired3125.py"),("basis3131-inverse.json","basis-paired3125.py","basis-paired3131.py"),("basis3143-inverse.json","basis-paired3131.py","basis-paired3143.py"),("basis3146-inverse.json","basis-paired3143.py","basis-paired3146.py"),("basis3147-inverse.json","basis-paired3146.py","basis-paired3147.py"),("basis3150-inverse.json","basis-paired3147.py","basis-paired3150.py"),("paired-build-inverse.json","basis-paired3150.py","paired-build-derived.py"),("build-wrapper-inverse.json","basis-wrapper3147.py","build.py"),("launcher-origin.json","basis-launcher3150.py","build.py")]
 folder=binding.ROOT/Path(binding.COMPOSER).parent;inverses=[]
 for proof_name,source_name,target_name in transitions:
  current_folder=binding.ROOT/"tools/current_runtime/current_f64_retained_optimizer_v1" if proof_name=="build-wrapper-inverse.json" else folder
  proof=json.loads(binding.read(current_folder/proof_name));raw=binding.read(current_folder/source_name)
  binding.need(binding.derive.pin(raw)=={k:proof["basis"][k] for k in ("bytes","sha256")},"complete old paired producer identity")
  text,inverse=binding.derive.apply(raw,[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"complete paired producer inverse")
  binding.need(text.encode()==binding.read(current_folder/target_name) and binding.derive.pin(text.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"each complete actual paired producer")
  compile(text,str(current_folder/target_name),"exec",dont_inherit=True,optimize=0)
  inverses.append(dict(source=source_name,target=target_name,proof=inverse))
 rejected=False
 try:binding.profile(types.SimpleNamespace(execution_lock=HERE/"execution-lock.json",execution_lock_sha256=binding.identity(HERE/"execution-lock.json")["sha256"]))
 except ValueError:rejected=True
 binding.need(rejected,"unobserved profile cannot confer native admission")
 after={path:binding.identity(path) for path in before}
 binding.need(before==after and production=={path:binding.identity(path) for path in production},"all full source inputs unchanged")
 binding.need("torch" not in sys.modules,"no Torch during source admission")
 result=dict(schema="heptatorch.current3151.shared-native.source.v1",status="PASS_COMPLETE_SHARED_SOURCE_ONLY",original_sources=len(spec["original_sources"]),sources=before,production=production,compiled=compiled,binding_inverse=binding.BINDING_DERIVATION,paired_reader_inverse=paired_readback.DERIVATION,complete_seven_builder_and_two_launcher_inverses=inverses,unobserved_profile_rejected=True,all_complete_inputs_unchanged=True,actual_native_executed=False,actual_Torch_executed=False,complete_cold_readback_executed=False,qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
 binding.save(a.output/"report.json",result)
 print(json.dumps(dict(status=result["status"],sources=len(before),production=len(production),whole_builder_inverses=len(inverses),elapsed_seconds=result["elapsed_seconds"])),flush=True)
if __name__=="__main__":main()
