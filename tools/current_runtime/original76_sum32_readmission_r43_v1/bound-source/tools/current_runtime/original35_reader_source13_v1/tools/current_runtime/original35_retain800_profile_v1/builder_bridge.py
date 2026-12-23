#!/usr/bin/env python3
"""Full original build-reader source inverses for the actual3395fma image16 producer.

Every runtime admission still reads the original physical build receipt.  This
module proves which complete producer made that receipt; it does not manufacture
a build.json, change a native result, or run a compiler.
"""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASIS_BUILD = '9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
BASIS_QUALIFICATION = 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6'
STAGED_BUILD = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
ACTUAL_EFFECTIVE = 'f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e'
PRODUCER_ROOT = Path('/tmp/HeptaTorch-original35-retain800-ai395-materials-v2/actual-v1/restored/actual/build/inputs/build-basis/package/capacity/frozen-builder')
PRODUCERS = {
    'tools/current_runtime/linker_input32_v1/portable.py':
        (18771, '1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'),
    'tools/current_runtime/linker_image16_v1/portable.py':
        (3844, '26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c'),
    'tools/current_runtime/linker_image16_v1/native-lock.json':
        (1029, '90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'),
}
BUILD_EDITS = (
    ('actual independently reproduced image16 linker',
     '761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e',
     '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'),
    ('whole actual dense Owner support unit',
     '867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86',
     '7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'),
    ('actual link input and stricter separate image bound',
     '"objects": 64, "link_bytes": 8388608, "stack_path_bytes": 8384512,',
     '"objects": 64, "link_bytes": 33554432, "image_bytes": 16777216, "stack_path_bytes": 8384512,'),
    ('retain the explicit sixteen MiB output image bound',
     'len(image) <= LIMITS["link_bytes"]', 'len(image) <= LIMITS["image_bytes"]'),
)


def need(ok, message):
    if not ok:
        raise ValueError('actual3395fma builder bridge: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def derive(original, edits):
    actual, records = original, []
    for label, before, after in edits:
        before, after = before.encode(), after.encode()
        need(actual.count(before) == 1, 'one complete forward context: ' + label)
        offset = actual.index(before)
        records.append(dict(label=label, offset=offset, before=before.decode(), after=after.decode()))
        actual = actual[:offset] + after + actual[offset+len(before):]
    inverse = actual
    for row in reversed(records):
        before, after, offset = row['before'].encode(), row['after'].encode(), row['offset']
        need(inverse[offset:offset+len(after)] == after, 'exact complete inverse context')
        inverse = inverse[:offset] + before + inverse[offset+len(after):]
    need(inverse == original, 'all bytes of the original file are recovered')
    return actual, dict(original=pin(original), derived=pin(actual), edits=records,
                        whole_original_inverse=True)


def staged_builder(bind):
    bind(Path(__file__).resolve())
    original = bind(HERE / 'basis-build.py', BASIS_BUILD)
    need(len(original) == 18770, 'the complete original build.py')
    actual, proof = derive(original, BUILD_EDITS)
    need(len(actual) == 18797 and sha(actual) == STAGED_BUILD, 'complete explicit source-checking builder')
    return actual, proof


def admit_builder(built, builder_raw, bind):
    """Replace only the obsolete build.py input-name identity with full derivation."""
    need(__debug__ and not sys.flags.optimize, 'all original assertions enabled')
    staged, stage_proof = staged_builder(bind)
    need(builder_raw == staged, 'executed source checker is exactly the whole original-derived checker')
    originals, physical = {}, {}
    for relative, (size, digest) in PRODUCERS.items():
        path = PRODUCER_ROOT / relative
        need(built['inputs'].get(str(path)) == dict(bytes=size, sha256=digest),
             'actual cold receipt binds the entire real producer: ' + relative)
        raw = bind(path, digest)
        need(len(raw) == size, 'entire actual producer length')
        originals[path] = raw
        physical[str(path)] = pin(raw)
    wrapper = PRODUCER_ROOT / 'tools/current_runtime/linker_image16_v1/portable.py'
    module = types.ModuleType('full35_actual3395fma_complete_image16_producer')
    module.__file__ = str(wrapper)
    exec(compile(originals[wrapper], str(wrapper), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    effective, actual_proof, lock_raw = module.derive()
    need(sha(effective) == ACTUAL_EFFECTIVE and built['linker_image16_derivation'] == actual_proof,
         'cold report agrees with the fully executed original image16 source derivation')
    need(lock_raw == originals[PRODUCER_ROOT / 'tools/current_runtime/linker_image16_v1/native-lock.json'],
         'the original image16 lock is read in full')
    projected, projection = derive(effective, (
        ('the original relative depth in the staged source checker',
         'ROOT = Path(__file__).resolve().parents[3]', 'ROOT = Path(__file__).resolve().parents[2]'),
        ('source checker does not execute main; preserve actual extra input binding in its separate producer proof',
         '        bind(_IMAGE16_WRAPPER, _IMAGE16_WRAPPER_SHA)\n'
         '        bind(_IMAGE16_LOCK, _IMAGE16_LOCK_SHA)\n', ''),
        ('source checker does not create a receipt; preserve the actual receipt proof separately',
         '    report["linker_image16_derivation"] = _IMAGE16_DERIVATION\n', ''),
    ))
    need(projected == staged, 'complete actual producer minus only declared path/report bindings is the checker')
    for path, raw in originals.items():
        need(bind(path, sha(raw)) == raw, 'all physical original producers unchanged after derivation')
    return dict(schema='heptatorch.full35.actual3836.complete-builder-bridge.v1',
        original_builder_inverse=stage_proof, actual_producer_derivation=actual_proof,
        complete_actual_to_staged_inverse=projection, physical_producers=physical,
        returned_original_build_receipt_unchanged=True, no_build_metadata_projection=True,
        compiler_executed=False, native_executed=False, numerical_qualification_transferred=False)


def qualification_recipe(original, profile, bind):
    """Return exact source edits, including all three generic successor metadata edits."""
    bridge_raw = bind(Path(__file__).resolve())
    basis = bind(HERE / 'basis-qualification.py', BASIS_QUALIFICATION)
    need(original == basis and len(basis) == 7806, 'complete original qualification source')
    need(profile['functions'] == 3632 and profile['units'] == len(profile['object_sha256']) == 31
         and profile['source_sha256'] == '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
         and profile['native_sha256'] == 'b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',
         'only the independently admitted complete actual3836 projection profile')
    before = ('    require(any(Path(path).name == "build.py" and row["sha256"] == sha(builder_raw)\n'
              '                for path, row in built["inputs"].items()), "build did not use the current builder")\n')
    after = ('    bridge_path = ROOT / "tools/current_runtime/original35_retain800_profile_v1/builder_bridge.py"\n'
             '    bridge_raw = bind(bridge_path, ' + repr(sha(bridge_raw)) + ')\n'
             '    bridge = types.ModuleType("original35_actual3395fma_full_builder_bridge")\n'
             '    bridge.__file__ = str(bridge_path)\n'
             '    exec(compile(bridge_raw, str(bridge_path), "exec", dont_inherit=True, optimize=0), bridge.__dict__)\n'
             '    bridge.admit_builder(built, builder_raw, bind)\n')
    edits = (
        ('explicit actual source partition manifest',
         'PROFILE_PATH = ROOT / "tools/current_runtime/source/manifest.json"',
         'PROFILE_PATH = Path(' + repr(profile['source_manifest']) + ')'),
        ('explicit actual cold executable identity', 'IMAGE = PROFILE["expected_native_sha256"]',
         'IMAGE = ' + repr(profile['native_sha256'])),
        ('each actual object retains its independently bound cold-build identity',
         'unit["object_sha256"] == entry["expected_object_sha256"]',
         'unit["object_sha256"] == ' + repr(dict(sorted(profile['object_sha256'].items()))) + '[name]'),
        ('actual image16 linker identity',
         'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"',
         'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"'),
        ('whole actual image16 producer proof replaces obsolete basename identity only', before, after),
    )
    _, proof = derive(original, edits)
    return dict(changed_definitions=['admit_build'], injection=False,
        replacements=[dict(label=label, before=before, after=after, count=1) for label,before,after in edits]), proof


def expected_physical_paths(repository, directory, manifest_path, manifest):
    """Reconstruct every unique path read through the original F64/Half bound callback."""
    repository, directory, manifest_path = map(Path, (repository, directory, manifest_path))
    need(all(path.is_absolute() for path in (repository, directory, manifest_path)),
         'actual absolute repository, native tree and original partition manifest')
    source_root = manifest_path.parent
    paths = [repository / 'tools/current_runtime/qualification.py', manifest_path,
             repository / 'tools/current_runtime/build.py', source_root / manifest['runtime']['path'],
             repository / 'tools/stack_budget/inspect_stack.py']
    paths += [source_root / entry['path'] for entry in manifest['units']]
    paths += [directory / name for name in ('build.json', 'runtime.hepta', 'manifest.json',
              'toolchain/stack-module-compiler', 'toolchain/stack-linker-session',
              'link.request.bin', 'heptatorch', 'link.stderr')]
    paths += [directory / (entry['name'] + suffix) for entry in manifest['units']
              for suffix in ('.hepta', '.o', '.stderr')]
    paths += [repository / 'tools/current_runtime/original35_retain800_profile_v1' / name
              for name in ('builder_bridge.py', 'basis-build.py')]
    paths += [PRODUCER_ROOT / relative for relative in PRODUCERS]
    need(len(manifest['units']) == 31 and len(paths) == len(set(paths)) == 4 * 31 + 18,
         'all 137 original generic paths and five whole-producer paths for actual31 units')
    need(all(path.is_absolute() and '..' not in path.parts for path in paths), 'contained complete physical census')
    return sorted(str(path) for path in paths)
