#!/usr/bin/env python3
"""Explicit source/cold bridge to one independently sealed final native candidate."""
import base64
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
    need(value['schema'] == 'heptatorch.rrelu-f32.final-candidate-admission.v1',
         'explicit sealed RReLU qualification candidate')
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
    spec = importlib.util.spec_from_file_location('rrelu_qualification_actual_final_project', path)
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
        need(sha(raw) == digest, 'complete RReLU qualification source input: ' + relative)
        rows[path.resolve()] = raw
    rows[(HERE / 'source-contract.json').resolve()] = (HERE / 'source-contract.json').read_bytes()
    for path, raw in candidate().verify_inputs().items():
        path = Path(path).resolve(strict=True)
        need(path not in rows or rows[path] == raw, 'one complete shared source identity')
        rows[path] = raw
    framework_path = HERE / 'framework_controls.py'
    framework_raw = framework_path.read_bytes()
    need(sha(framework_raw) == record['local_inputs']['framework_controls.py'], 'whole framework verifier')
    spec = importlib.util.spec_from_file_location('rrelu_complete_framework_inverse', framework_path)
    framework = importlib.util.module_from_spec(spec)
    exec(compile(framework_raw, str(framework_path), 'exec', dont_inherit=True, optimize=0), framework.__dict__)
    original, inverse = framework.verify(HERE, ROOT)
    for path, raw in original.items():
        need(path not in rows or rows[path] == raw, 'one actual complete framework source identity')
        rows[path] = raw
    canonical = json.loads((HERE / 'canonical-input-sources.json').read_bytes())
    for relative, digest in canonical['files'].items():
        path = ROOT / relative
        raw = path.read_bytes()
        need(sha(raw) == digest and (path not in rows or rows[path] == raw), 'whole canonical typed-input source')
        rows[path] = raw
    controls = json.loads((HERE / 'runtime-validation-derivation.json').read_bytes())
    checker_path = HERE / 'runtime-validation-verify.py'
    checker_raw = checker_path.read_bytes()
    need(sha(checker_raw) == record['local_inputs']['runtime-validation-verify.py'] == controls['verification_source_sha256'], 'complete lifecycle/resource inverse verifier')
    spec = importlib.util.spec_from_file_location('rrelu_complete_lifetime_source_inverse', checker_path)
    checker = importlib.util.module_from_spec(spec)
    exec(compile(checker_raw, str(checker_path), 'exec', dont_inherit=True, optimize=0), checker.__dict__)
    for entry in controls['files']:
        checker.verify_source(entry, (HERE / entry['derived_file']).read_bytes())
        original_path = ROOT / entry['original_repository_path']
        original_raw = original_path.read_bytes()
        need(sha(original_raw) == entry['original_sha256'] and original_raw == base64.b64decode(entry['original_base64'], validate=True), 'complete original lifecycle/resource template physically read')
        need(original_path not in rows or rows[original_path] == original_raw, 'one original lifecycle/resource source identity')
        rows[original_path] = original_raw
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
