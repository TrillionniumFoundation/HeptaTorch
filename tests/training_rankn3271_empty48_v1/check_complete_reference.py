#!/usr/bin/env python3
"""Pure full48 reference admission, before any native application launch."""
import argparse,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,reader3152
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated full reference admission')
 samples,actual,reference=reader3152.read_reference(a.reference)
 binding.save(a.output/'report.json',dict(status='PASS_COMPLETE_ACTUAL_EMPTY48_REFERENCE',cases=len(samples),actual_sgd_steps=sum(r['actual_sgd_calls'] for r in actual),complete_reference=reference,native_executed=False,Torch_executed=False))
 print('PASS_COMPLETE_ACTUAL_EMPTY48_REFERENCE',flush=True)
if __name__=='__main__':main()
