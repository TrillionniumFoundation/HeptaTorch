#!/usr/bin/env python3
"""Drive the sealed combined suite; retain every failed stage and original stream."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback
from types import SimpleNamespace

ROOT = Path('/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch')
HERE = ROOT / 'tools/current_runtime/integrated_activation1052'
BASE = ROOT.parent / 'integrated-activation1052'
PAIR = BASE / 'two-cold-v2'
POOL = ROOT.parent / 'oracle-replicas/parallel-v1'
SUITE = BASE / 'component-qualification-v2'
LOGS = BASE / 'qualification-orchestration-v3'
CORE = [sys.executable, '-I', '-S', '-B']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def dump(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def load(path, name, expected):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, 'exact frozen controller dependency')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def preflight_control():
    """Use the original full pre-spawn prefix and original component admit body."""
    directory = BASE / 'prespawn-custody-control-v2'
    directory.mkdir()
    pinned = json.loads((HERE / 'component-observers.json').read_bytes())
    path = ROOT / 'tools/current_runtime/activation_matrix_execution/run.py'
    raw = path.read_bytes()
    runner = load(path, 'combined_original_supervisor_prespawn_control', pinned['shared_execution']['run.py'])
    text = raw.decode()
    run = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == 'run']
    need(len(run) == 1, 'one complete unchanged original supervisor')
    run = run[0]
    cut = [node for node in run.body if isinstance(node, ast.Assign)
           and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'worker']
    need(len(cut) == 1 and isinstance(cut[0].value, ast.Call)
         and isinstance(cut[0].value.func, ast.Name) and cut[0].value.func.id == 'process',
         'stop exactly before the original subprocess launch')
    lines = text.splitlines(keepends=True)
    original = ast.get_source_segment(text, run)
    prefix = ''.join(lines[run.lineno - 1:cut[0].lineno - 1])
    need(original.startswith(prefix), 'every byte of the complete pre-spawn control path')
    replacement = 'def source_only_preflight(args):'
    tail = '    return frozen\n'
    derived = prefix.replace('def run(args):', replacement, 1) + tail
    need(derived.count(replacement) == 1 and derived.endswith(tail)
         and derived[:-len(tail)].replace(replacement, 'def run(args):', 1) == prefix,
         'complete source-only prefix inverse')
    (directory / 'complete-original-supervisor-run.py').write_text(original + '\n')
    (directory / 'executed-source-only-prefix.py').write_text(derived)
    proof = dict(original_supervisor_sha256=hashlib.sha256(raw).hexdigest(),
        original_complete_run_sha256=hashlib.sha256(original.encode()).hexdigest(),
        original_prespawn_prefix_sha256=hashlib.sha256(prefix.encode()).hexdigest(),
        executed_prefix_sha256=hashlib.sha256(derived.encode()).hexdigest(),
        entire_original_prefix_unchanged_except_function_name=True,
        complete_original_run_recoverable_from_prefix_and_omitted_tail=True,
        omitted_postspawn_tail=original[len(prefix):], original_native_launch_executed=False)
    dump(directory / 'prefix-derivation.json', proof)
    namespace = dict(runner.__dict__)
    exec(compile(derived, str(directory / 'executed-source-only-prefix.py'), 'exec', dont_inherit=True, optimize=0), namespace)
    spec_path = SUITE / 'specs/softsign-main.json'
    spec = json.loads(spec_path.read_bytes())
    original_output = Path(spec['argv'][spec['argv'].index('--output') + 1]).parent
    # The supervisor validates this exact destination; use a distinct test spec
    # that changes only output/cache paths and keeps every source/build role.
    target = directory / 'supervisor'
    tested = json.loads(json.dumps(spec))
    index = tested['argv'].index('--output') + 1
    tested['argv'][index] = str(target / 'qualification')
    tested['environment']['TORCHINDUCTOR_CACHE_DIR'] = str(target / 'qualification/torchinductor-cache')
    control_spec = directory / 'source-control-spec.json'
    dump(control_spec, tested)
    old = json.loads(json.dumps(tested))
    old['argv'][index] = str(original_output / 'qualification')
    old['environment']['TORCHINDUCTOR_CACHE_DIR'] = str(original_output / 'qualification/torchinductor-cache')
    need(old == spec, 'only separate source-control destinations changed')
    frozen = namespace['source_only_preflight'](SimpleNamespace(output=target, spec=control_spec,
        expected_spec_sha256=sha(control_spec), expected_supervisor_sha256=pinned['shared_execution']['run.py']))
    qualifier_path = ROOT / tested['qualifier']['path']
    gate = load(qualifier_path, 'combined_source_only_complete_original_softsign_admit', tested['qualifier']['sha256'])
    first, second = tested['builds']
    gate.admit(SimpleNamespace(output=target / 'qualification', build=Path(first['directory']),
        second_build=Path(second['directory']), expected_first_build_sha256=first['sha256'],
        expected_second_build_sha256=second['sha256'], expected_qualifier_sha256=tested['qualifier']['sha256'],
        oracle_lock=POOL / 'strict-oracle.lock'))
    binding = runner.bind_child_sources(target / 'qualification', frozen)
    need(binding['all_child_inputs_prebound'] is True and 'torch' not in sys.modules,
         'the exact original pre-spawn/source-binding gate accepts every complete component input')
    runner.recheck(target, frozen)
    dump(directory / 'report.json', dict(status='PASS_ORIGINAL_PRESPAWN_AND_COMPLETE_CHILD_SOURCE_BINDING_ONLY',
        binding=binding, frozen_inputs=len(frozen), source_callback=tested['source_callback'],
        actual={key:tested[key] for key in ('source_sha256','native_sha256','functions')},
        original_prefix=proof, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(stage='original-prespawn-source-control', status='PASS_SOURCE_ONLY',
                         complete_child_files=binding['child_source_files'])), flush=True)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12), 'actual isolated CPython3.12 controller')
    need(Path(sys.executable).absolute() == POOL / 'oracle/bin/python', 'the matching isolated reference pool')
    old_probe = (HERE / 'probe_negative_fixture.py').read_bytes()
    actual_probe = (HERE / 'probe_negative_fixture_v2.py').read_bytes()
    before, after = b'owner_sha256=project.sha(before)', b'owner_sha256=project.sha(before["bytes"])'
    need(hashlib.sha256(old_probe).hexdigest() == 'd65e309910e04fcc1919323d1d40d69106224d64c57002c08fba3368849bce23'
         and hashlib.sha256(actual_probe).hexdigest() == 'd0eff4b778e01be06ab9114a5dd44f37fa1585af965e4cc36a651c60278160e1'
         and old_probe.count(before) == actual_probe.count(after) == 1
         and actual_probe.replace(after, before, 1) == old_probe,
         'only the exact raw Owner summary argument is corrected; all request and rollback bytes are retained')
    need(sha(HERE / 'negative-fixture-derivation-v2.json') == '6bcaa12af803f3472c900cc099250e43610e4e4e104b7fee8394b7b00d28f386',
         'complete explicit Owner-summary source inverse and original failed attempt record')
    LOGS.mkdir()
    (LOGS / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    stages = []

    def stage(name, argv):
        argv = [str(value) for value in argv]
        print(json.dumps(dict(stage=name, status='RUNNING')), flush=True)
        dump(LOGS / (name + '.intent.json'), dict(argv=argv, cwd=str(ROOT), started=False))
        stdout, stderr = LOGS / (name + '.stdout'), LOGS / (name + '.stderr')
        start = time.monotonic()
        with stdout.open('xb') as out, stderr.open('xb') as err:
            result = subprocess.run(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err, check=False)
        record = dict(stage=name, argv=argv, exit_code=result.returncode, seconds=time.monotonic()-start,
            stdout_EOF=True, stderr_EOF=True, stdout_sha256=sha(stdout), stderr_sha256=sha(stderr))
        dump(LOGS / (name + '.process.json'), record)
        stages.append(record)
        print(json.dumps(record), flush=True)
        need(result.returncode == 0, 'actual complete qualification stage failed: ' + name)

    try:
        cold = json.loads((PAIR / 'report.json').read_bytes())
        need(cold['status'] == 'PASS_TWO_COLD_BUILDS_ONLY' and cold['functions'] == 1052
             and cold['source_sha256'] == '6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf',
             'the complete fresh actual combined cold pair must pass before any qualification')
        first, second = PAIR / 'native-1', PAIR / 'native-2'
        pair_args = ['--build', first, '--second-build', second,
            '--expected-first-build-sha256', cold['build_sha256'][0],
            '--expected-second-build-sha256', cold['build_sha256'][1]]
        native = BASE / 'negative-fixture-v2'
        reader = BASE / 'negative-fixture-readback-v2'
        contract = sha(HERE / 'qualification-contract.json')
        need(contract == '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e'
             and sha(native / 'report.json') == '4c16cb19f1d963708b4012e78f776b51eee0d0bcebe260484859f17ad46a89c6'
             and sha(reader / 'report.json') == 'b7dc80ac11732360debd16e8528248bf0d0a2b50a213a50bd55b61c78e1ea2bf',
             'completed native refusal, pure physical replay and frozen qualification remain byte-identical')
        prior = BASE / 'qualification-orchestration-v2'
        previous = []
        for completed in ('actual-unknown-op-and-rollback', 'physical-unknown-op-and-rollback', 'freeze-actual-qualification'):
            receipt = json.loads((prior / (completed + '.process.json')).read_bytes())
            need(receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and sha(prior / (completed + '.stdout')) == receipt['stdout_sha256']
                 and sha(prior / (completed + '.stderr')) == receipt['stderr_sha256'],
                 'each completed stage retains its successful exit and original full streams')
            previous.append(dict(stage=completed, receipt_sha256=sha(prior / (completed + '.process.json'))))
        dump(LOGS / 'previous-completed-stages.json', dict(stages=previous, qualification_contract_sha256=contract,
             native_probe_and_original_physical_readback_reexecuted=False, failed_writer_not_reclassified=True))
        stage('derive-all-original-observers', CORE + [HERE / 'write_observers_v2.py', '--expected-contract-sha256', contract])
        stage('all-original-observer-source-controls', CORE + [HERE / 'observer_controls.py',
            '--expected-contract-sha256', contract, '--output', BASE / 'observer-source-controls-v2.json'])
        stage('all-complete-execution-specs', CORE + [HERE / 'make_specs.py', '--expected-contract-sha256', contract,
            '--oracle-python', POOL / 'oracle/bin/python', '--oracle-lock', POOL / 'strict-oracle.lock',
            '--output', SUITE, '--timeout-seconds', '21600'])
        preflight_control()
        stage('all-original-component-gates-and-readback', CORE + [HERE / 'run_qualification.py',
            '--directory', SUITE, '--expected-specs-sha256', sha(SUITE / 'specs.json'),
            '--expected-contract-sha256', contract])
        dump(LOGS / 'report.json', dict(status='COMPLETE_SCOPED_COMPONENT_EXECUTION_AND_READBACK',
            stages=stages, component_report_sha256=sha(SUITE / 'report.json'),
            full_pytorch_rewrite_complete=False))
    except BaseException:
        dump(LOGS / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
            stages=stages, all_original_failures_retained=True, numerical_qualification_transferred=False))
        raise


if __name__ == '__main__':
    main()
