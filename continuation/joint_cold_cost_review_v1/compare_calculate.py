#!/usr/bin/env python3
"""Re-run both complete SOURCE verifiers and compare every physical read and full result."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types

PREFIX = "continuation/joint_cold_cost_review_v1/"
SELF = PREFIX + "compare_calculate.py"
ORIGINAL = {"path":"continuation/current_core_joint_repairs_v1/apply_composition.py","blob_sha":"2abed1903a0b09a8a26fc2d48de468f98ddcaa59","bytes":35440,"sha256":"f145ba40d470692e01d306c72e657e31e8ecdc5750f276ce21fd03d985d521e0"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identical(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(identical(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(identical(x, y) for x, y in zip(a, b))
    return a == b


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def source_line(raw, literal):
    need(raw.count(literal) == 1, "exact complete observed call-site literal")
    return raw[:raw.index(literal)].count(b"\n") + 1


def parse_structure_sha256(value):
    """Canonical typed encoding of every parsed body, signature, call set and count."""
    digest = hashlib.sha256()
    def atom(tag, raw):
        digest.update(tag + str(len(raw)).encode() + b":")
        digest.update(raw)
    def visit(item):
        kind = type(item)
        if kind is bytes:
            atom(b"b", item)
        elif kind is str:
            atom(b"s", item.encode("utf-8"))
        elif kind is int:
            atom(b"i", str(item).encode())
        elif kind is bool:
            atom(b"o", b"1" if item else b"0")
        elif kind is dict:
            need(all(type(k) is str for k in item), "parse dict string keys")
            atom(b"d", str(len(item)).encode())
            for key in sorted(item):
                visit(key)
                visit(item[key])
        elif kind in (tuple, list):
            atom(b"t" if kind is tuple else b"l", str(len(item)).encode())
            for part in item:
                visit(part)
        elif kind is set:
            need(all(type(part) is str for part in item), "parse set string members")
            atom(b"e", str(len(item)).encode())
            for part in sorted(item):
                visit(part)
        else:
            raise ValueError("unexpected exact parser type: " + kind.__name__)
    visit(value)
    return digest.hexdigest()


def bootstrap(args):
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root and Path.cwd() == root, "canonical repository and cwd")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1, "actual isolated CPython3.12 SOURCE process")
    original_path = root / ORIGINAL["path"]
    raw = original_path.read_bytes()
    need(identity(raw) == {k: ORIGINAL[k] for k in ("blob_sha", "bytes", "sha256")},
         "whole fixed original SOURCE module")
    A = types.ModuleType("joint_cost_original_utilities")
    A.__file__ = str(original_path)
    exec(compile(raw, str(original_path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    custody.read(original_path, ORIGINAL, 1 << 20)
    input_path = Path(args.input).absolute()
    need(input_path == root / (PREFIX + "input.json"), "exact independent input path")
    input_raw = custody.read(input_path, limit=2 << 20)
    need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "complete input SHA256")
    I = A.decode(input_raw)
    need(I["schema"] == "heptatorch.joint-cold-cost.source-replay-input.v1"
         and identical(I["programs"]["original_apply"], ORIGINAL), "fixed replay contract")
    files, compiled = {}, []
    for pin in I["files"]:
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and pin["path"] not in files,
             "one complete source identity per path")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = data
        if pin["path"].endswith(".py"):
            compile(data, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(list(files) == sorted(files) and len(files) == I["file_count"]
         and len(compiled) == I["python_count"]
         and sum(map(len, files.values())) == I["full_file_bytes"], "complete input population")
    need(Path(__file__).absolute() == root / SELF and I["programs"]["controls"]["path"] == SELF,
         "fixed actual control program")
    for pin in I["programs"].values():
        need(any(identical(pin, row) for row in I["files"]), "each program is a complete input")
    source_pin = I["source_input"]
    _, SI = A.bind_input(root, root / source_pin["path"], source_pin["sha256"],
                         "apply", custody, original_path)
    need(identical(SI, A.decode(files[source_pin["path"]]))
         and identical(SI["programs"]["apply"], ORIGINAL)
         and all(any(identical(pin, row) for row in I["files"]) for pin in SI["fixed_dependencies"]),
         "entire unchanged original SOURCE closure")
    return A, custody, root, I, SI, files, compiled


def run_version(A, root, I, SI, files, fixed_facts, parent, parent_client, candidate, client14, role):
    pin = I["programs"][role]
    raw = files[pin["path"]]
    M = A.load_module(raw, root / pin["path"], "joint_cost_" + role)
    first_site = source_line(raw, b"        parsed = builder.parse_source(standalone[RUNTIME])")
    route_literal = b"        standalone = builder.parse_source(independent[package][3][RUNTIME])"
    route_site = source_line(raw, route_literal) if role == "original_apply" else None
    if role == "candidate_apply":
        need(route_literal not in raw, "candidate has no repeated route parser call")
    original_calculate, original_load = M.calculate, M.load_module
    first, first_order, route_events, calculation_results, reads = {}, [], [], [], []
    custody = M.Custody()
    ordinary_read = custody.read
    def traced_read(path, expected=None, limit=32 << 20):
        data = ordinary_read(path, expected, limit)
        reads.append(dict(path=str(Path(path)), expected=copy.deepcopy(expected), limit=limit,
                          identity=copy.deepcopy(custody.files[str(Path(path))]["identity"])))
        return data
    custody.read = traced_read
    for name, fact in fixed_facts.items():
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(identical(custody.files[name], fact), "same initial physical inputs for both versions")
    def observed_load(module_raw, module_path, name):
        module = original_load(module_raw, module_path, name)
        if name == "joint_original_builder":
            need(identity(module_raw) == {key: I["original_builder"][key]
                                         for key in ("blob_sha", "bytes", "sha256")},
                 "observe only the original pure parser")
            ordinary_parse = module.parse_source
            def observed_parse(data, unit=False):
                caller = sys._getframe(1)
                result = ordinary_parse(data, unit=unit)
                if caller.f_code is original_calculate.__code__ and caller.f_lineno in (first_site, route_site):
                    package = caller.f_locals["package"]
                    need(unit is False and type(data) is bytes
                         and data is caller.f_locals["independent"][package][3][M.RUNTIME],
                         "same immutable independent aggregate at the observed call site")
                    if caller.f_lineno == first_site:
                        need(package not in first, "one first parse for each package")
                        first_order.append(package)
                        first[package] = dict(raw=data, live=result, snapshot=copy.deepcopy(result))
                    else:
                        need(package in first and data is first[package]["raw"]
                             and identical(result, first[package]["snapshot"]),
                             "original repeated parse equals the entire first parse result")
                        route_events.append(dict(package=package, aggregate=identity(data)))
                return result
            module.parse_source = observed_parse
        return module
    def observed_calculate(*args, **kwargs):
        value = original_calculate(*args, **kwargs)
        calculation_results.append(value)
        return value
    started = time.monotonic()
    try:
        M.load_module = observed_load
        M.calculate = observed_calculate
        report = M.verify_candidate(root, SI, parent, parent_client, candidate, client14, custody)
    finally:
        M.load_module = original_load
        M.calculate = original_calculate
    need(len(calculation_results) == 1 and first_order == list(M.PACKAGES),
         "one full calculation and all four first parses")
    expected_routes = [row["package"] for row in report["routes"]]
    need(len(expected_routes) == 7, "all seven complete function routes")
    if role == "original_apply":
        need([row["package"] for row in route_events] == expected_routes, "seven actual original route parses")
    else:
        need(not route_events, "all seven candidate routes reuse the first complete parses")
    snapshots = []
    for package in M.PACKAGES:
        row = first[package]
        need(identical(row["live"], row["snapshot"]), "entire returned parse structure stayed unmutated")
        snapshots.append(dict(package=package, aggregate=identity(row["raw"]),
                              entire_parse_structure_sha256=parse_structure_sha256(row["live"]),
                              functions=row["live"]["functions"], blocks=row["live"]["blocks"],
                              instructions=row["live"]["instructions"],
                              all_nested_dictionaries_lists_tuples_sets_unchanged=True))
    need(set(report["complete_original_SOURCE_controls"]) ==
         {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"},
         "all five original family SOURCE controls reran")
    custody.stable()
    observation = dict(schema="heptatorch.joint-cold-cost.actual-parse-observation.v1",
                       role=role, program=pin, elapsed_seconds=time.monotonic() - started,
                       complete_first_parse_results=snapshots, first_parse_count=len(first),
                       repeated_route_parse_count=len(route_events), complete_route_parse_events=route_events,
                       all_original_family_SOURCE_controls_reran=True, complete_I_O_calls=len(reads),
                       whole_read_bytes=sum(row["identity"]["bytes"] for row in reads),
                       all_bound_bytes_and_nine_fields_unchanged=True)
    return dict(report=report, calculation=calculation_results[0], observation=observation,
                reads=reads, custody=custody.files)


def manifest(value):
    if type(value) is bytes:
        return {"complete_compared_bytes": identity(value)}
    if type(value) is dict:
        return {key: manifest(part) for key, part in value.items()}
    if type(value) in (list, tuple):
        return [manifest(part) for part in value]
    return value


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "repair", "output"):
        ap.add_argument("--" + key, required=True)
    args = ap.parse_args()
    A, custody, root, I, SI, files, compiled = bootstrap(args)
    repair, output = Path(args.repair).absolute(), Path(args.output).absolute()
    A.no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh comparison output")
    for base in (root, repair):
        need(output != base and output not in base.parents and base not in output.parents,
             "output outside all admitted source trees")
    output.mkdir(mode=0o700, parents=True)
    result = dict(schema="heptatorch.joint-cold-cost.complete-source-replay.v1",
                  status="RUNNING", actual_CPython_SOURCE=True, native_compilation=False,
                  actual_HIA=False, actual_Torch=False, native_qualification=False,
                  full_PyTorch_qualification=False, versions={}, all_original_controls_unchanged=False)
    exit_code = 1
    try:
        original_raw = custody.read(repair / "REPORT.json", limit=4 << 20)
        saved = A.decode(original_raw)
        need(saved["schema"] == A.SOURCE_SCHEMA and saved["status"] == A.SOURCE_STATUS,
             "actual complete original joint SOURCE report")
        parent, parent_client = Path(saved["parent_source"]), Path(saved["parent_client14"])
        candidate, client14 = repair / "candidate", repair / "client14"
        need(saved["candidate"] == str(candidate) and saved["client14"] == str(client14),
             "same complete actual candidate and client roots")
        for path, fact in saved["complete_input_custody"].items():
            need(path == fact["path"], "original custody path")
            custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            need(identical(custody.files[path], fact), "original whole bytes and all nine physical fields")
        fixed, values = copy.deepcopy(custody.files), {}
        for role in ("original_apply", "candidate_apply"):
            value = run_version(A, root, I, SI, files, fixed, parent, parent_client, candidate, client14, role)
            encoded = A.encode(value["report"])
            need(len(encoded) <= 4 << 20, "unchanged original SOURCE report bound")
            report_pin = A.put(output / (role + "-source-report.json"), encoded)
            observation_pin = A.put(output / (role + "-observation.json"), A.encode(value["observation"]))
            result["versions"][role] = dict(report=report_pin, observation=observation_pin)
            values[role] = value
        before, after = values["original_apply"], values["candidate_apply"]
        need(identical(before["calculation"], after["calculation"]),
             "all seven returned slots including every complete source/client byte exactly equal")
        need(identical(before["report"], after["report"])
             and A.encode(before["report"]) == A.encode(after["report"]),
             "entire original and cached verifier reports byte-for-byte identical")
        expected = before["report"]
        need(set(saved) == set(expected) | {"complete_input_custody", "all_input_bytes_and_nine_fields_unchanged"}
             and saved["all_input_bytes_and_nine_fields_unchanged"] is True
             and all(identical(saved[key], value) for key, value in expected.items()),
             "both full replays equal every field of the original SOURCE producer")
        need(identical(before["reads"], after["reads"]) and identical(before["custody"], after["custody"]),
             "all physical read paths, order, expected identities, byte limits and nine-field facts equal")
        need(identical(before["observation"]["complete_first_parse_results"],
                       after["observation"]["complete_first_parse_results"]),
             "every complete parser structure and immutable aggregate identity equal")
        result["complete_compared_return_manifest"] = A.put(
            output / "seven-return-slots.json", A.encode(manifest(before["calculation"])))
        trace_raw = A.encode(before["reads"])
        need(len(trace_raw) <= 64 << 20, "unchanged whole per-file retained-output cap")
        result["complete_identical_I_O_trace"] = A.put(output / "complete-identical-io-trace.json", trace_raw)
        result["complete_original_SOURCE_report"] = dict(path=str(repair / "REPORT.json"), **identity(original_raw))
        result["whole_equal_SOURCE_report_identity"] = identity(A.encode(expected))
        result["original_target_aggregate_parses"] = 11
        result["candidate_target_aggregate_parses"] = 4
        result["removed_repeated_route_parses"] = 7
        result["removed_repeated_parse_input_bytes_per_calculate"] = sum(
            row["aggregate"]["bytes"] for row in before["observation"]["complete_route_parse_events"])
        result["complete_I_O_calls_each"] = len(before["reads"])
        result["whole_physical_read_bytes_each"] = sum(row["identity"]["bytes"] for row in before["reads"])
        result["complete_original_five_family_controls"] = {
            name: identity(A.encode(value)) for name, value in expected["complete_original_SOURCE_controls"].items()}
        for path, fact in before["custody"].items():
            custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            need(identical(custody.files[path], fact), "final complete physical custody")
        result.update(status="PASS_COMPLETE_LOCAL_PARSE_CACHE_SOURCE_REPLAY_ONLY",
                      all_original_controls_unchanged=True, full_reports_byte_identical=True,
                      all_seven_return_slots_including_raw_bytes_equal=True,
                      all_complete_read_operations_in_original_order_identical=True,
                      all_full_parse_return_structures_unmutated=True,
                      local_cache_only=True, persistent_cache=False)
        exit_code = 0
    except BaseException as error:
        result.update(status="FAIL_LOCAL_PARSE_CACHE_SOURCE_REPLAY_PRESERVED",
                      all_original_controls_unchanged=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            result["complete_control_input_custody"] = custody.files
            result["all_control_inputs_unchanged"] = True
        except BaseException as error:
            result["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                            traceback=traceback.format_exc())
            result["status"] = "FAIL_LOCAL_PARSE_CACHE_SOURCE_REPLAY_CUSTODY_PRESERVED"
            result["all_original_controls_unchanged"] = False
            exit_code = 1
        result["complete_compiled_source_population"] = compiled
        pin = A.put(output / "REPORT.json", A.encode(result))
        print(json.dumps(dict(status=result["status"], report=pin,
                              actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                              native_qualification=False, full_PyTorch_qualification=False),
                         sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
