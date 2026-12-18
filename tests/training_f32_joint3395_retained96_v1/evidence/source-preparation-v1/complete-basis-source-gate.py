#!/usr/bin/env python3
"""Import the complete retained96 source graph and original inverses without HIA or Torch execution."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated complete source reader")
 a.output.mkdir(parents=True,exist_ok=False)
 before={str(p):binding.identity(p) for p in binding.source_paths()};binding.save(a.output/"inputs-before.json",before)
 import cases,model,lifetime,engine,reader,paired_readback
 rows=cases.cases()
 binding.need(len(rows)==96 and sum(len(v["actions"]) for v in rows)==320 and sum(sum(x.startswith("backward") for x in v["actions"]) for v in rows)==160,"all original96 literal events")
 proof=model.SGD_SAVED_MODEL_DERIVATION
 binding.need(proof["whole_original_source_inverse"] and proof["original_model_file_unchanged"] and proof["every_original_numeric_Saved_gradient_lifetime_rollback_and_8_table_predicate_preserved"],"entire original Model/all84words/all8tables")
 modules={}
 for name in ("run","gate_stage","reference","reference_stage"):
  modules[name]=binding.load(HERE/(name+".py"),"retained96_complete_source_"+name)
 binding.need(engine.DERIVATION["full_original_source_inverse"] and lifetime.DERIVATION["full_original_source_inverse"] and reader.DERIVATION["whole_original_source_inverse"],"all complete original engine/lifetime/reference reader inverses")
 binding.need(modules["run"].DERIVATION["full_previous_run_inverse"] and modules["gate_stage"].DERIVATION["all_original_thresholds_timeouts_and_process_predicates_unchanged"],"entire original native/pure process coordinator and full resource profile")
 binding.need(binding.BINDING_DERIVATION["complete_shared_bind_delegated"] and binding._shared.HERE==binding.ROOT/"tests/unified3131_sgd_saved_v2" and binding.HERE==HERE,"real separate reference path with entire shared admission retained")
 for path in binding.source_paths():
  if path.suffix==".py":compile(binding.read(path),str(path),"exec",dont_inherit=True,optimize=0)
 after={str(p):binding.identity(p) for p in binding.source_paths()}
 binding.need(before==after,"all original/shared/new complete source identities before and after")
 binding.save(a.output/"inputs-after.json",after)
 result=dict(schema="heptatorch.retained96.complete-source-check.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  inputs_before=before,inputs_after=after,counts=cases.COUNTS,complete_model=proof,
  complete_binding=binding.BINDING_DERIVATION,complete_engine=engine.DERIVATION,
  complete_lifetime=lifetime.DERIVATION,complete_reader=reader.DERIVATION,
  complete_run=modules["run"].DERIVATION,complete_resource=modules["gate_stage"].DERIVATION,
  original_reference=modules["reference"].DERIVATION,original_reference_stage=modules["reference_stage"].DERIVATION,
  actual_Python_import_and_compile=True,cold_readback_executed=False,reference_readback_executed=False,native_executed=False,Torch_executed=False)
 binding.save(a.output/"report.json",result)
 print(json.dumps(dict(status=result["status"],sources=len(before),cases=96)),flush=True)
if __name__=="__main__":main()
