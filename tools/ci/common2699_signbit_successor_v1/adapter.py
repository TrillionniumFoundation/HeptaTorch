"""Whole original hosted-coordinator/resource/preflight inverses for signbit97."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "tools/ci/common2699_original_groups_v1"
PINS = {
    "run": "0611c89b4e27e25e05f12ab655938d5344999d989b707dfdd8017c7cf9a97aad",
    "resource": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3",
    "source_preflight": "23b6c278a124fa5d2e7b64ec2acf8af02ddb7186a341754e4e60314af6883602",
}
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
assert hashlib.sha256(UTILITY.read_bytes()).hexdigest() == "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
spec = importlib.util.spec_from_file_location("signbit97_whole_hosted_inverse", UTILITY)
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)

FIXED = r'''def fixed_inputs():
    HOSTED_WORKFLOW_PROOF()
    shared_lock, shared_inputs = shared.fixed_inputs()
    lock = json.loads((HERE / 'input-lock.json').read_bytes())
    need(lock['schema'] == 'heptatorch.common2699.signbit97.frozen-inputs.v1'
         and lock['shared_coordinator_sha256'] == SHARED_SHA, 'whole fixed signbit97/current input population')
    paths = {ROOT / relative for relative in shared_inputs}
    for relative, expected in lock['frozen_original_inputs'].items():
        need(identity(ROOT / relative) == expected, 'complete original signbit97 or frozen input: ' + relative)
        paths.add(ROOT / relative)
    paths.update(HERE / name for name in OWN)
    paths.add(ROOT / WORKFLOW)
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return dict(shared=shared_lock, original_groups=lock), before'''

PLAN = r'''def make_plan(output, group, locks, before):
    need(group == 'signbit97', 'one complete explicit signbit97 successor')
    original = shared.make_plan(output, locks['shared'], before)
    selected = original['stages'][:9]
    need(tuple(row['name'] for row in selected) == SETUP_STAGES, 'all unchanged nine complete setup stages')
    flags = [sys.executable, '-I', '-S', '-B']
    package = ROOT / 'tests/common2699_signbit_successor_v1'
    reference = output / 'fresh-signbit-reference'
    wheel = output / 'torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl'
    oracle = json.loads((ROOT / 'compatibility/pytorch-oracle-lock.json').read_bytes())['oracle']
    stages = list(selected)
    stages.append(dict(name='signbit97-source-inverses-and-protocol-controls', timeout_seconds=600,
        argv=[*flags, str(package / 'check.py'),
              '--output', str(output / 'signbit97-source-preflight')]))
    stages.append(dict(name='prepare-signbit-reference-locations', timeout_seconds=600,
        argv=[*flags, str(HERE / 'reference_setup.py'), '--phase', 'initialize',
              '--official-wheel', str(wheel), '--output', str(output / 'reference-locations.json')]))
    stages.append(dict(name='create-fresh-signbit-reference', timeout_seconds=600,
        argv=[sys.executable, '-m', 'venv', '--copies', str(reference)]))
    stages.append(dict(name='install-exact-official-signbit-reference', timeout_seconds=1200,
        argv=[str(reference / 'bin/python'), '-m', 'pip', 'install', '--disable-pip-version-check',
              '--no-input', '--report', str(ROOT / 'build/pytorch-install.json'),
              oracle['wheel']['url']]))
    stages.append(dict(name='install-exact-official-signbit-numpy-support', timeout_seconds=1200,
        argv=[str(reference / 'bin/python'), '-m', 'pip', 'install', '--disable-pip-version-check',
              '--no-input', '--report', str(ROOT / 'build/pytorch-reference-support-install.json'),
              '-r', str(ROOT / 'compatibility/pytorch-reference-requirements.txt')]))
    stages.append(dict(name='capture-complete-official-installed-reference', timeout_seconds=1200,
        argv=[str(reference / 'bin/python'), '-B', str(HERE / 'reference_setup.py'), '--phase', 'installed',
              '--official-wheel', str(wheel), '--output', str(output / 'complete-installed-reference.json')]))
    stages.append(dict(name='complete-original-profile-and-three-build-admission', timeout_seconds=900,
        argv=[*flags, str(package / 'profile_check.py'),
              '--build-report', str(output / 'common2699-build/build.json'),
              '--base-build-report', str(output / 'common2678-build/build.json'),
              '--common-build-report', str(output / 'common2671-build/build.json'),
              '--donor-parent-source', str(output / 'donor2553/aggregate.hepta'),
              '--output', str(output / 'complete-original-profile-closure')]))
    stages.append(dict(name='complete-declared-only-original97-reference-custody', timeout_seconds=1800,
        argv=[*flags, str(package / 'custody_check.py'),
              '--build-report', str(output / 'common2699-build/build.json'),
              '--base-build-report', str(output / 'common2678-build/build.json'),
              '--common-build-report', str(output / 'common2671-build/build.json'),
              '--donor-parent-source', str(output / 'donor2553/aggregate.hepta'),
              '--torch-python', str(reference / 'bin/python'),
              '--output', str(output / 'complete-original-custody-closure')]))
    limits = resource.profile(group)
    stages.append(dict(name='complete-original-signbit97', timeout_seconds=limits['timeout_seconds'],
        argv=[*flags, str(package / 'run.py'),
              '--build-report', str(output / 'common2699-build/build.json'),
              '--base-build-report', str(output / 'common2678-build/build.json'),
              '--common-build-report', str(output / 'common2671-build/build.json'),
              '--donor-parent-source', str(output / 'donor2553/aggregate.hepta'),
              '--torch-python', str(reference / 'bin/python'), '--output', str(output / 'original-group')],
        resource_profile=limits, all_original_numeric_owner_and_oom_predicates_unchanged=True))
    need(len(stages) == 18, 'all16 preceding stages, actual NumPy support install, and complete original97 custody closure')
    return dict(schema='heptatorch.common2699.signbit97.hosted-plan.v1', group=group,
        stages=stages, group_contract=GROUPS[group], resource_profile=limits,
        complete_original_shared_plan=original, selected_complete_original_setup_stage_names=list(SETUP_STAGES),
        unselected_shared_numerical_gates_qualified=False,
        fresh_original_Torch_reference_populations_planned=3, original_fixed_reference_reused=False,
        source_inputs=before, output=str(output), native_executed_by_plan=False,
        full_original35_qualified=False, full_PyTorch_rewrite_complete=False)'''

CHECK = r'''def check_group(output, group):
    need(group == 'signbit97', 'only the complete signbit97 explicit protocol successor')
    profile_path = output / 'complete-original-profile-closure/report.json'
    profile = json.loads(profile_path.read_bytes())
    need(profile['status'] == 'PASS_COMPLETE_ORIGINAL_PROFILE_AND_ACTUAL_THREE_BUILD_ADMISSION'
         and profile['complete_profile_calls'] == 3
         and profile['source_sha256'] == '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'
         and profile['native_sha256'] == '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5'
         and profile['all_declared_sources_unchanged'] is True
         and profile['all_declared_runtime_inputs_unchanged'] is True
         and profile['whole_original_build_receipt_path_predicates_preserved'] is True
         and profile['historical800_manifest_is_dependency_only'] is True
         and profile['historical800_new_runtime_qualification'] is False
         and profile['native_executed'] is profile['Torch_executed'] is profile['compiler_executed'] is False
         and profile['forbidden_child_requests'] == [],
         'all complete original runtime profiles and three-build readers executed before native')
    custody_path = output / 'complete-original-custody-closure/report.json'
    custody = json.loads(custody_path.read_bytes())
    need(custody['status'] == 'PASS_DECLARED_ONLY_ORIGINAL97_REFERENCE_AND_COMPLETE_CUSTODY'
         and custody['reference_cases'] == 97 and custody['Torch_executed'] is True
         and custody['native_executed'] is custody['compiler_executed'] is False
         and custody['all_source_and_runtime_inputs_unchanged'] is True
         and custody['explicit_actual_launcher_profile'] is True
         and custody['native_qualification_granted'] is False,
         'all97 original actual reference rows and complete strict custody executed in declared-only source tree')
    closure_pin = custody['actual_reference_custody']
    closure_path = Path(closure_pin['path'])
    need(closure_path.resolve().is_relative_to((output / 'complete-original-custody-closure').resolve())
         and identity(closure_path) == {key: closure_pin[key] for key in ('bytes', 'sha256')},
         'complete actual reference closure report bytes')
    closure = json.loads(closure_path.read_bytes())
    need(closure['status'] == 'PASS_COMPLETE_ORIGINAL97_REFERENCE_AND_ACTUAL_CUSTODY_CLOSURE'
         and closure['reference_cases'] == 97 and closure['all_declared_files_unchanged'] is True
         and closure['no_undeclared_repository_files'] is True
         and len(closure['launched_children']) == 1
         and all(closure['complete_original_reference_custody']['original_checks'].values())
         and len(closure['complete_original_reference_custody']['original_checks']) == 11,
         'whole actual process, installation and original eleven-check custody')
    directory = output / 'original-group'
    report = json.loads((directory / 'report.json').read_bytes())
    need(report['schema'] == 'heptatorch.common2699.signbit97.explicit-successor.v1'
         and report['status'] == GROUPS[group]['status']
         and report['source_sha256'] == '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'
         and report['native_sha256'] == '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5'
         and report['cases'] == report['original_cases'] == 97 and report['total_native_children'] == 213
         and report['native_executed'] is report['Torch_executed'] is True
         and report['all_inputs_unchanged'] is True
         and report['original_expected4_classification'] == 'FAIL_RETAINED'
         and report['actual_assigned_statuses'] == {'125': 1, '127': 10}
         and report['no_previous_numerical_qualification_transferred'] is True,
         'complete actually executed old97 plus independent97 and both retained expected4 failures')
    import ast
    gate_path = ROOT / 'tests/common2699_signbit_successor_v1/run.py'
    raw_gate = gate_path.read_bytes()
    nodes = [n for n in ast.parse(raw_gate).body if isinstance(n, ast.FunctionDef) and n.name == 'complete']
    need(len(nodes) == 1, 'one whole inner complete-process predicate')
    node = nodes[0]
    complete_body = b''.join(raw_gate.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    namespace = {'b': load(ROOT / 'tests/common2699_signbit_successor_v1/binding.py',
                           'signbit97_complete_inner_stream_binding'), 'json': json}
    exec(compile(complete_body, str(gate_path) + ':whole-complete', 'exec'), namespace)
    expected = ['complete-build-before', 'original97-native', 'original97-failure-pure',
                'original127-native', 'original127-failure-pure', 'successor97-native',
                'successor97-complete-pure', 'complete-build-after']
    need([r['name'] for r in report['processes']] == expected, 'all eight complete phases')
    for row in report['processes']:
        path = Path(row['directory'])
        need(path.resolve().is_relative_to(directory.resolve()), 'complete actual stage belongs to this run')
        namespace['complete'](row['process'], path, 1 if row['name'] == 'original97-native' else 0)
    decoded = {}
    for name, pin in report['artifacts'].items():
        path = Path(pin['path'])
        need(path.resolve().is_relative_to(directory.resolve())
             and identity(path) == {k: pin[k] for k in ('bytes','sha256')},
             'each complete native/pure/build/context/census artifact')
        decoded[name] = json.loads(path.read_bytes())
    names = {'complete-build-before.json', 'complete-build-after.json', 'context.json', 'build-inputs.json'}
    names |= {p+'/report.json' for p in ('original','original-pure','original127','original127-pure','successor','successor-pure')}
    names |= {p+'-files.json' for p in ('original','original127','successor')}
    need(set(decoded) == names, 'all thirteen declared whole artifacts')
    need(decoded['complete-build-before.json'] == decoded['complete-build-after.json']
         and decoded['complete-build-before.json']['complete_original2699_admission'] ==
             json.loads((output / 'complete-build-before.json').read_bytes()),
         'all three cold build admissions agree between original inner and outer predicates')
    for profile in ('original','successor'):
        native, pure = decoded[profile+'/report.json'], decoded[profile+'-pure/report.json']
        qualified = pure['original_qualification']
        need(native['schema'] == 'heptatorch.signbit.native-observation.v1'
             and native['cases'] == native['expected_cases'] == qualified['cases'] == 97
             and len(native['results']) == qualified['native_sessions'] == 106
             and native['native_executed'] is native['Torch_executed'] is True
             and native['compiler_executed'] is False and native['all_inputs_unchanged'] is True
             and native['full_installation_provenance_verified'] is True
             and native['local_observed_oracle'] is False,
             'entire actual97 population with strict fresh eleven-check reference')
        need(pure['native_executed'] is pure['Torch_executed'] is False
             and pure['all_original_numeric_owner_rollback_resource_and_reference_predicates_reexecuted'] is True
             and qualified['frames'] == native['frames']
             and qualified['assertions'] == native['checks']
             and qualified['owner_snapshots'] == native['owner_reads']
             and qualified['mapping_snapshots'] == native['mapping_reads'] == 12
             and qualified['physical_replay'] is True
             and qualified['additional_allocation_recoveries'] == 2
             and qualified['additional_successful_FE_transactions'] == qualified['additional_failed_FE_transactions'] == 6
             and qualified['original_installation_checks'] == qualified['original_installation_checks_passed'] == 11
             and qualified['reference_sha256'] == native['reference_sha256'],
             'all original full physical/numerical/Owner/OOM/FE/provenance predicates')
        need(native['source_sha256'] == pure['source_sha256'] == report['source_sha256']
             and native['native_sha256'] == pure['native_sha256'] == report['native_sha256'],
             'same actual complete2699 image in each complete native and pure report')
        if profile == 'original':
            need(native['status'] == 'FAIL' and native['failures'] == ['packet-controls']
                 and all(r['status'] == ('FAIL' if r['name']=='packet-controls' else 'PASS') for r in native['results'])
                 and pure['status'] == 'PASS_ALL97_AND_ORIGINAL_EXPECTED4_FAILURE_REPLAY'
                 and qualified['historical_expected4_failure_retained'] is True
                 and qualified['complete_ci_admission'] is False
                 and qualified['additional_packet_controls'] == 10 and qualified['original_packet_control_target'] == 13
                 and qualified == report['original_qualification'],
                 'only the precise historical125 expected4 assertion remains classified FAIL')
        else:
            need(native['status'] == 'PASS' and native['failures'] == []
                 and all(r['status'] == 'PASS' for r in native['results'])
                 and pure['status'] == 'PASS_ALL97_ASSIGNED_PROTOCOL_AND_COMPLETE_ORIGINAL_OWNER_REPLAY'
                 and qualified['additional_packet_controls'] == 13
                 and qualified['complete_ci_admission'] is True
                 and qualified['explicit_assigned125_127_protocol'] is True
                 and qualified == report['successor_qualification'],
                 'entire explicit current protocol successor passed separately')
    for name in ('original127','original127-pure'):
        value = decoded[name+'/report.json']
        need(value['status'] == 'PASS_COMPLETE_ORIGINAL127_EXPECTED4_FAILURE_RETAINED'
             and value['original_classification'] == 'FAIL'
             and value['historical_expected_status'] == 4 and value['actual_current_status'] == 10
             and value['original_assertion_not_modified'] is True
             and value['native_executed'] is (name == 'original127')
             and value['pure_replay'] is (name == 'original127-pure')
             and value['Torch_executed'] is False
             and value['source_sha256'] == report['source_sha256']
             and value['native_sha256'] == report['native_sha256'],
             'complete original127 actual expected4 failure and independent physical replay')
    need(decoded['original127/report.json']['finish'] == decoded['original127-pure/report.json']['finish'],
         'same complete original127 recorded transport')
    return dict(report=identity(directory / 'report.json'), status=report['status'],
        complete_original_profile_closure=identity(profile_path),
        original_cases=97, successor_cases=97, total_native_children=213,
        complete_original_phases=expected, original_expected4_classification='FAIL_RETAINED',
        actual_assigned_statuses=report['actual_assigned_statuses'],
        complete_original_native_and_pure_populations=True, native_executed=True,
        fresh_Torch_executed=True, complete_original_installation_checks=11,
        full_original35_qualified=False, full_PyTorch_rewrite_complete=False)'''

PROFILE = r'''def profile(group):
    need(group == 'signbit97', 'one complete original and explicit successor signbit97 group')
    return dict(schema='heptatorch.common2699.signbit97.hosted-resource.v1',
                group=group, startup_disk_bytes=8*GIB, disk_reserve_bytes=2*GIB,
                startup_memory_bytes=3*GIB, memory_reserve_bytes=2*GIB,
                group_output_cap_bytes=4*GIB, stop_before_group_bytes=3840*MIB,
                sample_interval_seconds=2, timeout_seconds=7200,
                whole_original_process_cleanup_and_stream_predicates_unchanged=True,
                original_local_resource_profiles_modified=False,
                native_numeric_Owner_or_rollback_predicates_modified=False,
                budget_is_preexecution_planning_not_measured_output=True)'''


def derive(name):
    u.need(name in PINS, "one complete fixed hosted source")
    raw = (OLD / (name + ".py")).read_bytes()
    u.need(hashlib.sha256(raw).hexdigest() == PINS[name], "complete original hosted source")
    edits = []
    def edit(before, after, reason):
        edits.append((before.encode() if isinstance(before, str) else before,
                      after.encode() if isinstance(after, str) else after, 1, reason))
    if name == "run":
        tree = ast.parse(raw)
        group_node = next(n for n in tree.body if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == "GROUPS" for t in n.targets))
        group_raw = b"".join(raw.splitlines(keepends=True)[group_node.lineno-1:group_node.end_lineno]).rstrip(b"\n")
        edit(group_raw, """GROUPS = {'signbit97': dict(package='tests/common2699_signbit_successor_v1', entry='run.py',
    cases=97, status='PASS_ALL97_EXPLICIT_SUCCESSOR_WITH_BOTH_ORIGINAL_EXPECTED4_FAILURES_RETAINED')}""",
             "one explicit complete147 group, no old numerical population transfer")
        edit("OWN = ('run.py', 'resource.py', 'source_preflight.py', 'prepare_inputs.py', 'input-lock.json', 'README.md')",
             "OWN = ('run.py', 'resource.py', 'source_preflight.py', 'adapter.py', 'reference_setup.py', 'input-lock.json', 'README.md', 'workflow-derivation.json')",
             "every actual new hosted producer remains captured")
        edit("WORKFLOW = '.github/workflows/hia-common2699-original-groups.yml'",
             "WORKFLOW = '.github/workflows/hia-common2699-signbit97-successor.yml'", "independent actual workflow")
        for function, replacement in (("fixed_inputs", FIXED), ("make_plan", PLAN), ("check_group", CHECK)):
            edit(u.function_span(raw, function), replacement, "explicit entire signbit97 " + function)
        edit("cold_build_function_counts=[2671,2678,2699], fresh_Torch_executed=False,",
             "cold_build_function_counts=[2671,2678,2699], fresh_Torch_executed=True,",
             "truthful actual fresh original reference execution after complete qualification")
        edit("exact_original_fixed_references_reused=True,", "exact_original_fixed_references_reused=False,",
             "this explicit successor collects both whole actual reference populations")
        allowed = {"fixed_inputs", "make_plan", "check_group", "execute"}
    elif name == "resource":
        edit(u.function_span(raw, "profile"), PROFILE, "separate preexecution hosted147 budget only")
        allowed = {"profile"}
    else:
        edit("ci.resource.profile('integral24')", "ci.resource.profile('signbit97')",
             "resource controls use this explicit profile")
        edit("limits.update(schema='heptatorch.common2699.original-groups.source-resource-control.v1',",
             "limits.update(schema='heptatorch.common2699.signbit97.source-resource-control.v2',\n"
             "                  disk_reserve_bytes=32*1024*1024, memory_reserve_bytes=256*1024*1024,",
             "only the two tiny source-control children use explicit32MiB disk/256MiB memory reserves; native profiles unchanged")
        edit("'all four independent complete jobs'", "'one independent complete signbit97 job'",
             "precise selected-job diagnostic")
        edit("'PASS_ALL_FOUR_ACTUAL_PLANS_AND_PUBLIC_CLI_INTERFACES_SOURCE_ONLY'",
             "'PASS_SIGNBIT97_ACTUAL_PLAN_AND_PUBLIC_CLI_SOURCE_ONLY'", "finite actual source preflight status")
        edit("len(plan['stages']) == 11", "len(plan['stages']) == 18",
             "complete runtime profile, separate real NumPy installation report, and actual original97 custody closure")
        allowed = {"check_resource_supervisor", "main"}
    body, proof = u.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.common2699.signbit97.hosted-whole-source-inverse.v1",
                 wrapper=name, whole_original_source_inverse=True,
                 original_supervised_execution_and_cleanup_predicates_unchanged=True,
                 native_or_Torch_execution_by_derivation=False,
                 all_original97_numeric_owner_error_and_oom_predicates_unchanged=True)
    return body, proof


def workflow_proof():
    import copy
    import json
    path = HERE / "workflow-derivation.json"
    proof = json.loads(path.read_bytes())
    original = proof["complete_original_workflow_utf8"]
    u.need(hashlib.sha256(original.encode()).hexdigest() == proof["original_sha256"],
           "entire original frozen workflow byte identity")
    current = copy.deepcopy(json.loads(original))
    for row in proof["edits"]:
        target = current
        for part in row["path"][:-1]:
            target = target[part]
        key = row["path"][-1]
        u.need(target[key] == row["before"], "exact previous whole workflow field")
        target[key] = row["after"]
    actual = (ROOT / ".github/workflows/hia-common2699-signbit97-successor.yml").read_bytes()
    u.need((json.dumps(current, indent=2) + "\n").encode() == actual,
           "complete executed workflow equals the explicit transformation")
    restored = copy.deepcopy(current)
    for row in reversed(proof["edits"]):
        target = restored
        for part in row["path"][:-1]:
            target = target[part]
        key = row["path"][-1]
        u.need(target[key] == row["after"], "exact current whole workflow field")
        target[key] = row["before"]
    u.need(json.dumps(restored, indent=2) + "\n" == original, "complete original workflow byte inverse")
    return dict(original_sha256=proof["original_sha256"],
                actual_sha256=hashlib.sha256(actual).hexdigest(),
                complete_original_workflow_inverse=True)


def execute(name, namespace):
    body, proof = derive(name)
    namespace["WHOLE_SIGNBIT97_HOSTED_INVERSE"] = proof
    namespace["HOSTED_WORKFLOW_PROOF"] = workflow_proof
    exec(compile(body, str(HERE / (name + ".py")) + ":whole-inverse", "exec", dont_inherit=True, optimize=0), namespace)
