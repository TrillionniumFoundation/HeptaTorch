#!/usr/bin/env python3
"""Bind this independent official-only run before and after its real observations."""
import argparse
import ast
import json
from pathlib import Path
import sys
import traceback

PACKAGE='tests/public_sgd_owned_state_reference_v2'
SELF='tools/ci/public_sgd_owned_state_reference_v2/verify_ci.py'
WORKFLOW='.github/workflows/public-sgd-owned-state-reference-v2.yml'



def lifecycle_ancestors(here,inputs,pin,need):
    """Rebuild every complete parent before checking its retained namespace proof."""
    derivation=inputs.json(here/'lifecycle-source-derivation.json')
    need(derivation['schema']=='heptatorch.public-sgd.lifecycle-source-derivation.v2'
         and derivation['status']=='SOURCE_ONLY_NOT_EXECUTED'
         and derivation['actual_reference']is None and derivation['actual_native']is None,
         'frozen source derivation is not prior execution authority')
    records=derivation['complete_inverses']
    need(set(records)=={'admission.py','run_reference.py','reference_schedule5.py',
                        'observations_v2.py','reference_input_v2.py'},'all five complete new source derivations')
    def reconstruct(row):
        before,after=row['before'],row['after']
        need(pin(before.encode())==row['before_pin']and pin(after.encode())==row['after_pin'],
             'whole source inverse endpoints')
        forward=before.splitlines(True);reverse=after.splitlines(True)
        for change in reversed(row['edits']):
            i,j=change['before_range']
            need(''.join(forward[i:j])==change['before'],'complete source forward region')
            forward[i:j]=change['after'].splitlines(True)
        for change in reversed(row['edits']):
            i,j=change['after_range']
            need(''.join(reverse[i:j])==change['after'],'complete source backward region')
            reverse[i:j]=change['before'].splitlines(True)
        need(''.join(forward)==after and ''.join(reverse)==before,'whole source forward and inverse')
        return before.encode()
    ancestors={}
    for name,row in records.items():
        need(inputs.bind(here/name,row['after_pin'])==row['after'].encode(),'entire new physical source '+name)
        ancestors[name]=reconstruct(row)
    historical=derivation['original_schedule_to_lifecycle']
    original_schedule=reconstruct(historical)
    need(historical['after'].encode()==ancestors['reference_schedule5.py'],
         'exact original7507 to extended8459 to versioned8752 chain')
    ancestors['reference_schedule5.py']=original_schedule
    need(ancestors['observations_v2.py']==inputs.bind(here/'observations.py'),
         'old exact eight-field reader remains the complete unchanged parent')
    ancestor_contract=derivation['exact_ancestor_contract']
    need(pin(ancestor_contract['text'].encode())==ancestor_contract['pin'],
         'whole actual published parent contract')
    table=json.loads(ancestor_contract['text'])
    for name,wanted in table['runtime_files'].items():
        raw=ancestors.get(name)
        if raw is None:
            raw=inputs.bind(here/name,wanted)
        need(pin(raw)==wanted,'full parent population after exact inverse '+name)
    return ancestors,dict(whole_new_inverses=sorted(records),
        original_schedule_to_lifecycle_inverse=True,exact_parent_contract=ancestor_contract['pin'],
        original_lifecycle_execute_unchanged=True,old_reader_preserved=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository',type=Path,required=True)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--expected-self-sha256',required=True)
    parser.add_argument('--phase',choices=('before','after'),required=True)
    args=parser.parse_args()
    repository=args.repository.absolute()
    if repository.resolve(strict=True)!=repository:
        raise ValueError('canonical actual checkout required')
    sys.path.insert(0,str(repository/PACKAGE))
    from common import HERE, ROOT, module, need, pin, write
    from admission import contract
    from record_io import Inputs, census
    from custody_reader import read_reference
    from observations_v2 import check
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'isolated unoptimized original CPython3.12')
    need(ROOT==repository and Path(__file__).resolve()==repository/SELF,'real package and CI source paths')
    output=args.root.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.is_relative_to(repository),
         'independent canonical evidence root')
    if args.phase=='before':
        need(not output.exists()and not output.is_symlink(),'first run evidence root is absent')
        output.mkdir()
    else:
        need(output.is_dir()and output.resolve(strict=True)==output,'original evidence root')
    inputs=Inputs()
    report=dict(schema='heptatorch.public-sgd.lifecycle-reference-ci-inputs.v2',phase=args.phase,status='RUNNING',
                native_executed=False,Torch_executed_by_this_reader=False,
                original_explicit_state_283_gap='OPEN_UNCHANGED',default_migration=False)
    failure=None
    try:
        table=contract(args.expected_contract_sha256,inputs)
        inputs.bind(repository/SELF,args.expected_self_sha256)
        inputs.bind(repository/WORKFLOW)
        inputs.bind(HERE/'README.md')
        sources=dict(inputs.records)
        python_sources=[]
        for name in sources:
            if name.endswith('.py'):
                ast.parse(inputs.bind(Path(name)),filename=name)
                python_sources.append(name)
        need(len(sources)==36,'22 package contract inputs plus11 original dependencies plus3 CI/doc inputs')
        probe=inputs.bind(HERE/'reference-original.py')
        need(pin(probe)['sha256']=='f69340170dc2e55886bca73a8d37265ba2c95a8c793c7633c7e8a22234cfa386',
             'complete original24 numerical probe remains byte-identical')
        fields=inputs.json(HERE/'reference-fields-derivation.json')
        old=fields['before_complete_function_prefix']
        need(probe.decode().count(old)==1 and old.replace('def execute(torch):\n','def reference_fields(torch):\n',1)
             ==fields['after_complete_function_prefix'],'whole original observation-prefix inverse')
        old_nodes=ast.parse(old+'    return None\n').body[0].body[:-1]
        new_fields=inputs.bind(HERE/'reference-fields.py',fields['output'])
        new_nodes=ast.parse(new_fields).body[-1].body[:-1]
        need(len(old_nodes)==len(new_nodes)==10 and
             ast.dump(ast.Module(body=old_nodes,type_ignores=[]),include_attributes=False)==
             ast.dump(ast.Module(body=new_nodes,type_ignores=[]),include_attributes=False),
             'all10 complete original actual-Torch observation helpers')
        parents,lifecycle_proof=lifecycle_ancestors(HERE,inputs,pin,need)
        entry=inputs.json(HERE/'reference-entry-derivation.json')
        changed=[]
        for name,row in entry['files'].items():
            raw=parents.get(name)
            if raw is None:
                raw=inputs.bind(HERE/name,row['after'])
            need(pin(raw)==row['after'],'complete reconstructed original namespace endpoint')
            if row['edits']:
                before=row['before_complete_text'];need(pin(before.encode())==row['before'],'complete namespace parent body')
                after=before
                for edit in row['edits']:
                    need(after.count(edit['before'])==edit['count']==1,'one exact namespace edit')
                    after=after.replace(edit['before'],edit['after'],1)
                need(after.encode()==raw,'whole forward namespace derivation')
                reverse=after
                for edit in reversed(row['edits']):
                    if name=='admission.py'and edit['after']=='\n':
                        need(reverse.endswith('\n'),'final complete-function removal inverse')
                        reverse=reverse[:-1]+edit['before']
                    else:
                        need(reverse.count(edit['after'])==1,'one exact inverse namespace edit')
                        reverse=reverse.replace(edit['after'],edit['before'],1)
                need(reverse==before,'whole backward namespace derivation')
                changed.append(name)
            else:
                need(row['before']==row['after'],'all other whole source bodies unchanged')
        need(changed==['admission.py','custody_reader.py','reference_runner.py'],
             'separate namespace entry and transparent capture of actual returned original provenance')
        specification=inputs.json(HERE/'plan.json')
        for row in specification['schedule_original_sources'].values():
            inputs.bind(HERE/row['file'],{k:row[k]for k in ('bytes','sha256','git_blob_sha1')})
        schedules=specification['independent_groups']['original_schedule5']['schedules']
        need([x['steps']for x in schedules]==[64,64,64,64,32]
             and [x['generator_seed']for x in schedules]==[2731,2731,2731,2731,8237],
             'all five original complete deterministic schedules')
        report.update(source_inputs=sources,source_input_count=len(sources),Python_AST_sources=python_sources,
            complete_original_probe=pin(probe),unchanged_original_observation_helpers=10,
            separate_schedule_cases=5,separate_schedule_steps=288,selected_future_native_recipes=16,
            expected_original_probe_cases=24,whole_namespace_inverses=changed,
            lifecycle_source_derivation=lifecycle_proof,lifecycle_schema_version=2)
        if args.phase=='after':
            before=inputs.json(output/'before.json')
            need(before['status']=='PASS'and before['phase']=='before'
                 and before['source_inputs']==sources,'all original source metadata and bytes preserved')
            result=inputs.json(output/'reference/reference-results.json')
            need(result['schema']=='heptatorch.public-sgd.lifecycle-independent-reference.v2'
                 and result['status']=='PASS_OFFICIAL_24_PLUS_ORIGINAL_FIVE_OBSERVATIONS_ONLY'
                 and result['error']is None and result['changed_inputs']==[]
                 and result['native_executed']is False and result['native_values_compared']==0
                 and result['original24_reference_body_changed']is False
                 and result['original_schedule_math_changed']is False and result['lifecycle_observation_extension']is True,
                 'actual official-only result without native qualification transfer')
            checks={}
            for phase,budget in (('original24',300),('schedule5',730)):
                group=result['actual_reference_groups'][phase]
                need(group['timeout_seconds']==budget,'unaltered original reference budget')
                physical=read_reference(output/'reference'/phase,output/'reference'/(phase+'-execution'),
                    group['command'],budget,table,inputs,supervisor_path=HERE/'run_reference.py')
                need(group['physical']==physical and group['runner']==physical['runner'],
                     'complete actual process/raw custody reread matches original report')
                checks[phase]=physical
            original=inputs.json(output/'reference/original24/observations.json')
            schedules_actual=inputs.json(output/'reference/schedule5/observations.json')
            counts=check(original,schedules_actual)
            need(counts==result['complete_observation_census'],'all original rows and all288 observed steps')
            for path,row in result['inputs'].items():
                inputs.bind(Path(path),row)
                need(inputs.records[path]==row,'actual complete original recorded input identity')
            records=inputs.json(output/'reference/records.json')
            need(records['schema']=='heptatorch.owned-sgd.complete-reference-files.v1'
                 and records['status']==result['status']and records['self_excluded']=='records.json'
                 and records['reference_report']==pin(inputs.bind(output/'reference/reference-results.json'))
                 and records['native_executed']is False,'original complete artifact census role')
            actual_census=census(output/'reference',inputs,exclude=('records.json',))
            need(actual_census=={k:records[k]for k in ('files','directories')},
                 'entire original output population and every whole byte, mode and identity')
            pure=inputs.json(output/'lifecycle-pure.json')
            need(pure['schema']=='heptatorch.public-sgd.lifecycle-reference-pure.v2'
                 and pure['status']=='PASS_READ_ONLY_LIFECYCLE_V2_REFERENCE'
                 and pure['native_executed']is False and pure['Torch_executed']is False
                 and pure['error']is None and pure['changed_inputs']==[]
                 and pure['expected_source_contract']==args.expected_contract_sha256
                 and pure['actual_reference_report']==pin(inputs.bind(output/'reference/reference-results.json'))['sha256']
                 and pure['Version_exceptions_allowed']==0
                 and pure['proof']['counts']==counts and pure['proof']['groups']==checks
                 and pure['proof']['complete_reference_files']==len(records['files']),
                 'independent pure CLI rereads every exact v2 source, process, observation and custody member')
            for path,row in pure['inputs'].items():
                inputs.bind(Path(path),row)
                need(inputs.records[path]==row,'complete independent pure input identity')
            report.update(actual_reference_checks=checks,observations=counts,
                          original_record_files=len(records['files']),complete_original_record_census=True,
                          lifecycle_pure=pin(inputs.bind(output/'lifecycle-pure.json')))
        need(inputs.recheck()==[],'all bound original source and physical records unchanged after complete read')
        report['status']='PASS'
    except BaseException as error:
        failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        report.update(status='FAIL',error=failure)
        traceback.print_exc(file=sys.stderr)
    finally:
        report['error']=failure
        report['inputs']=inputs.records
        write(output/(args.phase+'.json'),report)
        print(json.dumps({k:v for k,v in report.items()if k not in
            ('inputs','source_inputs','actual_reference_checks','Python_AST_sources')},sort_keys=True))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
