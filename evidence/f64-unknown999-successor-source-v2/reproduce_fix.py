#!/usr/bin/env python3
"""Repair only two unqualified archive selectors in the frozen F64 successor."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

OLD_ROOT = Path('/tmp/heptatorch_runtime_f64_unknown_suffix_v2')
ROOT = Path(__file__).resolve().parent
OLD = 'tools/ci/f64_view2077_successor_v1/'
NEW = 'tools/ci/f64_view2077_unknown_suffix_v2/'
WORKFLOW = '.github/workflows/f64-view2077-original1124-unknown-v2.yml'


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode('utf-8')
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def write(path, value):
    raw = value.encode('utf-8') if isinstance(value, str) else value
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    assert path.read_bytes() == raw
    return pin(raw)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def one(before, old, new):
    assert before.count(old) == 1
    after = before.replace(old, new)
    assert after.count(new) == 1 and after.replace(new, old) == before
    return after, dict(before=old, after=new, count=1)


def execute(name, argv):
    started = time.time_ns()
    result = subprocess.run(argv, capture_output=True, check=False)
    ended = time.time_ns()
    write(ROOT / (name + '.stdout'), result.stdout)
    write(ROOT / (name + '.stderr'), result.stderr)
    record = dict(argv=argv, started_ns=started, ended_ns=ended,
                  returncode=result.returncode, stdout=pin(result.stdout), stderr=pin(result.stderr),
                  product_executed=False, Torch_executed=False, ref_or_dispatch=False)
    write(ROOT / (name + '.execution.json'), json_text(record))
    print(json.dumps(dict(stage=name, **record)), flush=True)
    if result.returncode:
        raise RuntimeError(name + ': ' + result.stderr.decode('utf-8'))
    return record


def main():
    assert sys.version_info[:2] == (3, 12) and __debug__
    old_generator = (OLD_ROOT / 'generate.py').read_text()
    old_assembler = (OLD_ROOT / 'review-tools/assemble.py').read_text()
    old_checker = (OLD_ROOT / 'review-tools/check.py').read_text()
    old_inputs_raw = (OLD_ROOT / 'generated/complete-inputs.json').read_bytes()
    old_inputs = json.loads(old_inputs_raw)
    assert pin(old_generator)['sha256'] == '5609fd411cb62c4d3739cda205a2b12d94283eb1c3febc47f975ed2da7fc824f'
    assert pin(old_assembler)['sha256'] == '3a70ee7681d77686f7863ab36348851569c7a74c0fa0c162aa3d72571f5a00b9'
    assert pin(old_checker)['sha256'] == '3a9ba6cffa514ba81702b5b136af0674eb027a70edff494d02e60220498ecae1'
    old_workflow = old_inputs['publication_files'][WORKFLOW]
    assert pin(old_workflow)['sha256'] == '45fbd97cdfb0c5e432b7d9ba687539bd7f1aff49f0389172316f594cb3fc0652'
    generator_anchor = '    edit(OLD,NEW,workflow.count(OLD))\n'
    generator_insert = generator_anchor + '    edit("workspace/"+OLD.rstrip("/")+" ","workspace/"+NEW.rstrip("/")+" ",2)\n'
    generator, generator_edit = one(old_generator, generator_anchor, generator_insert)
    checker_anchor = "    require(len(steps)==18, 'complete finite18 workflow steps')\n"
    checker_insert = checker_anchor + '''    # The parent contains slashless --include directory arguments; namespace
    # replacement for source filenames does not rewrite these exact selectors.
    old_workflow=inputs['final_workflow_inverse']['before']
    old_starts=[m.start() for m in re.finditer(r'^      - name: ',old_workflow,re.M)]
    old_steps=[old_workflow[x:(old_starts[i+1] if i+1<len(old_starts) else len(old_workflow))]
               for i,x in enumerate(old_starts)]
    old_archives=[step for step in old_steps if 'python3.12 -I -S -B tools/archive_evidence.py ' in step]
    new_archives=[step for step in steps if 'python3.12 -I -S -B tools/archive_evidence.py ' in step]
    require(len(old_archives)==len(new_archives)==2, 'both complete archive invocations retained')
    archive_selection_checks=[]
    old_prefix='workspace/'+repair['old_prefix'].rstrip('/')
    new_prefix='workspace/'+repair['new_prefix'].rstrip('/')
    for archive_index,(before_step,after_step) in enumerate(zip(old_archives,new_archives)):
        before_selections=re.findall(r'--include\\s+(\\S+)',before_step)
        after_selections=re.findall(r'--include\\s+(\\S+)',after_step)
        wanted=[x.replace(old_prefix,new_prefix).replace('f64-view2077-original1124',
                'f64-view2077-original1124-unknown-v2') for x in before_selections]
        require(after_selections==wanted and len(after_selections)==len(set(after_selections))
                and after_selections.count(new_prefix)==1
                and not any(old_prefix in x for x in after_selections),
                'complete ordered archive selectors bind the independent successor')
        require(re.findall(r'--root\\s+("[^"]+"|\\S+)',before_step)
                ==re.findall(r'--root\\s+("[^"]+"|\\S+)',after_step),
                'all original archive root labels and values retained in order')
        archive_selection_checks.append(dict(index=archive_index,ordered_includes=after_selections,
            successor_source_selected_once=True,old_source_prefix_absent=True))
'''
    checker, checker_edit = one(old_checker, checker_anchor, checker_insert)
    old_result = "        workflow_steps=18,exact_trigger_paths=87,bash_syntax_steps=shell_checks,inline_python_ast=inline_ast,\n"
    new_result = old_result + "        archive_selection_checks=archive_selection_checks,\n"
    checker, checker_report_edit = one(checker, old_result, new_result)
    for name, text in [('originals/generate.py', old_generator), ('originals/assemble.py', old_assembler),
                       ('originals/check.py', old_checker), ('originals/workflow.yml', old_workflow),
                       ('generate.py', generator), ('review-tools/assemble.py', old_assembler),
                       ('review-tools/check.py', checker)]:
        write(ROOT / name, text)
    execute('generation', [sys.executable, '-I', '-S', '-B', str(ROOT/'generate.py'),
        '--parent-review', str(OLD_ROOT/'inputs/parent-review.json'), '--output', str(ROOT/'generated')])
    new_inputs_raw=(ROOT/'generated/complete-inputs.json').read_bytes()
    new_inputs=json.loads(new_inputs_raw)
    new_files=new_inputs['publication_files']
    assert set(new_files)==set(old_inputs['publication_files']) and len(new_files)==15
    changed=[k for k in new_files if new_files[k]!=old_inputs['publication_files'][k]]
    assert changed==[WORKFLOW], changed
    new_workflow=new_files[WORKFLOW]
    before_selector='--include workspace/'+OLD.rstrip('/')+' '
    after_selector='--include workspace/'+NEW.rstrip('/')+' '
    assert old_workflow.count(before_selector)==2 and new_workflow.count(after_selector)==2
    assert old_workflow.replace(before_selector,after_selector)==new_workflow
    assert new_workflow.replace(after_selector,before_selector)==old_workflow
    assert old_inputs['bootstrap']==new_inputs['bootstrap']
    assert old_inputs['original_sources']==new_inputs['original_sources']
    assert old_inputs['module_inverse']==new_inputs['module_inverse']
    write(ROOT/'workflow-whole-inverse.json',json_text(dict(
        schema='heptatorch.f64-view2077.archive-selector-only-whole-inverse.v1',
        before=old_workflow,after=new_workflow,before_identity=pin(old_workflow),after_identity=pin(new_workflow),
        edits=[dict(before=before_selector,after=after_selector,count=2)],
        unchanged_other14={k:pin(v) for k,v in new_files.items() if k!=WORKFLOW},
        prior_master='324071a58c47b46dcb9ee4209ea0c0778afdb41c',
        prior_review='1abe2d62ae696b520004c2371f177738702ec264',
        issue='Prepublication source-selection defect; no successor CI was launched.')))
    write(ROOT/'generator-whole-inverse.json',json_text(dict(before=old_generator,after=generator,
        before_identity=pin(old_generator),after_identity=pin(generator),edits=[generator_edit])))
    write(ROOT/'checker-whole-inverse.json',json_text(dict(before=old_checker,after=checker,
        before_identity=pin(old_checker),after_identity=pin(checker),edits=[checker_edit,checker_report_edit])))
    execute('assemble',[sys.executable,'-I','-S','-B',str(ROOT/'review-tools/assemble.py'),
        '--carrier',str(OLD_ROOT/'inputs/source-carrier.json'),
        '--original-binary-archive',str(OLD_ROOT/'inputs/combined2044-complete.tar.xz'),
        '--successor-inputs',str(ROOT/'generated/complete-inputs.json'), '--output',str(ROOT/'repository')])
    prefix='tools/ci/f64_view2077_unknown_suffix_v2/'
    execute('prepare',[sys.executable,'-I','-S','-B',str(ROOT/'repository'/prefix/'prepare.py'),
        '--repository',str(ROOT/'repository'),'--stage',str(ROOT/'stage'),
        '--expected-plan-sha256',pin(new_files[prefix+'stage-files.json'])['sha256'],
        '--expected-contract-sha256',pin(new_files[prefix+'source-contract2077.json'])['sha256'],
        '--output',str(ROOT/'prepare-report.json')])
    args=['--inputs',str(ROOT/'generated/complete-inputs.json'),'--repository',str(ROOT/'repository'),
          '--stage',str(ROOT/'stage')]
    execute('original-check',[sys.executable,'-I','-S','-B',str(ROOT/'originals/check.py'),*args,
        '--output',str(ROOT/'original-static-result.json')])
    execute('check',[sys.executable,'-I','-S','-B',str(ROOT/'review-tools/check.py'),*args,
        '--output',str(ROOT/'complete-static-result.json')])
    current=json.loads((ROOT/'complete-static-result.json').read_bytes())
    original=json.loads((ROOT/'original-static-result.json').read_bytes())
    extra=current.pop('archive_selection_checks')
    assert current==original and len(extra)==2
    write(ROOT/'repair-result.json',json_text(dict(status='PASS_ONLY_TWO_ARCHIVE_SELECTORS_REPAIRED',
        old_workflow=pin(old_workflow),new_workflow=pin(new_workflow),changed_production_files=changed,
        unchanged_production_files=14,original_inputs=72,bootstrap=86,restored=87,staged=77,
        original_checker_executed_without_modification=True,complete_original_result_preserved=True,
        new_strict_archive_checks=extra,new_product_execution=False,refs_or_dispatch=False)))
    print(json.dumps(dict(status='PASS_COMPLETE_F64_ARCHIVE_SELECTOR_REPAIR',
        result=pin((ROOT/'repair-result.json').read_bytes()),workflow=pin(new_workflow))),flush=True)


if __name__ == '__main__':
    main()
