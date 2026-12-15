"""Independent complete source admission; actual build admission is separate."""
import json
from pathlib import Path
import stat

from common import HERE, ROOT, IMAGE, SOURCE, module, need, plan

BASE_BINDING='235ac0bf8e36ee1802025bfc13712fb73a9f65ddfb410185c68b74f561ee281b'


def contract(expected,inputs):
    value=json.loads(inputs.bind(HERE/'source-contract.json',expected))
    need(value['schema']=='heptatorch.public-sgd.lifecycle-reference-source.v2'
         and value['source_sha256']==SOURCE and value['native_sha256']==IMAGE,
         'one fixed independent owned-SGD source contract')
    need(value['scope']==dict(original_reference_cases=24,selected_owned_SGD_cases=16,
         original_long_schedules=5,scheduled_steps=288,old_explicit_state_Version_gap='OPEN_UNCHANGED'),
         'two independent groups and original gap preserved')
    from lifecycle_fields import observation_contract
    need(value['observation_format']==observation_contract()
         and value['ancestor_contract']=={'bytes':6492,
             'sha256':'f313db515053a9c731254ed9f8856c372306dbb7675da8e147f8c2b6b9a90f1d',
             'git_blob_sha1':'d9250c883d0f731d789139237691c624eba9f702'},
         'complete versioned format and exact prior published reference contract')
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


