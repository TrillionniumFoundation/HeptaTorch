"""Independent complete source admission; actual build admission is separate."""
import json
from pathlib import Path
import stat

from common import HERE, ROOT, IMAGE, SOURCE, module, need, pin, plan

BASE_BINDING='235ac0bf8e36ee1802025bfc13712fb73a9f65ddfb410185c68b74f561ee281b'


def contract(expected,inputs):
    value=json.loads(inputs.bind(HERE/'source-contract.json',expected))
    need(value['schema']=='heptatorch.successor2044.owned-sgd-source.v1'
         and value['source_sha256']==SOURCE and value['native_sha256']==IMAGE,
         'one fixed independent owned-SGD source contract')
    need(value['scope']==dict(original_reference_cases=24,selected_owned_SGD_cases=16,
         original_long_schedules=5,scheduled_steps=288,old_explicit_state_Version_gap='OPEN_UNCHANGED'),
         'two independent groups and original gap preserved')
    wanted=set(value['runtime_files'])
    need('source-contract.json'not in wanted,'noncircular full runtime file binding')
    observed=set()
    for path in HERE.rglob('*'):
        state=path.lstat()
        need(not stat.S_ISLNK(state.st_mode),'no hidden package source aliases')
        if stat.S_ISDIR(state.st_mode):
            continue
        need(stat.S_ISREG(state.st_mode)and state.st_nlink==1,'ordinary single-link package sources only')
        if path.suffix in('.py','.json','.jsonl'):
            observed.add(path.relative_to(HERE).as_posix())
    need(observed==wanted|{'source-contract.json'},'independent exact full Python/JSON source population')
    for name,row in value['runtime_files'].items():
        relative=Path(name)
        need(not relative.is_absolute()and '..'not in relative.parts and relative.as_posix()==name,
             'fixed local source path')
        need(set(row)=={'bytes','sha256','git_blob_sha1'},'whole local source identity schema')
        inputs.bind(HERE/relative,row)
    for name,row in value['repository_inputs'].items():
        relative=Path(name)
        need(not relative.is_absolute()and '..'not in relative.parts and relative.as_posix()==name,
             'fixed complete repository input path')
        need(set(row)=={'bytes','sha256','git_blob_sha1'},'whole repository source identity schema')
        inputs.bind(ROOT/relative,row)
    plan()
    return value


def build(directory,expected,inputs):
    binding=module(ROOT/'tests/successor2044_inherited_v1/binding.py',
                   'owned_sgd_actual37_cold_binding',BASE_BINDING)
    built,bodies=binding.bind_build(directory,expected,inputs)
    need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE
         and built['functions']==len(bodies)==2044 and len(built['units'])==37,
         'same exact actual source and full fresh37 build')
    roles=inputs.json(HERE/'owner-role-source.json')
    names=('private_hold','public_hold','public_hold_release','public_saved','saved_public_release',
           'saved_release','so_saved_live','native_softmin_protocol_public_count',
           'rankn_previous_public_node','drop_tensor','public_node','graph_collect','tensor_row_release')
    need(roles['schema']=='heptatorch.owned-sgd.complete-current-public-owner-roles.v1'
         and roles['source']['sha256']==SOURCE and roles['functions']==2044
         and set(roles['roles'])==set(names),'independently fixed current public-release source roles')
    for name in names:
        expected=roles['roles'][name]
        need(set(expected)=={'bytes','sha256','git_blob_sha1','text'}
             and bodies[name]==expected['text'].encode()
             and pin(bodies[name])=={key:expected[key]for key in ('bytes','sha256','git_blob_sha1')},
             'entire actual current Owner/public lifetime body '+name)
    return built,bodies
