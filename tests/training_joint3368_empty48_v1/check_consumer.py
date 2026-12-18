#!/usr/bin/env python3
"""Check complete original48 bodies and both whole binding inverses."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,admission
def main():
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete consumer check')
 record=json.loads(binding.read(HERE/'consumer-derivation.json'))
 original=binding.ROOT/'tests/f64_sgd_empty_commit_v2'
 for name,expected in record['unchanged_original_files'].items():
  binding.need(binding.read(HERE/name,expected)==binding.read(original/name,expected),'whole unchanged original observer '+name)
 for step in record['derived']:
  prior=binding.read(binding.ROOT/step['original_path'],step['original'])
  text,proof=admission.cold.derive.apply(prior,[(e['before'],e['after'],e['count']) for e in step['edits']],'whole original empty48 consumer binding')
  binding.need(text.encode()==binding.read(HERE/step['path'],step['derived']) and proof['whole_original_source_inverse'],'complete consumer binding inverse')
 binding.need(admission.cold.SOURCE==binding.SOURCE==record['source']['sha256'],'same actual3368 source')
 binding.need(binding.NATIVE is None,'no predecessor or predicted ELF')
 upgrade=json.loads(binding.read(HERE/'upgrade-inverse.json'))
 for step in upgrade['derived']:
  basis=binding.read(HERE/step['basis'],step['original'])
  text,inverse=admission.cold.derive.apply(basis,[(e['before'],e['after'],e['count']) for e in step['edits']],'complete prior3168 consumer inverse')
  binding.need(text.encode()==binding.read(HERE/step['path'],step['derived']) and inverse['whole_original_source_inverse'],'complete prior3168 whole file preserved')
 current_upgrade=json.loads(binding.read(HERE/'upgrade3271-inverse.json'))
 for step in current_upgrade['derived']:
  basis=binding.read(HERE/step['basis'],step['original'])
  text,inverse=admission.cold.derive.apply(basis,[(e['before'],e['after'],e['count']) for e in step['edits']],'complete prior3271 consumer inverse')
  binding.need(text.encode()==binding.read(HERE/step['path'],step['derived']) and inverse['whole_original_source_inverse'],'complete prior3271 whole file preserved')
 admission.cold.native_admission().validate_inverse()
 import run,gate_stage,engine,reader3152
 binding.need(run.DERIVATION['whole_original_source_inverse'] and gate_stage.DERIVATION['whole_original_source_inverse'],'entire original session coordinator and resource gate')
 binding.need('torch' not in sys.modules and 'numpy' not in sys.modules,'source-only admission')
 print(json.dumps(dict(status='PASS_COMPLETE_EMPTY48_UNION_CONSUMER_SOURCE',unchanged_original_files=len(record['unchanged_original_files']),whole_binding_inverses=len(record['derived']),full_original_runner_inverse=True,full_original_resource_gate_inverse=True,actual_native_executed=False,actual_Torch_executed=False)),flush=True)
if __name__=='__main__':main()
