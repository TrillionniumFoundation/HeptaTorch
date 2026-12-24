#!/usr/bin/env python3
"""Six actual CPython JSON boundary controls; never starts or signals a process."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import types

FIXED = json.loads("{\"before\":{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/source_controls.py\",\"blob_sha\":\"17eefa3738d3b0cb20b7b09eb54a506b1998b5d7\",\"bytes\":81021,\"sha256\":\"62b67c8aade846c4cf51e61d9db83facf10ce775732b0883a3be4be1d7306234\"},\"after\":{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source_controls.py\",\"blob_sha\":\"f1dfb7b34ee10cadd92141c58eafd946ad8b3dd3\",\"bytes\":81041,\"sha256\":\"6755da8a85bf75b02cdd50c5373dda7a5358c3f9c8fdd9b3442b6be5257e19dd\"},\"input\":{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source-input.json\",\"blob_sha\":\"65dd70d76663f9bf628d30bdf8548b45f8d26402\",\"bytes\":5850,\"sha256\":\"6796d01733c736eaae2421e05ef21009b70912124307d4dd7ecffc31379d7803\"},\"derivation\":{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/complete-source-derivation.json\",\"blob_sha\":\"9387e07da30b054c31a8f539b3f3329168b8c02b\",\"bytes\":26456,\"sha256\":\"c97c81952f35f2b404e1c55392eb3e3096fea41c1195e3cd35660315ee8a04aa\"}}")
SCHEMA = "heptatorch.outer-source-signal-json.boundary-source.v1"
STATUS = "PASS_ACTUAL_JSON_SIGNAL_BOUNDARY_SOURCE_ONLY"
NAMES = [
    "original-enum-record-refuses-strict-json-roundtrip",
    "successor-integer-record-preserves-all-json-fields",
    "original-enum-group-refuses-the-same-strict-save",
    "successor-integer-group-completes-the-original-save",
    "unrelated-nested-tuple-still-refuses-strict-json-roundtrip",
    "strict-boolean-float-and-enum-type-distinction-retained",
]
FILES = ["enum-record.json", "integer-record.json", "enum-group/control-result.json",
         "integer-group/control-result.json", "tuple-record.json"]
ERROR = "complete outer SOURCE controls: strict whole JSON-native SOURCE report readback"
SYNTHETIC_NAME = "SYNTHETIC_JSON_PERSISTENCE_ONLY"


def need(ok, message):
    if not ok:
        raise ValueError("signal JSON boundary SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def inputs(repository):
    root = Path(repository)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
         "exact canonical repository")
    modules = []
    loaded = {}
    for name in ("before", "after"):
        pin = FIXED[name]
        path = root / pin["path"]
        need(path.resolve(strict=True) == path and not path.is_symlink(), "exact source module path")
        raw = path.read_bytes()
        need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "all complete module identities before compile")
        module = types.ModuleType("_complete_signal_json_" + name)
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        modules.append(module)
        loaded[name] = raw
    B, A = modules
    rows = {}
    for name, pin in FIXED.items():
        raw, fact = A.whole(root/pin["path"], pin)
        rows[name] = dict(pin=pin, fact=fact)
        if name in loaded:
            need(raw == loaded[name], "complete source remains stable after load")
        else:
            loaded[name] = raw
    proof = A.decode(loaded["derivation"])
    need(A.exact_value(proof["program"]["before"], FIXED["before"]) and
         A.exact_value(proof["program"]["after"], FIXED["after"]) and
         A.exact_value(proof["input"]["after"], FIXED["input"]) and
         len(proof["program"]["literals"]) == 2, "same complete two-literal derivation")
    current = loaded["before"]
    for edit in proof["program"]["literals"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and current.count(old) == 1 and current[at:at+len(old)] == old,
             "whole unique forward source literal")
        current = current[:at] + new + current[at+len(old):]
        need(identity(current) == edit["after_identity"], "complete intermediate identity")
    need(current == loaded["after"], "complete forward source")
    for edit in reversed(proof["program"]["literals"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_after_bytes"]
        need(current.count(new) == 1 and current[at:at+len(new)] == new, "whole inverse literal")
        current = current[:at] + old + current[at+len(new):]
    need(current == loaded["before"], "complete original source recovered")
    before, after = B.full_regions(loaded["before"]), A.full_regions(loaded["after"])
    need(list(before) == list(after) and len(before) == 36 and
         [key for key in before if before[key] != after[key]] == ["wrong_starttime_control"],
         "thirty-five complete original functions remain unchanged")
    need(before["wrong_starttime_control"].replace(
        b"intentionally_wrong_incarnation=wrong,signal=signal.SIGSTOP,",
        b"intentionally_wrong_incarnation=wrong,signal=int(signal.SIGSTOP),", 1)
        == after["wrong_starttime_control"], "one integer conversion at the persistence field only")
    I = A.decode(loaded["input"])
    need(A.exact_value(I["programs"]["controls"], FIXED["after"]) and I["prefix"] == A.PREFIX and
         I["runtime_output_contract"]["stopped_reader"]["module"] == FIXED["after"]["path"] and
         type(I["control_count"]) is int and I["control_count"] == 13 and
         A.exact_value(I["control_names"], B.CONTROL_NAMES) and
         A.exact_value(I["control_names"], A.CONTROL_NAMES), "same original thirteen control names")
    return B, A, rows


def expected_error(action):
    try:
        action()
    except ValueError as error:
        need(str(error) == ERROR, "the exact original strict persistence refusal")
        return dict(type=type(error).__name__, message=str(error))
    raise ValueError("signal JSON boundary SOURCE: original strict refusal did not occur")


def inventory(A, output):
    found = []
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(), "no output symlink")
        if path.is_file() and path != output/"report.json":
            found.append(path.relative_to(output).as_posix())
        else:
            need(path.is_dir() or path == output/"report.json", "closed output kinds")
    need(found == sorted(FILES), "all five complete synthetic persistence records")
    return [dict(relative=name, fact=A.whole(output/name)[1]) for name in sorted(FILES)]


def read_source_boundary(repository, output):
    B, A, sources = inputs(repository)
    output = Path(output)
    need(output.is_absolute() and output.resolve(strict=True) == output and output.is_dir(),
         "canonical stopped boundary output")
    raw, fact = A.whole(output/"report.json")
    value = A.decode(raw)
    need(value["schema"] == SCHEMA and value["status"] == STATUS and value["control_count"] == 6 and
         [row["name"] for row in value["controls"]] == NAMES and
         all(row["status"] == "PASS" for row in value["controls"]) and
         A.exact_value(value["complete_sources"], sources) and
         A.exact_value(value["complete_output_files"], inventory(A, output)) and
         A.exact_value(value["producer_program"], A.whole(Path(__file__).resolve(strict=True))[1]),
         "whole report, complete source and every output identity")
    for key in ("signals_sent", "processes_started", "original_thirteen_process_controls_executed",
                "actual_native", "actual_Torch", "numerical_qualification"):
        need(value[key] is False, "boundary SOURCE cannot grant " + key)
    need(value["actual_CPython"] is True and value["synthetic_persistence_controls_only"] is True,
         "explicit actual CPython and synthetic payload boundary")
    need(type(signal.SIGSTOP) is signal.Signals and type(signal.SIGSTOP) is not int and
         isinstance(signal.SIGSTOP, int), "actual CPython Signals enum")
    record = dict(record_kind=SYNTHETIC_NAME, signal=int(signal.SIGSTOP))
    enum_raw = A.whole(output/"enum-record.json")[0]
    integer_raw = A.whole(output/"integer-record.json")[0]
    need(enum_raw == integer_raw and A.exact_value(A.decode(integer_raw), record),
         "unchanged JSON bytes, ordinary integer source value")
    grouped = dict(name=SYNTHETIC_NAME, status="PASS", details=record,
                   primary_present=False, complete_retention_errors=[], **A.source_scope())
    group_a = A.whole(output/"enum-group/control-result.json")[0]
    group_b = A.whole(output/"integer-group/control-result.json")[0]
    need(group_a == group_b and A.exact_value(A.decode(group_b), grouped),
         "all original grouped fields and unchanged JSON bytes")
    need(A.exact_value(A.decode(A.whole(output/"tuple-record.json")[0]), {"payload": []}) and
         not A.exact_value({"payload": []}, {"payload": ()}) and
         not A.exact_value(True, 1) and not A.exact_value(1.0, 1) and
         not A.exact_value(signal.SIGSTOP, int(signal.SIGSTOP)),
         "unrelated tuple, boolean, float and enum refusals remain strict")
    expected = dict(type="ValueError", message=ERROR)
    need(all(A.exact_value(value["controls"][i]["complete_original_error"], expected)
             for i in (0, 2, 4)), "original exact failures retained")
    need(A.exact_value(value["controls"][1]["complete_saved_record"],
                       A.whole(output/"integer-record.json")[1]) and
         A.exact_value(value["controls"][3]["complete_saved_record"],
                       A.whole(output/"integer-group/control-result.json")[1]) and
         value["controls"][5]["rejected_pairs"] == ["bool/int", "float/int", "Signals/int"],
         "complete positive and rejection evidence")
    return dict(schema=SCHEMA+".readback", status="PASS_COMPLETE_SIGNAL_JSON_BOUNDARY_READBACK_ONLY",
                complete_report=dict(fact=fact, value=value), complete_files=inventory(A, output),
                signals_sent=False, processes_started=False, actual_native=False,
                actual_Torch=False, numerical_qualification=False)


def run_source_boundary(repository, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and
         sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1 and
         not sys.flags.optimize and __debug__, "actual isolated unoptimized CPython3.12")
    environment = dict(os.environ)
    B, A, sources = inputs(repository)
    output = Path(output)
    need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and
         not output.exists() and not output.is_symlink() and
         not output.is_relative_to(Path(repository)), "fresh external boundary output")
    output.mkdir(mode=0o700)
    for name in ("enum-group", "integer-group"):
        (output/name).mkdir(mode=0o700)
    need(type(signal.SIGSTOP) is signal.Signals and type(signal.SIGSTOP) is not int and
         isinstance(signal.SIGSTOP, int), "actual Signals enum, not a synthetic subclass")
    original = dict(record_kind=SYNTHETIC_NAME, signal=signal.SIGSTOP)
    current = dict(original, signal=int(signal.SIGSTOP))
    rows = [dict(name=NAMES[0], status="PASS", complete_original_error=expected_error(
        lambda: B.save(output/"enum-record.json", original)))]
    rows.append(dict(name=NAMES[1], status="PASS",
                     complete_saved_record=A.save(output/"integer-record.json", current)))
    rows.append(dict(name=NAMES[2], status="PASS", complete_original_error=expected_error(
        lambda: B.grouped_result(output/"enum-group", SYNTHETIC_NAME, original))))
    grouped = A.grouped_result(output/"integer-group", SYNTHETIC_NAME, current)
    rows.append(dict(name=NAMES[3], status="PASS", complete_saved_record=grouped["complete_control_result"]))
    rows.append(dict(name=NAMES[4], status="PASS", complete_original_error=expected_error(
        lambda: A.save(output/"tuple-record.json", {"payload": ()}))))
    need(not A.exact_value(True, 1) and not A.exact_value(1.0, 1) and
         not A.exact_value(signal.SIGSTOP, int(signal.SIGSTOP)), "strict type comparisons are unchanged")
    rows.append(dict(name=NAMES[5], status="PASS", rejected_pairs=["bool/int", "float/int", "Signals/int"]))
    need(dict(os.environ) == environment and len(rows) == 6, "unchanged environment, closed six controls")
    report = dict(schema=SCHEMA, status=STATUS, control_count=6, controls=rows,
                  complete_sources=sources, complete_output_files=inventory(A, output),
                  producer_program=A.whole(Path(__file__).resolve(strict=True))[1],
                  actual_CPython=True, synthetic_persistence_controls_only=True,
                  original_thirteen_process_controls_executed=False, signals_sent=False,
                  processes_started=False, actual_native=False, actual_Torch=False,
                  numerical_qualification=False)
    A.save(output/"report.json", report)
    result = read_source_boundary(repository, output)
    need(A.exact_value(result["complete_report"]["value"], report), "entire stopped boundary result")
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run_source_boundary(args.repository.absolute(), args.output.absolute())
    print(json.dumps(dict(schema=SCHEMA+".summary", status=result["status"], control_count=6,
                          complete_report=result["complete_report"]["fact"],
                          actual_native=False, actual_Torch=False, numerical_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
