#!/usr/bin/env python3
"""Run the complete original Half47 v4 source inverse at explicit real paths."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('source admission cannot start a process: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('source admission cannot import Torch')
sys.addaudithook(audit)

import argparse
import ast
import base64
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import traceback

HERE = Path(__file__).resolve().parent
PINS_SHA = '46d50254882228e8db14683ff1d04be90646eaec1755255a2b1e47aaba3018fd'
OLD_VERIFIER_SHA = '1715af71503430c4b806b92baccb36c6b2811bca874eb8695a37dde9986e5bf0'
OLD_REPO = '/data/heptatorch-26f138-original35-remaining-source-v1/repository'
OLD_V2 = '/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_half47_v2'
OLD_V3 = '/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_half47_v3'

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def dump(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write('\n')

def stat_fields(value):
    return [value.st_dev, value.st_ino, value.st_size, value.st_mode,
            value.st_mtime_ns, value.st_ctime_ns]

class Inputs:
    def __init__(self):
        self.rows = {}
    def read(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
             'every input is a real ordinary complete source file')
        raw = path.read_bytes()
        after = path.lstat()
        need(stat_fields(before) == stat_fields(after) and len(raw) == after.st_size,
             'every complete source remains physically unchanged while read')
        row = dict(**pin(raw), mode=stat.S_IMODE(after.st_mode),
                   identity=stat_fields(after), nlink=after.st_nlink)
        need(expected is None or pin(raw) == expected, 'fixed entire source identity')
        need(str(path) not in self.rows or self.rows[str(path)] == row,
             'same complete source cannot change between bindings')
        self.rows[str(path)] = row
        return raw
    def unchanged(self):
        for name, row in list(self.rows.items()):
            self.read(name, {k: row[k] for k in ('bytes', 'sha256')})

def ordinary_relative(name):
    relative = Path(name)
    need(name and not relative.is_absolute() and '..' not in relative.parts
         and relative.as_posix() == name and '\\' not in name,
         'safe normalized complete historical source member')
    return relative

def declarations(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def restore_embedded(raw, expected, directory, inputs):
    # The compressed source itself was pinned before decompression.
    members = json.loads(gzip.decompress(raw))
    need(set(members) == set(expected), 'all and only complete frozen source members')
    proofs = {}
    for name, row in sorted(members.items()):
        body = base64.b64decode(row['base64'], validate=True)
        wanted = {k: row[k] for k in ('bytes', 'sha256')}
        need(pin(body) == wanted == expected[name], 'complete recorded historical member')
        target = directory / ordinary_relative(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(body)
        # These are newly materialized source copies; historical filesystem
        # modes/identities are not inferred from the embedded byte archive.
        target.chmod(0o644)
        need(inputs.read(target, wanted) == body, 'every materialized member reread in full')
        proofs[name] = dict(path=str(target), **wanted, physical_copy_mode=0o644)
    return proofs

def derive_verifier(original, basis, original_repository, predecessor_v2, failed_v3):
    need(sha(original) == OLD_VERIFIER_SHA, 'entire untouched v4 verifier as derivation basis')
    text = original.decode('utf-8')
    edits = [
        ('HERE=Path(__file__).resolve().parent', 'HERE=Path(' + repr(str(basis)) + ')'),
        ('REPO=Path(' + repr(OLD_REPO) + ')', 'REPO=Path(' + repr(str(original_repository)) + ')'),
        ('previous=Path(' + repr(OLD_V2) + ')', 'previous=Path(' + repr(str(predecessor_v2)) + ')'),
        ('failed_root=Path(' + repr(OLD_V3) + ')', 'failed_root=Path(' + repr(str(failed_v3)) + ')'),
    ]
    for before, after in edits:
        need(text.count(before) == 1 and after not in text, 'exact explicit physical source route')
        text = text.replace(before, after, 1)
    derived = text.encode('utf-8')
    reverse = text
    for before, after in reversed(edits):
        need(reverse.count(after) == 1, 'one exact inverse source-route occurrence')
        reverse = reverse.replace(after, before, 1)
    need(reverse.encode('utf-8') == original, 'entire derived verifier recovers original v4 bytes')
    old_declarations, new_declarations = declarations(original), declarations(derived)
    need(set(old_declarations) == set(new_declarations)
         and {name for name in old_declarations
              if old_declarations[name] != new_declarations[name]} == {'verify'},
         'only the two historical physical-root constants inside verify change its AST')
    return derived, dict(
        original=pin(original), derived=pin(derived),
        edits=[dict(before=a, after=b, count=1) for a, b in edits],
        exact_whole_inverse=True, changed_function_definitions=['verify'],
        all_original_source_inverse_predicates_preserved=True,
        all_original_declared_member_and_AST_censuses_preserved=True,
        original_numerical_or_Owner_code_modified=False,
        new_physical_source_paths_explicit=True)

def run(basis, output):
    inputs = Inputs()
    inputs.read(Path(__file__).resolve())
    raw_pins = inputs.read(HERE / 'basis-pins.json')
    need(sha(raw_pins) == PINS_SHA, 'complete fixed thirteen-source manifest')
    manifest = json.loads(raw_pins)
    expected = manifest['files']
    need(manifest['source_count'] == len(expected) == 13
         and manifest['source_bytes'] == 308965, 'complete original v4 source population')
    basis = Path(basis).resolve(strict=True)
    paths = list(basis.iterdir())
    need(all(not path.is_symlink() for path in paths)
         and {path.name for path in paths if path.is_file()} == set(expected),
         'the real basis directory has exactly the thirteen fixed ordinary files')
    source = {}
    for name, wanted in sorted(expected.items()):
        source[name] = inputs.read(basis / ordinary_relative(name),
                                  {k: wanted[k] for k in ('bytes', 'sha256')})
        git_header = ('blob ' + str(len(source[name])) + '\0').encode()
        need(hashlib.sha1(git_header + source[name]).hexdigest() == wanted['git_blob'],
             'every full physical source also matches the independently fetched Git object')
    plan = json.loads(source['successor-inverse.json'])
    original_repository = output / 'restored-original-repository'
    original_directory = original_repository / 'tests/triangle_write_views_original_half47_v1'
    predecessor_v2 = output / 'restored-predecessor-v2'
    failed_v3 = output / 'restored-failed-v3'
    groups = {}
    for label, archive, key, directory, count in (
        ('original4', 'basis-original-gate.json.gz', 'original_files', original_directory, 4),
        ('predecessor10', 'basis-predecessor-v2.json.gz', 'predecessor_files', predecessor_v2, 10),
        ('failed12', 'basis-failed-source-v3.json.gz', 'failed_source_v3_files', failed_v3, 12),
    ):
        need(len(plan[key]) == count, 'exact complete historical source population')
        groups[label] = restore_embedded(source[archive], plan[key], directory, inputs)
    derived, inverse = derive_verifier(source['verify_successor.py'], basis, original_repository,
                                      predecessor_v2, failed_v3)
    derived_path = output / 'portable-v4-verifier.py'
    with derived_path.open('xb') as stream:
        stream.write(derived)
    need(inputs.read(derived_path, inverse['derived']) == derived,
         'the exact derived source is a real physical input before execution')
    dump(output / 'verifier-whole-source-inverse.json', inverse)
    spec = importlib.util.spec_from_file_location('actual_portable_half47_v4_source_inverse', derived_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(Path(module.__file__).resolve(strict=True) == derived_path.resolve(strict=True),
         'the executed verifier keeps its real physical __file__')
    original_result = module.verify()
    need(original_result['status'] == 'PASS_WHOLE_ORIGINAL_HALF47_AND_V2_INVERSES_WITH_TWO_EXPLICIT_SQRT_SLOTS'
         and original_result['runtime_qualified'] is False
         and original_result['native_executed'] is False
         and original_result['Torch_executed'] is False,
         'the whole untouched original source-verification result retains source-only scope')
    need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0),
         'earliest real audit saw no process or Torch import attempt')
    inputs.unchanged()
    return dict(
        schema='heptatorch.Half47.portable-v4-source-admission.v1',
        status='PASS_COMPLETE_ORIGINAL4_V2_10_V3_12_AND_V4_13_SOURCE_INVERSES',
        actual_process=dict(pid=os.getpid(), argv=sys.argv, executable=sys.executable,
                            flags={name: getattr(sys.flags, name)
                                   for name in ('isolated', 'no_site', 'dont_write_bytecode', 'optimize')}),
        source_basis=str(basis), source_basis_manifest=pin(raw_pins),
        complete_v4_source_files=13, complete_v4_source_bytes=308965,
        complete_original_source_files=4, complete_predecessor_v2_files=10,
        complete_failed_v3_source_files=12, restored_sources=groups,
        explicit_verifier_derivation=inverse, original_source_admission=original_result,
        all_input_files_unchanged=True, inputs=inputs.rows, audit=AUDIT,
        old_absolute_data_paths_accessed=False,
        historical_sources_materialized_at_new_real_paths=True,
        historical_physical_file_identity_or_mode_recreated=False,
        native_executed=False, Torch_executed=False,
        whole47_qualified=False, original239_sequential_qualified=False,
        complete20_admission_claimed=False, full_PyTorch_rewrite_claimed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--basis-directory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual source checker uses -I -S -B with assertions enabled')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        report = run(args.basis_directory, output)
    except BaseException as error:
        report = dict(status='FAIL', error=dict(type=type(error).__name__, message=str(error),
                                              traceback=traceback.format_exc()), audit=AUDIT,
                      native_executed=False, Torch_executed=False,
                      whole47_qualified=False, original239_sequential_qualified=False)
    dump(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'audit', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_ORIGINAL4_V2_10_V3_12_AND_V4_13_SOURCE_INVERSES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
