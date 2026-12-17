#!/usr/bin/env python3
"""Cold-build the HIA legacy three-parameter session linker with independent input/image/workspace limits."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PINS = dict(
    compiler='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f',
    bootstrap_linker='fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b',
    original_runtime='aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16',
    runtime_source='c55e06671af4a8160629691bce14852ee3664e62094c070271bf7eec156634a9',
    runtime_generation1='d6198ac697a58775622534dd03785e1c95ceeac4a89c49fdba2781e94c471c92',
    runtime_authoring='b0adabf3db5bdda3ee46c0c74630938c0f1532e97bc532d65529c3ea0af83ac7',
    bootstrap_source='80748b73685af56ee9640760b866612b65ac0c3cca8a383eb45c90e86fb99747',
    bootstrap_authoring='f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90',
    startup='89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a',
    contract='8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c',
    derivation='b2ca3f0feba95ea4cfa221b9ea0645fbfde89caa1b8956287aa452ea0acac7eb',
    candidate_source='e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5')

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def export(raw):
    first, rest = raw.split(b'\n', 1)
    need(b'exports(' not in raw, 'original source has no declared exports')
    return first + b'\nexports(f0)\n' + rest

def request(obj):
    return b'HIASTKL1' + struct.pack('<3Q', 1, 2, 0) + b'f0' + struct.pack('<Q', len(obj)) + obj

def prefix_binding(image, prefix, call_hole):
    need(len(image) >= len(prefix) and image.startswith(b'\x7fELF'), 'complete output ELF')
    patched = bytearray(prefix)
    struct.pack_into('<Q', patched, 96, len(image))
    struct.pack_into('<Q', patched, 104, len(image))
    patched[call_hole:call_hole + 4] = image[call_hole:call_hole + 4]
    need(image[:len(prefix)] == patched, 'whole native startup, allowing only image size and call relocation')
    displacement = struct.unpack_from('<i', image, call_hole)[0]
    entry = call_hole + 4 + displacement
    need(4096 <= entry < len(image), 'actual call target lies in the linked code image')
    return dict(prefix=identity(prefix), native_prefix=identity(image[:len(prefix)]),
                call_hole=call_hole, call_target_file_offset=entry,
                mutable_prefix_fields=[dict(offset=96, bytes=8), dict(offset=104, bytes=8),
                                       dict(offset=call_hole, bytes=4)],
                all_other_prefix_bytes_equal=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--discovery', action='store_true')
    mode.add_argument('--lock', type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'run with Python -I -S -B and assertions enabled')
    fixed, output = args.inputs.resolve(strict=True), args.output.absolute()
    need(output.resolve() == output, 'canonical output')
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.legacy-session-linker-image16.cold-build.v1', status='FAIL_NATIVE_TOOL_BUILD',
        inputs={}, processes=[], input_bytes=32 << 20, image_bytes=16 << 20, workspace_bytes=32 << 20,
        stack_bytes=8 << 20, original_runtime_reproduced=False, native_identity_locked=False,
        numerical_qualification_transferred=False, original35_qualification=False,
        full_pytorch_rewrite_complete=False)

    def bind(path, pin=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, 'canonical non-symlink input')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), 'regular input')
        raw = path.read_bytes()
        after = path.lstat()
        fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
        need(all(getattr(before, x) == getattr(after, x) for x in fields), 'stable complete input')
        row = dict(**identity(raw), mode=stat.S_IMODE(after.st_mode))
        need(pin is None or row['sha256'] == pin, 'fixed input: ' + str(path))
        need(report['inputs'].setdefault(str(path), row) == row, 'repeated input unchanged')
        return raw

    def native(label, tool, raw, executable=False):
        directory = output / 'processes' / label
        directory.mkdir(parents=True, exist_ok=False)
        tool_raw = bind(tool)
        (directory / 'input.bin').write_bytes(raw)
        row = dict(label=label, argv=[str(tool)], environment={'PATH': ''}, tool=identity(tool_raw),
                   input=identity(raw), deadline_seconds=120, started=False,
                   exit_code=None, stdout_EOF=False, stderr_EOF=False)
        report['processes'].append(row)
        write_json(directory / 'request.json', row)
        write_json(output / 'build.json', report)
        child, stdout, stderr = None, b'', b''
        started = time.monotonic()
        try:
            child = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, env={'PATH': ''})
            row.update(started=True, pid=child.pid)
            birth = Path('/proc/%d/stat' % child.pid).read_bytes()
            fields = birth[birth.rfind(b')') + 2:].split()
            need(int(birth.split(b' ', 1)[0]) == child.pid and int(fields[1]) == os.getpid(),
                 'independent original process birth and parent')
            (directory / 'birth.proc-stat.bin').write_bytes(birth)
            row.update(start_ticks=int(fields[19]), parent_pid=os.getpid(), birth=identity(birth))
            actual = Path('/proc/%d/exe' % child.pid).read_bytes()
            need(actual == tool_raw, 'whole actual process executable')
            (directory / 'actual-exe.bin').write_bytes(actual)
            row['actual_proc_exe'] = identity(actual)
            stdout, stderr = child.communicate(raw, timeout=120)
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
            need(child.returncode == 0 and not stderr and stdout.startswith(b'\x7fELF'),
                 'successful actual HIA tool process: ' + label)
            need(bind(tool) == tool_raw and (directory / 'input.bin').read_bytes() == raw,
                 'whole original executable and request unchanged')
            product = directory / ('tool' if executable else 'object.o')
            product.write_bytes(stdout)
            product.chmod(0o700 if executable else 0o600)
            return product, stdout
        except BaseException:
            row['error'] = traceback.format_exc()
            if child is not None and child.poll() is None:
                child.kill()
                stdout, stderr = child.communicate()
                row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True, forced_cleanup=True)
            raise
        finally:
            (directory / 'stdout.bin').write_bytes(stdout)
            (directory / 'stderr.bin').write_bytes(stderr)
            row.update(stdout=identity(stdout), stderr=identity(stderr), elapsed_seconds=time.monotonic() - started)
            write_json(directory / 'terminal.json', row)
            write_json(output / 'build.json', report)

    try:
        bind(Path(__file__))
        helper_raw = bind(HERE / 'source.py', PINS['derivation'])
        spec = importlib.util.spec_from_file_location('runtime_image16_source', HERE / 'source.py')
        helper = importlib.util.module_from_spec(spec)
        exec(compile(helper_raw, str(HERE / 'source.py'), 'exec'), helper.__dict__)
        contract = json.loads(bind(fixed / 'upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json', PINS['contract']))
        official = {relative: digest for relative, digest in contract['source_identity']['files'].items()
                    if relative.startswith(('hepta/', 'tools/'))}
        need(len(official) == 413, 'complete pinned authoring-support population')
        for relative, digest in official.items():
            bind(fixed / 'upstream' / relative, digest)
        base = fixed / 'stack-build'
        compiler = base / 'native/stack-module-compiler'
        old_linker = base / 'native/stack-linker-linker'
        bind(compiler, PINS['compiler'])
        bind(old_linker, PINS['bootstrap_linker'])
        old_runtime = bind(base / 'native/stack-linker-session', PINS['original_runtime'])
        original = bind(base / 'sources/linker-session/source.hepta', PINS['runtime_source'])
        generation1 = bind(base / 'native/linkers-generation-1/session.hepta', PINS['runtime_generation1'])
        need(export(original) == generation1, 'entire original export-only generation')
        authoring = bind(base / 'sources/linker-linker/authoring.txt', PINS['bootstrap_authoring']).decode()
        original_bootstrap = bind(base / 'sources/linker-linker/source.hepta', PINS['bootstrap_source'])
        runtime_authoring = bind(base / 'sources/linker-session/authoring.txt', PINS['runtime_authoring']).decode()
        startup_raw = bind(fixed / 'startup.py', PINS['startup'])
        spec = importlib.util.spec_from_file_location('runtime_image16_fixed_startup', fixed / 'startup.py')
        startup = importlib.util.module_from_spec(spec)
        exec(compile(startup_raw, str(fixed / 'startup.py'), 'exec'), startup.__dict__)
        sys.path.insert(0, str(fixed / 'upstream'))
        from tools import generate_hia_native_filter as filter_generator
        from tools.generate_hia_selfhost import compact_authoring_cfg, total_scalar_functions
        from tools.generate_hia_elf_linker import LinkerBuilder
        from hepta.hia_agent_assembly import render_assembly, assemble_program

        def render(source):
            nodes = ast.parse(source).body
            names = {node.name: 'f' + str(i) for i, node in enumerate(nodes)}
            signatures = {node.name: ([arg.annotation.id for arg in node.args.args], node.returns.id)
                          for node in nodes}
            total, functions = total_scalar_functions(nodes), []
            for node in nodes:
                builder = LinkerBuilder(node, names, signatures, total)
                builder.statements(node.body)
                functions.append(dict(name=names[node.name], params=[builder.param(v) for v in builder.params],
                    returns=[builder.returns], effects=['read', 'write', 'trap'], entry='b0', blocks=builder.blocks))
            document = compact_authoring_cfg(dict(schema='hepta.hia.program.v8', module='stack_budget_linker',
                                                  functions=functions))
            raw = render_assembly(document).encode()
            need(assemble_program(raw).as_dict() == document, 'complete HIA authoring round trip')
            return raw

        need(render(authoring) == original_bootstrap and render(runtime_authoring) == original,
             'entire original bootstrap and runtime HIA source reproduced')
        old_prefix, old_hole, old_layout, _ = startup.filter_prefix(filter_generator, 8 << 20, 16 << 20, 8 << 20)
        need(old_prefix == bind(base / 'sources/linker-linker/startup-prefix.bin'), 'whole original tool startup')
        application_prefix = bind(base / 'sources/linker-session/startup-prefix.bin',
            '27d9c25564fc72d9fc00998764273937f35e1076b0b4acbdc1f704e8b5d2e253')
        application_layout = json.loads(bind(base / 'sources/linker-session/startup.json',
            '40b91682bb36d22b19a50ae681dc4d7b930007a00df6e5c4ca35b9eedeb5bf10'))
        need(application_layout['prefix_bytes'] == len(application_prefix) == 1272
             and application_layout['prefix_sha256'] == sha(application_prefix)
             and application_layout['step']['parameters'] == ['readbuf', 'mutbuf', 'buffer']
             and application_layout['step']['results'] == ['buffer', 'u32']
             and application_layout['step_call_hole'] == 686
             and application_layout['close_call_hole'] == 1144,
             'whole unchanged three-parameter owned-session application startup')
        report['original_runtime_startup_binding'] = prefix_binding(old_runtime, old_prefix, old_hole)
        report['original_tool_startup'] = old_layout
        report['unchanged_application_startup'] = application_layout
        _, object_bytes = native('01-compile-original-runtime', compiler, generation1)
        _, reproduced = native('02-link-original-runtime', old_linker, request(object_bytes), True)
        need(reproduced == old_runtime, 'whole original runtime executable reproduced byte for byte')
        report['original_runtime_reproduced'] = True

        prefix, hole, layout, prefix_authoring = startup.filter_prefix(filter_generator, 8 << 20, 32 << 20, 32 << 20)
        header = ['def headers(o:mutbuf, w:mutbuf) -> u64:']
        for at in range(0, len(prefix), 8):
            block = prefix[at:at + 8]
            header.append('    write(o, %d, %d, %d)' % (at, int.from_bytes(block, 'little'), len(block)))
        header += ['    put(o, 96, get(w, 64))', '    put(o, 104, get(w, 64))',
                   '    write(o, %d, get(w, 88) - %d, 4)' % (hole, hole + 4), '    return 0']
        node = next(node for node in ast.parse(authoring).body if node.name == 'headers')
        old_header, new_header = ast.get_source_segment(authoring, node), '\n'.join(header)
        need(authoring.count(old_header) == 1, 'unique original bootstrap headers')
        changed = authoring.replace(old_header, new_header, 1)
        need(changed.count(new_header) == 1 and changed.replace(new_header, old_header, 1) == authoring,
             'whole original bootstrap authoring inverse')
        before_nodes = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(authoring).body}
        after_nodes = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(changed).body}
        need(before_nodes.keys() == after_nodes.keys()
             and [n for n in before_nodes if before_nodes[n] != after_nodes[n]] == ['headers'],
             'only the bootstrap headers function changes')
        bootstrap = render(changed)
        before_functions, after_functions = helper.functions(original_bootstrap), helper.functions(bootstrap)
        need(before_functions.keys() == after_functions.keys()
             and [n for n in before_functions if before_functions[n] != after_functions[n]] == ['f6'],
             'all 43 other bootstrap HIA functions remain byte identical')
        candidate, admission = helper.transform(original)
        need(sha(candidate) == PINS['candidate_source'], 'frozen nine-constant runtime candidate')
        (output / 'bootstrap-authoring.txt').write_text(changed)
        (output / 'bootstrap.hepta').write_bytes(export(bootstrap))
        (output / 'tool-startup-prefix.bin').write_bytes(prefix)
        (output / 'tool-startup-authoring.txt').write_text(prefix_authoring)
        (output / 'runtime.hepta').write_bytes(export(candidate))
        (output / 'runtime-without-exports.hepta').write_bytes(candidate)
        write_json(output / 'source-admission.json', admission)
        report.update(source_admission=admission, bootstrap_source=identity(export(bootstrap)),
            runtime_compilation_source=identity(export(candidate)),
            complete_bootstrap_authoring_inverse=True, bootstrap_changed_functions=['headers'],
            bootstrap_unchanged_hia_functions=43, new_tool_startup=layout,
            application_startup_and_packed_abi_unchanged=True)
        _, object_bytes = native('03-compile-bootstrap', compiler, export(bootstrap))
        bridge, _ = native('04-link-bootstrap', old_linker, request(object_bytes), True)
        _, object_bytes = native('05-compile-runtime-image16', compiler, export(candidate))
        _, executable = native('06-link-runtime-image16', bridge, request(object_bytes), True)
        report['new_tool_startup_binding'] = prefix_binding(executable, prefix, hole)
        need(sha(executable) != PINS['original_runtime'], 'new runtime tool has its own identity')
        if args.lock:
            lock = json.loads(bind(args.lock))
            need(lock['schema'] == 'heptatorch.legacy-session-linker-image16.native-lock.v1'
                 and lock['source_helper_sha256'] == PINS['derivation']
                 and lock['candidate_source_sha256'] == PINS['candidate_source']
                 and lock['original_runtime_sha256'] == PINS['original_runtime']
                 and lock['input_bytes'] == 32 << 20 and lock['image_bytes'] == 16 << 20
                 and lock['workspace_bytes'] == 32 << 20 and lock['stack_bytes'] == 8 << 20
                 and lock['native'] == identity(executable), 'complete independently declared runtime tool lock')
            report['native_identity_locked'] = True
            report['lock'] = lock
        product = output / 'stack-linker-legacy-session-image16'
        product.write_bytes(executable)
        product.chmod(0o700)
        report['native'] = identity(executable)
        imported = {}
        for name, module in list(sys.modules.items()):
            filename = getattr(module, '__file__', None)
            if not filename:
                continue
            path = Path(filename).absolute()
            if path.is_relative_to(fixed / 'upstream'):
                relative = str(path.relative_to(fixed / 'upstream'))
                need(relative in official, 'unlisted imported authoring source: ' + relative)
                bind(path, official[relative])
                imported[name] = relative
        report['actual_upstream_imports'] = imported
        for name, row in list(report['inputs'].items()):
            bind(Path(name), row['sha256'])
        report.update(status='PASS_LOCKED_NATIVE_LEGACY_SESSION_IMAGE16_BUILD' if args.lock
                      else 'PASS_UNPINNED_NATIVE_LEGACY_SESSION_IMAGE16_DISCOVERY',
                      complete_inputs_unchanged=True, official_upstream_file_count=len(official),
                      original_git_checkout_reconstructed=False)
    except BaseException:
        report['error'] = traceback.format_exc()
        write_json(output / 'build.json', report)
        raise
    write_json(output / 'build.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'native', 'original_runtime_reproduced',
                                                  'native_identity_locked', 'official_upstream_file_count')}))

if __name__ == '__main__':
    main()
