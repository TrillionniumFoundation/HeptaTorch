"""Restore and verify composed component properties and public real fill histories."""
import argparse, ast, importlib.util, base64, hashlib, io, json, lzma, os, stat, subprocess, sys, tarfile
from pathlib import Path, PurePosixPath

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {**pin(path.read_bytes()), 'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]}

def norm(raw):
    if raw.get('structuredContent') is not None:
        return raw['structuredContent']
    for block in raw.get('content', []):
        if block.get('type') == 'text':
            try:
                return json.loads(block['text'])
            except ValueError:
                pass
    return raw

def clean_name(name):
    p = PurePosixPath(name)
    assert name and not p.is_absolute() and '..' not in p.parts and str(p) == name
    return name

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    here, out = Path(__file__).resolve().parent, a.output.absolute()
    assert not out.exists()
    out.mkdir(parents=True)

    def save(name, value):
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write((json.dumps(value, indent=2, sort_keys=True) + '\n').encode())
            f.flush()
            os.fsync(f.fileno())

    manifest_path = here / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest['schema'] == 'heptatorch.public-real-components.v1'
    public_before = {str(manifest_path): identity(manifest_path)}
    for name, expected in manifest['files'].items():
        path = here / clean_name(name)
        got = identity(path)
        assert {k: got[k] for k in ('bytes', 'sha256')} == expected, name
        public_before[str(path)] = got
    actual = {p.relative_to(here).as_posix() for p in here.rglob('*') if p.is_file()}
    assert actual == set(manifest['files']) | {'manifest.json'}
    assert all(not p.is_symlink() for p in here.rglob('*'))
    descriptor = json.loads((here / 'archive.json').read_bytes())
    parts = []
    for row in descriptor['parts']:
        raw = (here / clean_name(row['path'])).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        parts.append(base64.b64decode(raw.strip(), validate=True))
    compressed = b''.join(parts)
    assert pin(compressed) == descriptor['compressed']
    tar_bytes = lzma.decompress(compressed)
    assert pin(tar_bytes) == descriptor['tar']
    restored = out / 'originals'
    restored.mkdir()
    fresh, seen = {}, set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as tf:
        first = tf.next()
        assert first.isfile() and first.name == 'index.json'
        index_bytes = tf.extractfile(first).read()
        assert pin(index_bytes) == descriptor['index']
        index = json.loads(index_bytes)
        rows = {clean_name(r['path']): r for r in index['files']}
        assert len(rows) == len(index['files']) == descriptor['original_files']
        for member in tf:
            if member.name == 'index.json':
                continue
            name = clean_name(member.name)
            assert member.isfile() and name in rows and name not in seen
            seen.add(name)
            row = rows[name]
            data = tf.extractfile(member).read()
            assert pin(data) == {k: row[k] for k in ('bytes', 'sha256')} and member.mode == row['mode']
            target = restored / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            target.chmod(row['mode'])
            fresh[str(target)] = identity(target)
        assert seen == set(rows)
    save('originals-index.json', index)
    save('restored-identities.json', fresh)
    source = restored / 'source'
    composition = json.loads((restored / 'composition.json').read_bytes())
    baseline = (restored / 'baseline/heptatorch/_tensor.py').read_bytes()
    candidate = (restored / 'candidate/heptatorch/_tensor.py').read_bytes()
    properties = (source / 'component-properties.py').read_bytes()
    anchor = b'    def fill_(self, value):\n'
    assert pin(baseline) == composition['before'] and pin(candidate) == composition['after']
    assert pin(properties) == composition['unchanged_properties']
    assert baseline.count(anchor) == candidate.count(properties) == 1
    assert baseline.replace(anchor, properties + anchor, 1) == candidate
    assert candidate.replace(properties, b'', 1) == baseline
    old = (source / 'component-tensor-before.py').read_bytes()
    old_after = (source / 'component-tensor-after.py').read_bytes()
    assert pin(old) == composition['component_original_base']
    assert pin(old_after) == composition['component_original_after']
    assert old.replace(anchor, properties + anchor, 1) == old_after
    tree = ast.parse(candidate)
    owner = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Tensor')
    methods = [n for n in owner.body if isinstance(n, ast.FunctionDef) and n.name in ('real','imag')]
    assert len(methods) == 2
    owner.body = [n for n in owner.body if n not in methods]
    assert ast.dump(tree, include_attributes=False) == ast.dump(ast.parse(baseline), include_attributes=False)
    assert pin(candidate)['sha256'] == 'ed62e4285e62f0e2bce2d6221d8d684b9c8cb6cf2cbca23391c6ec7facadc2c1'
    assert candidate == (here / 'source/_tensor.py').read_bytes()
    names = set(composition['profile'])
    assert len(names) == 11
    for folder in ('baseline','candidate'):
        assert {p.name for p in (restored / folder / 'heptatorch').glob('*.py')} == names
    for name in names:
        data = (restored / 'candidate/heptatorch' / name).read_bytes()
        assert pin(data) == composition['profile'][name]
        if name != '_tensor.py':assert data == (restored / 'baseline/heptatorch' / name).read_bytes()
    for key, before_path, after_path in [
        ('component_observer_derivation', 'components-before.py', 'component/run_components_v1.py'),
        ('real_observer_derivation', 'real-probe-before.py', 'real/probe_v1.py')]:
        derivation = composition[key]
        before = (source / before_path).read_bytes()
        after = (source / after_path).read_bytes()
        old_piece, new_piece = derivation['old'].encode(), derivation['new'].encode()
        assert pin(before) == derivation['before'] and pin(after) == derivation['after']
        assert before.count(old_piece) == after.count(new_piece) == 1
        assert before.replace(old_piece,new_piece,1) == after and after.replace(new_piece,old_piece,1) == before
    for key, name in [('image','heptatorch'),('source','runtime.hepta'),('build','build.json')]:
        assert pin((restored / 'inputs' / name).read_bytes()) == {k:composition[key][k] for k in ('bytes','sha256')}
    image = restored / 'inputs/heptatorch'
    hia = restored / 'inputs/runtime.hepta'
    build = restored / 'inputs/build.json'
    build_data = json.loads(build.read_bytes())
    assert build_data['native_sha256'] == composition['image']['sha256'] == '829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92'
    assert build_data['source_sha256'] == composition['source']['sha256'] == 'abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439'
    matrix_path = restored / 'component-matrix.json'
    matrix_raw = matrix_path.read_bytes()
    assert pin(matrix_raw)['sha256'] == '70ea705cbb2fd9fa28972443ff4092ec1cea2e2c80d62af42f9fab2a719bbc73'
    matrix = json.loads(matrix_raw)
    assert len(matrix['cases']) == matrix['population'] == 50
    reference_raw = (restored / 'component-torch24-report.json').read_bytes()
    reference_pin = pin(reference_raw)
    assert reference_pin == {'bytes':288836,'sha256':'ba7cdc32a1abda99dbe705a7d28325a7a4b6214e24dd858e01c70cf9ea920ab5'}
    reference = {r['id']:r for r in json.loads(reference_raw)['observations']}
    model_path = source / 'component/prepare_client_fixture_v1.py'
    model_spec = importlib.util.spec_from_file_location('component_frozen_expectation_model',model_path)
    model = importlib.util.module_from_spec(model_spec)
    model_spec.loader.exec_module(model)
    model_observations, torch_cases, torch_observations = 0, 0, 0
    for spec in matrix['cases']:
        instance = model.Model(spec)
        if spec['initial'] == 'same_frame':
            instance.action(model.comp('component','root',1))
            instance.action({'op':'release','name':'root'})
        for step in spec['steps']:
            instance.action(step)
            if step['op'] == 'observe':
                assert instance.snapshot() == step['expected']
                model_observations += 1
        if spec['reference'] is not None:
            torch_cases += 1
            assert spec['reference']['report'] == reference_pin and spec['reference']['stops_before_late_requires_grad']
            events = {e['action']:e for e in reference[spec['reference']['case']]['events']}
            for step in spec['steps']:
                if step['op'] != 'observe':continue
                event = events[step['label']]
                assert event['status'] == 'RETURNED'
                expected = {}
                for name,value in event['result'].items():
                    expected[name] = {k:value[k] for k in ('shape','strides','numel','storage_offset_bytes','storage_bytes','version','requires_grad','is_leaf')}
                    expected[name].update(dtype=value['dtype'].removeprefix('torch.'),values_le_hex=value['raw_hex'])
                assert expected == step['expected']
                torch_observations += 1
    assert torch_cases == 8 and matrix['analytic_expectation_cases'] == 42
    real_plan = restored / 'real-plan.json'
    real_reference = restored / 'real-torch64-report.json'
    assert pin(real_plan.read_bytes())['sha256'] == '018b2bb340bf5c827de52f1e608de94aa48108816e8ed289c7d86c2b8d3b1a69'
    assert pin(real_reference.read_bytes()) == {'bytes':115447,'sha256':'adb7a78431b15d85b1342f2f6f91638d0c745204fab116aabc0b5545eb2bdc30'}
    terminals = {}
    def run(label, argv):
        command = [sys.executable,'-I','-S','-B',str(source/'control_v1.py'),
            '--control',str(out/(label+'-control')),'--timeout','120','--',
            sys.executable,'-I','-S','-B',*map(str,argv)]
        result = subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=150,cwd='/tmp')
        terminal = json.loads((out/(label+'-control/terminal.json')).read_bytes())
        assert result.returncode == terminal['exit_code'] == 0 and not result.stderr
        assert terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr']['bytes'] == 0
        terminals[label] = terminal
        save(label+'-controller.json',{'argv':command,'exit_code':result.returncode,'stdout_utf8':result.stdout.decode(),'stderr_utf8':result.stderr.decode()})
    bindings = restored / 'candidate/heptatorch'
    run('component50-replay',[source/'component/run_components_v1.py','--bindings',bindings,
        '--image',image,'--source',hia,'--build',build,'--matrix',matrix_path,
        '--matrix-sha256',pin(matrix_raw)['sha256'],'--replay',restored/'component-public50-v1','--output',out/'component50-replay'])
    run('real64-replay',[source/'real/replay_real_fill_v1.py','--capture',restored/'real64-v1',
        '--bindings',bindings,'--image',image,'--plan',real_plan,'--output',out/'real64-replay'])
    run('real64-comparison',[source/'compare_real_v1.py','--reference',real_reference,
        '--candidate',out/'real64-replay/report.json','--plan',real_plan,'--output',out/'real64-comparison'])
    component = json.loads((out/'component50-replay/report.json').read_bytes())
    real = json.loads((out/'real64-replay/replay-proof.json').read_bytes())
    compared = json.loads((out/'real64-comparison/report.json').read_bytes())
    original_comparison = json.loads((restored/'real64-comparison-v1/report.json').read_bytes())
    assert component['status'] == 'PASS' and (component['passed'],component['checks'],component['frames']) == (50,4818,2678)
    assert component['all_wire_and_observations_consumed'] and not component['native_executed'] and not component['new_torch_executed']
    assert (real['sessions'],real['frames']) == (64,1605) and real['all_requests_and_responses_consumed']
    assert not real['actual_native_execution'] and not real['actual_Torch_execution']
    assert compared['status'] == 'PASS' and (compared['passed'],compared['failed'],compared['exact_checks']) == (64,0,3643)
    assert compared['rows'] == original_comparison['rows']
    actual_terminals = {}
    for label in ('component-public50','real64','real64-comparison','component-public50-replay','real64-replay'):
        directory = restored/(label+'-control-v1')
        terminal = json.loads((directory/'terminal.json').read_bytes())
        assert terminal['exit_code'] == 0 and terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr']['bytes'] == 0
        for stream in ('stdout','stderr'):assert pin((directory/(stream+'.bin')).read_bytes()) == terminal[stream]
        actual_terminals[label] = terminal
    for path, expected in {**public_before, **fresh}.items():assert identity(Path(path)) == expected, path
    save('controller-terminals.json',terminals)
    save('recorded-original-terminals.json',actual_terminals)
    report = {'schema':'heptatorch.public-real-components.replay.v1',
        'status':'PASS_COMPOSED_PUBLIC_COMPONENTS_AND_REAL_FILL',
        'original_files':len(rows),'original_bytes':sum(r['bytes'] for r in rows.values()),
        'whole_property_and_observer_inverses':True,'only_two_properties_added_to_live_tensor':True,
        'real_fill_and_all_other_tensor_AST_nodes_unchanged':True,'other_ten_bindings_unchanged':True,
        'frozen_component_cases':50,'component_checks':4818,'component_public_fill_frames':2678,
        'frozen_real_cases':64,'real_checks':3643,'real_frames':1605,
        'replayed_sessions':114,'replayed_frames':4283,'differences':0,
        'all_50_component_model_expectations_regenerated':True,'model_observations':model_observations,
        'prior_Torch_component_noAD_prefix_cases':torch_cases,'prior_Torch_component_observations':torch_observations,
        'existing_real64_Torch_reference_reused':True,'all_public_and_original_inputs_unchanged':True,
        'new_native_execution':False,'new_Torch_capture':False,'new_HIA_source_change':False,
        'default_promoted':False,'full_rewrite_complete':False,
        'remaining_scope':['complex autograd','component late requires_grad True','general cross-dtype views',
                           'all mutation/out APIs','int64 and bool fill targets','complete PyTorch qualification']}
    save('report.json',report)
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__ == '__main__':
    main()
