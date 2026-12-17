#!/usr/bin/env python3
"""Independently review exact sources and already captured result fields only."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json

HERE = Path(__file__).resolve().parent
OLD = Path('/tmp/heptatorch-typed-leaf-layout2849-c10d-v1')
NEW = Path('/tmp/heptatorch-typed-leaf-version2873-c10d-v1')
FIXTURE_SHA = '8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a'
REFERENCE_SHA = 'a8b5ed48beb06f2ef0ca383510f7d9b80b095580be6f9c1aef661f80f145ab08'
HELPERS = {
    'protocol.py': '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
    'owner_client.py': 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b',
    'owner_memory.py': '59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547',
    'reference_identity.py': 'cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4',
}


def need(value, rule):
    if not value:
        raise AssertionError(rule)


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parent = OLD / 'source-check-v4/aggregate.hepta'
    composer_path = NEW / 'repo/tools/current_runtime/typed_leaf_version2873_v1/compose.py'
    kernel_path = composer_path.with_name('kernels.hepta')
    candidate = NEW / 'cold-v1/aggregate.hepta'
    old_runner = OLD / 'repo/tests/typed_leaf_layout2849_v1/run.py'
    new_runner = NEW / 'repo/tests/typed_leaf_version2873_v1/run.py'
    fixture = OLD / 'fixture-v1/leaf-layout24.py'
    reference_path = OLD / 'reference-restored-v1/reference-v1/actual/report.json'
    native = NEW / 'native24-v1'
    report_path = native / 'actual/report.json'
    qualification_path = native / 'qualification.json'
    terminal_path = native / 'process/terminal.json'
    files = [parent, composer_path, kernel_path, composer_path.with_name('basis-source-checker.py'),
             candidate, old_runner, new_runner, fixture, reference_path, report_path,
             qualification_path, terminal_path, native / 'process/stdout', native / 'process/stderr',
             native / 'build-binding-before.json', native / 'build-binding-after.json',
             native / 'inputs-before.json', native / 'inputs-after.json',
             *[fixture.parent / 'source' / name for name in HELPERS],
             *sorted((native / 'actual').glob('case-*/result.json'))]
    before = [pin(path) for path in files]
    composer = load(composer_path, 'independent_actual2876_source_review')
    raw, admission = composer.compose(parent)
    need(raw == candidate.read_bytes(), 'complete independently recomposed actual2876 source')
    need(admission['functions'] == 2876 and len(admission['changed_functions']) == 2 and
         len(admission['added_functions']) == 3, 'exact two changed and three added functions')

    old_text, new_text = old_runner.read_text(), new_runner.read_text()
    need(hashlib.sha256(old_text.encode()).hexdigest() ==
         '6fb37aaa92c157cb3181a6063b2eae276f3df00af9445ba4b5646691fcb833f2',
         'entire frozen already executed v1 supervisor')
    parsed = ast.parse(new_text)
    assignments = [x for x in ast.walk(parsed) if isinstance(x, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'fixed_helpers' for t in x.targets)]
    need(len(assignments) == 1 and ast.literal_eval(assignments[0].value) == HELPERS,
         'all four complete literal original helper pins')
    begin = new_text.index('    fixed_helpers=')
    end = new_text.index('    inputs=', begin)
    helper_block = new_text[begin:end]
    need('for name,digest in fixed_helpers.items():' in helper_block and
         'need(pin(fixture.parent/"source"/name)["sha256"]==digest,' in helper_block,
         'each literal helper identity enforced before child launch')
    inverse = new_text[:begin] + new_text[end:]
    renames = [
        ('5fb45af4e58eae7fd4ac89b1d07f3a3b24ebaea751f186b043ea2cecf266f699',
         '4970175f35d5cacbbcf5a63ad07a6ffa173d3b21633c981fa8c645a6139282ac'),
        ('c9060a045aa244aca9dbb40b354149607b6fb6c9193e94d2089db960f463de93',
         'a54c99afefb26486d202ee7b31e41ea5cd9ccc2214cca29b3ae0a364106c4421'),
        ('leaf_version2876_complete_build_binding', 'leaf_layout2873_complete_build_binding'),
        ('leaf_version2876_complete_capture_producer', 'leaf_layout2873_complete_capture_producer'),
        ('PASS_ACTUAL2876_LAYOUT24_COMPLETE_NATIVE_PREDICATES',
         'PASS_ACTUAL2873_LAYOUT24_COMPLETE_NATIVE_PREDICATES'),
    ]
    for new, old in renames:
        need(inverse.count(new) == 1, 'unique complete new supervisor substitution')
        inverse = inverse.replace(new, old, 1)
    need(inverse == old_text, 'complete v2 supervisor reverse image equals frozen v1')

    need(pin(fixture)['sha256'] == FIXTURE_SHA and pin(reference_path)['sha256'] == REFERENCE_SHA,
         'same entire original fixture and already captured fresh reference')
    for name, digest in HELPERS.items():
        need(pin(fixture.parent / 'source' / name)['sha256'] == digest, 'actual exact original support')
    fixture_module = load(fixture, 'independent_fixture_readonly_case_generator')
    reference = json.loads(reference_path.read_bytes())
    need(reference['cases'] == 24 and reference['backward_calls'] == 72 and
         reference['actual_Torch_executed'] is True and reference['complete_fixed_private_environment_verified'] is False,
         'complete bounded original reference population and true qualification scope')
    need(reference['torch_git'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and
         reference['loaded_members_before'] == reference['loaded_members_after'],
         'fixed reference Torch commit and original loaded-member equality')
    need([row['case'] for row in reference['rows']] == fixture_module.cases(),
         'all exact 24 original case definitions and routes')
    report = json.loads(report_path.read_bytes())
    qualification = json.loads(qualification_path.read_bytes())
    terminal = json.loads(terminal_path.read_bytes())
    need(report['status'] == 'PASS_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE' and
         report['cases'] == report['planned_cases'] == 24 and report['failures'] == [],
         'complete actual native success record with no discarded case')
    need(terminal['exit_code'] == 0 and terminal['stdout_EOF'] is True and
         terminal['stderr_EOF'] is True and terminal['timed_out'] is False,
         'existing actual child complete successful terminal')
    for name in ['stdout', 'stderr']:
        item = pin(native / 'process' / name)
        need({k: item[k] for k in ['bytes', 'sha256']} == terminal[name],
             'all existing complete child stream bytes')
    need(terminal['stderr']['bytes'] == 0 and qualification['complete_child_terminal'] == terminal,
         'no original child stderr and full terminal inclusion')
    need(report['reference'] == {k: pin(reference_path)[k] for k in ['bytes', 'sha256']},
         'whole native-reference input identity')
    need(json.loads((native / 'build-binding-before.json').read_bytes()) ==
         json.loads((native / 'build-binding-after.json').read_bytes()),
         'complete already captured before and after build-binding records equal')
    need(json.loads((native / 'inputs-before.json').read_bytes()) ==
         json.loads((native / 'inputs-after.json').read_bytes()),
         'complete already captured input identity records equal')
    rows = []
    frames = 0
    for index, expected in enumerate(reference['rows']):
        result_path = native / ('actual/case-%04d/result.json' % index)
        result = json.loads(result_path.read_bytes())
        need(result['case'] == expected['case'] and result['actual_native_executed'] is True and
             result['all_public_and_autograd_objects_released'] is True,
             'complete captured case identity and lifecycle result')
        need([x['index'] for x in expected['steps']] == [0, 1, 2] and
             [x['index'] for x in result['observations']] == [0, 1, 2],
             'all three original backward observations per case')
        for want, actual in zip(expected['steps'], result['observations']):
            wanted = [want['leaf']] + want['clones']
            need(len(actual['gradients']) == len(wanted) == 3, 'leaf and both retained clone gradients')
            for a, w in zip(actual['gradients'], wanted):
                need({k: a[k] for k in ['hex', 'version']} == w,
                     'every full captured gradient logical word and original Version')
            need({k: actual['gradients'][0][k] for k in
                  ['shape', 'strides', 'physical_offset', 'full_storage_hex']} == want['leaf_layout'],
                 'every captured full physical leaf gradient layout and Storage')
            need(actual['held'] == want['held'], 'all original held gradient objects')
        frames += result['frames']
        rows.append(dict(case=expected['case'], result=pin(result_path),
                         observed_leaf_versions=[x['gradients'][0]['version'] for x in result['observations']],
                         frames=result['frames'], complete_result_fields_compared=True))
    need(frames == report['frames'] == qualification['frames'] == 1008,
         'all captured sessions account for exact frame population')
    need(report['owner_snapshots'] == qualification['owner_observations'] == 3816 and
         report['complete_owner_files'] == qualification['unique_owner_files'] == 933,
         'exact original complete Owner observation populations')
    need(before == [pin(path) for path in files], 'every complete reviewed file unchanged')
    final = dict(
        schema='heptatorch.typed-leaf-version2876.independent-review.v1',
        status='PASS_COMPLETE_SOURCE_INVERSES_AND_CAPTURED24_RESULT_FIELDS_REVIEW_ONLY',
        inputs_before=before, inputs_after=[pin(path) for path in files],
        complete_actual2873_source_inverse=admission,
        complete_frozen_v1_supervisor_inverse=True,
        four_fixed_original_support_pins_now_enforced=True,
        original_fixture_and_fresh_reference_unchanged=True,
        cases=24, backward_observations=72, frames=frames, results=rows,
        actual_child_terminal=terminal,
        fixed_Torch_source_review=json.loads((HERE / 'fixed-torch-version-sources.json').read_bytes()),
        version_reasoning={
            'identity_holes_in_this_population': 'Fixed seed has holes; the incoming gradient cannot satisfy the contiguous layout contract for a non-dense leaf. Fresh contiguous clone retains initial Version0.',
            'direct_view_holes': 'Pinned as_strided_backward returns the input geometry. Its positive-hole input strides are non-contiguous, so first AccumulateGrad must copy through clone(Contiguous), initial Version0.',
            'dense_and_empty_cases': 'The pinned clone_obey_contract dense branch uses new_empty_strided.copy_. The ADInplaceOrView copy_ increments Version. Existing concrete cases preserve Version1.',
            'later_accumulation': 'Original in-place addition and its Version bump remain unchanged; clearing .grad returns the next backward to fresh construction.',
            'scope': 'AccumulateGrad also has a steal-and-detach branch. These concrete route/seed/lifetime conclusions do not establish a universal initial Version for arbitrary user seeds, refcounts, hooks or preinitialized gradients.'},
        new_native_executed=False, new_Torch_executed=False,
        this_review_reexecuted_complete_Owner_replay=False,
        existing_Owner_readback_observation=qualification,
        complete_fixed_private_environment_verified=False,
        inherited_populations_replaced=False, full_pytorch_rewrite_complete=False)
    out = HERE / 'version2876-review-v1'
    out.mkdir(exist_ok=False)
    path = out / 'report.json'
    path.write_text(json.dumps(final, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=final['status'], report=pin(path), cases=24,
                         observations=72, frames=frames), sort_keys=True))


if __name__ == '__main__':
    main()
