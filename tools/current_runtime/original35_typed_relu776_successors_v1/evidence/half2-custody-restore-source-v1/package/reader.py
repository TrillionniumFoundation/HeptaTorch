#!/usr/bin/env python3
"""Strict full readback for both original Half requires-grad factory controls."""
import hashlib
import json
from pathlib import Path
import stat

HERE = Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/actual-v1/candidate/tests/original35_half_grad_factory_control")
ROOT = HERE.parents[1]
PRODUCER_ROOT = Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate")
ROLE = 'tests/original35_half_grad_factory_control/reference.py'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
import pinned_reference_custody as custody
from original35_half_grad_factory_control.cases import CASES, CASE_SHA256, LOCATOR

PACKAGE_FILES=("__init__.py","cases.py","reference.py","reader.py","run.py","basis/reference.py","basis/reader.py","basis/run.py","native.py","source-contract.json","check_source.py","derivation.json","basis/f64-factory-cases.py","basis/f64-factory-source-contract.json","basis/numeric-predicates-native.py","basis/typed-relu-controls.py","basis/half_neg/cases.py","basis/half_neg/run.py","basis/half_neg/reference.py","basis/wide_neg/cases.py","basis/wide_neg/run.py","basis/wide_neg/reference.py","README.md","source-lock.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def read_reference(directory, execution, inputs):
    directory, execution = Path(directory), Path(execution)
    raw = inputs.bind(directory / 'report.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.original35.half-grad-factory-reference.v1'
        and report['status'] == 'OBSERVED_EXPLICIT_HALF_GRAD_FACTORY_SUCCESSORS2'
        and report['expected_cases'] == report['cases'] == len(report['rows']) == 2
        and report['case_sha256'] == CASE_SHA256
        and report['failures'] == [] and report['Torch_executed'] is True
        and report['native_executed'] is report['compiler_executed'] is report['host_expected_values_computed'] is False
        and report['production_oracle_qualified'] is report['inputs_unchanged'] is report['rng_unchanged'] is True
        and report['allow_unverified_local'] is False and report['reference_observations_only'] is True
        and report['cpu_capability'] == 'AVX2' and report['torch_threads'] == 1
        and report['requested_cpu_capability'] == report['cpu_environment'] == 'avx2'
        and report['original_F64_cases_modified'] is report['original_nineteen_refusals_all_passed'] is False
        and report['full_project_status'] == 'HOLD' and report['full_pytorch_rewrite_complete'] is False,
        'two independently executed strict reference successors, with no old refusal credit')
    proof = custody.read(ROOT, directory, execution, report, inputs.bind, ROLE, allow=False)
    need(proof['original_eleven_checks_recomputed_from_raw_inputs'] is True,
         'all original eleven wheel provenance predicates remain mandatory')
    files=[HERE/'reference.py',HERE/'__init__.py',HERE/'cases.py',
        ROOT/'tests/numeric_predicates/reference.py',ROOT/'tests/numeric_predicates/cases.py',
        ROOT/'tests/numeric_predicates/__init__.py',ROOT/'tests/pytorch_oracle.py',
        ROOT/'compatibility/pytorch-oracle-lock.json',ROOT/'compatibility/upstream-lock.json',
        ROOT/'build/pytorch-install.json',ROOT/'build/pytorch-reference-support-install.json',
        ROOT/'tests/pinned_reference_custody.py',ROOT/'compatibility/pytorch-reference-requirements.txt',
        Path(report['actual_process']['python']['path'])]
    files+=custody.source_files(ROOT)
    producer_inputs = {}
    for candidate in files:
        current = Path(candidate).resolve(strict=True)
        original = PRODUCER_ROOT/current.relative_to(ROOT) if current.is_relative_to(ROOT) else current
        need(str(original) not in producer_inputs, 'one-to-one full original source role mapping')
        producer_inputs[str(original)] = current
    need(len(producer_inputs)==len(files) and set(report['inputs'])==set(producer_inputs),
         'complete exact independent producer source, interpreter and installation inventory')
    current_input_binding = []
    for spelling, item in report['inputs'].items():
        path = producer_inputs[spelling]
        bound = inputs.bind(path, item['sha256'])
        need(item == dict(path=spelling, bytes=len(bound), sha256=sha(bound), mode=stat.S_IMODE(path.stat().st_mode)),
             'complete companion reference input identity and mode')
        value=path.lstat()
        current_input_binding.append(dict(original=item,current_path=str(path),
            bytes=len(bound),sha256=sha(bound),mode=stat.S_IMODE(value.st_mode),
            current_physical=[value.st_dev,value.st_ino,value.st_size,stat.S_IMODE(value.st_mode),
                              value.st_mtime_ns,value.st_ctime_ns,value.st_nlink]))

    def blob(item):
        need(set(item) == {'path', 'bytes', 'sha256'} and item['path'] == 'blobs/' + item['sha256'] + '.bin',
             'fixed content-addressed complete Torch bytes')
        raw = inputs.bind(directory / item['path'], item['sha256'])
        need(len(raw) == item['bytes'], 'complete independently observed byte extent')
        return raw

    need(len(CASES) == 2, 'two separately declared original Half control slots')
    for index, (spec, row) in enumerate(zip(CASES, report['rows'])):
        need(all(row[key] == value for key, value in spec.items()), 'every unchanged original request field')
        need(row == json.loads(inputs.bind(directory / ('case%d.json' % index)))
             and row['Torch_accepted'] is row['all_public_handles_released'] is True
             and row['host_expected_values_computed'] is False,
             'complete independently observed constructor and release')
        labels = ['base', 'release-public-root']
        public = [{'root'}, set()]
        liveness = [{'root': True}, {'root': False}]
        need(len(row['stages']) == 2, 'both object creation and actual release')
        for at, stage in enumerate(row['stages']):
            need(set(stage) == {'label', 'tensors', 'aliases', 'gradient_is_none', 'actual_Torch_Tensor_liveness'}
                 and stage['label'] == labels[at]
                 and set(stage['tensors']) == set(stage['aliases']) == set(stage['gradient_is_none']) == public[at]
                 and stage['actual_Torch_Tensor_liveness'] == liveness[at],
                 'all true weak Tensor lifetimes and public capabilities')
            for name, value in stage['tensors'].items():
                need(value['dtype'] == {5:'torch.float16', 6:'torch.bfloat16'}[spec['native_dtype']]
                     and value['element_size'] == 2
                     and value['shape'] == [2] and value['strides'] == [1] and value['numel'] == 2
                     and value['storage_offset'] == 0 and value['storage_bytes'] == 4 and value['version'] == 0
                     and value['requires_grad'] is value['is_leaf'] is True
                     and value['is_view'] is value['history_present'] is value['retains_grad'] is False
                     and stage['gradient_is_none'][name] is True,
                     'actual requires-grad leaf with no history, gradient, alias or retain flag')
                need(blob(value['logical']) == blob(value['storage']) == bytes.fromhex(spec['factory']['raw_hex']),
                     'every literal original Half input bit including negative zero observed from real Torch')
                need(stage['aliases'][name] == dict(shared_original_storage=True, original_root_base=True),
                     'true independent root Storage and Tensor identity')
    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof, case_sha256=CASE_SHA256,
                current_input_binding=current_input_binding,original_report_and_all_physical_custody_records_unchanged=True)



def read_locator(repository,inputs):
    need(Path(repository).resolve(strict=True)==ROOT,'actual current companion repository')
    for name in PACKAGE_FILES:inputs.bind(HERE/name)
    locator_path=ROOT/LOCATOR
    raw=inputs.bind(locator_path);locator=json.loads(raw)
    need(locator['schema']=='heptatorch.original35.half-grad-factory-reference-locator.v1'
        and locator['status']=='OBSERVED_STRICT_HALF_GRAD_FACTORY_CONTROLS2_ONLY'
        and locator['cases']==2 and locator['case_sha256']==CASE_SHA256
        and locator['native_execution_performed'] is False,
        'explicit independent two-case reference locator without native qualification')
    directory=Path(locator['reference_directory']).resolve(strict=True)
    execution=Path(locator['reference_execution']).resolve(strict=True)
    reference=read_reference(directory,execution,inputs)
    need(reference['report_sha256']==locator['reference_sha256']
        and sha(inputs.bind(execution/'process.json'))==locator['process_sha256']
        and sha(inputs.bind(HERE/'run.py'))==locator['runner_sha256'],
        'same complete actual reference, supervising run script and terminal process')
    return dict(reference,locator_sha256=sha(raw),locator=locator)
