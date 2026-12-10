#!/usr/bin/env python3
"""Read all original GELU observations and the complete independently frozen references."""
import json
from pathlib import Path

ORIGINAL_FILES = {
    'report.json': '407fa3fef3045f64313f6c25f61bb03a5ae483e3d2d435137f7e1eb9f8cfca47',
    'cases.json': 'f50308d04a4dfc66cc16160a1838eee55b71a1a02a9664f0275413fd3c777f11',
    'observations.json': '47cfc1f53f4083c4aaa95b0871dda1c83b0c1f509bf4a20ca1058e03c7b624a7',
}
COMPLETE_FILES = {
    'report.json': '5a99bf200b4c4e7a221f316d9dfc452a5b128c236e95544a9dc61fe42d2eccb0',
    'expected-main.jsonl': 'ef272c73b85d01f9bb4d29989c30cc2e9cbac6d0bb39b700c90909032c884c95',
    'lifecycle-reference.json': 'c94c9c687cdeef02830ea00835479619511f4cfe04f713dc850b7043f066e366',
    'rejection-reference.json': 'eb4b51659666e9dcc608524153ad64313fe22c427314e9e3feb8f29e257444a1',
    'resource-references.json': '68f99452eaf7719689e6304e64fbae0c1180e90c239a3fc4098b37d9faa772f3',
}


def read(bind, original_directory, complete_directory, cases, gate, contract):
    assert contract['frozen_reference'] == dict(original_files=ORIGINAL_FILES, complete_files=COMPLETE_FILES)
    original_directory = Path(original_directory).resolve(strict=True)
    complete_directory = Path(complete_directory).resolve(strict=True)
    original = {name: json.loads(bind(original_directory / name, digest))
                for name, digest in ORIGINAL_FILES.items()}
    complete = {}
    for name, digest in COMPLETE_FILES.items():
        raw = bind(complete_directory / name, digest)
        complete[name] = ([json.loads(line) for line in raw.splitlines()]
                          if name.endswith('.jsonl') else json.loads(raw))
    report = complete['report.json']
    assert report['status'] == 'PASS_REFERENCE_ONLY_COMPLETE_FROZEN_WORDS_LEAF_REPEAT_LIFETIME_AND_RESOURCE'
    assert report['original_frozen_reference_cases'] == original['report.json']['cases'] == 5442
    assert report['original_success_cases'] == report['successful_matrix_first_backwards'] == 5430
    assert report['successful_matrix_repeat_backwards'] == 5430 and report['lifecycle_cases'] == 86
    assert report['resource_reference_cases'] == 4 and report['original_invalid_approximation_cases'] == 12
    assert report['explicit_non_F32_boundaries'] == 22
    assert report['mkldnn_enabled'] is report['native_executed'] is report['compiler_executed'] is False
    assert report['all_inputs_unchanged'] is report['exact_raw_F32_words'] is True
    assert report['original_full_5442_reference_unchanged'] is True
    assert all(COMPLETE_FILES[name] == digest for name, digest in report['output_sha256'].items())
    custody = report['reference_custody']
    assert custody['installed_before_members'] == custody['installed_after_members'] == 12567
    assert len(custody['original_eleven_checks']) == 11 and all(value is True for value in custody['original_eleven_checks'].values())
    assert original['cases.json'] == cases.original_specifications()
    observations, matrix = original['observations.json'], complete['expected-main.jsonl']
    rows = cases.cases()
    assert len(observations) == 5442 and len(matrix) == len(rows) == 5430
    for spec, expected in zip(rows, matrix):
        gate.verify_frozen_reference(expected, spec, observations[spec['original_index']])
    assert len(complete['rejection-reference.json']) == 34 and len(complete['lifecycle-reference.json']) == 86
    assert set(complete['resource-references.json']) == {'none', 'tanh'}
    return dict(original=original, complete=complete,
                directories=dict(original=str(original_directory), complete=str(complete_directory)))
