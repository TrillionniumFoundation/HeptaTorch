"""Reproduce the exact R42 -> R43 nine -> sibling -> pair native composition.

All native computation remains HIA. This entry pins complete input capsules,
checks whole-runtime and whole-unit inverses, and derives the qualified live
client. It cold-builds the final image unless --source-only is selected. It
does not execute or transfer any numerical qualification population.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import types


LOCK_SHA = '4dad8a12b34a32ee5611ad856d2d4974463ce602238b3214469e40fff7c6c046'
BUILDER_SHA = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR_SHA = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
COMPILER_SHA = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER_SHA = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
SOURCE = Path('tools/current_runtime/source')
BUILDER = 'tools/current_runtime/build.py'
INSPECTOR = 'tools/stack_budget/inspect_stack.py'
PAIR_CHANGED = ('binary', 'r41_selfmul_command', 'r41_selfmul_valid', 'backward_command')
ADDED = ('r41_mul_forward', 'r41_mul_backward', 'r41_mul_pair_propagate')
MOVED = ('r41_selfmul_backward', 'r41_selfmul_saved_check',
         'ranknmmad3128_accumulate', 'ranknmmad3128_accumulate_fill')
NEW_UNIT = 'rankn_mul_pair_r43_v2'


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def decoded(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


class Inputs:
    def __init__(self):
        self.raw = {}

    def read(self, path, expected=None):
        require(not any(p.is_symlink() for p in (path, *path.parents)), 'symlink input: ' + str(path))
        with path.open('rb') as stream:
            before = os.fstat(stream.fileno())
            require(stat.S_ISREG(before.st_mode), 'regular input required: ' + str(path))
            raw = stream.read()
            after = os.fstat(stream.fileno())
        fields = lambda s: (s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        require(fields(before) == fields(after), 'input changed during read: ' + str(path))
        require(expected is None or pin(raw)['sha256'] == expected, 'input identity: ' + str(path))
        require(path not in self.raw or self.raw[path] == raw, 'input changed: ' + str(path))
        self.raw[path] = raw
        return raw

    def recheck(self):
        for path, raw in list(self.raw.items()):
            require(self.read(path) == raw, 'bound input changed: ' + str(path))


def snapshot(builder, root, inputs):
    manifest_raw = inputs.read(root/SOURCE/'manifest.json')
    manifest = decoded(manifest_raw)
    runtime, units, check = builder.check_sources(manifest, root/SOURCE, inputs.read)
    files = {BUILDER: inputs.read(root/BUILDER, BUILDER_SHA),
             INSPECTOR: inputs.read(root/INSPECTOR, INSPECTOR_SHA),
             str(SOURCE/'runtime.hepta'): runtime, str(SOURCE/'manifest.json'): manifest_raw}
    files.update({str(SOURCE/entry['path']): raw for entry, raw, _ in units})
    require(len(files) == len(units)+4, 'complete source and helper closure')
    return {'root': root, 'manifest': manifest, 'manifest_raw': manifest_raw,
            'runtime': runtime, 'units': units, 'check': check, 'files': files}


def compose(builder, basis, output, changes, additions, moved, name, expected):
    require(not output.exists(), 'fresh composition output required')
    original = builder.parse_source(basis['runtime'])
    runtime = basis['runtime']
    for function, (before, after) in changes.items():
        require(original['definitions'].get(function) == before and runtime.count(before) == 1,
                'complete exact before body: ' + function)
        require(before != after, 'each declared replacement must change its body')
        runtime = runtime.replace(before, after, 1)
    for function, raw in additions.items():
        require(function not in original['definitions'], 'added function must be new')
        runtime += raw
    complete = builder.parse_source(runtime)
    require(list(complete['definitions']) == list(original['definitions'])+list(additions),
            'exact complete function order and additions')
    require(all(complete['signatures'][n] == sig for n, sig in original['signatures'].items()),
            'all original signatures and effects unchanged')
    require(all(complete['definitions'][n] == body for n, body in original['definitions'].items()
                if n not in changes), 'unrelated complete bodies unchanged')
    require(pin(runtime)['sha256'] == expected['runtime_sha256'], 'complete stage runtime identity')
    inverse = runtime
    for function in reversed(additions):
        raw = additions[function]
        require(inverse.endswith(raw), 'complete appended-function inverse')
        inverse = inverse[:-len(raw)]
    for before, after in reversed(list(changes.values())):
        require(inverse.count(after) == 1, 'unique complete inverse body')
        inverse = inverse.replace(after, before, 1)
    require(inverse == basis['runtime'], 'complete aggregate byte inverse')
    manifest = copy.deepcopy(basis['manifest'])
    files = {BUILDER: basis['files'][BUILDER], INSPECTOR: basis['files'][INSPECTOR],
             str(SOURCE/'runtime.hepta'): runtime}
    old_owner, new_owner, unit_records = {}, {}, []
    for entry, (_, original_unit, parsed) in zip(manifest['units'], basis['units']):
        raw, edits = original_unit, []
        def splice(old, new, kind, at=None):
            nonlocal raw
            if at is None:
                require(old and raw.count(old) == 1, 'unique unit edit: ' + kind)
                at = raw.index(old)
            require(raw[at:at+len(old)] == old, 'exact unit edit position')
            edits.append((at, old, new, kind))
            raw = raw[:at]+new+raw[at+len(old):]
        for function in parsed['definitions']:
            old_owner[function] = entry['name']
        for function, (before, after) in changes.items():
            if function in parsed['definitions']:
                splice(before, after, 'function:'+function)
        relocated = [function for function in moved if function in parsed['definitions']]
        if relocated:
            require(entry['name'] == 'scan3920v1_21' and tuple(relocated) == tuple(moved),
                    'only the four declared whole functions relocate from unit21')
            match = re.search(rb'^exports\(([^\n]+)\)\n', raw, re.M)
            require(match is not None, 'complete export declaration')
            kept = [n for n in match[1].decode().split(',') if n not in moved]
            splice(match[0], ('exports('+','.join(kept)+')\n').encode(), 'exports')
            for function in moved:
                splice(complete['definitions'][function], b'', 'move:'+function)
        present = {n.decode() for n in re.findall(rb'^fn ([A-Za-z_0-9]+)\(', raw, re.M)}
        imports = sorted({n.decode() for n in builder.CALL.findall(raw)}-present)
        for function in imports:
            declaration = complete['definitions'][function].split(b' entry(', 1)[0]+b' external()\n'
            splice(b'', declaration, 'import:'+function, at=raw.index(b'\nfn ')+1)
        restored = raw
        for at, before, after, kind in reversed(edits):
            require(restored[at:at+len(after)] == after, 'inverse unit edit position: ' + kind)
            restored = restored[:at]+before+restored[at+len(after):]
        require(restored == original_unit, 'complete unit byte inverse: ' + entry['name'])
        if edits:
            entry['sha256'] = pin(raw)['sha256']
            entry.pop('expected_object_sha256', None)
            unit_records.append({'name': entry['name'], 'edits': [row[3] for row in edits],
                                 'added_imports': imports, 'moved_definitions': relocated})
        files[str(SOURCE/entry['path'])] = raw
    if additions:
        require(tuple(moved) == MOVED and tuple(additions) == ADDED, 'exact partition additions and moves')
        names = tuple(moved)+tuple(additions)
        bodies = b''.join(complete['definitions'][function] for function in names)
        imports = sorted({n.decode() for n in builder.CALL.findall(bodies)}-set(names))
        declarations = b''.join(complete['definitions'][n].split(b' entry(', 1)[0]+b' external()\n' for n in imports)
        newraw = ('hia-asm.v1 hepta.hia.program.v8 '+NEW_UNIT+'\nexports('+','.join(names)+')\n').encode()+declarations+bodies
        path = 'units/'+NEW_UNIT+'.hepta'
        manifest['units'].insert(-1, {'name': NEW_UNIT, 'path': path, 'sha256': pin(newraw)['sha256']})
        files[str(SOURCE/path)] = newraw
    manifest['name'] = name
    manifest.pop('expected_native_sha256', None)
    manifest['runtime'].update({k: complete[k] for k in ('functions', 'blocks', 'instructions')})
    manifest['runtime']['sha256'] = pin(runtime)['sha256']
    files[str(SOURCE/'manifest.json')] = encoded(manifest)
    restored_manifest = copy.deepcopy(manifest)
    if additions:
        removed = restored_manifest['units'].pop(-2)
        require(removed['name'] == NEW_UNIT, 'inverse removes exactly the new unit')
    restored_manifest['name'] = basis['manifest']['name']
    restored_manifest['runtime'] = copy.deepcopy(basis['manifest']['runtime'])
    if 'expected_native_sha256' in basis['manifest']:
        restored_manifest['expected_native_sha256'] = basis['manifest']['expected_native_sha256']
    for row, before in zip(restored_manifest['units'], basis['manifest']['units']):
        require(row['name'] == before['name'] and row['path'] == before['path'], 'original unit order and paths')
        row['sha256'] = before['sha256']
        if 'expected_object_sha256' in before:
            row['expected_object_sha256'] = before['expected_object_sha256']
    require(encoded(restored_manifest) == basis['manifest_raw'], 'complete manifest byte inverse')
    def candidate_read(path, expected_sha):
        raw = files[str(path.relative_to(output))]
        require(pin(raw)['sha256'] == expected_sha, 'candidate file identity')
        return raw
    _, checked_units, check = builder.check_sources(manifest, output/SOURCE, candidate_read)
    for entry, raw, parsed in checked_units:
        for function in parsed['definitions']:
            new_owner[function] = entry['name']
    require(all(new_owner[n] == (NEW_UNIT if n in moved else owner) for n, owner in old_owner.items()),
            'only declared whole functions change owning units')
    external = sum(sum(n.decode() in parsed['imports'] for n in builder.CALL.findall(raw))
                   for _, raw, parsed in checked_units)
    require(external <= 32768, 'unchanged external-call limit')
    if 'external_calls' in expected:
        require(external == expected['external_calls'], 'exact final external-call count')
    if 'manifest_sha256' in expected:
        require(pin(files[str(SOURCE/'manifest.json')])['sha256'] == expected['manifest_sha256'],
                'exact final complete manifest identity')
    require(len(files) == len(basis['files'])+(1 if additions else 0), 'complete output file count')
    output.mkdir(mode=0o700)
    for relative, raw in files.items():
        path = output/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            require(stream.write(raw) == len(raw), 'complete source write')
        require(path.read_bytes() == raw, 'source readback')
    result = {'status': 'PASS_SOURCE_ONLY', 'runtime_sha256': pin(runtime)['sha256'],
              'functions': complete['functions'], 'units': len(checked_units), 'source_files': len(files),
              'changed_functions': list(changes), 'added_functions': list(additions), 'moved_functions': list(moved),
              'whole_runtime_inverse': True, 'whole_unit_inverses': len(basis['units']),
              'whole_manifest_inverse': True, 'unrelated_function_bodies_unchanged': True,
              'existing_signatures_unchanged': True, 'ownership_moves_exact': True,
              'unit_changes': unit_records, 'external_calls': external, 'remaining_external_calls': 32768-external,
              'limits': builder.LIMITS, 'source_check': check, 'outputs': {p: pin(raw) for p, raw in files.items()}}
    (output/'composition-report.json').write_bytes(encoded(result))
    return result


def derive_client(basis, output, sibling, pair, lock, inputs):
    package = basis/'heptatorch'
    require(package.is_dir(), 'client root must contain heptatorch/')
    paths = sorted(package.rglob('*.py'))
    require(len(paths) == 14 and all(path.parent == package for path in paths),
            'exact flat fourteen-module client closure')
    before = {path.name: inputs.read(path) for path in paths}
    before_index = {name: pin(raw) for name, raw in before.items()}
    require(pin(encoded(before_index))['sha256'] == lock['client14_closure_sha256'],
            'complete original client identity')
    require(pin(before['_tensor.py'])['sha256'] == lock['client_tensor_before_sha256'],
            'original tensor module identity')
    old = inputs.read(sibling/'client-before.txt')
    new = inputs.read(sibling/'client-after.txt')
    shared = dict(before)
    require(shared['_tensor.py'].count(old) == 1, 'unique sibling client splice')
    shared['_tensor.py'] = shared['_tensor.py'].replace(old, new, 1)
    require(pin(shared['_tensor.py'])['sha256'] == lock['client_tensor_sibling_sha256'],
            'complete sibling client tensor identity')
    patch = pair/'live-client-patch-v2'
    incoming = decoded(inputs.read(patch/'before-index.json'))
    outgoing = decoded(inputs.read(patch/'after-index.json'))
    require({name: pin(raw) for name, raw in shared.items()} == incoming,
            'all fourteen complete sibling client modules')
    replacements = decoded(inputs.read(patch/'replacements.json'))
    require(len(replacements) == 4, 'exact live client replacement population')
    after = dict(shared)
    for change in replacements:
        require(set(change) == {'file', 'old', 'new'} and change['file'] in ('_native.py', '_tensor.py'),
                'declared protocol/client-only replacement')
        source, target = change['old'].encode(), change['new'].encode()
        require(source and target and source != target and after[change['file']].count(source) == 1,
                'unique complete live client replacement')
        after[change['file']] = after[change['file']].replace(source, target, 1)
    require({name: pin(raw) for name, raw in after.items()} == outgoing,
            'all fourteen complete final client modules')
    for name in ('_native', '_tensor'):
        require(inputs.read(patch/(name+'.before.py')) == shared[name+'.py'] and
                inputs.read(patch/(name+'.after.py')) == after[name+'.py'],
                'complete module snapshots agree with splices')
    inverse = dict(after)
    for change in reversed(replacements):
        source, target = change['old'].encode(), change['new'].encode()
        require(inverse[change['file']].count(target) == 1, 'unique client inverse fragment')
        inverse[change['file']] = inverse[change['file']].replace(target, source, 1)
    require(inverse == shared, 'complete fourteen-module pair inverse')
    require(inverse['_tensor.py'].count(new) == 1, 'unique sibling client inverse fragment')
    inverse['_tensor.py'] = inverse['_tensor.py'].replace(new, old, 1)
    require(inverse == before, 'complete fourteen-module inverse to original client')
    require({name for name in before if before[name] != after[name]} == {'_native.py', '_tensor.py'},
            'only declared client modules change')
    for name, raw in after.items():
        ast.parse(raw, filename=name)
    output.mkdir(mode=0o700)
    (output/'heptatorch').mkdir(mode=0o700)
    for name, raw in after.items():
        path = output/'heptatorch'/name
        with path.open('xb') as stream:
            require(stream.write(raw) == len(raw), 'complete client write')
        require(path.read_bytes() == raw, 'client readback')
    result = {'status': 'PASS_SOURCE_ONLY', 'modules': 14, 'original': before_index,
              'sibling': incoming, 'final': outgoing, 'complete_two_stage_byte_inverse': True,
              'python_numeric_implementation_added': False, 'result_executable_executed': False}
    (output/'client-report.json').write_bytes(encoded(result))
    return result


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            'run with unoptimized python3 -I -S -B')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for option in ('repo', 'basis', 'sibling', 'pair', 'compiler', 'linker', 'output'):
        parser.add_argument('--'+option, type=Path, required=True)
    parser.add_argument('--client', type=Path, help='optional pinned original fourteen-module client root')
    parser.add_argument('--source-only', action='store_true')
    args = parser.parse_args()
    roots = [value for value in vars(args).values() if isinstance(value, Path)]
    for path in roots:
        require(path.is_absolute() and path == path.resolve(), 'absolute normalized non-symlink path required: '+str(path))
        require(not any(p.is_symlink() for p in (path, *path.parents)), 'no symlink path components')
        if path != args.output:
            require(path.exists(), 'missing input: '+str(path))
            require(args.output not in path.parents and path not in args.output.parents and path != args.output,
                    'output must be disjoint from every input')
    require(not args.output.exists() and args.output.parent.is_dir(), 'fresh output with existing parent required')
    inputs = Inputs()
    here = Path(__file__).resolve().parent
    inputs.read(Path(__file__).resolve())
    lock = decoded(inputs.read(here/'combined-inputs.json', LOCK_SHA))
    require(lock['schema'] == 'heptatorch.r43-combined-inputs.v1', 'combined input schema')
    nine_root = args.repo/'tools/current_runtime/f64_semantics_joint_r43_v1'
    for group, root in (('nine', nine_root), ('sibling', args.sibling), ('pair', args.pair)):
        for relative, identity in lock[group].items():
            path = Path(relative)
            require(not path.is_absolute() and '..' not in path.parts, 'relative capsule path')
            if not args.client and (relative.startswith('live-client-patch-v2/') or relative.startswith('client-')):
                continue
            raw = inputs.read(root/path, identity['sha256'])
            require(len(raw) == identity['bytes'], 'complete capsule byte count')
    inputs.read(args.compiler, COMPILER_SHA)
    inputs.read(args.linker, LINKER_SHA)
    builder = load_module(inputs.read(args.basis/BUILDER, BUILDER_SHA), args.basis/BUILDER, 'combined_build')
    nine = load_module(inputs.read(nine_root/'apply.py'), nine_root/'apply.py', 'combined_nine')
    require(builder.LIMITS == nine.LIMITS and len(builder.LIMITS) == 14, 'all fourteen pinned compiler/linker limits')
    args.output.mkdir(mode=0o700)
    report = {'schema': 'heptatorch.r43-combined-reproduction.v1', 'status': 'CHECKING_SOURCES',
              'stages': {}, 'native_tool_processes': 0, 'historical_qualification_transferred': False,
              'result_executable_executed': False, 'full_pytorch_rewrite_complete': False}
    def checkpoint():
        path = args.output/'reproduction.json.tmp'
        path.write_bytes(encoded(report))
        path.replace(args.output/'reproduction.json')
    checkpoint()
    try:
        applied = nine.apply(args.basis, args.output/'source9')
        require(applied['expected_runtime_sha256'] == lock['stages']['nine']['runtime_sha256'] and
                applied['complete_runtime_inverse'] and applied['complete_unit_inverses'] == 42,
                'complete pinned first-stage inverses')
        for path, identity in applied['accepted_inputs'].items():
            require(pin(inputs.read(Path(path), identity['sha256'])) == identity, 'stable complete nine-stage input')
        report['stages']['nine'] = {key: applied[key] for key in (
            'status', 'expected_runtime_sha256', 'complete_runtime_inverse', 'complete_unit_inverses',
            'module_dependencies_unchanged', 'functions', 'external_calls', 'limits')}
        checkpoint()
        changes = {name: (inputs.read(args.sibling/'before'/(name+'.hepta')),
                          inputs.read(args.sibling/'after'/(name+'.hepta')))
                   for name in ('r41_selfmul_parent', 'r41_selfmul_backward')}
        report['stages']['sibling'] = compose(builder, snapshot(builder, args.output/'source9', inputs),
            args.output/'source-sibling', changes, {}, (), 'f64-selfmul-shared-leaf-r43-v3', lock['stages']['sibling'])
        checkpoint()
        changes = {name: (inputs.read(args.pair/'pair-patch/before'/(name+'.hepta')),
                          inputs.read(args.pair/'pair-patch/after'/(name+'.hepta')))
                   for name in PAIR_CHANGED}
        additions = {name: inputs.read(args.pair/'added'/(name+'.hepta')) for name in ADDED}
        report['stages']['pair'] = compose(builder, snapshot(builder, args.output/'source-sibling', inputs),
            args.output/'source', changes, additions, MOVED, 'rankn-f64-pair-layout-r43-v2', lock['stages']['pair'])
        checkpoint()
        if args.client:
            report['client'] = derive_client(args.client, args.output/'client', args.sibling, args.pair, lock, inputs)
            checkpoint()
        if not args.source_only:
            source = args.output/'source'
            command = [sys.executable, '-I', '-S', '-B', str(source/BUILDER),
                       '--manifest', str(source/SOURCE/'manifest.json'), '--source-root', str(source/SOURCE),
                       '--compiler', str(args.compiler), '--linker', str(args.linker),
                       '--output', str(args.output/'native')]
            report['status'] = 'COLD_BUILDING'
            checkpoint()
            with (args.output/'build.stdout').open('xb') as stdout, (args.output/'build.stderr').open('xb') as stderr:
                process = subprocess.run(command, cwd=args.output, env={'PATH': os.defpath},
                                         stdout=stdout, stderr=stderr, timeout=900, check=False)
            build = decoded((args.output/'native/build.json').read_bytes())
            report['build_exit'] = process.returncode
            require(process.returncode == 0 and build['status'] == 'PASS_NATIVE_BUILD_ONLY', 'successful complete cold build')
            require(len(build['units']) == 43 and len(build['processes']) == 44 and not build['objects_reused'],
                    'forty-three fresh compiles and one fresh link')
            require(build['native_sha256'] == lock['stages']['pair']['native_sha256'], 'exact final image identity')
            native = pin((args.output/'native/heptatorch').read_bytes())
            require(native['sha256'] == lock['stages']['pair']['native_sha256'], 'complete actual native image identity')
            require(not build['result_executable_executed'] and not build['historical_runtime_executed'],
                    'source/build verification executes no numerical runtime')
            report['native'] = native
            report['native_tool_processes'] = 44
        inputs.recheck()
        report['status'] = 'PASS_SOURCE_ONLY' if args.source_only else 'PASS_NATIVE_BUILD_ONLY'
        report['complete_inverse_chain_to_r42'] = True
        report['all_inputs_unchanged'] = True
        report['accepted_inputs'] = {str(path): pin(raw) for path, raw in inputs.raw.items()}
        checkpoint()
        print(json.dumps({'status': report['status'], 'runtime_sha256': lock['stages']['pair']['runtime_sha256'],
              'native_sha256': report.get('native', {}).get('sha256'), 'functions': report['stages']['pair']['functions'],
              'units': report['stages']['pair']['units'], 'external_calls': report['stages']['pair']['external_calls'],
              'client_modules': report.get('client', {}).get('modules', 0), 'runtime_qualified': False}, sort_keys=True))
    except Exception as error:
        report.update(status='FAIL', error_type=type(error).__name__, error=str(error))
        checkpoint()
        raise


if __name__ == '__main__':
    main()
