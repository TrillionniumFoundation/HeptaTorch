#!/usr/bin/env python3
"""Compile/import all new gates and verify complete original inverses without native or Torch."""
import argparse,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole-source check")
 args.output.mkdir(parents=True,exist_ok=False)
 spec=binding.source_spec();before={str(p):binding.identity(p) for p in binding.source_paths()}
 binding.save(args.output/"inputs-before.json",before)
 import cases,model,lifetime,engine,reader,paired_readback
 rows=cases.cases()
 binding.need(len(rows)==56 and sum(len(row["actions"]) for row in rows)==224,"all fixed literal interactions")
 binding.need(all(s["constant_release"]==("before-first-backward" if s["operation"]=="mul" else None) for s in rows),"all explicit original constant release points")
 model_proof=model.SGD_SAVED_MODEL_DERIVATION
 binding.need(model_proof["whole_original_source_inverse"] and model_proof["every_original_numeric_Saved_gradient_lifetime_rollback_and_8_table_predicate_preserved"],"entire original Model, no field projection")
 for item in (engine,reader,paired_readback):
  binding.need(item.DERIVATION["whole_original_source_inverse"],"every entire original adapter inverse")
 for name in spec["own_sources"]:
  if name.endswith(".py"):compile(binding.read(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 run=binding.load(HERE/"run.py","unified3131_source_only_full_run")
 reference=binding.load(HERE/"reference.py","unified3131_source_only_reference")
 resource=binding.load(HERE/"gate_stage.py","unified3131_source_only_original_resource")
 refstage=binding.load(HERE/"reference_stage.py","unified3131_source_only_reference_stage")
 binding.need(run.DERIVATION["whole_original_105_wrapper_inverse"] and run.scope["DERIVATION"]["entire_original_source_inverse"],"both complete original orchestration layers")
 binding.need(reference.DERIVATION["whole_original_reference_inverse"] and reference.scope["DERIVATION"]["entire_original_source_inverse"],"both complete original reference layers")
 binding.need(resource.DERIVATION["all_original_resource_thresholds_and_timeouts_unchanged"],"entire original full56 resource gates")
 # Compiles and fully inverts the original cold reader only. No path below is
 # read and no actual aggregate/ELF/cold report is manufactured or accepted.
 symbolic=types.SimpleNamespace(build_repository=binding.ROOT,aggregate=Path("/UNOBSERVED/aggregate.hepta"),
  chain_parent=Path("/UNOBSERVED/chain3118.hepta"),saved_donor=Path("/UNOBSERVED/donor3061.hepta"),
  seed_parent=Path("/UNOBSERVED/seed2812.hepta"),base3112=Path("/UNOBSERVED/base3112.hepta"))
 _,cold_inverse=binding.original_binding(symbolic)
 binding.need(cold_inverse["whole_original_source_inverse"],"entire original cold reader is restorable")
 after={path:binding.identity(path) for path in before}
 binding.need(before==after,"all complete static inputs unchanged")
 binding.save(args.output/"inputs-after.json",after)
 report=dict(schema="heptatorch.unified3131.sgd-saved.source-check.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  counts=cases.COUNTS,inputs_before=before,inputs_after=after,
  complete_Model=model_proof,complete_engine=engine.DERIVATION,complete_reference_reader=reader.DERIVATION,
  complete_pair_reader=paired_readback.DERIVATION,complete_cold_inverse=cold_inverse,
  complete_driver=run.DERIVATION,complete_original_driver=run.scope["DERIVATION"],
  complete_reference=reference.DERIVATION,complete_original_reference=reference.scope["DERIVATION"],
  complete_resource=resource.DERIVATION,complete_reference_stage=refstage.DERIVATION,
  actual_Python_source_check=True,native_executed=False,Torch_executed=False,cold_readback_executed=False,
  numerical_qualification=False,unknown_ELF_not_filled=True)
 binding.save(args.output/"report.json",report)
 print(json.dumps(dict(status=report["status"],inputs=len(before),cases=56)),flush=True)
if __name__=="__main__":main()
