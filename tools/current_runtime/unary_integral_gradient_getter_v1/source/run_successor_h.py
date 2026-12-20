"""One fresh unary plus integral-gradient getter cold build with unchanged 226 tests."""
import hashlib, json, shutil, stat, subprocess, sys, time, traceback
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PARENT = Path('/var/tmp/HeptaTorch-f64-unary-seven-compat-v1/successor-v3')
REG = Path('/var/tmp/HeptaTorch-retained-gradient-layout-compat-v1/successor-v1')
UNARY = Path('/var/tmp/HeptaTorch-f64-unary-seven-compat-v1')
SOURCE = '5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018'


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def pin(path):
    assert not path.is_symlink()
    before = path.stat()
    assert stat.S_ISREG(before.st_mode)
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda s: [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
    assert fields(before) == fields(after)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), physical=fields(before))


def main():
    started = time.monotonic()
    assert shutil.disk_usage(ROOT).free > 300000000
    inputs = ROOT / 'inputs'
    inputs.mkdir()
    originals = {}
    def copy_file(source, destination):
        before = pin(source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        destination.chmod(stat.S_IMODE(before['physical'][2]))
        copied = pin(destination)
        assert (copied['bytes'], copied['sha256']) == (before['bytes'], before['sha256'])
        assert pin(source) == before
        originals[str(source)] = before
    def copy_tree(source, destination):
        for path in sorted(source.rglob('*')):
            if path.is_file():
                copy_file(path, destination / path.relative_to(source))
    copy_tree(PARENT / 'actual-v1/candidate/tools/current_runtime/source', inputs / 'basis/source')
    copy_file(PARENT / 'actual-v1/native-first/build.json', inputs / 'basis/build.json')
    copy_file(PARENT / 'actual-v1/candidate/tools/current_runtime/build.py', inputs / 'candidate/tools/current_runtime/build.py')
    copy_file(PARENT / 'actual-v1/candidate/tools/stack_budget/inspect_stack.py', inputs / 'candidate/tools/stack_budget/inspect_stack.py')
    copy_file(ROOT / 'getter-request.json', inputs / 'getter-request.json')
    copy_file(Path('/var/tmp/HeptaTorch-numeric-f64-binary-v1/candidate-v2/tools/current_runtime/source/runtime.hepta'), inputs / 'original-108770.hepta')
    copy_tree(PARENT / 'actual-v1/delta', inputs / 'unary-delta')
    copy_tree(REG / 'inputs/toolchain', inputs / 'toolchain')
    copy_tree(REG / 'inputs/frozen', inputs / 'frozen')
    for name in ['run_mean.py', 'run_regressions.py']:
        copy_file(REG / 'inputs/tests' / name, inputs / 'tests' / name)
    for name in ['run_extra.py', 'check_tools.py']:
        copy_file(REG / 'inputs/extra' / name, inputs / 'extra' / name)
    for name in ['run_layout.py', 'check_tools.py', 'execute_command.py']:
        copy_file(REG / 'source' / name, ROOT / 'source' / name)
    for name in ['run.py', 'matrix.json', 'freeze_matrix.py', 'record_tools.py', 'execute.py', 'oracle.py', 'fixture-derivation.json']:
        copy_file(UNARY / name, inputs / 'unary' / name)
    copy_tree(UNARY / 'bindings', inputs / 'unary/bindings')
    for role in ['torch', 'native']:
        copy_file(UNARY / role / 'report.json', inputs / 'unary-baseline' / (role + '.json'))
    before = {str(path): pin(path) for path in sorted(inputs.rglob('*')) if path.is_file()}
    for path in sorted((ROOT / 'source').rglob('*')):
        if path.is_file():
            before[str(path)] = pin(path)
    for path in sorted((ROOT / 'frozen-delta').rglob('*')):
        if path.is_file():
            before[str(path)] = pin(path)
    (ROOT / 'inputs-before.json').write_bytes(encoded(before))
    (ROOT / 'parent-physical-before.json').write_bytes(encoded(originals))
    actual = ROOT / 'actual-v1'
    actual.mkdir()
    controls = actual / 'processes'
    controls.mkdir()
    stages = []
    py = [sys.executable, '-I', '-S', '-B']
    def run(name, command, timeout=1200, required=True):
        command = [str(v) for v in command]
        outer = py + [str(ROOT / 'source/execute_command.py'), '--output', str(controls / name),
                      '--cwd', str(ROOT), '--timeout', str(timeout), '--'] + command
        result = subprocess.run(outer, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout + 45)
        (controls / (name + '.controller.stdout.bin')).write_bytes(result.stdout)
        (controls / (name + '.controller.stderr.bin')).write_bytes(result.stderr)
        terminal = json.loads((controls / name / 'terminal.json').read_bytes())
        stages.append(dict(name=name, controller_exit=result.returncode, terminal=terminal))
        (actual / 'stages.json').write_bytes(encoded(stages))
        print(json.dumps(dict(stage=name, exit_code=terminal['exit_code'], timed_out=terminal['timed_out'])), flush=True)
        if required:
            assert result.returncode == terminal['exit_code'] == 0 and not terminal['timed_out'] and terminal['all_inputs_unchanged'], name
        return result.returncode
    run('generate', py + [ROOT / 'source/generate.py', '--basis', inputs / 'basis/source/runtime.hepta', '--getter-request', inputs / 'getter-request.json', '--original-basis', inputs / 'original-108770.hepta', '--unary-delta', inputs / 'unary-delta', '--output', actual / 'delta'])
    for path in sorted((ROOT / 'frozen-delta').rglob('*')):
        if path.is_file():
            assert path.read_bytes() == (actual / 'delta' / path.relative_to(ROOT / 'frozen-delta')).read_bytes()
    candidate = actual / 'candidate'
    shutil.copytree(inputs / 'candidate', candidate)
    source = candidate / 'tools/current_runtime/source'
    builder = candidate / 'tools/current_runtime/build.py'
    run('materialize', py + [ROOT / 'source/materialize.py', '--basis-source', inputs / 'basis/source',
        '--basis-build', inputs / 'basis/build.json', '--builder', builder, '--delta', actual / 'delta', '--output', source])
    assert hashlib.sha256((source / 'runtime.hepta').read_bytes()).hexdigest() == SOURCE
    run('original-check-only', py + [builder, '--manifest', source / 'manifest.json', '--source-root', source,
        '--check-only', '--output', actual / 'check-only'])
    native = actual / 'native-first'
    run('cold', py + [builder, '--manifest', source / 'manifest.json', '--source-root', source,
        '--compiler', inputs / 'toolchain/stack-module-compiler', '--linker', inputs / 'toolchain/stack-linker-session', '--output', native])
    build = json.loads((native / 'build.json').read_bytes())
    image = native / 'heptatorch'
    image_pin = pin(image)
    assert build['status'] == 'PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
    assert build['source_sha256'] == SOURCE and image_pin['sha256'] == build['native_sha256']
    assert len(build['processes']) == 32 and all(p['exit_code'] == 0 and p['stdout_EOF'] and p['stderr_EOF'] for p in build['processes'])
    run('unary7', py + [inputs / 'unary/run.py', '--binary', image, '--sha256', image_pin['sha256'], '--matrix-sha256', '00c0fd4273ebfa3203beb3548de33be22a3f8fea2626d495e7596444e1aa647a', '--output', actual / 'unary7'], 600, False)
    binding = inputs / 'frozen/bindings/python'
    for name, script in [('layout4', ROOT / 'source/run_layout.py'), ('mean41', inputs / 'tests/run_mean.py'), ('extra6', inputs / 'extra/run_extra.py')]:
        run(name, py + [script, '--binary', image, '--sha256', image_pin['sha256'], '--bindings', binding, '--output', actual / name], 600, False)
    testroot = actual / 'regression-root'
    testroot.mkdir()
    shutil.copyfile(ROOT / 'source/execute_command.py', testroot / 'execute_command.py')
    shutil.copytree(inputs / 'frozen/bindings', testroot / 'frozen/bindings')
    specifications = json.loads((inputs / 'frozen/regression-inputs-original.json').read_bytes())
    mappings = []
    for row in specifications:
        script = inputs / 'frozen/regressions' / row['name'] / 'run.py'
        assert hashlib.sha256(script.read_bytes()).hexdigest() == row['sha256']
        mappings.append(dict(before=row['path'], after=str(script), sha256=row['sha256']))
        row['path'] = str(script)
    (testroot / 'frozen/regression-inputs.json').write_bytes(encoded(specifications))
    (testroot / 'path-rebinding.json').write_bytes(encoded(mappings))
    run('regressions168', py + [inputs / 'tests/run_regressions.py', '--root', testroot,
        '--binary', image, '--sha256', image_pin['sha256'], '--output', actual / 'regressions168'], 1200, False)
    after = {path: pin(Path(path)) for path in before}
    parents_after = {path: pin(Path(path)) for path in originals}
    assert before == after and originals == parents_after
    (ROOT / 'inputs-after.json').write_bytes(encoded(after))
    (ROOT / 'parent-physical-after.json').write_bytes(encoded(parents_after))
    reports = {name: json.loads((actual / name / 'report.json').read_bytes()) for name in ['unary7', 'layout4', 'mean41', 'extra6', 'regressions168']}
    passed = all(r['status'] == 'PASS' for r in reports.values())
    report = dict(status='PASS_FINITE_COLD_AND_226_TESTS' if passed else 'FAIL_FINITE_TESTS',
        source_sha256=SOURCE, native=image_pin, build=pin(native / 'build.json'),
        all_inputs_physically_unchanged=True, all_parent_inputs_physically_unchanged=True,
        input_count=len(before), parent_input_count=len(originals), stages=stages,
        tests={name: {k: r[k] for k in ['status', 'passed', 'total']} for name, r in reports.items()},
        elapsed_seconds=time.monotonic() - started, source33_qualified=False,
        original35_qualified=False, default_qualified=False, torch_reference_separate=True)
    (ROOT / 'report.json').write_bytes(encoded(report))
    print(json.dumps({k: report[k] for k in ['status', 'source_sha256', 'native', 'tests', 'elapsed_seconds']}), flush=True)
    return 0 if passed else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        (ROOT / 'failure.txt').write_text(traceback.format_exc())
        raise
