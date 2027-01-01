#!/usr/bin/env python3
"""Reuse the complete machine reader with the already checked two-tool binding."""
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import time
import types

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent

def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()}

def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(body) == len(body)
    assert path.read_bytes() == body

def read(path, digest):
    body = path.read_bytes()
    assert pin(body)['sha256'] == digest
    return body

def alter(before, changes):
    after = before
    edits = []
    for left, right in changes:
        count = after.count(left)
        assert count > 0 and right not in after, left
        after = after.replace(left, right)
        edits.append({'before': left, 'after': right, 'count': count})
    inverse = after
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['count']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == before
    return after, edits

def main():
    started = time.monotonic()
    cpu = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    signal.alarm(90)
    os.nice(19)
    original_root = BASE / 'owner/machine49ca21e7-local-v1'
    original = read(original_root / 'ORIGINAL_MACHINE64_CONTROLLER.py', 'd04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8')
    formal = read(BASE / 'source/compact-constant-emitter-v1/actions-v1/frozen/MACHINE64.py', '6bad607f836f015e376b20d826340a4e60f73bf05c997d0df6da9459e2a73479')
    old_text = original.decode()
    formal_text = formal.decode()
    start_marker = '    original_builder = groups["source82"]["tools/current_runtime/build.py"]\n'
    end_marker = '    relation, relation_raw = metadata('
    old_start = old_text.index(start_marker)
    old_end = old_text.index(end_marker, old_start)
    new_start = formal_text.index(start_marker)
    new_end = formal_text.index(end_marker, new_start)
    old_block = old_text[old_start:old_end]
    new_block = formal_text[new_start:new_end]
    assert old_start == 23622 and len(old_block.encode()) == 1645
    assert pin(old_block.encode())['sha256'] == '28ef8ae197f1539ec4fa437513a14d0ac4808c16328b232130621f09c427f399'
    bound_text, block_edits = alter(old_text, [(old_block, new_block)])
    bound = bound_text.encode()
    old_ast, new_ast = ast.parse(old_text), ast.parse(bound_text)
    old_functions = {n.name: ast.get_source_segment(old_text, n) for n in old_ast.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    new_functions = {n.name: ast.get_source_segment(bound_text, n) for n in new_ast.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    assert old_functions == new_functions
    original_run = read(original_root / 'RUN_MACHINE64_LOCAL.py', '588ce67195350f093a21bdb07cd6a357e3018226ca70519d0008757d9b2d6102')
    run_text = original_run.decode()
    specification_line = next(line for line in run_text.splitlines() if line.startswith('BLOCK_SPEC='))
    specifications = json.loads(specification_line.split('=', 1)[1])
    new_specifications = []
    for item in specifications:
        body = old_text[item['offset']:item['offset'] + item['bytes']]
        assert pin(body.encode())['sha256'] == item['sha256']
        candidate = new_block if item['name'] == 'entire_builder_linker_identity_relation' else body
        assert bound_text.count(candidate) == 1
        new_specifications.append({'name': item['name'], 'offset': bound_text.index(candidate), 'bytes': len(candidate.encode()), 'sha256': pin(candidate.encode())['sha256']})
    assert sum(a['sha256'] != b['sha256'] for a, b in zip(specifications, new_specifications)) == 1
    old_pin_literal = '{"bytes":42183,"sha256":"d04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8"}'
    new_pin_literal = json.dumps({k: pin(bound)[k] for k in ('bytes', 'sha256')}, separators=(',', ':'))
    run_bound, run_edits = alter(run_text, [
        (old_pin_literal, new_pin_literal),
        (specification_line, 'BLOCK_SPEC=' + json.dumps(new_specifications, separators=(',', ':'))),
        ('str(ARTIFACT/"native/result/cold/toolchain"/name)', 'str(Path(' + json.dumps(str(BASE / 'integration38b5-mov32-v1/toolchain')) + ')/name)'),
    ])
    ast.parse(run_bound)
    basis = ROOT / 'basis'
    write(basis / 'ORIGINAL_MACHINE64_CONTROLLER.py', bound)
    write(basis / 'RUN_MACHINE64_LOCAL.py', run_bound.encode())
    for name, digest in [
        ('ENTRY.py', '2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc'),
        ('ORIGINAL_SUPERVISED65.py', '127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'),
        ('CHECK_COMPLETE_ORIGINAL_HEADER.py', '039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')]:
        write(basis / name, read(original_root / name, digest))
    preparer = read(BASE / 'machine38b5a8b2-v1/DERIVE_MACHINE_BINDINGS.py', '037ddfebed55e20ab9365a88b7265ae74c2180beb6d131ed2c18a0b7c1181517')
    ptext = preparer.decode()
    derived, prepare_edits = alter(ptext, [
        ("OLD = ROOT / 'owner/machine49ca21e7-local-v1'", "OLD = Path(__file__).resolve().parent / 'basis'"),
        ("PACKAGE = ROOT / 'owner/adam-held-view-root-v2/source-v1/package'", "PACKAGE = ROOT / 'integration38b5-mov32-v1/package'"),
        ("NATIVE = ROOT / 'owner/adam-held-view-root-v2/native38b5a8b2-adam-held-view-root-local-v1'", "NATIVE = ROOT / 'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'"),
        ("(15766, '588ce67195350f093a21bdb07cd6a357e3018226ca70519d0008757d9b2d6102')", repr((len(run_bound.encode()), pin(run_bound.encode())['sha256']))),
        ("(42183, 'd04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8')", repr((len(bound), pin(bound)['sha256']))),
        ('e36b3a17e0f6aab92e1bf447cb21d31fc664f621c8777a9d40e6b276397160e0', '9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3'),
        ("(220288, 'dbe7a17bc31f5b5798a7537a969a423d8e9ea03c4715ed698bb23faf21b75362')", "(214467, '471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5')"),
        ("(107828, '289c2874033179cb0bcb877e6d9ad11660eb2aff3046b4f059faa301450f9d67')", "(106816, '4ebf72ca78469505060a342732b0ede4cb1a731a762955e79f9d13a36df8ed7d')"),
        ("(16773120, '0dae98c153087bda584ef2f70eced60164615309982a9d3d1103751d11f588eb')", "(16441344, '0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d')"),
        ('heptatorch.current38b5a8b2-adam-held-view-root.new-local-original65-diagnostic.v1', 'heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1'),
        ('new38image', 'new38compactimage'),
        ("'original_five_computational_blocks_all_helpers_and_header_checker_unchanged': True", "'original_four_computational_blocks_all_helpers_and_header_checker_unchanged': True, 'tool_binding_block_from_completed_MOV32_formal_CI': True"),
    ])
    ast.parse(derived)
    path = ROOT / 'PREPARE_MACHINE64.py'
    write(path, derived.encode())
    relation = {'schema': 'heptatorch.adam38b5-mov32-machine64.complete-control-inverses.v1', 'status': 'PASS_COMPLETE_SOURCE_INVERSIONS', 'formal_machine_original': pin(formal), 'machine_before': pin(original), 'machine_after': pin(bound), 'machine_before_utf8': old_text, 'machine_after_utf8': bound_text, 'machine_block_edits': block_edits, 'local_before_utf8': run_text, 'local_after_utf8': run_bound, 'local_edits': run_edits, 'preparer_before_utf8': ptext, 'preparer_after_utf8': derived, 'preparer_edits': prepare_edits, 'all_helpers_exactly_equal': True, 'four_machine_computation_blocks_and_header_exactly_unchanged': True, 'entire_two_tool_binding_block_copied_from_completed_formal_CI': True, 'all_original_resource_limits_unchanged': True, 'native_executed': False}
    write(ROOT / 'COMPLETE_BINDING_INVERSES.json', (json.dumps(relation, sort_keys=True, indent=2) + '\n').encode())
    module = types.ModuleType('_new_compact_machine_preparer')
    module.__file__ = str(path)
    exec(compile(derived, str(path), 'exec'), module.__dict__)
    module.main()
    print(json.dumps({'status': relation['status'], 'CPU_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - started, 'machine_controller': pin(bound), 'preparer': pin(derived.encode())}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
