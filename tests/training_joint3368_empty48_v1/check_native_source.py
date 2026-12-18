#!/usr/bin/env python3
"""Admit all original modules, full runner inverse and exact48 literal packets without execution."""
import argparse,gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--lock-sha256',required=True);p.add_argument('--observations',type=Path,required=True)
 p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source gate')
 a.output.mkdir(parents=True,exist_ok=False)
 paths,before=binding.source_admit(a.lock_sha256)
 import admission,cases,engine,reader,reader3152,run
 binding.need(run.DERIVATION['whole_original_source_inverse'],'full original native/replay coordinator inverse')
 native,wire=binding.native_modules();model=binding.original_model()
 data=gzip.decompress(binding.read(a.observations,reader.OBSERVATIONS));rows=[json.loads(x) for x in data.splitlines()]
 samples=cases.cases();binding.need(len(rows)==len(samples)==48,'all48 actual records')
 for sample,row in zip(samples,rows):
  binding.need(row['input_sha256']==cases.digest(sample) and row['id']==sample['id'],'every literal exact48 case')
  for key in ('parameter','alias'):model.reference_value(row['initial'][key])
  packet=wire.packet([engine.factory(wire,row['initial']['parameter']['snapshot'])])
  binding.need(isinstance(packet,bytes) and packet.startswith(b'HTORCH03'),'complete original wire factory packet')
 compiled={}
 for name in ('binding.py','engine.py','owner_commit.py','reader.py','reader3152.py','admission.py','run.py','check_native_source.py'):
  raw=binding.read(HERE/name);compile(raw,str(HERE/name),'exec',dont_inherit=True,optimize=0);compiled[name]=binding.pin(raw)
 binding.need(binding.census(paths)==before and 'torch' not in sys.modules and 'numpy' not in sys.modules,'all source inputs unchanged without numerical execution')
 report=dict(status='PASS_EMPTY48_COMPLETE_NATIVE_SOURCE_ONLY',sources=before,compiled=compiled,
             full_original_session_coordinator_inverse=run.DERIVATION,actual_reference_records_read=48,
             actual_reference_geometry_and_factory_payload_checks=48,all_inputs_unchanged=True,
             native_executed=False,Torch_executed=False,full_cold_readback_executed=False)
 binding.save(a.output/'report.json',report)
 print(json.dumps({k:report[k] for k in ('status','actual_reference_records_read','native_executed','Torch_executed')}),flush=True)
if __name__=='__main__':main()
