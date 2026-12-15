#!/usr/bin/env python3
"""Apply the original complete Torch isclose predicate to five actual records.

This process executes no optimizer algorithm and never launches native code.
Actual words are admitted through complete original native and pure records;
expected words come only from the independently recorded five Torch schedules.
All metadata, Versions and identities remain exact in that independent replay.
"""
import argparse
import json
import os
from pathlib import Path
import runpy
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, ROOT, PLAN_SHA, module, need, pin, plan, read, write
from record_io import Inputs
from admission import contract
from native_input import read as read_native
from pure_input import read as read_pure
from reference_input import read as read_reference

SUPPORT_SHA='ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae'
LOCK_SHA='ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944'
COMPARE_SHA='b14d33b3b8ce494dbc793a26f7aa00a0557f3abdc0e7b5eea355ebfe4110ea25'
PAIR_SHA='ecb9ccbfb012fae1d205598606e0280c8e30c094010078901373aba4b4289c9a'


def execute(torch,reference_rows,native_rows,specification,comparison,pair_reader):
    """Only perform the original numerical comparison on complete raw inputs."""
    need(len(reference_rows)==len(native_rows)==len(specification)==5,'all five independent original schedules')
    rows=[]
    for index,(recipe,reference,native)in enumerate(zip(specification,reference_rows,native_rows),1):
        result=dict(index=index,case=recipe['case'],status='RUNNING',steps=recipe['steps'],
            rtol=recipe['rtol'],atol=recipe['atol'],comparisons=[],errors=[],
            all_metadata_Version_identity_predicates='EXACT_IN_COMPLETE_INDEPENDENT_PURE_REPLAY',
            Version_exceptions_allowed=0,numeric_elements_requested=0,numeric_queries_attempted=0,
            max_absolute_error=0.,compared_values_passed=0)

        def values(path,actual,expected):
            words=actual['binary32_words'];wanted=expected['binary32_words']
            need(actual['numeric_comparison']==pair_reader.compare_words(words,wanted,recipe['rtol'],recipe['atol']),
                 'complete captured raw pair exactly matches independently recorded actual reference at '+path)
            item=dict(path=path,native_binary32_words=words,reference_binary32_words=wanted,status='RUNNING')
            result['comparisons'].append(item)
            result['numeric_queries_attempted']+=1
            result['numeric_elements_requested']+=len(wanted)
            try:
                measured=comparison.compare(torch,words,wanted,recipe['rtol'],recipe['atol'])
                need(measured['compared_values']==len(wanted),'whole original isclose comparison element count')
                item.update(status='PASS_ORIGINAL_TORCH_ISCLOSE',original_predicate_result=measured)
                result['compared_values_passed']+=measured['compared_values']
                result['max_absolute_error']=max(result['max_absolute_error'],measured['max_absolute_error'])
            except BaseException as error:
                item.update(status='FAIL_ORIGINAL_TORCH_ISCLOSE',error=dict(type=type(error).__name__,
                    message=str(error),traceback=traceback.format_exc()))
                result['errors'].append(dict(path=path,**item['error']))

        def snapshot(path,actual,expected):
            need(set(actual['parameters'])==set(expected['parameters'])
                 and set(actual['gradients'])==set(expected['gradients'])
                 and set(actual['states'])==set(expected['optimizer_state']),
                 'every original parameter, gradient and state role at '+path)
            for name,reference_tensor in expected['parameters'].items():
                values(path+'/parameters/'+name,actual['parameters'][name],reference_tensor)
                gradient=expected['gradients'][name]
                if gradient is None:
                    need(actual['gradients'][name]is None,'exact actual gradient None presence')
                else:
                    values(path+'/gradients/'+name,actual['gradients'][name],gradient)
                state=expected['optimizer_state'][name]
                observed_state=actual['states'][name]
                if state['entry_exists']:
                    need(set(state['fields'])=={'momentum_buffer'},'original owned SGD field set')
                    values(path+'/optimizer_state/'+name+'/momentum_buffer',observed_state['momentum'],
                           state['fields']['momentum_buffer']['tensor'])
                else:
                    need(state['fields']=={}and observed_state['momentum']is None,
                         'actual lazy-owned state remains absent; no eager public buffer substituted')

        need(reference['case']==native['case']==recipe['case']and reference['recipe']==recipe
             and len(reference['steps'])==len(native['steps'])==recipe['steps'],'exact whole original schedule mapping')
        snapshot('initial',native['initial'],reference['initial'])
        for step,(actual,expected)in enumerate(zip(native['steps'],reference['steps']),1):
            need(actual['step']==expected['step']==step,'exact original step order')
            prefix='steps/'+str(step)
            for stage in('after_zero_grad','after_backward','after_step'):
                snapshot(prefix+'/'+stage,actual[stage],expected[stage])
            snapshot(prefix+'/after_reset',actual['after_reset'],expected['after_step'])
            values(prefix+'/loss',actual['loss'],expected['loss'])
            need(len(actual['growth'])==len(expected['growth_inputs']),'every original capacity-growth read')
            for number,(got,wanted)in enumerate(zip(actual['growth'],expected['growth_inputs'])):
                need(got['recipe']==wanted['recipe'],'same original growth allocation and read positions')
                values(prefix+'/growth/'+str(number)+'/tail',got['tail'],wanted['tail'])
        result['status']='PASS_ALL_ORIGINAL_TORCH_ISCLOSE'if not result['errors']else'FAIL_ORIGINAL_TORCH_ISCLOSE'
        rows.append(result)
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in('repository','reference','lock','output','reference-observations','native-directory','pure-directory'):
        parser.add_argument('--'+name,type=Path,required=True)
    for name in('expected-plan-sha256','expected-contract-sha256','expected-native-report-sha256','expected-pure-report-sha256'):
        parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),'original unoptimized private CPython3.12')
    need(args.repository.absolute()==ROOT==args.repository.resolve(strict=True)
         and args.reference.absolute()==ROOT/'tests/pytorch_oracle.py'
         and args.lock.absolute()==ROOT/'compatibility/pytorch-oracle-lock.json','real fixed reference source/lock/repository')
    need(args.expected_plan_sha256==PLAN_SHA,'complete same-five frozen schedule plan')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),
         'new comparison output preserves original native/reference/pure records')
    inputs=Inputs()
    result=dict(schema='heptatorch.owned-sgd.original-five-strict-numeric-comparison.v1',status='RUNNING',
        plan_sha256=PLAN_SHA,source_contract_sha256=args.expected_contract_sha256,rows=[],
        native_report_sha256=args.expected_native_report_sha256,pure_report_sha256=args.expected_pure_report_sha256,
        native_executed=False,optimizer_algorithm_executed=False,reference_schedules_reexecuted=False,
        original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,default_migration=False)
    error=None
    old_argv,old_cwd=sys.argv,Path.cwd()
    try:
        table=contract(args.expected_contract_sha256,inputs)
        report,cases,physical=read_native(args.native_directory,args.expected_native_report_sha256,inputs)
        need(report['source_contract_sha256']==args.expected_contract_sha256,'same complete source binding')
        pure,pure_proof=read_pure(args.pure_directory,args.expected_pure_report_sha256,report,physical,inputs)
        original,reference,reference_proof=read_reference(report['reference_directory'],
            report['independent_reference_report_sha256'],inputs)
        observed_path=Path(report['reference_directory'])/'schedule5/observations.json'
        need(args.reference_observations.absolute()==observed_path
             and inputs.json(observed_path)==reference,'explicit exact original observed schedule file')
        comparison=module(HERE/'torch_compare.py','owned_sgd_original_torch_isclose',COMPARE_SHA)
        pair_reader=module(HERE/'schedule_tensor.py','owned_sgd_complete_raw_pair_reader',PAIR_SHA)
        inputs.bind(args.reference,SUPPORT_SHA);inputs.bind(args.lock,LOCK_SHA)
        provenance_path=output.with_name(output.stem+'-provenance.json')
        os.chdir(ROOT)
        sys.argv=[str(args.reference),'/dev/null',str(provenance_path),str(args.lock)]
        try:
            support=runpy.run_path(str(args.reference),run_name='owned_sgd_comparison_original_support')
        finally:
            sys.argv=old_argv
            os.chdir(old_cwd)
        provenance=support['PROVENANCE']
        need(provenance['status']=='PASS'and len(provenance['checks'])==11
             and all(v is True for v in provenance['checks'].values()),'all eleven unchanged original official predicates')
        result['oracle_provenance']=provenance
        rows=execute(support['torch'],reference['rows'],[row for _,row,_ in cases['schedule5']],
            plan()['independent_groups']['original_schedule5']['schedules'],comparison,pair_reader)
        result.update(rows=rows,cases=len(rows),steps=sum(r['steps']for r in rows),
            original_complete_native=physical,original_complete_pure=pure_proof,
            independent_reference=reference_proof,
            numeric_queries_attempted=sum(r['numeric_queries_attempted']for r in rows),
            numeric_elements_requested=sum(r['numeric_elements_requested']for r in rows),
            compared_values_passed=sum(r['compared_values_passed']for r in rows),
            max_absolute_error=max(r['max_absolute_error']for r in rows),
            failed_numeric_queries=sum(len(r['errors'])for r in rows),
            preserved_original16_scope=pure['groups']['original16'])
        need(len(rows)==5 and result['steps']==288 and all(r['status']=='PASS_ALL_ORIGINAL_TORCH_ISCLOSE'for r in rows)
             and result['compared_values_passed']==result['numeric_elements_requested'],
             'all five complete real owned-state trajectories satisfy the unchanged original Torch predicate')
        need(contract(args.expected_contract_sha256,inputs)==table and inputs.recheck()==[],
             'every original source/record/input unchanged after actual Torch comparison')
        result['status']='PASS_OWNED_SGD_ORIGINAL_FIVE_NUMERIC_WITH_EXACT_PURE_METADATA'
    except BaseException as caught:
        error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
        result.update(status='FAIL',error=error)
    finally:
        sys.argv=old_argv
        os.chdir(old_cwd)
        result['changed_inputs']=inputs.recheck()
        if result['changed_inputs']:
            result['status']='FAIL'
        result['error']=error
        result['inputs']=inputs.records
        result['probe_sha256']=pin(read(Path(__file__).resolve()))['sha256']
        identity=write(output,result)
        print(json.dumps(dict(status=result['status'],cases=result.get('cases'),steps=result.get('steps'),
            numeric_queries=result.get('numeric_queries_attempted'),failed_numeric_queries=result.get('failed_numeric_queries'),
            observations=identity,native_executed=False,optimizer_algorithm_executed=False,error=error),sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_OWNED_SGD_ORIGINAL_FIVE_NUMERIC_WITH_EXACT_PURE_METADATA'else 1


if __name__=='__main__':
    raise SystemExit(main())
