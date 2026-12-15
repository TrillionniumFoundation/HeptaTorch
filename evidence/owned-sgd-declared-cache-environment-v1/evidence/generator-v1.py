#!/usr/bin/env python3
"""Derive an explicit single-key cache initialization from the actual failed gate.

This writes new source checkouts and reversible reviews only. It does not import
Torch, execute the native image, launch CI, or alter an existing source tree.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path

BASE=Path('/workspace/scratch/96be4b2d4f31/native_ops')
REF_PARENT=BASE/'owned_sgd_provenance_fix_v1/repository'
NATIVE_PARENT=BASE/'owned_sgd_native99_recovered_v1'
OUT=BASE/'owned_sgd_environment_fix_v1'
REF='tests/successor2044_owned_sgd_reference_v1'
NATIVE='tests/successor2044_owned_sgd_v1'
REF_HELPER='tools/ci/successor2044_owned_sgd_reference_v1/verify_ci.py'
NATIVE_HELPER='tools/ci/successor2044_owned_sgd_v1/verify_ci.py'
REF_WORKFLOW='.github/workflows/successor2044-owned-sgd-reference.yml'
NATIVE_WORKFLOW='.github/workflows/successor2044-owned-sgd-native.yml'

def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def dump(value):
    return json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n'

def apply(before,edits):
    after=before
    for edit in edits:
        assert after.count(edit['before'])==edit['count'],(edit['before'][:80],after.count(edit['before']))
        after=after.replace(edit['before'],edit['after'])
    reverse=after
    for edit in reversed(edits):
        assert reverse.count(edit['after'])==edit['count'],(edit['after'][:80],reverse.count(edit['after']))
        reverse=reverse.replace(edit['after'],edit['before'])
    assert reverse==before
    return after

def edit(before,after,count=1):
    return dict(before=before,after=after,count=count)

WRAPPER_EDITS=[
    edit('import json\nfrom pathlib import Path\n','import json\nimport os\nfrom pathlib import Path\n'),
    edit("""        actual=custody.actual_process(target)
        need(actual['argv']==old_orig_argv and actual['environment']==custody.BASE_ENVIRONMENT,
             'real original process argv and clean environment retained; no synthetic invocation')
""","""        actual=custody.actual_process(target)
        context['actual_process']=actual
        need(actual==context['initialized_process'] and actual['argv']==old_orig_argv,
             'full actual process including its one declared cache initialization survives import unchanged')
"""),
    edit("""        context['actual_process']=actual
        context['raw_custody_sha256']=pin(inputs.bind(capsule/'reference-inputs.json'))['sha256']
""","""        context['raw_custody_sha256']=pin(inputs.bind(capsule/'reference-inputs.json'))['sha256']
"""),
    edit("""    try:
        sys.argv=argv
        target_exit=original_main()
""","""    try:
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
"""),
    edit("""    finally:
        custody.finish_torch_capture(capture)
        namespace['execute']=original_execute
""","""    finally:
        context['final_process']=custody.actual_process(target)
        custody.finish_torch_capture(capture)
        namespace['execute']=original_execute
"""),
]
READER_EDITS=[
    edit("""    actual=context['actual_process']
    need(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'
""","""    actual=context['actual_process']
    expected_environment=dict(custody.BASE_ENVIRONMENT,
        TORCHINDUCTOR_CACHE_DIR=str(output/'reference-custody/torchinductor-cache'))
    need(context['initial_process']==dict(actual,environment=custody.BASE_ENVIRONMENT)
         and context['initialized_process']==actual and context['final_process']==actual
         and context['environment_initialization']==dict(
             schema='heptatorch.owned-sgd.declared-cache-initialization.v1',
             assignments={'TORCHINDUCTOR_CACHE_DIR':expected_environment['TORCHINDUCTOR_CACHE_DIR']}),
         'complete clean initial identity and the one declared cache assignment, with no later process mutation')
    need(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'
"""),
    edit("         and actual['environment']==custody.BASE_ENVIRONMENT\n",
         "         and actual['environment']==expected_environment\n"),
]
README_APPEND="""
### Explicit cache initialization after the retained environment failure

The supervisor still spawns the exact original three-variable clean environment.
The wrapper records that real initial process before importing Torch. It then
assigns only `TORCHINDUCTOR_CACHE_DIR` to the new result's absolute
`reference-custody/torchinductor-cache` path and records the initialized process.
No CPU capability setting is introduced. Import, numerical execution, and the
final pure reader must preserve the entire initialized process record, including
every environment key; unexpected additions, removals, or changed values fail.
Actual post-import and final dictionaries are retained before the relevant checks.

Run 49469832408 passed all eleven original provenance checks, then failed before
any numerical recipe at the old requirement that the post-import environment
still equal the initial three-variable environment. That failed wrapper did not
save the changed environment dictionary, so its precise changed keys remain
unknown. The frozen official cache helper independently demonstrates a cache-key
assignment; it does not prove that this was the only side effect in that run.
This source successor is not a new official-reference or native success.
"""

FAILURE=dict(run_id=49469832408,job_id=152287104211,
    head='124e8db1c78f99fb3b34b042f14b968eae9f254a',
    original_failure_preserved=True,original_numeric_oracle_ran=False,
    original_eleven_all_true=True,original_argv_rewritten=False,
    exact_changed_environment_keys='NOT_RECORDED_BY_FAILED_PARENT',
    log=dict(bytes=65738,sha256='150f9e1fc225821403ee5a1598474ddfa23bdf5af9d6213a556d2826740bee7f',
        git_blob_sha1='6a91d020d819a474c39d09141d9e3fac46a55678'),
    full_failure_closure=dict(bytes=33276,sha256='81d90b79d4a790c3e929b7a54ea1e9b97eff3d4502af9eed623a7acf85558fc3',
        git_blob_sha1='17244a6a67024ff702388b8767dc71cfe239f39d'),
    fix_scope='Record clean initial/full import/final process; declare only a private absolute cache key and require exact full equality.',
    frozen_upstream_cache_helper=dict(path='torch/_inductor/runtime/cache_dir_utils.py',bytes=1713,
        sha256='e009cb55b15513c48d84e02d1d3b498cce90f8b33cc000697dbbbc751d92e24b'),
    causal_limit='The original failure proves environment inequality but does not identify its exact keys.')

def fields_difference(a,b,path=()):
    if isinstance(a,dict) and isinstance(b,dict):
        out=[]
        for key in sorted(set(a)|set(b)):
            if key not in a or key not in b:
                out.append(dict(path=list(path+(key,)),before_present=key in a,after_present=key in b,
                    before=a.get(key),after=b.get(key)))
            else:out+=fields_difference(a[key],b[key],path+(key,))
        return out
    if a!=b:return [dict(path=list(path),before_present=True,after_present=True,before=a,after=b)]
    return []

def apply_fields(value,changes,reverse=False):
    value=copy.deepcopy(value)
    for change in reversed(changes) if reverse else changes:
        parent=value
        for key in change['path'][:-1]:parent=parent[key]
        key=change['path'][-1]
        a,b=('after','before') if reverse else ('before','after')
        assert (key in parent)==change[a+'_present']
        if change[a+'_present']:assert parent[key]==change[a]
        if change[b+'_present']:parent[key]=change[b]
        else:del parent[key]
    return value

def source_names(repo,package,helper,workflow):
    contract=json.loads((repo/package/'source-contract.json').read_bytes())
    return sorted([package+'/'+n for n in contract['runtime_files']]+
        [package+'/source-contract.json',package+'/README.md',helper,workflow])

def complete_review(before,after,edits,repository,package,helper,workflow,parent):
    files={}
    for name in before:
        row=dict(before=dict(**pin(before[name]),text=before[name]),
            after=dict(**pin(after[name]),text=after[name]),edits=edits.get(name,[]))
        if before[name]!=after[name]:
            if name.endswith('.json'):
                a,b=json.loads(before[name]),json.loads(after[name])
                changes=fields_difference(a,b)
                assert apply_fields(a,changes)==b and apply_fields(b,changes,True)==a
                row['JSON_field_inverses']=changes
            else:assert apply(before[name],row['edits'])==after[name]
        files[name]=row
        path=repository/name;path.parent.mkdir(parents=True,exist_ok=True)
        assert not path.exists();path.write_text(after[name])
    contract=json.loads(after[package+'/source-contract.json'])
    for name,row in contract['runtime_files'].items():
        assert pin(after[package+'/'+name])==row
    return dict(schema='heptatorch.owned-sgd.explicit-cache-environment-successor.v1',
        status='SOURCE_ONLY_UNEXECUTED',parent=parent,original_failure=FAILURE,files=files,
        changed=[n for n in before if before[n]!=after[n]],
        unchanged=[n for n in before if before[n]==after[n]],
        execution_boundary=dict(Torch_executed=False,native_executed=False,CI_dispatched=False,
            original283_explicit_state_Version='OPEN_UNCHANGED',owned_Version_exceptions_allowed=0,
            unchanged_original24=True,unchanged_original16=True,unchanged_five_schedules=[64,64,64,64,32],
            unchanged_original_supervisor=True,unchanged_original_eleven=True,unchanged_installed_members=12567))

def main():
    assert not OUT.exists()
    OUT.mkdir()
    refnames=source_names(REF_PARENT,REF,REF_HELPER,REF_WORKFLOW);assert len(refnames)==19
    rb={n:(REF_PARENT/n).read_text()for n in refnames};ra=copy.deepcopy(rb);re={}
    assert pin(rb[REF+'/reference_runner.py'])['sha256']=='1b49f0e1092cccf44fc20530c590fd140fdbc7ed58f2b62bedbec84da0413cdb'
    assert pin(rb[REF+'/source-contract.json'])['sha256']=='9f6967084659edf79318835c7cb736f62a27e0415d4d2a703ef95fb0d143e5f5'
    for name,changes in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',READER_EDITS)]:
        path=REF+'/'+name;ra[path]=apply(rb[path],changes);re[path]=changes
    deriv=json.loads(rb[REF+'/reference-entry-derivation.json'])
    for name,changes in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',READER_EDITS)]:
        row=deriv['files'][name]
        assert row['after']==pin(rb[REF+'/'+name]) and row['before_complete_text'] is not None
        row['edits']+=changes;row['after']=pin(ra[REF+'/'+name])
        assert apply(row['before_complete_text'],row['edits'])==ra[REF+'/'+name]
    deriv['actual_environment_failure']=FAILURE
    ra[REF+'/reference-entry-derivation.json']=dump(deriv)
    rc=json.loads(rb[REF+'/source-contract.json'])
    for name in rc['runtime_files']:rc['runtime_files'][name]=pin(ra[REF+'/'+name])
    ra[REF+'/source-contract.json']=dump(rc)
    re[REF_WORKFLOW]=[edit(pin(rb[REF+'/source-contract.json'])['sha256'],
        pin(ra[REF+'/source-contract.json'])['sha256'],3)]
    ra[REF_WORKFLOW]=apply(rb[REF_WORKFLOW],re[REF_WORKFLOW])
    re[REF+'/README.md']=[edit(rb[REF+'/README.md'],rb[REF+'/README.md']+README_APPEND)]
    ra[REF+'/README.md']=apply(rb[REF+'/README.md'],re[REF+'/README.md'])
    refrepo=OUT/'reference/repository'
    rr=complete_review(rb,ra,re,refrepo,REF,REF_HELPER,REF_WORKFLOW,
        dict(head=FAILURE['head'],master='902f8a1e52c5e5811fc503eace403ae19601edfc'))
    assert len(rr['changed'])==6 and len(rr['unchanged'])==13 and ra[REF_HELPER]==rb[REF_HELPER]
    for name,expected in rc['repository_inputs'].items():
        raw=(REF_PARENT/name).read_bytes();assert pin(raw)==expected
        path=refrepo/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    rr['repository_inputs']={n:dict(**v,text=(refrepo/n).read_text())for n,v in rc['repository_inputs'].items()}
    (OUT/'reference/complete-review.json').write_text(dump(rr))

    nnames=source_names(NATIVE_PARENT,NATIVE,NATIVE_HELPER,NATIVE_WORKFLOW);assert len(nnames)==45
    nb={n:(NATIVE_PARENT/n).read_text()for n in nnames};na=copy.deepcopy(nb);ne={}
    for name,changes in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',READER_EDITS),
                         ('reference_custody.py',READER_EDITS)]:
        path=NATIVE+'/'+name;na[path]=apply(nb[path],changes);ne[path]=changes
    bridge=json.loads(nb[NATIVE+'/reference-custody-derivation.json'])
    assert bridge['before_complete_text']==rb[REF+'/custody_reader.py']
    bridge['before_complete_text']=ra[REF+'/custody_reader.py'];bridge['before']=pin(bridge['before_complete_text'])
    bridge['after']=pin(na[NATIVE+'/reference_custody.py'])
    changes=[edit(x['before'],x['after'],x.get('occurrences',x.get('count',1)))for x in bridge['edits']]
    assert apply(bridge['before_complete_text'],changes)==na[NATIVE+'/reference_custody.py']
    na[NATIVE+'/reference-custody-derivation.json']=dump(bridge)
    entry=json.loads(nb[NATIVE+'/comparison-entry-derivation.json'])
    for name,changes in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',READER_EDITS)]:
        row=entry['files'][name]
        assert row['after']['text']==nb[NATIVE+'/'+name]
        row['edits'] += [dict(before=x['before'],after=x['after'],occurrences=x['count'])for x in changes]
        row['after']=dict(**pin(na[NATIVE+'/'+name]),text=na[NATIVE+'/'+name])
        assert apply(row['before']['text'],[edit(x['before'],x['after'],x['occurrences'])for x in row['edits']])==row['after']['text']
    entry['actual_environment_failure']=FAILURE
    na[NATIVE+'/comparison-entry-derivation.json']=dump(entry)
    p=NATIVE+'/reference_input.py'
    ne[p]=[edit(pin(rb[REF+'/source-contract.json'])['sha256'],pin(ra[REF+'/source-contract.json'])['sha256']),
        edit(pin(nb[NATIVE+'/reference_custody.py'])['sha256'],pin(na[NATIVE+'/reference_custody.py'])['sha256'])]
    na[p]=apply(nb[p],ne[p])
    nc=json.loads(nb[NATIVE+'/source-contract.json'])
    for name in nc['runtime_files']:nc['runtime_files'][name]=pin(na[NATIVE+'/'+name])
    dependency_changes=[]
    for name,row in nc['repository_inputs'].items():
        if name.startswith(REF+'/'):
            new=pin(ra[name])
            if new!=row:dependency_changes.append(dict(path=name,before=row,after=new))
            nc['repository_inputs'][name]=new
    assert len(dependency_changes)==4
    na[NATIVE+'/source-contract.json']=dump(nc)
    ne[NATIVE_WORKFLOW]=[]
    for old,new in [(pin(nb[NATIVE+'/source-contract.json'])['sha256'],pin(na[NATIVE+'/source-contract.json'])['sha256']),
                    (pin(rb[REF+'/source-contract.json'])['sha256'],pin(ra[REF+'/source-contract.json'])['sha256'])]:
        ne[NATIVE_WORKFLOW].append(edit(old,new,na[NATIVE_WORKFLOW].count(old)))
        assert ne[NATIVE_WORKFLOW][-1]['count']>0
        na[NATIVE_WORKFLOW]=apply(na[NATIVE_WORKFLOW],[ne[NATIVE_WORKFLOW][-1]])
    ne[NATIVE+'/README.md']=[edit(nb[NATIVE+'/README.md'],nb[NATIVE+'/README.md']+README_APPEND)]
    na[NATIVE+'/README.md']=apply(nb[NATIVE+'/README.md'],ne[NATIVE+'/README.md'])
    nrepo=OUT/'native/repository'
    nr=complete_review(nb,na,ne,nrepo,NATIVE,NATIVE_HELPER,NATIVE_WORKFLOW,
        dict(master='e62e1f9f05e44e25797d80067039c66efe297f52',
            raw_review='84c839d8c85366339e8ed209fd463fdce2946431'))
    assert len(nr['changed'])==9 and len(nr['unchanged'])==36 and na[NATIVE_HELPER]==nb[NATIVE_HELPER]
    nr['reference_repository_input_changes']=dependency_changes
    for name,expected in nc['repository_inputs'].items():
        raw=ra[name].encode()if name.startswith(REF+'/')else(NATIVE_PARENT/name).read_bytes()
        assert pin(raw)==expected
        path=nrepo/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    nr['repository_inputs']={n:dict(**v)for n,v in nc['repository_inputs'].items()}
    nr['reference_complete_sources']={n:dict(**pin(s),text=s)for n,s in ra.items()}
    (OUT/'native/complete-review.json').write_text(dump(nr))
    compile_counts={}
    for label,repo in [('reference',refrepo),('native',nrepo)]:
        paths=sorted(repo.rglob('*.py'))
        for path in paths:
            raw=path.read_bytes();ast.parse(raw,filename=str(path));compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
        compile_counts[label]=len(paths)
    assert compile_counts==dict(reference=20,native=69)
    result=dict(status='PASS_COMPLETE_SOURCE_DERIVATION_AND_AST_ONLY',
        reference_sources=19,reference_changed=6,native_sources=45,native_changed=9,
        reference_dependencies=11,native_dependencies=54,Python_AST_counts=compile_counts,
        reference_contract=pin(ra[REF+'/source-contract.json']),
        native_contract=pin(na[NATIVE+'/source-contract.json']),
        reference_helper=pin(ra[REF_HELPER]),native_helper=pin(na[NATIVE_HELPER]),
        reference_workflow=pin(ra[REF_WORKFLOW]),native_workflow=pin(na[NATIVE_WORKFLOW]),
        original_failure=FAILURE,Torch_executed=False,native_executed=False,CI_dispatched=False)
    (OUT/'generation-result.json').write_text(dump(result))
    print(dump(result))

if __name__=='__main__':main()

