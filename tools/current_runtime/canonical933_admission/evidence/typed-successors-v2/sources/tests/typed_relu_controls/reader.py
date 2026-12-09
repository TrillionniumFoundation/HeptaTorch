"""Physical strict-reference readback for ten named successful unary controls."""
import hashlib
import json
from pathlib import Path
import stat
import pinned_reference_custody as custody
from typed_relu_controls.cases import CASES, CASE_SHA256, LOCATOR, PACKAGE_FILES, producer_files

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROLE = 'tests/typed_relu_controls/reference.py'
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def read_reference(directory, execution, inputs):
    directory, execution = Path(directory), Path(execution)
    raw = inputs.bind(directory / 'report.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.canonical933.typed-unary-reference.v1'
        and report['status'] == 'OBSERVED_EXPLICIT_TYPED_UNARY_SUCCESSORS10'
        and report['expected_cases'] == report['cases'] == len(report['rows']) == 10
        and report['case_sha256'] == CASE_SHA256 and report['failures'] == []
        and report['Torch_executed'] is True
        and report['native_executed'] is report['compiler_executed'] is report['host_expected_values_computed'] is False
        and report['production_oracle_qualified'] is report['inputs_unchanged'] is report['rng_unchanged'] is True
        and report['allow_unverified_local'] is False and report['reference_observations_only'] is True
        and report['cpu_capability'] == 'AVX2' and report['torch_threads'] == 1
        and report['requested_cpu_capability'] == report['cpu_environment'] == 'avx2'
        and report['original776_cases_modified'] is report['old_unary_refusals_all_passed'] is False
        and report['original90_controls_retained'] is True
        and report['full_project_status'] == 'HOLD' and report['full_pytorch_rewrite_complete'] is False,
        'ten actual strict unary observations without credit for obsolete refusals')
    proof = custody.read(ROOT, directory, execution, report, inputs.bind, ROLE, allow=False)
    need(proof['original_eleven_checks_recomputed_from_raw_inputs'] is True,
        'all original eleven wheel checks remain mandatory')
    files = producer_files(ROOT, report['actual_process']['python']['path']) + custody.source_files(ROOT)
    need(set(report['inputs']) == {str(path.resolve(strict=True)) for path in files},
        'complete exact companion source, interpreter and installation inventory')
    for spelling, item in report['inputs'].items():
        path = Path(spelling)
        bound = inputs.bind(path, item['sha256'])
        need(item == dict(path=str(path), bytes=len(bound), sha256=sha(bound), mode=stat.S_IMODE(path.stat().st_mode)),
            'complete original reference input bytes and modes')

    def blob(item):
        need(set(item) == {'path', 'bytes', 'sha256'} and item['path'] == 'blobs/' + item['sha256'] + '.bin',
            'complete content-addressed actual Torch words')
        bound = inputs.bind(directory / item['path'], item['sha256'])
        need(len(bound) == item['bytes'], 'complete independently observed byte extent')
        return bound

    for index, (spec, row) in enumerate(zip(CASES, report['rows'])):
        need(row == json.loads(inputs.bind(directory / ('case-%02d.json' % index)))
            and row['index'] == index and row['spec'] == spec
            and all(row[key] is True for key in ('accepted', 'fresh_tensor', 'fresh_storage',
                'source_unchanged', 'source_released', 'result_released', 'rng_unchanged'))
            and row['host_expected_values_computed'] is False
            and row['after_source_release'] == row['result'],
            'literal original request and actual independent ownership/lifetime outcome')
        for value in (row['input'], row['result'], row['after_source_release']):
            need(value['dtype'] == ('torch.float16' if spec['native_dtype'] == 5 else 'torch.bfloat16')
                and value['shape'] == [2] and value['strides'] == [1] and value['element_size'] == 2
                and value['numel'] == 2 and value['storage_bytes'] == 4 and value['storage_offset'] == 0
                and value['version'] == 0 and value['is_leaf'] is True
                and value['requires_grad'] is value['history_present'] is value['retains_grad'] is value['is_view'] is False,
                'actual complete dense output metadata')
            need(len(blob(value['logical'])) == len(blob(value['storage'])) == 4,
                'all source and result words are retained')
    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof, case_sha256=CASE_SHA256)

def read_locator(repository, inputs):
    need(Path(repository).resolve(strict=True) == ROOT, 'actual companion source repository')
    for name in PACKAGE_FILES:
        inputs.bind(HERE / name)
    raw = inputs.bind(ROOT / LOCATOR)
    locator = json.loads(raw)
    need(locator['schema'] == 'heptatorch.canonical933.typed-unary-reference-locator.v1'
        and locator['status'] == 'OBSERVED_STRICT_TYPED_UNARY_REFERENCE10_ONLY'
        and locator['cases'] == 10 and locator['case_sha256'] == CASE_SHA256
        and locator['native_execution_performed'] is False,
        'explicit strict companion reference without native credit')
    execution = Path(locator['reference_execution']).resolve(strict=True)
    reference = read_reference(Path(locator['reference_directory']).resolve(strict=True), execution, inputs)
    need(reference['report_sha256'] == locator['reference_sha256']
        and sha(inputs.bind(execution / 'process.json')) == locator['process_sha256']
        and sha(inputs.bind(HERE / 'run.py')) == locator['runner_sha256'],
        'actual reference, supervisor and completed process binding')
    return dict(reference, locator=locator, locator_sha256=sha(raw))
