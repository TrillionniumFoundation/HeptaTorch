"""Append all six complete original Int32 factory stages to the one-image qualification."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADAPTER_SHA = "dac513816db1215c6d9dcefbe2a3036532c02017c34025ebc04134b78cb2b1cd"
PREFLIGHT_SHA = "cb85d0c6ded04084a72c34d7d9c9db95483efe45a5903d8d3fc76bbb9341dd6a"
REQUIRED = {
    "reference-int32-factory", "native-int32-factory", "replay-int32-factory",
    "native-int32-factory-resources", "replay-int32-factory-resources",
    "int32-factory-count-control",
}
NATIVE_COUNTS = dict(cases=1404, successes=1392, argument_refusals=12,
    actual_reference_cases=1354, mathematical_boundary_cases=50,
    frames=8554, owner_observations=9979, rollback_frames=1457)
RESOURCE_COUNTS = dict(actual_allocation_failures=6, successful_prefix_rollbacks=2,
    mutating_prefix_rollbacks=2, same_process_recoveries=2, stale_handle_refusals=2)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 6, "every complete original factory stage required")
    inputs.read(HERE / "execute.py")
    inputs.read(HERE / "adapters.py", dict(sha256=ADAPTER_SHA))
    inputs.read(HERE / "preflight.py", dict(sha256=PREFLIGHT_SHA))
    adapter = load(HERE / "adapters.py", "nested_int32_factory_entire_execution_adapter")
    checker = load(HERE / "preflight.py", "nested_int32_factory_entire_execution_preflight")
    source_preflight = checker.check()
    source_proof = source_preflight["complete_source_proof"]
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    application = Path(application).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    prefix = Path(prefix).resolve(strict=True)
    build_path = application / "native/build.json"
    report = inputs.json(build_path, baseline["build_report"])
    view = {key: report[key] for key in adapter.BUILD_KEYS}
    image = baseline["artifacts"]["heptatorch"]
    need(binary == application / "native/heptatorch"
         and baseline["functions"] == view["functions"] == 2360
         and baseline["units"] == view["units_planned"]
         and all(view[key] == baseline[key] for key in ("native_sha256", "source_sha256"))
         and image["sha256"] == baseline["native_sha256"],
         "all factory producers use the exact complete receiving2360 primary source and ELF")
    def forbidden(*args, **kwargs):
        raise AssertionError("the stage coordinator only reads; native execution belongs to retained subprocesses")
    producer, replay_module, resource_module, derivation = adapter.modules(view, forbidden)
    rows = producer.cases.cases()
    all_rows = rows + producer.cases.boundaries()
    need(len(rows) == 1354 and len(all_rows) == 1404
         and sum(producer.cases.expected(row)["status"] != 0 for row in all_rows) == 12,
         "the entire original bounded factory population")
    completed = set()
    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete factory stage census")
        value = stage(label, *args, **kwargs)
        completed.add(label)
        return value
    ref = references / "int32-factory"
    target = native / "int32-factory"
    raw_replay = output / "int32-factory-readback"
    resource_target = native / "int32-factory-resources"
    resource_replay = output / "int32-factory-resource-readback"
    counter = output / "int32-factory-count-control"
    reference = selected("reference-int32-factory", "tests/rankn_triidx32_v1/reference.py",
        ["--wheel", wheel, "--output", ref], ref / "report.json",
        "PASS_ACTUAL_PINNED_TORCH_INT32_INDICES_REFERENCE",
        dict(cases=1354, planned_cases=1354, counts=dict(success=1346,error=8),
             immutable_installed_members=12567, actual_torch_executed=True,
             torch_executed=True, native_executed=False), private=True)
    observed, reference_binding = producer.reader.read(ref, rows)
    need(len(observed) == 1354 and reference_binding["counts"] == dict(success=1346,error=8)
         and Path(reference["process"]["executable"]).resolve(strict=True) ==
             (prefix / "bin/python3.12").resolve(strict=True)
         and Path(reference["process"]["prefix"]).resolve(strict=True) == prefix,
         "all1354 actual observations came from the same fully supervised private interpreter")
    inputs.read(prefix / "bin/python3.12", reference["process"]["python"])
    inputs.read(ref / "report.json", reference_binding["reference_report"])
    inputs.read(ref / "cases.jsonl.gz", reference["observations"])
    for name, fact in reference["artifacts"].items():
        path = (ref / name).resolve(strict=True)
        need(path.is_relative_to(ref.resolve(strict=True)), "bounded actual reference artifact")
        inputs.read(path, fact)
    for path, fact in reference["sources_before"].items():
        need(reference["sources_after"][path] == fact, "all complete actual reference sources unchanged")
        inputs.read(ROOT / path, fact)
    common = ["--runtime", binary, "--build-report", build_path]
    actual = selected("native-int32-factory", "tests/nested_int32_factory_v1/adapters.py",
        ["--entry", "native", *common, "--reference", ref, "--output", target],
        target / "report.json", "PASS_NATIVE_INT32_INDICES_DECLARED_POPULATION",
        dict(**NATIVE_COUNTS, native_executed=True, actual_torch_comparison=True),
        image_path="build.native_sha256")
    need(actual["build"] == view and actual["reference"] == reference_binding
         and actual["population_sha256"] == producer.cases.digest(all_rows)
         and actual["controls"] == dict(protocol_refusals=6, successful_prefix_rollbacks=1,
                                       mutating_prefix_rollbacks=1)
         and len(actual["sessions"]) == 45,
         "every complete actual original factory input, control and full Owner session")
    replay_fields = {key:NATIVE_COUNTS[key] for key in
        ("cases", "actual_reference_cases", "mathematical_boundary_cases",
         "frames", "owner_observations", "rollback_frames")}
    replayed = selected("replay-int32-factory", "tests/nested_int32_factory_v1/adapters.py",
        ["--entry", "replay", *common, "--reference", ref, "--native", target, "--output", raw_replay],
        raw_replay / "report.json", "PASS_COMPLETE_INT32_INDICES_RAW_REPLAY",
        dict(**replay_fields, actual_native_execution_in_this_reader=False,
             torch_execution_in_this_reader=False,
             **{"build.native_sha256": baseline["native_sha256"]}))
    need(replayed["build"] == view and replayed["population_sha256"] == actual["population_sha256"]
         and replayed["original_report_sha256"] ==
             inputs.records[str((target / "report.json").resolve())]["sha256"]
         and replayed["complete_owner_bytes_read"] > 0,
         "all original raw requests, responses and complete Owner bytes replay this actual image")
    native_resource = selected("native-int32-factory-resources", "tests/nested_int32_factory_v1/adapters.py",
        ["--entry", "resource-native", *common, "--output", resource_target],
        resource_target / "report.json", "PASS_NATIVE_INT32_INDICES_ALLOCATION_RECOVERY",
        dict(cases=2, counts=RESOURCE_COUNTS, frames=16, owner_observations=22, rollback_frames=8,
             actual_child_address_limit_bytes=20971520, native_executed=True, torch_executed=False),
        image_path="build.native_sha256")
    pure_resource = selected("replay-int32-factory-resources", "tests/nested_int32_factory_v1/adapters.py",
        ["--entry", "resource-replay", *common, "--native", resource_target, "--output", resource_replay],
        resource_replay / "report.json", "PASS_COMPLETE_INT32_INDICES_RESOURCE_REPLAY",
        dict(cases=2, counts=RESOURCE_COUNTS, frames=16, owner_observations=22, rollback_frames=8,
             native_executed=False, torch_executed=False,
             **{"build.native_sha256": baseline["native_sha256"]}))
    need(native_resource["build"] == pure_resource["build"] == view
         and native_resource["population_sha256"] == pure_resource["population_sha256"]
         and pure_resource["original_report_sha256"] ==
             inputs.records[str((resource_target / "report.json").resolve())]["sha256"]
         and pure_resource["complete_owner_bytes_read"] > 0
         and [row["directory"] for row in native_resource["sessions"]] == ["a1", "a2"],
         "both complete actual allocation-failure, mutation-rollback and same-process recovery sessions")
    control = selected("int32-factory-count-control", "tests/nested_int32_factory_v1/counts_control.py",
        ["--native", resource_target, *common, "--output", counter], counter / "report.json",
        "PASS_CHANGED_COUNT_REJECTED",
        dict(original_value=6, changed_value=5, original_evidence_unchanged=True,
             native_executed=False, torch_executed=False))
    need(control["exit_code"] != 0 and control["stdout"]["bytes"] == 0
         and control["original_report"] ==
             adapter.identity((resource_target / "report.json").read_bytes())
         and control["verifier"] == adapter.identity((HERE / "resources.py").read_bytes())
         and control["controller"] == adapter.identity((HERE / "counts_control.py").read_bytes()),
         "entire original count control rejected exactly the altered complete evidence summary")
    for channel in ("stdout", "stderr"):
        inputs.read(counter / (channel + ".bin"), control[channel])
    stderr = (counter / "stderr.bin").read_bytes()
    need(b"every reported resource count equals complete replayed outcomes and frozen totals" in stderr,
         "the unchanged actual resource-count predicate caused the refusal")
    inputs.read(counter / "mutated-copy/report.json", control["mutated_report"])
    changed = json.loads((counter / "mutated-copy/report.json").read_bytes())
    restored = json.loads(json.dumps(changed))
    restored["counts"]["actual_allocation_failures"] = 6
    need(restored == native_resource, "only the declared original summary field was changed")

    def inventory(directory, readback, evidence):
        rows = inputs.json(readback / "input-inventory.json")
        fact = inputs.records[str((readback / "input-inventory.json").resolve())]
        need(fact["sha256"] == evidence["input_inventory_sha256"]
             and len(rows) == evidence["complete_files_read"],
             "whole original pure-reader file inventory")
        names = {row["path"] for row in rows}
        actual_names = set()
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "all original evidence paths are ordinary")
            if path.is_file():
                actual_names.add(path.relative_to(directory).as_posix())
        need(len(names) == len(rows) and names == actual_names,
             "every original native evidence file is consumed without an omitted suffix")
        for row in rows:
            path = (directory / row["path"]).resolve(strict=True)
            need(path.is_relative_to(directory.resolve(strict=True)), "bounded original evidence file")
            inputs.read(path, {key:row[key] for key in ("bytes","sha256")})
        return dict(files=len(rows), inventory=fact,
                    complete_owner_bytes_read=evidence["complete_owner_bytes_read"])
    inventories = dict(factory=inventory(target, raw_replay, replayed),
                       resources=inventory(resource_target, resource_replay, pure_resource))
    admissions = {}
    for entry, directory in (("native",target), ("replay",raw_replay),
                             ("resource-native",resource_target), ("resource-replay",resource_replay)):
        admitted = inputs.json(directory / "factory-entry-admission.json")
        need(admitted["schema"] == "heptatorch.nested-int32-factory.entry.v1"
             and admitted["status"] == "PASS_COMPLETE_ORIGINAL_INT32_FACTORY_ENTRY_ON_2360"
             and admitted["entry"] == entry and admitted["build"] == view
             and admitted["full_receiving_build"] == baseline
             and admitted["complete_original_source_proof"] == source_proof
             and admitted["complete_verifier_derivation"] == derivation
             and admitted["original_output_report"] ==
                 adapter.identity((directory / "report.json").read_bytes())
             and admitted["native_executed"] == (entry in ("native","resource-native"))
             and not admitted["actual_Torch_executed"] and not admitted["public_I64_entry_executed"]
             and admitted["original_generic_image_binding_explicitly_replaced"]
             and admitted["original_numeric_Owner_mutation_release_and_error_predicates_unchanged"]
             and not admitted["old_image_evidence_transferred"],
             "every entire original entry binds all source, ELF, cold and predicate derivations")
        inverse = admitted["complete_receiving_source_and_cold_admission"]
        need(inverse["complete_corrected_source_inverses_reexecuted"]
             and inverse["complete_two_cold_builds_compared"]
             and inverse["complete_current_source_sha256"] == baseline["source_sha256"]
             and inverse["complete_current_native_sha256"] == baseline["native_sha256"]
             and admitted["cold_pair"]["source_sha256"] == baseline["source_sha256"]
             and admitted["cold_pair"]["native_sha256"] == baseline["native_sha256"]
             and admitted["cold_pair"]["compared_files"] == 3*baseline["units"]+6,
             "the actual complete receiving source inverse and both fresh cold builds")
        for path, fact in admitted["complete_inputs"].items():
            inputs.read(path, fact)
        admissions[entry] = dict(report=inputs.records[str((directory / "factory-entry-admission.json").resolve())],
                                full_original_verifier_derivation=derivation)
    need(completed == REQUIRED and checker.check() == source_preflight
         and adapter.static() == source_proof,
         "all six complete stages and every full source inverse remain admitted")
    return dict(schema="heptatorch.nested-int32-factory.six-stages.v1",
        status="PASS_COMPLETE_ORIGINAL_INT32_FACTORY_ON_RECEIVING2360",
        required=sorted(completed), complete_source_preflight=source_preflight,
        complete_verifier_derivation=derivation, functions=2360, native=image,
        source_sha256=baseline["source_sha256"], build=view,
        native_factory_input_cases=1404, fresh_factory_input_cases=1354,
        mathematical_factory_inputs=50, factory_argument_refusals=12,
        native_factory_resource_sessions=2, actual_allocation_failures=6,
        native_factory_frames=8554, native_factory_owner_observations=9979,
        native_resource_frames=16, native_resource_owner_observations=22,
        actual_reference=reference, actual_reference_readback=reference_binding,
        full_native=actual, full_raw_replay=replayed,
        full_native_resources=native_resource, full_resource_replay=pure_resource,
        original_changed_count_control=control, complete_evidence_inventories=inventories,
        complete_original_entry_admissions=admissions,
        all_original_factory_numeric_Owner_lifetime_error_and_resource_predicates_retained=True,
        original_generic_image_binding_explicitly_replaced=True,
        complete_native_and_raw_replay_passed=True, public_I64_entry_executed=False,
        old_image_evidence_transferred=False, full_pytorch_rewrite_complete=False)
