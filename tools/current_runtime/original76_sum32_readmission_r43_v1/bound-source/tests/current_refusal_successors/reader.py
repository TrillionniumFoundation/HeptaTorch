"""Physical strict-reference readback for fourteen original current unary and factory controls."""
import hashlib
import json
from pathlib import Path
import stat
import pinned_reference_custody as custody
from current_refusal_successors.cases import CASES, CASE_SHA256, LOCATOR, PACKAGE_FILES, producer_files, DTYPES, WIDTHS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROLE = 'tests/current_refusal_successors/reference.py'
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def read_reference(directory, execution, inputs):
    directory, execution = Path(directory), Path(execution)
    raw = inputs.bind(directory / 'report.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.original35.current-refusal-successor-reference.v1'
        and report['status'] == 'OBSERVED_EXPLICIT_CURRENT_REFUSAL_SUCCESSORS14'
        and report['expected_cases'] == report['cases'] == len(report['rows']) == 14
        and report['case_sha256'] == CASE_SHA256 and report['failures'] == []
        and report['Torch_executed'] is True
        and report['native_executed'] is report['compiler_executed'] is report['host_expected_values_computed'] is False
        and report['production_oracle_qualified'] is report['inputs_unchanged'] is report['rng_unchanged'] is True
        and report['allow_unverified_local'] is False and report['reference_observations_only'] is True
        and report['cpu_capability'] == 'AVX2' and report['torch_threads'] == 1
        and report['requested_cpu_capability'] == report['cpu_environment'] == 'avx2'
        and report['original405_and776_cases_modified'] is report['old_unary_refusals_all_passed'] is False
        and report['original405_and776_control_positions_retained'] is True
        and report['full_project_status'] == 'HOLD' and report['full_pytorch_rewrite_complete'] is False,
        'fourteen actual strict current-success observations without credit for obsolete refusals')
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
                'source_unchanged', 'source_released', 'result_released', 'rng_unchanged', 'gradient_is_none'))
            and row['host_expected_values_computed'] is row['old_refusal_credited'] is False
            and row['after_source_release'] == row['result'],
            'literal original request and actual independent ownership/lifetime outcome')
        for role,value in (("input",row["input"]),("result",row["result"]),
                           ("after_source_release",row["after_source_release"])):
            width=WIDTHS[spec["native_dtype"]]
            need(value["dtype"]==DTYPES[spec["native_dtype"]]
                and value["shape"]==[2] and value["strides"]==[1] and value["element_size"]==width
                and value["numel"]==2 and value["storage_bytes"]==2*width and value["storage_offset"]==0
                and value["version"]==0 and value["is_leaf"] is True
                and value["requires_grad"] is (role!="input" and spec["kind"]=="factory")
                and value["history_present"] is value["retains_grad"] is value["is_view"] is False,
                "complete literal two-element unary/factory Torch metadata")
            need(len(blob(value["logical"]))==len(blob(value["storage"]))==2*width,
                "every source/result bit retained")
        literal=b"".join(word.to_bytes(WIDTHS[spec["native_dtype"]],"little")for word in spec["input"]["words"])
        need(blob(row["input"]["logical"])==blob(row["input"]["storage"])==literal,
             "all literal original input bytes unchanged")
        if spec["kind"]=="factory":
            need(blob(row["result"]["logical"])==blob(row["result"]["storage"])==literal,
                 "requires flag changes no literal factory input bits")
    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof, case_sha256=CASE_SHA256)

def read_locator(repository, inputs):
    need(Path(repository).resolve(strict=True) == ROOT, 'actual companion source repository')
    for name in PACKAGE_FILES:
        inputs.bind(HERE / name)
    raw = inputs.bind(ROOT / LOCATOR)
    locator = json.loads(raw)
    need(locator['schema'] == 'heptatorch.original35.current-refusal-successor-reference-locator.v1'
        and locator['status'] == 'OBSERVED_STRICT_CURRENT_SUCCESSOR_REFERENCE14_ONLY'
        and locator['cases'] == 14 and locator['case_sha256'] == CASE_SHA256
        and locator['native_execution_performed'] is False,
        'explicit strict companion reference without native credit')
    execution = Path(locator['reference_execution']).resolve(strict=True)
    reference = read_reference(Path(locator['reference_directory']).resolve(strict=True), execution, inputs)
    need(reference['report_sha256'] == locator['reference_sha256']
        and sha(inputs.bind(execution / 'process.json')) == locator['process_sha256']
        and sha(inputs.bind(HERE / 'run.py')) == locator['runner_sha256'],
        'actual reference, supervisor and completed process binding')
    return dict(reference, locator=locator, locator_sha256=sha(raw))
