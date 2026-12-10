#!/usr/bin/env python3
"""Explicit source/cold bridge to one independently sealed final native candidate."""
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


def contract():
    value = json.loads((HERE / 'source-contract.json').read_bytes())
    need(value['schema'] == 'heptatorch.prelu-f32.final-candidate-admission.v1',
         'explicit sealed PReLU qualification candidate')
    need(value['native_qualification_transferred'] is False, 'no independent candidate PASS transfer')
    return value


def candidate():
    record = contract()
    relative = Path(record['candidate_directory'])
    need(not relative.is_absolute() and '..' not in relative.parts and relative.parts[:2] == ('tools', 'current_runtime'),
         'one repository-local declared final candidate')
    directory = ROOT / relative
    path = directory / 'project.py'
    source = path.read_bytes()
    need(sha(source) == record['candidate_project_sha256'], 'entire final candidate source verifier')
    need(sha((directory / 'source-contract.json').read_bytes()) == record['candidate_contract_sha256'],
         'entire final candidate sealed source contract')
    spec = importlib.util.spec_from_file_location('prelu_qualification_actual_final_project', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(source, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify_inputs():
    record = contract()
    rows = {}
    for relative, digest in record['local_inputs'].items():
        path = HERE / relative
        need(path.is_file() and not path.is_symlink(), 'regular declared qualification input')
        raw = path.read_bytes()
        need(sha(raw) == digest, 'complete PReLU qualification source input: ' + relative)
        rows[path.resolve()] = raw
    rows[(HERE / 'source-contract.json').resolve()] = (HERE / 'source-contract.json').read_bytes()
    for path, raw in candidate().verify_inputs().items():
        path = Path(path).resolve(strict=True)
        need(path not in rows or rows[path] == raw, 'one complete shared source identity')
        rows[path] = raw
    return rows


def verify_source(source, bind=None):
    record = contract()
    for path, raw in verify_inputs().items():
        if bind is not None:
            need(bind(path, sha(raw)) == raw, 'complete qualification and recursive native source capture')
    raw = source if isinstance(source, bytes) else Path(source).read_bytes()
    need(sha(raw) == record['candidate_source_sha256'], 'actual final combined HIA identity')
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

