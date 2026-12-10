#!/usr/bin/env python3
"""Exact complete-file derivation of frozen SELU gates for one combined image."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'tools/current_runtime/selu_f32'
FROZEN = {
    'project.py': '28473d44475d74815dbe69427e33474dfeeb02bad4692c64d6a56dcc6f65832f',
    'source-contract.json': 'ccc440db542394c5bb24adca414da9cc294217af86cfed7e02e846ddc4f6390c',
    'qualify_main.py': '2a27bd2ab2893b0767d47350f4bfa2febe59ae333cf735fe2150e5a23e02b179',
    'read_record.py': '02f42080e9aef5c94618256746a1a060ffe0940153a6f2002af9fdc8cc52e3eb',
    'controls.py': 'd58cef117265d2b2b01f606e8869fcb9acc517b553157c9d23c8ea503ac74b67',
    'cases.py': 'a2c6ebae71fbd5274a691b0b502433981d05df0380e2ccc84e04a5c8b146aa53',
    'oracle-contract.json': '611a513568385e59635b28e32575f48b048e5aa86c9b8b93ebce3d32629db771',
}
FUNCTIONS = 'FUNCTIONS = json.loads((HERE / "source-contract.json").read_bytes())["candidate_functions"]\n'
EDITS = {
    'qualify_main.py': [
        ('IMAGE = None\n', FUNCTIONS + 'IMAGE = None\n', 'explicit actual final function-count identity'),
        ('profile["functions"] == 1069', 'profile["functions"] == FUNCTIONS', 'actual final cold admission'),
        ('"actual1069 image, both complete cold builds and whole original800 inverse"',
         '"actual combined image, both complete cold builds and whole original800 inverse"', 'source identity description'),
        ('cases=2680, functions=1069)', 'cases=2680, functions=FUNCTIONS)', 'actual admitted function count in progress'),
        ('functions=1069,cases=2680', 'functions=FUNCTIONS,cases=2680', 'actual admitted function count in report'),
        ('actual["output"]["graph_operation"] == (74 if spec["requires_grad"] else 0)',
         'actual["output"]["graph_operation"] == (76 if spec["requires_grad"] else 0)',
         'fix old Mish graph74 expectation to the frozen SELU graph76 contract'),
    ],
    'controls.py': [
        ('actual_output["graph_operation"]==74 and actual_output["graph_parents"][0]!=0',
         'actual_output["graph_operation"]==76 and actual_output["graph_parents"][0]!=0',
         'fix old Mish graph74 lifecycle expectation to frozen SELU graph76'),
    ],
    'read_record.py': [
        ('ROOT = HERE.parents[2]\n', 'ROOT = HERE.parents[2]\n' + FUNCTIONS,
         'explicit final source identity for faithful pure replay'),
        ('report["functions"] == 1069', 'report["functions"] == FUNCTIONS', 'actual final producer identity'),
        ('profile["functions"] == 1069', 'profile["functions"] == FUNCTIONS', 'actual final physical cold identity'),
    ],
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def originals(directory=ORIGINAL):
    values = {}
    for name, digest in FROZEN.items():
        path = Path(directory) / name
        need(path.is_file() and not path.is_symlink(), 'regular complete original SELU source')
        raw = path.read_bytes()
        need(sha(raw) == digest, 'whole original SELU file: ' + name)
        values[name] = raw
    contract = json.loads(values['source-contract.json'])
    need(contract['operation'] == dict(command=3, graph=76, wire=65555)
         and contract['native_execution_performed'] is False
         and contract['numerical_qualification_transferred'] is False,
         'the original source contract already declares SELU graph76 and no native qualification')
    return values


def render(values):
    derived, records = {}, []
    for name, replacements in EDITS.items():
        raw = values[name].decode()
        edits = []
        for before, after, role in replacements:
            need(raw.count(before) == 1, 'one exact full original role: ' + name + '/' + role)
            raw = raw.replace(before, after)
            edits.append(dict(before=before, after=after, count=1, role=role))
        result = raw.encode()
        restored = raw
        for edit in reversed(edits):
            need(restored.count(edit['after']) == 1, 'one exact inverse role')
            restored = restored.replace(edit['after'], edit['before'])
        need(restored.encode() == values[name], 'whole original file restored byte-for-byte')
        compile(result, name, 'exec', dont_inherit=True, optimize=0)
        derived[name] = result
        records.append(dict(file=name, original_sha256=sha(values[name]), derived_sha256=sha(result),
                            edits=edits, whole_original_file_inverse=True))
    for name in ('cases.py', 'oracle-contract.json'):
        derived[name] = values[name]
    proof = dict(schema='heptatorch.combined-selu.complete-gate-derivation.v1',
        original_directory='tools/current_runtime/selu_f32', originals=FROZEN, files=records,
        cases_byte_identical=True, oracle_contract_byte_identical=True,
        cases=2680, first_backwards=1344, direct_leaf_cases=1232, lifecycle_cases=26, native_processes=170,
        graph_expectation_corrections=2, graph_expected_by_original_source_contract=76,
        all_other_numeric_Saved_Owner_refusal_resource_predicates_byte_identical=True,
        native_executed=False, qualification_transferred=False)
    return derived, proof


def verify_derived(directory=HERE, original_directory=ORIGINAL):
    values = originals(original_directory)
    expected, proof = render(values)
    for name, raw in expected.items():
        need((Path(directory) / name).read_bytes() == raw, 'entire exact derived gate source: ' + name)
    need(json.loads((Path(directory) / 'source-derivation.json').read_bytes()) == proof,
         'complete original-file derivation proof')
    return values, proof
