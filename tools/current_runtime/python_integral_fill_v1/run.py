"""Restore and verify I64/Bool scalar fill and retained floating/complex histories."""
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
    assert manifest['schema'] == 'heptatorch.public-integral-fill.v1'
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
    profile = json.loads((restored/'candidate-v1/inverse.json').read_bytes())
    baseline = (restored/'baseline/heptatorch/_tensor.py').read_bytes()
    candidate = (restored/'candidate-v1/heptatorch/_tensor.py').read_bytes()
    assert pin(baseline) == profile['before'] == {'bytes':44061,'sha256':'ed62e4285e62f0e2bce2d6221d8d684b9c8cb6cf2cbca23391c6ec7facadc2c1'}
    assert pin(candidate) == profile['after'] == {'bytes':45395,'sha256':'de5ef9b5bba409c6d33a74303ec0c292055a9cb1263481791b8f5bb2fee65765'}
    assert candidate == (here/'source/_tensor.py').read_bytes()
    text = candidate.decode()
    assert text.count(profile['marker_after']) == text.count(profile['new_doc']) == 1
    assert text.replace(profile['marker_after'],profile['marker_before'],1).replace(profile['new_doc'],profile['old_doc'],1).encode() == baseline
    def without_fill(data):
        tree = ast.parse(data)
        cls = next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == 'Tensor')
        method = next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name == 'fill_')
        cls.body.remove(method)
        return tree,method
    old_tree,old_method = without_fill(baseline)
    new_tree,new_method = without_fill(candidate)
    assert ast.dump(old_tree,include_attributes=False) == ast.dump(new_tree,include_attributes=False)
    def branches(method):
        first = next(n for n in ast.walk(method) if isinstance(n,ast.If) and ast.unparse(n.test) == 'dtype in (complex64, complex128)')
        return [ast.dump(ast.Module(body=n.body,type_ignores=[]),include_attributes=False) for n in (first,first.orelse[0])]
    assert branches(old_method) == branches(new_method)
    for name,expected in profile['profile'].items():
        data = (restored/'candidate-v1/heptatorch'/name).read_bytes()
        assert pin(data) == expected
        if name != '_tensor.py':assert data == (restored/'baseline/heptatorch'/name).read_bytes()
    assert len(profile['profile']) == 11
    for stem in ('probe','compare'):
        d = json.loads((source/(stem+'-derivation-v1.json')).read_bytes())
        old = (source/(stem+'-real-before.py')).read_text()
        new = (source/(stem+'_v1.py')).read_text()
        assert pin(old.encode()) == d['before'] and pin(new.encode()) == d['after']
        forward,backward = old,new
        for row in d['replacements']:
            assert forward.count(row['before']) == 1
            forward = forward.replace(row['before'],row['after'],1)
        for row in reversed(d['replacements']):
            assert backward.count(row['after']) == 1
            backward = backward.replace(row['after'],row['before'],1)
        assert forward == new and backward == old
    replay_before = (source/'replay-real-before.py').read_text()
    for path,descriptor_name in [('replay_integral_fill_v1.py','replay-integral-derivation.json'),('real/replay_real_fill_v1.py','real/reader-derivation.json')]:
        d = json.loads((source/descriptor_name).read_bytes())
        current = (source/path).read_text()
        assert pin(replay_before.encode()) == d['before'] and pin(current.encode()) == d['after']
        changes = d.get('replacements',[{'before':d.get('old'),'after':d.get('new')}])
        undo = current
        for row in reversed(changes):
            assert undo.count(row['after']) == 1
            undo = undo.replace(row['after'],row['before'],1)
        assert undo == replay_before
    plan = restored/'plan.json'
    assert pin(plan.read_bytes()) == {'bytes':27349,'sha256':'b15f32da9ac1027a93cfeb3362f7defa56cb952d770213bdc53885e2e5902d40'}
    assert len(json.loads(plan.read_bytes())['cases']) == 106
    image,hia,build = [restored/'inputs'/name for name in ('heptatorch','runtime.hepta','build.json')]
    assert pin(image.read_bytes()) == {'bytes':14102528,'sha256':'829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92'}
    assert pin(hia.read_bytes()) == {'bytes':12170705,'sha256':'abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439'}
    assert pin(build.read_bytes()) == {'bytes':48990,'sha256':'428a167a6433c86450424840ac0f396bba41d5e8fe4f8631763595b6e03a8fe0'}
    br = json.loads(build.read_bytes())
    assert br['native_sha256'] == pin(image.read_bytes())['sha256'] and br['source_sha256'] == pin(hia.read_bytes())['sha256']
    sdk = json.loads(lzma.decompress((restored/'reference-v1/complete-process-and-readback-sdk.json.xz').read_bytes()))
    terminal,logs = norm(sdk['status']),norm(sdk['read'])
    assert terminal['state'] == 'succeeded' and terminal['exit_code'] == 0 and terminal['output_complete'] and terminal['output_durable']
    assert logs['stdout']['eof'] and logs['stderr']['eof'] and logs['stderr']['size'] == 0
    assert bytes.fromhex(logs['stdout']['bytes_hex']) == logs['stdout']['text'].encode()
    assert sdk['request']['idempotency_key'] == 'heptatorch-root-integral-fill-reference-v1' and sdk['request']['timeout_seconds'] == 120
    result = norm(sdk['archive_read'])
    raw = base64.b64decode(result['data_base64'],validate=True)
    assert result['eof'] and result['offset'] == 0 and result['next_offset'] == len(raw)
    assert result['version'] == norm(sdk['archive_info'])['version']
    assert pin(raw) == {'bytes':13792,'sha256':'56c24e84aebaf2767648ad62433c7fdaf8e58222acea71814101f70b6b56ed55'}
    assert raw == (restored/'reference-v1/capture.tar.xz').read_bytes()
    reference_files = set()
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as tf:
        for member in tf:
            name = clean_name(member.name)
            assert member.isfile() and name not in reference_files
            reference_files.add(name)
            copy = restored/'reference-v1/originals'/name
            assert tf.extractfile(member).read() == copy.read_bytes() and member.mode == stat.S_IMODE(copy.stat().st_mode)
    assert len(reference_files) == 109
    assert (restored/'reference-v1/originals/probe.py').read_bytes() == (source/'probe_v1.py').read_bytes()
    assert (restored/'reference-v1/originals/plan.json').read_bytes() == plan.read_bytes()
    reference = restored/'reference-v1/originals/actual/report.json'
    assert pin(reference.read_bytes()) == {'bytes':197997,'sha256':'be1802a9a189044290594511f9cd950248a8807819092ec42727264d7ff0642c'}
    oracle = json.loads(reference.read_bytes())
    assert oracle['backend'] == 'torch' and oracle['case_count'] == 106 and oracle['construction_failures'] == 0 and oracle['all_inputs_unchanged']
    children = []
    py = [sys.executable,'-I','-S','-B']
    def run(label,argv,expected=0):
        directory = out/(label+'-control')
        directory.mkdir()
        command = py + [str(x) for x in argv]
        save(label+'-control/request.json',{'argv':command,'timeout_seconds':120,'stdin':'DEVNULL','expected_exit_code':expected})
        process = subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,cwd='/tmp')
        for name,data in [('stdout.bin',process.stdout),('stderr.bin',process.stderr)]:
            with (directory/name).open('xb') as f:
                f.write(data);f.flush();os.fsync(f.fileno())
        terminal = {'exit_code':process.returncode,'process_stopped':True,'stdout_EOF':True,'stderr_EOF':True,
                    'stdout':pin(process.stdout),'stderr':pin(process.stderr),'timed_out':False}
        save(label+'-control/terminal.json',terminal)
        children.append({'label':label,**terminal})
        assert process.returncode == expected and not process.stderr, (label,terminal)
    def adapt(original,replacements,destination):
        before = original.read_text()
        after = before
        for old,new in replacements:
            assert after.count(old) == 1,old
            after = after.replace(old,new,1)
        undo = after
        for old,new in reversed(replacements):
            assert undo.count(new) == 1,new
            undo = undo.replace(new,old,1)
        assert undo == before
        ast.parse(after)
        with destination.open('xb') as f:
            f.write(after.encode());f.flush();os.fsync(f.fileno())
        save(destination.name+'.derivation.json',{'before':pin(before.encode()),'after':pin(after.encode()),
             'whole_inverse':True,'replacements':[{'before':x,'after':y} for x,y in replacements]})
        return destination
    rebuilt = out/'regenerated'
    mappings = [
        ('W','/workspace/HeptaTorch-integral-fill-api-v1',rebuilt),
        ('B','/workspace/HeptaTorch-real-component-integration-v1/candidate/heptatorch',restored/'baseline/heptatorch'),
        ('F','/workspace/HeptaTorch-real-fill-api-v1',restored/'inputs/real-basis'),
        ('I','/workspace/HeptaTorch-real-component-integration-v1/inputs',restored/'inputs')]
    prepare = adapt(source/'prepare_plan_v1.py',[(name+'=Path('+repr(old)+')',name+'=Path('+repr(str(new))+')') for name,old,new in mappings],out/'prepare_plan_relocated.py')
    run('regenerate-plan',[prepare])
    generated = ['plan.json','baseline-profile.json','source/probe_v1.py','source/compare_v1.py',
                 'source/probe-real-before.py','source/compare-real-before.py','source/probe-derivation-v1.json',
                 'source/compare-derivation-v1.json','source/control_v1.py']
    for name in generated:
        assert (rebuilt/name).read_bytes() == (restored/name).read_bytes(),name
    client = adapt(source/'implement_client_v1.py',[("W=Path('/workspace/HeptaTorch-integral-fill-api-v1')",'W=Path('+repr(str(rebuilt))+')')],out/'implement_client_relocated.py')
    run('regenerate-client',[client])
    for p in sorted((restored/'candidate-v1').rglob('*')):
        if p.is_file():
            name = p.relative_to(restored).as_posix()
            assert (rebuilt/name).read_bytes() == p.read_bytes(),name
            generated.append(name)
    for name in ['integral-fill-branch-v1.py','fill-before.py','fill-after-v1.py']:
        assert (rebuilt/'source'/name).read_bytes() == (source/name).read_bytes()
        generated.append('source/'+name)
    replayed = {}
    for stage,folder,frames,passed,failed in [('baseline','baseline',2414,6,100),('candidate','candidate-v1',2499,106,0)]:
        run(stage+'106-replay',[source/'replay_integral_fill_v1.py','--capture',restored/(stage+'-native-v1'),
            '--bindings',restored/folder/'heptatorch','--image',image,'--plan',plan,'--output',out/(stage+'106-replay')])
        proof = json.loads((out/(stage+'106-replay/replay-proof.json')).read_bytes())
        assert (proof['sessions'],proof['frames']) == (106,frames) and proof['all_requests_and_responses_consumed'] and proof['all_observations_equal']
        assert not proof['actual_native_execution'] and not proof['actual_Torch_execution']
        run(stage+'106-compare',[source/'compare_v1.py','--reference',reference,'--candidate',out/(stage+'106-replay/report.json'),
            '--plan',plan,'--output',out/(stage+'106-compare')],expected=int(failed != 0))
        compared = json.loads((out/(stage+'106-compare/report.json')).read_bytes())
        original = json.loads((restored/(stage+'-comparison-v1/report.json')).read_bytes())
        for key in ['status','cases','passed','failed','exact_checks','differences','rows','native_sessions','native_frames']:
            assert compared[key] == original[key],(stage,key)
        assert (compared['cases'],compared['passed'],compared['failed']) == (106,passed,failed)
        replayed[stage] = {'sessions':106,'frames':frames,'passed':passed,'failed':failed,'exact_checks':compared['exact_checks']}
    bindings = restored/'candidate-v1/heptatorch'
    real_plan = restored/'inputs/real-plan.json'
    run('real64-replay',[source/'real/replay_real_fill_v1.py','--capture',restored/'inputs/real64',
        '--bindings',bindings,'--image',image,'--plan',real_plan,'--output',out/'real64-replay'])
    run('real64-comparison',[source/'real/compare_v1.py','--reference',restored/'inputs/real-torch64-report.json',
        '--candidate',out/'real64-replay/report.json','--plan',real_plan,'--output',out/'real64-comparison'])
    real = json.loads((out/'real64-replay/replay-proof.json').read_bytes())
    real_comparison = json.loads((out/'real64-comparison/report.json').read_bytes())
    assert (real['sessions'],real['frames']) == (64,1605) and real['all_requests_and_responses_consumed'] and real['all_observations_equal']
    assert not real['actual_native_execution'] and not real['actual_Torch_execution']
    assert (real_comparison['status'],real_comparison['passed'],real_comparison['exact_checks']) == ('PASS',64,3643)
    matrix = restored/'inputs/component-matrix.json'
    assert pin(matrix.read_bytes())['sha256'] == '70ea705cbb2fd9fa28972443ff4092ec1cea2e2c80d62af42f9fab2a719bbc73'
    run('component50-replay',[source/'component/run_components_v1.py','--bindings',bindings,'--image',image,
        '--source',hia,'--build',build,'--matrix',matrix,'--matrix-sha256',pin(matrix.read_bytes())['sha256'],
        '--replay',restored/'inputs/component50','--output',out/'component50-replay'])
    component = json.loads((out/'component50-replay/report.json').read_bytes())
    assert (component['status'],component['passed'],component['checks'],component['frames']) == ('PASS',50,4818,2678)
    assert component['all_wire_and_observations_consumed'] and not component['native_executed'] and not component['new_torch_executed']
    complex_plan = restored/'inputs/complex-plan.json'
    run('complex44-replay',[source/'complex-regression/capture_native_fill_v1.py','--bindings',bindings,'--image',image,
        '--source',hia,'--build',build,'--plan',complex_plan,'--replay',restored/'inputs/complex44','--output',out/'complex44-replay'])
    run('complex44-comparison',[source/'complex-regression/compare_fill_v2.py','--torch',restored/'inputs/complex-torch44-report.json',
        '--native',out/'complex44-replay/report.json','--plan',complex_plan,'--output',out/'complex44-comparison'])
    complex_capture = json.loads((out/'complex44-replay/report.json').read_bytes())
    complex_comparison = json.loads((out/'complex44-comparison/report.json').read_bytes())
    assert (complex_capture['status'],complex_capture['captured'],complex_capture['frames']) == ('CAPTURE_COMPLETE',44,1338)
    assert complex_capture['all_recorded_requests_and_observations_replayed'] and not complex_capture['native_executed'] and not complex_capture['torch_executed']
    assert (complex_comparison['status'],complex_comparison['passed'],complex_comparison['checks']) == ('PASS',44,5334)
    assert all(identity(Path(name)) == old for name,old in {**public_before,**fresh}.items())
    result = {'schema':'heptatorch.integral-fill.public-replay.v1','status':'PASS_COMPLETE_INTEGRAL_FILL_AND_RETAINED_BRANCH_REPLAY',
        'original_files':descriptor['original_files'],'original_bytes':descriptor['original_bytes'],
        'production_client':pin(candidate),'production_files_regenerated':len(generated),
        'candidate':replayed['candidate'],'baseline':replayed['baseline'],
        'original_native_sessions':212,'original_native_frames':4913,
        'historical_regression_sessions':158,'historical_regression_frames':5621,
        'total_offline_sessions':370,'total_offline_frames':10534,
        'component_checks':4818,'real_checks':3643,'complex_checks':5334,
        'unique_Torch_cases':106,'unique_Torch_original_files':109,
        'all_originals_whole_bytes_modes_verified':True,'all_inputs_unchanged':True,
        'all_source_and_client_inverses_verified':True,'old_float_and_complex_branches_unchanged':True,
        'original_baseline_100_failures_retained':True,'exception_message_exactness_qualified':False,
        'actual_native_execution':False,'actual_Torch_execution':False,'HIA_source_changed':False,
        'default_changed':False,'full_pytorch_qualification':False,'children':children}
    save('report.json',result)
    print(json.dumps({k:v for k,v in result.items() if k != 'children'},sort_keys=True),flush=True)

if __name__ == '__main__':
    main()
