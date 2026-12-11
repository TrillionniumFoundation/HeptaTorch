#!/usr/bin/env python3
"""Seal and audit an exact original native255 batch without changing numerical predicates."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
FULL = HERE.parent / 'integrated_activation1247_expm1_qualification_v2'
ROOT = HERE.parents[2]
PRODUCER = 'e09b665d23fe3cfe27321acf38c2786a1c4db7432228e2d09eeed3376c113168'
READER = '27e56af2b6f7a8cc754f52c574b89b45fdb8a236250f720f27b3045ff376498b'
GATE = 'a21215bce22885db9b6b53eec4900807d899fc6174ff3223aed1a7e9a455588b'
BASE_CONTRACT = '830798cabf52c4e374409e7c905e41d218814630eecc0b4b48d4df182c7f60a7'
SOURCE = '241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6'
PROJECT = '7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a'
CONTRACT = '03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99'
LOCAL = ('qualify.py', 'read_record.py', 'reader-derivation.json', 'source_controls.py')
FIRST, STOP = 4080, 4096

def need(ok, text):
    if not ok:
        raise AssertionError(text)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def read(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'actual regular single-link source')
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (pin is None or sha(raw) == pin),
         'stable whole actual source identity')
    return raw

def load(path, pin, name):
    raw = read(path, pin)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def declared():
    full = json.loads(read(FULL / 'source-contract.json', BASE_CONTRACT))
    cases = load(FULL / 'cases.py', full['local_inputs']['cases.py'], 'expm1_target_original_cases')
    rows = cases.cases()
    inputs = json.loads(read(FULL / 'input-contract.json', full['local_inputs']['input-contract.json']))
    need(len(rows) == 6394 and cases.digest(rows) == inputs['cases_sha256']
         and sum(row['requires_grad'] for row in rows) == 6321
         and cases.summary(rows) == inputs['matrix'], 'all frozen6394 original inputs')
    selected = rows[FIRST:STOP]
    need([row['index'] for row in selected] == list(range(FIRST, STOP)),
         'exact original native255 input positions')
    return dict(schema='heptatorch.expm1-preserve.original-native255-target.v1',
                candidate_source_sha256=SOURCE, candidate_project_sha256=PROJECT,
                candidate_contract_sha256=CONTRACT, candidate_functions=1247,
                original_full_qualification_contract_sha256=BASE_CONTRACT,
                original_qualifier_sha256=PRODUCER, original_reader_sha256=READER,
                original_gate_sha256=GATE,
                indices=list(range(FIRST, STOP)), first_case=FIRST, cases=16,
                gradient_cases=sum(row['requires_grad'] for row in selected),
                selected_cases_sha256=cases.digest(selected),
                original_all_cases_sha256=cases.digest(rows),
                lifecycle_cases=0, native_processes=1,
                local_inputs={name: sha(read(HERE / name)) for name in LOCAL},
                unchanged_full_corpus_cases=6394, unchanged_full_lifecycle_cases=42,
                native_qualification_transferred=False)

def require_contract(raw, expected):
    need(raw == encode(expected), 'complete canonical target contract, no missing or unknown fields')

def inverse(raw, derivative):
    need(derivative['original_sha256'] == READER and derivative['derived_sha256'] == sha(raw)
         and len(derivative['edits']) == 16, 'entire pinned scoped reader derivation')
    back = raw.decode()
    for edit in reversed(derivative['edits']):
        need(edit['count'] == 1 and back.count(edit['after']) == 1,
             'exact complete reader inverse anchor')
        back = back.replace(edit['after'], edit['before'], 1)
    need(back.encode() == read(FULL / 'read_record.py', READER),
         'all original reader bytes recovered including custody and whole Owner checks')

def syntax_and_calls(driver, reader):
    dt, rt = ast.parse(driver), ast.parse(reader)
    full = ast.parse(read(FULL / 'qualify.py', PRODUCER))
    calls = lambda tree, name: [
        ast.dump(node, include_attributes=False)
        for node in ast.walk(tree) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == 'gate' and node.func.attr == name
    ]
    for name in ('observe', 'execute'):
        need(calls(dt, name) == calls(full, name),
             'the complete original per-case gate call AST and arguments: ' + name)
    need(sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and isinstance(node.func.value, ast.Name) and node.func.value.id == 'full'
             and node.func.attr == 'admit' for node in ast.walk(dt)) == 1,
         'one unmodified original full admission')
    need(sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and isinstance(node.func.value, ast.Name) and node.func.value.id == 'gate'
             and node.func.attr == 'execute' for node in ast.walk(rt)) == 1,
         'one original full numerical and physical replay gate')
    need(not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and n.name in ('compare', 'check_result', 'execute', 'observe')
                 for n in ast.walk(dt)), 'no alternate numerical predicate in the target driver')

def rejected(action, label):
    try:
        action()
    except (AssertionError, KeyError, ValueError, TypeError, SyntaxError):
        return label
    raise AssertionError('accepted target corruption: ' + label)

def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
         'isolated unoptimized fixed CPython3.12')
    args.output.mkdir(parents=True, exist_ok=False)
    expected = declared()
    if args.seal:
        with (HERE / 'source-contract.json').open('xb') as stream:
            stream.write(encode(expected))
        (HERE / 'source-contract.json').chmod(0o600)
    raw = read(HERE / 'source-contract.json')
    require_contract(raw, expected)
    driver, reader = (read(HERE / name) for name in ('qualify.py', 'read_record.py'))
    derivative = json.loads(read(HERE / 'reader-derivation.json'))
    inverse(reader, derivative)
    syntax_and_calls(driver, reader)
    read(FULL / 'gate.py', GATE)
    full = json.loads(read(FULL / 'source-contract.json', BASE_CONTRACT))
    project = load(FULL / 'project.py', full['local_inputs']['project.py'],
                   'expm1_target_original_source_bridge')
    inputs = project.verify_inputs()
    controls = []
    for key in expected:
        changed = copy.deepcopy(expected)
        del changed[key]
        controls.append(rejected(lambda: require_contract(encode(changed), expected), 'delete:' + key))
    for label, mutate in (
        ('unknown-scope', lambda d: d.update(unknown_native_credit=True)),
        ('reorder', lambda d: d['indices'].reverse()),
        ('drop-case', lambda d: d['indices'].pop()),
        ('replace4082', lambda d: d['indices'].__setitem__(2, 4083)),
        ('wrong-child', lambda d: d.update(native_processes=2)),
        ('lifecycle-credit', lambda d: d.update(lifecycle_cases=42)),
        ('different-source', lambda d: d.update(candidate_source_sha256='0' * 64)),
        ('different-reader', lambda d: d['local_inputs'].__setitem__('read_record.py', '0' * 64)),
        ('claim-transferred', lambda d: d.update(native_qualification_transferred=True)),
    ):
        changed = copy.deepcopy(expected); mutate(changed)
        controls.append(rejected(lambda: require_contract(encode(changed), expected), label))
    for label, before, after in (
        ('skip-comparison', b'need(actual==actual_rows[index-FIRST],', b'need(True or actual==actual_rows[index-FIRST],'),
        ('skip-owner-census', b'owners.observed==set(owners.rows)', b'True'),
        ('skip-counter-equality', b'counters==report["numerical_checks"]', b'True'),
        ('wrong-row-index', b'actual_rows[index-FIRST]', b'actual_rows[index-FIRST+1]'),
    ):
        need(reader.count(before) == 1, 'one semantic corruption anchor')
        altered = reader.replace(before, after, 1)
        controls.append(rejected(lambda: inverse(altered, derivative), label))
    for name in LOCAL:
        body = read(HERE / name)
        controls.append(rejected(
            lambda body=body, name=name: need(sha(body + b'\n') == expected['local_inputs'][name],
                                             'complete local source changed'),
            'whole-local:' + name))
    report = dict(status='PASS_EXACT_ORIGINAL_NATIVE255_SCOPE_SOURCE_ONLY',
                  candidate_source_sha256=SOURCE, original_qualifier_sha256=PRODUCER,
                  original_reader_sha256=READER, original_gate_sha256=GATE,
                  source_contract_sha256=sha(raw), target_driver_sha256=sha(driver),
                  target_reader_sha256=sha(reader), indices=expected['indices'],
                  selected_cases_sha256=expected['selected_cases_sha256'],
                  gradient_cases=expected['gradient_cases'], complete_reader_inverse=True,
                  complete_original_per_case_call_AST_equal=True,
                  unchanged_full_corpus_cases=6394, unchanged_full_lifecycle_cases=42,
                  declared_complete_source_inputs=len(inputs), source_controls=len(controls),
                  refusals=controls, numerical_predicates_changed=False,
                  Torch_executed=False, native_executed=False,
                  target_native_qualified=False, full6394_and42_native_qualified=False)
    (args.output / 'report.json').write_bytes(encode(report))
    print(json.dumps({k: report[k] for k in ('status', 'source_contract_sha256',
          'target_driver_sha256', 'target_reader_sha256', 'source_controls',
          'declared_complete_source_inputs', 'gradient_cases')}, sort_keys=True), flush=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=lambda s: Path(s).resolve(), required=True)
    ap.add_argument('--seal', action='store_true')
    run(ap.parse_args())
