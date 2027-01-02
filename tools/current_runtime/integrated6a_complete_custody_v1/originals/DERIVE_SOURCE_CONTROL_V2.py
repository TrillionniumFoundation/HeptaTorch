"""Record the exact four-call variable-parent delta in the merged source verifier."""
import ast, hashlib, json
from pathlib import Path


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()}


def main():
    root = Path(__file__).resolve().parent
    source = root / 'MERGE_COMPLETE113.py'
    before = source.read_bytes()
    old = "            C.need(B.CALL.findall(before) == B.CALL.findall(after), 'graph preserves ordered call destinations')"
    new = """            old_calls, new_calls = B.CALL.findall(before), B.CALL.findall(after)
            if name == 'native_f32_graph_arity_r46_v1':
                getw = b'r43_local_getw_scan3920v1_27'
                C.need(old_calls == [b'dptr', getw] and new_calls == old_calls + [getw] * 4, 'exact original two calls followed by four bounded join reads')
            else:
                C.need(old_calls == new_calls, 'other graph bodies preserve complete ordered calls')"""
    old_meta = "            'all_original_ABI_and_graph_ordered_calls_unchanged': True, 'optimizer_functions_unchanged': True,"
    new_meta = """            'all_original_ABIs_unchanged': True, 'optimizer_functions_unchanged': True,
            'graph_call_delta': {'native_f32_graph_arity_r46_v1': ['r43_local_getw_scan3920v1_27'] * 4},
            'other_graph_ordered_calls_unchanged': True,"""
    text = before.decode()
    edits = [(old, new), (old_meta, new_meta)]
    for a, b in edits:
        assert text.count(a) == 1
        text = text.replace(a, b)
    inverse = text
    for a, b in reversed(edits):
        assert inverse.count(b) == 1
        inverse = inverse.replace(b, a)
    assert inverse.encode() == before
    ast.parse(text)
    after = text.encode()
    path = root / 'MERGE_COMPLETE113.v2.py'
    with path.open('xb') as f:
        assert f.write(after) == len(after)
    assert path.read_bytes() == after and source.read_bytes() == before
    relation = {'schema': 'heptatorch.integrated.source-control.exact-four-read-delta.v2',
        'status': 'PASS_SOURCE_ONLY_EXACT_CONTROL_INVERSE', 'before': pin(before), 'after': pin(after),
        'complete_before': before.decode(), 'complete_after': text,
        'edits': [{'before': a, 'after': b} for a, b in edits], 'whole_inverse_equal': True,
        'source_bodies_changed_by_control_revision': False, 'original_failed_execution': 50292,
        'original_failure_preserved': True, 'original_limits_unchanged': True}
    raw = (json.dumps(relation, indent=2, sort_keys=True) + '\n').encode()
    with (root / 'SOURCE_CONTROL_V1_V2_RELATION.json').open('xb') as f:
        assert f.write(raw) == len(raw)
    print(json.dumps({'status': relation['status'], 'control': pin(after), 'relation': pin(raw)}))


if __name__ == '__main__':
    main()
