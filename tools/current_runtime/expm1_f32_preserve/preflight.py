#!/usr/bin/env python3
"""Run the original parser/partition and every fixed compiler unit, without linking or runtime."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
BUILD = '9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
PARTITION = '72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4'
COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent-source', type=Path, required=True)
    ap.add_argument('--compiler', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if not (sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
            and not sys.flags.optimize and __debug__):
        raise ValueError('isolated unoptimized CPython3.12 fixed compiler preflight')
    spec = importlib.util.spec_from_file_location('expm1_preserve_preflight_project', HERE / 'project.py')
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / 'project.py').read_bytes(), str(HERE / 'project.py'),
                 'exec', dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    def bind(path, pin=None):
        path = Path(path)
        raw = p.read(path, pin)
        p.need(path not in watched or watched[path] == raw, 'one complete compiler input identity')
        watched[path] = raw
        return raw
    builder = p.module(HERE.parent / 'build.py', BUILD, 'expm1_preserve_fixed_builder')
    bind(HERE.parent / 'build.py', BUILD)
    partition = HERE.parent / 'partition.py'
    bind(partition, PARTITION)
    parent = bind(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.apply_extension(parent)
    parsed = builder.parse_source(candidate)
    p.need(parsed['functions'] == p.FUNCTIONS and builder.LIMITS['parameters'] == 16,
           'complete original parser and unchanged parameter boundary')
    original = p.base()
    abi = p.module(original.HERE / 'check_source_abi.py',
        original.contract()['local_inputs']['check_source_abi.py'],
        'expm1_preserve_fixed_abi').observe(p, candidate)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    processes = []
    def save(path, value):
        raw = (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()
        with path.open('xb') as stream:
            stream.write(raw)
        return p.sha(raw)
    try:
        source = out / 'aggregate.hepta'
        with source.open('xb') as stream:
            stream.write(candidate)
        bind(source, p.sha(candidate))
        argv = [sys.executable, '-I', '-S', '-B', str(partition), '--runtime', str(source),
                '--name', 'expm1-f32-preserve1104', '--prefix', 'expm1preserve1104',
                '--output', str(out / 'partition')]
        started = time.monotonic()
        r = subprocess.run(argv, cwd=p.ROOT, stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=600, check=False)
        for stream, data in [('stdout', r.stdout), ('stderr', r.stderr)]:
            (out / ('partition.' + stream)).write_bytes(data)
        row = dict(name='original-fixed-partition', argv=argv, exit_code=r.returncode,
                   seconds=time.monotonic() - started, timeout_seconds=600,
                   stdout_bytes=len(r.stdout), stdout_sha256=p.sha(r.stdout), stdout_EOF=True,
                   stderr_bytes=len(r.stderr), stderr_sha256=p.sha(r.stderr), stderr_EOF=True)
        processes.append(row)
        p.need(r.returncode == 0 and not r.stderr, 'original fixed partition success')
        manifest = json.loads(bind(out / 'partition/manifest.json'))
        admission = json.loads(bind(out / 'partition/partition.json'))
        actual, units, summary = builder.check_sources(manifest, out / 'partition', bind)
        p.need(actual == candidate and summary['complete_core_bodies_matched'] == p.FUNCTIONS
               and admission['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN',
               'all executing functions covered by unchanged fixed partition')
        for path, digest in admission['inputs'].items():
            bind(Path(path), digest)
        inspector_path = p.ROOT / 'tools/stack_budget/inspect_stack.py'
        inspector = p.module(inspector_path, builder.INSPECTOR, 'expm1_preserve_original_stack_inspector')
        bind(inspector_path, builder.INSPECTOR)
        tool = out / 'stack-module-compiler'
        tool.write_bytes(bind(args.compiler.resolve(strict=True), COMPILER))
        tool.chmod(0o500)
        objects, views = [], []
        for entry, raw, parsed_unit in units:
            label = entry['name']
            started = time.monotonic()
            r = subprocess.run([str(tool)], input=raw, cwd=out, env={'PATH': ''},
                               capture_output=True, timeout=120, check=False)
            (out / (label + '.hepta')).write_bytes(raw)
            (out / (label + '.o')).write_bytes(r.stdout)
            (out / (label + '.stderr')).write_bytes(r.stderr)
            row = dict(name=label, exit_code=r.returncode, timeout_seconds=120,
                       seconds=time.monotonic() - started,
                       input_sha256=p.sha(raw), input_bytes=len(raw),
                       stdout_bytes=len(r.stdout), stdout_sha256=p.sha(r.stdout), stdout_EOF=True,
                       stderr_bytes=len(r.stderr), stderr_sha256=p.sha(r.stderr), stderr_EOF=True)
            processes.append(row)
            save(out / (label + '.process.json'), row)
            p.need(r.returncode == 0 and not r.stderr and len(r.stdout) >= 64
                   and r.stdout[:6] == b'\x7fELF\x02\x01'
                   and struct.unpack_from('<H', r.stdout, 18)[0] == 62
                   and struct.unpack_from('<H', r.stdout, 16)[0] == 1
                   and len(r.stdout) <= builder.LIMITS['object_bytes'],
                   'actual fixed compiler complete relocatable unit: ' + label)
            views.append(inspector.inspect(raw, r.stdout))
            objects.append(dict(name=label, source_sha256=p.sha(raw),
                                object_sha256=p.sha(r.stdout), object_bytes=len(r.stdout),
                                functions=parsed_unit['functions'], blocks=parsed_unit['blocks']))
        budget = inspector.longest(views)
        p.need(budget['maximum_path_bytes'] <= builder.LIMITS['stack_path_bytes'],
               'same complete native call-stack budget')
        p.need(p.read(tool) == p.read(args.compiler.resolve(strict=True), COMPILER)
               and all(p.read(path) == raw for path, raw in watched.items()),
               'tool snapshot and every complete source input unchanged')
        report = dict(status='PASS_COMPLETE_FIXED_COMPILER_PREFLIGHT_ONLY',
            source_sha256=p.sha(candidate), functions=p.FUNCTIONS, blocks=parsed['blocks'],
            units=len(units), interfaces=abi, original_builder_sha256=BUILD,
            original_partition_sha256=PARTITION, compiler_sha256=COMPILER,
            stack_inspector_sha256=builder.INSPECTOR,
            stack={key: value for key, value in budget.items() if key != 'per_function_path_bytes'},
            objects=objects, processes=processes, all_inputs_unchanged=True,
            complete_inputs={str(path): dict(bytes=len(raw), sha256=p.sha(raw))
                             for path, raw in watched.items()},
            linker_executed=False, native_runtime_executed=False, objects_reused=False,
            numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        save(out / 'report.json', report)
        print(json.dumps({key: report[key] for key in
              ('status', 'source_sha256', 'functions', 'blocks', 'units')}), flush=True)
    except BaseException:
        save(out / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
             processes=processes, native_runtime_executed=False, numerical_qualification_transferred=False))
        raise


if __name__ == '__main__':
    main()
