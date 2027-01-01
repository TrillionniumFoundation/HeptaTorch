#!/usr/bin/env python3
"""Run the exact original and formal-only unit through the unchanged compiler."""
import argparse, hashlib, importlib.util, json, os, resource, signal, subprocess, sys, time, traceback
from pathlib import Path

COMPILER = {'bytes': 729088, 'sha256': 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'}
SOURCE = {'bytes': 239787, 'sha256': '5e3a086bb7400196868665e4fe474cd5ea6d9479718c8465cb8d7a7e3006f88d'}
SUCCESSOR = {'bytes': 239777, 'sha256': '05a8e898f1c134ea57763525ed19a5e31199bda6e6edd1e30f13b9d421b638c2'}
LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256, blocks=2560,
              blocks_per_function=256, instructions=8192, parameters=16, results=3,
              objects=64, link_bytes=33554432, image_bytes=16777216,
              stack_path_bytes=8384512, stack_bytes=8388608, stack_reserve_bytes=4096)


def need(value, message):
    if not value: raise AssertionError(message)


def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def encoded(value): return (json.dumps(value, sort_keys=True, indent=2)+'\n').encode()
def write(path, value): path.write_bytes(encoded(value))


def child(tool, raw, directory):
    directory.mkdir(); (directory/'stdin.hepta').write_bytes(raw)
    before = resource.getrusage(resource.RUSAGE_CHILDREN); started = time.monotonic()
    p = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         cwd=directory, env={'PATH': ''}, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = p.communicate(raw, timeout=120)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(p.pid, signal.SIGKILL)
        stdout, stderr = p.communicate()
    elapsed = time.monotonic()-started; after = resource.getrusage(resource.RUSAGE_CHILDREN)
    (directory/'stdout.bin').write_bytes(stdout); (directory/'stderr.bin').write_bytes(stderr)
    try:
        os.killpg(p.pid, 0); gone = False
    except ProcessLookupError:
        gone = True
    record = {'argv': [str(tool)], 'cwd': str(directory), 'env': {'PATH': ''},
              'pid': p.pid, 'exit_code': p.returncode, 'elapsed_seconds': elapsed,
              'cpu_seconds': after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
              'input': pin(raw), 'stdout': pin(stdout), 'stderr': pin(stderr),
              'stdout_EOF': True, 'stderr_EOF': True, 'reaped': p.returncode is not None,
              'process_group_gone': gone, 'timed_out': timed_out, 'timeout_seconds': 120,
              'automatic_retry': False}
    write(directory/'PROCESS.json', record)
    need(not timed_out and gone and p.returncode is not None, 'complete bounded compiler process')
    return record, stdout, stderr


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('compiler', 'unit', 'preparer', 'output'): p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args(); tool, unit, preparer, out = [v.resolve() for v in
        (a.compiler, a.unit, a.preparer, a.output)]
    need(not out.exists() and not sys.flags.optimize, 'fresh output and active assertions')
    original, compiler_bytes, prepare_bytes = unit.read_bytes(), tool.read_bytes(), preparer.read_bytes()
    need(pin(original) == SOURCE and pin(compiler_bytes) == COMPILER, 'entire original source and compiler')
    spec = importlib.util.spec_from_file_location('frozen_formal_producer', preparer)
    P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    changed, patch = P.transform(original)
    need(pin(changed) == SUCCESSOR, 'exact declared formal-only successor')
    out.mkdir(parents=True)
    report = {'schema': 'heptatorch.current4512.entry-binding.native-pair.v1', 'status': 'RUNNING',
              'compiler': COMPILER, 'original_source': SOURCE, 'successor_source': SUCCESSOR,
              'preparer': pin(prepare_bytes), 'runner': pin(Path(__file__).read_bytes()),
              'limits': LIMITS, 'outer_resource_policy': {'authority': 'external_h_driver',
                 'timeout_seconds': 600, 'memory_max_bytes': 4294967296},
              'compiler_processes': [], 'full64plus1_build_performed': False,
              'linker_executed': False, 'application_executed': False,
              'original_SOURCE_gate_executed': False, 'full_pytorch_rewrite_complete': False}
    write(out/'PLAN.json', {'variants': ['original_complete_unit24', 'formal_only_complete_unit24'],
                          'expected_exit_codes': [2, 0], 'one_frozen_compiler': COMPILER,
                          'source_pins': [SOURCE, SUCCESSOR], 'limits': LIMITS})
    write(out/'PATCH.json', patch); (out/'prepare.py').write_bytes(prepare_bytes)
    (out/'compile_pair.py').write_bytes(Path(__file__).read_bytes())
    write(out/'REPORT.json', report)
    try:
        for name, raw, expected in [('original_complete_unit24', original, 2),
                                    ('formal_only_complete_unit24', changed, 0)]:
            process, stdout, stderr = child(tool, raw, out/name)
            row = {'name': name, 'expected_exit_code': expected, **process}
            report['compiler_processes'].append(row); write(out/'REPORT.json', report)
            need(process['exit_code'] == expected and stderr == b'', 'exact original/corrected compiler result')
            if expected == 2:
                need(stdout == b'', 'original failure has no object bytes')
            else:
                need(stdout[:6] == b'\x7fELF\x02\x01' and 0 < len(stdout) <= LIMITS['object_bytes'],
                     'bounded ELF64 little-endian object from corrected full unit')
                need(int.from_bytes(stdout[16:18], 'little') == 1 and int.from_bytes(stdout[18:20], 'little') == 62,
                     'actual x86_64 relocatable ELF object')
        need(unit.read_bytes() == original and tool.read_bytes() == compiler_bytes
             and preparer.read_bytes() == prepare_bytes, 'all original inputs unchanged')
        before = patch['native_functions'][P.NAME]['before']['text'].encode()
        after = patch['native_functions'][P.NAME]['after']['text'].encode()
        need(changed.replace(after, before, 1) == original, 'full-unit inverse is exact original failing input')
        report.update(status='PASS_ORIGINAL_REFUSAL_AND_CORRECTED_UNIT', compiler_executed=True,
                      all_inputs_unchanged=True, full_unit_inverse_exact=True,
                      original_compile_status='FAIL', corrected_single_unit_compile_status='PASS')
    except BaseException:
        report.update(status='FAIL_FOCUSED_COMPILER_DIAGNOSTIC', error=traceback.format_exc())
    write(out/'REPORT.json', report); print(json.dumps(report, sort_keys=True), flush=True)
    return 0 if report['status'] == 'PASS_ORIGINAL_REFUSAL_AND_CORRECTED_UNIT' else 1


if __name__ == '__main__': raise SystemExit(main())
