#!/usr/bin/env python3
"""Compose and independently cold-build the complete typed main2877 source twice."""

import argparse
import ast
import base64
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import traceback
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT = HERE / "source-contract.json"
SOURCE_EDITS = HERE / "source-edits.json"
PREFIX = "COMMON2778_LOSSLESS_EXPORT_"
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
BUILDER = "tools/current_runtime/linker_image16_v1/portable.py"
RNG = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
OWNERS = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
SUPERVISOR = "tests/current_runtime_process.py"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def state(value):
    return {key: getattr(value, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "complete canonical ordinary input: " + str(path))
    raw = path.read_bytes()
    need(state(before) == state(path.lstat()), "input changed during full read: " + str(path))
    return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
    temporary.replace(path)


def relative(name):
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts and ".." not in path.parts
         and "." not in path.parts and str(path) == name, "canonical repository path")
    return ROOT.joinpath(*path.parts)


def inputs(contract):
    facts = {}
    for name, expected in contract["fixed_inputs"].items():
        raw, fact = read(relative(name))
        need(identity(raw) == expected, "complete fixed input changed: " + name)
        facts[name] = fact
    for path in (Path(__file__).resolve(), CONTRACT, SOURCE_EDITS):
        _, fact = read(path)
        facts[str(path.relative_to(ROOT))] = fact
    return facts


def provenance(contract):
    base = relative(contract["provenance"].rstrip("/"))
    run = decode(read(base / "run.json")[0])
    jobs = decode(read(base / "jobs.json")[0])["jobs"]
    artifacts = decode(read(base / "artifacts.json")[0])["artifacts"]
    origin = contract["source_origin"]
    need(run["id"] == origin["run_id"] and run["head_sha"] == origin["head"]
         and run["status"] == "completed" and run["conclusion"] == "success"
         and run["event"] == "push", "original complete source-producing run")
    need(len(jobs) == 1 and jobs[0]["id"] == origin["job_id"]
         and jobs[0]["run_id"] == origin["run_id"] and jobs[0]["status"] == "completed"
         and jobs[0]["conclusion"] == "success", "original complete source-producing job")
    need(len(artifacts) == 1 and artifacts[0]["id"] == origin["artifact_id"]
         and artifacts[0]["size_in_bytes"] == origin["artifact_bytes"]
         and artifacts[0]["digest"] == origin["artifact_digest"]
         and artifacts[0]["workflow_run"]["id"] == origin["run_id"]
         and artifacts[0]["workflow_run"]["head_sha"] == origin["head"],
         "original complete archive transport identity")
    records = []
    timestamp = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[0-9:.]+Z (.*)$")
    for line in read(base / "official-job.log")[0].decode("utf-8").splitlines():
        match = timestamp.fullmatch(line)
        if match and match[1].startswith("{"):
            record = decode(match[1])
            need(isinstance(record, dict), "whole source-job JSON record")
            records.append(record)
    need(len(records) == origin["complete_log_records"], "entire original JSON record count")
    exports = [row for row in records if str(row.get("record", "")).startswith(PREFIX)]
    need({row.get("channel") for row in exports} == set(contract["channels"]),
         "exact complete lossless channel population")
    recovered = {}
    for channel, expected in contract["channels"].items():
        rows = [row for row in exports if row["channel"] == channel]
        begin = [row for row in rows if row["record"] == PREFIX + "BEGIN"]
        chunks = [row for row in rows if row["record"] == PREFIX + "CHUNK"]
        end = [row for row in rows if row["record"] == PREFIX + "END"]
        need(len(begin) == len(end) == 1 and len(chunks) == expected["chunk_count"]
             and len(rows) == len(chunks) + 2, "complete unique lossless record census")
        first, last = begin[0], end[0]
        need(rows[0] == first and rows[-1] == last
             and first["encoding"] == "base64" and first["compression"] == "zlib"
             and first["chunk_bytes"] == expected["chunk_bytes"]
             and first["chunk_count"] == last["chunk_count"] == expected["chunk_count"]
             and first["raw"] == last["raw"] == expected["raw"]
             and first["compressed"] == last["compressed"] == expected["compressed"]
             and last["complete_zlib_EOF_and_byte_roundtrip"] is True,
             "entire lossless begin/end metadata")
        segments, offset = [], 0
        for index, row in enumerate(chunks):
            data = base64.b64decode(row["data"], validate=True)
            need(row["index"] == index and row["count"] == len(chunks)
                 and row["compressed_offset"] == offset
                 and len(data) == row["compressed_bytes"]
                 and 0 < len(data) <= expected["chunk_bytes"]
                 and (index == len(chunks) - 1 or len(data) == expected["chunk_bytes"])
                 and identity(data)["sha256"] == row["sha256"],
                 "complete ordered chunk identity and extent")
            segments.append(data)
            offset += len(data)
        compressed = b"".join(segments)
        need(identity(compressed) == expected["compressed"], "entire compressed channel")
        inflater = zlib.decompressobj()
        raw = inflater.decompress(compressed, expected["raw"]["bytes"] + 1)
        need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail,
             "exact complete zlib EOF without trailing or truncated bytes")
        raw += inflater.flush()
        need(identity(raw) == expected["raw"], "entire decoded channel")
        need(raw == read(relative(contract["channel_files"][channel]))[0],
             "every published source/evidence byte equals original complete channel")
        recovered[channel] = dict(raw=identity(raw), compressed=identity(compressed),
                                  chunks=len(chunks), complete_EOF=True)
    source = read(relative(contract["source"]))[0]
    starts = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", source, re.M))
    definitions = {}
    for index, match in enumerate(starts):
        name = match[1].decode("ascii")
        need(name not in definitions, "unique complete HIA function")
        end = starts[index + 1].start() if index + 1 < len(starts) else len(source)
        body = source[match.start():end]
        need(body.endswith(b"end\n"), "complete HIA body end")
        definitions[name] = body
    graph = decode(read(relative(contract["channel_files"]["callgraph"]))[0])
    nodes = {}
    reverse = {name: [] for name in definitions}
    external = {}
    calls = 0
    for name, body in definitions.items():
        ordered = [value.decode("ascii") for value in
                   re.findall(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', body)]
        nodes[name] = dict(body=identity(body), ordered_callees=ordered)
        calls += len(ordered)
        for callee in ordered:
            if callee in reverse:
                reverse[callee].append(name)
            else:
                external.setdefault(callee, []).append(name)
    need(len(definitions) == graph["functions"] == contract["functions"] == 2778
         and calls == 29876 and len(external) == 9,
         "all exact main functions and named call occurrences")
    need(graph["all_complete_function_nodes"] == nodes
         and graph["complete_reverse_callers"] == reverse
         and graph["all_named_external_callees"] == external
         and graph["source"]["bytes"] == len(source)
         and graph["source"]["sha256"] == identity(source)["sha256"],
         "every whole function body and all ordered forward/reverse/external calls")
    return dict(original_source_origin=origin, complete_log_records=len(records),
                channels=recovered, functions=len(definitions), named_calls=calls,
                external_names=sorted(external), every_published_channel_byte_equal=True,
                entire_function_and_callgraph_equal=True, compiler_executed=False,
                application_executed=False)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def check_receipt(receipt, directory):
    persisted = decode(read(directory / "runner.json")[0])
    need(persisted == receipt and receipt["started"] is True
         and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and not receipt.get("timed_out", False)
         and receipt["forced_cleanup"] is False and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == []
         and "execution_error" not in receipt,
         "complete successful supervised process and clean entire process tree")
    for name in ("stdout", "stderr"):
        raw = read(directory / ("runner." + name))[0]
        need(identity(raw) == dict(bytes=receipt[name + "_bytes"],
             sha256=receipt[name + "_sha256"]), "complete supervised output stream")
    need(receipt["stderr_bytes"] == 0, "original child stderr must remain empty")


def literal_positions(raw, token):
    need(token, "nonempty complete inverse literal")
    result, at = [], 0
    while True:
        at = raw.find(token, at)
        if at < 0:
            return result
        result.append(at)
        at += 1


def complete_definitions(raw, filename):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(node, scope):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = ".".join(scope + (child.name,))
                need(name not in result, "unique lexical complete definition: " + name)
                start = min([child.lineno] + [item.lineno for item in child.decorator_list])
                result[name] = b"".join(lines[start - 1:child.end_lineno])
                visit(child, scope + (child.name,))
            else:
                visit(child, scope)
    visit(ast.parse(raw, filename=filename), ())
    return result


def source_derivations():
    document = decode(read(SOURCE_EDITS)[0])
    need(document["schema"] == "heptatorch.scoped-main-typed-triangle.double-cold.source-inverse.v1"
         and [row["current_path"] for row in document["records"]] == [
             "tools/current_runtime/scoped_main_typed_triangle_cold_v1/" + name
             for name in ("cold.py", "export.py", "source-contract.json", "README.md")],
         "all four complete receiving sources and exact order")
    checked = []
    for row in document["records"]:
        original = read(relative(row["original_path"]))[0]
        current = read(relative(row["current_path"]))[0]
        need(original == row["original_text"].encode("ascii")
             and identity(original) == row["original"] and identity(current) == row["current"],
             "entire original and current receiving source identity")
        forward, stages = original, []
        for edit in row["edits"]:
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(before != after and before and after and identity(forward) == edit["input"]
                 and literal_positions(forward, before) == edit["positions"]
                 and len(edit["positions"]) == edit["count"], "whole forward source edit")
            stages.append(forward)
            forward = forward.replace(before, after)
            need(identity(forward) == edit["output"]
                 and literal_positions(forward, after) == edit["inverse_positions"]
                 and len(edit["inverse_positions"]) == edit["count"], "whole current edit identity")
        need(forward == current, "complete forward derivation equals running source")
        global_inverse, positioned = current, current
        for edit, prior in zip(reversed(row["edits"]), reversed(stages)):
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(identity(global_inverse) == edit["output"]
                 and literal_positions(global_inverse, after) == edit["inverse_positions"],
                 "complete global inverse positions")
            global_inverse = global_inverse.replace(after, before)
            for at in reversed(edit["inverse_positions"]):
                need(positioned[at:at + len(after)] == after, "exact positional inverse interval")
                positioned = positioned[:at] + before + positioned[at + len(after):]
            need(global_inverse == positioned == prior
                 and identity(prior) == edit["input"], "every whole inverse stage")
        need(global_inverse == positioned == original, "whole original source recovered")
        definitions = row["complete_original_definitions"]
        protected = row["preserved_complete_definitions"]
        if row["current_path"].endswith(".py"):
            old = complete_definitions(original, row["original_path"])
            new = complete_definitions(current, row["current_path"])
            need({name: identity(body) for name, body in old.items()} == definitions,
                 "all original full lexical bodies, including decorators")
            for name, expected in protected.items():
                need(name in old and name in new and old[name] == new[name]
                     and identity(old[name]) == expected, "whole protected original helper: " + name)
            compile(current, str(relative(row["current_path"])), "exec", dont_inherit=True, optimize=0)
        else:
            need(definitions == protected == {}, "non-Python sources have no invented callable bodies")
        checked.append(dict(original_path=row["original_path"], current_path=row["current_path"],
                            original=row["original"], current=row["current"],
                            edits=len(row["edits"]), protected_complete_definitions=len(protected),
                            whole_forward_position_and_global_inverse=True))
    return dict(ledger=identity(read(SOURCE_EDITS)[0]), complete_records=checked,
                complete_original_source_preserved=True, Python_modules_executed=False)


def original_contract(contract):
    path = relative(contract["original_contract"])
    original_raw = read(path)[0]
    original = decode(original_raw)
    need(identity(original_raw) == contract["fixed_inputs"][contract["original_contract"]]
         and original["schema"] == "heptatorch.common2817.double-cold.source-contract.v1",
         "complete fixed original2817 source contract")
    for key in ("source", "provenance", "source_origin", "channels", "channel_files",
                "compiler", "linker", "limits", "cold_builds",
                "native_tool_timeout_seconds", "outer_phase_timeout_seconds",
                "original_toolchain_phase_timeout_seconds", "public_runtime_qualification",
                "full_pytorch_rewrite_complete"):
        need(contract[key] == original[key], "entire original source/tool/resource contract: " + key)
    need(all(contract["fixed_inputs"].get(path) == value
             for path, value in original["fixed_inputs"].items()),
         "every original fixed source remains admitted")
    need(contract["functions"] == 2877 and contract["units"] == 55
         and contract["expected_application_compiler_linker_children"] == 112
         and contract["native_tool_timeout_seconds"] == 120
         and contract["outer_phase_timeout_seconds"] == 1800
         and contract["original_toolchain_phase_timeout_seconds"] == 600
         and contract["parent_candidate"] == original["candidate"],
         "new complete population with every original process budget and whole parent source")
    runner_path = relative(contract["original_runner"])
    runner_raw = read(runner_path)[0]
    need(identity(runner_raw) == contract["fixed_inputs"][contract["original_runner"]]
         and runner_path == path.with_name("cold.py"),
         "the complete original parent runner beside its fixed source contract")
    parent = module(runner_path, "typed_triangle_complete_original2817_cold")
    need(parent.ROOT == ROOT and parent.HERE == path.parent,
         "actual original parent module uses the unchanged physical repository roots")
    inherited = parent.original_contract(original)
    need(read(runner_path)[0] == runner_raw and read(path)[0] == original_raw,
         "whole parent contract and runner unchanged through their original ancestry gate")
    return inherited


def bind_composed(directory, contract):
    check_raw = read(directory / "source-check.json")[0]
    checked = decode(check_raw)
    composed = directory / "composed"
    proof_raw = read(composed / "source-admission.json")[0]
    proof = decode(proof_raw)
    need(checked["schema"] == contract["checker_result"]["schema"]
         and checked["status"] == contract["checker_result"]["status"]
         and checked["profile"] == "scoped-main-typed-triangle-source-only"
         and checked["functions"] == contract["functions"] == 2877
         and checked["source_only"] is True and checked["compiler_executed"] is False
         and checked["native_executed"] is False and checked["runtime_qualified"] is False
         and checked["functional_models_complete"] is False
         and checked["functional_qualification"] is False
         and checked["old_numerical_qualification_transferred"] is False
         and checked["full_pytorch_rewrite_complete"] is False
         and checked["public_qualification"] == "HOLD"
         and checked["entire_original_parent_source_gate_executed"] is True
         and checked["entire_original_parent_constructor_proof_equal"] is True,
         "actual complete typed source-check outcome and honest execution scope")
    need(checked["input_paths"] == dict(main=str(relative(contract["source"])),
                                       donor=str(relative(contract["donor"])))
         and checked["complete_inputs"] == {
             str(relative(path)): expected for path, expected in contract["checker_inputs"].items()}
         and checked["actual_checker"] == dict(path=str(relative(contract["checker"])),
             source=contract["fixed_inputs"][contract["checker"]]),
         "entire actual checker input census and physical running module identity")
    for path, expected in checked["complete_inputs"].items():
        need(identity(read(Path(path))[0]) == expected,
             "every complete independently checked source is still fixed")
    additions = {"input_paths", "complete_source_copies", "complete_candidate_path", "producer",
                 "complete_partition_manifest", "complete_partition_files"}
    need(additions <= set(proof)
         and {key: value for key, value in proof.items() if key not in additions}
             == checked["complete_source_admission"],
         "entire independent source checker and actual constructor proof agree")
    need(proof["schema"] == "heptatorch.scoped-main-typed-triangle.source-admission.v1"
         and proof["status"] == "PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_STRUCTURE_ONLY"
         and proof["profile"] == "scoped-main-typed-triangle-source-only"
         and proof["functions"] == contract["functions"] == 2877
         and proof["parent_source"] == checked["parent_source"] == contract["parent_candidate"]
         and proof["source"] == checked["source"] == contract["candidate"]
         and proof["original_source"] == checked["original_source"]
             == contract["fixed_inputs"][contract["source"]]
         and proof["donor_source"] == checked["donor_source"]
             == contract["fixed_inputs"][contract["donor"]]
         and proof["source_only"] is True and proof["compiler_executed"] is False
         and proof["native_executed"] is False and proof["runtime_qualified"] is False
         and proof["functional_models_complete"] is False
         and proof["functional_qualification"] is False
         and proof["old_runtime_qualification_transferred"] is False
         and proof["native_stack_or_object_limits_qualified"] is False
         and proof["candidate_functional_status"] == contract["candidate_functional_status"]
         and proof["public_qualification"] == "HOLD",
         "honest complete main2877 source and scope")
    parent = checked["complete_parent_source_gate"]
    need(parent == proof["complete_parent_source_gate"]
         and parent["schema"] == "heptatorch.scoped-common2778-coexist225.source-check.v1"
         and parent["status"] == "PASS_COMPLETE_MAIN2778_UA225_SOURCE_GATE_ONLY"
         and parent["source"] == contract["parent_candidate"] and parent["functions"] == 2817
         and checked["complete_parent_constructor_admission"] == parent["complete_source_admission"]
         and checked["complete_parent_source_and_workflow_inverses"]
             == proof["complete_parent_source_and_workflow_inverses"]
         and proof["complete_partition"]["original"]
             == parent["complete_source_admission"]["complete_partition"]["current"],
         "the complete original2817 gate, independent constructor and source/workflow inverses are retained")
    code_rows = checked["complete_actual_module_code"]
    actual_producer = [row for row in code_rows
                       if row["path"] == str(relative(contract["composer"]))]
    actual_checker = [row for row in code_rows
                      if row["path"] == str(relative(contract["checker"]))]
    need(len(actual_producer) == len(actual_checker) == 1
         and actual_producer[0] == proof["actual_module_code"]
         and actual_producer[0]["source"] == contract["fixed_inputs"][contract["composer"]]
         and actual_checker[0]["source"] == contract["fixed_inputs"][contract["checker"]]
         and all(row["every_complete_actual_code_object_equal"] is True for row in code_rows),
         "all original complete actual CodeType receipts and exact current producer/checker identities")
    need(proof["input_paths"] == dict(main=str(relative(contract["source"])),
                                     donor=str(relative(contract["donor"])))
         and proof["complete_candidate_path"] == "aggregate.hepta"
         and proof["complete_source_copies"] == contract["composer_outputs"]
         and proof["producer"] == contract["composer_producers"],
         "all exact actual source paths and complete retained source populations")
    files = {}
    for name, expected in contract["composer_outputs"].items():
        raw, fact = read(composed / name)
        need(identity(raw) == expected, "complete generated aggregate copy: " + name)
        files["composed/" + name] = fact
    for name, expected in contract["composer_producers"].items():
        raw, fact = read(composed / "producer" / name)
        need(identity(raw) == expected
             and raw == read(relative(contract["composer"]).parent / name)[0],
             "whole actual producer copied from the pinned current file: " + name)
        files["composed/producer/" + name] = fact
    need(proof["inputs"] == checked["complete_inputs"],
         "every complete producer input exactly matches the independently checked input population")
    for path, expected in proof["inputs"].items():
        raw, _ = read(Path(path))
        need(identity(raw) == expected, "all complete constructor input bytes remain fixed")
        name = str(Path(path).relative_to(ROOT))
        need(contract["fixed_inputs"].get(name) == expected,
             "every complete constructor input is in the new fixed source closure")
    for name in ("source-check.json", "composed/source-admission.json"):
        files[name] = read(directory / name)[1]
    partition = proof["complete_partition"]["current"]
    need(partition["source"] == contract["candidate"] and partition["functions"] == 2877
         and partition["total_units"] == len(partition["units"]) == 55
         and partition["original_limits"] == contract["source_partition_limits"]
         and partition["original_group_limits"] == dict(instructions=3600, blocks=1000, functions=65)
         and partition["compiler_executed"] is False and partition["objects_produced"] is False
         and partition["runtime_qualified"] is False,
         "entire exact source partition and unchanged original native limits")
    independent = checked["complete_independent_source_checks"]
    need(independent["complete_typed_SSA"] == proof["complete_typed_SSA"]
         and independent["complete_current_call_graph"] == proof["complete_current_call_graph"]
         and independent["complete_partition"] == partition,
         "whole independently recomputed typed SSA, complete call graph and partition remain exact")
    manifest_raw, manifest_fact = read(composed / "source" / "manifest.json")
    need(proof["complete_partition_manifest"] == dict(
             path="source/manifest.json", **identity(manifest_raw))
         and decode(manifest_raw) == partition["complete_manifest"],
         "entire constructor-exported partition manifest and its exact CLI identity")
    files["composed/source/manifest.json"] = manifest_fact
    runtime, runtime_fact = read(composed / "source" / "runtime.hepta")
    need(runtime == read(composed / "aggregate.hepta")[0]
         and identity(runtime) == contract["candidate"],
         "entire constructor-exported runtime equals the admitted aggregate")
    files["composed/source/runtime.hepta"] = runtime_fact
    expected_files = []
    for entry, row in zip(partition["complete_manifest"]["units"], partition["units"]):
        name = "source/units/" + row["name"] + ".hepta"
        need(entry["name"] == row["name"]
             and entry["path"] == "units/" + row["name"] + ".hepta"
             and entry["sha256"] == row["source"]["sha256"],
             "exact complete constructor unit names, paths and source identities")
        raw, fact = read(composed / name)
        need(identity(raw) == row["source"], "whole constructor-exported source unit: " + name)
        expected_files.append(dict(path=name, **identity(raw)))
        files["composed/" + name] = fact
    need(len(partition["complete_manifest"]["units"]) == len(expected_files) == 55
         and proof["complete_partition_files"] == expected_files,
         "all55 complete constructor-exported source units and exact ordered CLI identities")
    return proof, dict(complete_source_check=identity(check_raw),
                       complete_source_admission=identity(proof_raw),
                       complete_generated_source_files=files)


def source_commands(output, contract):
    return (
        ("source-check", [sys.executable, "-I", "-S", "-B", str(relative(contract["checker"])),
             "--main", str(relative(contract["source"])), "--donor", str(relative(contract["donor"])),
             "--output", str(output / "source-check.json")]),
        ("compose", [sys.executable, "-I", "-S", "-B", str(relative(contract["composer"])),
             "--main", str(relative(contract["source"])), "--donor", str(relative(contract["donor"])),
             "--output", str(output / "composed")]),
    )


def compose_source(output, contract, report):
    supervisor = module(relative(SUPERVISOR), "typed_triangle_original_source_process_supervisor")
    process_root = output / "processes"
    process_root.mkdir()
    commands = source_commands(output, contract)
    for phase, command in commands:
        directory = process_root / phase
        directory.mkdir()
        receipt = supervisor.execute(command, directory, contract["outer_phase_timeout_seconds"], cwd=ROOT)
        report["supervised_processes"].append(dict(phase=phase, receipt=receipt))
        save(output / "result.json", report)
        check_receipt(receipt, directory)
        need(receipt["argv"] == command and receipt["timeout_seconds"] == 1800,
             "actual full source command and unchanged original supervising budget")
    _, binding = bind_composed(output, contract)
    report.update(binding)
    report.update(status="PASS_COMPLETE_TYPED_MAIN2877_SOURCE_READBACK_ONLY",
                  actual_source_check_processes=1, actual_constructor_processes=1,
                  original_source_recovery_preserved=True)


def check_partition(directory, contract, proof, candidate):
    source = read(directory / "runtime.hepta")[0]
    manifest = decode(read(directory / "manifest.json")[0])
    expected = proof["complete_partition"]["current"]
    need(source == read(candidate)[0] and identity(source) == contract["candidate"]
         and manifest == expected["complete_manifest"]
         and manifest["name"] == contract["partition_name"]
         and len(manifest["units"]) == len(expected["units"]) == 55,
         "entire actual partition manifest and full current aggregate equal admitted source")
    partition_raw, partition_fact = read(directory / "partition.json")
    actual = decode(partition_raw)
    need(actual["schema"] == "heptatorch.complete-runtime-partition.v1"
         and actual["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and actual["compiler_executed"] is False and actual["runtime_executed"] is False
         and actual["original_unit_pins_reproduced"] is False
         and actual["manifest_sha256"] == identity(read(directory / "manifest.json")[0])["sha256"]
         and all(actual[key] == value for key, value in expected["complete_original_source_check"].items()),
         "entire actual partition source-check result")
    expected_inputs = [relative(PARTITION), relative(PARTITION).with_name("build_portable.py"),
                       candidate, relative(RNG), relative(OWNERS)]
    need(set(actual["inputs"]) == {str(path) for path in expected_inputs},
         "all five original actual partition input paths")
    for path in expected_inputs:
        need(identity(read(path)[0])["sha256"] == actual["inputs"][str(path)],
             "every whole actual partition input remains unchanged")
    facts = {"runtime.hepta": read(directory / "runtime.hepta")[1],
             "manifest.json": read(directory / "manifest.json")[1],
             "partition.json": partition_fact}
    for entry, row in zip(manifest["units"], expected["units"]):
        need(entry["name"] == row["name"] and entry["path"] == "units/" + row["name"] + ".hepta",
             "all exact source unit names, order and paths")
        path = directory / entry["path"]
        raw, fact = read(path)
        need(identity(raw) == row["source"] and identity(raw)["sha256"] == entry["sha256"],
             "all55 complete actual partition source bytes")
        facts[entry["path"]] = fact
    return facts


def check_native(output, contract):
    report = decode(read(output / "build.json")[0])
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["functions"] == report["complete_core_bodies_matched"] == contract["functions"]
         and report["units_planned"] == len(report["units"]) == contract["units"]
         and report["compiler_sha256"] == contract["compiler"]["sha256"]
         and report["linker_sha256"] == contract["linker"]["sha256"]
         and report["source_sha256"] == contract["candidate"]["sha256"]
         and report["limits"] == contract["limits"] and report["link_exit"] == 0
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["result_executable_executed"] is False
         and report["runtime_qualified"] is False and report["torch_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "complete original native build outcome and unchanged limits")
    need(report["stack"]["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"],
         "actual complete native stack budget")
    image, image_fact = read(output / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"]),
         "whole actual produced executable")
    units = report["units"]
    need([row["name"] for row in report["processes"]] == [row["name"] for row in units] + ["link"],
         "all original compiler children and final linker retained")
    files = {}
    for row in units:
        name = row["name"]
        source, _ = read(output / (name + ".hepta"))
        obj, fact = read(output / (name + ".o"))
        need(identity(source)["sha256"] == row["source_sha256"]
             and identity(obj) == dict(bytes=row["object_bytes"], sha256=row["object_sha256"])
             and row["compiler_exit"] == 0 and row["compiler_stderr_bytes"] == 0,
             "entire actual unit source and object")
        files[name] = fact
    for row in report["processes"]:
        name = row["name"]
        payload = read(output / ("link.request.bin" if name == "link" else name + ".hepta"))[0]
        stdout = image if name == "link" else read(output / (name + ".o"))[0]
        stderr = read(output / (name + ".stderr"))[0]
        need(row["started"] is True and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and not row.get("timed_out", False)
             and identity(payload) == dict(bytes=row["input_bytes"], sha256=row["input_sha256"])
             and identity(stdout) == dict(bytes=row["stdout_bytes"], sha256=row["stdout_sha256"])
             and identity(stderr) == dict(bytes=row["stderr_bytes"], sha256=row["stderr_sha256"])
             and len(stderr) == 0, "complete native process payload and both EOF streams")
    for name, expected in report["inputs"].items():
        raw, _ = read(Path(name))
        need(identity(raw) == expected, "all original native inputs remain byte-identical")
    return report, dict(executable=image_fact, objects=files)


def native_pair(output, contract, compiler, linker, report):
    need(compiler is not None and linker is not None, "fresh fixed compiler and linker paths required")
    for path, expected in ((compiler, contract["compiler"]), (linker, contract["linker"])):
        raw, _ = read(path)
        need(identity(raw) == expected, "whole fresh pinned native tool")
    root = output.parent
    admission = root / "admission"
    admitted_raw, admitted_fact = read(admission / "result.json")
    admitted = decode(admitted_raw)
    need(admitted["schema"] == "heptatorch.scoped-main-typed-triangle.double-cold.v1"
         and admitted["phase"] == "source"
         and admitted["status"] == "PASS_COMPLETE_TYPED_MAIN2877_SOURCE_READBACK_ONLY"
         and admitted["all_fixed_inputs_unchanged"] is True
         and admitted["complete_fixed_inputs"] == inputs(contract),
         "complete same-filesystem successful source phase before cold compilation")
    expected_source_commands = source_commands(admission, contract)
    need(len(admitted["supervised_processes"]) == len(expected_source_commands) == 2,
         "one actual complete checker and one actual complete constructor")
    for item, (phase, command) in zip(admitted["supervised_processes"], expected_source_commands):
        need(set(item) == {"phase", "receipt"} and item["phase"] == phase
             and item["receipt"]["argv"] == command
             and item["receipt"]["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
             "entire original source command and unchanged timeout")
        check_receipt(item["receipt"], admission / "processes" / phase)
    proof, source_binding = bind_composed(admission, contract)
    need(all(admitted[key] == value for key, value in source_binding.items()),
         "every complete generated source file remains the admitted physical file")
    candidate = admission / "composed" / "aggregate.hepta"
    report["complete_source_phase"] = dict(report=identity(admitted_raw), binding=source_binding,
                                           supervised_processes=admitted["supervised_processes"])
    for name, expected in (("toolchain", "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
                           ("linker32", "PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"),
                           ("linker16", "PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY")):
        tool_report = decode(read(root / name / "build.json")[0])
        need(tool_report["status"] == expected and tool_report["all_inputs_unchanged"] is True,
             "actual successful fixed toolchain stage: " + name)
    supervisor = module(relative(SUPERVISOR), "common2778_original_process_supervisor")
    process_root = output / "processes"
    process_root.mkdir()
    snapshots = {}
    reports = {}
    partitions = {}
    for side in ("a", "b"):
        source = output / side / "source"
        native = output / side / "native"
        commands = (
            ("partition", [sys.executable, "-I", "-S", "-B", str(relative(PARTITION)),
                "--runtime", str(candidate), "--rng", str(relative(RNG)),
                "--owners", str(relative(OWNERS)), "--name", contract["partition_name"],
                "--prefix", contract["partition_prefix"], "--output", str(source)]),
            ("native", [sys.executable, "-I", "-S", "-B", str(relative(BUILDER)),
                "--manifest", str(source / "manifest.json"), "--source-root", str(source),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(native)]),
        )
        for phase, command in commands:
            directory = process_root / (side + "-" + phase)
            directory.mkdir()
            receipt = supervisor.execute(command, directory, contract["outer_phase_timeout_seconds"], cwd=ROOT)
            report["supervised_processes"].append(dict(side=side, phase=phase, receipt=receipt))
            save(output / "result.json", report)
            check_receipt(receipt, directory)
            need(receipt["argv"] == command
                 and receipt["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
                 "actual cold command and unchanged source/native phase timeout")
            if phase == "partition":
                partitions[side] = check_partition(source, contract, proof, candidate)
        reports[side], snapshots[side] = check_native(native, contract)
        need(reports[side]["profile"] == contract["partition_name"]
             and reports[side]["manifest_sha256"] == identity(read(source / "manifest.json")[0])["sha256"]
             and all(reports[side][key] == value for key, value in
                     proof["complete_partition"]["current"]["complete_original_source_check"].items()),
             "full actual native source admission equals the source-checked current partition")
        need(check_partition(source, contract, proof, candidate) == partitions[side],
             "all complete partition physical files unchanged through native compilation")
    left, right = reports["a"], reports["b"]
    for field in ("units", "source_sha256", "functions", "blocks", "instructions", "units_planned",
                  "complete_core_bodies_matched", "global_exports", "module_dependencies", "limits",
                  "native_sha256", "native_bytes", "stack", "linker_image16_derivation"):
        need(left[field] == right[field], "complete deterministic cold report field: " + field)
    compared = []
    names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]
    names += [row["name"] + suffix for row in left["units"] for suffix in (".hepta", ".o")]
    for name in names:
        a, fa = read(output / "a/native" / name)
        b, fb = read(output / "b/native" / name)
        need(a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])
             != (fb["stat"]["st_dev"], fb["stat"]["st_ino"]),
             "all independently produced cold bytes and distinct files: " + name)
        compared.append(dict(path=name, identity=identity(a), distinct_inodes=True))
    for side in ("a", "b"):
        check_native(output / side / "native", contract)
    need(read(admission / "result.json") == (admitted_raw, admitted_fact)
         and bind_composed(admission, contract) == (proof, source_binding),
         "whole source-phase report and every generated source unchanged after both cold builds")
    total = sum(len(value["processes"]) for value in reports.values())
    need(total == contract["expected_application_compiler_linker_children"] == 112,
         "complete two-cold compiler/linker process count")
    report.update(status="PASS_EXACT_TYPED_MAIN2877_DOUBLE_COLD_BUILD_ONLY",
                  native=dict(bytes=left["native_bytes"], sha256=left["native_sha256"]),
                  source=contract["candidate"],
                  functions=2877, units_per_cold=55, independently_produced_objects=110,
                  complete_partition_files=partitions,
                  application_compiler_linker_children=total, stack=left["stack"],
                  complete_compared_files=compared, physical_build_files=snapshots,
                  original_build_reports={side: identity(read(output / side / "native/build.json")[0])
                                          for side in ("a", "b")},
                  native_tools_executed=True, application_executed=False,
                  Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def custody(output, root, report):
    helper = module(relative("tools/current_runtime/linker_image16_v1/build.py"),
                    "common2778_original_input_snapshot")
    rows, missing = {}, []
    for name in ("toolchain", "linker32", "linker16"):
        source = root / name / "build.json"
        if not source.exists():
            missing.append(str(source))
            continue
        original, fact = read(source)
        document = decode(original)
        need(isinstance(document.get("inputs"), dict), "complete original attempted input table")
        destination = output / name
        destination.mkdir()
        (destination / "build.json").write_bytes(original)
        helper.snapshot_inputs(destination)
        copied = decode(read(destination / "build.json")[0])
        need(set(copied) == set(document) | {"complete_input_snapshots"},
             "derived custody adds only whole input snapshots")
        for key, value in document.items():
            if key != "complete_input_snapshots":
                need(copied[key] == value, "original attempted build report preserved")
        snapshots = copied["complete_input_snapshots"]
        need(set(snapshots) == set(document["inputs"]), "every attempted native-tool input retained")
        for path, expected in snapshots.items():
            raw, actual = read(destination / expected["path"])
            need(identity(raw) == dict(bytes=expected["bytes"], sha256=expected["sha256"])
                 and actual["mode"] == 0o400, "whole readonly snapshot payload")
        need(read(source) == (original, fact), "original build report never modified")
        rows[name] = dict(original=identity(original), source=str(source),
                          attempted_inputs=len(snapshots), copied_report=identity(read(destination / "build.json")[0]))
    report.update(status="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY",
                  original_reports=rows, missing_original_reports=missing,
                  earlier_failure_conclusions_changed=False, qualification="transport-only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("source", "native", "custody"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--toolchain-root", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B and assertions")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.double-cold.v1", phase=args.phase,
                  status="FAIL_EXACT_TYPED_MAIN2877_DOUBLE_COLD", supervised_processes=[],
                  application_executed=False, Torch_executed=False, runtime_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        contract = decode(read(CONTRACT)[0])
        need(contract["schema"] == "heptatorch.scoped-main-typed-triangle.double-cold.source-contract.v1",
             "exact complete source contract")
        before = inputs(contract)
        report["complete_fixed_inputs"] = before
        report["complete_receiving_source_derivations"] = source_derivations()
        inherited_contract = original_contract(contract)
        save(output / "result.json", report)
        if args.phase == "custody":
            need(args.toolchain_root is not None, "toolchain root for complete attempted-input custody")
            custody(output, args.toolchain_root.resolve(strict=True), report)
        else:
            report["original_source_recovery"] = provenance(inherited_contract)
            if args.phase == "source":
                compose_source(output, contract, report)
            else:
                native_pair(output, contract, args.compiler, args.linker, report)
        need(inputs(contract) == before, "every fixed source and tool unchanged after complete phase")
        report["all_fixed_inputs_unchanged"] = True
        save(output / "result.json", report)
        print(json.dumps({key: report[key] for key in
                          ("schema", "phase", "status", "application_executed",
                           "Torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status="FAIL_EXACT_TYPED_MAIN2877_DOUBLE_COLD",
                      error_type=type(error).__name__, error=str(error))
        (output / "failure.txt").write_text(traceback.format_exc())
        save(output / "result.json", report)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
