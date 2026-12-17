"""Adapt only the four published wrappers of the immutable 2848 basis to 2894."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys

MANIFEST = {'bytes': 5190, 'sha256': 'de8b87e09e4b79f9509cfe8bb47ca56ac2a71301a003520c8defa68d83733ae1'}
ARCHIVE = {'bytes': 854508, 'sha256': '39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738'}
BINDING = {'bytes': 7760, 'sha256': 'a98e66c4c5651de50bdc4f03b8eee6ac68553300c0acc03382250d9f93ebf494'}
SOURCE = '757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5'
NATIVE = '3e2a8b5ce3b83a9b6c55911c777fd97f144f2b7853cc62e7105b870698c84d72'
CHANGED = {'binding.py', 'population-manifest.json', 'run-all.py', 'run-population-once.py'}
EDITS = {
    'run-all.py': [
        ('PASS_ACTUAL2848_ALL816_UNCHANGED_NATIVE_REGRESSIONS', 'PASS_ACTUAL2894_ALL816_UNCHANGED_NATIVE_REGRESSIONS'),
        ('complete_original_and2848_artifact_binding_before_after', 'complete_original_and2894_artifact_binding_before_after'),
    ],
    'run-population-once.py': [
        ('against the actual 2848 image.', 'against the actual 2894 image.'),
        ('entire_actual2848_binding', 'entire_actual2894_binding'),
        ("functions=2848,units=54,prefix='hiazerooverlap2848'", "functions=2894,units=55,prefix='hialeaftriple2894'"),
        ("module.PROFILES['actual2848']", "module.PROFILES['actual2894']"),
        ("'--profile','actual2848'", "'--profile','actual2894'"),
        ('PASS_ACTUAL2848_UNCHANGED_ORIGINAL_POPULATION', 'PASS_ACTUAL2894_UNCHANGED_ORIGINAL_POPULATION'),
        ('complete2848_binding_before_after', 'complete2894_binding_before_after'),
    ],
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(path):
    raw = Path(path).read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def census(root):
    result = {}
    for path in [root, *sorted(root.rglob('*'))]:
        mode = path.lstat().st_mode
        need(not path.is_symlink(), 'no unexpected source symlink')
        row = {'mode': stat.S_IMODE(mode)}
        if stat.S_ISDIR(mode):
            row['type'] = 'directory'
        else:
            need(stat.S_ISREG(mode), 'only original files and directories')
            row.update(type='file', **pin(path))
        result[str(path.relative_to(root))] = row
    return result


def original_manifest(path):
    need(pin(path) == MANIFEST, 'whole immutable archived 189-member manifest')
    with gzip.open(path, 'rb') as stream:
        rows = [json.loads(line) for line in stream]
    expected = {}
    for row in rows:
        name = row.pop('path')
        need(name not in expected and not Path(name).is_absolute() and '..' not in Path(name).parts,
             'unique safe original member')
        expected[name] = row
    need(len(expected) == 189 and sum(r['type'] == 'file' for r in expected.values()) == 158,
         'all original entries and files, without exclusions')
    need(sum(r.get('bytes', 0) for r in expected.values()) == 61620374, 'entire original byte population')
    return expected


def changed_bytes(basis, binding):
    output = {'binding.py': binding.read_bytes()}
    need(pin(binding) == BINDING, 'entire published 2894 complete build reader')
    inverses = {}
    for name, edits in EDITS.items():
        original = (basis / name).read_bytes()
        current = original
        for old, new in edits:
            old, new = old.encode(), new.encode()
            need(current.count(old) == 1 and new not in current, 'one exact wrapper replacement: ' + name)
            current = current.replace(old, new)
        restored = current
        for old, new in reversed(edits):
            old, new = old.encode(), new.encode()
            need(restored.count(new) == 1, 'one exact wrapper inverse: ' + name)
            restored = restored.replace(new, old)
        need(restored == original, 'entire original wrapper inverse: ' + name)
        output[name] = current
        inverses[name] = {'edits': [{'old': a, 'new': b} for a, b in edits],
                          'complete_original_byte_inverse': True}
    old = json.loads((basis / 'population-manifest.json').read_bytes())
    new = dict(old)
    new.update(binding=BINDING, source_sha256=SOURCE, native_sha256=NATIVE,
               schema='heptatorch.typed-leaf-three-axis2894.original816-inputs.v1')
    output['population-manifest.json'] = (json.dumps(new, indent=2, sort_keys=True) + '\n').encode()
    inverse = dict(new)
    for key in ['binding', 'source_sha256', 'native_sha256', 'schema']:
        inverse[key] = old[key]
    need((json.dumps(inverse, indent=2, sort_keys=True) + '\n').encode() ==
         (basis / 'population-manifest.json').read_bytes(), 'complete original raw population manifest inverse')
    need(new['populations'] == old['populations'] and new['cases'] == 816 and len(new['populations']) == 8,
         'all eight original populations and full original reference identities unchanged')
    need(sum(row['cases'] for row in new['populations']) == 816, 'all original cases')
    inverses['population-manifest.json'] = {'only_replaced_fields': ['binding', 'source_sha256', 'native_sha256', 'schema'],
                                          'complete_original_byte_inverse': True}
    inverses['binding.py'] = {'old_complete_reader_preserved_in_basis': pin(basis / 'binding.py'),
                             'new_complete_reader': BINDING,
                             'inverse_by_restoring_complete_preserved_old_reader': True}
    return output, inverses


def verify(basis, manifest, binding, current):
    basis, manifest, binding, current = [Path(p).resolve(strict=True) for p in [basis, manifest, binding, current]]
    expected = original_manifest(manifest)
    before = census(basis)
    need(before == expected, 'entire immutable archived basis, all SHA/bytes/modes/directories')
    replacements, inverses = changed_bytes(basis, binding)
    after = census(current)
    need(set(after) == set(expected), 'exact original 189-entry current tree')
    changed = []
    independent = 0
    parsed = 0
    for name, row in expected.items():
        need(after[name]['mode'] == row['mode'] and after[name]['type'] == row['type'], 'all original modes and types')
        if row['type'] != 'file':
            continue
        source, target = basis / name, current / name
        a, b = source.stat(), target.stat()
        need((a.st_dev, a.st_ino) != (b.st_dev, b.st_ino), 'independent source copy inode')
        independent += 1
        if name in CHANGED:
            need(target.read_bytes() == replacements[name], 'whole explicitly transformed wrapper: ' + name)
            changed.append(name)
        else:
            need(after[name] == row and target.read_bytes() == source.read_bytes(), 'every original unchanged file: ' + name)
        if name.endswith('.py'):
            ast.parse(target.read_bytes(), filename=str(target))
            parsed += 1
    need(set(changed) == CHANGED and independent == 158, 'exactly four changed wrappers, 154 original files')
    need(census(basis) == before and pin(manifest) == MANIFEST and pin(binding) == BINDING,
         'entire original inputs unchanged through complete independent inverse')
    return {'status': 'PASS_COMPLETE_IMMUTABLE2848_TO2894_ORIGINAL816_SOURCE_ADAPTATION_ONLY',
            'basis_version': 2848, 'candidate_version': 2894, 'basis_archive': ARCHIVE,
            'basis_manifest': MANIFEST, 'basis_census': before, 'current_census': after,
            'changed_files': sorted(changed), 'complete_source_inverses': inverses,
            'original_files': 158, 'unchanged_original_files': 154, 'independent_copy_inodes': independent,
            'all_original_modes_preserved': True, 'all_python_sources_AST_parsed': parsed,
            'all_original_population_numerical_observer_and_reference_files_unmodified': True,
            'original_fixture_or_original_numerical_supervisor_source_modified': False,
            'four_outer_profile_or_binding_files_explicitly_modified': True,
            'baseline2849_wrapper_reconstructed': False, 'old2876_unknown_job_restarted': False,
            'actual_native_executed': False, 'prior_native_PASS_transferred': False,
            'full_pytorch_rewrite_complete': False}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated source preparation retaining all assertions')
    expected = original_manifest(args.manifest)
    need(census(args.basis) == expected, 'whole immutable original basis before copying')
    replacements, _ = changed_bytes(args.basis, args.binding)
    shutil.copytree(args.basis, args.output)
    for name, raw in replacements.items():
        (args.output / name).write_bytes(raw)
    result = verify(args.basis, args.manifest, args.binding, args.output)
    with args.report.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2); stream.write('\n')
    print(json.dumps({k: result[k] for k in ['status', 'original_files', 'unchanged_original_files',
                                           'changed_files', 'all_python_sources_AST_parsed']}), flush=True)


if __name__ == '__main__':
    main()
