"""Unchanged complete original35 physical-report predicates on Bool2044."""
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from current_runtime_torch import FUNCTIONAL_SOURCE_SHA, FUNCTIONAL_SOURCE_BYTES, NUMPY_WARNING_SUFFIX
from source_bridge import SOURCE, IMAGE

def require(condition, rule):
    if not condition:
        raise ValueError(rule)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def complete_exit(receipt, expected_exit=0):
    require(receipt['started'] is True and receipt['exit_code'] == expected_exit
            and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
            and not receipt.get('forced_cleanup')
            and not receipt.get('timed_out') and not receipt.get('cleanup_errors')
            and not receipt.get('execution_error') and not receipt.get('error'),
            'complete actual runner exit and both stream EOFs')


def complete_runner(receipt, expected_exit=0):
    complete_exit(receipt, expected_exit)
    require(receipt['stderr_bytes'] == 0, 'actual runner stderr must be empty')


def current35_live_runner(receipt, directory, inputs):
    """Admit only empty stderr or the single observed fixed-wheel NumPy warning."""
    complete_exit(receipt)
    require(receipt.get('stderr_mirrored') is False, 'retain live-Torch stderr separately from the outer runner')
    observation_raw = inputs.bind(directory / 'torch-source.json')
    observation = json.loads(observation_raw)
    require(observation['schema'] == 'heptatorch.current-runtime.live-torch-source.v1'
            and observation['status'] == 'PASS_SOURCE_OBSERVATION_ONLY'
            and observation['before'] == observation['after'], 'complete actual fixed Torch source observation')
    require(isinstance(observation['cpu_capability'], str) and observation['cpu_capability']
            and observation['aten_cpu_capability_override'] is None,
            'record the actual CPU capability without overriding Torch dispatch')
    before = observation['before']
    require(before['sha256'] == FUNCTIONAL_SOURCE_SHA and before['bytes'] == FUNCTIONAL_SOURCE_BYTES
            and Path(before['path']).is_absolute()
            and Path(before['path']).as_posix().endswith('/torch/_subclasses/functional_tensor.py')
            and observation['actual_loaded']['torch._subclasses.functional_tensor'] == before['path']
            and observation['actual_loaded']['torch'] == observation['torch_init']
            and Path(observation['torch_init']).parent / '_subclasses/functional_tensor.py' == Path(before['path']),
            'warning is tied to the actually imported fixed Torch source')
    require(observation['python_executable'] == receipt['argv'][0]
            and str(Path(observation['python_executable']).resolve()) == observation['python_executable_resolved'],
            'source observation ran in the explicitly selected Torch interpreter')
    require(len(receipt['argv']) >= 7 and receipt['argv'][1] == '-B'
            and Path(receipt['argv'][2]).name == 'current_runtime_torch.py'
            and receipt['argv'][3:6] == ['--source-observation', str(directory / 'torch-source.json'), '--']
            and observation['target_argv'] == receipt['argv'][6:],
            'one exact unchanged reader invocation inside the observed interpreter')
    copy = observation['source_copy']
    require(copy['path'] == 'torch-functional_tensor.py' and copy['sha256'] == FUNCTIONAL_SOURCE_SHA
            and copy['bytes'] == FUNCTIONAL_SOURCE_BYTES and copy['mode'] == before['mode'],
            'complete original Torch warning-source evidence')
    raw_source = inputs.bind(directory / copy['path'], FUNCTIONAL_SOURCE_SHA)
    require(len(raw_source) == FUNCTIONAL_SOURCE_BYTES
            and ((directory / copy['path']).stat().st_mode & 0o7777) == before['mode'],
            'preserved Torch source bytes and mode')
    for stream in ('stdout', 'stderr'):
        raw = inputs.bind(directory / ('native_and_live_reference-execution/runner.' + stream),
                          receipt[stream + '_sha256'])
        require(len(raw) == receipt[stream + '_bytes'], 'complete actual live-Torch runner streams')
        if stream == 'stderr':
            expected = (before['path'] + NUMPY_WARNING_SUFFIX).encode()
            require(raw in (b'', expected), 'only one exact fixed-wheel NumPy-unavailable warning is admitted')
    return dict(source_observation=dict(path='torch-source.json', bytes=len(observation_raw),
                                      sha256=sha(observation_raw)),
                stderr_kind='EMPTY' if receipt['stderr_bytes'] == 0 else 'SINGLE_FIXED_TORCH_NUMPY_WARNING',
                stderr_bytes=receipt['stderr_bytes'], stderr_sha256=receipt['stderr_sha256'],
                original_stderr_retained=True, native_stderr_rule_unchanged=True,
                cpu_capability=observation['cpu_capability'], aten_cpu_capability_override=None,
                fixed_functional_source_sha256=FUNCTIONAL_SOURCE_SHA)


def qualify_current35(report, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.current-runtime.original35.v1'
            and report['status'] == 'PASS' and report['source_sha256'] == SOURCE
            and report['native_sha256'] == IMAGE and report['actual_build_sha256'] == build_sha,
            'complete same-image current35 qualification')
    require(report['native_executed'] is True and report['Torch_executed'] is True
            and report['all_inputs_unchanged'] is True and report['failures'] == [],
            'current35 actual native/live-Torch execution and custody')
    require(report['cases'] == 35 and report['frames'] == 6344 and report['compared_values'] == 2590274
            and report['oracle_provenance_checks'] == 11
            and report['preserved_explicit_state_version_differences'] == 283,
            'all original35 workload and explicitly recorded state differences')
    require(report['positive_controls'] == 4 and report['negative_controls'] == 18,
            'all original copied positive and negative controls')
    require(set(report['executions']) == {'native_and_live_reference', 'strict_report', 'copied_controls'},
            'all current35 execution stages required')
    for name, receipt in report['executions'].items():
        if name == 'native_and_live_reference':
            facts = current35_live_runner(receipt, directory, inputs)
            require(report['live_reference_stderr_admission'] == facts, 'repeat exact live-reference stderr admission')
        else:
            complete_runner(receipt)
    files = {}
    for name, row in report['reports'].items():
        raw = inputs.bind(directory / row['path'], row['sha256'])
        require(len(raw) == row['bytes'], 'current35 original report bytes')
        files[name] = json.loads(raw)
    require(set(files) == {'original', 'observer', 'strict', 'controls'}, 'all current35 original report bindings')
    original, observer, strict, controls = [files[k] for k in ('original', 'observer', 'strict', 'controls')]
    require(original['status'] == observer['status'] == 'PASS' and original['cases'] == len(original['rows']) == 35
            and original['failed_cases'] == 0 and all(row['status'] == 'PASS' for row in original['rows']),
            'all original35 native/Torch comparisons')
    require(original['native_executable_sha256'] == observer['profile']['native_sha256'] == IMAGE
            and observer['profile']['source_sha256'] == SOURCE
            and observer['cold_build_admission']['build_sha256'] == build_sha,
            'original35 source/image/cold-build identity')
    require(observer['all_original_EOF_and_post_close_Version_gates_executed'] is True
            and len(observer['observer_cases']) == 35
            and all(row['private_node_observer']['status'] == 'PASS'
                    and row['private_node_observer']['eof_exit_assertions_executed'] is True
                    and row['private_node_observer']['post_close_parameter_version_assertions_executed'] is True
                    for row in original['rows']), 'all original35 EOF/exit/Version assertions')
    require(strict['status'] == 'PASS_EXACT_ORIGINAL_AND_ADDITIVE_REPORT_BINDING'
            and strict['cases'] == 35 and strict['oracle_provenance_checks'] == 11
            and strict['original_report_sha256'] == report['reports']['original']['sha256']
            and strict['observer_report_sha256'] == report['reports']['observer']['sha256'],
            'frozen full strict report checker actually passed')
    require(controls['status'] == 'PASS_OBSERVER_CONTROLS_ONLY' and controls['failures'] == 0
            and controls['positive_cases'] == len(controls['positive_rows']) == 4
            and controls['negative_cases'] == len(controls['negative_rows']) == 18
            and controls['original_journals_unchanged'] is True and controls['observer_source_unchanged'] is True,
            'all copied controls and unmodified actual journals')
    require(all(row['status'] == 'PASS' for row in controls['positive_rows'])
            and len({row['case'] for row in controls['positive_rows']}) == 4
            and all(row['status'] == 'PASS_EXPECTED_REJECTION' and row['actual_rule'] == row['expected_rule']
                    for row in controls['negative_rows'])
            and len({row['case'] for row in controls['negative_rows']}) == 18,
            'each distinct positive and named negative control must pass')
    require(report['full_project_status'] == 'HOLD' and report['full_pytorch_rewrite_complete'] is False,
            'finite original35 qualification does not establish project closure')
    return dict(cases=35, frames=6344, compared_values=2590274,
                positive_controls=4, negative_controls=18, actual_Torch_reference=True,
                preserved_explicit_state_version_differences=283)
