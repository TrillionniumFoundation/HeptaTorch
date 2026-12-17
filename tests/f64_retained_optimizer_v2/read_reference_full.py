#!/usr/bin/env python3
"""Read every actual retained96 observation and both complete physical P8 inventories."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,model,reader
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ("reference","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated actual reference admission")
 a.output.mkdir(parents=True,exist_ok=False)
 before={str(p):binding.identity(p) for p in binding.source_paths()}
 rows,observed,proof=reader.read_reference(a.reference)
 after={str(p):binding.identity(p) for p in binding.source_paths()}
 binding.need(before==after,"all complete reference reader sources unchanged")
 binding.save(a.output/"report.json",dict(schema="heptatorch.retained96.reference-readback.v1",status="PASS_COMPLETE_ACTUAL_REFERENCE_AND_PHYSICAL_CUSTODY",
  cases=len(rows),events=sum(len(row["results"]) for row in observed),actual_backward_calls=sum(row["actual_backward_calls"] for row in observed),
  actual_errors=sum(sum(e["status"]=="error" for e in row["results"]) for row in observed),
  complete_reference=proof,inputs_before=before,inputs_after=after,native_executed=False,Torch_executed=False))
 print(json.dumps(dict(status="PASS_COMPLETE_ACTUAL_REFERENCE_AND_PHYSICAL_CUSTODY",cases=len(rows))),flush=True)
if __name__=="__main__":main()
