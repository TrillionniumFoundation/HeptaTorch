#!/usr/bin/env python3
"""Exact SOURCE506/two-cold producer admission; no native application is executed here."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-admission-v1/"
FIXED = {"core":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/apply_composition.py","blob_sha":"a1a464aaa2e2fa5659f19322154ff4c657f185fd","bytes":54180,"sha256":"07841833b073147e000528c4d04b6f269e82c523a17c0e901c4dccae516cb552"},"core_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/input.json","blob_sha":"f3cf0ab802a5118393ce709b29a5aca54dc428b8","bytes":93170,"sha256":"bdcd53cba4fe0b385c93253ae487888f384ca72019704d6d027e0f7f61bd34e0"},"workflow_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/cold-workflow-v1/workflow-input.json","blob_sha":"419e446875e3a88437ce42b5fd0ede56a641183e","bytes":143368,"sha256":"f25d5d8470d60266731d8d77c9885c91ab6517b03139d1522b9858bfaf3b07b3"},"cold_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/cold-workflow-v1/cold-input.json","blob_sha":"fcb88b0cca1014e8d296236cfa968ba293716295","bytes":93177,"sha256":"7a277335d8b29dcc4aa0266b52a12a111ef4dcd3cab0076caaa9d1d96a32a6e0"},"cold":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/cold-workflow-v1/qualify_two_cold.py","blob_sha":"e6bea9af043c487e48c3b3d8828053aab92fc6c9","bytes":40845,"sha256":"a0a2580162dd03e15c446ba117e44380417cab3547f6681ea7b9e50fe66f8c5f"},"parent":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/cold-workflow-v1/run_two_cold.py","blob_sha":"6e4d42f686de3333f759186c8758e452e77eb686","bytes":66808,"sha256":"f2f15e30c287cc0ce0f4694f3894165ea2785f3284ab8907908089fabff1e2a4"},"source_reader":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/run_source.py","blob_sha":"574e03ec0acaff30710edb9d85c84b9a7a623ac1","bytes":55254,"sha256":"c3a7ef396093ab28acee5b2e75c06e5b21e4759f3b4888c9d4290fb33230e592"},"source_driver":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/phase_source.py","blob_sha":"267fa0d7f137dce51788d1b605e853ef7afe9abb","bytes":16226,"sha256":"2e4c8f144cd83efce83a1313aaf45eccfbe5bfe7dbb9cba281eb6e6ceefb04d5"},"source_workflow_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/workflow-input.json","blob_sha":"b5b8b2b1157c6b696a12dae5cb0b5343e6098f05","bytes":126501,"sha256":"32f81b1dd9a016456b974b09abcfc5430a8a8b5f14267d95d598a1e98cc2f9d8"},"outer":{"blob_sha":"da3b245821c69fa73801fcfda751a55c6dadba61","bytes":12910,"path":"continuation/f64_normalization_saved24_output_alias_v1/source-workflow-v1/helpers/outer_supervision.py","sha256":"2c64fc7ee2f18efd2f06c9957937243cdcba71829aa7c4a375b14236b8829e39"},"phase_reader":{"blob_sha":"24adb1695d6ca572f656b653a8ade5be802614e8","bytes":30234,"path":"continuation/bool_clone_raw_preservation_v1/native-workflow-v1/retained-i64-expanded-native-v1/read_outputs.py","sha256":"cf087afb4ef2bb1de7a459f07266bed98fc8225ecc7ddf1d73289ca48cd97685"}}
SCHEMA = "heptatorch.current-operator-inputs-union.native-producer-admission.v1"
STATUS = "PASS_COMPLETE_UNIFIED53_PRODUCER_ADMISSION_ONLY"
CORE_INPUT = FIXED["core_input"]
CORE_APPLY = FIXED["core"]
SOURCE_READER = FIXED["source_reader"]
SOURCE_DRIVER = FIXED["source_driver"]
SOURCE_WORKFLOW_INPUT = FIXED["source_workflow_input"]
ORIGINAL_CONTRACT = {"blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
STAGES = ("cold-a", "cold-b")
CURRENT_UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13",
                 "scan3920v1_14", "scan3920v1_22", "public_backward_inputs_v1", "owners")
BASE3 = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")
LIMIT = 64 << 20


def raw_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def boot(repository, input_path, input_sha256):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != input_sha256:
        raise ValueError("whole explicit unified producer admission input")
    K = json.loads(raw)
    program = root / FIXED["core"]["path"]
    body = program.read_bytes()
    if raw_identity(body) != {key: FIXED["core"][key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete fixed unified source producer")
    A = types.ModuleType("native_admission_exact_unified_core")
    A.__file__ = str(program)
    exec(compile(body, str(program), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and path == root / PREFIX / "input.json"
           and K["schema"] == "heptatorch.current-operator-inputs-union.native-admission-input.v1"
           and A.same(K["dependencies"], FIXED)
           and set(K["programs"]) == {"admission"}
           and K["programs"]["admission"]["path"] == PREFIX + "admission.py"
           and Path(__file__).absolute() == root / K["programs"]["admission"]["path"],
           "exact independent admission namespace and complete repository")
    custody.read(path, raw_identity(raw), 1 << 20)
    custody.read(Path(__file__).absolute(), K["programs"]["admission"], 1 << 20)
    W = A.decode(custody.read(root / FIXED["workflow_input"]["path"], FIXED["workflow_input"], 1 << 20))
    expected = {pin["path"]: pin for pin in W["files"]}
    for pin in [FIXED["workflow_input"], K["programs"]["admission"]]:
        A.need(pin["path"] not in expected or A.same(expected[pin["path"]], pin),
               "one immutable runtime file at each exact path")
        expected[pin["path"]] = pin
    A.need(K["files"] == [expected[name] for name in sorted(expected)]
           and type(K["file_count"]) is int and K["file_count"] == len(expected)
           and type(K["python_count"]) is int
           and K["python_count"] == sum(name.endswith(".py") for name in expected)
           and type(K["full_file_bytes"]) is int
           and K["full_file_bytes"] == sum(pin["bytes"] for pin in expected.values()),
           "entire previous334 closure plus only current admission and original W")
    for pin in K["files"]:
        source = custody.read(root / pin["path"], pin, 1 << 20)
        if pin["path"].endswith(".py"):
            compile(source, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
    _, I, unused = A.bind_input(root, root / CORE_INPUT["path"], CORE_INPUT["sha256"], custody)
    J = A.decode(custody.read(root / FIXED["cold_input"]["path"], FIXED["cold_input"], 1 << 20))
    modules = {}
    for role in ("cold", "parent", "outer", "phase_reader"):
        pin = FIXED[role]
        modules[role] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                     root / pin["path"], "unified_producer_" + role)
    A.need(A.same(W["core_input"], CORE_INPUT) and A.same(W["core_program"], CORE_APPLY)
           and A.same(W["cold_input"], FIXED["cold_input"])
           and A.same(W["programs"]["cold"], FIXED["cold"])
           and A.same(W["programs"]["runner"], FIXED["parent"])
           and A.same(J["source_input"], CORE_INPUT)
           and A.same(J["programs"]["apply"], CORE_APPLY),
           "complete original producer and two-cold input bindings")
    custody.stable()
    return A, custody, root, K, I, J, W, modules, dict(path=str(path), **A.identity(raw))


def expected_phase_intents(root, scope, W, executable, retained):
    exe = str(executable)
    recovery = [exe, "-I", "-S", "-B", str(root / W["recovery_programs"]["recover"]["path"]),
        "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
        "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
        "--output", str(scope / "recovered")]
    apply = [exe, "-I", "-S", "-B", str(root / W["programs"]["stage"]["path"]), "run",
        "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
        "--input-sha256", W["core_input"]["sha256"], "--source", str(scope / "recovered/source70"),
        "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
    read = list(apply)
    read[5] = "read"
    cold = [exe, "-I", "-S", "-B", str(root / W["programs"]["cold"]["path"]),
        "--repository", str(root), "--input", str(root / W["cold_input"]["path"]),
        "--input-sha256", W["cold_input"]["sha256"], "--repair", str(scope / "repair"),
        "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
        "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
        "--output", str(scope / "cold")]
    return {name: dict(argv=argv, seconds=2040, directory=str(scope / (name + "-process")))
            for name, argv in (("recovery", recovery), ("apply", apply), ("read", read), ("cold", cold))}


def source_state_bound(A, custody, repository, I, repair, J, parent_environment):
    root, repair = Path(repository), Path(repair).absolute()
    scope = repair.parent
    modules = {}
    for key in ("source_reader", "phase_reader", "outer"):
        pin = J["programs"][key]
        modules[key] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                    root / pin["path"], "operator_inputs_cold_fixed_" + key)
    U, R, S = (modules[key] for key in ("source_reader", "phase_reader", "outer"))
    W = A.decode(custody.read(root / SOURCE_WORKFLOW_INPUT["path"], SOURCE_WORKFLOW_INPUT, 1 << 20))
    A.need(A.same(W["core_input"], CORE_INPUT) and A.same(W["core_program"], CORE_APPLY)
           and A.same(W["programs"]["runner"], SOURCE_READER)
           and A.same(W["programs"]["stage"], SOURCE_DRIVER),
           "whole repaired322 SOURCE code/input binding; no inherited ARM qualification")
    environment = dict(parent_environment)
    context = {name: environment[name] for name in U.PUBLIC_FIELDS}
    A.need(set(environment) == {"PATH", "LANG", "LC_ALL"} | set(U.PUBLIC_FIELDS)
           and context["GITHUB_ACTIONS"] == "true"
           and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and context["GITHUB_JOB"] == "operator-inputs-union-cold"
           and root == Path(context["GITHUB_WORKSPACE"]) / ".operator-inputs-union-cold-current"
           and scope.parent == Path(context["RUNNER_TEMP"])
           and scope.name == "heptatorch-operator-inputs-union-cold-" + context["GITHUB_RUN_ID"]
               + "-" + context["GITHUB_RUN_ATTEMPT"]
           and not scope.is_relative_to(Path(context["GITHUB_WORKSPACE"]))
           and custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
           and A.same(A.decode(custody.read(scope / "current-job.json", limit=1 << 20)), context),
           "actual same x86 job, detached head, context and fresh evidence scope")
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "same actual x86-64 SOURCE and cold job")
    executable = Path(sys.executable).resolve(strict=True)
    phases, stages = {}, {}
    for mode, name in (("run", "apply"), ("read", "read")):
        argv = [str(executable), "-I", "-S", "-B", str(root / SOURCE_DRIVER["path"]), mode,
                "--repository", str(root), "--input", str(root / CORE_INPUT["path"]),
                "--input-sha256", CORE_INPUT["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(repair)]
        directory = scope / (name + "-process")
        saved = A.decode(custody.read(directory / "runner.json", limit=4 << 20))
        phases[name] = R.stopped(A, custody, S, directory, argv, 2040, saved, {0}, True)
        stages[name] = U.read_stage(A, custody, root, scope, W, mode, phases[name])
    recovered = U.recovered_source(A, custody, R, scope)
    complete = A.decode(A.encode(U.read_source(A, custody, R, root, scope, W, I)))
    original_report = complete["original_report"]
    report, pin = original_report["value"], original_report["fact"]
    C = A.decode(custody.read(root / ORIGINAL_CONTRACT["path"], ORIGINAL_CONTRACT, 1 << 20))
    candidate = repair / "candidate"
    original_client = scope / "recovered/hardsigmoid-client14"
    build_client = repair / "operator-baseline/metadata-stage/client14"
    public_client = repair / "client14"
    BI = A.read_json(custody, root, I["parents"]["inputs"]["input"])
    JI = A.read_json(custody, root, BI["joint"]["input"])
    hia_pin = report["complete_evidence_reports"]["final-hia-source.json"]["pin"]
    hia = A.decode(custody.read(repair / "final-hia-source.json", hia_pin, 64 << 20))
    A.need(A.same(report["runtime_counts"], dict(functions=4230, blocks=43415, instructions=199420))
           and report["external_source_call_sites"] == complete["external_source_call_sites"] == 22398
           and A.same(report["all14_limits"], C["limits"]) and len(C["limits"]) == 14
           and C["counts"]["external_calls"] == 22154
           and A.same(report["unchanged_original46_object_expectations"], I["future_original46_objects"])
           and all(A.same(value, C["products"][name])
                   for name, value in I["future_original46_objects"].items())
           and report["candidate"] == str(candidate)
           and report["client14"] == str(public_client)
           and report["build_client14"] == str(build_client)
           and report["parent_client14"] == str(original_client)
           and A.same(complete["complete_final_client14"], I["final_client14"])
           and A.same(complete["complete_build_client14"], JI["expected_client14"])
           and A.same(report["final_runtime"], I["final_runtime"])
           and A.same(hia["source_summary"]["module_dependencies"],
                      A.decode(custody.read(root / BI["function_packet"]["path"], BI["function_packet"],
                                            1 << 20))["complete_module_dependencies"]),
           "whole070/53 source, all original limits and three separately produced client domains")
    A.need(len(C["after_client14"]) == len(JI["expected_client14"]) == len(I["final_client14"]) == 14
           and len({original_client, build_client, public_client}) == 3
           and not A.same(C["after_client14"], JI["expected_client14"])
           and not A.same(JI["expected_client14"], I["final_client14"]),
           "original hardsigmoid14, metadata joint14 and final ordered14 remain distinct")
    A.whole_tree(custody, original_client, C["after_client14"])
    A.whole_tree(custody, build_client, JI["expected_client14"])
    A.whole_tree(custody, public_client, I["final_client14"])
    actual = A.whole_tree(custody, candidate, report["complete_final_source71"])
    manifest = A.decode(actual[A.MANIFEST])
    manifest_identity = {key: I["manifest"][key] for key in ("blob_sha", "bytes", "sha256")}
    A.need(len(actual) == 71 and A.same(A.identity(actual[A.RUNTIME]), I["final_runtime"])
           and A.same(A.identity(actual[A.MANIFEST]), manifest_identity)
           and manifest["runtime"]["sha256"] == I["final_runtime"]["sha256"]
           and len(manifest["units"]) == 53
           and [row["name"] for row in manifest["units"]][-2:] == [I["new_unit"], "owners"]
           and A.same(hia["complete_source71"], report["complete_final_source71"]),
           "whole final070 aggregate and manifest with53 original-order modules")
    unchanged = [row["name"] for row in manifest["units"]
                 if row["name"] + ".o" in I["future_original46_objects"]]
    changed = [row["name"] for row in manifest["units"] if row["name"] not in unchanged]
    A.need(len(unchanged) == 46 and changed == list(CURRENT_UNITS),
           "manifest-derived exact46 old object sources and seven changed/new sources")
    source_report = dict(after_source71=report["complete_final_source71"], external_call_sites=22398,
        summary=hia["source_summary"], runtime_counts=I["runtime_counts"],
        changed_owner_units=list(CURRENT_UNITS), unchanged_object_source_units=46,
        complete_stopped_source=complete, complete_source_phases=phases,
        complete_stage_readbacks=stages, complete_original_recovery=recovered,
        actual_context=context, original_contract=ORIGINAL_CONTRACT,
        parent_source=report["parent_source"], parent_client14=str(original_client),
        public_client14=str(public_client), build_client14=str(build_client),
        complete_original_client14=C["after_client14"],
        complete_metadata_build_client14=JI["expected_client14"],
        complete_final_public_client14=I["final_client14"],
        source_workflow_contract_used_for_code_and_input_binding_only=SOURCE_WORKFLOW_INPUT,
        actual_source_architecture="x86_64", no_ARM_or_previous_cold_qualification_transferred=True,
        original64MiB_reports_and4MiB_receipts_unchanged=True,
        same_job_fresh_run_and_read=True, complete506_source_outputs_verified=True,
        three_internal600_stages_in_each_original2040_SOURCE_supervisor=True,
        known_GC_release_blocker_pending=True, numeric_qualification=False)
    custody.stable()
    return C, candidate, build_client, source_report, pin



def read_cold_bound(A, custody, root, J, I, output, stopped_module, outer, cold_module, parent_environment):
    """Pure full two-cold read after all108 original tool processes stop."""
    output = Path(output).absolute()
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.current-operator-inputs-union.two-cold.v1"
           and report["status"] == "PASS_ACTUAL_OPERATOR_INPUTS_TWO_COLD_ONLY"
           and "error" not in report and "retention_error" not in report
           and report["actual_HIA_compilation"] is True
           and report["actual_native_application_executed"] is False
           and report["numeric_qualification"] is False
           and report["actual_Torch"] is False and report["full_PyTorch_qualification"] is False
           and report["known_GC_release_blocker_pending"] is True,
           "complete stopped two-cold success and compile-only authority")
    C, candidate, client, source_report, source_pin = source_state_bound(
        A, custody, root, I, Path(report["repair"]), J, parent_environment)
    admission = A.encode(source_report)
    A.need(custody.read(output / "source-admission.json", report["source_admission"], 64 << 20) == admission
           and A.same(report["source_report"], source_pin)
           and A.same(report["source_summary"], source_report["summary"])
           and A.same(report["runtime_counts"], I["runtime_counts"]),
           "entire same-job original union run/read admission unchanged")
    specs = cold_module.build_specs(A, C, source_report)
    executable = Path(sys.executable).resolve(strict=True)
    A.need(report["actual_interpreter"]["path"] == str(executable),
           "same exact original isolated interpreter")
    custody.read(executable, report["actual_interpreter"], 32 << 20)
    compiler, linker = Path(report["compiler"]), Path(report["linker"])
    custody.read(compiler, C["compiler"], 1 << 20)
    custody.read(linker, C["linker"], 1 << 20)
    builds = []
    A.need(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
           "both original complete build records")
    for saved, label in zip(report["cold_builds"], STAGES):
        directory = output / label
        value = cold_module.verify_cold(A, custody, C, candidate, directory / "native",
                            specs[label], changed_units=CURRENT_UNITS)
        A.need(saved["label"] == label and saved["source"] == str(candidate)
               and A.same(saved["build_spec"], specs[label])
               and A.same(saved["complete_build"], value),
               "each full build rederived from every original current input and product")
        argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
        terminal = saved["outer_original_supervisor"]
        stored = A.decode(custody.read(directory / "supervisor/runner.json", limit=4 << 20))
        A.need(A.same(stored, terminal["value"]), "whole saved original builder receipt")
        checked = stopped_module.stopped(A, custody, outer, directory / "supervisor",
                                         argv, 330, stored, {0}, True)
        A.need(A.same(checked["receipt"], terminal["receipt"])
               and A.same(checked["complete_streams"], terminal["complete_streams"])
               and custody.read(directory / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
                   == custody.read(directory / "supervisor/runner.stdout", limit=64 << 20),
               "all original builder streams, EOFs and exact stopped incarnations")
        builds.append(dict(label=label, source=str(candidate), build_spec=specs[label],
                           complete_build=value, outer_original_supervisor=terminal))
    images = cold_module.compare_builds(A, custody, C, builds)
    A.need(A.same(images, report["observed_images"])
           and report["all108_processes_executed"] is True
           and report["all114_product_instances_read"] is True
           and report["all57_products_equal"] is True
           and report["all46_original_objects_exact_each"] is True
           and report["physical_relocations_each"] == 22398
           and report["all14_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True,
           "complete current compilation, physical relocations and byte repeatability")
    tree = report["complete_output_tree_before_terminal_report"]
    A.need(set(A.inventory(output)) == set(tree["files"]) | {"REPORT.json"},
           "complete original cold output roster")
    total = 0
    for name, pin in tree["files"].items():
        A.need(pin["path"] == str(A.relative(output, name)), "literal full output path")
        total += len(custody.read(Path(pin["path"]), pin, 64 << 20))
    A.need(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
           and type(tree["bytes"]) is int and total == tree["bytes"] <= 1 << 30
           and tree["controller_budget_bytes"] == 1 << 30
           and tree["controller_file_budget_bytes"] == 64 << 20,
           "all complete original output bytes within unchanged budgets")
    for path, fact in report["complete_input_custody"].items():
        A.need(path == fact["path"], "original literal full custody path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[path], fact), "all original bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.current-operator-inputs-union.two-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_OPERATOR_INPUTS_TWO_COLD_ONLY",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw), value=report),
                complete_cold_builds=builds, observed_images=images, complete_output_tree=tree,
                complete_source_admission=report["source_admission"],
                whole_source_admission_recomputed_and_equal=True,
                all108_processes_stopped=True, all114_product_instances_read=True,
                all46_original_objects_exact_each=True, physical_relocations_each=22398,
                runtime=I["final_runtime"], runtime_counts=I["runtime_counts"],
                actual_HIA_compilation=True, actual_native_application_executed=False,
                actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False,
                known_GC_release_blocker_pending=True)



def syntax_environment_bound(P, root, retained, scope, parent_environment):
    P.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0 and os.uname().sysname == "Linux"
         and os.uname().machine == "x86_64", "actual isolated CPython3.12 x86 compile process")
    P.no_links(root)
    P.no_links(retained)
    P.no_links(scope)
    P.need(root.is_dir() and retained.is_dir() and scope.is_dir() and root != retained and Path.cwd() == root,
         "actual repository cwd and existing fresh evidence directory")
    context = {name: parent_environment[name] for name in P.PUBLIC_FIELDS}
    P.need(all(type(value) is str and value and "\0" not in value for value in context.values()),
         "all original ten public job fields")
    P.need(context["GITHUB_ACTIONS"] == "true"
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and context["GITHUB_JOB"] == "operator-inputs-union-cold"
         and root == Path(context["GITHUB_WORKSPACE"]) / ".operator-inputs-union-cold-current"
         and retained == Path(context["GITHUB_WORKSPACE"]) / ".operator-inputs-union-cold-retained"
         and scope.parent == Path(context["RUNNER_TEMP"])
         and scope.name == "heptatorch-operator-inputs-union-cold-" + context["GITHUB_RUN_ID"]
             + "-" + context["GITHUB_RUN_ATTEMPT"]
         and not scope.is_relative_to(Path(context["GITHUB_WORKSPACE"])),
         "exact independent operator union SOURCE job and evidence paths")
    return context



def syntax_contract_bound(P, root, retained, input_path, input_sha256, scope, parent_environment):
    context = syntax_environment_bound(P, root, retained, scope, parent_environment)
    P.need(input_path == root / P.PREFIX / "workflow-input.json", "fixed full input path")
    raw, fact = P.whole(input_path)
    P.need(type(input_sha256) is str and P.identity(raw)["sha256"] == input_sha256,
         "caller-bound whole workflow input")
    value = P.decode(raw)
    P.need(value["schema"] == "heptatorch.current-operator-inputs-union.cold-workflow-input.v1"
         and type(value["files"]) is list and type(value["file_count"]) is int
         and type(value["python_count"]) is int and type(value["full_file_bytes"]) is int,
         "typed complete workflow population")
    own = value["programs"]["syntax_preflight"]
    P.need(own["path"] == P.PREFIX + "verify_python.py"
         and Path(P.__file__).absolute() == root / own["path"],
         "fixed independent preflight entry")
    P.whole(root / own["path"], own)
    P.need(P.whole(root / ".git/HEAD")[0] == (context["GITHUB_SHA"] + "\n").encode()
         and P.whole(retained / ".git/HEAD")[0] == (value["retained_commit"] + "\n").encode(),
         "actual current and immutable retained detached checkout heads")
    return value, fact, context



def syntax_read_complete_bound(P, repository, retained_root, input_path, input_sha256, scope, parent_environment):
    root, retained, input_path, scope = Path(repository), Path(retained_root), Path(input_path), Path(scope)
    value, input_fact, context = syntax_contract_bound(P, root, retained, input_path, input_sha256, scope, parent_environment)
    raw, unused = P.whole(scope / P.REPORT)
    report = P.decode(raw)
    fields = dict(**P.observe_files(root, value, False), **P.observe_retained(retained, value, False))
    expected = dict(schema=P.SCHEMA, status=P.STATUS, complete_workflow_input=input_fact,
                    actual_context=context, **fields,
                    compile_mode="exec", compile_dont_inherit=True, compile_optimize=0,
                    project_module_imports=0, project_code_executed=False, pycache_written=False,
                    actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                    numeric_qualification=False, full_PyTorch_qualification=False)
    P.need(P.same(report, expected), "complete stopped compile report and every original runtime file re-read")
    return dict(report=dict(path=str(scope / P.REPORT), **P.identity(raw)), value=report,
                complete_runtime_roster_rechecked=True, recompiled_on_read=False,
                actual_HIA=False, actual_Torch=False, numeric_qualification=False)



def read_python_child(A, custody, F, root, retained, scope, W, input_sha256, parent_environment):
    pin = W["programs"]["syntax_preflight"]
    P = F.module(custody.read(root / pin["path"], pin), root / pin["path"],
               "union_complete_python_preflight")
    complete = syntax_read_complete_bound(P, root, retained, root / F.PREFIX / "workflow-input.json",
                                          input_sha256, scope, parent_environment)
    report = complete["value"]
    F.require(report["schema"] == "heptatorch.current-operator-inputs-union.python-preflight.v1"
            and report["status"] == "PASS_COMPLETE_FIXED_RUNTIME_PYTHON_COMPILE_ONLY"
            and report["actual_CPython_compilation"] is True
            and report["project_module_imports"] == 0
            and report["project_code_executed"] is False and report["pycache_written"] is False,
            "actual complete compilation before project imports")
    raw = custody.read(scope / "python-compile-report.json", complete["report"], 64 << 20)
    F.require(A.same(A.decode(raw), report)
            and custody.read(scope / "python-compile.exit") == b"0\n",
            "whole stopped Python compile report and successful original exit")
    stdout = A.decode(custody.read(scope / "python-compile.stdout", limit=64 << 20))
    F.require(A.same(stdout, dict(status=report["status"], report=complete["report"],
                actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                numeric_qualification=False))
            and custody.read(scope / "python-compile.stderr", limit=64 << 20) == b"",
            "complete preflight stdout and empty original stderr")
    return complete



def read_original_parent(A, custody, root, I, J, W, modules, scope, environment, child):
    scope = Path(scope).absolute()
    A.no_links(scope)
    A.need(scope.resolve(strict=True) == scope and not scope.is_relative_to(root),
           "complete literal external original source-and-cold scope")
    Q, F, S, R = (modules[key] for key in ("cold", "parent", "outer", "phase_reader"))
    raw = custody.read(scope / "workflow-report.json", limit=LIMIT)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.current-operator-inputs-union.actual-source-and-cold.v1"
           and report["status"] == "PASS_ACTUAL_OPERATOR_INPUTS_UNION_SOURCE_AND_TWO_COLD_ONLY"
           and report["complete_same_job_SOURCE"] is True
           and report["complete_same_job_two_cold"] is True
           and report["actual_CPython_SOURCE"] is True
           and report["actual_HIA_compilation"] is True
           and report["known_GC_release_blocker_pending"] is True
           and report["application_numeric_qualification_pending"] is True
           and report["all14_original_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True
           and "primary" not in report and "retention_error" not in report
           and all(report[name] is False for name in ("actual_HIA_execution", "actual_Torch",
                   "native_numeric_qualification", "full_PyTorch_qualification")),
           "successful complete original SOURCE and compilation without application qualification")
    A.need(type(environment) is dict and all(type(k) is str and type(v) is str for k, v in environment.items())
           and {name: environment[name] for name in BASE3} == BASE3
           and set(environment) == set(BASE3) | set(F.PUBLIC_FIELDS)
           and A.same(report["actual_context"], {name: environment[name] for name in F.PUBLIC_FIELDS}),
           "entire original explicit public context; no environment exclusions")
    if child:
        A.need(dict(os.environ) == BASE3,
               "unchanged native child BASE3; recorded parent context is not its actual environment")
        cold = read_cold_bound(A, custody, root, J, I, scope / "cold", R, S, Q, environment)
    else:
        A.need(A.same(S.source_parent_environment(), environment),
               "actual parent still has exactly the original public environment")
        cold = Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)
    cold = A.decode(A.encode(cold))
    cold_raw = custody.read(scope / "complete-cold-readback.json", report["complete_cold_readback"], LIMIT)
    A.need(cold_raw == A.encode(cold), "all original stopped cold readback fields and bytes repeated")
    source_admission = A.decode(custody.read(scope / "cold/source-admission.json",
                                             cold["complete_source_admission"], LIMIT))
    source = source_admission["complete_stopped_source"]
    source_raw = custody.read(scope / "complete-source-readback.json",
                               report["complete_source_readback"], LIMIT)
    A.need(source_raw == A.encode(source), "all506 whole original source readback fields repeated")
    context = report["actual_context"]
    retained = Path(context["GITHUB_WORKSPACE"]) / W["execution"]["retained_checkout"]
    executable = Path(sys.executable).resolve(strict=True)
    expected = expected_phase_intents(root, scope, W, executable, retained)
    A.need(A.same(report["phase_intents"], expected)
           and set(report["phases"]) == set(expected),
           "exact original recovery/run/read/cold argv and all four original2040 budgets")
    phases = {}
    for name in ("recovery", "apply", "read", "cold"):
        intent, old = expected[name], report["phases"][name]
        stopped = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"],
                            intent["seconds"], old["value"], {0})
        A.need(A.same(stopped, old), "all complete original stopped receipts and streams: " + name)
        phases[name] = stopped
    if child:
        syntax = read_python_child(A, custody, F, root, retained, scope, W,
                                   FIXED["workflow_input"]["sha256"], environment)
    else:
        syntax = F.read_python(A, custody, root, retained, scope, W, FIXED["workflow_input"]["sha256"])
    recovery = F.recovered_source(A, custody, R, scope)
    apply_stages = F.read_stage(A, custody, root, scope, W, "run", phases["apply"])
    read_stages = F.read_stage(A, custody, root, scope, W, "read", phases["read"])
    A.need(A.same(syntax, report["complete_prior_python_preflight"])
           and A.same(recovery, report["complete_original_recovery"])
           and A.same(apply_stages, report["complete_apply_stages"])
           and A.same(read_stages, report["complete_read_stages"]),
           "entire actual preflight, recovery86, permanent deadlines and three SOURCE stages each")
    stopped_raw = custody.read(scope / "complete-stopped-operator-inputs-two-cold.json",
                                report["complete_stopped_SOURCE_and_cold"], LIMIT)
    stopped_value = dict(
        schema="heptatorch.current-operator-inputs-union.stopped-source-and-cold.v1",
        complete_source_readback=report["complete_source_readback"],
        complete_source_readback_identity=A.identity(source_raw),
        complete_cold_readback=report["complete_cold_readback"],
        complete_cold_readback_identity=A.identity(cold_raw),
        complete_phases=phases, exact_context_record=report["context_record"],
        complete_prior_compile_report=syntax["report"],
        complete_apply_stages=apply_stages, complete_read_stages=read_stages,
        all108_tool_processes_stopped=True, all114_product_instances_read=True,
        physical_relocations_each=22398, all46_original_objects_exact_each=True,
        all14_original_limits_unchanged=True, source_controls_recomputed_only_in_run_and_read=True,
        actual_CPython_SOURCE=True, actual_HIA_compilation=True,
        actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, known_GC_release_blocker_pending=True)
    A.need(stopped_raw == A.encode(stopped_value),
           "complete original final stop record exactly rederived, without restarting any phase")
    context_raw = custody.read(scope / "current-job.json", report["context_record"], 1 << 20)
    A.need(A.same(A.decode(context_raw), context), "whole original public context file")
    for name, fact in report["complete_input_custody"].items():
        A.need(name == fact["path"] and fact["identity"]["bytes"] <= LIMIT,
               "literal complete original parent custody path and unchanged full-file limit")
        custody.read(Path(name), fact["identity"], LIMIT)
        A.need(A.same(custody.files[name], fact), "every original parent input and its nine physical fields")
    custody.stable()
    return dict(parent_report=dict(path=str(scope / "workflow-report.json"), **A.identity(raw)),
                source_readback=report["complete_source_readback"],
                cold_readback=report["complete_cold_readback"],
                stopped_source_and_cold=report["complete_stopped_SOURCE_and_cold"],
                context=report["context_record"], source=source, cold=cold)


def make_index(A, K, input_pin, root, scope, environment, result):
    return dict(schema=SCHEMA, status=STATUS,
        admission_program=K["programs"]["admission"], admission_input=input_pin,
        repository=str(root), source_scope=str(scope), actual_parent_environment=environment,
        original_workflow_input=FIXED["workflow_input"],
        original_parent_report=result["parent_report"],
        complete_source_readback=result["source_readback"],
        complete_cold_readback=result["cold_readback"],
        complete_stopped_source_and_cold=result["stopped_source_and_cold"],
        exact_parent_context=result["context"],
        original_source_report=result["source"]["original_report"]["fact"],
        observed_images=result["cold"]["observed_images"],
        final_runtime=result["cold"]["runtime"], runtime_counts=result["cold"]["runtime_counts"],
        complete_final_source71=result["source"]["complete_final_source71"],
        complete_final_client14=result["source"]["complete_final_client14"],
        complete_metadata_build_client14=result["source"]["complete_build_client14"],
        external_source_call_sites=22398, source_outputs=506, module_count=53,
        all108_original_tool_processes_stopped=True, all114_complete_products_read=True,
        all46_original_object_sources_exact=True, all14_limits_unchanged=True,
        original_internal600_and_outer2040_limits_unchanged=True,
        original330_builder_and120_tool_limits_unchanged=True,
        actual_SOURCE_and_cold_verified_by_parent=True,
        native_child_keeps_BASE3=True,
        child_rechecks_complete_original_stops_and_files=True,
        parent_must_repeat_read_after_each_native_child=True,
        actual_native_application_executed_here=False, actual_Torch_executed_here=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        known_GC_release_blocker_pending=True)


def read_admission(repository, input_path, input_sha256, scope, output):
    A, custody, root, K, I, J, W, modules, input_pin = boot(repository, input_path, input_sha256)
    scope, output = Path(scope).absolute(), Path(output).absolute()
    A.no_links(output)
    A.need(output.resolve(strict=True) == output and not output.is_relative_to(scope)
           and not scope.is_relative_to(output) and not output.is_relative_to(root),
           "separate admission output cannot mutate original exact cold scope")
    raw = custody.read(output / "REPORT.json", limit=LIMIT)
    saved = A.decode(raw)
    environment = modules["outer"].source_parent_environment()
    result = read_original_parent(A, custody, root, I, J, W, modules, scope, environment, False)
    value = make_index(A, K, input_pin, root, scope, environment, result)
    A.need(raw == A.encode(value) and A.inventory(output) == ["REPORT.json"],
           "entire one-file admission exactly equals full current parent readback")
    custody.stable()
    return dict(report=dict(path=str(output / "REPORT.json"), **A.identity(raw)), value=value,
                actual_native_application_executed_here=False, native_numeric_qualification=False)


def run_admission(repository, input_path, input_sha256, scope, output):
    A, custody, root, K, I, J, W, modules, input_pin = boot(repository, input_path, input_sha256)
    scope, output = Path(scope).absolute(), Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(scope) and not scope.is_relative_to(output)
           and not output.is_relative_to(root) and not root.is_relative_to(output),
           "fresh isolated admission output outside both original source scope and repository")
    environment = modules["outer"].source_parent_environment()
    result = read_original_parent(A, custody, root, I, J, W, modules, scope, environment, False)
    value = make_index(A, K, input_pin, root, scope, environment, result)
    custody.stable()
    output.mkdir(mode=0o700)
    A.put_complete_report(output / "REPORT.json", A.encode(value))
    return read_admission(repository, input_path, input_sha256, scope, output)


def _consume(A0, caller_custody, repository, input_pin, admission, binary, expected_binary_pin, *, parent_context):
    A0.need(type(admission) is dict and set(admission) == {"path", "pin"}
            and type(admission["pin"]) is dict
            and set(admission["pin"]) == {"blob_sha", "bytes", "sha256"}
            and type(admission["pin"]["bytes"]) is int and admission["pin"]["bytes"] > 0,
            "explicit complete shared producer admission")
    root = Path(repository).absolute()
    input_raw = caller_custody.read(root / input_pin["path"], input_pin, 1 << 20)
    A, custody, root, K, I, J, W, modules, actual_input = boot(
        root, root / input_pin["path"], input_pin["sha256"])
    A.need(A.same(A.identity(input_raw), {key: input_pin[key] for key in ("blob_sha", "bytes", "sha256")}),
           "whole caller-bound shared input")
    path = Path(admission["path"]).absolute()
    A.no_links(path)
    raw = custody.read(path, admission["pin"], LIMIT)
    saved = A.decode(raw)
    scope = Path(saved["source_scope"]).absolute()
    A.need(path.resolve(strict=True) == path and path.name == "REPORT.json"
           and not path.is_relative_to(root) and not path.is_relative_to(scope)
           and not scope.is_relative_to(path.parent) and A.inventory(path.parent) == ["REPORT.json"],
           "whole independent literal admission file")
    result = read_original_parent(A, custody, root, I, J, W, modules, scope,
                                  saved["actual_parent_environment"], not parent_context)
    exact = make_index(A, K, actual_input, root, scope, saved["actual_parent_environment"], result)
    A.need(raw == A.encode(exact), "all parent admission fields independently replayed in BASE3 child")
    binary = Path(binary).absolute()
    A.no_links(binary)
    expected = {key: expected_binary_pin[key] for key in ("blob_sha", "bytes", "sha256")}
    A.need(set(expected_binary_pin) == set(expected) and type(expected["bytes"]) is int,
           "exact complete caller binary identity")
    matches = [label for label, pin in exact["observed_images"].items()
               if pin["path"] == str(binary) and A.same({key: pin[key] for key in expected}, expected)]
    A.need(len(matches) == 1 and matches[0] in STAGES,
           "selected actual executable is precisely one of the two same-job complete cold products")
    custody.read(binary, expected, LIMIT)
    source_report = result["source"]["original_report"]["value"]
    evidence = source_report["complete_evidence_reports"]
    selected = {}
    for role in ("final-hia-source.json", "final-client-source.json", "inputs-complete-source.json",
                 "whole-composition.json"):
        selected[role] = A.decode(custody.read(scope / "repair" / role, evidence[role]["pin"], LIMIT))
    custody.stable()
    for name, fact in custody.files.items():
        caller_custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A0.need(A0.same(caller_custody.files[name], fact), "all selected original nine-field custody repeated")
    caller_custody.stable()
    return dict(report=dict(path=str(path), **A.identity(raw)), value=exact,
                original_source_report=source_report, selected_evidence=selected,
                source_root=str(scope / "repair/candidate"), client_root=str(scope / "repair/client14"),
                final_client14=I["final_client14"], selected_image=matches[0],
                producer_input=I, selected_input_custody=dict(custody.files),
                actual_native_application_executed_here=False, native_numeric_qualification=False)


def consume(A, custody, repository, input_pin, admission, binary, expected_binary_pin):
    """Actual native child; requires exactly original BASE3."""
    return _consume(A, custody, repository, input_pin, admission, binary, expected_binary_pin,
                    parent_context=False)


def consume_parent(A, custody, repository, input_pin, admission, binary, expected_binary_pin):
    """Explicit original public-context parent; all original Q/F gates execute."""
    return _consume(A, custody, repository, input_pin, admission, binary, expected_binary_pin,
                    parent_context=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "scope", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    function = run_admission if args.mode == "run" else read_admission
    result = function(args.repository, args.input, args.input_sha256, args.scope, args.output)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
