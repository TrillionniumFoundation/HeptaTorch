#!/usr/bin/env python3
"""Read every physical inherited producer before freezing this new union."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise ValueError(message)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated whole-input freezer')
 original=(HERE/'inherited-inputs.json').read_bytes();record=json.loads(original)
 need(record['schema']=='heptatorch.f64-training-union.complete-inherited-inputs.v1','whole inherited source contract')
 files={}
 for relative,expected in record['files'].items():
  path=ROOT/relative;need(path.is_file() and not path.is_symlink(),'regular whole inherited file '+relative)
  need(pin(path.read_bytes())==expected,'complete inherited producer '+relative);files[relative]=expected
 for name in ('graft.py','compose.py','freeze_lock.py','README.md','inherited-inputs.json'):
  path=HERE/name;files[str(path.relative_to(ROOT))]=pin(path.read_bytes())
 need((HERE/'inherited-inputs.json').read_bytes()==original,'complete inherited declaration unchanged')
 need(all(pin((ROOT/relative).read_bytes())==expected for relative,expected in files.items()),'every physical input unchanged after full read')
 lock=dict(schema='heptatorch.f64-training-union.complete-inputs.v1',files=files,
  complete_donor_inputs=record['complete_donor_inputs'],actual_frozen_sources=len(files),
  native_executed=False,Torch_executed=False,runtime_qualified=False)
 raw=(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode();path=HERE/'inputs-lock.json'
 if path.exists():need(path.read_bytes()==raw,'existing freeze must be the exact whole new input set')
 else:
  with path.open('xb') as f:f.write(raw)
 print(json.dumps(dict(status='PASS_COMPLETE_PHYSICAL_SOURCE_FREEZE',inputs=len(files),lock=pin(raw))),flush=True)
if __name__=='__main__':main()
