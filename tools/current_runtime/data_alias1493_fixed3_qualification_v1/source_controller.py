#!/usr/bin/env python3
"""Complete fixed3 source admission. Starts no compiler, Torch or ELF."""
import json
import os
import stat
import sys
import time
import traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
if str(HERE)not in sys.path:sys.path.insert(0,str(HERE))
from common import Inputs, require, parse, sha, dump
import package_guard
import build_binding
import reference_binding
import source_controls
import data_alias_owner

def deny(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp',
              'resource.prlimit','resource.setrlimit'):
  raise RuntimeError('fixed3 source-only cannot execute processes or alter resources')
 if event=='import'and args and(args[0]=='torch'or args[0].startswith('torch.')):
  raise RuntimeError('fixed3 source-only cannot import Torch')

def main(expected_contract,output,materialization):
 require(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize and __debug__,'original isolated Python3.12')
 sys.addaudithook(deny);started=time.monotonic();inputs=Inputs();out=Path(output)
 require(not out.exists(),'one fresh SOURCE evidence directory');out.mkdir(parents=True,exist_ok=False)
 result=dict(schema='heptatorch.data-alias1493.fixed3-source-result.v1',status='FAIL',
  source_contract_sha256=expected_contract,Tensor_executed=False,Torch_executed=False,compiler_executed=False,
  old_numerical_qualification_transferred=False,outputs={},stage='package',materialization=materialization)
 try:
  contract,package=package_guard.admit(inputs,expected_contract)
  require(str(out)==contract['source_output'],'exact predeclared SOURCE output')
  require(type(materialization)is dict and set(materialization)=={'path','bytes','sha256','mode'},
          'one whole explicitly materialized source payload')
  payload=inputs.bind(materialization['path'],materialization['sha256'],materialization['bytes'],materialization['mode'])
  install=parse(payload)
  require(install['schema']=='heptatorch.data-alias1493.fixed3-source-payload.v1'
          and install['package']==str(HERE)and install['source_contract_sha256']==expected_contract,
          'exact full source materialization envelope')
  manifest=parse(inputs.bind(HERE/'source-manifest.json'))
  require(set(install['files'])==set(manifest['files'])|{'source-manifest.json'},'full source payload file set')
  for name,row in install['files'].items():
   body=row['text'].encode()
   require(inputs.bind(HERE/name,row['sha256'],row['bytes'],row['mode'])==body,'whole installed payload file '+name)
  meta=parse(inputs.bind(HERE/'binding-inputs.json'))
  result['stage']='own-source-and-cold'
  built=build_binding.admit(inputs,meta)
  result['stage']='original-fixed-reference-custody'
  rows,reference=reference_binding.admit(inputs,meta)
  result['stage']='source-controls'
  controls=source_controls.run(inputs,meta,rows,reference,data_alias_owner)
  result['stage']='final-full-input-recheck'
  require(inputs.unchanged(),'every input remains the same whole bytes, mode and identity')
  documents={'package-proof.json':package,'build-binding.json':built,'reference-binding.json':reference,
             'source-controls.json':controls,'complete-inputs.json':inputs.rows}
  for name,value in documents.items():
   dump(out/name,value);raw=(out/name).read_bytes();st=(out/name).lstat()
   require(stat.S_ISREG(st.st_mode)and st.st_nlink==1,'complete ordinary SOURCE evidence output')
   result['outputs'][name]=dict(path=str(out/name),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode))
  result.update(status='PASS_FIXED3_SOURCE_AND_PURE_PREREQUISITES_ONLY',stage='complete',
   source_sha256=meta['source_sha256'],native_sha256=meta['native_sha256'],functions=1493,
   source_job=meta['SOURCE']['job_id'],cold_job=meta['cold']['job_id'],reference_job=meta['reference']['job_id'],
   fixed_reference_cases=3,data_alias_calls_to_qualify=6,fills_to_qualify=12,releases_to_qualify=9,
   reference_snapshots=48,reference_fields=672,source_positives=2,source_refusals=12,
   complete_input_count=len(inputs.rows),all_inputs_unchanged=True,seconds=time.monotonic()-started)
  dump(out/'report.json',result)
  print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
  return 0
 except BaseException as error:
  result.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
                complete_input_count=len(inputs.rows),seconds=time.monotonic()-started)
  dump(out/'failure.json',result);dump(out/'failed-inputs.json',inputs.rows)
  print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
  raise
