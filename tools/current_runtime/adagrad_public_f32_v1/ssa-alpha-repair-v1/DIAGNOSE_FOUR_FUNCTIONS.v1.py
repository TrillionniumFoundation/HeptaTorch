#!/usr/bin/env python3
"""Compile separate exact-body units to locate the preserved Adagrad unit26 refusal."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import subprocess
import time
import types

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
HERE = Path(__file__).resolve().parent
PACKAGE = ROOT / 'precision/adagrad-public-f32-v1/source-candidate-v1/package'
OUT = HERE / 'function-diagnostic-v1'
TOOL = ROOT / 'source/adagrad9fa8-native65-machine64-v1/native9fa8aa77-adagrad-local-v1/cold/toolchain/stack-module-compiler'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary frozen input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def write(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'whole diagnostic output')
    need(path.read_bytes() == raw, 'whole output readback')


def child_limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))


def main():
    started = time.monotonic()
    need(not OUT.exists(), 'new distinct-body diagnostic')
    OUT.mkdir()
    source_path = PACKAGE / 'source82/tools/current_runtime/source/units/scan3920v1_26.hepta'
    builder_path = PACKAGE / 'source82/tools/current_runtime/build.py'
    paths = [source_path, builder_path, TOOL]
    inputs = [(path, physical(path), path.read_bytes()) for path in paths]
    raw = inputs[0][2]
    need(pin(raw)['sha256'] == 'd719feaa54c3cd50e01918d2b1d96c0b09686e27badcc47265ee742419b5ea4b', 'exact original failed unit')
    need(pin(inputs[1][2])['sha256'] == '96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051', 'original source parser')
    need(pin(inputs[2][2])['sha256'] == 'fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d', 'same actual native compiler')
    builder = types.ModuleType('diagnostic_original_source_parser')
    builder.__file__ = str(builder_path)
    exec(compile(inputs[1][2], str(builder_path), 'exec', dont_inherit=True, optimize=0), builder.__dict__)
    parsed = builder.parse_source(raw, unit=True)
    headers = {m[1].decode(): m[0] for m in builder.HEADER.finditer(raw)}
    names = sorted(n for n in parsed['definitions'] if n.startswith('adagrad_public_'))
    need(names == sorted(('adagrad_public_dispatch_v1','adagrad_public_state_command_v1','adagrad_public_state_bind_v1','adagrad_public_discard_state_v1')), 'exact four added functions')
    plan = []
    for index, name in enumerate(names):
        body = parsed['definitions'][name]
        callees = sorted({n.decode() for n in builder.CALL.findall(body)} - {name})
        imports = b''
        for callee in callees:
            need(callee in headers, 'complete original callee header')
            imports += re.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$', b'external()\n', headers[callee])
        unit = b'hia-asm.v1 hepta.hia.program.v8 adagrad_compile_probe_' + str(index).encode() + b'\nexports(' + name.encode() + b')\n' + imports + body
        check = builder.parse_source(unit, unit=True)
        need(check['definitions'] == {name: body}, 'exact body with only original callee signatures')
        source = OUT / ('case-%02d.hepta' % index)
        write(source, unit)
        plan.append({'index': index, 'function': name, 'source': {'path': str(source), **pin(unit)}, 'full_original_function': pin(body), 'imported_headers': callees, 'original_body_byte_identical': True})
    write(OUT / 'FROZEN_CASES.json', encode({'schema': 'heptatorch.adagrad.four-body-diagnostic.exact-function-compilation-plan.v1', 'original_failed_unit': pin(raw), 'compiler': pin(inputs[2][2]), 'cases': plan, 'original_failed_unit_reexecuted': False, 'new_runtime_build': False, 'limits': {'per_tool_wall': 10, 'per_tool_CPU': 30, 'per_tool_AS': 4294967296, 'diagnostic_wall': 180}}))
    rows = []
    for item in plan:
        need(time.monotonic() - started < 180, 'finite diagnostic wall')
        source = Path(item['source']['path'])
        body = source.read_bytes()
        begin = time.monotonic()
        record = {'function': item['function'], 'input': item['source'], 'started': True, 'retries': 0}
        try:
            process = subprocess.run([str(TOOL)], input=body, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=OUT, env={'PATH': ''}, timeout=10, preexec_fn=child_limits)
            stdout, stderr = process.stdout, process.stderr
            record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True, normal_wait=True, timeout=False)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b'', error.stderr or b''
            record.update(timeout=True, stdout_EOF=False, stderr_EOF=False, normal_wait=False)
        write(OUT / ('case-%02d.stdout' % item['index']), stdout)
        write(OUT / ('case-%02d.stderr' % item['index']), stderr)
        record.update(stdout=pin(stdout), stderr=pin(stderr), elapsed_seconds=time.monotonic() - begin)
        write(OUT / ('case-%02d.TERMINAL.json' % item['index']), encode(record))
        rows.append(record)
    for path, identity, body in inputs:
        need(physical(path) == identity and path.read_bytes() == body and physical(path) == identity, 'all complete inputs unchanged')
    report = {'schema': 'heptatorch.adagrad.four-body-diagnostic.exact-function-compilation-diagnostic.v1', 'status': 'DIAGNOSTIC_COMPLETE', 'case_count': len(rows), 'successes': [r['function'] for r in rows if r.get('exit_code') == 0], 'refusals': [r['function'] for r in rows if r.get('exit_code') != 0], 'cases': rows, 'all_original_inputs_unchanged': True, 'original_failed_full_unit_reexecuted': False, 'whole_runtime_native_qualification': False, 'elapsed_seconds': time.monotonic() - started}
    write(OUT / 'REPORT.json', encode(report))
    print(json.dumps({k: report[k] for k in ('status', 'case_count', 'successes', 'refusals', 'elapsed_seconds')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
