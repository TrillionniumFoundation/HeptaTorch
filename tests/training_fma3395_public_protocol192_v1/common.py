"""Complete immutable input and historical-reference admission for public I/O."""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
SOURCE = '0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'
NATIVE = 'cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5'
CONFIG = 'a66758ae316652c0b9fdfe65e36d5b111cf5a124965dca394e152f9baf0701ec'
RUNTIME = 'a6eaf401deafad3039302dc02f6d457a3a46549fd25bba31709efc9c559db3b1'
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def need(ok, message):
    if not ok:
        raise ValueError('public-protocol192: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with Path(path).open('xb') as stream:
        stream.write(raw)
    return dict(bytes=len(raw), sha256=sha(raw))


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, pin=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, 'literal physical input: ' + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'regular single-link input')
        raw = path.read_bytes()
        after = path.lstat()
        need(type(raw) is bytes and all(getattr(before, k) == getattr(after, k) for k in FIELDS),
             'complete stable input read')
        row = dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                   physical={k: getattr(after, k) for k in FIELDS})
        if isinstance(pin, dict):
            need(set(pin) == {'bytes', 'sha256', 'mode'} and all(row[k] == v for k, v in pin.items()),
                 'complete input bytes/hash/mode: ' + str(path))
        else:
            need(pin is None or row['sha256'] == pin, 'complete input SHA: ' + str(path))
        need(self.records.setdefault(str(path), row) == row, 'same complete physical input on reread')
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, {k: row[k] for k in ('bytes', 'sha256', 'mode')})
        return len(self.records)


def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def selected(path, raw, names, globals_):
    """Load complete, pinned pure definitions; never import the old live observer."""
    tree = ast.parse(raw)
    selected_nodes = []
    found = []
    for item in tree.body:
        name = item.name if isinstance(item, (ast.FunctionDef, ast.ClassDef)) else None
        if isinstance(item, ast.Assign) and len(item.targets) == 1 and isinstance(item.targets[0], ast.Name):
            name = item.targets[0].id
        if name in names:
            selected_nodes.append(item)
            found.append(name)
    need(len(found) == len(set(found)) == len(names) and set(found) == set(names), 'all complete selected original definitions')
    scope = dict(globals_)
    scope['__file__'] = str(path)
    exec(compile(ast.Module(body=selected_nodes, type_ignores=[]), str(path), 'exec', dont_inherit=True, optimize=0), scope)
    lines = raw.splitlines(keepends=True)
    proof = {name: dict(bytes=len(b''.join(lines[node.lineno-1:node.end_lineno])),
                            sha256=sha(b''.join(lines[node.lineno-1:node.end_lineno])))
             for name, node in zip(found, selected_nodes)}
    return scope, proof


def source_admission(inputs, expected_lock):
    raw = inputs.bind(HERE / 'source-lock.json', expected_lock)
    lock = json.loads(raw)
    need(lock['schema'] == 'heptatorch.public-protocol192.source-lock.v1', 'fixed source-lock schema')
    need(set(lock['files']) == {p.relative_to(HERE).as_posix() for p in HERE.rglob('*')
                               if p.is_file() and p.suffix == '.py'}, 'entire executable source census')
    sources = {}
    for relative, row in lock['files'].items():
        need(not Path(relative).is_absolute() and '..' not in Path(relative).parts, 'source-relative name')
        value = inputs.bind(HERE / relative, row['sha256'])
        need(len(value) == row['bytes'], 'complete source length')
        compile(value, str(HERE / relative), 'exec', dont_inherit=True, optimize=0)
        sources[relative] = value
    return sources, lock


def candidate_admission(repository, inputs):
    root = Path(repository).resolve(strict=True)
    here = root / 'tools/current_runtime/successor_admission'
    inputs.bind(here / 'run-config.json', CONFIG)
    raw = inputs.bind(here / 'runtime.py', RUNTIME)
    runtime = module(here / 'runtime.py', raw, 'independent_public192_actual_runtime')
    profile = runtime.profile(inputs.bind)
    need(profile['source_sha256'] == SOURCE and profile['native_sha256'] == NATIVE
         and profile['functions'] == 3395 and profile['units'] == 29,
         'one exact actual I64 source, ELF and full cold census')
    build = Path(profile['build_directory'])
    built, canonical, inverse = runtime.bind_actual_build(build, inputs)
    need(built['source_sha256'] == SOURCE and built['native_sha256'] == NATIVE
         and sha(canonical) == 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c',
         'complete actual cold reader and complete historical source inverse')
    binary = build / 'heptatorch'
    need(len(inputs.bind(binary, NATIVE)) == 12525568, 'whole actual ordinary service ELF')
    return binary, dict(profile=profile, built=built, source_inverse=inverse,
                        original35_qualification=False, original_Owner_qualification=False)


def reference_admission(repository, directory, sources, inputs, *, create):
    custody_path = HERE / 'basis/reference_custody.py'
    custody = module(custody_path, sources['basis/reference_custody.py'], 'public192_complete_original_reference_custody')
    physical = (custody.restore_reference if create else custody.bind_reference)(Path(repository), directory, inputs)
    cases = module(HERE / 'basis/cases.py', sources['basis/cases.py'], 'public192_complete_literal_cases')
    status, status_proof = selected(HERE / 'basis/native_original.py', sources['basis/native_original.py'],
                                    {'expected_status'}, dict(re=re))
    native = types.SimpleNamespace(expected_status=status['expected_status'])
    names = {'SOURCE_FILES', 'SUPPORT_FILES', 'PYTHON_SHA', 'require', 'sha', 'pin',
             'local_receipt_file', 'admit_reference'}
    import hashlib as original_hashlib
    original, reference_proof = selected(HERE / 'basis/reference_admission.py', sources['basis/reference_admission.py'],
        names, dict(Path=Path, re=re, json=json, hashlib=original_hashlib,
                    HERE=HERE / 'basis', cases=cases, native=native))
    args = types.SimpleNamespace(reference=physical['report'], expected_reference_sha256=custody.REFERENCE_SHA,
                                 reference_execution=physical['execution'], expected_execution_sha256=custody.EXECUTION_SHA)
    reference, execution = original['admit_reference'](args, inputs)
    need(len(reference['rows']) == len(cases.CASES) == 192, 'all original 192 literal cases')
    return reference, cases, native.expected_status, dict(
        reference_sha256=custody.REFERENCE_SHA, execution_sha256=custody.EXECUTION_SHA,
        complete_package_files=16, complete_reference_observations=200, numerical_cases=192,
        original_allocation_observations=2, original_outside_scope_observations=6,
        original_11_provenance_checks=reference['oracle_provenance'],
        complete_original_reference_admission_functions=reference_proof,
        complete_original_error_mapping=status_proof,
        historical_actual_Torch_reference=True, fresh_Torch_capture=False)


def load_wire(sources):
    import struct
    scope, proof = selected(HERE / 'basis/wire_original.py', sources['basis/wire_original.py'],
                            {'MIB', 'Payload', 'bits', 'f32', 'reference', 'packet', 'parse', 'tensor', 'full', 'meta'},
                            dict(struct=struct))
    return types.SimpleNamespace(**scope), proof
