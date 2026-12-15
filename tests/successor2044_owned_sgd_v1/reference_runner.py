#!/usr/bin/env python3
"""Supervise one original numerical recipe body with complete original custody.

The retained probe itself is not edited. Its one execute() call is wrapped by
before/after raw official installation observation. The original function
object receives the original arguments; sys.orig_argv is never assigned.
"""
import argparse
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
import types

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, ROOT, PLAN_SHA, module, need, pin, read, write
from record_io import Inputs
from admission import contract

CUSTODY_SHA='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('original24','schedule5','compare5'),required=True)
    parser.add_argument('--repository',type=Path,required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--schedule-reference',type=Path)
    parser.add_argument('--native-directory',type=Path)
    parser.add_argument('--pure-directory',type=Path)
    parser.add_argument('--expected-native-report-sha256')
    parser.add_argument('--expected-pure-report-sha256')
    args=parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),'original unoptimized CPython3.12')
    need(args.repository.absolute()==ROOT==args.repository.resolve(strict=True),'actual independent repository')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),
         'fresh canonical reference result directory')
    output.mkdir()
    capsule=output/'reference-custody'
    capsule.mkdir()
    inputs=Inputs()
    table=contract(args.expected_contract_sha256,inputs)
    custody=module(ROOT/'tests/pinned_reference_custody.py','owned_sgd_original_custody',CUSTODY_SHA)
    target=HERE/({'original24':'reference-original.py','schedule5':'reference_schedule5.py','compare5':'compare_schedule5.py'}[args.phase])
    raw=inputs.bind(target,table['runtime_files'][target.name])
    scope=runpy.run_path(str(target),run_name='owned_sgd_frozen_reference_target')
    original_main=scope['main']
    namespace=original_main.__globals__
    original_execute=namespace['execute']
    original_runpy=namespace['runpy']
    need(original_execute is scope['execute']and original_runpy is runpy,
         'one original numerical function object and original stdlib runpy module')
    report_path=output/('comparison.json'if args.phase=='compare5'else'observations.json')
    argv=[str(target),'--reference',str(ROOT/'tests/pytorch_oracle.py'),
          '--lock',str(ROOT/'compatibility/pytorch-oracle-lock.json'),
          '--repo'if args.phase=='original24'else'--repository',str(ROOT),'--output',str(report_path)]
    if args.phase in('schedule5','compare5'):
        argv+=['--expected-plan-sha256',PLAN_SHA]
    if args.phase=='compare5':
        need(all(x is not None for x in(args.schedule_reference,args.native_directory,args.pure_directory,
             args.expected_native_report_sha256,args.expected_pure_report_sha256)),'exact captured comparison inputs')
        argv+=['--reference-observations',str(args.schedule_reference.absolute()),
               '--native-directory',str(args.native_directory.absolute()),'--pure-directory',str(args.pure_directory.absolute()),
               '--expected-contract-sha256',args.expected_contract_sha256,
               '--expected-native-report-sha256',args.expected_native_report_sha256,
               '--expected-pure-report-sha256',args.expected_pure_report_sha256]
    else:
        need(all(x is None for x in(args.schedule_reference,args.native_directory,args.pure_directory,
             args.expected_native_report_sha256,args.expected_pure_report_sha256)),'numerical reference has no native input')
    old_argv=sys.argv
    old_orig_argv=list(sys.orig_argv)
    context=dict(schema='heptatorch.owned-sgd.reference-wrapper.v1',status='RUNNING',phase=args.phase,
        actual_original_argv=old_orig_argv,wrapper_source=pin(inputs.bind(Path(__file__).resolve())),
        target_path=str(target),target_source=pin(raw),target_main_argv=argv,execute_calls=0,
        original_numeric_function_unchanged=True,orig_argv_rewritten=False,
        native_executed=False,reference_source_admission=table['schema'])
    capture=custody.begin_torch_capture(capsule)
    target_exit=None
    failure=None
    returned_support=[]
    context['support_import']=dict(schema='heptatorch.owned-sgd.returned-support-provenance.v1',
        calls=0,returned=False)
    def capture_support(source,*,run_name):
        support_path=ROOT/'tests/pytorch_oracle.py'
        provenance_path=report_path.with_name(report_path.stem+'-provenance.json')
        expected_name={'original24':'optimizer_object_probe_support',
            'schedule5':'owned_sgd_schedule5_original_support',
            'compare5':'owned_sgd_comparison_original_support'}[args.phase]
        support_argv=[str(support_path),'/dev/null',str(provenance_path),
            str(ROOT/'compatibility/pytorch-oracle-lock.json')]
        trace=context['support_import']
        need(trace['calls']==0 and str(source)==str(support_path)and run_name==expected_name,
             'one actual original support import with its exact source and run name')
        need(sys.argv==support_argv and sys.orig_argv==old_orig_argv and Path.cwd()==ROOT,
             'actual original support arguments, OS invocation and working directory')
        trace['calls']=1
        source_raw=inputs.bind(support_path,table['repository_inputs']['tests/pytorch_oracle.py'])
        trace.update(source_path=str(support_path),source=pin(source_raw),run_name=run_name,
            actual_support_argv=list(sys.argv),actual_original_argv=list(sys.orig_argv))
        actual_support=original_runpy.run_path(source,run_name=run_name)
        need(inputs.bind(support_path)==source_raw and sys.argv==support_argv
             and sys.orig_argv==old_orig_argv and Path.cwd()==ROOT,
             'complete original support and actual invocation unchanged after delegated import')
        provenance=actual_support['PROVENANCE']
        need(provenance['status']=='PASS'and len(provenance['checks'])==11
             and all(value is True for value in provenance['checks'].values()),
             'all eleven actual returned original provenance predicates before recording')
        provenance_pin=write(provenance_path,provenance)
        need(json.loads(inputs.bind(provenance_path,provenance_pin))==provenance,
             'exclusive physical record equals the actual returned PROVENANCE dictionary')
        trace.update(returned=True,provenance_path=str(provenance_path),provenance_file=provenance_pin,
            provenance_origin='actual_returned_PROVENANCE_captured_by_wrapper')
        returned_support.append(actual_support)
        return actual_support
    def capture_then_execute(*values,**keywords):
        need(context['execute_calls']==0 and values,'one original recipe execution')
        context['execute_calls']+=1
        custody.finish_torch_capture(capture)
        need(len(returned_support)==1 and context['support_import']['calls']==1
             and context['support_import']['returned']is True and values[0]is returned_support[0]['torch'],
             'the unchanged recipe receives the exact Torch object returned by the one real support import')
        provenance=json.loads(inputs.bind(report_path.with_name(report_path.stem+'-provenance.json'),
            context['support_import']['provenance_file']))
        need(provenance==returned_support[0]['PROVENANCE'],'physical provenance remains the actual returned object value')
        need(provenance['status']=='PASS'and len(provenance['checks'])==11
             and all(value is True for value in provenance['checks'].values()),'original11 admitted before any recipe')
        actual=custody.actual_process(target)
        context['actual_process']=actual
        need(actual==context['initialized_process'] and actual['argv']==old_orig_argv,
             'full actual process including its one declared cache initialization survives import unchanged')
        receipt=custody.record_reference(ROOT,capsule,values[0],provenance,False)
        need(receipt['actual_process']==actual,'full original raw custody belongs to the real current reference process')
        state=custody.capture_wheel_entities(ROOT,capsule,actual)
        context['raw_custody_sha256']=pin(inputs.bind(capsule/'reference-inputs.json'))['sha256']
        try:
            return original_execute(*values,**keywords)
        finally:
            custody.finish_wheel_entities(state,custody.actual_process(target))
            context['whole_original_installed_before_after_complete']=True
    namespace['execute']=capture_then_execute
    namespace['runpy']=types.SimpleNamespace(run_path=capture_support)
    try:
        initial=custody.actual_process(target)
        context['initial_process']=initial
        need(initial['argv']==old_orig_argv and initial['cwd']==str(ROOT)
             and initial['environment']==custody.BASE_ENVIRONMENT,
             'the real child starts with the unchanged exact supervised clean environment')
        cache_path=str(capsule/'torchinductor-cache')
        expected_environment=dict(custody.BASE_ENVIRONMENT,TORCHINDUCTOR_CACHE_DIR=cache_path)
        context['environment_initialization']=dict(
            schema='heptatorch.owned-sgd.declared-cache-initialization.v1',
            assignments={'TORCHINDUCTOR_CACHE_DIR':cache_path})
        os.environ['TORCHINDUCTOR_CACHE_DIR']=cache_path
        initialized=custody.actual_process(target)
        context['initialized_process']=initialized
        need(initialized==dict(initial,environment=expected_environment),
             'only the declared absolute private cache directory changes; no CPU policy or other environment key')
        sys.argv=argv
        target_exit=original_main()
        need(target_exit==0 and context['execute_calls']==1
             and context.get('whole_original_installed_before_after_complete')is True,'complete real original reference execution')
        context['status']='PASS_REFERENCE_WRAPPER_AND_ORIGINAL_CUSTODY'
    except BaseException as error:
        failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        context.update(status='FAIL_REFERENCE_WRAPPER',error=failure)
        traceback.print_exc(file=sys.stderr)
    finally:
        context['final_process']=custody.actual_process(target)
        custody.finish_torch_capture(capture)
        namespace['execute']=original_execute
        namespace['runpy']=original_runpy
        sys.argv=old_argv
        need(sys.orig_argv==old_orig_argv,'actual operating-system Python argv never changed')
        context['target_exit']=target_exit
        context['changed_inputs']=inputs.recheck()
        if context['changed_inputs']:
            context['status']='FAIL_REFERENCE_WRAPPER'
        context['error']=failure
        context['bound_sources_and_raw_inputs']=inputs.records
        write(output/'reference-context.json',context)
        print(json.dumps({k:context.get(k)for k in('status','phase','target_exit','execute_calls','error')}))
    return 0 if context['status']=='PASS_REFERENCE_WRAPPER_AND_ORIGINAL_CUSTODY' else 1


if __name__=='__main__':
    raise SystemExit(main())
