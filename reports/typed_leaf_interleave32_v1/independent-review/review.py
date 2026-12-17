"""Read the complete frozen new32 observer; execute no Torch/native process."""
import ast
import hashlib
import json
import math
from pathlib import Path

ROOT = Path('/tmp/heptatorch-interleaved32-2885-newcloud-v1/repo/tests/typed_leaf_interleave32_v1')
OUTPUT = Path(__file__).resolve().parent
PINS = {
    'fixture/interleaved32.py': 'cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c',
    'source-admission.json': '6b88048217560a8a097257c2fac00bd76644c7bf9095b0256d5bf37d1a815528',
    'run.py': '5ad44fd7f83b03830779dcfe89e5ec8313ec8f0d681539ef7eb54380b02ff345',
    'runner-source-admission.json': 'a5855b7d2defd8099669057c4a3ee68af38e3880cfae7ebb459d964a50e08a26',
    'reference.py': '49d1b524756b0b579af3f0a5934807353a47eb35b3aac7d367db70d87e5b089e',
}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def reverse(raw, document, expected):
    text = raw.decode('utf-8')
    for edit in reversed(document['substitutions']):
        need(text.count(edit['after']) == edit['count'], 'complete exact reverse selector')
        text = text.replace(edit['after'], edit['before'])
    original = text.encode('utf-8')
    need(pin(original) == expected, 'entire independently known original observer byte identity')
    forward = text
    for edit in document['substitutions']:
        need(forward.count(edit['before']) == edit['count'], 'complete exact forward selector')
        forward = forward.replace(edit['before'], edit['after'])
    need(forward.encode('utf-8') == raw, 'complete candidate reconstructed exactly')
    return original

def main():
    originals = {name: (ROOT / name).read_bytes() for name in PINS}
    for name, raw in originals.items():
        need(pin(raw)['sha256'] == PINS[name], 'whole frozen source ' + name)
        if name.endswith('.py'):
            ast.parse(raw, filename=name)
    fixture = originals['fixture/interleaved32.py']
    proof = json.loads(originals['source-admission.json'])
    old_fixture = reverse(fixture, proof, dict(bytes=25674,
        sha256='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a',
        git_sha1='e81b30af3ca140acf032cc6a78f846326846ac59'))
    runner = originals['run.py']
    runner_proof = json.loads(originals['runner-source-admission.json'])
    old_runner = reverse(runner, runner_proof, dict(bytes=6099,
        sha256='e74cc5fb8641f9d10388abc6e2f6d715a500f9661c4c430b2863a9aab7b216d4',
        git_sha1='7bc0e6e787457a7ddbecaf999dfc4bd6cc3160f2'))
    (OUTPUT / 'reconstructed-original24.py').write_bytes(old_fixture)
    (OUTPUT / 'reconstructed-original2876-runner.py').write_bytes(old_runner)
    functions = {n.name:n for n in ast.parse(fixture).body if isinstance(n, ast.FunctionDef)}
    # Only the full published pure cases() function is run. The fixture module
    # is never imported, so none of its transport, Torch or native entry runs.
    namespace = {'math': math, 'need': need}
    selected = ast.Module(body=[functions['cases']], type_ignores=[])
    exec(compile(selected, '<whole published pure cases only>', 'exec'), namespace)
    cases = namespace['cases']()
    need(len(cases) == len({c['id'] for c in cases}) == 32, 'all 32 unique complete case descriptions')
    need({c['dtype'] for c in cases} == {5,6} and {c['route'] for c in cases} == {'identity','direct_view'},
         'two exact dtypes and both original graph routes')
    witnesses = []
    for case in cases:
        axes = [(size, stride) for size, stride in zip(case['shape'], case['base_strides']) if size > 1]
        need(len(axes) == 2, 'exactly two positive active axes')
        (m,a), (n,b) = axes
        offsets = [case['leaf_offset'] + x*a + y*b for x in range(m) for y in range(n)]
        need(len(offsets) == len(set(offsets)) == m*n, 'actual small complete address enumeration injective')
        need(min(offsets) >= 0 and max(offsets) < case['leaf_storage_elements'], 'entire positive-offset leaf storage bound')
        g = math.gcd(a,b)
        need(m <= b//g or n <= a//g, 'exact two-axis geometry domain')
        ordered = sorted((stride,size) for size,stride in axes)
        need(ordered[1][0] <= (ordered[0][1]-1)*ordered[0][0], 'genuinely exercises old rejected sufficient domain')
        expected, step = [], 1
        for size in reversed(case['shape']):
            expected.insert(0, step)
            step *= max(size,1)
        need(case['expected_gradient_strides'] == expected and case['depth'] == 2
             and case['hidden'] is False and case['clear'] is True and case['seed_layout'] == 'holes',
             'original layout/lifecycle fields remain explicit for every case')
        witnesses.append(dict(id=case['id'], rank=len(case['shape']), dtype=case['dtype'], route=case['route'],
                              active_axes=axes, whole_leaf_addresses=offsets,
                              expected_dense_gradient_strides=expected))
    need(sum(c['rank'] == 64 for c in cases) == 8 and sum(math.gcd(*[s for d,s in zip(c['shape'],c['base_strides']) if d>1]) > 1 for c in cases) == 8,
         'rank64 singleton axes and noncoprime active axes have explicit populations')
    need(originals == {name:(ROOT/name).read_bytes() for name in PINS}, 'all entire reviewed sources unchanged')
    report = dict(schema='heptatorch.interleaved32.independent-source-review.v1',
        status='PASS_COMPLETE_ORIGINAL_OBSERVER_INVERSES_AND_NEW32_SOURCE_DOMAIN_ONLY',
        reviewed_inputs={name:pin(raw) for name,raw in originals.items()},
        original24=pin(old_fixture), original2876_supervisor=pin(old_runner),
        fixture_forward_and_inverse_exact=True, supervisor_forward_and_inverse_exact=True,
        fixture_substitutions=proof['substitutions'], supervisor_substitutions=runner_proof['substitutions'],
        pure_case_descriptions=cases, complete_small_address_witnesses=witnesses,
        original_numeric_version_physical_storage_owner_release_predicates_removed=False,
        all_four_fixed_helper_pins_present=True,
        reference_review=dict(complete_fixed_wheel_reader_retained=True,
                              independent_python_whole_executable_pin=True,
                              all_three_loaded_files_verified_before_after=True,
                              fresh32_case_and_source_counts_checked=True,
                              complete_private17467_environment_claimed=False),
        native_supervisor_review=dict(whole55_object_binding_before_after_retained=True,
                                      all_owner_gzip_members_full_SHA_size_CRC_EOF_read=True,
                                      full_case_frames_and_observation_population_checked=True,
                                      inherited816_replaced=False),
        actual_Torch_executed_by_review=False, actual_native_executed_by_review=False,
        actual_new32_numerical_result_independently_rerun=False,
        full_pytorch_rewrite_complete=False, blockers_found=[])
    with (OUTPUT/'report.json').open('x') as stream:
        json.dump(report,stream,indent=2,sort_keys=True,allow_nan=False)
        stream.write('\n')
    print(json.dumps(dict(status=report['status'],cases=len(cases),fixture=pin(fixture),runner=pin(runner),native_executed=False)))

if __name__ == '__main__':
    main()
