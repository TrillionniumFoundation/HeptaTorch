#!/usr/bin/env python3
"""Strict physical readback for the two added Half/BF16 control observations."""
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROLE = 'tests/f64_half_controls/reference.py'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
import pinned_reference_custody as custody
from f64_half_controls.cases import CASES, CASE_SHA256, LOCATOR

PACKAGE_FILES=('__init__.py','cases.py','reference.py','reader.py','native.py','owner.py','owner-derivation.json','run.py','source-contract.json')


def need(value, message):
    if not value:
        raise ValueError(message)


def read_reference(directory, execution, inputs):
    directory, execution = Path(directory), Path(execution)
    raw = inputs.bind(directory / 'report.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.canonical933.f64-packet-half-reference.v1'
        and report['status'] == 'OBSERVED_EXPLICIT_HALF_VIEW_SUCCESSORS2'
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
    need(set(report['inputs'])=={str(path.resolve(strict=True)) for path in files},
         'complete exact independent producer source, interpreter and installation inventory')
    for spelling, item in report['inputs'].items():
        path = Path(spelling)
        bound = inputs.bind(path, item['sha256'])
        need(item == dict(path=str(path), bytes=len(bound), sha256=sha(bound), mode=stat.S_IMODE(path.stat().st_mode)),
             'complete companion reference input identity and mode')

    def blob(item):
        need(set(item) == {'path', 'bytes', 'sha256'} and item['path'] == 'blobs/' + item['sha256'] + '.bin',
             'fixed content-addressed complete Torch bytes')
        raw = inputs.bind(directory / item['path'], item['sha256'])
        need(len(raw) == item['bytes'], 'complete independently observed byte extent')
        return raw

    for spec, dtype, row in zip(CASES, (5, 6), report['rows']):
        need(all(row[key] == value for key,value in spec.items()), 'all immutable two-case input fields')
        need(row == json.loads(inputs.bind(directory / ('dtype%d.json' % dtype)))
            and row['name'] == 'canonical800-refused-half-view-111-successor-dtype%d' % dtype
            and row['native_dtype'] == dtype and row['factory'] == dict(native_dtype=dtype, shape=[1], raw_hex='0000')
            and row['original_request'] == dict(opcode=111, shape=[1], strides=[1], offset=0)
            and row['mutation'] == dict(index=0, value=1.0, raw_word=0x3c00 if dtype == 5 else 0x3f80)
            and row['Torch_accepted'] is row['all_public_handles_released'] is True
            and row['host_expected_values_computed'] is False,
            'exact two unchanged original requests and explicit mutation witnesses')
        labels = ['base', 'view', 'write-through-view', 'release-public-root', 'release-view']
        public = [{'root'}, {'root', 'view'}, {'root', 'view'}, {'view'}, set()]
        liveness = [{'root': True}, {'root': True, 'view': True}, {'root': True, 'view': True},
                    {'root': True, 'view': True}, {'root': False, 'view': False}]
        need(len(row['stages']) == len(labels), 'all actual creation mutation and release stages')
        for at, stage in enumerate(row['stages']):
            need(set(stage) == {'label', 'tensors', 'aliases', 'actual_Torch_Tensor_liveness'}
                and stage['label'] == labels[at] and set(stage['tensors']) == set(stage['aliases']) == public[at]
                and stage['actual_Torch_Tensor_liveness'] == liveness[at],
                'exact actual Torch weak-root lifetimes and public capability census')
            for name, value in stage['tensors'].items():
                need(value['dtype'] == ('torch.float16' if dtype == 5 else 'torch.bfloat16')
                    and value['element_size'] == 2 and value['shape'] == value['strides'] == [1]
                    and value['numel'] == 1 and value['storage_offset'] == 0 and value['storage_bytes'] == 2
                    and value['version'] == int(at >= 2) and value['is_view'] is (name != 'root')
                    and value['requires_grad'] is value['history_present'] is value['retains_grad'] is False
                    and value['is_leaf'] is True,
                    'independently observed reduced dtype metadata and exact shared version')
                need(len(blob(value['logical'])) == len(blob(value['storage'])) == 2,
                     'complete Half/BF16 physical and logical words')
                need(stage['aliases'][name] == dict(shared_original_storage=True, original_root_base=True),
                     'actual Torch aliases retain the same true root and Storage')
    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=proof,case_sha256=CASE_SHA256)



def read_locator(repository,inputs):
    need(Path(repository).resolve(strict=True)==ROOT,'actual current companion repository')
    for name in PACKAGE_FILES:inputs.bind(HERE/name)
    locator_path=ROOT/LOCATOR
    raw=inputs.bind(locator_path);locator=json.loads(raw)
    need(locator['schema']=='heptatorch.canonical933.f64-half-reference-locator.v1'
        and locator['status']=='OBSERVED_STRICT_HALF_CONTROL_REFERENCE2_ONLY'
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
