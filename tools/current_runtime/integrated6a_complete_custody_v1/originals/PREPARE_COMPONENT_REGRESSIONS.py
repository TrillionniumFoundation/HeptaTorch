"""Bind unchanged RReLU18 and StepLR6 observations to the merged native image."""
import ast, copy, hashlib, json, re
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
R = B / 'root-rrelu-public-v1'
O = B / 'owner/optimizer-scheduler-v1/native-signed6-controls-v1'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def bound(path):
    return {'path': str(path), 'content': pin(path.read_bytes())}


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw


def worker(path, target, edits):
    before = path.read_bytes()
    text = before.decode()
    for old, new in edits:
        assert text.count(old) == 1
        text = text.replace(old, new)
    inverse = text
    for old, new in reversed(edits):
        assert inverse.count(new) == 1
        inverse = inverse.replace(new, old)
    assert inverse.encode() == before
    old_tree, new_tree = ast.parse(before), ast.parse(text)
    functions = lambda tree: {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.FunctionDef)}
    a, z = functions(old_tree), functions(new_tree)
    assert set(a) == set(z) and {n for n in a if a[n] != z[n]} == {'main'}
    put(target, text.encode())
    put(target.with_suffix('.RELATION.json'), enc({'schema': 'heptatorch.integrated.component-worker-relation.v1',
        'before': pin(before), 'after': pin(text.encode()), 'complete_before': before.decode(), 'complete_after': text,
        'edits': [{'before': x, 'after': y} for x, y in edits], 'whole_inverse_equal': True,
        'all_observation_numeric_comparison_and_wire_functions_unchanged': True,
        'only_main_input_binding_and_manifest_population_changed': True,
        'original_reference_cases_bounds_unchanged': True}))
    assert path.read_bytes() == before
    return bound(target)


def main():
    root = Path(__file__).resolve().parent
    br = root / 'native-binding-v1/NATIVE_IMAGE_BINDING.json'
    binding = json.loads(br.read_bytes())
    assert binding['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
    runtime = binding['runtime']['content']
    image = binding['image']
    manifest = root / 'client16-v1/CLIENT16_MANIFEST.json'
    client = root / 'client16-v1/client'
    assert len(json.loads(manifest.read_bytes())) == 16
    machine = root / 'machine-v1/controls/result/REPORT.json'
    mr = json.loads(machine.read_bytes())
    assert mr['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and mr['native']['sha256'] == image['content']['sha256']
    rdir, odir = root / 'rrelu18-controls-v1', root / 'steplr6-controls-v1'
    assert not rdir.exists() and not odir.exists()
    rdir.mkdir()
    odir.mkdir()
    old_manifest = """            C.need(len(manifest) == 15 and set(manifest) == {p.name for p in (client / 'heptatorch').glob('*.py')},
                   'complete isolated15 client')"""
    new_manifest = """            C.need(len(manifest) == 16 and set(manifest) == {p.relative_to(client / 'heptatorch').as_posix() for p in (client / 'heptatorch').rglob('*.py')},
                   'complete integrated16 client')"""
    rw = worker(R / 'CHECK_RRELU.v2.py', rdir / 'CHECK_RRELU.integrated.py', [
        ('78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b', runtime['sha256']),
        (old_manifest, new_manifest)])
    rq_raw = (R / 'NATIVE_REQUEST.v2.json').read_bytes()
    rq = json.loads(rq_raw)
    rnew = copy.deepcopy(rq)
    rnew['control_inputs'] = []
    for row in rq['control_inputs']:
        if row['path'] == rq['worker']['path']:
            rnew['control_inputs'].append(rw)
        else:
            path = Path(row['path'])
            raw = path.read_bytes()
            assert pin(raw) == row['content']
            target = rdir / path.name
            put(target, raw)
            rnew['control_inputs'].append(bound(target))
    rnew.update(worker=rw, client=str(client), client_manifest=bound(manifest), image_binding=bound(br),
                image={k: image[k] for k in ('path', 'content')},
                output=str(root / 'actual-rrelu18-v1/result'), worker_report_path=str(root / 'actual-rrelu18-v1/result/REPORT.json'))
    for key in ('plan', 'reference', 'limits', 'cohort', 'expected_worker_status'):
        assert rnew[key] == rq[key]
    put(rdir / 'REQUEST.json', enc(rnew))
    op = O / 'CHECK_NATIVE_STEPLR6.v1.py'
    old = op.read_text()
    edits = []
    for name, value in [('IMAGE', image['content']), ('RUNTIME', runtime)]:
        lines = re.findall('^' + name + r'=[^\n]+$', old, re.M)
        assert len(lines) == 1
        edits.append((lines[0], name + '=' + repr((value['bytes'], value['sha256']))))
    edits.extend([('len(manifest)==15', 'len(manifest)==16'), ("'exact genuine optim package15'", "'exact integrated optim package16'")])
    ow = worker(op, odir / 'CHECK_NATIVE_STEPLR6.integrated.py', edits)
    oq_raw = (O / 'REQUEST.v1.json').read_bytes()
    oq = json.loads(oq_raw)
    onew = copy.deepcopy(oq)
    replacement = {
        '--client': str(client), '--client-manifest': str(manifest),
        '--client-manifest-sha256': pin(manifest.read_bytes())['sha256'],
        '--image': image['path'], '--binding': str(br), '--binding-sha256': pin(br.read_bytes())['sha256'],
        '--machine-report': str(machine), '--machine-sha256': pin(machine.read_bytes())['sha256'],
        '--output': str(root / 'actual-steplr6-v1/result')}
    args = list(oq['arguments'])
    for flag, value in replacement.items():
        assert args.count(flag) == 1
        args[args.index(flag) + 1] = value
    flags = dict(zip(oq['arguments'][::2], oq['arguments'][1::2]))
    old_paths = {flags['--client-manifest']: manifest, flags['--binding']: br, flags['--machine-report']: machine}
    onew['control_inputs'] = []
    for row in oq['control_inputs']:
        path = Path(row['path'])
        if row['path'] in old_paths:
            onew['control_inputs'].append(bound(old_paths[row['path']]))
        elif path.parent == O:
            raw = path.read_bytes()
            assert pin(raw) == row['content']
            put(odir / path.name, raw)
            onew['control_inputs'].append(bound(odir / path.name))
        else:
            assert pin(path.read_bytes()) == row['content']
            onew['control_inputs'].append(row)
    onew.update(worker=ow, arguments=args, worker_report_path=str(root / 'actual-steplr6-v1/result/REPORT.json'))
    for key in ('limits', 'cohort', 'expected_worker_status'):
        assert onew[key] == oq[key]
    put(odir / 'REQUEST.json', enc(onew))
    relation = {'schema': 'heptatorch.integrated.component-requests.v1', 'status': 'PASS_PREPARED_TWO_COHORTS',
        'client_manifest': bound(manifest), 'image_binding': bound(br), 'machine': bound(machine),
        'RReLU18': {'parent_request': pin(rq_raw), 'new_request': bound(rdir / 'REQUEST.json')},
        'StepLR6': {'parent_request': pin(oq_raw), 'new_request': bound(odir / 'REQUEST.json')},
        'all_original_cases_reference_observations_and_bounds_unchanged': True, 'old_executions_repeated': False}
    put(root / 'COMPONENT_REQUEST_RELATIONS.json', enc(relation))
    print(json.dumps({'status': relation['status'], 'rrelu_request': bound(rdir / 'REQUEST.json'),
                      'steplr_request': bound(odir / 'REQUEST.json')}))


if __name__ == '__main__':
    main()
