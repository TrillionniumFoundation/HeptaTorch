"""Compose complete F64 semantic repairs on the qualified R42 HIA source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types


SOURCE = Path('tools/current_runtime/source')
BUILDER = 'tools/current_runtime/build.py'
INSPECTOR = 'tools/stack_budget/inspect_stack.py'
BUILDER_SHA = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR_SHA = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
BASIS_MANIFEST_SHA = 'c46c16eddf03809cbf6c947ea877191bb8dfa2d31a99eee21a2c1f2fecaa08e8'
BASIS_RUNTIME_SHA = 'b3e409cb0691f421e731c0313581e3d2a3fab5aa30f3fdaa793ffb4f0a161597'
LIMITS = {'source_bytes': 1048576, 'object_bytes': 1048576,
          'functions': 256, 'blocks': 2560, 'blocks_per_function': 256,
          'instructions': 8192, 'parameters': 16, 'results': 3,
          'objects': 64, 'link_bytes': 33554432, 'image_bytes': 16777216,
          'stack_path_bytes': 8384512, 'stack_bytes': 8388608, 'stack_reserve_bytes': 4096}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def digest(value):
    require(isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value), 'lowercase SHA-256 required')
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()


def apply(basis, output):
    require(basis.is_absolute() and output.is_absolute(), 'absolute paths required')
    for path in (basis, output):
        require(not any(part.is_symlink() for part in (path, *path.parents)), 'symlink path: ' + str(path))
        require(path == path.resolve(), 'normalized path required: ' + str(path))
    require(basis.is_dir(), 'basis directory required')
    require(not output.exists(), 'output must be absent')
    require(basis != output and basis not in output.parents and output not in basis.parents,
            'disjoint input and output required')
    package = Path(__file__).absolute().parent
    accepted = {}

    def read(path, expected=None):
        require(not any(part.is_symlink() for part in (path, *path.parents)), 'symlink input: ' + str(path))
        with path.open('rb') as stream:
            before = os.fstat(stream.fileno())
            require(stat.S_ISREG(before.st_mode), 'regular input required: ' + str(path))
            raw = stream.read()
            after = os.fstat(stream.fileno())
        require((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
                (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                'input changed during read: ' + str(path))
        require(expected is None or pin(raw)['sha256'] == digest(expected), 'input identity: ' + str(path))
        require(path not in accepted or accepted[path] == raw, 'input changed: ' + str(path))
        accepted[path] = raw
        return raw

    read(Path(__file__).absolute())
    patch = json.loads(read(package/'PATCH.json'), object_pairs_hook=unique_object)
    require(set(patch) == {'schema', 'name', 'basis_manifest_sha256', 'basis_runtime_sha256',
                          'expected_runtime_sha256', 'expected_native_sha256', 'functions'}, 'patch fields')
    require(patch['schema'] == 'heptatorch.f64-semantics-joint.patch.r43.v1', 'patch schema')
    require(isinstance(patch['name'], str) and patch['name'], 'patch profile name')
    require(patch['basis_manifest_sha256'] == BASIS_MANIFEST_SHA and
            patch['basis_runtime_sha256'] == BASIS_RUNTIME_SHA, 'qualified R42 basis identities')
    expected_runtime = digest(patch['expected_runtime_sha256'])
    expected_native = digest(patch['expected_native_sha256'])
    require(isinstance(patch['functions'], dict) and patch['functions'], 'complete function patch map')
    builder_raw = read(basis/BUILDER, BUILDER_SHA)
    inspector_raw = read(basis/INSPECTOR, INSPECTOR_SHA)
    builder = types.ModuleType('heptatorch_r43_pinned_builder')
    builder.__file__ = str(basis/BUILDER)
    exec(compile(builder_raw, builder.__file__, 'exec'), builder.__dict__)
    require(builder.LIMITS == LIMITS and len(LIMITS) == 14, 'all fourteen original limits unchanged')
    manifest_raw = read(basis/SOURCE/'manifest.json', BASIS_MANIFEST_SHA)
    manifest = json.loads(manifest_raw, object_pairs_hook=unique_object)
    runtime, units, original_check = builder.check_sources(manifest, basis/SOURCE, read)
    require(pin(runtime)['sha256'] == BASIS_RUNTIME_SHA and len(units) == 42, 'complete R42 basis required')
    original = builder.parse_source(runtime)
    transformed, changes = runtime, {}
    for name, record in patch['functions'].items():
        require(set(record) == {'before', 'after'}, 'function patch fields: ' + name)
        bodies = {}
        for side in ('before', 'after'):
            spec = record[side]
            require(set(spec) == {'path', 'sha256', 'bytes'}, 'body identity fields: ' + name)
            raw = read(builder.relative(package, spec['path']), spec['sha256'])
            require(type(spec['bytes']) is int and len(raw) == spec['bytes'], 'body byte extent: ' + name)
            bodies[side] = raw
        before, after = bodies['before'], bodies['after']
        require(original['definitions'].get(name) == before and transformed.count(before) == 1,
                'exact original function: ' + name)
        require(before != after, 'unchanged patch function: ' + name)
        transformed = transformed.replace(before, after, 1)
        changes[name] = (before, after)
    candidate = builder.parse_source(transformed)
    require(candidate['signatures'] == original['signatures'], 'unchanged signatures and effects')
    require(list(candidate['definitions']) == list(original['definitions']), 'unchanged complete function order')
    require({name for name in original['definitions']
             if candidate['definitions'][name] != original['definitions'][name]} == set(changes),
            'only declared complete functions may change')
    require(pin(transformed)['sha256'] == expected_runtime, 'complete candidate runtime identity')
    inverse = transformed
    for before, after in changes.values():
        require(inverse.count(after) == 1, 'unique inverse function')
        inverse = inverse.replace(after, before, 1)
    require(inverse == runtime, 'complete runtime byte inverse')

    files = {BUILDER: builder_raw, INSPECTOR: inspector_raw, str(SOURCE/'runtime.hepta'): transformed}
    changed_units, added_imports = [], {}
    for entry, raw, parsed in units:
        replacement = raw
        local = [name for name in changes if name in parsed['definitions']]
        for name in local:
            before, after = changes[name]
            require(replacement.count(before) == 1, 'complete owner function: ' + name)
            replacement = replacement.replace(before, after, 1)
        declarations = b''
        if local:
            targets = {target.decode() for target in builder.CALL.findall(replacement)}
            added = sorted(targets-parsed['signatures'].keys())
            require(set(added) <= original['definitions'].keys(), 'new callee must already exist in runtime')
            declarations = b''.join(original['definitions'][name].split(b' entry(', 1)[0]
                                    + b' external()\n' for name in added)
            if declarations:
                position = replacement.index(b'\nfn ')+1
                replacement = replacement[:position]+declarations+replacement[position:]
            added_imports[entry['name']] = added
            changed_units.append(entry['name'])
            entry.pop('expected_object_sha256', None)
        restored = replacement
        if declarations:
            require(restored.count(declarations) == 1, 'unique added declarations')
            restored = restored.replace(declarations, b'', 1)
        for name in local:
            before, after = changes[name]
            require(restored.count(after) == 1, 'complete unit inverse: ' + name)
            restored = restored.replace(after, before, 1)
        require(restored == raw, 'unit byte inverse: ' + entry['name'])
        entry['sha256'] = pin(replacement)['sha256']
        files[str(SOURCE/entry['path'])] = replacement
    manifest['name'] = patch['name']
    manifest['expected_native_sha256'] = expected_native
    manifest['runtime'].update(sha256=expected_runtime, instructions=candidate['instructions'], blocks=candidate['blocks'])
    files[str(SOURCE/'manifest.json')] = encoded(manifest)

    def candidate_read(path, expected):
        raw = files[str(path.relative_to(basis))]
        require(pin(raw)['sha256'] == expected, 'candidate input identity')
        return raw

    _, candidate_units, source_check = builder.check_sources(manifest, basis/SOURCE, candidate_read)
    require(source_check['module_dependencies'] == original_check['module_dependencies'],
            'unchanged module dependency graph')
    external_calls = sum(sum(target.decode() in parsed['imports'] for target in builder.CALL.findall(raw))
                         for _, raw, parsed in candidate_units)
    require(external_calls <= 32768, 'original external-call budget')
    require(len(files) == 46, 'complete 46-file runtime and tool closure')
    require(all(read(path) == raw for path, raw in list(accepted.items())), 'stable accepted inputs')
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    for relative, raw in files.items():
        path = output/relative
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with path.open('xb') as stream:
            require(stream.write(raw) == len(raw), 'complete source write')
        path.chmod(0o600)
        require(path.read_bytes() == raw, 'complete source readback')
    report = {'schema': 'heptatorch.f64-semantics-joint.apply.r43.v1', 'status': 'PASS_SOURCE_ONLY',
              'changed_functions': list(changes), 'changed_units': changed_units, 'added_imports': added_imports,
              'functions': candidate['functions'], 'unchanged_functions': candidate['functions']-len(changes),
              'complete_runtime_inverse': True, 'complete_unit_inverses': len(units),
              'module_dependencies_unchanged': True, 'limits': LIMITS,
              'instruction_delta': candidate['instructions']-original['instructions'],
              'external_calls': external_calls, 'remaining_external_calls': 32768-external_calls,
              'expected_runtime_sha256': expected_runtime, 'expected_native_sha256': expected_native,
              'source_check': source_check, 'outputs': {name: pin(raw) for name, raw in files.items()},
              'accepted_inputs': {str(path): pin(raw) for path, raw in accepted.items()},
              'native_executions': 0, 'full_pytorch_rewrite_complete': False}
    require(all(read(path) == raw for path, raw in list(accepted.items())), 'inputs unchanged after transform')
    (output/'apply-report.json').write_bytes(encoded(report))
    return report


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            'run with unoptimized python3 -I -S -B')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--basis', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = apply(args.basis, args.output)
    print(json.dumps({key: report[key] for key in ('status', 'changed_functions', 'changed_units',
                     'functions', 'instruction_delta', 'external_calls', 'remaining_external_calls')}, sort_keys=True))


if __name__ == '__main__':
    main()
