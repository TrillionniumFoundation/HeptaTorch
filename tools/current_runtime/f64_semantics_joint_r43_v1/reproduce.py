"""Cold-build and qualify R43 using external pinned basis, tools, and client.

Only --output receives generated source, native objects, and wire traces.
Use a fresh directory on a temporary filesystem for these large outputs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


CAPSULE = Path('tools/current_runtime/f64_semantics_joint_r43_v1')
TESTS = Path('tests/f64_semantics_r43_v1')
PINS = {
    str(CAPSULE/'apply.py'): '091f909be06f08b38e503eccf5f7b4f1bec2a39b6e97b0de8f90fa4a70489b93',
    str(CAPSULE/'PATCH.json'): '581eaea7d55bc4edada9792112cfcab4ba6737d1bc4d98e46899c7baf6c950ae',
    str(TESTS/'run.py'): 'f5894ba3b5ec5f6e18ccb549e272be58bf43cdc388bb5dd7afa17e0807fedacb',
    str(TESTS/'replay.py'): 'b70bfaa2afdf48452b133bc9455d0f4cb5187d719a2290b43480e422aa3d40e7',
    str(TESTS/'review_negative.py'): 'eea0e063d2271dad9288af56ccadb0cd559445e2b6b3bff139bf76e73a04a4c4',
}
COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
CLIENT = '7a2877d4d42a3705dbaf8941bcf7414dd308d255b8d0c17cf6dd8105dc4efd42'
RUNTIME = 'ce67640feb156c07eff9fa85cb387e7367a8db0b065df88599df9a1f2ee8f05f'
NATIVE = '3cd48766af971c6496119759c8ed270dd2589ac7ae01dfc8696fe5d5c0abec9e'
OPS = ('add_self', 'add', 'scalar_add', 'sub', 'mul', 'div', 'neg', 'square', 'abs', 'mul_self')
NEGATIVE_CASES = ('shape_add', 'shape_sub', 'shape_mul', 'shape_div', 'stale_add', 'stale_neg',
                  'unsupported_binary', 'unsupported_unary', 'rollback_add_then_shape',
                  'rollback_neg_then_stale', 'rollback_add_then_unsupported', 'malformed_application_disabled')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()


def pin(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), 'symlink input: ' + str(path))
    require(path.is_file(), 'regular input required: ' + str(path))
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def load(path):
    return json.loads(path.read_text())


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            'use unoptimized python3 -I -S -B')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('repo', 'basis', 'compiler', 'linker', 'client', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    for name, path in vars(args).items():
        require(path.is_absolute() and path == path.resolve(), 'absolute normalized --' + name + ' required')
        require(not any(p.is_symlink() for p in (path, *path.parents)), 'symlink --' + name)
    require(not args.output.exists(), 'output must be absent')
    for path in (args.repo, args.basis, args.client, args.compiler, args.linker):
        require(args.output != path and args.output not in path.parents and path not in args.output.parents,
                'output must be disjoint from inputs')
    inputs = {str(Path(__file__).absolute()): pin(Path(__file__).absolute())}
    for relative, expected in PINS.items():
        path = args.repo/relative
        inputs[str(path)] = pin(path)
        require(inputs[str(path)]['sha256'] == expected, 'pinned repository input: ' + relative)
    for path, expected in ((args.compiler, COMPILER), (args.linker, LINKER)):
        inputs[str(path)] = pin(path)
        require(inputs[str(path)]['sha256'] == expected, 'pinned tool: ' + str(path))
    client = {str(path.relative_to(args.client/'heptatorch')): pin(path)
              for path in sorted((args.client/'heptatorch').rglob('*.py'))}
    require(len(client) == 14 and hashlib.sha256(encoded(client)).hexdigest() == CLIENT,
            'exact qualified fourteen-module client required')
    inputs.update({str(args.client/'heptatorch'/name): identity for name, identity in client.items()})
    patch = load(args.repo/CAPSULE/'PATCH.json')
    require(patch['expected_runtime_sha256'] == RUNTIME and patch['expected_native_sha256'] == NATIVE,
            'fixed complete runtime and native image required')
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    report = {'schema': 'heptatorch.f64-semantics-joint.reproduce.r43.v1', 'status': 'RUNNING',
              'inputs': inputs, 'stages': [], 'expected_native_sha256': NATIVE,
              'legacy_suites_executed': False, 'torch_executed': False, 'full_pytorch_rewrite_complete': False}

    def save():
        temporary = args.output/'reproduction.json.tmp'
        temporary.write_bytes(encoded(report))
        temporary.replace(args.output/'reproduction.json')

    def run(name, script, *arguments):
        command = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
        stage = {'name': name, 'command': command, 'status': 'RUNNING'}
        report['stages'].append(stage)
        save()
        started = time.monotonic()
        stdout, stderr = args.output/(name+'.stdout'), args.output/(name+'.stderr')
        with stdout.open('xb') as out, stderr.open('xb') as err:
            process = subprocess.run(command, stdout=out, stderr=err, cwd=args.output,
                                     env={'PATH': os.defpath}, timeout=900)
        stage.update(exit_code=process.returncode, elapsed_seconds=time.monotonic()-started,
                     stdout=pin(stdout), stderr=pin(stderr), status='PASS' if process.returncode == 0 else 'FAIL')
        save()
        require(process.returncode == 0, 'reproduction stage failed: ' + name)

    save()
    try:
        source, native = args.output/'source', args.output/'native'
        run('apply', args.repo/CAPSULE/'apply.py', '--basis', args.basis, '--output', source)
        applied = load(source/'apply-report.json')
        require(applied['status'] == 'PASS_SOURCE_ONLY' and len(applied['outputs']) == 46
                and applied['complete_runtime_inverse'] and applied['complete_unit_inverses'] == 42,
                'complete source composition and inverses')
        run('build', source/'tools/current_runtime/build.py',
            '--manifest', source/'tools/current_runtime/source/manifest.json',
            '--source-root', source/'tools/current_runtime/source',
            '--compiler', args.compiler, '--linker', args.linker, '--output', native)
        built = load(native/'build.json')
        require(built['status'] == 'PASS_NATIVE_BUILD_ONLY' and built['native_sha256'] == NATIVE,
                'cold build must reproduce the expected native image')
        binary = native/'heptatorch'
        require(pin(binary)['sha256'] == NATIVE, 'actual executable identity')
        common = ('--client', args.client, '--binary', binary, '--sha256', NATIVE)
        observations = args.output/'lowrank100'
        run('lowrank100', args.repo/TESTS/'run.py', *common, '--ops', ','.join(OPS), '--output', observations)
        lowrank = load(observations/'report.json')
        expected = {(operation, rank, enabled) for operation in OPS for rank in range(5) for enabled in (False, True)}
        actual = {(row['case']['operation'], row['case']['rank'], row['case']['enabled']) for row in lowrank['cases']}
        require(lowrank['status'] == 'PASS' and lowrank['passed'] == lowrank['total'] == len(lowrank['cases']) == 100
                and actual == expected and all(row['status'] == 'PASS' for row in lowrank['cases'])
                and lowrank['frames'] > 0, 'all one hundred fixed functional cases must pass')
        run('replay100', args.repo/TESTS/'replay.py', *common, '--observations', observations,
            '--output', args.output/'replay100')
        replayed = load(args.output/'replay100/report.json')
        require(replayed['status'] == 'PASS' and replayed['sessions'] == len(replayed['cases']) == 100
                and replayed['frames'] == lowrank['frames']
                and {row['case'] for row in replayed['cases']} == {row['case']['id'] for row in lowrank['cases']},
                'all one hundred complete sessions must replay exactly')
        run('negative12', args.repo/TESTS/'review_negative.py', *common, '--output', args.output/'negative12')
        negative = load(args.output/'negative12/report.json')
        require(negative['status'] == 'PASS' and negative['passed'] == len(negative['cases']) == 12
                and {row['case'] for row in negative['cases']} == set(NEGATIVE_CASES)
                and all(row['status'] == 'PASS' for row in negative['cases'])
                and negative['atomic_rollback_allocation_controls'] and negative['restored_mode_backward'],
                'all twelve refusal and atomic rollback cases must pass')
        for path, identity in applied['accepted_inputs'].items():
            require(pin(Path(path)) == identity, 'source input changed: ' + path)
        require(inputs == {path: pin(Path(path)) for path in inputs}, 'all external inputs unchanged')
        require(pin(binary)['sha256'] == NATIVE, 'image unchanged after qualification')
        report.update(status='PASS', native=pin(binary), functional_cases=100, replay_sessions=100,
                      replay_frames=replayed['frames'], negative_cases=12, negative_frames=negative['frames'])
        save()
        print(json.dumps({key: report[key] for key in ('status', 'functional_cases', 'replay_sessions',
                         'replay_frames', 'negative_cases', 'negative_frames')}, sort_keys=True))
    except BaseException as error:
        report.update(status='FAIL', error={'type': type(error).__name__, 'message': str(error)})
        save()
        raise


if __name__ == '__main__':
    main()
