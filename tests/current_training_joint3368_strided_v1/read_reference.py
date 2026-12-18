#!/usr/bin/env python3
"""Read the entire new56 physical reference; never run Torch or a native image."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
import reader
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--reference",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated complete reference reader")
 a.output.mkdir(parents=True,exist_ok=False)
 rows,observed,proof=reader.read_reference(a.reference)
 result=dict(status="PASS_COMPLETE_STRIDED56_REFERENCE_ONLY",cases=len(rows),events=sum(len(x["results"]) for x in observed),proof=proof,native_executed=False,Torch_executed=False)
 binding.save(a.output/"report.json",result);print(json.dumps({k:result[k] for k in ("status","cases","events")}),flush=True)
if __name__=="__main__":main()
