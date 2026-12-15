#!/usr/bin/env python3
"""Source-only lifecycle-v2 format checks; fixtures are not Torch observations."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def tensor(version=17, identity=101, storage=201):
    numbers = [1.25, -0.0, -3.5]
    return dict(shape=[3], strides=[1], storage_offset_bytes=0, storage_bytes=12,
                dtype='torch.float32', requires_grad=False, is_leaf=True, version=version,
                binary32_words=[struct.unpack('<I', struct.pack('<f', x))[0] for x in numbers],
                values=numbers, tensor_identity=str(identity), storage_identity=str(storage))


def saved(value, raised):
    return (dict(status='RAISED', error=dict(type='SyntheticSavedError', message='fixture only',
                                            traceback='synthetic fixture traceback'))
            if raised else dict(status='UNPACKED', tensor=copy.deepcopy(value)))


def capture(label, step, state=None, raised=False):
    old=tensor(29,101,201)
    return dict(label=label,step=step,old=old,old_alias=tensor(29,102,201),
                old_saved=saved(old,False),
                new=None if state is None else dict(tensor=copy.deepcopy(state),
                    alias=dict(copy.deepcopy(state),tensor_identity='302'),saved=saved(state,raised)))


def fixtures(specification, contract, alternate):
    selected=specification['independent_groups']['original_owned_sgd16']
    original=dict(schema='heptatorch.pinned-torch-optimizer-object-observations.v1',status='OBSERVED',
        cases=24,expected_cases=24,probe_errors=0,native_executed=False,native_values_compared=0,
        source_files_unchanged={'synthetic':True},
        probe_sha256='f69340170dc2e55886bca73a8d37265ba2c95a8c793c7633c7e8a22234cfa386',
        case_plan=selected['original_all_case_names'],
        rows=[dict(case=name,status='OBSERVED',observation={'synthetic_fixture':True})
              for name in selected['original_all_case_names']])
    schedules=[]
    for index, recipe in enumerate(specification['independent_groups']['original_schedule5']['schedules'],1):
        row=dict(index=index,case=recipe['case'],recipe=copy.deepcopy(recipe),status='OBSERVED',steps=[],
                 initial={'synthetic_fixture':True},state_lifecycle_initial=capture('initial',0))
        for step in range(1,recipe['steps']+1):
            state=tensor(17+step,301,401)
            raw=dict(step=step,gradient_input={'synthetic_fixture':True},status='OBSERVED',
                after_zero_grad={'synthetic_fixture':True},loss={'synthetic_fixture':True},
                growth_inputs=[dict(recipe=copy.deepcopy(g)) for g in recipe['growth'] if g['step']==step],
                after_backward={'synthetic_fixture':True},
                after_step={'optimizer_state':{'p':{'fields':{'momentum_buffer':{'tensor':copy.deepcopy(state)}}}}},
                state_lifecycle_before_reset=capture('before-reset-'+str(step),step,state,alternate and step%2==0),
                state_lifecycle_after_reset=capture('after-reset-'+str(step),step,state,alternate and step%2==0))
            row['steps'].append(raw)
        row['state_lifecycle_before_destruction']=capture('before-final-destruction',recipe['steps'],state,alternate)
        row['state_lifecycle_final']=dict(
            optimizer_gone=capture('optimizer-gone-public-state-still-live',-1,state,alternate),
            old_alias_after_public_release=tensor(29,102,201),
            old_saved_only=dict(expired=bool(alternate),saved=saved(tensor(29,101,201),alternate)),
            old_expired_after_saved_release=not alternate,
            new_alias_before_public_release=dict(state,tensor_identity='302'),
            new_alias_after_public_release=dict(state,tensor_identity='302'),
            new_saved_only=dict(expired=not alternate,saved=saved(state,not alternate)),
            new_expired_after_saved_release=bool(alternate))
        schedules.append(row)
    long=dict(schema='heptatorch.owned-sgd.original-five-official-observations.v2',status='OBSERVED',
        plan_sha256='899e57decc8244e8f207bd3057814c27470b9e4a697b737326f4ed968b32b1a2',
        expected_cases=5,cases=5,expected_steps=288,steps=288,native_executed=False,native_values_compared=0,
        source_recheck_errors=[],error=None,rows=schedules,lifecycle_observation_contract=contract)
    return original,long


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generated',type=Path,required=True)
    parser.add_argument('--inputs',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists(),'new source-only checker output')
    package=args.generated/'repository/tests/public_sgd_owned_state_reference_v2'
    raw=(package/'source-contract.json').read_bytes()
    contract=json.loads(raw)
    parents=json.loads(args.inputs.read_text())
    files={p.relative_to(package).as_posix():p.read_bytes()for p in package.rglob('*')if p.is_file()}
    need(set(files)==set(contract['runtime_files'])|{'source-contract.json'},'exact declared full source population')
    for name,row in contract['runtime_files'].items():
        need(pin(files[name])==row,'complete physical runtime source '+name)
    need(contract['ancestor_contract']==pin(parents['parent_contract']['text']),'whole exact ancestor')
    inverse=json.loads(files['lifecycle-source-derivation.json'])
    inverses=dict(inverse['complete_inverses'])
    inverses['original_schedule_to_lifecycle']=inverse['original_schedule_to_lifecycle']
    for name,record in inverses.items():
        before,after=record['before'],record['after']
        need(pin(before)==record['before_pin']and pin(after)==record['after_pin'],'full inverse endpoints '+name)
        forward=before.splitlines(True)
        for edit in reversed(record['edits']):
            i,j=edit['before_range']
            need(''.join(forward[i:j])==edit['before'],'whole forward region '+name)
            forward[i:j]=edit['after'].splitlines(True)
        backward=after.splitlines(True)
        for edit in reversed(record['edits']):
            i,j=edit['after_range']
            need(''.join(backward[i:j])==edit['after'],'whole reverse region '+name)
            backward[i:j]=edit['before'].splitlines(True)
        need(''.join(forward)==after and ''.join(backward)==before,'whole two directions '+name)
    need(files['observations.py'].decode()==parents['parent_files']['observations.py']['text'],
         'old exact eight-field reader remains byte unchanged')
    for name in ('reference_runner.py','custody_reader.py','reference-original.py','reference-fields.py','plan.json'):
        need(files[name].decode()==parents['parent_files'][name]['text'],'complete official original body '+name)
    before_ast=ast.parse(parents['extended_schedule']['text'])
    after_ast=ast.parse(files['reference_schedule5.py'])
    for name in ('execute',):
        before=next(n for n in before_ast.body if isinstance(n,ast.FunctionDef)and n.name==name)
        after=next(n for n in after_ast.body if isinstance(n,ast.FunctionDef)and n.name==name)
        need(ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False),
             'full frozen lifecycle execute AST unchanged')
    ast_files=[]
    for name,raw_file in files.items():
        if name.endswith('.py'):
            ast.parse(raw_file,filename=name);ast_files.append(name)
    sys.path.insert(0,str(package))
    original_reader=load(package/'observations.py','observations_v1_fixture_reader')
    reader=load(package/'observations_v2.py','observations_v2_fixture_reader')
    fields=load(package/'lifecycle_fields.py','lifecycle_fixture_fields')
    specification=json.loads(files['plan.json'])
    declared=json.loads(files['observation-contract.json'])
    accepted=[]
    for alternate in (False,True):
        old,current=fixtures(specification,declared,alternate)
        result=reader.check(old,current)
        need(result['scheduled_steps']==288 and result['lifecycle_step_records']==576
             and result['lifecycle_capture_count']==591,'complete new format count')
        need(current['rows'][0]['steps'][0]['state_lifecycle_before_reset']['new']['tensor']['version']==18,
             'fixture Version remains an observed integer, not reset to an expected value')
        accepted.append(result)
    original,current=fixtures(specification,declared,True)
    legacy=copy.deepcopy(current)
    legacy['schema']='heptatorch.owned-sgd.original-five-official-observations.v1'
    legacy.pop('lifecycle_observation_contract')
    for row in legacy['rows']:
        for key in ('state_lifecycle_initial','state_lifecycle_before_destruction','state_lifecycle_final'):
            row.pop(key)
        for step in row['steps']:
            step.pop('state_lifecycle_before_reset')
            step.pop('state_lifecycle_after_reset')
    original_reader.check(original,legacy)
    rejected=[]
    def reject(name,transform):
        bad=copy.deepcopy(current)
        transform(bad)
        try:
            reader.check(original,bad)
        except (AssertionError,KeyError,ValueError,TypeError,OverflowError):
            rejected.append(name)
        else:
            raise AssertionError('fixture unexpectedly accepted '+name)
    reject('missing_before_capture',lambda x:x['rows'][0]['steps'][0].pop('state_lifecycle_before_reset'))
    reject('missing_after_capture',lambda x:x['rows'][0]['steps'][0].pop('state_lifecycle_after_reset'))
    reject('unknown_step_field',lambda x:x['rows'][0]['steps'][0].update(unknown=True))
    reject('unknown_row_field',lambda x:x['rows'][0].update(unknown=True))
    reject('wrong_format_version',lambda x:x.update(schema='heptatorch.owned-sgd.original-five-official-observations.v1'))
    reject('wrong_declared_contract',lambda x:x['lifecycle_observation_contract'].update(lifecycle_step_records=575))
    reject('wrong_capture_label',lambda x:x['rows'][0]['steps'][0]['state_lifecycle_after_reset'].update(label='wrong'))
    reject('negative_observed_Version',lambda x:x['rows'][0]['state_lifecycle_initial']['old'].update(version=-1))
    reject('boolean_Version',lambda x:x['rows'][0]['state_lifecycle_initial']['old'].update(version=True))
    reject('raw_word_value_conflict',lambda x:x['rows'][0]['state_lifecycle_initial']['old']['binary32_words'].__setitem__(0,0))
    reject('missing_raw_tensor_field',lambda x:x['rows'][0]['state_lifecycle_initial']['old'].pop('storage_identity'))
    reject('missing_Saved_traceback',lambda x:x['rows'][0]['steps'][1]['state_lifecycle_before_reset']['new']['saved']['error'].pop('traceback'))
    reject('unexpected_Saved_outcome',lambda x:x['rows'][0]['steps'][0]['state_lifecycle_before_reset']['old_saved'].update(status='IGNORED'))
    reject('weak_integer_not_boolean',lambda x:x['rows'][0]['state_lifecycle_final']['old_saved_only'].update(expired=0))
    reject('missing_release_field',lambda x:x['rows'][0]['state_lifecycle_final'].pop('new_saved_only'))
    reject('wrong_optimizer_state_identity',lambda x:x['rows'][0]['steps'][0]['state_lifecycle_before_reset']['new']['tensor'].update(tensor_identity='999'))
    reject('missing_last_schedule_step',lambda x:x['rows'][-1]['steps'].pop())
    try:
        original_reader.check(original,current)
    except AssertionError:
        rejected.append('old_reader_does_not_silently_accept_v2')
    else:
        raise AssertionError('old reader accepted new version')
    # Final read binds every physical byte again after all pure format checks.
    need(files=={p.relative_to(package).as_posix():p.read_bytes()for p in package.rglob('*')if p.is_file()},
         'all source files unchanged after pure schema checks')
    result=dict(schema='heptatorch.public-sgd.lifecycle-reader-static-check.v2',status='PASS_SOURCE_ONLY',
        source_contract=pin(raw),sources={name:pin(body)for name,body in sorted(files.items())},
        AST=sorted(ast_files),whole_inverses=list(inverses),accepted_synthetic_formats=accepted,
        exact_rejected_synthetic_formats=rejected,old_format_positive_fixture=True,
        no_Torch_no_native=True,official_reference_observation_generated=False,
        unknown_default_session='64866',unknown_session_replayed=False)
    raw_result=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with args.output.open('xb')as stream:
        stream.write(raw_result)
    need(args.output.read_bytes()==raw_result,'complete checker output readback')
    print(json.dumps(dict(status=result['status'],AST=len(ast_files),inverse_count=len(inverses),
        accepted=len(accepted),rejected=len(rejected),actual_reference=None,actual_native=None,
        result=pin(raw_result)),sort_keys=True))


if __name__=='__main__':
    main()
