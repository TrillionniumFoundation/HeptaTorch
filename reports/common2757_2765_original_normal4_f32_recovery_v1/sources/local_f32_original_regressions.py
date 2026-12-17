#!/usr/bin/env python3
"""Run the unchanged original F32 reference/native/pure and both combined-image comparisons."""
import hashlib, importlib.util, json, sys
from pathlib import Path

OLD = Path('/workspace/scratch/d5c0a953b5f8')
ROOT = OLD / 'HeptaTorch'
OWN = Path('/tmp/heptatorch-gcd-c10d')
OUTPUT = Path('/dev/shm/heptatorch-common2757-regressions-c10d')
FRONTIER = Path('/tmp/heptatorch-native-frontier-c10d-v3')
spec = importlib.util.spec_from_file_location('local_original_f32_complete_supervisor', OWN / 'tests/current_runtime_process.py')
supervisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supervisor)
flags = [sys.executable, '-I', '-S', '-B']
reference = OUTPUT / 'fresh-reference8-original-root'
native, pure = OUTPUT / 'probe8-native', OUTPUT / 'probe8-pure'
gates = ROOT / 'tests/rankn_clone_leaf_overlap_v1'
common = ['--binary',str(OLD / 'clone-overlap2711-build-v1/native/heptatorch'),
    '--build-report',str(OLD / 'clone-overlap2711-build-v1/native/build.json'),
    '--parent-source',str(OLD / 'common2699-build-v1/aggregate.hepta'),
    '--parent-build-report',str(OLD / 'common2699-build-v1/native/build.json'),
    '--donor-parent-source',str(OLD / 'logical-not60026-source-v2/aggregate.hepta'),
    '--typed-build-report',str(OLD / 'common2678-build-v1/native/build.json'),
    '--common-build-report',str(OLD / 'common2671-build-v1/native/build.json'),
    '--reference',str(reference)]


def execute(name, argv, timeout):
    directory = OUTPUT / (name + '-process')
    directory.mkdir(exist_ok=False)
    (directory / 'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(ROOT),timeout_seconds=timeout),indent=2)+'\n')
    print(json.dumps(dict(stage=name,state='started')),flush=True)
    receipt = supervisor.execute(argv,directory,timeout,cwd=ROOT)
    (directory / 'terminal.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    assert receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes'] == 0
    assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
    print(json.dumps(dict(stage=name,state='passed')),flush=True)


def main():
    lock = ROOT / 'build/strict-oracle.lock'
    assert lock.is_file() and not lock.is_symlink() and lock.read_bytes() == b''
    execute('f32-reference-original-root',[*flags,str(gates / 'probe_reference.py'),
        '--python',str(OLD / 'torch-reference/bin/python'),'--output',str(reference)],300)
    execute('f32-original-native',[*flags,str(gates / 'probe_successor.py'),*common,'--output',str(native)],1200)
    report = json.loads((native / 'report.json').read_bytes())
    assert report['status'] == 'PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS'
    assert report['cases'] == 8 and report['sessions'] == 16 and report['backward_calls'] == 32
    digest = hashlib.sha256((native / 'report.json').read_bytes()).hexdigest()
    execute('f32-original-pure',[*flags,str(gates / 'probe_replay.py'),*common,
        '--execution',str(native),'--native-report-sha256',digest,'--output',str(pure)],1200)
    for label,name,pin in [('2757','common2757-build','27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a'),
                           ('2765','inline2765-build-v1','723fed5a9e2832d1fc6497b0d51dd205a212c0b5964d1f483e8e243663f104f0')]:
        binary = FRONTIER / name / 'native/heptatorch'
        assert hashlib.sha256(binary.read_bytes()).hexdigest() == pin
        execute('f32-'+label+'-differential',[*flags,str(OWN / 'tools/ci/common2748_typed_clone_merge_v1/differential.py'),
            '--source',str(native),'--parent-binary',str(OLD / 'clone-overlap2711-build-v1/native/heptatorch'),
            '--candidate-binary',str(binary),'--expected-sessions','16','--expected-frames',str(report['frames']),
            '--expected-witnesses',str(report['owner_observations']),'--output',str(OUTPUT / ('f32-'+label+'-native'))],1200)


if __name__ == '__main__':
    main()
