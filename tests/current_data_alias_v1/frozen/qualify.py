#!/usr/bin/env python3
"""Run exactly three original dense2 Tensor.data lifecycles on own1530e ELF."""
import argparse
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
import source_binding
import data_alias_owner
from data_alias_case import DenseDataAlias
from driver import Driver, serial
from native import Native, make_owner

def run_case(out,index,row,recipe,owner,meta):
 directory=out/('case-%04d'%index);directory.mkdir(exist_ok=False)
 result=dict(index=index,spec=row['spec'],status='FAIL',attempted_once=True,children=0)
 n=None;driver=None;errors=[];receipt=None
 with (directory/'checks.jsonl').open('x')as checks,(directory/'events.jsonl').open('x')as events:
  try:
   n=Native(Path(meta['build_directory'])/'heptatorch',Path(meta['source_directory'])/'aggregate.hepta',
            owner,directory/'native',meta['native_sha256'])
   result.update(children=1,pid=n.s.pid,start_ticks=n.s.start_ticks,
                 actual_proc_exe_sha256=n.s.actual_image_sha256)
   driver=Driver(n,owner,checks,events,index)
   lifecycle=recipe.lifecycle(driver,row)
   require(driver.failed_checks==0 and not driver.live and driver.counts==
           {'data-alias':2,'fill':4,'release':3,'fourteen-field-reference-phase':9},
           'complete actual lifecycle event denominator')
   result.update(lifecycle=lifecycle,status='PASS')
  except BaseException as error:
   errors.append(dict(stage='actual-fixed-input',type=type(error).__name__,message=str(error),
                      traceback=traceback.format_exc()))
  finally:
   if n is not None:
    try:receipt=n.finish()
    except BaseException as error:
     errors.append(dict(stage='own-child-finalization',type=type(error).__name__,message=str(error),
                        traceback=traceback.format_exc()))
     receipt=n.s.finish_receipt
   elif (directory/'native/raw/transport.json').is_file():
    receipt=parse((directory/'native/raw/transport.json').read_bytes())
   if driver is not None:
    result.update(check_count=driver.check_count,failed_checks=driver.failed_checks,
                  event_count=driver.event_count,actual_events=driver.counts,
                  public_roles_remaining=dict(driver.live))
 if receipt is not None:
  result['transport']=receipt
  result['children']=1
  if result.get('pid')is None:
   result.update(pid=receipt['pid'],start_ticks=receipt['start_ticks'])
 if errors or receipt is None or receipt.get('status')!='PASS':result['status']='FAIL'
 result['errors']=errors
 dump(directory/'report.json',serial(result))
 return result

def main(argv=None):
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--expected-contract-sha256',required=True)
 parser.add_argument('--source-intent',type=Path,required=True)
 parser.add_argument('--source-intent-sha256',required=True)
 parser.add_argument('--source-authority',type=Path,required=True)
 parser.add_argument('--source-authority-sha256',required=True)
 parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args(argv)
 require(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize and __debug__,'original isolated Python3.12')
 os.umask(0o077)
 started=time.monotonic();inputs=Inputs();out=args.output
 require(not out.exists(),'one fresh fixed3 native record directory');out.mkdir(parents=True,exist_ok=False)
 report=dict(schema='heptatorch.data-alias1493.fixed3-native-result.v1',status='FAIL',stage='package',
  cases=[],old_numerical_qualification_transferred=False,original47_48_reexecuted=False,
  Torch_executed=False,compiler_executed=False,full_upstream_contract_qualified=False)
 try:
  contract,package=package_guard.admit(inputs,args.expected_contract_sha256)
  require(str(out)==contract['native_output']and str(Path(sys.executable))==contract['python'],
          'one exact frozen native output and original interpreter')
  meta=parse(inputs.bind(HERE/'binding-inputs.json'))
  report.update(source_sha256=meta['source_sha256'],native_sha256=meta['native_sha256'],
                source_contract_sha256=args.expected_contract_sha256,package=package)
  report['stage']='actual-SOURCE-authority'
  source,documents=source_binding.admit(inputs,contract,args.source_intent,args.source_intent_sha256,
                                       args.source_authority,args.source_authority_sha256)
  report['source_admission']=source
  report['stage']='own-source-and-cold'
  build=build_binding.admit(inputs,meta)
  require(build==documents['build-binding.json'],'whole current pure own-build result equals actual SOURCE')
  report['build_admission']=build
  report['stage']='actual-reference-custody'
  rows,reference=reference_binding.admit(inputs,meta)
  require(reference==documents['reference-binding.json'],'whole current original reference admission equals actual SOURCE')
  report['reference_admission']=reference
  recipe=DenseDataAlias(rows,reference,data_alias_owner)
  owner=make_owner(HERE,meta['native_sha256'],inputs)
  report['stage']='three-independent-actual-children'
  for index,row in enumerate(rows):
   result=run_case(out,index,row,recipe,owner,meta)
   report['cases'].append(result)
   print(json.dumps(dict(stage='actual-fixed-case-complete',index=index,status=result['status'],
                         children=result['children']),sort_keys=True),flush=True)
  report['stage']='final-full-input-recheck'
  require(inputs.unchanged(),'all complete predeclared inputs retain bytes, mode and current identity')
  require(len(report['cases'])==3 and all(r['status']=='PASS'for r in report['cases']),
          'all three exact original fixed inputs and normal child finalizations')
  identities={(r['pid'],r['start_ticks'])for r in report['cases']}
  require(len(identities)==3 and sum(r['children']for r in report['cases'])==3,'three distinct actual child lifetimes')
  totals={key:sum(r['lifecycle'][field]for r in report['cases'])
          for key,field in (('data_aliases','data_aliases'),('fills','fills'),('releases','public_releases'),
                            ('reference_snapshots','reference_snapshot_count'),('reference_fields','reference_field_count'))}
  require(totals==dict(data_aliases=6,fills=12,releases=9,reference_snapshots=48,reference_fields=672),
          'exact finite3 operation and observation denominator')
  report.update(status='PASS_FIXED3_DATA_ALIAS_NATIVE_ONLY',stage='complete',counts=dict(cases=3,children=3,**totals),
   complete_input_count=len(inputs.rows),all_inputs_unchanged=True,
   actual_frames=sum(r['transport']['frames']for r in report['cases']),
   actual_checks=sum(r['check_count']for r in report['cases']),seconds=time.monotonic()-started)
 except BaseException as error:
  report.update(status='FAIL_FIXED3_DATA_ALIAS_NATIVE',error_type=type(error).__name__,error=str(error),
                traceback=traceback.format_exc(),complete_input_count=len(inputs.rows),
                seconds=time.monotonic()-started)
 finally:
  dump(out/'complete-inputs.json',inputs.rows)
  artifacts={}
  for path in sorted(out.rglob('*')):
   if path.is_file():
    st=path.lstat();require(stat.S_ISREG(st.st_mode)and not path.is_symlink()and st.st_nlink==1,
                           'complete ordinary native evidence file')
    raw=path.read_bytes();artifacts[str(path.relative_to(out))]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode))
  dump(out/'evidence-files.json',artifacts)
  report['evidence_file_count']=len(artifacts)
  dump(out/'report.json',serial(report))
  print(json.dumps(dict(status=report['status'],source_sha256=report.get('source_sha256'),
   native_sha256=report.get('native_sha256'),cases=len(report['cases']),counts=report.get('counts'),
   report_sha256=sha((out/'report.json').read_bytes())),sort_keys=True,allow_nan=False),flush=True)
 return 0 if report['status']=='PASS_FIXED3_DATA_ALIAS_NATIVE_ONLY'else 1

if __name__=='__main__':raise SystemExit(main())
