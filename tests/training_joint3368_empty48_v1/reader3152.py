"""Preserve the full original48 reader and pin both actually completed Oracle phases."""
import json,sys
from pathlib import Path
import binding
binding.read(binding.HERE/'reader.py','ddd657aa7ef2cedf0f51e0036117282d9d7ba74729b44f49f734434445d06801')
import reader
PINS={'before':dict(bytes=48897,sha256='d80efe0cf49f242aa731dad1619f39733fe4481f56a10a293fedcccbfa6a65c9'),
      'after':dict(bytes=48897,sha256='e8fc58d851112b52ca9ba9c60b6db2ed1ba6765580edb59586309dfdaeb5ab77')}
def read_reference(path):
 root=Path(path);physical={}
 for phase,pin in PINS.items():
  raw=binding.read(root/('oracle-'+phase)/'report.json',pin);report=json.loads(raw)
  checks=report['original_eleven_checks']
  binding.need(len(checks)==11 and all(value is True for value in checks.values()),
               'all eleven original checks explicitly passed')
  rows={}
  for source,expected in report['inputs'].items():
   actual=binding.identity(source)
   binding.need(actual=={k:expected[k] for k in ('bytes','sha256')},'every actual physical Oracle source unchanged')
   rows[source]=actual
  physical[phase]=rows
 binding.need(physical['before']==physical['after'],'all actual physical Oracle inputs equal across capture')
 samples,actual,complete=reader.read_reference(path)
 for phase,pin in PINS.items():binding.read(root/('oracle-'+phase)/'report.json',pin)
 binding.need('torch' not in sys.modules and 'numpy' not in sys.modules,'pure complete reader imports no Torch or NumPy')
 complete['exact_original_phase_reports']=PINS
 complete['all_original_physical_inputs_rebound']=physical['before']
 return samples,actual,complete
