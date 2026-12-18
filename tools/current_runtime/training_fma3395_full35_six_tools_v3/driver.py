#!/usr/bin/env python3
"""Run the six original native tool builds with their complete original reader."""
import ast
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE / 'repository'
ORIGINAL_ROOT = Path('/tmp/HeptaTorch-I64-full35-original-tool-source-cache-v1/repository')
PYTHON = Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12')
PYTHON_SHA = 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
PACKAGE = 'tools/current_runtime/generator131_full35_tools_v1'

def need(value, message):
    if not value:
        raise ValueError('original six Generator tools: ' + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def main():
    os.umask(0o022)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all original isolated, unoptimized process semantics')
    payload = json.loads((HERE / 'input.json').read_bytes())
    old = (HERE / 'basis-original-full35-joint-controller.py').read_bytes()
    need(pin(old) == dict(bytes=35320, sha256='24c467afd77445a816c7fd3f25569103f86d233737540dfe4146c904c96f85b4'),
         'entire original full35 supervisor and resource source')
    before = 'TOOLCHAIN = Path("/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3.12")'
    after = 'TOOLCHAIN = Path(' + repr(str(PYTHON)) + ')'
    text = old.decode()
    need(text.count(before) == 1 and after not in text, 'one explicit physical interpreter-label substitution')
    current = text.replace(before, after, 1).encode()
    need(current.decode().replace(after, before, 1).encode() == old, 'whole original controller inverse')
    old_ast, new_ast = ast.parse(old), ast.parse(current)
    old_defs = {n.name: ast.get_source_segment(old.decode(), n) for n in old_ast.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new_defs = {n.name: ast.get_source_segment(current.decode(), n) for n in new_ast.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(old_defs == new_defs, 'every original function/class, resource and process predicate unchanged')
    original = types.ModuleType('complete_original_joint_controller_tools_scope')
    original.__file__ = str(HERE / 'basis-original-full35-joint-controller.py')
    exec(compile(current, original.__file__, 'exec', dont_inherit=True, optimize=0), original.__dict__)
    inputs = original.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / 'input.json')
    inputs.bind(HERE / 'basis-original-full35-joint-controller.py')
    need(len(inputs.bind(PYTHON, PYTHON_SHA)) == 13363368, 'actual fixed physical Python3.12.16 complete bytes')
    resources = original.resources(HERE)
    mem = [line.split() for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')]
    need(len(mem) == 1 and mem[0][2] == 'kB' and int(mem[0][1]) * 1024 >= 3 << 30,
         'unchanged three-GiB memory startup')
    report = dict(schema='heptatorch.I64full35.six-original-tools.actual.v3', status='RUNNING',
                  resource_before=resources, original20GiB_floor_plus2GiB_reserve=True,
                  original_child_deadline_seconds=120, original_six_tool_stage_deadline_seconds=900,
                  application_executed=False, Torch_executed=False, original_cold_modified=False,
                  original33_qualified=False, original35_qualified=False, stages=[],
                  whole_original_controller_inverse=dict(original=pin(old), derived=pin(current),
                      before=before, after=after, every_original_function_and_class_byte_identical=True))
    failed = False
    start = time.monotonic()
    try:
        runtime_reader = original.load(HERE / 'runtime_admission.py', inputs, 'whole_copied_cpython31216_runtime',
                                       'b1d4446c9d54e6238962f9b050e2596576f24010baf91b51f546e256036baddb')
        report['complete_runtime_admission'] = runtime_reader.admit(PYTHON, payload['runtime_report'], inputs.bind)
        cache_raw = inputs.bind(ORIGINAL_ROOT.parent / 'report.json', payload['source_cache_report'])
        source_cache = json.loads(cache_raw)
        need(source_cache['status'] == 'PASS_COMPLETE_ORIGINAL_FIFTEEN_SOURCE_COPY_ONLY'
             and source_cache['repository'] == str(ORIGINAL_ROOT) and source_cache['source_count'] == 15
             and len(source_cache['sources']) == 15 and source_cache['all_inputs_unchanged'] is True,
             'whole actual original source cache and complete fifteen-file census')
        need(all(source_cache['sources'][name]['expected'] == row
                 and (ORIGINAL_ROOT / name).is_file() for name, row in payload['sources'].items()),
             'all fourteen original source pins and actual cache members remain present')
        report['complete_source_cache'] = dict(report=pin(cache_raw), complete_actual_report=source_cache)
        ROOT.mkdir()
        copies = {}
        need(len(payload['sources']) == 14, 'entire original fourteen-source closure')
        for relative, expected in sorted(payload['sources'].items()):
            rel = Path(relative)
            need(not rel.is_absolute() and '..' not in rel.parts and expected['mode'] == 0o644,
                 'fixed relative source and original mode')
            old_path = ORIGINAL_ROOT / relative
            if old_path.exists():
                raw = inputs.bind(old_path, expected)
                origin = dict(path=str(old_path), physical=inputs.records[str(old_path)])
                need(origin['physical'] == source_cache['sources'][relative]['copy'],
                     'complete source cache physical member unchanged since original copy')
            else:
                url = 'https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/' + expected['ref'] + '/' + relative
                with urllib.request.urlopen(url, timeout=90) as response:
                    need(response.status == 200, 'complete immutable public source response')
                    raw = response.read(expected['bytes'] + 1)
                    need(response.read(1) == b'', 'complete bounded public source EOF')
                origin = dict(url=url, immutable_ref=expected['ref'])
            need(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, 'entire original tool source identity')
            need(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == expected['git_sha1'],
                 'complete original Git blob')
            destination = ROOT / relative
            original.write(destination, raw, expected['mode'])
            inputs.bind(destination, expected)
            copies[relative] = dict(input=expected, actual_source_origin=origin,
                                    copied_physical=inputs.records[str(destination)])
        report['complete_sources'] = copies
        process_path = ORIGINAL_ROOT / 'tests/current_runtime_process.py'
        supervisor = original.load(process_path, inputs, 'entire_original_process9586',
                                   '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
        need(len(inputs.bind(process_path)) == 9586, 'whole original process supervisor')
        need(inputs.records[str(process_path)] == source_cache['sources']['tests/current_runtime_process.py']['copy'],
             'complete original supervisor physical cache member unchanged')
        build = HERE / 'tools'
        original.stage(supervisor, HERE, report, 'six-original-native-tool-builds',
                       [str(PYTHON), '-I', '-S', '-B', str(ROOT / PACKAGE / 'build.py'),
                        '--repository', str(ROOT), '--output', str(build)], 900, ROOT)
        build_raw = inputs.bind(build / 'build.json')
        common = original.load(ROOT / PACKAGE / 'common.py', inputs, 'complete_original_six_tool_reader',
                               '5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4')
        proof = common.readback(build, pin(build_raw)['sha256'], inputs.bind)
        need(proof['status'] == 'PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES'
             and proof['actual_native_processes'] == 6 and proof['original_entry_deadline_seconds'] == 30,
             'all six actual complete processes and every unchanged original tool predicate')
        report.update(status='PASS_SIX_ORIGINAL_NATIVE_TOOLS_AND_COMPLETE_READBACK_ONLY',
                      tool_root=str(build), build=pin(build_raw), complete_readback=proof)
    except BaseException:
        failed = True
        report.update(status='FAIL_ORIGINAL_TOOL_BUILD_RETAINED', error=traceback.format_exc())
        print(report['error'], file=sys.stderr, flush=True)
    finally:
        try:
            inputs.recheck()
            report['all_complete_inputs_unchanged'] = True
        except BaseException:
            failed = True
            report.update(status='FAIL_ORIGINAL_TOOL_BUILD_RETAINED', readback_error=traceback.format_exc())
        report.update(inputs=inputs.records, elapsed_seconds=time.monotonic() - start)
        (HERE / 'report.json').write_bytes(encoded(report))
        print(json.dumps({k: report[k] for k in ('status', 'application_executed', 'Torch_executed',
                                               'original33_qualified', 'original35_qualified')}, sort_keys=True), flush=True)
    return int(failed)

if __name__ == '__main__':
    raise SystemExit(main())
