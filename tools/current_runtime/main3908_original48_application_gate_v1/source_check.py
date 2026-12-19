#!/usr/bin/env python3
"""Bind the complete same-job sources and exercise the real bounded window API."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parents[2] / "tools/current_runtime/main3884_call_forwarders_native_v1"
COMMON = dict(bytes=6306, sha256="39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8")
common_raw = (NATIVE / "common.py").read_bytes()
if dict(bytes=len(common_raw), sha256=hashlib.sha256(common_raw).hexdigest()) != COMMON:
    raise ValueError("whole original native common identity")
C = types.ModuleType("main3908_window_source_common")
C.__file__ = str(NATIVE / "common.py")
exec(compile(common_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need((NATIVE / "common.py").read_bytes() == common_raw, "common unchanged through import")


def run_controls(D):
    checks = []
    def check(ok, reason):
        C.need(ok, reason)
        checks.append(reason)
    def reject(call, reason):
        try:
            call()
        except ValueError:
            checks.append(reason)
        else:
            raise ValueError("control unexpectedly accepted: " + reason)
    cap, reserve, plan = D.MAX_ENCODED, D.WINDOW_INDEX_ENCODED_RESERVE, 64
    budget = cap - reserve - plan
    check(D.group_report_streams([], plan) == [[]], "empty population retains both metadata streams")
    check(D.group_report_streams([budget], plan) == [[0]], "exact four MiB including reserve is accepted")
    check(D.group_report_streams([budget, 1], plan) == [[0], [1]], "one extra character starts a new window")
    check(D.group_report_streams([budget - 2, 1, 1, 1], plan) == [[0, 1, 2], [3]],
          "complete streams are not split at the boundary")
    check(D.group_report_streams([budget] * 64, plan) == [[i] for i in range(64)],
          "exact explicit sixty-four-window ceiling")
    reject(lambda: D.group_report_streams([budget] * 65, plan), "reject sixty-five windows")
    reject(lambda: D.group_report_streams([budget + 1], plan), "reject one stream exceeding its residual window")
    reject(lambda: D.group_report_streams([], cap - reserve), "reject no data budget after both indices")
    reject(lambda: D.group_report_streams([], 0), "reject missing original plan stream")
    reject(lambda: D.group_report_streams([], True), "reject boolean plan size")
    reject(lambda: D.group_report_streams([], 64.0), "reject float plan size")
    reject(lambda: D.group_report_streams([True], plan), "reject boolean stream size")
    reject(lambda: D.group_report_streams([0], plan), "reject zero encoded stream size")
    reject(lambda: D.group_report_streams([-1], plan), "reject negative stream size")
    reject(lambda: D.group_report_streams([1.0], plan), "reject float stream size")
    reject(lambda: D.group_report_streams((1, 2), plan), "reject nonlist population")
    for lengths in ([1], [1, 2, 3], [budget // 2, budget // 2, 3],
                    [budget - 3, 1, 2, budget - 1, 1]):
        groups = D.group_report_streams(list(lengths), plan)
        check([i for g in groups for i in g] == list(range(len(lengths))),
              "all complete original stream ordinals once: " + repr(lengths))
        check(all(sum(lengths[i] for i in g) + plan + reserve <= cap for g in groups),
              "both metadata allocations count in every actual group: " + repr(lengths))
    for raw in (b"", b"whole original report\n", "a\u20ac\U0001f600z".encode("utf-8")):
        compressed, encoded = D.encode(raw)
        rows = list(D.chunks("control/whole.utf8", "SOURCE_CONTROL_ONLY", raw, compressed, encoded))
        check(len(rows) >= 1 and "".join(x["encoded"] for x in rows) == encoded,
              "original chunk API retains complete encoded bytes: " + str(len(raw)))
        check(all(x["complete_identity"] == D.identity(raw)
                  and x["compressed_identity"] == D.identity(compressed)
                  and x["chunk_count"] == len(rows) and x["chunk_index"] == i
                  and x["text_offset"] == i * D.CHUNK
                  and x["chunk_text_sha256"] == hashlib.sha256(x["encoded"].encode("ascii")).hexdigest()
                  for i, x in enumerate(rows)),
              "original complete-identity chunk interfaces: " + str(len(raw)))
    raw = b"a" * (D.RAW_PART - 1) + "\u20ac".encode() + b"b"
    parts = D.ranges(raw)
    check(len(parts) == 2 and parts[0][1] == D.RAW_PART - 1
          and b"".join(x[2] for x in parts) == raw,
          "original UTF8 range avoids splitting a multibyte scalar")
    reject(lambda: D.encode(b"x" * (D.MAX_STREAM + 1)), "unchanged original one MiB raw stream cap")
    return checks


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    C.need(not output.exists(), "fresh complete source-control output")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.main3908.original48.same-job-source-controls.v1",
                  status="FAIL_OR_INCOMPLETE", source=C.SOURCE, checks=[],
                  source_only=True, archive_decoded=False, native_executed=False,
                  Torch_executed=False, runtime_qualified=False,
                  qualification="SOURCE_ONLY")
    code = 1
    try:
        inputs = C.Inputs()
        contract_raw = inputs.read(HERE / "contract.json")
        C.need(C.identity(contract_raw)["sha256"] == args.contract_sha256,
               "whole workflow-pinned successor contract")
        contract = C.decode(contract_raw)
        driver_raw = inputs.read(HERE / "archive_windows.py", contract["local_inputs"]["archive_windows.py"])
        D = inputs.module(HERE / "archive_windows.py", "main3908_window_source_driver",
                          contract["local_inputs"]["archive_windows.py"])
        actual_contract, complete_inputs = D.bind_window_inputs(args.contract_sha256)
        C.need(actual_contract == contract, "same complete successor source contract")
        for name in contract["local_inputs"]:
            raw = complete_inputs.raw[str(C.relative(HERE, name).absolute())]
            if name.endswith(".py"):
                ast.parse(raw, filename=name)
                compile(raw, name, "exec", dont_inherit=True, optimize=0)
        producer = HERE.parents[2]
        for name in contract["complete_repository_inputs"]:
            raw = complete_inputs.raw[str(C.relative(producer, name).absolute())]
            if name.endswith(".py"):
                ast.parse(raw, filename=name)
                compile(raw, name, "exec", dont_inherit=True, optimize=0)
        derivation_raw = inputs.read(HERE / "archive-derivation.json",
                                    contract["local_inputs"]["archive-derivation.json"])
        derivation = C.decode(derivation_raw)
        original_raw = complete_inputs.read(NATIVE / "archive.py",
            contract["complete_repository_inputs"][
                "tools/current_runtime/main3884_call_forwarders_native_v1/archive.py"])
        C.need(derivation["complete_before"].encode() == original_raw
               and derivation["complete_after"].encode() == driver_raw,
               "complete original and derived bodies")
        C.need(C.apply_edits(original_raw, derivation) == driver_raw,
               "all five complete source edits and both whole inverses")
        originals = {x.name: ast.get_source_segment(original_raw.decode(), x)
                     for x in ast.parse(original_raw).body if isinstance(x, ast.FunctionDef)}
        currents = {x.name: ast.get_source_segment(driver_raw.decode(), x)
                    for x in ast.parse(driver_raw).body if isinstance(x, ast.FunctionDef)}
        preserved = ["files_below", "bounded_read", "ranges", "encode", "chunks", "export_reports"]
        C.need(all(originals[name] == currents[name] for name in preserved),
               "six full original archive/codec/export definitions unchanged")
        C.need(set(originals) == set(preserved + ["main"])
               and set(currents) == set(preserved + ["main", "group_report_streams",
                                        "bind_window_inputs", "prepare_split_export"]),
               "complete exact added-definition population")
        report["checks"] = run_controls(D)
        app = C.decode(complete_inputs.read(C.relative(producer, contract["application_contract"]["path"]),
                                           contract["application_contract"]["identity"]))
        C.need(app["combined_expected_populations"] == contract["expected_behavior_populations"]
               and app["application_execution_boundary"]["normal_native_phases"] == 7
               and app["application_execution_boundary"]["required_before_original_custody_phase"] is True,
               "unchanged original48 per-image behavior interface")
        C.need(app["source"] == C.SOURCE and app["current_runtime_image"] is None
               and app["runtime_qualified"] is False and app["application_executed"] is False,
               "source preparation does not predeclare an actual behavior outcome")
        report.update(status="PASS_COMPLETE_SAME_JOB_SOURCE_AND_WINDOW_CONTROLS",
            check_count=len(report["checks"]), complete_preserved_definitions=preserved,
            complete_driver=C.identity(driver_raw), complete_derivation=C.identity(derivation_raw),
            complete_contract=C.identity(contract_raw),
            complete_fixed_inputs=complete_inputs.finish(), complete_control_inputs=inputs.finish(),
            original_limits_unchanged=True, actual_archive_export_not_executed=True)
        code = 0
    except BaseException:
        report["complete_failure"] = traceback.format_exc()
    finally:
        C.save(output / "report.json", report)
        print(C.canonical({key: report.get(key) for key in
            ("status", "check_count", "source_only", "archive_decoded", "native_executed",
             "Torch_executed", "runtime_qualified", "complete_failure")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
