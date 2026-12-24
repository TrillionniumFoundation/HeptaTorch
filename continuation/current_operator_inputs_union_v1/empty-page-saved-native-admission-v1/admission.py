#!/usr/bin/env python3
"""Exact original506/newGC86/two-cold producer admission; no native application is executed here."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/"
FIXED = {"core":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/apply_composition.py","blob_sha":"a1a464aaa2e2fa5659f19322154ff4c657f185fd","bytes":54180,"sha256":"07841833b073147e000528c4d04b6f269e82c523a17c0e901c4dccae516cb552"},"core_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/input.json","blob_sha":"f3cf0ab802a5118393ce709b29a5aca54dc428b8","bytes":93170,"sha256":"bdcd53cba4fe0b385c93253ae487888f384ca72019704d6d027e0f7f61bd34e0"},"workflow_input":{"blob_sha":"d2143a08f69679decc3eb1365a11e8cd1e83a6a3","bytes":170467,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/workflow-input.json","sha256":"ec61d65ad0c7e7cc3823d043bc8e5363e17318591726f30c53531a45573707e4"},"cold_input":{"blob_sha":"6de4b6ba095809796a6ead8fbe8f3e36548e73a3","bytes":99319,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/cold-input.json","sha256":"2df53ab9756b11c1e8e848b2245f6c9eaa240739dedf3a6c460e9f5dac81934e"},"cold":{"blob_sha":"cabd336c021161b47fdf0605aa8f49abab022698","bytes":47952,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/qualify_two_cold.py","sha256":"a77e7b54fb16e546f8c5f65968df7f29b2ba286addc8c58a740284d43ca1a32f"},"parent":{"blob_sha":"ded88e5e298c7fe4eae292cf5fce08874e8d787f","bytes":76284,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/run_two_cold.py","sha256":"73ea358c2b4098647ccdb70e76cfc08bce5eda8cef776f0263df0998f17c8a8f"},"source_reader":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/run_source.py","blob_sha":"574e03ec0acaff30710edb9d85c84b9a7a623ac1","bytes":55254,"sha256":"c3a7ef396093ab28acee5b2e75c06e5b21e4759f3b4888c9d4290fb33230e592"},"source_driver":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/phase_source.py","blob_sha":"267fa0d7f137dce51788d1b605e853ef7afe9abb","bytes":16226,"sha256":"2e4c8f144cd83efce83a1313aaf45eccfbe5bfe7dbb9cba281eb6e6ceefb04d5"},"source_workflow_input":{"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/workflow-input.json","blob_sha":"b5b8b2b1157c6b696a12dae5cb0b5343e6098f05","bytes":126501,"sha256":"32f81b1dd9a016456b974b09abcfc5430a8a8b5f14267d95d598a1e98cc2f9d8"},"outer":{"blob_sha":"da3b245821c69fa73801fcfda751a55c6dadba61","bytes":12910,"path":"continuation/f64_normalization_saved24_output_alias_v1/source-workflow-v1/helpers/outer_supervision.py","sha256":"2c64fc7ee2f18efd2f06c9957937243cdcba71829aa7c4a375b14236b8829e39"},"phase_reader":{"blob_sha":"24adb1695d6ca572f656b653a8ade5be802614e8","bytes":30234,"path":"continuation/bool_clone_raw_preservation_v1/native-workflow-v1/retained-i64-expanded-native-v1/read_outputs.py","sha256":"cf087afb4ef2bb1de7a459f07266bed98fc8225ecc7ddf1d73289ca48cd97685"},"production":{"blob_sha":"86436db258a3a0a7a86503168a3e22ece181ea72","bytes":49094,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/apply_repair.py","sha256":"deef727011aa15ee0d4d9e2fe46c0960c7069a944975f834aaf6590660f13534"},"production_input":{"blob_sha":"fcdbf6d5bd4dad3694564ea100aa87b8bf425ea2","bytes":143555,"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/input.json","sha256":"3351e1e04f87a2b86e024e97808574de9dc5181e9e00d5b89a029363f7134333"}}
SCHEMA = "heptatorch.operator-inputs-empty-page.native-producer-admission.v1"
STATUS = "PASS_COMPLETE_EXPERIMENTAL_UNIFIED53_EMPTY_PAGE_PRODUCER_ADMISSION_ONLY"
CORE_INPUT = FIXED["core_input"]
CORE_APPLY = FIXED["core"]
SOURCE_READER = FIXED["source_reader"]
SOURCE_DRIVER = FIXED["source_driver"]
SOURCE_WORKFLOW_INPUT = FIXED["source_workflow_input"]
ORIGINAL_CONTRACT = {"blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
STAGES = ("cold-a", "cold-b")
CURRENT_UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13",
                 "scan3920v1_14", "scan3920v1_22", "scan3920v1_28",
                 "public_backward_inputs_v1", "owners")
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
           and K["schema"] == "heptatorch.operator-inputs-empty-page.native-admission-input.v1"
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
           "entire fixed GC351 closure plus only current admission and original W")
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
           and A.same(J["programs"]["apply"], CORE_APPLY)
           and A.same(W["production_input"], FIXED["production_input"])
           and A.same(W["programs"]["production"], FIXED["production"])
           and A.same(J["production_input"], FIXED["production_input"])
           and A.same(J["programs"]["production"], FIXED["production"]),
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


def production_parent_context_bound(repository, parent_scope, I, W, custody, parent_environment):
    fields_expected = W["public_context_fields"]
    need(fields_expected == ["GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF",
         "GITHUB_WORKFLOW", "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID",
         "GITHUB_RUN_ATTEMPT", "GITHUB_WORKSPACE", "RUNNER_TEMP"],
         "all and only the original ten public fields")
    observed = {}
    for name in fields_expected:
        value = parent_environment.get(name)
        need(type(value) is str and value and "\0" not in value,
             "complete actual current public job context")
        observed[name] = value
    path = parent_scope / "current-job.json"
    raw = custody.read(path, limit=4 << 20)
    parent = decode(raw)
    need(same(parent, observed) and set(parent) == set(fields_expected)
         and parent["GITHUB_ACTIONS"] == "true"
         and parent["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and parent["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "original producer record and independently observed current context agree in the same real job")
    CW = decode(fixed(repository, I, custody, "parent_cold_workflow_input"))
    contracts = [{key: source["execution"][key] for key in
                  ("architecture", "job", "current_checkout", "retained_checkout", "scope_basename")}
                 for source in (W, CW)]
    need(same(contracts, I["parent_context_contracts"]),
         "exact two existing parent-layout contracts; no implicit job aliases")
    matching = [item for item in contracts if item["job"] == parent["GITHUB_JOB"]]
    need(len(matching) == 1, "one explicitly fixed original parent job")
    selected = matching[0]
    workspace, temporary = Path(parent["GITHUB_WORKSPACE"]), Path(parent["RUNNER_TEMP"])
    retained = workspace / selected["retained_checkout"]
    for item in (repository, parent_scope, workspace, temporary, retained):
        no_links(item)
        need(item.is_absolute() and item.resolve(strict=True) == item and item.is_dir(),
             "canonical actual current, retained and evidence roots")
    need(repository == workspace / selected["current_checkout"]
         and parent_scope.parent == temporary
         and parent_scope.name == selected["scope_basename"] + "-"
             + parent["GITHUB_RUN_ID"] + "-" + parent["GITHUB_RUN_ATTEMPT"]
         and not parent_scope.is_relative_to(workspace)
         and os.uname().sysname == "Linux" and os.uname().machine == selected["architecture"],
         "existing exact parent checkout, scope basename and real architecture")
    need(custody.read(repository / ".git/HEAD") == (parent["GITHUB_SHA"] + "\n").encode()
         and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
         "current and retained original detached checkout identities")
    return dict(parent_context_record=dict(path=str(path), **identity(raw)),
                original_parent_context=parent,
                independently_observed_current_public_context=observed,
                exact_existing_layout=selected,
                process_identity_inferred_from_public_context=False), retained


def production_modules_bound(A, custody, root, J, cold_module, parent_environment):
    """Child-only exact P context binding; no environment or source file is modified."""
    P, pcustody, PI, input_pin = cold_module.production_modules(A, custody, root, J)
    bound = types.FunctionType(production_parent_context_bound.__code__, P.__dict__,
                               "production_parent_context_bound")
    P.parent_public_context = lambda repository, parent_scope, I, W, selected_custody: bound(
        repository, parent_scope, I, W, selected_custody, parent_environment)
    return P, pcustody, PI, input_pin


def source_state_bound(A, custody, repository, I, repair, J, parent_environment):
    root = Path(repository)
    parent_scope, output = production_locations(A, root, repair)
    P, pcustody, PI, input_pin = production_modules(A, custody, root, J)
    complete = P.read_source_report(root, PI, input_pin, parent_scope, output, pcustody)
    complete = P.decode(P.encode(complete))
    value, source_pin = complete["value"], complete["report"]
    A.need(complete["status"] == P.READ_STATUS
           and value["schema"] == P.SOURCE_SCHEMA and value["status"] == P.SOURCE_STATUS
           and P.same(value["authority"], P.AUTHORITY)
           and complete["all86_output_files_whole_read"] is True
           and complete["original506_parent_outputs_whole_read"] is True
           and value["source_build_capacity_checks_complete"] is True
           and value["original506_parent_producer_and_frozen_suites_unchanged"] is True
           and value["protocol_inputs_or_stale_handle_tests_added"] is False
           and value["all_selected_bytes_and_nine_fields_unchanged"] is True,
           "whole new86 SOURCE plus independent original506 admission; no transferred native qualification")
    for path, fact in pcustody.files.items():
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[path], fact), "entire new producer readback bytes and nine fields")
    raw = custody.read(output / "REPORT.json", source_pin, 64 << 20)
    A.need(raw == P.encode(value), "whole canonical new SOURCE report")
    modules = {}
    for key in ("phase_reader", "outer"):
        pin = J["programs"][key]
        modules[key] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                    root / pin["path"], "combined_source_stopped_" + key)
    R, S = modules["phase_reader"], modules["outer"]
    phases = {}
    expected_stdout = dict(schema=complete["schema"], status=complete["status"],
        report=source_pin, source_files=71, client_files=14,
        summary=value["summary"], authority=P.AUTHORITY)
    for mode in ("run", "read"):
        argv = production_argv(root, parent_scope, output, mode)
        directory = parent_scope / "cold" / ("production-" + mode)
        saved = A.decode(custody.read(directory / "runner.json", limit=4 << 20))
        phases[mode] = R.stopped(A, custody, S, directory, argv, 600, saved, {0}, True)
        A.need(A.same(A.decode(custody.read(directory / "runner.stdout", limit=64 << 20)),
                      expected_stdout), "complete new SOURCE run/read stdout binds its exact full report")
    A.need(custody.read(parent_scope / "cold/production-run/runner.stdout", limit=64 << 20)
           == custody.read(parent_scope / "cold/production-read/runner.stdout", limit=64 << 20),
           "fresh SOURCE run and independent read stdout exactly equal")
    C = A.decode(custody.read(root / ORIGINAL_CONTRACT["path"], ORIGINAL_CONTRACT, 1 << 20))
    candidate, client = output / "candidate", output / "client14"
    proof = value["complete_structural_comparison"]
    parent_admission = value["scope"]["original506_source_admission"]
    context = parent_admission["actual_parent_context"]
    observed = dict(parent_environment)
    A.need(context["original_parent_context"]["GITHUB_JOB"] == "operator-inputs-union-cold"
           and context["exact_existing_layout"]["architecture"] == "x86_64"
           and A.same(context["independently_observed_current_public_context"],
                      {key: observed[key] for key in context["original_parent_context"]})
           and set(observed) == {"PATH", "LANG", "LC_ALL"} | set(context["original_parent_context"])
           and os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "whole recorded actual x86 parent context and unchanged original layout; child BASE3 remains separate")
    A.need(value["parent_scope"] == str(parent_scope)
           and value["parent_source"] == str(parent_scope / "repair/candidate")
           and value["candidate_source"] == str(candidate)
           and value["candidate_client14"] == str(client)
           and A.same(value["summary"]["source_sha256"], J["candidate_runtime"]["sha256"])
           and A.same({key: value["summary"][key] for key in J["runtime_counts"]}, J["runtime_counts"])
           and A.same(value["all14_limits"], C["limits"]) and len(C["limits"]) == 14
           and A.same(value["complete_unchanged_client14"], PI["candidate_client14"])
           and A.same(PI["candidate_client14"], I["final_client14"])
           and proof["changed_functions"] == ["ua2019_entry"]
           and proof["unchanged_functions"] == 4229 and proof["unchanged_unit_count"] == 52
           and proof["source_external_calls_before"] == 22398
           and proof["source_external_calls_after"] == 22463
           and proof["source_external_calls_delta"] == 65
           and A.same(proof["complete_original45_object_expectations"],
                      PI["future_unchanged_original_objects"])
           and all(A.same(pin, C["products"][name])
                   for name, pin in PI["future_unchanged_original_objects"].items()),
           "exact775 source, complete4230/53 proof, unchanged final14,45 originals and14 limits")
    actual = A.whole_tree(custody, candidate, value["after_source71"])
    A.whole_tree(custody, client, PI["candidate_client14"])
    manifest = A.decode(actual[A.MANIFEST])
    A.need(len(actual) == 71 and A.same(A.identity(actual[A.RUNTIME]), J["candidate_runtime"])
           and len(manifest["units"]) == 53
           and [row["name"] for row in manifest["units"]][-2:] == [I["new_unit"], "owners"],
           "complete final71 physical source and original53-unit order")
    changed = [row["name"] for row in manifest["units"]
               if row["name"] + ".o" not in PI["future_unchanged_original_objects"]]
    A.need(changed == list(CURRENT_UNITS) and len(changed) == 8,
           "exact eight changed/new sources leave45 original objects")
    source_files = {name: dict(path=str(output / name),
        **A.identity(custody.read(output / name, limit=64 << 20))) for name in A.inventory(output)}
    A.need(len(source_files) == 86, "complete new86 output closure remains isolated from old506")
    source_report = dict(
        after_source71=value["after_source71"], external_call_sites=22463,
        summary=value["summary"], runtime_counts=J["runtime_counts"],
        changed_owner_units=list(CURRENT_UNITS), unchanged_object_source_units=45,
        production_program=PRODUCTION_APPLY, production_input=PRODUCTION_INPUT,
        complete_production_report=source_pin,
        complete_production_readback_identity=P.identity(P.encode(complete)),
        complete86_source_output_pins=source_files,
        complete_new_source_phases=phases,
        complete_original506_parent_admission_identity=P.identity(P.encode(parent_admission)),
        original_parent_report=parent_admission["original_report"],
        original_parent_reader_identity=parent_admission["complete_reader_return_identity"],
        complete_original_source_phases=parent_admission["complete_stopped_parent_phases"],
        actual_context=context, original_contract=ORIGINAL_CONTRACT,
        original_parent_scope=str(parent_scope), new_source_output=str(output),
        public_client14=str(client), complete_final_public_client14=PI["candidate_client14"],
        same_job_fresh_run_and_read=True, complete506_source_outputs_verified=True,
        complete86_experimental_source_outputs_verified=True,
        all_old52_and53_cold_readers_unmodified=True,
        original64MiB_reports_and4MiB_receipts_unchanged=True,
        new_source600_each_within_original2040_cold_envelope=True,
        experimental_GC_candidate=True,
        experimental_behavior_changes=PI["experimental_behavior_changes"],
        known_GC_release_blocker_pending=True, compatibility_qualification=False,
        native_numeric_qualification=False, numeric_qualification=False,
        new_protocol_or_memory_tests_added=False)
    custody.stable()
    return C, candidate, client, source_report, source_pin



def read_cold_bound(A, custody, root, J, I, output, stopped_module, outer, cold_module, parent_environment):
    """The complete fixed GC cold reader, with only two explicit parent-context reads bound for BASE3."""
    A.need(dict(os.environ) == BASE3,
           "actual native child environment remains the exact original BASE3")
    source_globals = dict(cold_module.source_state.__globals__)
    source_globals["production_modules"] = lambda a, c, r, j: production_modules_bound(
        a, c, r, j, cold_module, parent_environment)
    bound_source = types.FunctionType(source_state_bound.__code__, source_globals,
                                      "complete_gc_source_state_bound")
    reader_globals = dict(cold_module.read_complete.__globals__)
    reader_globals["source_state"] = lambda a, c, r, i, repair, j: bound_source(
        a, c, r, i, repair, j, parent_environment)
    reader = types.FunctionType(cold_module.read_complete.__code__, reader_globals,
                                 "complete_gc_cold_readback_bound")
    return reader(A, custody, root, J, I, output, stopped_module, outer)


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
    P.need(value["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.cold-workflow-input.v1"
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
    F.require(report["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.python-preflight.v1"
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



def read_production_retention(A, custody, scope, W, production_pin, production_raw, production):
    """Pure full read of the new producer's retained originals; never call its writer."""
    output = scope.parent / (scope.name + "-empty-page-source")
    path = scope / "experimental-source-REPORT.json"
    copied_raw = custody.read(path, limit=LIMIT)
    copied_pin = dict(path=str(path), **A.identity(copied_raw))
    A.need(copied_raw == production_raw and not (output / "FAILURE.json").exists()
           and not (scope / "experimental-source-FAILURE.json").exists(),
           "whole successful new SOURCE copy is exact and no failure record was hidden")
    value = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.source-retention.v1",
        source_output=str(output), original506_output=str(scope / "repair"),
        exact_new_source_input=W["production_input"],
        originals={"REPORT.json": dict(original=production_pin, retained_copy=copied_pin,
                    complete_bytes_equal=True, original_status=production["status"])},
        actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
        compatibility_qualification=False, originals_present=["REPORT.json"])
    summary_path = scope / "experimental-source-summary.json"
    raw = custody.read(summary_path, limit=LIMIT)
    A.need(raw == A.encode(value), "complete new SOURCE retention summary pure reread")
    return dict(report=dict(path=str(summary_path), **A.identity(raw)), value=value)


def read_original_parent(A, custody, root, I, J, W, modules, scope, environment, child):
    scope = Path(scope).absolute()
    A.no_links(scope)
    A.need(scope.resolve(strict=True) == scope and not scope.is_relative_to(root),
           "complete literal external original source-and-cold scope")
    Q, F, S, R = (modules[key] for key in ("cold", "parent", "outer", "phase_reader"))
    raw = custody.read(scope / "workflow-report.json", limit=LIMIT)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.actual-source-and-cold.v1"
           and report["status"] == "PASS_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_AND_TWO_COLD_ONLY"
           and report["complete_same_job_SOURCE"] is True
           and report["complete_same_job_experimental_SOURCE"] is True
           and report["experimental_GC_candidate"] is True
           and report["compatibility_qualification"] is False
           and report["new_protocol_or_memory_tests_added"] is False
           and report["complete_same_job_two_cold"] is True
           and report["actual_CPython_SOURCE"] is True
           and report["actual_HIA_compilation"] is True
           and report["known_GC_release_blocker_pending"] is True
           and report["application_numeric_qualification_pending"] is True
           and report["all14_original_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True
           and "primary" not in report and "retention_error" not in report
           and "experimental_source_retention_error" not in report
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
    source = F.read_source(A, custody, R, root, scope, W, I)
    production_pin = source_admission["complete_production_report"]
    production_raw = custody.read(Path(production_pin["path"]), production_pin, LIMIT)
    production = A.decode(production_raw)
    production_input = A.decode(custody.read(root / FIXED["production_input"]["path"],
                                             FIXED["production_input"], 1 << 20))
    parent_evidence = production["scope"]["original506_source_admission"]
    production_output = scope.parent / (scope.name + "-empty-page-source")
    A.need(production_raw == A.encode(production)
           and production_pin["path"] == str(production_output / "REPORT.json")
           and production["parent_source"] == str(scope / "repair/candidate")
           and production["parent_client14"] == str(scope / "repair/client14")
           and production["candidate_source"] == str(production_output / "candidate")
           and production["candidate_client14"] == str(production_output / "client14")
           and A.same(production["input"], dict(path=str(root / FIXED["production_input"]["path"]),
                       **{key: FIXED["production_input"][key] for key in ("blob_sha", "bytes", "sha256")}))
           and A.same(production["parent_source71"], source["complete_final_source71"])
           and A.same(production["complete_unchanged_client14"], source["complete_final_client14"])
           and A.same(production["after_source71"], source_admission["after_source71"])
           and A.same(parent_evidence["original_report"], source["original_report"]["fact"])
           and A.same(parent_evidence["complete_reader_return_identity"], A.identity(A.encode(source)))
           and A.same(parent_evidence["exact506_output_files"], source["exact506_output_files"])
           and A.same(source_admission["original_parent_reader_identity"], A.identity(A.encode(source)))
           and A.same(source_admission["complete_original506_parent_admission_identity"],
                      A.identity(A.encode(parent_evidence)))
           and len(source["exact506_output_files"]) == 506
           and len(source_admission["complete86_source_output_pins"]) == 86
           and production_input["after_counts"] == dict(functions=4230, blocks=43453, instructions=199759)
           and A.same(production_input["after_runtime"], J["candidate_runtime"]),
           "old506 acb9 and new86 GC SOURCE remain complete separate physical and authority domains")
    production_retention = read_production_retention(
        A, custody, scope, W, production_pin, production_raw, production)
    A.need(A.same(production_retention, report["complete_experimental_source_originals"]),
           "whole new SOURCE originals and complete retained-copy summary unchanged")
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
        schema="heptatorch.operator-inputs-empty-page-reclaim.stopped-source-and-cold.v1",
        complete_source_readback=report["complete_source_readback"],
        complete_source_readback_identity=A.identity(source_raw),
        complete_cold_readback=report["complete_cold_readback"],
        complete_cold_readback_identity=A.identity(cold_raw),
        complete_phases=phases, exact_context_record=report["context_record"],
        complete_prior_compile_report=syntax["report"],
        complete_apply_stages=apply_stages, complete_read_stages=read_stages,
        all108_tool_processes_stopped=True, all114_product_instances_read=True,
        physical_relocations_each=22463, all45_original_objects_exact_each=True,
        all14_original_limits_unchanged=True, source_controls_recomputed_only_in_run_and_read=True,
        actual_CPython_SOURCE=True, actual_HIA_compilation=True,
        actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, known_GC_release_blocker_pending=True,
        experimental_GC_candidate=True, compatibility_qualification=False,
        complete86_source_outputs_whole_read=True, complete506_parent_outputs_whole_read=True,
        experimental_behavior_changes=W["experimental_behavior_changes"],
        new_protocol_or_memory_tests_added=False)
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
                context=report["context_record"], source=source, cold=cold,
                production=production, production_report=production_pin,
                production_input=production_input, production_admission=source_admission,
                production_retention=production_retention)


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
        complete_original_source71=result["source"]["complete_final_source71"],
        complete_final_source71=result["production"]["after_source71"],
        original_runtime=result["production_input"]["before_runtime"],
        original_runtime_counts=result["production_input"]["before_counts"],
        experimental_SOURCE_program=FIXED["production"],
        experimental_SOURCE_input=FIXED["production_input"],
        complete_experimental_source_report=result["production_report"],
        complete_experimental_source_readback_identity=result["production_admission"]["complete_production_readback_identity"],
        complete_experimental_source_retention=result["production_retention"],
        experimental_source_scope=result["production_admission"]["new_source_output"],
        complete_final_client14=result["source"]["complete_final_client14"],
        complete_metadata_build_client14=result["source"]["complete_build_client14"],
        original_external_source_call_sites=22398, external_source_call_sites=22463,
        source_outputs=506, experimental_source_outputs=86, combined_source_outputs=592, module_count=53,
        all108_original_tool_processes_stopped=True, all114_complete_products_read=True,
        original_source_object_expectations=46, all45_original_object_sources_exact=True,
        all14_limits_unchanged=True,
        original_internal600_and_outer2040_limits_unchanged=True,
        original330_builder_and120_tool_limits_unchanged=True,
        actual_SOURCE_and_cold_verified_by_parent=True,
        native_child_keeps_BASE3=True,
        child_rechecks_complete_original_stops_and_files=True,
        parent_must_repeat_read_after_each_native_child=True,
        actual_native_application_executed_here=False, actual_Torch_executed_here=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        known_GC_release_blocker_pending=True, experimental_GC_candidate=True,
        experimental_behavior_changes=result["production_input"]["experimental_behavior_changes"],
        compatibility_qualification=False, new_protocol_or_memory_tests_added=False)


def read_admission(repository, input_path, input_sha256, scope, output):
    A, custody, root, K, I, J, W, modules, input_pin = boot(repository, input_path, input_sha256)
    scope, output = Path(scope).absolute(), Path(output).absolute()
    A.no_links(output)
    A.need(output.resolve(strict=True) == output and not output.is_relative_to(scope)
           and not scope.is_relative_to(output) and not output.is_relative_to(root)
           and not output.is_relative_to(scope.parent / (scope.name + "-empty-page-source"))
           and not (scope.parent / (scope.name + "-empty-page-source")).is_relative_to(output),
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
           and not output.is_relative_to(root) and not root.is_relative_to(output)
           and not output.is_relative_to(scope.parent / (scope.name + "-empty-page-source"))
           and not (scope.parent / (scope.name + "-empty-page-source")).is_relative_to(output),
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
           and not scope.is_relative_to(path.parent)
           and not path.is_relative_to(scope.parent / (scope.name + "-empty-page-source"))
           and not (scope.parent / (scope.name + "-empty-page-source")).is_relative_to(path.parent)
           and A.inventory(path.parent) == ["REPORT.json"],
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
                original_source_root=str(scope / "repair/candidate"),
                original_client_root=str(scope / "repair/client14"),
                source_root=result["production"]["candidate_source"],
                client_root=result["production"]["candidate_client14"],
                experimental_source_report=result["production"],
                experimental_source_input=result["production_input"],
                experimental_source_pin=result["production_report"],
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
