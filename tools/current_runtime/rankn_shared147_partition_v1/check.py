#!/usr/bin/env python3
"""Execute exact3391 composition and whole-runtime source partition."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types
import zlib

CONFIG = json.loads(r'''{"namespace":"tools/current_runtime/rankn_shared147_partition_v1","component":"tools/current_runtime/rankn_shared147_query_v1","parent":{"bytes":11114946,"sha256":"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"},"candidate":{"bytes":11117245,"sha256":"78c473c0f8fc83999300e5925130d80d4b9c9c5393bb17838b7edad0568c7373"},"parent_parts":[{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-0.hepta","bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-1.hepta","bytes":2778737,"sha256":"0cba93ec5848565622c945de6e22d27887d06d6c9811f9d833b2fb5199e1fbac"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-2.hepta","bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"path":"reports/rankn_f32_retain3379_v1/current-source-v1/aggregate.part-3.hepta","bytes":2778737,"sha256":"abb70bafc5d8bbaae4dcbbbb48ab1f9cf56b583378b782a48c1b8d76d7fd9576"}],"candidate_parts":[{"path":"reports/rankn_shared147_query_v1/source-v1/aggregate.part-0.hepta","bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"path":"reports/rankn_shared147_query_v1/source-v1/aggregate.part-1.hepta","bytes":2778764,"sha256":"7812524106edfb9e00d42fbecc49204b4ba5f1e833d7ea86f4f95e52745deba7"},{"path":"reports/rankn_shared147_query_v1/source-v1/aggregate.part-2.hepta","bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"path":"reports/rankn_shared147_query_v1/source-v1/aggregate.part-3.hepta","bytes":2781009,"sha256":"e02e99ac208997ef5677a1deb8faf7c8a88a2144fcd47e9b358de5ed9cfbcab0"}],"new_component_files":[{"path":"tools/current_runtime/rankn_shared147_partition_v1/partition_portable.py","bytes":7662,"sha256":"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"},{"path":"tools/current_runtime/rankn_shared147_partition_v1/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/rankn_shared147_partition_v1/original_partition_portable.py","bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},{"path":"tools/current_runtime/rankn_shared147_partition_v1/complete-plan.json","bytes":1827137,"sha256":"c511255a8b1d21502e7e282865bdc8aa3aa3b72724bf53820c5f96db7e56993b"},{"path":"tools/current_runtime/rankn_shared147_partition_v1/partition-derivation.json","bytes":19989,"sha256":"89e1d906e482874aabbb6d722c258a1c37128aa2de767f167725278b96c88d26"},{"path":"tools/current_runtime/rankn_shared147_partition_v1/plan.js","bytes":9518,"sha256":"285465785fef7c8d64f57600d8dc79ceda28459cbda54cb30379e478e05948d9"}],"existing_inputs":[{"path":"tools/current_runtime/rankn_shared147_query_v1/compose.py","bytes":6399,"sha256":"a4ac8bc51d5892ff9f637392db2d399516700c86ba0af5dc76f34cacf6c8c9ef"},{"path":"tools/current_runtime/rankn_shared147_query_v1/helper.hepta","bytes":2272,"sha256":"f1ab963fa9eeb11d67e5be61a4dd06b75ad096503e4c2aed0b57f4c333c4ca94"},{"path":"tools/current_runtime/rankn_shared147_query_v1/rankn_command.hepta","bytes":14128,"sha256":"cdef77e80403258a77dd6e3bbb46b07c8e24a41f3f067e63bce8cd9590af5bdb"},{"path":"tools/current_runtime/source/units/rng03.hepta","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"path":"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}],"original_limits":{"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096},"original_old_units":65,"expected_new_units":62,"prefix":"shared147_3391_v1","profile":"current3391-shared147-complete-public-v1"}''')

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(st):
    return {name: getattr(st, name) for name in FIELDS}


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link whole file: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(physical(opened) == physical(before), "opened input identity")
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "whole input stable during read")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed input pin: " + str(path))
    return raw, physical(after)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path)[0] == raw, "whole newly written file readback")
    return pin(raw)



def invoke(argv, evidence):
    evidence.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", *map(str, argv)]
    timed_out = False
    try:
        result = subprocess.run(argv, cwd=evidence, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600,
            env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TZ": "UTC"}, check=False)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = None, exc.stdout or b"", exc.stderr or b""
        timed_out = True
    record = dict(argv=argv, cwd=str(evidence), started=True, exit_code=code,
        timed_out=timed_out, stdout_EOF=not timed_out, stderr_EOF=not timed_out,
        timeout_seconds=600, complete_stdout=write(evidence / "stdout.bin", stdout),
        complete_stderr=write(evidence / "stderr.bin", stderr))
    write(evidence / "process.json", encode(record))
    return record, stdout, stderr


def original_module(root, relative, inputs):
    value = types.ModuleType("current3391_" + relative.replace("/", "_").replace(".", "_").replace("-", "_"))
    value.__file__ = str(root / relative)
    exec(compile(inputs[relative], value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def check_inverse(inputs, ns, derivation):
    old = inputs[ns + "/original_partition_portable.py"]
    new = inputs[ns + "/partition_portable.py"]
    need(pin(old) == derivation["original"] and pin(new) == derivation["current"]
         and old.decode("ascii") == derivation["complete_original_source"]
         and new.decode("ascii") == derivation["complete_derived_source"], "entire partitioner sources")
    e = derivation["edit"]
    before, after, at = e["before"].encode("ascii"), e["after"].encode("ascii"), e["at"]
    need(old.count(before) == new.count(after) == 1 and old[at:at + len(before)] == before
         and new[at:at + len(after)] == after, "unique whole partitioning block")
    need(old.replace(before, after, 1) == new == old[:at] + after + old[at + len(before):],
         "whole global and coordinate forward")
    need(new.replace(after, before, 1) == old == new[:at] + before + new[at + len(after):],
         "whole global and coordinate inverse")
    return dict(original=pin(old), current=pin(new), one_grouping_block_changed=True,
                whole_global_and_coordinate_forwards=True, whole_global_and_coordinate_inverses=True)


def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with assertions required")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    ns = CONFIG["namespace"]
    rows = CONFIG["parent_parts"] + CONFIG["candidate_parts"] + CONFIG["new_component_files"] + CONFIG["existing_inputs"]
    need(len(rows) == len({r["path"] for r in rows}) == 22, "exact22 fixed inputs")
    inputs, before = {}, {}
    for row in rows:
        path = root / row["path"]
        need(path.resolve(strict=True) == path and path.is_relative_to(root), "canonical whole input")
        raw, facts = whole(path, dict(bytes=row["bytes"], sha256=row["sha256"]))
        inputs[row["path"]], before[row["path"]] = raw, facts
        if row["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    own_raw, own_before = whole(Path(__file__).resolve(strict=True))
    write(output / "complete-input-identities.json", encode({
        name: dict(identity=pin(raw), physical={k: str(v) for k, v in before[name].items()})
        for name, raw in inputs.items()}))
    parent = b"".join(inputs[r["path"]] for r in CONFIG["parent_parts"])
    expected = b"".join(inputs[r["path"]] for r in CONFIG["candidate_parts"])
    need(pin(parent) == CONFIG["parent"] and pin(expected) == CONFIG["candidate"], "both whole published sources")
    plan = document(inputs[ns + "/complete-plan.json"])
    inverse = check_inverse(inputs, ns, document(inputs[ns + "/partition-derivation.json"]))
    need(plan["source"] == CONFIG["candidate"] and plan["complete_function_count"] == 3391
         and plan["units_planned"] == 62 and plan["original_contiguous_grouping"]["units"] == 65, "exact source plan")
    runtime, composition_path = output / "composed.hepta", output / "literal-composition.json"
    composed_process, _, stderr = invoke([root / CONFIG["component"] / "compose.py", "--root", root,
        "--output", runtime, "--report", composition_path], output / "process-compose")
    need(composed_process["exit_code"] == 0 and not composed_process["timed_out"] and not stderr,
         "actual production composer")
    composed = whole(runtime, CONFIG["candidate"])[0]
    need(composed == expected, "all actual output bytes equal published parts")
    composition = document(whole(composition_path)[0])
    need(composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["parent"] == CONFIG["parent"] and composition["candidate"] == CONFIG["candidate"]
         and composition["functions"] == 3391 and composition["original_functions"] == 3390
         and composition["changed"] == ["rankn_command"] and composition["added"] == ["ranknshared147_query_lookup"]
         and composition["whole_global_and_coordinate_inverses"] is True and composition["all_inputs_unchanged"] is True,
         "actual composition proof")
    builder = original_module(root, ns + "/build_portable.py", inputs)
    basis = "tools/current_runtime/rankn_f32_retain3379_v1/"
    structure = original_module(root, basis + "basis-source-checker.py", inputs)
    calls = original_module(root, basis + "basis-call-checker.py", inputs)
    slots = original_module(root, basis + "basis-ssa-slot-checker.py", inputs)
    need(builder.LIMITS == CONFIG["original_limits"] and slots.LIMIT == 2047, "original full budgets")
    old_parse, current_parse = builder.parse_source(parent), builder.parse_source(composed)
    old, current = old_parse["definitions"], current_parse["definitions"]
    need(len(old) == 3390 and len(current) == 3391
         and [n for n in old if old[n] != current[n]] == ["rankn_command"]
         and set(current) - set(old) == {"ranknshared147_query_lookup"}, "all3389 unchanged original bodies")
    need(all(old_parse["signatures"][n] == current_parse["signatures"][n] for n in old), "all original ABIs")
    high = {}
    for name, raw in current.items():
        structure.check_function(name, raw)
        high[name] = slots.highest_slot(raw)
        need(high[name] <= 2047, "original per-function SSA slot bound")
    external = calls.check_calls({n: raw.decode("ascii") for n, raw in old.items()},
                                 {n: raw.decode("ascii") for n, raw in current.items()})
    source_gate = dict(functions=3391, unchanged_original_bodies=3389, changed=["rankn_command"],
        added=["ranknshared147_query_lookup"], all_original_ABIs_unchanged=True,
        all_original_block_and_SSA_checks=True, maximum_highest_ssa_slot=max(high.values()),
        ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external)
    write(output / "original-source-gates.json", encode(source_gate))

    shared = ["--runtime", runtime, "--rng", root / "tools/current_runtime/source/units/rng03.hepta",
        "--owners", root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
        "--name", CONFIG["profile"], "--prefix", CONFIG["prefix"]]
    old_output = output / "original65"
    old_process, _, old_stderr = invoke([root / ns / "original_partition_portable.py", *shared,
        "--output", old_output], output / "process-original65")
    need(old_process["exit_code"] not in (None, 0) and not old_process["timed_out"]
         and old_stderr.endswith(b"ValueError: invalid unit count\n")
         and not (old_output / "partition.json").exists(), "original65 refused by unchanged64-object gate")
    old_manifest = document(whole(old_output / "manifest.json")[0])
    need(len(old_manifest["units"]) == 65 and old_manifest["runtime"] == plan["manifest"]["runtime"],
         "all65 original units emitted before original refusal")
    old_receipts = []
    for entry, wanted in zip(old_manifest["units"], plan["original_contiguous_grouping"]["complete_unit_identities"]):
        need(entry["name"] == wanted["name"] and entry["path"] == "units/" + wanted["name"] + ".hepta"
             and entry["sha256"] == wanted["sha256"], "all original unit manifest records")
        raw = whole(old_output / entry["path"], dict(bytes=wanted["bytes"], sha256=wanted["sha256"]))[0]
        old_receipts.append(dict(name=entry["name"], identity=pin(raw)))
    packed = output / "packed62"
    packed_process, _, packed_stderr = invoke([root / ns / "partition_portable.py", *shared,
        "--output", packed], output / "process-packed62")
    need(packed_process["exit_code"] == 0 and not packed_process["timed_out"] and not packed_stderr,
         "actual packed Python partition and complete source gates")
    manifest_raw = whole(packed / "manifest.json", plan["manifest_identity"])[0]
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and document(manifest_raw) == plan["manifest"],
         "entire actual manifest equals independent complete plan")
    unit_receipts = []
    for wanted in plan["unit_roster"]:
        raw = whole(packed / wanted["path"], wanted["source"])[0]
        parsed = builder.parse_source(raw, unit=True)
        imports = {n: [[v.decode("ascii") for v in part] for part in signature]
                   for n, signature in parsed["imports"].items()}
        actual = dict(name=wanted["name"], path=wanted["path"], source=pin(raw),
            functions=parsed["functions"], signatures=len(parsed["signatures"]), blocks=parsed["blocks"],
            instructions=parsed["instructions"], exports=parsed["exports"], imports=imports,
            complete_defined_function_order=list(parsed["definitions"]))
        need(actual == wanted, "every whole unit, complete ABI and original function order")
        unit_receipts.append(dict(name=wanted["name"], source=pin(raw),
                                  functions=parsed["functions"], signatures=len(parsed["signatures"])))
    partition = document(whole(packed / "partition.json")[0])
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["source_sha256"] == CONFIG["candidate"]["sha256"]
         and partition["functions"] == 3391 and partition["units_planned"] == 62
         and partition["complete_core_bodies_matched"] == 3391 and partition["global_exports"] == 3402
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "actual whole-body/import/provider/module-DAG original source predicates")
    checked = output / "independent-source-check"
    check_process, _, check_stderr = invoke([root / ns / "build_portable.py",
        "--manifest", packed / "manifest.json", "--source-root", packed, "--check-only",
        "--output", checked], output / "process-independent-source-check")
    need(check_process["exit_code"] == 0 and not check_process["timed_out"] and not check_stderr,
         "independent unchanged builder check-only entrypoint")
    checked_report = document(whole(checked / "build.json")[0])
    need(checked_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and checked_report["functions"] == 3391 and checked_report["units_planned"] == 62
         and checked_report["complete_core_bodies_matched"] == 3391 and checked_report["global_exports"] == 3402
         and checked_report["module_dependencies"] == plan["module_dependencies"]
         and checked_report["limits"] == CONFIG["original_limits"]
         and checked_report["processes"] == [] and checked_report["units"] == []
         and checked_report["all_inputs_unchanged"] is True
         and checked_report["result_executable_executed"] is False and checked_report["torch_executed"] is False,
         "complete independent source check without native children")
    need(len(old_receipts) == 65 and len(unit_receipts) == 62
         and sum(r["functions"] for r in unit_receipts) == 3419, "all original and new units")
    for relative, raw in inputs.items():
        actual, facts = whole(root / relative, pin(raw))
        need(actual == raw and facts == before[relative], "every original input unchanged")
    own_after, own_facts = whole(Path(__file__).resolve(strict=True))
    need(own_after == own_raw and own_facts == own_before and whole(runtime)[0] == expected,
         "complete check runner and composed runtime unchanged")
    result = dict(schema="heptatorch.current3391.original-python-composition-and-partition.v1",
        status="PASS_ACTUAL_PYTHON3391_COMPOSITION_AND62_UNIT_SOURCE_PARTITION",
        source=pin(composed), parent=pin(parent), source_functions=3391,
        original_whole_grouping_inverse=inverse, complete_actual_composition=composition,
        complete_original_source_gates=source_gate, production_composer_process=composed_process,
        original65_refusal=dict(process=old_process, expected_error="ValueError: invalid unit count",
                               complete_emitted_units=old_receipts, original_object_limit=64),
        actual62_partition=dict(process=packed_process, complete_original_report=partition,
                                manifest=pin(manifest_raw), complete_units=unit_receipts),
        independent_source_check=dict(process=check_process, complete_original_report=checked_report),
        complete_fixed_inputs=22, all_complete_inputs_unchanged=True, original_Python_executed=True,
        all3391_original_block_SSA_and_call_gates_executed=True, original_object_limit=64,
        total_native_defined_functions=3419, global_exports=3402, compiler_executed=False,
        linker_executed=False, native_executed=False, Torch_executed=False,
        native_or_numerical_qualification=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    write(output / "result.json", encode(result))
    print(json.dumps(dict(status=result["status"], source=result["source"],
                          units=62, original65_refused=True, native_executed=False), sort_keys=True), flush=True)


def emit_complete_reports(output):
    names = ["result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
             "complete-input-identities.json", "original65/manifest.json", "packed62/manifest.json",
             "packed62/partition.json", "independent-source-check/build.json"]
    for phase in ["compose", "original65", "packed62", "independent-source-check"]:
        names.extend("process-" + phase + "/" + name for name in ["process.json", "stdout.bin", "stderr.bin"])
    rows, total = [], 0
    for name in names:
        path = output / name
        if not path.exists():
            continue
        raw = whole(path)[0]
        need(len(raw) <= 1048576, "bounded whole source proof")
        compressed = zlib.compress(raw, 9)
        need(zlib.decompress(compressed) == raw, "whole compressed report roundtrip")
        encoded = base64.b64encode(compressed).decode("ascii")
        count = (len(encoded) + 16383) // 16384
        total += len(encoded)
        need(total <= 4194304, "complete inline proof bound")
        for index in range(count):
            chunk = encoded[index * 16384:(index + 1) * 16384]
            print(json.dumps(dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",
                original_member="current3391-source/" + name, role="current3391-complete-source-proof",
                complete_identity=pin(raw), compressed_identity=pin(compressed), encoding="base64-zlib",
                chunk_index=index, chunk_count=count, text_offset=index * 16384,
                chunk_text_sha256=hashlib.sha256(chunk.encode("ascii")).hexdigest(),
                complete_zlib_EOF_and_byte_roundtrip=True, encoded=chunk), sort_keys=True), flush=True)
        rows.append(dict(path=name, identity=pin(raw), compressed_identity=pin(compressed),
                         chunks=count, encoded_characters=len(encoded)))
    print(json.dumps(dict(status="COMPLETE_CURRENT3391_SOURCE_PROOF_EXPORT", streams=rows,
        complete_encoded_characters=total, native_executed=False, Torch_executed=False,
        public_qualification="HOLD"), sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException:
        if args.output.is_dir() and not (args.output / "failure.json").exists():
            write(args.output / "failure.json", encode(dict(status="FAIL", traceback=traceback.format_exc(),
                native_executed=False, Torch_executed=False, public_qualification="HOLD")))
        raise
    finally:
        if args.output.is_dir():
            emit_complete_reports(args.output)


if __name__ == "__main__":
    main()
