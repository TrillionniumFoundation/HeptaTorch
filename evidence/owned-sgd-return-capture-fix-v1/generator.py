#!/usr/bin/env python3
"""Derive the actual-return provenance capture; never execute Torch/native."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import shutil

PARENT=Path('/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd2044_v1')
OUT=Path('/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd_provenance_fix_v1')
PACKAGE='tests/successor2044_owned_sgd_reference_v1'
HELPER='tools/ci/successor2044_owned_sgd_reference_v1/verify_ci.py'
WORKFLOW='.github/workflows/successor2044-owned-sgd-reference.yml'

def pin(raw):
    if isinstance(raw,str): raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def dump(value):
    return json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n'

WRAPPER_EDITS=[
('import sys\nimport traceback\n','import sys\nimport traceback\nimport types\n'),
("    original_execute=namespace['execute']\n    need(original_execute is scope['execute'],'one original numerical function object')\n",
 "    original_execute=namespace['execute']\n    original_runpy=namespace['runpy']\n    need(original_execute is scope['execute']and original_runpy is runpy,\n         'one original numerical function object and original stdlib runpy module')\n"),
("    failure=None\n    def capture_then_execute(*values,**keywords):\n",
 """    failure=None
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
"""),
("        provenance=json.loads(inputs.bind(report_path.with_name(report_path.stem+'-provenance.json')))\n",
 "        need(len(returned_support)==1 and context['support_import']['calls']==1\n             and context['support_import']['returned']is True and values[0]is returned_support[0]['torch'],\n             'the unchanged recipe receives the exact Torch object returned by the one real support import')\n        provenance=json.loads(inputs.bind(report_path.with_name(report_path.stem+'-provenance.json'),\n            context['support_import']['provenance_file']))\n        need(provenance==returned_support[0]['PROVENANCE'],'physical provenance remains the actual returned object value')\n"),
("    namespace['execute']=capture_then_execute\n    try:\n",
 "    namespace['execute']=capture_then_execute\n    namespace['runpy']=types.SimpleNamespace(run_path=capture_support)\n    try:\n"),
("        namespace['execute']=original_execute\n        sys.argv=old_argv\n",
 "        namespace['execute']=original_execute\n        namespace['runpy']=original_runpy\n        sys.argv=old_argv\n")]

READER_EDIT=(
"    need(report['oracle_provenance']==report_provenance,'actual original provenance record and numerical receipt')\n",
"""    need(report['oracle_provenance']==report_provenance,'actual original provenance record and numerical receipt')
    support_path=ROOT/'tests/pytorch_oracle.py'
    provenance_path=report_path.with_name(report_path.stem+'-provenance.json')
    expected_import=dict(schema='heptatorch.owned-sgd.returned-support-provenance.v1',calls=1,returned=True,
        source_path=str(support_path),source=pin(inputs.bind(support_path,table['repository_inputs']['tests/pytorch_oracle.py'])),
        run_name={'original24':'optimizer_object_probe_support',
            'schedule5':'owned_sgd_schedule5_original_support',
            'compare5':'owned_sgd_comparison_original_support'}[phase],
        actual_support_argv=[str(support_path),'/dev/null',str(provenance_path),
            str(ROOT/'compatibility/pytorch-oracle-lock.json')],
        actual_original_argv=command,provenance_path=str(provenance_path),
        provenance_file=pin(inputs.bind(provenance_path)),
        provenance_origin='actual_returned_PROVENANCE_captured_by_wrapper')
    need(context['support_import']==expected_import,
         'one actual original support import and a complete physical copy of its returned provenance')
""")

def apply(before,edits):
    after=before
    for old,new in edits:
        assert after.count(old)==1,(old[:100],after.count(old))
        after=after.replace(old,new,1)
    reverse=after
    for old,new in reversed(edits):
        assert reverse.count(new)==1,(new[:100],reverse.count(new))
        reverse=reverse.replace(new,old,1)
    assert reverse==before
    return after

def main():
    assert not OUT.exists()
    (OUT/'repository').mkdir(parents=True)
    repo=OUT/'repository'
    oldrepo=PARENT/'repository'
    oldcontract=json.loads((oldrepo/PACKAGE/'source-contract.json').read_bytes())
    names=sorted([PACKAGE+'/'+n for n in oldcontract['runtime_files']]+[PACKAGE+'/source-contract.json',PACKAGE+'/README.md',HELPER,WORKFLOW])
    assert len(names)==19
    before={n:(PARENT/'parent-reference-compact-workflow.yml'if n==WORKFLOW else oldrepo/n).read_text()for n in names}
    assert pin(before[WORKFLOW])==dict(bytes=15709,sha256='861cac02a97bdfb6f746963abdb3ba2add4b46723761c8dc7c88acd5dca269f6',git_blob_sha1='34fda2dd26020f7b3bcecaab6570ee745b407d98')
    after=copy.deepcopy(before)
    per_edits={}
    for name,edits in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',[READER_EDIT])]:
        rel=PACKAGE+'/'+name
        after[rel]=apply(before[rel],edits);per_edits[rel]=edits
    deriv=json.loads(before[PACKAGE+'/reference-entry-derivation.json'])
    for name,edits in [('reference_runner.py',WRAPPER_EDITS),('custody_reader.py',[READER_EDIT])]:
        row=deriv['files'][name]
        assert row['after']==pin(before[PACKAGE+'/'+name])
        if row['before_complete_text'] is None:
            assert row['edits']==[] and row['before']==row['after']
            row['before_complete_text']=before[PACKAGE+'/'+name]
        row['edits'] += [dict(before=a,after=b,count=1)for a,b in edits]
        row['after']=pin(after[PACKAGE+'/'+name])
        row['whole_inverse']=True
        assert apply(row['before_complete_text'],[(z['before'],z['after'])for z in row['edits']])==after[PACKAGE+'/'+name]
    assert deriv['identical_full_files']==12
    deriv['identical_full_files']=11
    deriv['actual_provenance_failure']=dict(run_id=49460219108,job_id=152255146767,
        original_failure_preserved=True,original_numeric_oracle_ran=False,
        log=dict(bytes=66585,sha256='7a356d2a64910a587a0b4835db777927abd25115b56bdd3c7400cc0766b11562',git_blob_sha1='6425e35a40a28dd05f458342abed0d2d0ab559ed'),
        cause='Imported support returned PROVENANCE but did not write its success file; the wrapper read that absent file.',
        fix='Capture the actual delegated runpy return exclusively before the unchanged numerical function; preserve every original eleven-predicate check.')
    after[PACKAGE+'/reference-entry-derivation.json']=dump(deriv)
    contract=copy.deepcopy(oldcontract)
    for n in ('reference_runner.py','custody_reader.py','reference-entry-derivation.json'):
        contract['runtime_files'][n]=pin(after[PACKAGE+'/'+n])
    after[PACKAGE+'/source-contract.json']=dump(contract)
    helper_edits=[("need(changed==['admission.py','reference_runner.py'],'only separate namespace entry surfaces')",
        "need(changed==['admission.py','custody_reader.py','reference_runner.py'],\n             'separate namespace entry and transparent capture of actual returned original provenance')")]
    after[HELPER]=apply(before[HELPER],helper_edits);per_edits[HELPER]=helper_edits
    workflow=before[WORKFLOW]
    workflow_edits=[]
    for old,new,count in [(pin(before[PACKAGE+'/source-contract.json'])['sha256'],pin(after[PACKAGE+'/source-contract.json'])['sha256'],3),
                          (pin(before[HELPER])['sha256'],pin(after[HELPER])['sha256'],2)]:
        assert workflow.count(old)==count
        workflow=workflow.replace(old,new)
        workflow_edits.append(dict(before=old,after=new,count=count))
    after[WORKFLOW]=workflow
    for n,s in after.items():
        p=repo/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
        if n.endswith('.py'):ast.parse(s,filename=n)
    for n,expected in contract['repository_inputs'].items():
        raw=(oldrepo/n).read_bytes();assert pin(raw)==expected
        p=repo/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    changed=[n for n in names if before[n]!=after[n]]
    assert len(changed)==6
    unchanged=[n for n in names if before[n]==after[n]]
    result=dict(schema='heptatorch.owned-sgd.actual-support-provenance-fix.v1',status='SOURCE_ONLY_UNEXECUTED',
        parent_head='8905c36870961e4313e4a36e21f19a9f00f2f323',original_failure=deriv['actual_provenance_failure'],
        files={n:dict(before=dict(**pin(before[n]),text=before[n]),after=dict(**pin(after[n]),text=after[n]),
                      edits=[dict(before=a,after=b,count=1)for a,b in per_edits.get(n,[])])for n in names},
        changed=changed,unchanged=unchanged,workflow_edits=workflow_edits,
        repository_inputs={n:dict(**v,text=(repo/n).read_text())for n,v in contract['repository_inputs'].items()},
        explicit_boundaries=dict(original24_body_unchanged=True,original5_full_schedules_unchanged=True,
            original_observation_helpers_unchanged=10,original11_predicates_unchanged=True,
            original283_explicit_state_Version_differences='OPEN_UNCHANGED',native16_or_long5_executed=False,
            Torch_executed=False,CI_dispatched=False,default_runtime_changed=False))
    (OUT/'complete-reference-fix-review.json').write_text(dump(result))
    (OUT/'generation-result.json').write_text(dump(dict(status='PASS_SOURCE_DERIVATION_ONLY',source_files=19,
        unchanged_files=13,changed_files=changed,original24=24,original_schedules=5,original_steps=288,
        package_contract=pin(after[PACKAGE+'/source-contract.json']),helper=pin(after[HELPER]),workflow=pin(after[WORKFLOW]))))
    shutil.copyfile(Path(__file__),OUT/'generate.py')
    print((OUT/'generation-result.json').read_text())

if __name__=='__main__':main()
