"""Complete final3485 binding; full source replay requires a dedicated reader process."""
import argparse
import gzip
import hashlib
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
CUSTODY_SHA256 = 'de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45'
PROFILE_NAME = "factory3485_noalias_source_derived_cold"


def custody():
    path = HERE / "custody.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUSTODY_SHA256:
        raise AssertionError("whole fixed successor custody helper")
    spec = importlib.util.spec_from_file_location("e891_cold_binding_custody", path)
    K = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    return K


def exact_int(K, value, expected, label):
    K.need(type(value) is int and value == expected, label)


def check_creation_receipt(K, value):
    K.need(set(value) == {"schema", "requested_umask", "inherited_umask", "mask_before_restore",
                         "observed_restored_umask", "original_argv_restored", "backend_returned_normally"},
           "complete dedicated process creation receipt")
    K.need(value["schema"] == "heptatorch.e891.cold-creation-mode-receipt.v1", "creation receipt schema")
    for name in ("requested_umask", "mask_before_restore"):
        exact_int(K, value[name], 0o022, "exact creation mask: " + name)
    K.need(type(value["inherited_umask"]) is int and 0 <= value["inherited_umask"] <= 0o777,
           "actual original process umask")
    exact_int(K, value["observed_restored_umask"], value["inherited_umask"], "actual restored original umask")
    K.need(value["original_argv_restored"] is True and value["backend_returned_normally"] is True,
           "original argv restored after complete backend")
    return value


def original_reader(K, parent_consumer, expected_lock):
    K.bootstrap(HERE, expected_lock)
    parent_consumer = Path(parent_consumer)
    D = K.load(HERE / "derivation.py", "e891_whole_artifact_derivation")
    raw = K.read(parent_consumer / "custody.py", D.PREVIOUS_CUSTODY, 0o644)[0]
    parent = K.load(parent_consumer / "custody.py", "e891_whole_original_custody")
    parent.bootstrap(parent_consumer, K.PARENT_CONSUMER_LOCK)
    actual, inverse = D.derive_custody(raw)
    K.need(K.read(HERE / "custody.py")[0] == actual and K.same(K.parse_json(K.read(HERE / "custody-inverse.json")[0]), inverse), "all original custody read/mode/inode predicates")
    raw = K.read(parent_consumer / "binding.py", D.PREVIOUS_BINDING, 0o644)[0]
    derived, proof = D.derive_artifact_reader(raw)
    reader = types.ModuleType("e891_explicit_whole_original_artifact_reader")
    reader.__file__ = str(parent_consumer / "binding.py")
    exec(compile(derived, str(parent_consumer / "binding.py") + ":explicit-e891-artifact-only", "exec", dont_inherit=True, optimize=0), reader.__dict__)
    return reader, proof


def artifact_bind(native_root, prepared, successor_prepared, parent_consumer, expected_lock):
    K = custody()
    reader, proof = original_reader(K, parent_consumer, expected_lock)
    result = reader.artifact_bind(Path(native_root), Path(prepared), Path(successor_prepared), K)
    K.need(result["status"] == "PASS_COMPLETE_FRESH3485_NOALIAS_NATIVE_ARTIFACTS_ONLY" and result["profile"] == K.PROFILE and K.same(result["source"], K.SOURCE), "explicit successor artifact scope")
    return {"schema": "heptatorch.noalias3485.full-artifact-reader-binding.v1", "status": "PASS_COMPLETE_NOALIAS3485_NATIVE_ARTIFACTS_ONLY", "profile": K.PROFILE, "source": K.SOURCE, "complete_original_artifact_entry": result, "whole_artifact_reader_inverse": proof, "native_sha256": result["complete_original_artifact_binding"]["native_sha256"], "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False}


def current_record(K, row, path):
    K.need(row["path"] == str(path), "exact original or explicit successor file role")
    _, actual = K.read(Path(path), row)
    K.need(K.same({name: actual[name] for name in row}, row), "all recorded complete file and physical identity fields")
    return actual


def context_from_top(K, B, top, source_package, expected_parent, expected_successor, expected_lock):
    K.need(top["source_package"] == str(source_package) and top["source_report_sha256"] == expected_parent and top["successor_source_report_sha256"] == expected_successor, "both caller-pinned actual source admissions")
    K.need(top["consumer_package"] == str(HERE) and top["consumer_lock_sha256"] == expected_lock and top["source_lock_sha256"] == K.SOURCE_LOCK and top["successor_source_lock_sha256"] == K.SUCCESSOR_SOURCE_LOCK, "all immutable current consumer locks")
    context, derived, original = B.sources(Path(top["parent_consumer_package"]), Path(source_package), Path(top["prepared_source_root"]), Path(top["successor_consumer_package"]), Path(top["successor_source_root"]), Path(top["successor_module_root"]), expected_parent, expected_successor, expected_lock)
    for field,role in (("e891_consumer_package","e891_consumer"),("e891_source_root","e891_prepared"),("e891_module_root","e891_module"),("original_writer_basis_root","writer_basis"),('original_factory_consumer_package', 'factory_consumer'),('fe_module_root', 'fe_module'),('fe_basis_root', 'fe_basis'),('argument_module_root', 'argument_module'),('argument_controls_source', 'argument_controls'),('compatibility_module_root', 'compatibility_module'),('entry_module_root','entry_module'),('noalias_module_root','noalias_module')):
        K.need(top[field]==context["paths"][role],"actual complete pinned source role: "+field)
    K.need(top["e891_source_report_sha256"]==context["e891_report_sha256"],"entire original e891 caller report unchanged")
    return context, derived, original


def bind(directory, source_package, expected_source_report_sha256, expected_successor_report_sha256, expected_lock_sha256):
    """Never call this full reader from a process that will subsequently compile."""
    K = custody()
    directory, source_package = Path(directory), Path(source_package)
    _, consumer_inputs = K.bootstrap(HERE, expected_lock_sha256)
    before = K.census(directory)
    top_raw, top_record = K.read(directory / "build.json", mode=0o644)
    top = K.parse_json(top_raw)
    K.need(top["schema"] == "heptatorch.noalias3485.source-derived-cold.build.v1" and top["status"] == "PASS_SOURCE_DERIVED_NOALIAS3485_FRESH_COLD_BUILD_ONLY" and top["profile"] == K.PROFILE, "independent factory3485 source-derived fresh-cold result")
    for field, count in (("functions", 3485), ("units", 30), ("native_processes", 31), ("native_compile_and_link_processes_executed", 31), ("direct_inputs", 33), ("complete_source_closure_files", 77), ("complete_successor_producer_files", 9), ("original_writer_files", 4), ("complete_e891_producer_files", 18), ("complete_factory_source_gates", 5), ("actual_successor_admission_callees", 193), ("complete_final_source_stages", 11), ("complete_final_cli_readbacks", 10), ("additional_final_source_files", 88)):
        exact_int(K, top[field], count, "exact new-profile population: " + field)
    K.need(K.same(top["factory_source"], K.FACTORY_SOURCE) and K.same(top["fe_source"], K.FE_SOURCE) and K.same(top["argument_source"], K.ARGUMENT_SOURCE) and K.same(top["entry_source"], K.ENTRY_SOURCE), "entire original factory, FE, argument and BF entry source identities")
    K.need(top["historical_parent_native_binding"] == "NOT_EXECUTED_NOT_TRANSFERRED" and top["historical_parent_binding_executed"] is False and top["complete_portable_source_closure_unchanged"] is True, "no historical physical qualification transfer")
    K.need(K.same(top["complete_a7_parent_joint_source_inverses"], {"3476": True, "2962": True, "3392": True}) and top["complete_training_support_and_original_owner_inverses"] is True and top["all_inputs_unchanged"] is True, "all unchanged ancestor and training support predicates")
    for field in ("native_executed", "Torch_executed", "runtime_qualified", "component_numerical_qualification_transferred", "full_pytorch_rewrite_complete", "objects_reused", "historical_parent_receipts_used_as_current_physical_evidence", "retained_compiler_or_linker_rebuilt", "native_application_executed", "double_cold_qualified", "original876_35_F64_qualified", "full_argument_domain_qualification"):
        K.need(top[field] is False, "independent build-only scope: " + field)
    B = K.load(HERE / "build.py", "e891_complete_fixed_build_context")
    K.need(K.same(top["creation_policy"], B.CREATION_POLICY), "entire fixed dedicated-process creation policy")
    creation_raw, creation_record = K.read(directory / "provenance/creation-policy.json", mode=0o644)
    creation = check_creation_receipt(K, K.parse_json(creation_raw))
    context, derived, original_raw = context_from_top(K, B, top, source_package, expected_source_report_sha256, expected_successor_report_sha256, expected_lock_sha256)
    p = {name: Path(value) for name, value in context["paths"].items()}
    prepared = p["prepared"]
    old = prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    producer = old.parent
    proof = context["whole_builder_inverse"]
    K.need(K.read(directory / "provenance/old-builder.py")[0] == original_raw and K.read(old)[0] == original_raw and K.read(directory / "provenance/derived-builder.py")[0] == derived, "entire unchanged old and exactly derived executed builders")
    for name, expected in (("builder-inverse.json", proof), ("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("outer-producer-inverses.json", context["whole_outer_producer_inverses"]), ("closure-before.json", context), ("closure-after.json", context)):
        K.need(K.same(K.parse_json(K.read(directory / "provenance" / name)[0]), expected), "complete source inverse or closure object: " + name)
    K.need(K.same(consumer_inputs, top["consumer_inputs_before"]) and K.same(consumer_inputs, top["consumer_inputs_after"]), "entire consumer byte, mode and physical identity population")
    expected_records = {
        "source_parent2962": prepared / "source/sources/source2962.hepta",
        "historical_parent_reader": prepared / "source/repository/tests/typed_leaf_overlap2962_v1/binding.py",
        "builder": HERE / "build.py", "parent_composer": producer / "compose.py",
        "source": directory / "aggregate.hepta", "parent_source_admission": directory / "source-admission.json",
        "native": directory / "native/heptatorch", "native_build": directory / "native/build.json",
        "source_binding_before": directory / "source-binding-before.json",
        "source_binding_after": directory / "source-binding-after.json",
        "complete_artifact_binding": directory / "native-artifact-binding.json",
        "executed_builder": directory / "provenance/derived-builder.py",
        "builder_derivation": directory / "provenance/builder-inverse.json",
        "artifact_reader_derivation": directory / "provenance/artifact-reader-inverse.json",
        "outer_producer_derivation": directory / "provenance/outer-producer-inverses.json",
        "original_builder_context": old, "source_join_basis": producer / "basis-join3470.py",
        "original_builder_basis": producer / "basis-parent-build.py",
        "support_admission_reader": producer / "support-admission.py",
        "parent_native_support_before": directory / "native-support-before.json",
        "parent_native_support_after": directory / "native-support-after.json",
        "parent_aggregate": directory / "parent-aggregate.hepta",
        "e891_parent_aggregate": directory / "e891-parent-aggregate.hepta",
        "successor_source_admission": p["successor_prepared"] / "report.json",
        "successor_support_before": directory / "factory3485-support-before.json",
        "successor_support_after": directory / "factory3485-support-after.json",
        "closure_before": directory / "provenance/closure-before.json",
        "closure_after": directory / "provenance/closure-after.json",
    }
    for name, expected_path in expected_records.items():
        current_record(K, top[name], expected_path)
    K.need(top["support_root"] == str(prepared / "source/repository") and top["native_support_root"] == str(prepared / "source/dense-support"), "complete fixed original support domains")
    for name in ("compiler", "linker_image16"):
        current_record(K, top["tools"][name], prepared / "source/toolchain" / name)
    for name, relative in (("left3476", "source3476.hepta"), ("common2960", "source2960.hepta"), ("original3392", "training3392.hepta")):
        current_record(K, top["source_parents"][name], prepared / "source/sources" / relative)
    original_inputs = K.parse_json(K.read(directory / "inputs-before.json")[0])
    ending_inputs = K.parse_json(K.read(directory / "inputs-after.json")[0])
    source_lock, _, _ = K.source_package(source_package)
    expected_paths = {str(prepared / "source" / row["current_relative"]) for row in source_lock["original33_inputs"].values()}
    K.need(len(expected_paths) == 33 and set(original_inputs) == expected_paths and K.same(original_inputs, ending_inputs), "every original33 role remains exact; successor inputs are additional")
    for path, row in original_inputs.items():
        K.read(Path(path), row)
    native = artifact_bind(directory / "native", prepared, p["successor_prepared"], p["parent_consumer"], expected_lock_sha256)
    K.need(K.same(native, K.parse_json(K.read(directory / "native-artifact-binding.json")[0])), "entire independent original96 artifact result")
    # This process is a source reader. The original audit hooks stay installed;
    # no compiler or other child is launched after this point.
    S = K.load(p["successor_consumer"] / "source.py", "e891_complete_source_current_reader")
    current = B.source_check(K, context, S.verify(B.source_namespace(context)))
    parent_raw = gzip.decompress(K.read(prepared / "proofs/original3478-whole-parents.json.gz")[0])
    composition = K.parse_json(parent_raw)
    for path in (directory / "source-admission.json", directory / "composed/source-admission.json", directory / "composed/report.json"):
        K.need(K.read(path)[0] == parent_raw, "entire actual a7 composition equals complete original77 replay")
    K.need(K.read(directory / "parent-aggregate.hepta", K.PARENT_SOURCE)[0] == K.read(directory / "composed/aggregate.hepta", K.PARENT_SOURCE)[0] == K.read(prepared / "generated/aggregate.hepta", K.PARENT_SOURCE)[0], "all complete original parent aggregate bytes retained")
    K.need(K.read(directory / "aggregate.hepta", K.SOURCE)[0] == K.read(p["successor_prepared"] / "generated/aggregate.hepta", K.SOURCE)[0] == K.read(p["successor_prepared"] / "source-output/aggregate.hepta", K.SOURCE)[0], "all complete actual successor source bytes")
    K.need(K.read(directory/"e891-parent-aggregate.hepta",K.E891_SOURCE,0o644)[0]==K.read(p["successor_prepared"]/"generated/parent-e891.hepta",K.E891_SOURCE,0o644)[0]==K.read(p["e891_prepared"]/"generated/aggregate.hepta",K.E891_SOURCE,0o644)[0],"all complete original e891 parent source bytes retained")
    shared = composition["shared_training_bodies"]
    K.need(set(K.census(directory / "composed")) == {"aggregate.hepta", "source-admission.json", "report.json"} | {"shared-training-bodies/" + name + ".hepta" for name in shared}, "complete original composition population")
    for name, expected in shared.items():
        K.read(directory / "composed/shared-training-bodies" / (name + ".hepta"), expected, 0o644)
    support = B.successor_support(K, context, directory)
    for phase in ("before", "after"):
        K.need(K.same(K.parse_json(K.read(directory / ("native-support-" + phase + ".json"))[0]), support["complete_parent_support"]), "entire original a7 support result recomputed")
        K.need(K.same(K.parse_json(K.read(directory / ("factory3485-support-" + phase + ".json"))[0]), support), "complete successor support, all signatures, Owner and original limits")
        saved = K.parse_json(K.read(directory / ("source-binding-" + phase + ".json"))[0])
        child = K.parse_json(K.read(directory / "source-replays" / phase / "result.json")[0])
        K.need(K.same(current, saved) and K.same(current, child), "all complete source results equal before, after and now")
    plan = K.parse_json(K.read(directory / "provenance/plan.json")[0])
    K.need(plan["schema"] == "heptatorch.noalias3485.cold-plan.v1" and plan["status"] == "SOURCE_PLAN_ONLY_NATIVE_NOT_STARTED" and plan["profile"] == K.PROFILE and K.same(plan["source"], K.SOURCE) and K.same(plan["parent_source"], K.E891_SOURCE) and K.same(plan["base_source"], K.PARENT_SOURCE) and K.same(plan["context"], context), "entire fixed profile and original execution context")
    K.need(K.same(plan["creation_policy"], B.CREATION_POLICY), "exact original source and tool creation policy")
    expected = B.command_plan(context, directory, plan["python_argv0"])
    for name in ("commands", "original_builder_argv", "cwd"):
        K.need(K.same(plan[name], expected[name]), "complete fixed original execution plan: " + name)
    current_record(K, plan["python_executable"], Path(plan["python_executable"]["path"]))
    for field, number in (("units", 30), ("planned_native_compile_and_link_processes", 31), ("original_native_tool_timeout_seconds", 120), ("original_disk_floor_bytes", 20 * (1 << 30)), ("initial_work_reserve_bytes", 1 << 30), ("required_initial_free_bytes", 21 * (1 << 30))):
        exact_int(K, plan[field], number, "original fixed budget or population: " + field)
    reader, reader_inverse = original_reader(K, p["parent_consumer"], expected_lock_sha256)
    K.need(K.same(reader_inverse, context["whole_artifact_reader_inverse"]), "entire current artifact reader inverse")
    K.need(len(top["processes"]) == 3 and set(top["source_replay_processes"]) == {"before", "after"}, "all original three actual stages and both full source replays")
    original_processes, replay_processes = [], {}
    for index, name in enumerate(("compose", "partition", "cold-native")):
        stage = expected["commands"][name]
        original_processes.append(reader.process(K, directory / "processes" / name, stage["argv"], prepared / "source/repository", stage["timeout_seconds"], top["processes"][index]))
    for phase in ("before", "after"):
        stage = expected["commands"]["source-" + phase]
        replay_processes[phase] = reader.process(K, directory / "processes" / ("source-" + phase), stage["argv"], prepared / "source/repository", stage["timeout_seconds"], top["source_replay_processes"][phase])
    floors = top["disk_observations"]
    K.need([row["phase"] for row in floors] == ["before-output", "before-native-tools", "after-native-tools"], "all original disk gates")
    for index, row in enumerate(floors):
        required = (21 if index == 0 else 20) * (1 << 30)
        exact_int(K, row["required_free_bytes"], required, "unchanged floor and reserve")
        K.need(type(row["free_bytes"]) is int and row["free_bytes"] >= required and row["passed"] is True, "actual disk admission with no reduced threshold")
    ending, _, _ = context_from_top(K, B, top, source_package, expected_source_report_sha256, expected_successor_report_sha256, expected_lock_sha256)
    K.need(K.same(ending, context) and K.same(before, K.census(directory)), "all complete source inputs and cold originals retain their actual physical identities")
    return {"schema": "heptatorch.noalias3485.full-cold-binding.v1", "status": "PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING", "profile": K.PROFILE, "build_report": top_record, "source": K.SOURCE, "parent_source": K.E891_SOURCE, "base_source": K.PARENT_SOURCE, "native_sha256": native["native_sha256"], "functions": 3485, "units": 30, "native_compile_and_link_processes": 31, "source_input_count": 77, "original_direct_roles": 33, "successor_producer_inputs": 9, "original_writer_inputs": 4, "complete_e891_producer_inputs": 18, "complete_factory_source_gates": 5, "actual_successor_admission_callees": 193, "complete_final_source_stages": 11, "complete_final_cli_readbacks": 10, "additional_final_source_files": 88, "factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE, "argument_source": K.ARGUMENT_SOURCE, "entry_source": K.ENTRY_SOURCE, "complete_source_replay": current, "creation_policy_record": creation_record, "complete_creation_policy": creation, "complete_native_artifact_binding": native, "complete_support": support, "original_outer_processes": original_processes, "explicit_source_replay_processes": replay_processes, "whole_builder_inverse": proof, "whole_artifact_reader_inverse": reader_inverse, "consumer_inputs": consumer_inputs, "entire_current_source_context": context, "whole_cold_census": before, "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False, "original876_35_F64_qualified": False, "full_argument_domain_qualification": False}


def pair(first, second, source_package, first_parent_report, first_successor_report, second_parent_report, second_successor_report, expected_lock):
    K = custody()
    first, second = Path(first), Path(second)
    K.need(first.resolve(strict=True) != second.resolve(strict=True), "two independent fresh cold directories")
    left = bind(first, source_package, first_parent_report, first_successor_report, expected_lock)
    right = bind(second, source_package, second_parent_report, second_successor_report, expected_lock)
    top = K.parse_json(K.read(first / "build.json")[0])
    prepared = Path(top["prepared_source_root"])
    path = prepared / "source/repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    K.need(K.pin(K.read(path)[0])["sha256"] == "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2", "whole unchanged original pair derivation reader")
    reader = K.load(path, "e891_original_complete_pair_reader")
    reader.PROFILES[PROFILE_NAME] = dict(functions=3485, units=30, prefix="hiafactory3485noalias", source=K.SOURCE["sha256"], linker=K.LINKER)
    original, inverse = reader.reader(PROFILE_NAME)
    compared = original.check(first / "native", second / "native", 3485, "hiafactory3485noalias")
    exact_int(K, compared["compared_files"], 96, "all original96 complete artifacts")
    K.need(compared["actual_artifacts_compared_byte_for_byte"] is True and compared["shared_artifact_inodes_rejected"] is True, "complete bytes and distinct actual file identities")
    K.need(compared["native_sha256"] == left["native_sha256"] == right["native_sha256"], "both independent actual native images equal")
    K.need(K.same(left, bind(first, source_package, first_parent_report, first_successor_report, expected_lock)) and K.same(right, bind(second, source_package, second_parent_report, second_successor_report, expected_lock)), "both whole source and cold bindings unchanged after every original byte comparison")
    return {"schema": "heptatorch.noalias3485.double-cold.v1", "status": "PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_DOUBLE_COLD_ONLY", "profile": K.PROFILE, "first": left, "second": right, "whole_original_pair_reader_inverse": inverse, "complete_original_pair_result": compared, "source": K.SOURCE, "native_sha256": compared["native_sha256"], "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False, "original876_35_F64_qualified": False, "full_argument_domain_qualification": False}


def main():
    K = custody()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--second", type=Path)
    parser.add_argument("--source-package", type=Path, required=True)
    for name in ("expected-source-report-sha256", "expected-successor-report-sha256", "expected-lock-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--expected-second-source-report-sha256")
    parser.add_argument("--expected-second-successor-report-sha256")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B with active assertions")
    K.need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent and not args.output.exists() and not args.output.is_symlink(), "fresh independent binding output")
    K.need(not args.output.is_relative_to(args.build) and (args.second is None or not args.output.is_relative_to(args.second)), "complete reader writes outside immutable cold trees")
    if args.second is None:
        K.need(args.expected_second_source_report_sha256 is None and args.expected_second_successor_report_sha256 is None, "no unused second source identities")
        result = bind(args.build, args.source_package, args.expected_source_report_sha256, args.expected_successor_report_sha256, args.expected_lock_sha256)
    else:
        K.need(args.expected_second_source_report_sha256 is not None and args.expected_second_successor_report_sha256 is not None, "both distinct source-domain admissions supplied independently")
        result = pair(args.build, args.second, args.source_package, args.expected_source_report_sha256, args.expected_successor_report_sha256, args.expected_second_source_report_sha256, args.expected_second_successor_report_sha256, args.expected_lock_sha256)
    K.save(args.output, result)
    print(result["status"], flush=True)


def _isolated_reader_module():
    import os,stat
    path=HERE/'isolation.py'
    before=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    identity=lambda s:tuple(getattr(s,n) for n in fields)
    if not (path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
            and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644):
        raise AssertionError('ordinary independent whole isolated reader')
    with path.open('rb') as stream:
        if identity(os.fstat(stream.fileno()))!=identity(before):raise AssertionError('same isolated reader descriptor')
        raw=stream.read()
        if identity(os.fstat(stream.fileno()))!=identity(before):raise AssertionError('whole isolated reader descriptor')
    if len(raw)!=48511 or hashlib.sha256(raw).hexdigest()!='1aa84edc7113695ecada55f56e7d2a8c49f1eb87af0bf452b5e79d6b002886f6' or identity(path.lstat())!=identity(before):
        raise AssertionError('complete source-owned isolated reader')
    module=types.ModuleType('_noalias3485_explicit_isolated_pair_reader')
    module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    if identity(path.lstat())!=identity(before) or path.read_bytes()!=raw:raise AssertionError('isolated reader source unchanged')
    return module


def source_paths():
    return [HERE/name for name in ('read_pair.py','isolation.py','basis-binding.py','basis-custody.py','reader-inverse.json','inputs.json')]


def verify_execution(pair_output,expected_reader_lock_sha256,bind=None):
    return _isolated_reader_module().verify_execution(pair_output,expected_reader_lock_sha256,bind)


if __name__ == "__main__":
    raise SystemExit(_isolated_reader_module().main())
