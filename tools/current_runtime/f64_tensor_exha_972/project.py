#!/usr/bin/env python3
"""Admit the actual final972 source and two cold builds without numerical transfer."""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = '54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10'
SOURCE = '4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'
IMAGE = 'ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5'
CONTRACT = '18577b0e7cf930fb05c8a1bc6f1f379cd149ce07eaf9f327375426f2e784a4c8'


def need(condition, message):
    if not condition:
        raise ValueError('final972 public F64 admission: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def regular(path, expected=None):
    path = Path(path).absolute()
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and path.resolve(strict=True) == path,
         'canonical regular physical input: ' + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(a) == fields(b) and (expected is None or sha(raw) == expected),
         'complete stable physical input identity: ' + str(path))
    return raw, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(b.st_mode))


def contract():
    value = json.loads(regular(HERE / 'source-contract.json', CONTRACT)[0])
    need(value['schema'] == 'heptatorch.final972-public-f64.source-build-contract.v1'
         and value['source_sha256'] == SOURCE and value['native_sha256'] == IMAGE
         and value['parent_source_sha256'] == PARENT
         and value['functions'] == 972 and value['objects'] == 21
         and value['numerical_qualification_transferred'] is False,
         'explicit final972 identity and source/build-only contract')
    return value


def module(path, name, expected, source=None):
    path = Path(path)
    original = regular(path, expected)[0]
    raw = original if source is None else source
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, '<explicit-final972-pure-reader>' if source is not None else str(path),
                 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def runtime():
    value = contract()
    return module(value['runtime']['path'], 'f64_final972_original_physical_runtime', value['runtime']['sha256'])


def recorded_two_cold():
    value = contract()
    raw = regular(value['two_cold_report']['path'], value['two_cold_report']['sha256'])[0]
    report = json.loads(raw)
    need(report['status'] == 'PASS_TWO_INDEPENDENT_972_COLD_BUILDS'
         and report['functions'] == 972 and report['units'] == 21 and report['native_tool_processes'] == 44
         and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
         and report['first_directory'] == value['first_build']['path']
         and report['second_directory'] == value['second_build']['path']
         and report['first_build_sha256'] == value['first_build']['build_sha256']
         and report['second_build_sha256'] == value['second_build']['build_sha256']
         and report['all_inputs_unchanged'] is True
         and report['native_runtime_executed_by_this_reader'] is report['Torch_executed'] is False
         and report['compiler_executed_by_this_reader'] is report['numerical_qualification_transferred'] is False,
         'actual complete two-cold-build report, without numerical credit')
    return report


def bodies(source):
    values = {match[1].decode(): match[0] for match in re.finditer(
        rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', source, re.M | re.S)}
    need(len(values) == 972, 'every actual final972 function')
    return values


def verify(parent, candidate):
    need(sha(parent) == PARENT and sha(candidate) == SOURCE, 'actual original933 parent and final972 aggregate')
    original = runtime()
    inputs = original.Inputs()
    value = contract()
    inputs.bind(Path(value['runtime']['path']), value['runtime']['sha256'])
    inputs.bind(HERE / 'source-contract.json', CONTRACT)
    _, ancestry = original.source_ancestry(candidate, inputs)
    need(ancestry == recorded_two_cold()['complete_source_ancestry']
         and ancestry['ancestor933_source_sha256'] == sha(parent)
         and ancestry['whole_actual972_to_original800_source_chain_verified'] is True
         and ancestry['numerical_qualification_transferred'] is False,
         'every complete actual972 source inverse and original933 ancestry')
    need(inputs.recheck(), 'all actual source ancestry inputs remain exact')
    return ancestry


def two_cold_reader_derivation():
    value = contract()
    raw = regular(value['two_cold_reader']['path'], value['two_cold_reader']['sha256'])[0]
    before = b'''    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\\n")
    print(json.dumps({key: result[key] for key in
        ("status", "functions", "units", "native_tool_processes", "source_sha256", "native_sha256")}), flush=True)
    return result
'''
    after = b'    return result\n'
    need(raw.count(before) == 1, 'one complete original report-writing I/O suffix')
    derived = raw.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == raw,
         'whole original two-cold reader recovered by the explicit I/O inverse')
    guards = lambda source: [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'need']
    need(guards(raw) == guards(derived), 'all original source/object/process/ELF/cold-independence predicates retained')
    proof = dict(schema='heptatorch.final972-public-f64.two-cold-reader-derivation.v1',
                 original_sha256=sha(raw), derived_sha256=sha(derived),
                 replacement=dict(before=before.decode(), after=after.decode()),
                 whole_file_inverse_exact=True, all_original_need_call_ASTs_unchanged=True,
                 original_need_calls=len(guards(raw)), native_or_Torch_or_compiler_executed=False,
                 explicit_module_file_role='The original reader path resolves its original pinned dependencies. This is a pure source-derived admission function, not a producer process.')
    return derived, proof


def admit_builds(first, second, report_path=None):
    value = contract()
    for argument, role in ((first, 'first_build'), (second, 'second_build')):
        need(Path(argument).absolute() == Path(value[role]['path'])
             and Path(argument).resolve(strict=True) == Path(value[role]['path']),
             'exact actual cold-build directory: ' + role)
    if report_path is not None:
        need(Path(report_path).absolute() == Path(value['two_cold_report']['path']), 'exact actual two-cold report role')
    recorded = recorded_two_cold()
    derived, proof = two_cold_reader_derivation()
    reader = module(value['two_cold_reader']['path'], 'f64_final972_explicit_pure_two_cold_reader',
                    value['two_cold_reader']['sha256'], derived)
    args = types.SimpleNamespace(second=Path(second), second_terminal=Path(value['second_terminal']['path']))
    actual = reader.run(args)
    need(actual == recorded, 'complete independently reproduced actual two-cold report, field by field')
    need(sha((json.dumps(actual, indent=2, sort_keys=True, allow_nan=False) + '\n').encode())
         == value['two_cold_report']['sha256'], 'complete reproduced two-cold report bytes')
    return actual, proof


def verify_inputs():
    value = contract()
    report = recorded_two_cold()
    paths = {str(HERE / 'source-contract.json'): CONTRACT,
             str(Path(__file__).resolve()): sha(regular(Path(__file__).resolve())[0]),
             value['two_cold_report']['path']: value['two_cold_report']['sha256']}
    for name, row in report['inputs'].items():
        _, actual = regular(name, row['sha256'])
        need(actual == row, 'complete original two-cold source/build input record: ' + name)
        paths[name] = row['sha256']
    for row in value['original967_sources'].values():
        _, actual = regular(row['path'], row['sha256'])
        need(actual == {key: row[key] for key in ('bytes', 'sha256', 'mode')},
             'complete unchanged original967 source used for the explicit successor proof')
        paths[row['path']] = row['sha256']
    for role in ('runtime', 'two_cold_reader', 'second_terminal'):
        row = value[role]
        regular(row['path'], row['sha256'])
        paths[row['path']] = row['sha256']
    return {Path(path): digest for path, digest in paths.items()}
