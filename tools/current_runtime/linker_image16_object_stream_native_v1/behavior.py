"""Execute the finite boundary corpus on old and two independently built new linkers."""
import argparse
from collections import Counter
from pathlib import Path
import resource
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C
import cases as F


def object_receipt(source, raw, original_inspector):
    C.need(raw[:16] == b"\x7fELF\x02\x01\x01" + bytes(9) and len(raw) <= 1 << 20,
           "complete fixed-compiler bounded ELF64 little-endian object")
    header = struct.unpack_from("<HHIQQQIHHHHHH", raw, 16)
    C.need(header[:3] == (1, 62, 1) and header[7] == 64
           and header[10] == 64 and header[11] == 9 and header[12] == 4,
           "complete canonical ET_REL header and nine-section layout")
    at = header[5]
    C.need(at >= 64 and at + 9 * 64 == len(raw), "entire section table and object EOF")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, at + i * 64) for i in range(9)]
    for row in sections:
        C.need(row[4] <= len(raw) and row[5] <= len(raw) - row[4],
               "entire bounded compiler-emitted section extent")
    text, symbols, strings, rel = sections[1], sections[2], sections[3], sections[6]
    C.need(text[1] == 1 and symbols[1] == 2 and symbols[6] == 3 and symbols[9] == 24
           and strings[1] == 3 and rel[1] == 4 and rel[6:8] == (2, 1) and rel[9] == 24
           and rel[5] % 24 == symbols[5] % 24 == 0,
           "canonical complete symbol and RELA sections")
    metrics = F.source_metrics(source)
    observed, intervals = [], []
    for cursor in range(rel[4], rel[4] + rel[5], 24):
        offset, info, addend = struct.unpack_from("<QQq", raw, cursor)
        symbol, kind = info >> 32, info & 0xffffffff
        C.need(kind == 4 and addend == -4 and 0 < symbol < symbols[5] // 24
               and 1 <= offset <= text[5] - 4, "whole compiler-authored external PLT32 relocation")
        name_at, flags, other, section, value, size = struct.unpack_from(
            "<IBBHQQ", raw, symbols[4] + symbol * 24)
        C.need(flags == 18 and other == section == value == size == 0
               and name_at < strings[5], "ordinary undefined global function symbol")
        begin, end = strings[4] + name_at, strings[4] + strings[5]
        terminator = raw.find(b"\0", begin, end)
        C.need(terminator >= begin, "full bounded original symbol name")
        name = raw[begin:terminator].decode("ascii")
        C.need(name in metrics["imports"] and raw[text[4] + offset - 1] == 0xe8
               and raw[text[4] + offset:text[4] + offset + 4] == bytes(4),
               "original compiler call opcode and its unmodified zero relocation operand")
        intervals.append((offset, offset + 4))
        observed.append(dict(offset=offset, width=4, type=kind, symbol=symbol, name=name, addend=addend))
    ordered = sorted(intervals)
    C.need(all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])),
           "all actual ordinary per-object relocation ranges are disjoint")
    wanted = Counter(name.decode() for name in F.CALL.findall(source)
                     if name.decode() in metrics["imports"])
    C.need(Counter(row["name"] for row in observed) == wanted
           and len(observed) == metrics["external_call_sites"] <= 8192,
           "every actual ELF relocation corresponds to one exact original source external call")
    inspected = original_inspector.inspect(source, raw)
    return dict(schema="heptatorch.streamed-linker.actual-compiler-object.v1",
                source=C.identity(source), object=C.identity(raw), source_metrics=metrics,
                complete_original_stack_and_call_inspection=inspected,
                complete_external_relocations=observed, relocation_count=len(observed),
                object_bytes_authored_or_modified_by_host=False)


def run_native(output, label, tool, payload, maximum, application=False):
    directory = output / "processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    with (directory / "stdin.bin").open("xb") as stream:
        stream.write(payload)
    before, physical_before = C.read(tool)
    receipt = dict(label=label, ordinal=len(list((output / "processes").iterdir())),
                   argv=[str(tool)], cwd=str(output), tool=C.identity(before),
                   tool_physical_before=physical_before, stdin=C.identity(payload),
                   timeout_seconds=120, environment={"PATH": ""}, started=False,
                   stdin_EOF_sent=False, stdout_EOF=False, stderr_EOF=False,
                   timed_out=False, output_truncated=False)
    stdout, stderr, child = b"", b"", None
    start = time.monotonic()
    def application_limits():
        resource.setrlimit(resource.RLIMIT_STACK, (32768, 32768))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        child = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, cwd=output, env={"PATH": ""},
                                 preexec_fn=application_limits if application else None)
        receipt.update(started=True, pid=child.pid)
        try:
            stdout, stderr = child.communicate(payload, timeout=120)
            receipt.update(stdin_EOF_sent=True, stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired:
            receipt["timed_out"] = True
            child.kill()
            stdout, stderr = child.communicate(timeout=10)
            receipt.update(stdout_EOF=True, stderr_EOF=True)
            raise
        receipt["exit_code"] = child.returncode
    except BaseException:
        receipt["error"] = traceback.format_exc()
        raise
    finally:
        if child is not None and child.poll() is None:
            child.kill()
            stdout, stderr = child.communicate(timeout=10)
        if child is not None:
            receipt["exit_code"] = child.returncode
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            with (directory / (name + ".bin")).open("xb") as stream:
                stream.write(raw)
            receipt[name] = C.identity(raw)
        after, physical_after = C.read(tool)
        receipt.update(elapsed_seconds=time.monotonic() - start,
                       tool_physical_after=physical_after,
                       complete_tool_bytes_unchanged=after == before,
                       tool_physical_unchanged=physical_after == physical_before)
        C.save(directory / "receipt.json", receipt)
    C.need(receipt["stdin_EOF_sent"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
           and not receipt["timed_out"] and receipt["complete_tool_bytes_unchanged"]
           and receipt["tool_physical_unchanged"] and len(stdout) <= maximum and not stderr,
           "complete bounded native process, EOF, unchanged tool and empty stderr: " + label)
    return stdout, receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "upstream", "root"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    C.environment()
    cfg = C.config()
    all_before = C.verify(a.baseline, a.upstream)
    root = a.root.resolve(strict=True)
    output = root / "behavior"
    output.mkdir(exist_ok=False)
    report = dict(schema="heptatorch.streamed-linker.actual-finite-native-boundaries.v1",
                  status="FAIL_OR_INCOMPLETE_NATIVE_BOUNDARY_GATE", processes=[], objects={}, cases=[],
                  native_executed=False, Torch_executed=False, hand_authored_ELF_objects=False,
                  original_global_capacity_profile_unchanged=True,
                  per_object32768_native_extreme_executed=False,
                  per_object_extreme_unreachable_with_original_compiler_limits=True,
                  whole_main3727_application_executed=False, full_pytorch_rewrite_complete=False)
    try:
        comparison = C.parse(C.read(root / "cold-comparison.json")[0])
        C.need(comparison["status"] == "PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS",
               "complete actual independent cold-build gate")
        compiler = root / "toolchain/hepta-stack-budget/native/stack-module-compiler"
        C.fixed(compiler, cfg["compiler"])
        tools = {"old": root / "old/generator-session-linker-image16",
                 "cold-a": root / "cold-a/generator-session-linker-object-stream",
                 "cold-b": root / "cold-b/generator-session-linker-object-stream"}
        C.fixed(tools["old"], cfg["old_linker"])
        for label in ("cold-a", "cold-b"):
            C.fixed(tools[label], comparison["candidate_native"])
        inspector = C.load(a.baseline / "tools/stack_budget/inspect_stack.py",
                           cfg["baseline_inputs"]["tools/stack_budget/inspect_stack.py"],
                           "streamed_linker_original_stack_oracle")
        source = F.sources()
        objects, inspections = {}, {}
        for name, raw in source.items():
            source_path = output / (name + ".hepta")
            with source_path.open("xb") as stream:
                stream.write(raw)
            obj, receipt = run_native(output, "compile-" + name, compiler, raw, 1 << 20)
            report["processes"].append(receipt)
            C.need(receipt["exit_code"] == 0, "actual fixed native compiler accepted complete source")
            with (output / (name + ".o")).open("xb") as stream:
                stream.write(obj)
            proof = object_receipt(raw, obj, inspector)
            proof_identity = C.save(output / (name + ".object.json"), proof)
            report["objects"][name] = dict(object=proof["object"], source=proof["source"],
                                           relocation_count=proof["relocation_count"],
                                           complete_report=proof_identity)
            objects[name] = obj
            inspections[name] = proof["complete_original_stack_and_call_inspection"]
        for spec in F.specifications():
            selected = [objects[name] for name in spec["objects"]]
            count = sum(report["objects"][name]["relocation_count"] for name in spec["objects"])
            if "relocation_count" in spec:
                C.need(count == spec["relocation_count"] and len(selected) == 15,
                       "exact native total relocation count from all compiler objects")
            request = F.request(selected, spec.get("trailing_byte", False))
            row = dict(specification=spec, request=C.identity(request), actual_relocations=count,
                       actual_objects=len(selected), linkers={}, comparisons={})
            report["cases"].append(row)
            if spec["candidate_accept"]:
                independent_stack = inspector.longest([inspections[name] for name in spec["objects"]])
                C.need(independent_stack["required_stack_bytes"] <= 8388608
                       and independent_stack["maximum_path_bytes"] <= 8384512,
                       "unchanged complete original source/machine stack-path oracle")
                row["complete_original_independent_stack_path"] = independent_stack
            images = {}
            for label, tool in tools.items():
                wanted = spec["old_accept"] if label == "old" else spec["candidate_accept"]
                raw, receipt = run_native(output, spec["name"] + "-" + label, tool, request, 16 << 20)
                report["processes"].append(receipt)
                report["native_executed"] = True
                C.need(receipt["exit_code"] == (0 if wanted else 2)
                       and (raw.startswith(b"\x7fELF") if wanted else raw == b""),
                       "original complete acceptance or refusal: " + spec["name"] + "/" + label)
                row["linkers"][label] = dict(receipt=receipt, accepted=wanted,
                                            actual_output=C.identity(raw))
                if wanted:
                    image = output / (spec["name"] + "-" + label + ".native")
                    with image.open("xb") as stream:
                        stream.write(raw)
                    image.chmod(0o700)
                    observed, execution = run_native(output, spec["name"] + "-" + label + "-execute",
                                                     image, F.wire(), 96, application=True)
                    report["processes"].append(execution)
                    C.need(execution["exit_code"] == 0 and observed == F.expected(spec["executed_additions"]),
                           "complete two public response frames, ordinary native call arithmetic and normal EOF close")
                    row["linkers"][label]["execution"] = execution
                    row["linkers"][label]["public_response_frames"] = 2
                    images[label] = raw
            if spec["candidate_accept"]:
                C.need(images["cold-a"] == images["cold-b"], "both actual candidate ELFs equal every byte")
                row["comparisons"]["candidate_cold_ELFs_whole_equal"] = True
                if spec["old_accept"]:
                    C.need(images["old"] == images["cold-a"],
                           "complete candidate output exactly preserves the original global-profile ELF")
                    row["comparisons"]["old_and_new_ELFs_whole_equal"] = True
                row["comparisons"]["two_phase_equal_count_gate_required_by_bound_source"] = True
                row["comparisons"]["internal_workspace_counters_directly_observed"] = False
        C.need(len(report["objects"]) == 18 and len(report["cases"]) == 8
               and len(report["processes"]) == 53, "complete finite compile/link/execute population")
        C.need(C.verify(a.baseline, a.upstream) == all_before,
               "all fixed source and physical inputs unchanged after complete execution")
        report.update(status="PASS_FINITE_COMPILER_AUTHORED_OBJECT_STREAMED_NATIVE_GATE",
                      actual_compiler_children=18, actual_linker_children=24,
                      actual_generated_application_children=11, actual_response_frames=22,
                      all_fixed_inputs_unchanged=True,
                      old_inclusive_global32768_observed=True,
                      new_cross_object32769_observed=True,
                      acceptance_scope="Finite fixed-compiler linker-capacity and whole-ELF-equivalence gate only",
                      main3727_qualification="PENDING_SEPARATE_COMPLETE_APPLICATION_NATIVE_GATE")
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        actual = []
        process_root = output / "processes"
        if process_root.exists():
            for path in process_root.glob("*/receipt.json"):
                actual.append(C.parse(C.read(path)[0]))
        actual.sort(key=lambda row: row["ordinal"])
        report["processes"] = actual
        report["native_executed"] = any(row["started"] for row in actual)
        report["generated_application_executed"] = any(row["started"] and row["label"].endswith("-execute") for row in actual)
        report["actual_recorded_child_processes"] = len(actual)
        C.save(output / "result.json", report)
        print(__import__("json").dumps({key: report[key] for key in
              ("status", "native_executed", "Torch_executed", "per_object32768_native_extreme_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
