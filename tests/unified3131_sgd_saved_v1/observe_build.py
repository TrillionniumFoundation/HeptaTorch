#!/usr/bin/env python3
"""Read both entire actual cold trees and write an observed profile; never execute a native image."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in binding.FIELDS:
  if name!="execution-lock":parser.add_argument("--"+name,type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated full cold readback")
 for k,v in vars(args).items():
  if isinstance(v,Path):setattr(args,k,v.absolute())
 args.output.mkdir(parents=True,exist_ok=False)
 args.execution_lock=HERE/"execution-lock.json";args.execution_lock_sha256=binding.identity(args.execution_lock)["sha256"]
 binding.configure(args)
 before={str(p):binding.identity(p) for p in binding.source_paths()}
 binding.save(args.output/"inputs-before.json",before)
 raw=binding.read(args.paired_report);pair=json.loads(raw)
 second=Path(pair["builds"]["native-second"]["path"])
 first=json.loads(binding.read(args.build_report))
 provisional=dict(schema="heptatorch.unified3131.sgd-saved.observed-paired-cold.v1",
  status="PENDING_COMPLETE_READER",source=binding.identity(args.aggregate),paired_report=binding.identity(args.paired_report),
  native_first=dict(ELF=binding.identity(args.binary),report=binding.identity(args.build_report)),
  native_second=dict(ELF=binding.identity(second/"heptatorch"),report=binding.identity(second/"build.json")),
  native_units=first["units_planned"],native_processes=len(first["processes"]),paired_artifacts=pair["paired_artifacts"],
  observed_by_complete_reader=False,actual_native_or_Torch_executed_here=False)
 # These provisional fields come from real files and are accepted only after
 # the entire original source, two cold readers and every product below pass.
 complete=binding.bind_with_profile(args,provisional)
 after={p:binding.identity(p) for p in before};binding.save(args.output/"inputs-after.json",after)
 binding.need(before==after and binding.read(args.paired_report)==raw,"whole source/reports/cold inputs before and after")
 binding.save(args.output/"complete-cold-readback.json",complete)
 provisional.update(status="FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE",observed_by_complete_reader=True,
                    complete_readback=binding.identity(args.output/"complete-cold-readback.json"),
                    inputs_unchanged=True,all_original_paired_products_read=True,numerical_qualification=False)
 binding.save(args.output/"execution-lock.json",provisional)
 print(json.dumps(dict(status=provisional["status"],profile=binding.identity(args.output/"execution-lock.json"))),flush=True)
if __name__=="__main__":main()
