#!/usr/bin/env python3
"""Explicit selected failed-entry successor; frozen candidate and old suites stay unchanged."""
from pathlib import Path
import argparse,ast,hashlib,json,sys,traceback,types

ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError('dense detach selected entry: '+m)
def load(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);m.__package__=''
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def run(kind,expected,arguments,prepare_only=False,source_authority=None,source_authority_sha256=None):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
      and not sys.flags.optimize and sys.version_info[:2]==(3,12),'unchanged isolated Python3.12 process')
 raw=(ROOT/'source-contract.json').read_bytes();need(hashlib.sha256(raw).hexdigest()==expected,'entire predeclared source contract')
 c=json.loads(raw);pin=c['local_inputs']['support.py'];b=(ROOT/'support.py').read_bytes()
 need(len(b)==pin['bytes']and hashlib.sha256(b).hexdigest()==pin['sha256'],'bootstrap exact complete support')
 support=load(b,ROOT/'support.py','dense_detach_support');startup=support.Inputs()
 need(support.contract(ROOT,expected,startup)==c,'same source contract before any original loader')
 source_proof=None
 if not prepare_only:
  need(source_authority is not None and source_authority_sha256 is not None,
       'selected native entry requires separate complete actual SOURCE authority')
  source_path=ROOT/'source_binding.py'
  source_reader=support.module(support.pinned(startup,source_path,c['local_inputs']['source_binding.py']),source_path,'dense_detach_source_binding')
  source_proof=source_reader.verify(ROOT,c,expected,source_authority,source_authority_sha256,startup,support)
 need(kind in('half','f64'),'two explicit frozen families');family=c['families'][kind]
 original_args=list(family['original_argv'][5:]);at=original_args.index('--output')
 original_args[at+1]=family['source_output']if prepare_only else family['native_output']
 if prepare_only:original_args.append('--prepare-only')
 need(arguments==original_args,'all original arguments unchanged except explicit fresh output and SOURCE prepare flag')
 modules={}
 for name in('selection','evidence','binding','dense_detach_owner','dense_detach_case','half_overlay','half_terminal','f64_overlay'):
  path=ROOT/(name+'.py');code=support.pinned(startup,path,c['local_inputs'][name+'.py'])
  modules[name]=support.module(code,path,'dense_detach_'+name+'_'+kind)
 original_path=Path(family['fixture']['path']);original_raw=support.pinned(startup,original_path,family['fixture'])
 original=support.module(original_raw,original_path,'dense_detach_original_fixture_'+kind)
 derived_path=ROOT/(kind+'_fixture.template.py')
 derived_raw=support.pinned(startup,derived_path,c['local_inputs'][derived_path.name])
 state=dict(startup=startup)
 def final_adapter(base):
  return modules['binding'].adapter_type(base,kind,ROOT,c,expected,support,modules,state)
 name='current_bridge'if kind=='half'else'current_reader'
 namespace=dict(original.__dict__);namespace['DENSE_ADAPTER_TYPE']=final_adapter
 found=[node for node in ast.parse(derived_raw).body if isinstance(node,ast.FunctionDef)and node.name==name]
 need(len(found)==1,'one complete explicit wrapper')
 exec(compile(ast.Module(body=found,type_ignores=[]),str(derived_path)+'::explicit-wrapper','exec',
              dont_inherit=True,optimize=0),namespace)
 need(set(namespace)==set(original.__dict__)|{'DENSE_ADAPTER_TYPE'}
      and all(namespace[key]is original.__dict__[key]for key in original.__dict__ if key!=name),
      'all original module bindings preserved except the declared wrapper')
 main_globals=dict(original.main.__globals__);main_globals[name]=namespace[name]
 main=types.FunctionType(original.main.__code__,main_globals,original.main.__name__,
                         original.main.__defaults__,original.main.__closure__)
 main.__kwdefaults__=original.main.__kwdefaults__
 need(main.__code__ is original.main.__code__,'whole original outer command-line main code object')
 old_argv=list(sys.argv);out=Path(original_args[at+1]);code=None
 try:
  sys.argv=[str(original_path)]+arguments
  code=main()
  need(code==0,'selected original main must succeed; its complete failure report stays authoritative')
  result_path=out/'report.json';result_raw=result_path.read_bytes();report=json.loads(result_raw)
  expected_status='PREPARED_NOT_RUN'if prepare_only else'PASS_SELECTED_ENTRY_ONLY'
  need(report['status']==expected_status and report['native_executed']is(not prepare_only)
       and report['all_inputs_unchanged']is True and report['Torch_executed']is False
       and report['compiler_executed']is False,'unchanged original result, exact selected scope and full input recheck')
  need('proof'in state and state['inputs'].unchanged()is True and startup.unchanged()is True,
       'all new and original inputs reread completely after execution')
  if not prepare_only:
   need(report['native_children']==1 and report['selected_continuation_only']is True
        and report['original_entry_requests']==(239 if kind=='half'else 87)
        and report['separate_detach_lifecycle_cases']==(2 if kind=='half'else 1)
        and report['predecessor_full_suite_status']=='FAIL'
        and report['full47_native_PASS_claimed'if kind=='half'else'full48_native_PASS_claimed']is False,
        'one fresh failed-entry child only, with separately counted lifetimes')
  result=dict(status='PASS_SOURCE_PREPARED_ONLY'if prepare_only else'PASS_SELECTED_ENTRY_AND_DENSE_LIFETIMES_ONLY',
   family=kind,source_contract_sha256=expected,selected_native_children=0 if prepare_only else 1,
   original_entry_requests=239 if kind=='half'else 87,
   separate_detach_lifecycle_cases=0 if prepare_only else(2 if kind=='half'else 1),
   predecessor_full_suite_status='FAIL',full_original_suite_PASS_claimed=False,
   source_sha256=c['source_sha256'],native_sha256=c['native_sha256'],build_sha256=c['build_sha256'],
   remaining_native_budget_seconds=family['predecessor']['remaining_seconds'],
   actual_reference_proof=state['proof'],actual_source_admission=source_proof,
   original_selected_report=dict(path=str(result_path),bytes=len(result_raw),sha256=support.sha(result_raw)),
   all_inputs_unchanged=True,new_reference_executed=False,new_compiler_executed=False)
  support.write(out/'explicit-successor-report.json',support.encoded(result))
  support.write(out/'explicit-startup-inputs.json',support.encoded(startup.rows))
  return result
 finally:
  sys.argv=old_argv
  if out.is_dir():
   support.write(out/'explicit-successor-final-state.json',support.encoded(dict(original_main_return=code,
    original_argv_restored=sys.argv==old_argv,source_only=prepare_only,admission_completed='proof'in state,
    full_original_suite_PASS_claimed=False)))
def main():
 parser=argparse.ArgumentParser(add_help=False)
 parser.add_argument('--kind',choices=('half','f64'),required=True)
 parser.add_argument('--expected-source-contract-sha256',required=True)
 parser.add_argument('--source-authority')
 parser.add_argument('--expected-source-authority-sha256')
 args,remaining=parser.parse_known_args()
 result=run(args.kind,args.expected_source_contract_sha256,remaining,'--prepare-only'in remaining,
            args.source_authority,args.expected_source_authority_sha256)
 print(json.dumps({key:result[key]for key in('status','family','selected_native_children','original_entry_requests','separate_detach_lifecycle_cases')},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
