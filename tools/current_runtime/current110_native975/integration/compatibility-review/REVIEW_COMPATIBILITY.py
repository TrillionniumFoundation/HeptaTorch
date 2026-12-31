#!/usr/bin/env python3
"""Read-only static compatibility review of the current local source snapshots."""
import ast
import fnmatch
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REPO = Path('/tmp/heptatorch-r55-verify-qobxn2pf/repo')
PACKAGE = Path('/tmp/heptatorch-native975-integration-v1')
REFERENCES = Path('/tmp/heptatorch-r55-reference975-root/reference-controls')
WATCH = {}
CHECKS = []


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def version(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid]


def read(path):
    path = Path(path)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    assert version(before) == version(after) and len(raw) == after.st_size
    row = {'path': str(path), **pin(raw), 'version': version(after)}
    if str(path) in WATCH: assert WATCH[str(path)] == row
    WATCH[str(path)] = row
    return raw


def check(name, value):
    assert value, name
    CHECKS.append({'name': name, 'status': 'PASS'})


def literal_assignments(raw):
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try: result[node.targets[0].id] = ast.literal_eval(node.value)
            except (ValueError, TypeError): pass
    return result


def argument_names(raw):
    names = set()
    def value(node, env):
        if isinstance(node, ast.Name) and node.id in env: return env[node.id]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return value(node.left, env) + value(node.right, env)
        return ast.literal_eval(node)
    def visit(node, env):
        if isinstance(node, ast.For) and isinstance(node.target, ast.Name):
            try: sequence = value(node.iter, env)
            except (ValueError, TypeError, KeyError): sequence = None
            if isinstance(sequence, (tuple, list)):
                for item in sequence:
                    for child in node.body: visit(child, {**env, node.target.id:item})
                for child in node.orelse: visit(child, env)
                return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'add_argument':
            for arg in node.args:
                try: item = value(arg, env)
                except (ValueError, TypeError, KeyError): continue
                if isinstance(item, str): names.add(item)
        for child in ast.iter_child_nodes(node): visit(child, env)
    visit(ast.parse(raw), {})
    return names


def steps(workflow):
    return next(iter(workflow['jobs'].values()))['steps']


def sparse(workflow):
    return next(s for s in steps(workflow) if s.get('uses', '').startswith('actions/checkout@'))['with']['sparse-checkout'].splitlines()


def covered(path, patterns):
    value = '/' + path
    return any(value.startswith(p) if p.endswith('/') else fnmatch.fnmatchcase(value, p) for p in patterns)


def main():
    stable_path = Path('/tmp/heptatorch-r55-reference975-root/current110-native-sgd.yml')
    stable_raw = read(stable_path)
    check('provided stable SGD workflow complete pin', pin(stable_raw) == {
        'bytes': 18227, 'sha256': '93852351f80509220ba6ccb13b74e49d9f7ff90bbf7e30ee6110a9e2ef0ebdb5'})
    stable = json.loads(stable_raw)
    pending = json.loads(read(REPO / '.github/workflows/current110-native.yml'))
    combined = json.loads(read(PACKAGE / 'production/current110-reference.yml'))
    stable_steps, pending_steps, combined_steps = [{s.get('id', s['name']): s for s in steps(w)} for w in (stable, pending, combined)]
    core = ('restore', 'source', 'toolchain', 'native', 'machine')
    for name in core:
        check('stable/pending/combined exact CLI: ' + name,
              stable_steps[name]['run'] == pending_steps[name]['run'] == combined_steps[name]['run'])
        check('stable/pending/combined exact step timeout: ' + name,
              stable_steps[name].get('timeout-minutes') == pending_steps[name].get('timeout-minutes') == combined_steps[name].get('timeout-minutes'))
    for stage, nice in (('source', 0), ('toolchain', 19), ('native', 0), ('machine', 19)):
        command = combined_steps[stage]['run']
        check('exact unchanged600/4GiB/Nice stage ' + stage,
              '--property=RuntimeMaxSec=600s' in command and '--property=MemoryMax=4294967296' in command
              and '--property=Nice=' + str(nice) in command and 'CPUQuota=' not in command)
    driver_raw = read(REPO / 'tools/current_runtime/current110_ci.py')
    driver = driver_raw.decode()
    constants = literal_assignments(driver_raw)
    arguments = argument_names(driver_raw)
    required_args = {'stage','--unit','--repo','--head','--output','--toolchain','--supervisor','--supervisor-bytes','--supervisor-sha256','--native-report','--machine-report'}
    check('current pending driver accepts all original CLI argument names', required_args <= arguments)
    check('current source machine toolchain default budgets remain600/4GiB',
          constants['MEMORY_MAX'] == 4294967296 and constants['WALL_SECONDS'] == 600)
    actual_pins = {}
    for field in ('ENTRY', 'PROFILE', 'MACHINE'):
        raw = read(REPO / constants[field]); actual_pins[field] = pin(raw)
        check('current literal pin matches complete checkout ' + field,
              (len(raw), hashlib.sha256(raw).hexdigest()) == constants[field + '_PIN'])
    for name, expected in constants['SOURCE_PINS'].items():
        raw = read(REPO / constants['CONTROLS'] / name)
        check('current exact toolchain source dependency ' + name, (len(raw), hashlib.sha256(raw).hexdigest()) == tuple(expected))
    supervisor = read(REPO / 'tools/current_runtime/current110_supervised65.py')
    match = re.search(r'--supervisor-bytes (\d+) --supervisor-sha256 ([0-9a-f]{64})', combined_steps['native']['run'])
    check('workflow command embeds complete actual supervisor identity', match is not None and
          (int(match[1]), match[2]) == (len(supervisor), hashlib.sha256(supervisor).hexdigest()))
    check('supervisor accepts unchanged child command fields',
          {'--package','--compiler','--linker','--output'} <= argument_names(supervisor))
    machine = read(REPO / constants['MACHINE'])
    check('machine accepts same-run package/report/output fields',
          {'--package','--report','--output'} <= argument_names(machine))
    entry = read(REPO / constants['ENTRY'])
    check('production entry accepts package and check subcommand', '--package' in argument_names(entry) and '"check"' in entry.decode())
    restore = read(REPO / 'tools/current_runtime/materialize_current110.py')
    check('restorer accepts output plus install-missing', {'--output','--install-missing'} <= argument_names(restore))
    admission = literal_assignments(read(PACKAGE / 'native975-controls/CI_ADMISSION.py'))
    check('shared admission cold pin equals actual supervisor', admission['CI_CONTROLLER_PINS']['cold'] == pin(supervisor))
    check('shared admission machine pin equals pending checkout', admission['CI_CONTROLLER_PINS']['machine'] == pin(machine))
    profile_raw = read(REPO / constants['PROFILE']); profile = json.loads(profile_raw)
    check('shared admission profile pin equals current cp52/cp53 source', admission['CI_PROFILE_PIN'] == pin(profile_raw))
    check('complete110 current source population and no inherited image', len(profile['files']) == 110 and profile['expected_native_sha256'] is None)
    check('current four source counts equal shared admission', profile['source_counts'] ==
          {'functions':4470,'blocks':44441,'instructions':210404,'units_planned':64})
    check('complete original14 limits equal shared admission', profile['original14_limits'] == admission['CI_FIXED_COMMON']['limits'] and len(profile['original14_limits']) == 14)
    check('shared admission same complete bytes as public current CI module',
          read(PACKAGE / 'native975-controls/CI_ADMISSION.py') == read(REPO / 'tools/current_runtime/current110_api112/CI_ADMISSION.py'))
    p = PACKAGE / 'native975-controls'
    factory = literal_assignments(read(p / 'BIND_CI_NATIVE975.py'))
    provenance = literal_assignments(read(p / 'CI_REFERENCE975_PROVENANCE.py'))
    for name, expected in (('RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py', factory['REFERENCE_DRIVER']),
                           ('BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py', factory['REFERENCE_FACTORY'])):
        raw = read(REFERENCES / name)
        check('committed reference producer snapshot matches native binding ' + name, pin(raw) == expected)
    check('provenance original driver/factory pins equal factory declarations',
          provenance['DRIVER_PIN'] == factory['REFERENCE_DRIVER'] and provenance['FACTORY_PIN'] == factory['REFERENCE_FACTORY'])
    pipeline_raw = read(p / 'RUN_CI_NATIVE975_PIPELINE.py')
    pipeline = literal_assignments(pipeline_raw)
    for name, expected in pipeline['NATIVE_CONTROLS'].items():
        check('complete frozen standalone native975 control ' + name, pin(read(p / name)) == expected)
    check('native975 uses standalone pipeline instead of unsupported current110_ci subcommand',
          'RUN_CI_NATIVE975_PIPELINE.py' in combined_steps['native975']['run'] and 'current110_ci.py' not in combined_steps['native975']['run'])
    check('actual reference whole-byte size/hash passed to standalone pipeline',
          all(x in combined_steps['native975']['run'] for x in ('raw = report.read_bytes()', 'str(len(raw))', 'hashlib.sha256(raw).hexdigest()', 'GITHUB_SHA', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT')))
    check('standalone pipeline keeps same live native/result and machine/result paths',
          all(x in combined_steps['native975']['run'] for x in ('native/result/REPORT.json','machine/result/REPORT.json','native975-launch')))
    standalone = literal_assignments(read(p / 'RUN_CI_NATIVE975.py'))
    check('native975 standalone still1200seconds4GiB', standalone['WALL_SECONDS'] == 1200 and standalone['MEMORY_MAX'] == 4294967296)
    check('standalone service unit and argument names agree',
          'unit = "heptatorch-native975-" + run_id + "-" + attempt' in pipeline_raw.decode()
          and 'unit = "heptatorch-native975-" + args.run_id + "-" + args.attempt' in pipeline_raw.decode())
    patterns = sparse(combined)
    check('entire stable native sparse dependency inventory retained', set(sparse(stable)) <= set(patterns))
    pending_only = sorted(set(sparse(pending)) - set(patterns))
    check('only pending3043 test tree is intentionally outside reference checkout', pending_only == ['/tests/current110_original3043/'])
    mandatory = [constants[k] for k in ('ENTRY','PROFILE','MACHINE')] + [
        'tools/current_runtime/current110_ci.py','tools/current_runtime/current110_supervised65.py',
        'tools/current_runtime/materialize_current110.py','tools/current_runtime/CHECK_COMPLETE_ORIGINAL_HEADER.py',
        'tools/current_runtime/logical_not_ci_reference_v1/reference-controls/RUN_ORIGINAL975_REFERENCE_PIPELINE.py',
        'tools/current_runtime/logical_not_ci_reference_v1/reference-controls/RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py',
        'tools/current_runtime/logical_not_ci_reference_v1/reference-controls/BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py']
    mandatory += [constants['CONTROLS'] + '/' + name for name in constants['SOURCE_PINS']]
    mandatory += ['tools/current_runtime/current110_native975/' + name for name in pipeline['NATIVE_CONTROLS']]
    for name in mandatory: check('checkout covers exact dependency ' + name, covered(name, patterns))
    includes = re.findall(r'^include (.+)$', read(REPO / 'Makefile').decode(), re.M)
    check('all ten current Makefile includes retained', len(includes) == 10 and all(covered(x, patterns) for x in includes))
    use_contexts = []
    def visit(node, conditions):
        if isinstance(node, ast.If):
            test = ast.get_source_segment(driver, node.test)
            visit(node.test, conditions)
            for child in node.body: visit(child, conditions + [test])
            for child in node.orelse: visit(child, conditions + ['NOT(' + test + ')'])
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id.startswith('ORIGINAL3043'):
            use_contexts.append({'line':node.lineno,'name':node.id,'conditions':conditions})
        for child in ast.iter_child_nodes(node): visit(child, conditions)
    visit(ast.parse(driver), [])
    check('all pending3043 file accesses guarded by original3043 stage only', bool(use_contexts) and
          all('args.stage.startswith("original3043-")' in row['conditions'] for row in use_contexts))
    check('combined workflow dispatches no3043 stage or tests', not any('original3043' in s.get('id','') for s in steps(combined)))
    native_reader = literal_assignments(read(PACKAGE / 'production/READ_NATIVE975_REPORTS.py'))
    reference_reader = literal_assignments(read(PACKAGE / 'production/READ_REFERENCE_REPORTS.py'))
    check('reference256MiB/native numerical200MiB/independent artifact1GiB remain separate',
          (reference_reader['MAX_TOTAL'],native_reader['NUMERICAL_LIMIT'],native_reader['MAX_TOTAL']) == (268435456,209715200,1073741824))
    check('native artifact file bounds retain original200MiB and50000numeric files',
          native_reader['MAX_FILE'] == 209715200 and native_reader['NUMERICAL_FILES'] == 50000)
    artifacts = [s for s in steps(combined) if s.get('uses','').startswith('actions/upload-artifact@')]
    check('exact two distinct always artifact roots', len(artifacts) == 2 and len({s['with']['path'] for s in artifacts}) == 2
          and all(s['if'] == '${{ always() }}' for s in artifacts))
    integration_ledger = pin(read(PACKAGE/'DELIVERY_LEDGER.json'))
    for path in list(WATCH): read(path)
    result = {
        'schema':'heptatorch.native975.cp52-cp53-pending3043.static-interface-review.v1',
        'status':'PASS_STATIC_INTERFACE_REVIEW_ONLY','checks':CHECKS,'checks_count':len(CHECKS),
        'concrete_blockers':[],'production_changes_required':False,
        'pending_driver':WATCH[str(REPO/'tools/current_runtime/current110_ci.py')],
        'pending_native_workflow':WATCH[str(REPO/'.github/workflows/current110-native.yml')],
        'reviewed_integration_ledger':integration_ledger,
        'pending_only_sparse_exclusion':pending_only,'pending3043_file_access_contexts':use_contexts,
        'exact_cli_stages':list(core),'source_population':110,'source_counts':profile['source_counts'],
        'source_profile':pin(profile_raw),'source_profile_bytes':sum(r['bytes'] for r in profile['files'].values()),
        'input_files':list(WATCH.values()),'all_inputs_rechecked_unchanged':True,
        'reference_producer_snapshot_directory':str(REFERENCES),
        'root_checkout_reference_control_directory_is_partial':True,
        'missing_reference_controls_not_inferred_from_partial_checkout':True,
        'future_profile_changes_require_new_binding':True,
        'actual_CI_execution':False,'native_execution':False,'qualification':None,
        'Git_commands':0,'Git_API_calls':0,'H_calls':0,'root_checkout_changed':False,
        'full_large_inputs_copied':False}
    raw = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    (ROOT/'STATIC_COMPATIBILITY_REVIEW.json').write_bytes(raw)
    print(json.dumps({'report':pin(raw),'checks':len(CHECKS),'input_files':len(WATCH),'concrete_blockers':[]},sort_keys=True))


if __name__ == '__main__': main()
