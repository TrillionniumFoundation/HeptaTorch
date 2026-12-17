"""Review the complete legacy session capacity successor without running an ELF."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path('/tmp/root-runtime-recovery-c10d-v3')
PRODUCTION = ROOT / 'repo/tools/current_runtime/legacy_session_linker_image16_v1'
FIXED = ROOT / 'runtime-build-inputs/stack-build'
OUTPUT = Path(__file__).resolve().parent
EDITS = (
    ('f0','v5',16777216,33554432), ('f0','v29',8388608,33554432),
    ('f0','v205',8388608,16777216), ('f0','v223',8388608,16777216),
    ('f0','v553',3145728,16777216), ('f0','v554',8388608,16777216),
    ('f1','v938',8388608,16777216), ('f5','v555',3145728,16777216),
    ('f5','v596',3145728,16777216),
)
PINS = {
    FIXED/'sources/linker-session/source.hepta': 'c55e06671af4a8160629691bce14852ee3664e62094c070271bf7eec156634a9',
    FIXED/'sources/linker-session/authoring.txt': 'b0adabf3db5bdda3ee46c0c74630938c0f1532e97bc532d65529c3ea0af83ac7',
    FIXED/'sources/linker-session/startup-prefix.bin': '27d9c25564fc72d9fc00998764273937f35e1076b0b4acbdc1f704e8b5d2e253',
    FIXED/'sources/linker-session/startup.json': '40b91682bb36d22b19a50ae681dc4d7b930007a00df6e5c4ca35b9eedeb5bf10',
    FIXED/'sources/linker-runtime/source.hepta': 'b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9',
    PRODUCTION/'source.py': 'b2ca3f0feba95ea4cfa221b9ea0645fbfde89caa1b8956287aa452ea0acac7eb',
    PRODUCTION/'build.py': '167c0e4ebd5b39133e90b969e0e60789cbb3f898472989527d7af4dd35bb828d',
    PRODUCTION/'profile-derivation.json': 'd6a8da8837dd45804cec5b3d60ab4d8e222654d3d148c8c6b641ec09aba26afd',
    ROOT/'legacy-session-cold-discovery-v1/runtime-without-exports.hepta': 'e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5',
    ROOT/'repo/tools/current_runtime/runtime_linker_image16_v1/build.py': '122d67f6d630d8a083ed1d70928b2d4ae0c4bc23a092b46afdf9c66c54725c8f',
    Path('/tmp/heptatorch-runtime-image16-hosted-c10d-v1/repo/tools/ci/runtime_linker_image16_cold_v1/source_review.py'):
        'e17d7b196156c097c253bca86efc69645fc1f43162da2fcafd9aede2074e3238',
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module

def inverse_python(raw, record, known):
    need(pin(raw) == dict(bytes=record['derived_bytes'], sha256=record['derived_sha256']), 'complete derived Python pin')
    text = raw.decode()
    for row in reversed(record['changes']):
        need(text.count(row['replacement']) == row['occurrences'], 'unique whole reverse Python change')
        text = text.replace(row['replacement'], row['original'])
    original = text.encode()
    need(pin(original) == known == dict(bytes=record['original_bytes'], sha256=record['original_sha256']),
         'complete original producer byte inverse')
    ast.parse(original)
    forward = text
    for row in record['changes']:
        need(forward.count(row['original']) == row['occurrences'], 'unique forward Python change')
        forward = forward.replace(row['original'], row['replacement'])
    need(forward.encode() == raw, 'complete producer forward reconstruction')
    return original

def main():
    raws = {p:p.read_bytes() for p in PINS}
    for path, raw in raws.items():
        need(pin(raw)['sha256'] == PINS[path], 'whole frozen source pin ' + str(path))
    reviewer_path = next(p for p in PINS if p.name == 'source_review.py')
    reviewer = load(reviewer_path, raws[reviewer_path], 'published_integer_capacity_guard_reader')
    old = raws[FIXED/'sources/linker-session/source.hepta']
    candidate = raws[ROOT/'legacy-session-cold-discovery-v1/runtime-without-exports.hepta']
    need(len(old) == 302964 and len(candidate) == 302972, 'complete legacy source byte population')
    before, after = reviewer.functions(old), reviewer.functions(candidate)
    need(list(before) == list(after), 'all original function names and order')
    expected = dict(before)
    for name, variable, a, b in EDITS:
        expected[name] = reviewer.once(expected[name], reviewer.instruction(variable,a), reviewer.instruction(variable,b))
    need(after == expected, 'all complete actual HIA bodies equal exactly the independent nine changes')
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ['f0','f1','f5'], 'only the three capacity functions changed')
    forward = old
    for name in changed:
        forward = reviewer.once(forward, before[name], after[name])
    need(forward == candidate, 'entire candidate from independent derivation')
    inverse_functions = dict(after)
    for name, variable, a, b in reversed(EDITS):
        inverse_functions[name] = reviewer.once(inverse_functions[name], reviewer.instruction(variable,b), reviewer.instruction(variable,a))
    inverse = candidate
    for name in changed:
        need(inverse_functions[name] == before[name], 'entire original body recovered')
        inverse = reviewer.once(inverse, after[name], inverse_functions[name])
    need(inverse == old and reviewer.FUNCTION.sub(b'', old) == reviewer.FUNCTION.sub(b'', candidate),
         'complete original source inverse including all nonfunction bytes')
    need(before['f6'] == after['f6'] and before['f26'] == after['f26'],
         'complete application headers and legacy entry/close contracts preserved')
    runtime = reviewer.functions(raws[FIXED/'sources/linker-runtime/source.hepta'])
    relative_changed = [name for name in runtime if runtime[name] != before[name]]
    need(relative_changed == ['f0','f6','f26'], 'complete original runtime/session relation')
    witnesses = []
    for name, body, minimum, maximum in [('original-session',before['f0'],16777216,8388608),
                                       ('candidate-session',after['f0'],33554432,33554432)]:
        for workspace in [16777215,16777216,33554431,33554432,33554433]:
            for request in [0,31,32,8388608,8388609,13605413,33554432,33554433]:
                actual = reviewer.capacity_prefix(body,request,workspace)
                expected_result = (4294967294 if workspace < minimum else 4294967295
                                   if request < 32 or request > maximum else 'reached_original_header_validation')
                need(actual['result'] == expected_result, 'actual legacy HIA guard boundary')
                witnesses.append(dict(profile=name,workspace_bytes=workspace,request_bytes=request,**actual))
    derivation = json.loads(raws[PRODUCTION/'profile-derivation.json'])
    basis_builder = inverse_python(raws[PRODUCTION/'build.py'], derivation['builder_inverse'],
        dict(bytes=18624,sha256='122d67f6d630d8a083ed1d70928b2d4ae0c4bc23a092b46afdf9c66c54725c8f'))
    need(basis_builder == raws[ROOT/'repo/tools/current_runtime/runtime_linker_image16_v1/build.py'],
         'entire same runtime builder used as basis')
    basis_helper = inverse_python(raws[PRODUCTION/'source.py'],derivation['helper_inverse'],
        dict(bytes=4069,sha256='399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598'))
    helper = load(PRODUCTION/'source.py',raws[PRODUCTION/'source.py'],'frozen_legacy_session_capacity_source')
    produced, admission = helper.transform(old)
    need(produced == candidate and admission == derivation['admission'], 'actual complete producer admission independently rechecked')
    layout = json.loads(raws[FIXED/'sources/linker-session/startup.json'])
    prefix = raws[FIXED/'sources/linker-session/startup-prefix.bin']
    need(layout['prefix_bytes'] == len(prefix) == 1272 and layout['prefix_sha256'] == pin(prefix)['sha256']
         and layout['step']['parameters'] == ['readbuf','mutbuf','buffer']
         and layout['step']['results'] == ['buffer','u32']
         and layout['step_call_hole'] == 686 and layout['close_call_hole'] == 1144,
         'entire fixed three-parameter owned-session startup identity and call holes')
    authoring = raws[FIXED/'sources/linker-session/authoring.txt'].decode()
    nodes = [n for n in ast.parse(authoring).body if isinstance(n,ast.FunctionDef)]
    need(len(nodes) == 44 and nodes[26].name == 'module_entry' and nodes[6].name == 'headers',
         'complete original authoring function mapping')
    module_entry = ast.get_source_segment(authoring,nodes[26])
    workspace_writes = [n for n in ast.walk(nodes[26]) if isinstance(n,ast.Call)
                        and isinstance(n.func,ast.Name) and n.func.id in ('put','write','fill_range')]
    need(len(workspace_writes) == 1 and ast.unparse(workspace_writes[0]).startswith('put(w, 96, '),
         'only additional module-entry workspace write is inside original 256-byte header')
    need('uint(s, at + 16, 8) != 3' in module_entry and 'uint(s, at + 176, 8) != 3' in module_entry,
         'original exact three-parameter admission remains in whole unchanged source')
    need(raws == {p:p.read_bytes() for p in PINS}, 'all entire reviewed fixed inputs unchanged')
    (OUTPUT/'reconstructed-runtime-builder.py').write_bytes(basis_builder)
    (OUTPUT/'reconstructed-entropy-source-helper.py').write_bytes(basis_helper)
    report = dict(schema='heptatorch.legacy-session-image16.independent-source-review.v1',
        status='PASS_COMPLETE_NINE_CONSTANT_LEGACY_SOURCE_AND_PRODUCER_INVERSES_ONLY',
        inputs={str(p):pin(raw) for p,raw in raws.items()}, original=pin(old),candidate=pin(candidate),
        functions=44,changed_functions=changed,unchanged_functions=41,
        exact_changes=[dict(function=n,variable=v,original=a,replacement=b) for n,v,a,b in EDITS],
        complete_candidate_reconstruction=True,complete_original_source_inverse=True,
        complete_nonfunction_bytes_unchanged=True,
        all_whole_functions=[dict(name=n,original=pin(body),candidate=pin(after[n]),unchanged=body==after[n])
                             for n,body in before.items()],
        original_runtime_to_session_changed_functions=relative_changed,
        complete_application_f6_unchanged=pin(before['f6']),complete_module_entry_f26_unchanged=pin(before['f26']),
        original_three_parameter_session_startup=layout,original_prefix=pin(prefix),
        module_entry_authoring=module_entry,additional_workspace_write='put(w, 96, original close target offset)',
        additional_workspace_write_within_original_header=True,
        original_shared_metadata_functions_and_bounds_unchanged=True,
        reviewed_metadata_max_exclusive=13394016,bitmap_interval=[16777216,33554432],
        native_workspace_mappings_or_actual_ABI_rejection_executed_by_review=False,
        capacity_prefix_witnesses=witnesses,capacity_prefix_witness_count=len(witnesses),
        whole_runtime_builder_inverse=derivation['builder_inverse'],whole_entropy_helper_inverse=derivation['helper_inverse'],
        native_executed_by_review=False,Torch_executed_by_review=False,
        actual_full_request_exit2_qualification_transferred=False,
        source_capacity_prefix_only=True,original35_qualified=False,full_pytorch_rewrite_complete=False,blockers_found=[])
    with (OUTPUT/'report.json').open('x') as stream:
        json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write('\n')
    print(json.dumps({k:report[k] for k in ('status','functions','changed_functions','capacity_prefix_witness_count',
                                         'native_executed_by_review','blockers_found')},sort_keys=True))

if __name__ == '__main__':
    main()
