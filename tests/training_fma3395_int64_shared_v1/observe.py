#!/usr/bin/env python3
"""Read every actual I64 argument cold product and all complete original source gates before freezing execution identities."""
import argparse,hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission
def save(path,value):
 with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sources(expected):
 raw=admission.read(HERE/'observer-source-lock.json')
 admission.need(admission.pin(raw)['sha256']==expected,'complete explicitly pinned observer source lock')
 lock=json.loads(raw);before={str(HERE/'observer-source-lock.json'):admission.pin(raw)}
 for name,want in lock['files'].items():
  path=Path(name);admission.need(not path.is_absolute() and '..' not in path.parts,'contained whole observer source')
  actual=admission.pin(admission.read(HERE/path));admission.need(actual==want,'every complete actual observer source '+name);before[str(HERE/path)]=actual
 originals=[admission.read(HERE/name) for name in ('basis-observe3271.py','basis-observe3368.py','basis-observe3395.py','basis-observe-fma.py')]
 expected=(dict(bytes=3950,sha256='daaa1506c04709f923fd7127c6e4fda872e2c47b2e7bfd8f11aca7a32495d68f'),dict(bytes=4622,sha256='74bebc8a699b24ede0190ffd0295d939cd2dbf28d266434b488ef4a8f2c12fb5'),dict(bytes=5122,sha256='cc40a9120ad5cc882e09e3badfe93dff1a17ae99522248a00de712b2b1f64219'),dict(bytes=5285,sha256='5562bbef27aebca53e4742b403374dd3a9b306c9e836cba8bf5edbf9e854ea41'))
 admission.need(all(admission.pin(raw)==want for raw,want in zip(originals,expected)),'all four whole original observer sources')
 chain=originals+[admission.read(__file__)]
 for original,derived,name in zip(chain,chain[1:],('original-observer3368-inverse.json','original-observer3395-inverse.json','original-observer-fma-inverse.json','observer-inverse.json')):
  origin=json.loads(admission.read(HERE/name))
  admission.need(admission.pin(original)==origin['basis'] and admission.pin(derived)==origin['derived'],'whole original observer source identities')
  inverse=derived
  for e in reversed(origin['edits']):
   before_text,after_text=e['before'].encode(),e['after'].encode();admission.need(inverse.count(after_text)==e['count'],'whole original observer inverse cardinality');inverse=inverse.replace(after_text,before_text)
  admission.need(inverse==original,'entire original observer source inverse')
 admission.validate_inverse()
 return before
def main():
 admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unchanged isolated complete readback')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('paired','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--source-lock-sha256',required=True);a=p.parse_args()
 before=sources(a.source_lock_sha256);a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 result=dict(status='FAIL_COMPLETE_COLD_READBACK_RETAINED',native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 try:
  pair_raw=admission.read(a.paired/'report.json');pair=json.loads(pair_raw)
  builds={label:admission.pin(admission.read(a.paired/label/'build.json')) for label in ('native-first','native-second')}
  part=json.loads(admission.read(a.paired/'partition/partition.json'))
  native=admission.pin(admission.read(a.paired/'native-first/heptatorch'))
  frozen=dict(source=admission.SOURCE,native=native,functions=3395,math_profile='avx2_ha',paired_report=admission.pin(pair_raw),builds=builds,units=part['units_planned'],products=pair['builds']['native-first']['product_count'])
  proof=admission._admit_observation(a.paired,frozen)
  admission.need(admission.read(a.paired/'report.json')==pair_raw,'whole actual pair report remains unchanged')
  admission.need({path:admission.pin(admission.read(path)) for path in before}==before,'entire observer source population unchanged')
  complete=dict(schema='heptatorch.training-fma3395-int64.complete-paired-readback.v1',status='PASS_COMPLETE_ACTUAL_PAIR_READBACK',actual=proof,all_observer_sources=before,all_original_source_products_modes_and_processes_read=True,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
  save(a.output/'complete-cold-readback.json',complete)
  profile=dict(schema='heptatorch.training-fma3395-int64.observed-pair.v1',status='PASS_OBSERVED_COMPLETE_PAIR',**frozen,complete_readback=dict(path=str((a.output/'complete-cold-readback.json').absolute()),**admission.pin(admission.read(a.output/'complete-cold-readback.json'))),native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
  save(a.output/'execution-lock.json',profile)
  result.update(status='PASS_OBSERVED_COMPLETE_PAIR',profile=admission.pin(admission.read(a.output/'execution-lock.json')),complete_readback=profile['complete_readback'],native=native,source=admission.SOURCE,units=frozen['units'],products=frozen['products'],all_complete_inputs_unchanged=True)
 except BaseException:
  result['traceback']=traceback.format_exc();raise
 finally:
  result['elapsed_seconds']=time.monotonic()-started;save(a.output/'report.json',result)
 print(json.dumps({k:result[k] for k in ('status','source','native','profile','units','products','elapsed_seconds')}),flush=True)
if __name__=='__main__':main()
