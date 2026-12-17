#!/usr/bin/env python3
"""Validate source inverses, real216 component reads, and strict provided-parent refusals."""
import ast
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
REPO = BASE / 'HeptaTorch'
PACKAGE = HERE / 'proposal/tests/triangle_write_with_views_strided_ci_v1'
WORKFLOW = HERE / 'proposal/.github/workflows/hia-triangle-write-overlap.yml'
WORK = BASE / 'triangle_write_with_views_work'
OUTPUT = HERE / 'component-preflight'
spec = importlib.util.spec_from_file_location('actual_strided216_ci_component_review', PACKAGE / 'ci_report.py')
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)
need, read, identity = ci.need, ci.read, ci.identity
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
     'unoptimized isolated Python without site')
OUTPUT.mkdir(exist_ok=False)
workflow = json.loads(read(WORKFLOW))
proof = ci.stage.workflow.verify(WORKFLOW, REPO)
python_sources = {}
for package in (PACKAGE, REPO / 'tests/triangle_write_with_views_strided_v1'):
    for path in sorted(package.glob('*.py')):
        raw = read(path)
        compile(ast.parse(raw, filename=str(path)), str(path), 'exec', dont_inherit=True, optimize=0)
        python_sources[str(path)] = identity(raw)
shells, inline_count = 0, 0
for job in workflow['jobs'].values():
    for step in job['steps']:
        if 'run' not in step:
            continue
        child = subprocess.run(['bash', '-n'], input=step['run'].encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(child.returncode == 0 and not child.stdout and not child.stderr, 'entire proposed Bash body')
        for inline in re.finditer(r"python3\.12 -I -S -B - <<'([A-Z_]+)'\n(.*?)^\1$", step['run'], re.S | re.M):
            compile(ast.parse(inline.group(2)), step['name'] + ' inline', 'exec', dont_inherit=True, optimize=0)
            inline_count += 1
        shells += 1
reader = ci.Reader()
for path, expected in proof['inputs'].items():
    reader.bind(path, expected)
native = reader.record(WORK / 'strided2350-native-v1/report.json')
component = ci.component(REPO, WORK / 'paired2350-v2', WORK / 'strided2350-native-v1',
    WORK / 'strided2350-replay-v1',
    BASE / 'triangle_write_work/actual-reference-ci-49602555638/complete-reference/evidence/write-reference',
    native['build'], native['reference'], reader)
reader.finish()
(OUTPUT / 'component-binder.json').write_text(json.dumps(dict(component=component,
    complete_files_read=len(reader.inputs), inputs=reader.inputs, native_executed=False,
    torch_executed=False, ci_qualification_claimed=False), sort_keys=True, indent=2) + '\n')
supervisor_raw = read(HERE / 'originals/supervisor.py')
need(identity(supervisor_raw)['sha256'] == ci.stage.SUPERVISOR_SHA, 'entire fixed supervisor source')
supervisor = types.ModuleType('preflight_original_process_supervisor')
supervisor.__file__ = str(HERE / 'originals/supervisor.py')
exec(compile(supervisor_raw, supervisor.__file__, 'exec'), supervisor.__dict__)
controls = []
for name, entry, extra, reason in (
    ('combined-ci-provided-parent', 'ci_report.py', ['--output', str(OUTPUT / 'forbidden-ci-result.json')],
     'full CI explicitly requires the complete default historical parent route'),
    ('native-stage-provided-parent', 'stage.py', ['--mode', 'native'],
     'full CI requires the actual complete default parent route'),
):
    directory = OUTPUT / name
    directory.mkdir()
    argv = [sys.executable, '-I', '-S', '-B', str(PACKAGE / entry),
        '--application', str(WORK / 'paired2350-v2'), '--evidence', str(WORK), *extra]
    receipt = supervisor.execute(argv, directory, 60, cwd=REPO, mirror_stderr=False)
    need(receipt['started'] is True and receipt['exit_code'] == 1 and receipt['stdout_EOF'] is True
         and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False
         and not receipt.get('timed_out') and not receipt.get('execution_error')
         and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'],
         'actual intended full-CI refusal with complete terminal streams')
    need(reason.encode() in read(directory / 'runner.stderr') and not read(directory / 'runner.stdout'),
         'actual exact provided-parent admission failure')
    controls.append(dict(name=name, exit_code=1, stdout_EOF=True, stderr_EOF=True,
        expected_reason=reason, runner=identity(read(directory / 'runner.json')),
        stdout=identity(read(directory / 'runner.stdout')), stderr=identity(read(directory / 'runner.stderr'))))
need(not (OUTPUT / 'forbidden-ci-result.json').exists(), 'provided parent cannot create full CI qualification')
need(ci.stage.workflow.verify(WORKFLOW, REPO) == proof, 'all exact final workflow and producer bytes unchanged')
result = dict(status='PASS_SOURCE_INVERSE_REAL216_COMPONENT_AND_STRICT_CI_BOUNDARIES',
    workflow_inverse=proof, python_sources=python_sources, complete_bash_bodies=shells,
    complete_inline_python_bodies=inline_count, original_steps_unchanged=20, added_steps=3,
    original_ci_binder_unchanged=True, component_status=component['status'],
    complete_component_files_read=len(reader.inputs), component_counts=component['counts'],
    component_report=identity(read(OUTPUT / 'component-binder.json')),
    actual_provided_parent_refusals=controls,
    native_runtime_executed=False, torch_executed=False, full_ci_executed=False,
    full_ci_qualification_claimed=False, original_evidence_modified=False,
    producer=identity(read(Path(__file__))))
(OUTPUT / 'report.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
print(json.dumps({key: value for key, value in result.items()
    if key not in ('workflow_inverse', 'python_sources', 'actual_provided_parent_refusals')}, sort_keys=True))
