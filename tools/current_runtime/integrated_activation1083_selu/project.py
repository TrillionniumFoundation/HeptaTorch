#!/usr/bin/env python3
"""Actual combined-source admission with complete original SELU gate custody."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(path, name, expected):
    path = Path(path)
    raw = path.read_bytes()
    need(sha(raw) == expected, 'whole source module identity: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def contract():
    value = json.loads((HERE / 'source-contract.json').read_bytes())
    need(value['schema'] == 'heptatorch.combined-selu.qualification-admission.v1'
         and value['native_qualification_transferred'] is False,
         'one explicit final combined SELU qualification contract, no transferred PASS')
    return value


def candidate():
    record = contract()
    relative = Path(record['candidate_directory'])
    need(not relative.is_absolute() and '..' not in relative.parts
         and relative.parts[:2] == ('tools', 'current_runtime'), 'repository-local combined candidate')
    directory = ROOT / relative
    need(sha((directory / 'source-contract.json').read_bytes()) == record['candidate_contract_sha256'],
         'whole final combined source contract')
    return load(directory / 'project.py', 'combined_selu_actual_candidate', record['candidate_project_sha256'])


def verify_inputs():
    record = contract()
    result = {}
    for relative, digest in record['local_inputs'].items():
        path = HERE / relative
        need(Path(relative).name == relative and path.is_file() and not path.is_symlink(),
             'regular explicitly declared local gate input')
        raw = path.read_bytes()
        need(sha(raw) == digest, 'entire combined SELU input: ' + relative)
        result[path.resolve()] = raw
    result[(HERE / 'source-contract.json').resolve()] = (HERE / 'source-contract.json').read_bytes()
    derive = load(HERE / 'derive.py', 'combined_selu_complete_inverse', record['local_inputs']['derive.py'])
    originals, _ = derive.verify_derived()
    original_project = load(derive.ORIGINAL / 'project.py', 'combined_selu_original_source_custody',
                            derive.FROZEN['project.py'])
    for source_set in (original_project.verify_inputs(), candidate().verify_inputs()):
        for path, raw in source_set.items():
            path = Path(path).resolve(strict=True)
            need(path not in result or result[path] == raw, 'one stable recursive source identity')
            result[path] = raw
    for name, raw in originals.items():
        path = (derive.ORIGINAL / name).resolve(strict=True)
        need(path not in result or result[path] == raw, 'the original unqualified SELU source remains unchanged')
        result[path] = raw
    return result


def verify_source(source, bind=None):
    record = contract()
    for path, raw in verify_inputs().items():
        if bind is not None:
            need(bind(path, sha(raw)) == raw, 'full original and derived gates plus actual combined source capture')
    raw = source if isinstance(source, bytes) else Path(source).read_bytes()
    need(sha(raw) == record['candidate_source_sha256'], 'one actual final combined HIA source')
    result = candidate().verify_source(raw, bind=bind)
    return source_protocol().validate(result, record['candidate_source_sha256'], record['candidate_functions'])

def source_protocol():
    path = HERE / 'source_protocol.py'
    raw = path.read_bytes()
    need(sha(raw) == '439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c',
         'complete frozen source tuple protocol')
    spec = importlib.util.spec_from_file_location('qualification_source_tuple_protocol', path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

