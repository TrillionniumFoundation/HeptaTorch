"""Collect one new finite Torch reference and the unchanged 4fac native baseline."""
import fcntl, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PARENT = Path('/var/tmp/HeptaTorch-compatibility-scalar-reduction-view-ad-v1/successor-v4')
PYTORCH = Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12')
IMAGE_SHA = '4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef'


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def main():
    actual = ROOT / 'baseline-v1'
    actual.mkdir()
    wrapper = ROOT / 'source/execute_command.py'
    before_wrapper = wrapper.read_bytes()
    assert hashlib.sha256(before_wrapper).hexdigest() == 'd7e802fcae29fa6adc3826a7c70aa175ee3a70211fc3dee35676694452cdcfc3'
    stages = []
    def run(name, command):
        command = [str(v) for v in command]
        outer = [sys.executable, '-I', '-S', '-B', str(wrapper), '--output', str(actual / (name + '-process')),
                 '--cwd', str(ROOT), '--timeout', '300', '--'] + command
        result = subprocess.run(outer, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=345)
        (actual / (name + '.controller.stdout.bin')).write_bytes(result.stdout)
        (actual / (name + '.controller.stderr.bin')).write_bytes(result.stderr)
        terminal = json.loads((actual / (name + '-process/terminal.json')).read_bytes())
        stages.append(dict(name=name, controller_exit=result.returncode, terminal=terminal))
        (actual / 'stages.json').write_bytes(encoded(stages))
        print(json.dumps(dict(name=name, exit_code=terminal['exit_code'], timed_out=terminal['timed_out'])), flush=True)
        assert not terminal['timed_out'] and terminal['all_inputs_unchanged']
        return result.returncode
    lock_path = Path('/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock')
    with lock_path.open('a+b') as lock:
        os.chmod(lock_path, 0o600)
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        oracle_exit = run('torch', [PYTORCH, '-I', '-B', ROOT / 'source/oracle.py', '--matrix', ROOT / 'frozen-matrix.json', '--output', actual / 'torch'])
    native_exit = run('native', [sys.executable, '-I', '-S', '-B', ROOT / 'source/run_layout.py',
        '--binary', PARENT / 'actual-v1/native-first-v1/heptatorch', '--sha256', IMAGE_SHA,
        '--bindings', PARENT / 'inputs/frozen/bindings/python', '--output', actual / 'native'])
    reports = {name: json.loads((actual / name / 'report.json').read_bytes()) for name in ['torch', 'native']}
    assert wrapper.read_bytes() == before_wrapper
    report = dict(status='COMPLETE_BASELINE_OBSERVATION', oracle_exit=oracle_exit, native_exit=native_exit,
                  tests={k: {x: v[x] for x in ['status', 'passed', 'total']} for k, v in reports.items()},
                  stages=stages, parent_native_sha256=IMAGE_SHA, source33_qualified=False,
                  original35_qualified=False, default_qualified=False)
    (ROOT / 'baseline-report.json').write_bytes(encoded(report))
    print(json.dumps({k: report[k] for k in ['status', 'tests']}), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
