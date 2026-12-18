#!/usr/bin/env python3
"""Check every original application source and both complete controller inverses."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError('original isolated source check')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 proofs={};before={}
 for name in ('run32.py','run-f32.py'):
  m=load('actual3271_'+name.replace('.','_').replace('-','_'),HERE/name)
  m.need(m.SOURCE=='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55' and m.IMAGE=='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571','actual built3271 source and image')
  index=m.source_admit(a.source_index_sha256);proofs[name]=dict(source_index=index,controller_inverse=m.complete_controller_inverse())
  for f in HERE.rglob('*'):
   if f.is_file():before[f.relative_to(HERE).as_posix()]=m.hash_file(f)
 cold=load('whole3271_cold_admission',HERE/'cold/admission.py');cold.validate_inverse()
 after={f.relative_to(HERE).as_posix():cold.pin(cold.read(f)) for f in HERE.rglob('*') if f.is_file()}
 cold.need(before==after,'all complete source and original reference bytes unchanged')
 cases=json.loads(cold.read(HERE/'repository/tests/typed_training_optimizer_application_v1/cases.json'))
 cold.need(len(cases['cases'])==32,'all original32 SGD cases retained')
 original=json.loads(cold.read(HERE/'original-sources.json'))
 report=dict(schema='heptatorch.training-rankn3271.original-applications.source-proof.v1',status='PASS_COMPLETE_ORIGINAL_APPLICATION_SOURCES_AND_INVERSES',controllers=proofs,files=before,all_complete_inputs_unchanged=True,original_physical_source_rows=len(original['files']),original_f64_sgd_cases=32,original_f32_application_steps=3,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 with (a.output/'report.json').open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status=report['status'],files=len(before),original_f64_sgd_cases=32,native_executed=False)),flush=True)
if __name__=='__main__':main()
