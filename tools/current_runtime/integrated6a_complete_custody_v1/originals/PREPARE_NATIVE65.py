"""Bind the original compact 65-process controller to the exact merged source."""
import ast, hashlib, json, re
from pathlib import Path

PARENT = Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/RUN_TYPED_DISP8_LOCAL65.v1.py')


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def put(path, raw):
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw


def main():
    root = Path(__file__).resolve().parent
    parent = PARENT.read_bytes()
    report_path = root / 'complete113-v2/REPORT.json'
    report_raw = report_path.read_bytes()
    report = json.loads(report_raw)
    assert report['status'] == 'PASS_COMPLETE113_INTEGRATED_SOURCE_ONLY'
    assert (report['functions'], report['blocks'], report['instructions'], report['units']) == (4648, 45170, 214131, 64)
    profile_raw = (root / 'complete113-v2/package/PROFILE.json').read_bytes()
    profile = json.loads(profile_raw)
    assert {k: pin(profile_raw)[k] for k in ('bytes', 'sha256')} == report['profile']
    assert profile['source_counts'] == {'functions': 4648, 'blocks': 45170, 'instructions': 214131, 'units_planned': 64}
    original = parent.decode()
    edits = []
    def line(pattern, new):
        matches = re.findall(pattern, original, re.M)
        assert len(matches) == 1
        edits.append((matches[0], new, 1))
    line(r'^PACKAGE=Path\([^\n]+\)$', 'PACKAGE=Path(' + json.dumps(str(root / 'complete113-v2/package')) + ')')
    line(r'^OUT=Path\(__file__\)[^\n]+$', 'OUT=Path(__file__).resolve().parent/"native-integrated-local65-v1"')
    line(r'^EXPECTED_PROFILE=\{[^\n]+\}$', 'EXPECTED_PROFILE=' + json.dumps(report['profile'], separators=(',', ':')))
    line(r'^SOURCE=\{[^\n]+\}$', 'SOURCE=' + json.dumps(report['runtime'], separators=(',', ':')))
    edits.extend([
        ('{"blocks":45165,"functions":4648,"instructions":214050,"units_planned":64}', '{"blocks":45170,"functions":4648,"instructions":214131,"units_planned":64}', 2),
        ('exact6ced6faa typed StepLR runtime', 'exact integrated StepLR RReLU variable-parent runtime', 1),
        ('heptatorch.current6ced6faa-typed-steplr-disp8.new-local-original65-diagnostic.v1', 'heptatorch.integrated-steplr-rrelu-join.new-local-original65-diagnostic.v1', 1),
    ])
    text = original
    for before, after, count in edits:
        assert text.count(before) == count
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        assert inverse.count(after) == count
        inverse = inverse.replace(after, before)
    assert inverse == original
    ast.parse(text)
    prior_tree, new_tree = ast.parse(original), ast.parse(text)
    before_functions = {n.name: n for n in prior_tree.body if isinstance(n, ast.FunctionDef)}
    after_functions = {n.name: n for n in new_tree.body if isinstance(n, ast.FunctionDef)}
    unchanged = []
    for name in before_functions:
        if ast.dump(before_functions[name], include_attributes=False) == ast.dump(after_functions[name], include_attributes=False):
            unchanged.append(name)
    assert set(before_functions) - set(unchanged) == {'inspect_inputs', 'audit_products', 'main'}
    assert 'limited_child' in unchanged
    raw = text.encode()
    put(root / 'RUN_INTEGRATED_LOCAL65.v1.py', raw)
    relation = {'schema': 'heptatorch.integrated.native65-controller.exact-rebind.v1',
        'status': 'PASS_PREPARED_SOURCE_ONLY', 'before': pin(parent), 'after': pin(raw),
        'complete_before': original, 'complete_after': text, 'whole_inverse_equal': True,
        'edits': [{'before': a, 'after': b, 'occurrences': n} for a, b, n in edits],
        'unchanged_functions': unchanged, 'original14_limits_unchanged': True,
        'original_wall600_each120_AS4GiB_nice0_unchanged': True, 'old_native_execution_repeated': False,
        'source_report': pin(report_raw), 'native_started': False}
    put(root / 'NATIVE65_CONTROL_RELATION.json', (json.dumps(relation, indent=2, sort_keys=True) + '\n').encode())
    assert PARENT.read_bytes() == parent and report_path.read_bytes() == report_raw
    print(json.dumps({'status': relation['status'], 'controller': pin(raw), 'runtime': report['runtime']}))


if __name__ == '__main__':
    main()
