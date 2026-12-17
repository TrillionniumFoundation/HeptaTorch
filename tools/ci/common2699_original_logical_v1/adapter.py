"""Whole original hosted-coordinator/resource/preflight inverses for logical147."""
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
spec = importlib.util.spec_from_file_location("logical147_whole_hosted_inverse", UTILITY)
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)

FIXED = r'''def fixed_inputs():
    HOSTED_WORKFLOW_PROOF()
    shared_lock, shared_inputs = shared.fixed_inputs()
    lock = json.loads((HERE / 'input-lock.json').read_bytes())
    need(lock['schema'] == 'heptatorch.common2699.logical147.frozen-inputs.v1'
         and lock['shared_coordinator_sha256'] == SHARED_SHA, 'whole fixed logical147/current input population')
    paths = {ROOT / relative for relative in shared_inputs}
    for relative, expected in lock['frozen_original_inputs'].items():
        need(identity(ROOT / relative) == expected, 'complete original logical147 or frozen input: ' + relative)
        paths.add(ROOT / relative)
    paths.update(HERE / name for name in OWN)
    paths.add(ROOT / WORKFLOW)
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return dict(shared=shared_lock, original_groups=lock), before'''

PLAN = r'''def make_plan(output, group, locks, before):
    need(group == 'logical147', 'one complete original logical147 group')
    original = shared.make_plan(output, locks['shared'], before)
    selected = original['stages'][:9]
    need(tuple(row['name'] for row in selected) == SETUP_STAGES, 'all unchanged nine complete setup stages')
    flags = [sys.executable, '-I', '-S', '-B']
    package = ROOT / 'tests/common2699_original_logical_v1'
    stages = list(selected)
    stages.append(dict(name='logical147-source-inverse-and-fixed-reference', timeout_seconds=600,
        argv=[*flags, str(package / 'check.py'), '--output', str(output / 'logical147-source-preflight')]))
    limits = resource.profile(group)
    stages.append(dict(name='complete-original-logical147', timeout_seconds=limits['timeout_seconds'],
        argv=[*flags, str(package / 'run.py'),
              '--build-report', str(output / 'common2699-build/build.json'),
              '--base-build-report', str(output / 'common2678-build/build.json'),
              '--common-build-report', str(output / 'common2671-build/build.json'),
              '--donor-parent-source', str(output / 'donor2553/aggregate.hepta'),
              '--output', str(output / 'original-group')],
        resource_profile=limits, all_original_numeric_owner_and_oom_predicates_unchanged=True))
    return dict(schema='heptatorch.common2699.logical147.hosted-plan.v1', group=group,
        stages=stages, group_contract=GROUPS[group], resource_profile=limits,
        complete_original_shared_plan=original,
        selected_complete_original_setup_stage_names=list(SETUP_STAGES),
        unselected_shared_numerical_gates_qualified=False,
        actual_Torch_reexecuted=False, original_fixed_reference_reused=True,
        source_inputs=before, output=str(output), native_executed_by_plan=False,
        full_original35_qualified=False, full_PyTorch_rewrite_complete=False)'''

CHECK = r'''def check_group(output, group):
    need(group == 'logical147', 'only the complete original logical147 result')
    directory = output / 'original-group'
    report = json.loads((directory / 'report.json').read_bytes())
    need(report['schema'] == 'heptatorch.common2699.logical147.full-suite.v1'
         and report['status'] == GROUPS[group]['status']
         and report['source_sha256'] == '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'
         and report['native_sha256'] == '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5',
         'complete current logical147 group and exact cold source/ELF')
    need(report['cases'] == 147 and report['packet_controls'] == 18
         and report['allocation_controls'] == 2 and report['native_children'] == 150
         and report['native_executed'] is True and report['Torch_executed'] is False
         and report['all_inputs_unchanged'] is True
         and report['no_historical_numerical_qualification_transferred'] is True
         and report['original_numeric_owner_error_rollback_and_oom_predicates_preserved'] is True,
         'all original populations and unchanged comparison/failure predicates')
    # Keep the whole new gate's original complete-process function. Its inner
    # supervisor writes runner.json; unlike the outer CI it does not duplicate
    # that receipt into process.json. Do not invent a second execution receipt.
    import ast
    gate_path = ROOT / 'tests/common2699_original_logical_v1/run.py'
    raw_gate = gate_path.read_bytes()
    nodes = [n for n in ast.parse(raw_gate).body if isinstance(n, ast.FunctionDef) and n.name == 'complete']
    need(len(nodes) == 1, 'one complete original logical147 inner process predicate')
    node = nodes[0]
    complete_body = b''.join(raw_gate.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    namespace = {'b': load(ROOT / 'tests/common2699_original_logical_v1/binding.py',
                           'logical147_complete_inner_stream_binding')}
    exec(compile(complete_body, str(gate_path) + ':complete-whole-function', 'exec'), namespace)
    expected = ['complete-build-before', 'original-logical147-native', 'complete-owner-pure', 'complete-build-after']
    need([r['name'] for r in report['processes']] == expected, 'all four full stages in exact order')
    for row in report['processes']:
        path = Path(row['directory'])
        need(path.resolve().is_relative_to(directory.resolve()), 'actual stage streams belong to this complete run')
        need(json.loads((path / 'runner.json').read_bytes()) == row['process'],
             'whole actual inner supervisor receipt equals the complete group report')
        namespace['complete'](row['process'], path)
    decoded = {}
    for name, pin in report['artifacts'].items():
        path = Path(pin['path'])
        need(path.resolve().is_relative_to(directory.resolve()) and identity(path) == {k: pin[k] for k in ('bytes','sha256')},
             'every complete native/pure/before/after/census/context artifact')
        decoded[name] = json.loads(path.read_bytes())
    need(set(decoded) == {'native','pure','before','after','native_files','context','build_inputs'},
         'entire declared artifact population')
    need(decoded['before'] == decoded['after']
         and decoded['before']['complete_original2699_admission'] ==
             json.loads((output / 'complete-build-before.json').read_bytes()),
         'all three actual cold build admissions agree across inner and outer readers')
    native, pure = decoded['native'], decoded['pure']
    need(native['schema'] == 'heptatorch.logical-reductions.qualification.v1'
         and native['status'] == 'PASS' and native['cases'] == 147
         and native['packet_controls'] == 18 and native['allocation_controls'] == 2
         and native['native_children'] == 150 and native['all_native_EOF'] is True
         and native['native_executed'] is True and native['torch_executed'] is False,
         'the complete unchanged original logical qualification passed')
    need(pure['status'] == 'PASS_ALL147_ORIGINAL_PREDICATES_AND_COMPLETE_CAPTURED_OWNERS'
         and pure['cases'] == 147 and pure['counts']['sessions'] == 150
         and pure['counts']['frames'] == native['frames']
         and pure['original_final_qualifier'] == report['original_final_qualifier']
         and pure['counts'] == report['original_owner_counts']
         and pure['every_original_observed_owner_consumed'] is True
         and pure['every_native_frame_consumed'] is True
         and pure['all_original_case_control_and_resource_predicates_reexecuted'] is True
         and pure['resource_syscalls_executed'] is False
         and pure['native_executed'] is False and pure['Torch_executed'] is False,
         'all complete captured Owner and original case/control/resource replay predicates')
    for actual in (native, pure):
        need(actual['source_sha256'] == report['source_sha256']
             and actual['native_sha256'] == report['native_sha256'], 'same exact image in every final report')
    return dict(report=identity(directory / 'report.json'), status=report['status'],
        original_cases=147, packet_controls=18, allocation_controls=2, native_children=150,
        complete_original_phases=expected, owner_counts=pure['counts'],
        whole_original_native_pure_qualifier_executed=True, native_executed=True,
        fresh_Torch_executed=False, full_original35_qualified=False, full_PyTorch_rewrite_complete=False)'''

PROFILE = r'''def profile(group):
    need(group == 'logical147', 'one complete original logical147 group')
    return dict(schema='heptatorch.common2699.logical147.hosted-resource.v1',
                group=group, startup_disk_bytes=6*GIB, disk_reserve_bytes=2*GIB,
                startup_memory_bytes=3*GIB, memory_reserve_bytes=2*GIB,
                group_output_cap_bytes=2*GIB, stop_before_group_bytes=1920*MIB,
                sample_interval_seconds=2, timeout_seconds=5400,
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
        edit(group_raw, """GROUPS = {'logical147': dict(package='tests/common2699_original_logical_v1', entry='run.py',
    cases=147, status='PASS_COMMON2699_COMPLETE_LOGICAL147_AND_ALL_CAPTURED_OWNER_REPLAY')}""",
             "one explicit complete147 group, no old numerical population transfer")
        edit("OWN = ('run.py', 'resource.py', 'source_preflight.py', 'prepare_inputs.py', 'input-lock.json', 'README.md')",
             "OWN = ('run.py', 'resource.py', 'source_preflight.py', 'adapter.py', 'input-lock.json', 'README.md', 'workflow-derivation.json')",
             "every actual new hosted producer remains captured")
        edit("WORKFLOW = '.github/workflows/hia-common2699-original-groups.yml'",
             "WORKFLOW = '.github/workflows/hia-common2699-original-logical147.yml'", "independent actual workflow")
        for function, replacement in (("fixed_inputs", FIXED), ("make_plan", PLAN), ("check_group", CHECK)):
            edit(u.function_span(raw, function), replacement, "explicit entire logical147 " + function)
        allowed = {"fixed_inputs", "make_plan", "check_group"}
    elif name == "resource":
        edit(u.function_span(raw, "profile"), PROFILE, "separate preexecution hosted147 budget only")
        allowed = {"profile"}
    else:
        edit("ci.resource.profile('integral24')", "ci.resource.profile('logical147')",
             "resource controls use this explicit profile")
        edit("'all four independent complete jobs'", "'one independent complete logical147 job'",
             "precise selected-job diagnostic")
        edit("'PASS_ALL_FOUR_ACTUAL_PLANS_AND_PUBLIC_CLI_INTERFACES_SOURCE_ONLY'",
             "'PASS_LOGICAL147_ACTUAL_PLAN_AND_PUBLIC_CLI_SOURCE_ONLY'", "finite actual source preflight status")
        allowed = {"check_resource_supervisor", "main"}
    body, proof = u.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.common2699.logical147.hosted-whole-source-inverse.v1",
                 wrapper=name, whole_original_source_inverse=True,
                 original_supervised_execution_and_cleanup_predicates_unchanged=True,
                 native_or_Torch_execution_by_derivation=False,
                 all_original147_numeric_owner_error_and_oom_predicates_unchanged=True)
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
    actual = (ROOT / ".github/workflows/hia-common2699-original-logical147.yml").read_bytes()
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
    namespace["WHOLE_LOGICAL147_HOSTED_INVERSE"] = proof
    namespace["HOSTED_WORKFLOW_PROOF"] = workflow_proof
    exec(compile(body, str(HERE / (name + ".py")) + ":whole-inverse", "exec", dont_inherit=True, optimize=0), namespace)
