#!/usr/bin/env python3
"""Admit the complete independent original100 reference source without Torch or processes."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('source admission forbids process creation: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('source admission forbids Torch')
sys.addaudithook(audit)

import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
raw = (FIXED / 'common.py').read_bytes()
if hashlib.sha256(raw).hexdigest() != COMMON_SHA:
    raise AssertionError('complete original source-admission common')
spec = importlib.util.spec_from_file_location('cloneview100_source_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
need = common.need

def git_pin(raw):
    return dict(**common.bytes_pin(raw),
        blob=hashlib.sha1(('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest())

def segment(raw, name):
    source = raw.decode()
    nodes = [item for item in ast.parse(source).body
             if isinstance(item, (ast.FunctionDef, ast.ClassDef)) and item.name == name]
    need(len(nodes) == 1, 'exact complete named source contract')
    return ast.get_source_segment(source, nodes[0])

def inverse(current, original, proof):
    need(git_pin(current) == proof['current'] and git_pin(original) == proof['basis'],
         'both entire source versions are fixed')
    value = current.decode()
    for edit in reversed(proof['edits']):
        need(value.count(edit['replacement']) == edit['count'], 'complete unique reverse source occurrence')
        value = value.replace(edit['replacement'], edit['old'])
    need(value.encode() == original, 'whole successor source reverses byte-for-byte to complete predecessor')
    value = original.decode()
    for edit in proof['edits']:
        need(value.count(edit['old']) == edit['count'], 'complete unique forward source occurrence')
        value = value.replace(edit['old'], edit['replacement'])
    need(value.encode() == current and proof['whole_forward_inverse_pass'] is True,
         'whole forward source derivation is also exact')
    return dict(basis=git_pin(original), current=git_pin(current), edits=len(proof['edits']),
                whole_forward_and_inverse=True)

def verify(args):
    rows = common.source_manifest(HERE, args.source_manifest_sha256)
    rows.update(common.source_manifest(FIXED, FIXED_MANIFEST))
    compiled = []
    for path in sorted(rows):
        if path.endswith('.py'):
            raw = common.read(path, common.simple(rows[path]))
            compile(raw, path, 'exec')
            compiled.append(path)
    derivation = json.loads(common.read(HERE / 'derivation.json'))
    inverse_proofs = {}
    for name in ('run', 'read'):
        inverse_proofs[name] = inverse(common.read(HERE / (name + '.py')),
            common.read(HERE / ('basis-reference8-' + name + '.py')), derivation[name])
    old_collect = common.read(HERE / 'basis-reference8-collect.py')
    new_collect = common.read(HERE / 'collect.py')
    need(git_pin(old_collect) == derivation['collector']['basis']
         and git_pin(new_collect) == derivation['collector']['current'],
         'complete original8 and new100 collector sources')
    for name in ('need', 'load', 'Blobs', 'rng_bytes'):
        need(segment(old_collect, name) == segment(new_collect, name),
             'entire original low-level complete-byte collector contract unchanged: ' + name)
    old_audit = segment(old_collect, 'audit')
    new_audit = segment(new_collect, 'audit')
    need(old_audit.replace('actual alias/view collector', 'actual clone/view collector') == new_audit,
         'same earliest complete no-child audit with only explicit diagnostic naming')
    current_tree = ast.parse(new_collect)
    calls = [node for node in ast.walk(current_tree) if isinstance(node, ast.Call)]
    clone_calls = [node for node in calls if isinstance(node.func, ast.Attribute) and node.func.attr == 'clone']
    need(len(clone_calls) == 2 and all(not node.args and not node.keywords for node in clone_calls),
         'real public clone uses its original default preserve-format argument in both literal and graph construction')
    need('recipe' not in {node.id for node in ast.walk(current_tree) if isinstance(node, ast.Name)}
         and 'Fraction' not in {node.id for node in ast.walk(current_tree) if isinstance(node, ast.Name)},
         'actual collector does not execute the native host recipe or compute predicted gradients')
    pop = common.module(HERE / 'population.py', 'source_only_original100_requests')
    bound = {}
    def bind(path, sha, size):
        raw = common.read(path, dict(bytes=size, sha256=sha))
        bound[str(path.resolve(strict=True))] = common.identity(path)
        return raw
    cases, proof = pop.population(bind)
    need(len(cases) == 100 and proof['complete_original_view_requests'] == 140,
         'every original literal request admitted')
    parsed = ast.parse(common.read(HERE / 'population.py'))
    need(not any(isinstance(node, ast.Name) and node.id in
             ('recipe', 'derivatives', 'clone_preserve_strides', 'Run', 'Fraction')
             for node in ast.walk(parsed)),
         'request-only population contains no output or derivative oracle')
    environment_path = args.environment.resolve(strict=True)
    environment_raw = common.read(environment_path)
    need(common.bytes_pin(environment_raw)['sha256'] == args.environment_sha256,
         'complete explicitly selected real physical fixed environment')
    rows[str(environment_path)] = common.identity(environment_path)
    environment = json.loads(environment_raw)
    need(environment['source_manifest_sha256'] == FIXED_MANIFEST,
         'unchanged original complete environment producer')
    pins = common.load_pins(FIXED)
    prefix = Path(environment['private_prefix']).resolve(strict=True)
    repository = Path(environment['reference_repository']).resolve(strict=True)
    python = common.identity(prefix / pins['python']['path'])
    need(common.simple(python) == common.simple(pins['python']), 'complete actual fixed physical CPython bytes')
    rows[python['path']] = python
    for name, expected in pins['reference_sources'].items():
        path = repository / common.safe(name)
        common.read(path, common.simple(expected))
        rows[str(path)] = common.identity(path)
    install = repository / 'build/pytorch-install.json'
    need(common.simple(common.identity(install)) == common.simple(pins['install_report']),
         'complete unchanged original pip provenance report')
    rows[str(install)] = common.identity(install)
    rows.update(bound)
    common.unchanged(rows)
    need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'earliest source audit remains zero')
    return dict(status='PASS_COMPLETE_ORIGINAL100_REFERENCE_SOURCE_ONLY',
        source_manifest_sha256=args.source_manifest_sha256, fixed_source_manifest_sha256=FIXED_MANIFEST,
        mathematical_cases_executed=0, native_executed=False, Torch_executed=False,
        source_cases=100, original_view_request_geometries=140, literal_source_proof=proof,
        full_source_inverses=inverse_proofs, original_complete_byte_collector_helpers_unchanged=True,
        complete_original11_source_and_real_Python_bound=True,
        full_environment_custody_not_reexecuted_by_this_source_gate=True,
        environment=common.bytes_pin(environment_raw), environment_path=str(environment_path),
        compiled_complete_python_sources=len(compiled), inputs=rows,
        all_complete_inputs_unchanged=True, audit=AUDIT), cases

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1,
         'actual isolated no-site no-bytecode source-only admission')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        report, cases = verify(args)
        report['complete_literal_population'] = common.simple(common.save(output / 'literal-population.json', cases))
    except BaseException as error:
        report = dict(status='FAIL_COMPLETE_ORIGINAL100_REFERENCE_SOURCE_ONLY', audit=AUDIT,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            native_executed=False, Torch_executed=False, mathematical_cases_executed=0)
    common.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in
        ('status', 'source_cases', 'original_view_request_geometries', 'compiled_complete_python_sources', 'audit', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_ORIGINAL100_REFERENCE_SOURCE_ONLY' else 1

if __name__ == '__main__':
    raise SystemExit(main())
