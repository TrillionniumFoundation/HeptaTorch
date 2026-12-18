#!/usr/bin/env python3
"""Reconstruct a7 completely, then admit the independent e891 Int64 successor."""
import argparse
import base64
import contextlib
import gc
import gzip
import hashlib
import importlib.util
import io
from pathlib import Path
import re
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON = "03a9648848f924eab56c189dbd779c0981e92e4ffb5a9a3c83b08ef8041099e4"


def common():
    path = HERE / "common.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != COMMON:
        raise AssertionError("whole successor common source")
    spec = importlib.util.spec_from_file_location("e891_source_common", path)
    C = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    return C


def source_paths():
    C = common()
    return [HERE / name for name in sorted(C.CODE_FILES | {"inputs.json"})]


def bodies(K, raw):
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    K.need(raw.startswith(header), "entire original standalone HIA header")
    found, offset = {}, len(header)
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S):
        name = m[1].decode()
        K.need(m.start() == offset and name not in found, "all unique complete contiguous bodies")
        found[name] = m[0]
        offset = m.end()
    K.need(offset == len(raw) and header + b"".join(found.values()) == raw, "whole source reconstructed without omitted top-level bytes")
    return found


def parent_inputs(C, K, source_package, prepared, expected_report):
    source_package, prepared = Path(source_package), Path(prepared)
    lock, old_common, producers = K.source_package(source_package)
    raw, report_row = K.read(prepared / "report.json", mode=0o644)
    K.need(type(expected_report) is str and K.pin(raw)["sha256"] == expected_report, "caller-pinned actual parent source report")
    report = K.parse_json(raw)
    K.need(report["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY" and report["profile"] == "SOURCE_ONLY" and K.same(report["source"], C.PARENT), "original a7 source profile kept distinct")
    manifest_raw, manifest_row = K.read(prepared / "source-manifest.json", lock["manifest"], 0o644)
    K.need(manifest_raw == K.read(source_package / "capsule-manifest.json", lock["manifest"], 0o644)[0], "whole fixed 77-source manifest")
    manifest = K.parse_json(manifest_raw)
    files = old_common.census(prepared / "source", manifest["files"])
    K.need(len(files) == 77 and K.same(files, report["complete_source_inputs_before"]) and K.same(files, report["complete_source_inputs_after"]), "all actual 77 original source identities before and after")
    K.need(K.same(producers, report["producer_inputs"]) and report["compiler_executed"] is False and report["qualification_transferred"] is False and report["historical_parent_native_binding"] == "NOT_EXECUTED_NOT_TRANSFERRED", "whole actual parent producer identities and no historical native admission")
    return {"report": report_row, "manifest": manifest_row, "files": files, "producers": producers}, report


def commands(parent_consumer, source_package, prepared, output, expected_report, python):
    C = common()
    parent_consumer, source_package, prepared, output = map(Path, (parent_consumer, source_package, prepared, output))
    source = prepared / "source"
    producer = source / "repository/tools/current_runtime/typed_overlap_training3476_v1"
    partitioner = source / "dense-support/tools/current_runtime/integrated_is_set_to1317_v1"
    flags = [python, "-I", "-S", "-B"]
    return {
        "parent-source-replay": [*flags, str(parent_consumer / "source_binding.py"), "--source-package", str(source_package), "--prepared", str(prepared), "--expected-source-report-sha256", expected_report, "--expected-lock-sha256", C.PARENT_LOCK, "--output", str(output / "parent-source-replay.json")],
        "parent-compose": [*flags, str(producer / "compose.py"), "--left3476", str(source / "sources/source3476.hepta"), "--right2962", str(source / "sources/source2962.hepta"), "--base2960", str(source / "sources/source2960.hepta"), "--training3392", str(source / "sources/training3392.hepta"), "--basis", str(producer / "basis-join3470.py"), "--checker", str(producer / "basis-source-checker.py"), "--parser", str(producer / "basis-full-parser.py"), "--output", str(output / "parent-composed")],
        "successor-compose": [*flags, str(output / "producer/compose.py")],
        "partition": [*flags, str(partitioner / "partition_portable.py"), "--runtime", str(output / "generated/aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"), "--owners", str(partitioner / "owners.hepta"), "--name", "typed-leaf-overlap3478-v1", "--prefix", "hiaoverlap3478", "--output", str(output / "generated/partition")],
    }


def composition(C, K, prepared, directory):
    prepared, directory = Path(prepared), Path(directory)
    expected_raw = gzip.decompress(K.read(prepared / "proofs/original3478-whole-parents.json.gz")[0])
    original = K.parse_json(expected_raw)
    K.need(original["status"] == "PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY", "complete original joint source proof")
    for name in ("source-admission.json", "report.json"):
        K.need(K.read(directory / name)[0] == expected_raw, "entire original actual a7 composition proof, including every field")
    raw = K.read(directory / "aggregate.hepta", C.PARENT, 0o644)[0]
    K.need(raw == K.read(prepared / "generated/aggregate.hepta", C.PARENT, 0o644)[0], "actual a7 reconstruction equals the complete 77-source replay")
    population = {"aggregate.hepta", "source-admission.json", "report.json"} | {"shared-training-bodies/" + name + ".hepta" for name in original["shared_training_bodies"]}
    K.need(set(K.census(directory)) == population, "all original composition outputs consumed bidirectionally")
    for name, expected in original["shared_training_bodies"].items():
        K.read(directory / "shared-training-bodies" / (name + ".hepta"), expected, 0o644)
    return original


def successor_result(C, K, directory, parent, overlap):
    directory = Path(directory)
    package, inputs = C.module_inputs(K, directory)
    output = directory / "out"
    population = K.census(output)
    K.need(set(population) == C.OUTPUT_NAMES, "all five original producer outputs, no invented report or raw gzip")
    result = K.parse_json(K.read(output / "source-admission.json")[0])
    source = K.read(output / "aggregate.hepta", C.SOURCE, 0o644)[0]
    raw_parent = gzip.decompress(b"".join(K.read(directory / name)[0] for name in package["base_gzip_parts"]))
    raw_overlap = gzip.decompress(b"".join(K.read(directory / name)[0] for name in package["overlap_gzip_parts"]))
    K.need(raw_parent == K.read(parent, C.PARENT, 0o644)[0] and raw_overlap == K.read(overlap, C.OVERLAP, 0o644)[0], "complete independent compressed parents equal the actual replayed a7 and original2962 sources")
    change = K.parse_json(K.read(directory / "derivation.json")[0])
    previous = K.read(directory / "before.hepta")[0]
    replacement = K.read(directory / "argument.hepta")[0]
    old, new = bodies(K, raw_parent), bodies(K, source)
    target = "ranknmm_restore_v1_previous_argument"
    K.need(change["function"] == target and old[target] == previous and new[target] == replacement, "one exact original and successor argument body")
    K.need(list(old) == list(new) and len(old) == 3478 and [name for name in old if old[name] != new[name]] == [target], "all other3477 complete bodies and function order unchanged")
    K.need(source.count(replacement) == 1 and source.replace(replacement, previous, 1) == raw_parent and raw_parent.replace(previous, replacement, 1) == source, "whole a7/e891 byte inverse and forward relation")
    K.need(result["status"] == C.PRODUCER_STATUS and K.same(result["source"], C.SOURCE) and K.same(result["parent"], C.PARENT), "independent complete e891 producer result")
    for name in ("whole_parent_inverse_exact", "whole_edit_roundtrip_exact", "all3478_original_SSA_checks", "original_call_ABI_and_DAG_checked", "original_dense_parser_checked", "kernel_all193_admission_functions_unchanged", "actual_kernel_both_admissions_dominate_first_allocation", "kernel_prelude_has_only_original_error_word_writes", "all_inputs_unchanged"):
        K.need(result[name] is True, "complete original e891 source predicate: " + name)
    for name in ("native_built", "native_executed", "Torch_executed", "default_runtime_promoted", "numerical_qualification_transferred", "full_pytorch_rewrite_complete"):
        K.need(result[name] is False, "no historical or new native qualification")
    K.need(type(result["functions"]) is int and result["functions"] == 3478 and type(result["unchanged_whole_function_bodies"]) is int and result["unchanged_whole_function_bodies"] == 3477, "strict whole source populations")
    K.need(K.same(result["inputs"], package["files"]) and K.same(result["package"], C.PRODUCER_PACKAGE) and K.same(result["audit"], {"process_attempts": 0, "network_attempts": 0}), "all original producer inputs and no child/network attempts")
    gates = K.parse_json(K.read(output / "source-gates.json", result["source_gates"], 0o644)[0])
    review = K.parse_json(K.read(directory / "kernel-review.json")[0])
    K.need(type(review["count"]) is int and review["count"] == 193 and len(gates["kernel_admission_closure"]) == 193 and K.same(gates["kernel_admission_closure"], review["rows"]), "all actual193 callees; the historical170 count is never substituted")
    for row in gates["kernel_admission_closure"]:
        K.need(old[row["name"]] == new[row["name"]] and K.same(K.pin(new[row["name"]]), row["pin"]), "complete actual callee body and current source origin")
    provenance = K.parse_json(K.read(output / "function-provenance.json", result["function_provenance"], 0o644)[0])
    K.need(len(provenance) == 3478 and [row["function"] for row in provenance] == list(old), "all complete current function provenance records")
    for row in provenance:
        name = row["function"]
        K.need(K.same(row["before"], K.pin(old[name])) and K.same(row["after"], K.pin(new[name])) and type(row["changed"]) is bool and row["changed"] == (name == target), "all complete body provenance and strict scalar types")
    encoded = K.read(output / "aggregate.hepta.gz.b64", result["new_source_archive"]["base64"], 0o644)[0]
    zipped = base64.b64decode(encoded.strip(), validate=True)
    K.need(K.same(K.pin(zipped), result["new_source_archive"]["gzip"]) and gzip.decompress(zipped) == source and K.same(result["new_source_archive"]["source"], C.SOURCE), "complete source archive CRC/EOF and whole raw equality")
    C.immutable(K, inputs)
    return {"complete_original_result": result, "complete_original_gates": gates, "complete_function_provenance": provenance, "producer_inputs": inputs, "producer_output_census": population, "actual_complete_parent_byte_join": True, "actual_complete2962_byte_join": True}


class OutputDirectory:
    def __init__(self, K, root, names):
        self.K, self.root, self.names, self.consumed = K, Path(root), set(names), set()

    def __truediv__(self, name):
        self.K.need(type(name) is str and name in self.names, "every original output has an exact fixed readback role")
        return OutputFile(self, name)


class OutputFile:
    def __init__(self, directory, name):
        self.directory, self.name = directory, name

    @property
    def parent(self):
        return self

    def mkdir(self, parents=False, exist_ok=False):
        self.directory.K.need(parents is True and exist_ok is True and self.directory.root.is_dir(), "original output directory already exists for readback")

    def write_bytes(self, raw):
        D = self.directory
        D.K.need(self.name not in D.consumed and type(raw) is bytes, "one complete output comparison")
        D.K.need(D.K.read(D.root / self.name, mode=0o644)[0] == raw, "entire independently recomputed original output: " + self.name)
        D.consumed.add(self.name)
        return len(raw)

    def read_bytes(self):
        return self.directory.K.read(self.directory.root / self.name, mode=0o644)[0]


def replay_successor(C, K, directory):
    """Exactly one output assignment changes; all original gates/bodies execute."""
    directory = Path(directory)
    before = K.census(directory)
    raw = K.read(directory / "compose.py", C.PRODUCER, 0o644)[0]
    old, new = b'OUT = HERE / "out"', b'OUT = _EXACT_OUTPUT_READBACK'
    K.need(raw.count(old) == 1 and new not in raw, "one complete original output assignment")
    at = raw.index(old)
    derived = raw[:at] + new + raw[at + len(old):]
    proof = C.exact_inverse(K, raw, derived, [{"offset": at, "old": old.decode(), "new": new.decode()}])
    view = OutputDirectory(K, directory / "out", C.OUTPUT_NAMES)
    mod = types.ModuleType("e891_complete_original_producer_readback")
    mod.__file__ = str(directory / "compose.py")
    mod.__dict__["_EXACT_OUTPUT_READBACK"] = view
    sys.modules[mod.__name__] = mod
    stdout = io.StringIO()
    try:
        with contextlib.redirect_stdout(stdout):
            exec(compile(derived, str(directory / "compose.py") + ":explicit-output-readback-only", "exec", dont_inherit=True, optimize=0), mod.__dict__)
    except SystemExit as end:
        K.need(type(end.code) is int and end.code == 0, "whole original producer replay actual exit0")
    else:
        raise AssertionError("original producer must complete through its original SystemExit")
    K.need(view.consumed == C.OUTPUT_NAMES and K.same(before, K.census(directory)), "all five outputs fully recomputed and every original input/output remains physically unchanged")
    return {"whole_producer_output_assignment_inverse": proof, "complete_original_stdout": stdout.getvalue(), "all_five_complete_outputs_compared": sorted(view.consumed), "original_all193_callee_gates_reexecuted": True, "native_or_subprocess_started": False}


def cold_recipe(C, K, prepared, output):
    source, output = Path(prepared) / "source", Path(output)
    flags = [sys.executable, "-I", "-S", "-B"]
    return {"schema": "heptatorch.e891.fresh-cold-recipe-not-executed.v1", "profile": C.COLD_PROFILE, "status": "PENDING_INDEPENDENT_E891_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS", "source": C.SOURCE, "parent_source": C.PARENT, "functions": 3478, "units": 30, "compile_and_link_processes": 31, "argv": [*flags, str(source / "dense-support/tools/current_runtime/linker_image16_v1/portable.py"), "--manifest", str(output / "generated/partition/manifest.json"), "--source-root", str(output / "generated/partition"), "--compiler", str(source / "toolchain/compiler"), "--linker", str(source / "toolchain/linker_image16"), "--output", "FRESH_ABSOLUTE_NATIVE_DIRECTORY_REQUIRED"], "original_outer_native_timeout_seconds": 1800, "original_native_process_timeout_seconds": 120, "original_disk_floor_bytes": 20 * (1 << 30), "original_initial_free_bytes": 21 * (1 << 30), "whole_original_artifacts_required": 96, "compiler_executed": False, "a7_cold_qualification_transferred": False, "native_application_executed": False, "runtime_qualified": False}


def prepare(args):
    C = common()
    K, consumers = C.bootstrap(args.parent_consumer, args.expected_inputs_sha256)
    C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated Python -I -S -B")
    output = args.output
    roots = (args.parent_consumer, args.parent_source_package, args.parent_prepared, args.successor_module, HERE)
    for root in roots:
        K.need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(), "canonical input root")
    K.need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(), "fresh independent successor source directory")
    K.need(all(not output.is_relative_to(root) and not root.is_relative_to(output) for root in roots), "separate source stage, inputs and consumer paths")
    original, _ = parent_inputs(C, K, args.parent_source_package, args.parent_prepared, args.expected_parent_report_sha256)
    _, module = C.module_inputs(K, args.successor_module)
    inverse = C.producer_inverse(K, args.successor_module)
    output.mkdir(exist_ok=False)
    plan = commands(args.parent_consumer, args.parent_source_package, args.parent_prepared, output, args.expected_parent_report_sha256, sys.executable)
    _, python_row = K.read(Path(sys.executable).resolve(strict=True))
    K.save(output / "plan.json", {"commands": plan, "cwd": str(args.parent_prepared / "source/repository"), "python_argv0": sys.executable, "python_executable": python_row})
    K.save(output / "producer-inverse.json", inverse)
    stages = {}
    cwd = args.parent_prepared / "source/repository"
    for name in ("parent-source-replay", "parent-compose"):
        stages[name] = C.stage(K, plan[name], cwd, output / "processes" / name)
    parent_replay = K.parse_json(K.read(output / "parent-source-replay.json")[0])
    K.need(parent_replay["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_REPLAY_ONLY" and parent_replay["all_original_fields_and_physical_identities_equal"] is True and K.same(parent_replay["complete_original_result"], K.parse_json(K.read(args.parent_prepared / "report.json")[0])), "entire actual 77-source replay result consumed")
    composition(C, K, args.parent_prepared, output / "parent-composed")
    (output / "producer").mkdir()
    for name in module:
        K.save(output / "producer" / name, K.read(args.successor_module / name, module[name], 0o644)[0])
    _, copied = C.module_inputs(K, output / "producer", exact_population=True)
    stages["successor-compose"] = C.stage(K, plan["successor-compose"], cwd, output / "processes/successor-compose")
    successor = successor_result(C, K, output / "producer", output / "parent-composed/aggregate.hepta", args.parent_prepared / "source/sources/source2962.hepta")
    (output / "generated").mkdir()
    K.save(output / "generated/aggregate.hepta", K.read(output / "producer/out/aggregate.hepta")[0])
    support = K.load(HERE / "support.py", "e891_source_support_constant_relation")
    support.prepare(K, args.parent_prepared, output / "support-producer")
    support_result = support.verify(K, args.parent_prepared, output / "support-producer", output / "parent-composed/aggregate.hepta", output / "generated/aggregate.hepta")
    K.save(output / "support-result.json", support_result)
    gc.collect()
    stages["partition"] = C.stage(K, plan["partition"], cwd, output / "processes/partition")
    partition = support.partition(K, args.parent_prepared, output / "generated/partition", support_result, output / "generated/aggregate.hepta")
    K.save(output / "partition-binding.json", partition)
    K.save(output / "unexecuted-cold-recipe.json", cold_recipe(C, K, args.parent_prepared, output))
    ending, _ = parent_inputs(C, K, args.parent_source_package, args.parent_prepared, args.expected_parent_report_sha256)
    _, consumers_after = C.bootstrap(args.parent_consumer, args.expected_inputs_sha256)
    C.immutable(K, module)
    C.immutable(K, copied)
    K.need(K.same(original, ending) and K.same(consumers, consumers_after), "whole original77 and all fixed source producer/consumer inputs unchanged")
    result = {"schema": "heptatorch.portable3478-int64.complete-source-admission.v1", "status": C.STATUS, "profile": C.PROFILE, "successor_cold_profile": C.COLD_PROFILE, "source": C.SOURCE, "parent_source": C.PARENT, "functions": 3478, "units": 30, "complete_parent_source_input_count": 77, "original_direct_source_roles": 33, "actual_admission_callees": 193, "parent_consumer": str(args.parent_consumer), "parent_source_package": str(args.parent_source_package), "parent_prepared": str(args.parent_prepared), "expected_parent_report_sha256": args.expected_parent_report_sha256, "successor_module": str(args.successor_module), "consumer_package": str(HERE), "consumer_lock_sha256": args.expected_inputs_sha256, "parent_inputs_before": original, "parent_inputs_after": ending, "consumer_inputs_before": consumers, "consumer_inputs_after": consumers_after, "fixed_producer_inputs": module, "copied_producer_inputs": copied, "complete_original_parent_source_replay": parent_replay, "complete_successor": successor, "whole_producer_inverse": inverse, "complete_support": support_result, "complete_partition": partition, "source_processes": stages, "all_complete_inputs_and_outputs_unchanged": True, **{name: False for name in C.FALSE_FLAGS}}
    result["output_census_before_report"] = K.census(output)
    K.save(output / "report.json", result)
    return result


def verify(args):
    C = common()
    K, consumers = C.bootstrap(args.parent_consumer, args.expected_inputs_sha256)
    output = args.output
    before = K.census(output)
    result = K.parse_json(K.read(output / "report.json", mode=0o644)[0])
    K.need(result["schema"] == "heptatorch.portable3478-int64.complete-source-admission.v1" and result["status"] == C.STATUS and result["profile"] == C.PROFILE and result["successor_cold_profile"] == C.COLD_PROFILE and K.same(result["source"], C.SOURCE) and K.same(result["parent_source"], C.PARENT), "separate complete successor source result")
    for name, expected in (("functions", 3478), ("units", 30), ("complete_parent_source_input_count", 77), ("original_direct_source_roles", 33), ("actual_admission_callees", 193)):
        K.need(type(result[name]) is int and result[name] == expected, "strict exact source population: " + name)
    for name in C.FALSE_FLAGS:
        K.need(result[name] is False, "source profile cannot promote historical or new native qualification")
    for name, expected in (("parent_consumer", args.parent_consumer), ("parent_source_package", args.parent_source_package), ("parent_prepared", args.parent_prepared), ("successor_module", args.successor_module), ("consumer_package", HERE)):
        K.need(result[name] == str(expected), "caller-selected canonical source role")
    K.need(result["consumer_lock_sha256"] == args.expected_inputs_sha256 and result["expected_parent_report_sha256"] == args.expected_parent_report_sha256, "caller-pinned independent source reports")
    K.need(set(before) == set(result["output_census_before_report"]) | {"report.json"} and K.same({name: row for name, row in before.items() if name != "report.json"}, result["output_census_before_report"]), "whole source output population and original physical identities")
    parent, _ = parent_inputs(C, K, args.parent_source_package, args.parent_prepared, args.expected_parent_report_sha256)
    K.need(K.same(parent, result["parent_inputs_before"]) and K.same(parent, result["parent_inputs_after"]) and K.same(consumers, result["consumer_inputs_before"]) and K.same(consumers, result["consumer_inputs_after"]), "all77 physical inputs and complete fixed consumers")
    _, module = C.module_inputs(K, args.successor_module)
    _, copied = C.module_inputs(K, output / "producer")
    K.need(K.same(module, result["fixed_producer_inputs"]) and K.same(copied, result["copied_producer_inputs"]), "all original and copied eighteen producer inputs")
    inverse = C.producer_inverse(K, output / "producer")
    K.need(K.same(inverse, result["whole_producer_inverse"]) and K.same(inverse, K.parse_json(K.read(output / "producer-inverse.json")[0])), "entire producer relation independently replayed")
    original_reader = K.load(args.parent_consumer / "source_binding.py", "e891_readback_unchanged_full77_parent_reader")
    actual_parent_replay = original_reader.verify(args.parent_source_package, args.parent_prepared, args.expected_parent_report_sha256)
    K.need(K.same(actual_parent_replay, result["complete_original_parent_source_replay"]) and K.same(actual_parent_replay, K.parse_json(K.read(output / "parent-source-replay.json")[0])), "entire original77 source proof recomputed; no field substituted")
    composition(C, K, args.parent_prepared, output / "parent-composed")
    replay = replay_successor(C, K, output / "producer")
    successor = successor_result(C, K, output / "producer", output / "parent-composed/aggregate.hepta", args.parent_prepared / "source/sources/source2962.hepta")
    K.need(K.same(successor, result["complete_successor"]), "all original successor outputs,193closure and3478provenance recomputed")
    K.need(K.read(output / "generated/aggregate.hepta")[0] == K.read(output / "producer/out/aggregate.hepta")[0], "entire actual e891 partition subject")
    support = K.load(HERE / "support.py", "e891_readback_whole_original_support_gates")
    supported = support.verify(K, args.parent_prepared, output / "support-producer", output / "parent-composed/aggregate.hepta", output / "generated/aggregate.hepta")
    K.need(K.same(supported, result["complete_support"]) and K.same(supported, K.parse_json(K.read(output / "support-result.json")[0])), "entire parent and successor original support results recomputed")
    partition = support.partition(K, args.parent_prepared, output / "generated/partition", supported, output / "generated/aggregate.hepta")
    K.need(K.same(partition, result["complete_partition"]) and K.same(partition, K.parse_json(K.read(output / "partition-binding.json")[0])), "all actual partition source bytes and original report replayed")
    K.need(K.same(cold_recipe(C, K, args.parent_prepared, output), K.parse_json(K.read(output / "unexecuted-cold-recipe.json")[0])), "complete unexecuted native recipe and unchanged original budgets")
    plan = K.parse_json(K.read(output / "plan.json")[0])
    K.read(Path(plan["python_executable"]["path"]), plan["python_executable"], plan["python_executable"]["mode"])
    K.need(Path(plan["python_argv0"]).resolve(strict=True) == Path(plan["python_executable"]["path"]), "actual original Python launch path")
    expected = commands(args.parent_consumer, args.parent_source_package, args.parent_prepared, output, args.expected_parent_report_sha256, plan["python_argv0"])
    K.need(K.same(plan["commands"], expected) and set(result["source_processes"]) == set(expected), "complete exact four source-only commands")
    process_rows = {}
    for name, argv in expected.items():
        process_rows[name] = C.read_stage(K, output / "processes" / name, argv, args.parent_prepared / "source/repository", result["source_processes"][name])
    C.immutable(K, module)
    C.immutable(K, copied)
    ending, _ = parent_inputs(C, K, args.parent_source_package, args.parent_prepared, args.expected_parent_report_sha256)
    K.need(K.same(parent, ending) and K.same(before, K.census(output)), "every original source and entire successor tree unchanged at end of independent replay")
    return {"schema": "heptatorch.portable3478-int64.complete-source-replay.v1", "status": "PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY", "profile": C.PROFILE, "source": C.SOURCE, "parent_source": C.PARENT, "complete_original_result": result, "original_producer_readback": replay, "complete_source_processes": process_rows, "entire_source_census": before, "all_original_fields_and_physical_identities_equal": True, **{name: False for name in C.FALSE_FLAGS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent-consumer", "parent-source-package", "parent-prepared", "successor-module", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-parent-report-sha256", required=True)
    parser.add_argument("--expected-inputs-sha256", required=True)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--result-output", type=Path)
    args = parser.parse_args()
    C = common()
    K, _ = C.bootstrap(args.parent_consumer, args.expected_inputs_sha256)
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B and enabled assertions")
    if args.verify:
        K.need(args.result_output is not None and not args.result_output.is_relative_to(args.output), "independent fresh readback report")
        result = verify(args)
        K.save(args.result_output, result)
    else:
        K.need(args.result_output is None, "preparation report has an explicit fixed output role")
        result = prepare(args)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
