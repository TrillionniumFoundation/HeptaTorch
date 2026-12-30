"""Compose the exact copy-protocol correction with the current graph client."""
import ast
import difflib
import hashlib
import json
import os
from pathlib import Path

COPY = Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate/client14/heptatorch')
MATCHING = Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/matching_candidate_v2/heptatorch')
OUTPUT = Path('/tmp/heptatorch-copy-matching-client-v1')
OLD = b'60018, 1, 1, handle, target.value, native_format'
NEW = b'60018, 2 if metadata.requires_grad else 1, 1, handle, target.value, native_format'
PINS = {
    'base': (196346, '48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8'),
    'copy': (196379, 'e49f6688c309bbf04f00f9aed479141c9f11a5e643b26e6479941f3bb5c75a7a'),
    'matching': (199341, '71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d'),
}

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def exact(raw, expected):
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected

def record(path):
    assert path.is_file() and not path.is_symlink()
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    assert all(getattr(before, key) == getattr(after, key) for key in fields)
    return raw, {'path': str(path), **pin(raw), 'version': {key: getattr(after, key) for key in fields}}

def method(raw, cls_name, method_name):
    tree = ast.parse(raw)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls_name]
    assert len(classes) == 1
    methods = [n for n in classes[0].body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == method_name]
    assert len(methods) == 1
    return ast.dump(methods[0], include_attributes=False)

def write(name, raw):
    path = OUTPUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == raw
    return {'path': str(path), **pin(raw)}

def main():
    assert not OUTPUT.exists(), 'fresh composition destination'
    names = sorted(p.name for p in COPY.glob('*.py'))
    assert len(names) == 14 and names == sorted(p.name for p in MATCHING.glob('*.py'))
    source, matching, inputs = {}, {}, []
    for name in names:
        source[name], row = record(COPY / name)
        inputs.append(row)
        matching[name], row = record(MATCHING / name)
        inputs.append(row)
    assert [name for name in names if source[name] != matching[name]] == ['_tensor.py']
    c, m = source['_tensor.py'], matching['_tensor.py']
    exact(c, PINS['copy'])
    exact(m, PINS['matching'])
    assert c.count(NEW) == 1 and c.count(OLD) == 0
    base = c.replace(NEW, OLD, 1)
    exact(base, PINS['base'])
    assert m.count(OLD) == 1 and m.count(NEW) == 0
    merged = m.replace(OLD, NEW, 1)
    assert merged.count(NEW) == 1 and merged.replace(NEW, OLD, 1) == m
    assert method(m, 'Tensor', 'to') == method(base, 'Tensor', 'to')
    assert method(merged, 'Tensor', 'to') == method(c, 'Tensor', 'to')
    compile(merged, '_tensor.py', 'exec')

    before_lines, matching_lines, copy_lines = [x.splitlines(keepends=True) for x in (base, m, c)]
    assert len(before_lines) == len(copy_lines)
    changes = [row for row in difflib.SequenceMatcher(None, before_lines, matching_lines, autojunk=False).get_opcodes() if row[0] != 'equal']
    composed = list(copy_lines)
    hunks = []
    for _, a, b, x, y in changes:
        old_piece, new_piece = b''.join(before_lines[a:b]), b''.join(matching_lines[x:y])
        assert NEW not in old_piece + new_piece and OLD not in old_piece + new_piece
        hunks.append({'base_start_line': a, 'base_end_line': b, 'matching_start_line': x,
                      'matching_end_line': y, 'before_utf8': old_piece.decode(),
                      'after_utf8': new_piece.decode(), 'before': pin(old_piece), 'after': pin(new_piece)})
    for h in reversed(hunks):
        a, b = h['base_start_line'], h['base_end_line']
        assert b''.join(composed[a:b]) == h['before_utf8'].encode()
        composed[a:b] = h['after_utf8'].encode().splitlines(keepends=True)
    assert b''.join(composed) == merged, 'independent whole three-way composition'
    inverse = merged.splitlines(keepends=True)
    for h in reversed(hunks):
        a, b = h['matching_start_line'], h['matching_end_line']
        assert b''.join(inverse[a:b]) == h['after_utf8'].encode()
        inverse[a:b] = h['before_utf8'].encode().splitlines(keepends=True)
    assert b''.join(inverse) == c, 'complete inverse to separately qualified copy client'
    for row in inputs:
        final, state = record(Path(row['path']))
        assert state == row
    outputs = {name: write('client14/heptatorch/' + name, merged if name == '_tensor.py' else matching[name]) for name in names}
    proof = {
        'schema': 'heptatorch-copy-matching-client-composition-v1',
        'status': 'PASS_EXACT_CLIENT_COMPOSITION_ONLY',
        'inputs': inputs, 'outputs': outputs,
        'base': pin(base), 'copy': pin(c), 'matching': pin(m), 'merged': pin(merged),
        'source_inverse_hunks': hunks,
        'copy_protocol_edit': {'before_utf8': OLD.decode(), 'after_utf8': NEW.decode()},
        'matching_to_merged_whole_inverse': True,
        'copy_to_merged_whole_inverse': True,
        'independent_whole_three_way_composition': True,
        'public_to_AST_equals_copy_candidate': True,
        'all_other_matching_module_bytes_retained': True,
        'other13_complete_files_identical': True,
        'source_file_endpoint_reads': len(inputs) * 2,
        'H_executed': False, 'native_executed': False,
        'full_SOURCE_admission': None, 'full_PyTorch_qualification': None,
    }
    result = write('COMPLETE_COMPOSITION.json', (json.dumps(proof, indent=2, sort_keys=True) + '\n').encode())
    print(json.dumps({'status': proof['status'], 'merged': pin(merged), 'members': len(outputs),
                      'graph_hunks': len(hunks), 'complete_inputs': len(inputs), 'report': result}, sort_keys=True))

if __name__ == '__main__':
    main()
