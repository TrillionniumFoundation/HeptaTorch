#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/truth_owner_readonly_successor_v1/native-workflow-v1/workflow_support.py","blob_sha":"a63925e27c6fa022302ea50958321b21b3ba41e5","bytes":7426,"sha256":"02fab6c5786b8a075fea23467e397870960cbf271a328960b17f7250ef07a47d"}


def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed truth workflow support")
    F = types.ModuleType("truth_readonly_workflow_support")
    F.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), F.__dict__)
    C, root = F.bootstrap(args.repository)
    C.physical(path, SUPPORT)
    return C, F, root


import struct


def parser_controls(C, root, W, package, original, candidate):
    derivation = C.decode(C.physical(root / W["parser_derivation"]["path"], W["parser_derivation"])[0])
    before = C.physical(root / derivation["original_suite"]["path"], derivation["original_suite"])[0]
    after = C.physical(root / derivation["after"]["path"], derivation["after"])[0]
    C.need(len(derivation["edits"]) == 1, "one complete parser replacement")
    edit = derivation["edits"][0]
    old, new = edit["before"].encode(), edit["after"].encode()
    C.need(before.count(old) == after.count(new) == 1
           and before.replace(old, new, 1) == after and after.replace(new, old, 1) == before
           and before[:edit["offset_bytes"]] == after[:edit["offset_bytes"]],
           "all original SOURCE and truth functions outside parser preserved")
    encoder = sys.modules[package.__name__ + "._native"]
    C.physical(Path(encoder.__file__), derivation["original_encoder"])
    handle = 4294967297
    plans = [("empty-encoder-frame", []),
             ("metadata-pair", [(13, handle), (96, handle, 0)]),
             ("getter", [(98, handle, 0, 1)]),
             ("payload", [(97, encoder.Payload(b"\x00\x01\x02\x03", alignment=4), 4)]),
             ("wide-71", [(71, 0)]), ("wide-72", [(72, 0)]), ("wide-79", [(79, 0)])]
    plans += [("inspection-" + str(q), [(96, handle, q)]) for q in (2, 4, 5, 6)]
    plans += [("storage-3", [(96, handle, 3)])]
    positives, refused, complete = [], [], []
    def envelope(body):
        return b"HTOWNR01" + struct.pack("<Q", len(body)) + body
    for name, commands in plans:
        body = encoder.encode_packet(commands)
        framed = envelope(body)
        expected = [[row[0] for row in commands]]
        actual = candidate.parse_requests(framed)
        C.need(actual == expected, "actual fixed encoder complete positive parser route")
        positives.append({"id": name, "complete_original_encoded_hex": framed.hex(), "opcodes": actual})
        complete.append(framed)
    combined = b"".join(complete)
    C.need(candidate.parse_requests(combined) == [r["opcodes"][0] for r in positives],
           "entire concatenated original framing consumed")
    positives.append({"id": "all-profiles-concatenated", "complete_original_encoded_hex": combined.hex(),
                      "opcodes": candidate.parse_requests(combined)})
    ordinary = encoder.encode_packet([(13, handle), (96, handle, 0)])
    inspect = encoder.encode_packet([(96, handle, 6)])
    def word(raw, offset, value):
        result = bytearray(raw)
        struct.pack_into("<Q", result, offset, value)
        return bytes(result)
    malformed = [
        ("wrong-envelope-magic", b"HTOWNR02" + struct.pack("<Q", len(ordinary)) + ordinary),
        ("truncated-envelope", b"HTOWNR01"),
        ("too-short-body", b"HTOWNR01" + struct.pack("<Q", 31) + ordinary[:31]),
        ("truncated-body", envelope(ordinary)[:-1]),
        ("over-cap-body", b"HTOWNR01" + struct.pack("<Q", 1048577) + ordinary),
        ("body-length-mismatch", envelope(word(ordinary, 16, len(ordinary) - 1))),
        ("body-count-overrun", envelope(word(ordinary, 8, 3))),
        ("body-count-cap", envelope(word(ordinary, 8, 1 << 20))),
        ("ordinary-version", envelope(word(ordinary, 24, 1))),
        ("legacy-object-profile", envelope(b"HTOSOBJ1" + ordinary[8:])),
        ("unknown-profile", envelope(b"UNKNOWN0" + ordinary[8:])),
        ("wrong-inspection-profile", envelope(b"HTORCH03" + inspect[8:])),
        ("inspection-no-version", envelope(word(inspect, 24, 0))),
        ("wrong-query-profile", envelope(word(inspect, 48, 0))),
        ("wrong-opcode-profile", envelope(word(inspect, 32, 13))),
        ("empty-with-extra-body", envelope(word(ordinary, 8, 0))),
        ("trailing-byte", envelope(ordinary) + b"x"),
        ("versioned-multiple-commands", envelope(b"HTINSP01" + struct.pack("<3Q", 2, 160, 1)
                                               + inspect[32:] + inspect[32:])),
        ("version-two", envelope(word(inspect, 24, 2))),
    ]
    for name, framed in malformed:
        try:
            candidate.parse_requests(framed)
        except ValueError as exc:
            refused.append({"id": name, "complete_input_hex": framed.hex(), "error": C.error(exc)})
        else:
            raise ValueError("malformed complete original wire accepted: " + name)
    try:
        original.parse_requests(envelope(ordinary))
    except ValueError as exc:
        original_defect = C.error(exc)
    else:
        raise ValueError("original parser mismatch was not reproduced")
    C.need(original_defect == {"type": "ValueError", "message": "complete native command records"},
           "exact original first mismatched signature predicate")
    C.need(len(positives) == 13 and len(refused) == 19,
           "all actual original encoder positives and exact parser refusals")
    return {"schema": "heptatorch.truth-owner.actual-parser-source.v1",
            "status": "PASS_ACTUAL_ORIGINAL_ENCODER_TRUTH_PARSER_SOURCE_ONLY",
            "positive_controls": positives, "refusal_controls": refused,
            "complete_controls": 32, "complete_positive_controls": 13, "complete_refusal_controls": 19,
            "original_defect": original_defect, "all_original_truth_functions_unchanged": True,
            "actual_HIA": False, "actual_Torch": False, "native_numeric_qualification": False}


def run_source(C, F, root, W, own, output):
    Tpin = W["inputs"]["truth"]
    actual_root, T, actual_input = C.load_inputs(root, root / Tpin["path"], Tpin["sha256"])
    C.need(actual_root == root, "original complete truth input root")
    old_source = F.load(C, root, T["programs"]["source"], "truth_readonly_original_source")
    (output / "original-source").mkdir()
    original, original_fact = old_source.run(C, root, T, actual_input, output / "original-source")
    C.need(original["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY",
           "all original actual truth79 SOURCE before parser successor")
    old_suite = F.load(C, root, T["programs"]["suite"], "truth_readonly_old_suite")
    new_suite = F.load(C, root, W["programs"]["suite"], "truth_readonly_new_suite")
    package, name, old_path = C.load_package(root, T)
    try:
        parser = parser_controls(C, root, W, package, old_suite, new_suite)
        repeated = new_suite.source_cases(root, T, package)
        C.need(all(repeated[key] == original[key] for key in repeated),
               "all79 original actual frontend results unchanged with parser successor")
    finally:
        C.unload_package(name, old_path)
    C.stable()
    return {"schema": "heptatorch.truth-owner.actual-source.v1",
            "status": "PASS_ACTUAL_TRUTH79_AND_COMPLETE_ORIGINAL_ENCODER_SOURCE_ONLY",
            "workflow_input": own, "original_input": actual_input,
            "complete_original_source": {"fact": original_fact, "value": original},
            "complete_parser_source": parser, "complete_successor_source": repeated,
            "actual_CPython": True, "actual_HIA": False, "actual_Torch": False,
            "native_numeric_qualification": False, "full_PyTorch_qualification": False,
            "all_fixed_inputs_after": list(C.WATCH.values())}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "output"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    C, F, root = bootstrap(a)
    output = C.output_directory(root, a.output)
    result = {"schema": "heptatorch.truth-owner.actual-source.v1", "status": "RUNNING",
              "primary": None, "retention": [], "actual_HIA": False, "actual_Torch": False,
              "native_numeric_qualification": False, "full_PyTorch_qualification": False}
    try:
        W, own, public, compiled = F.inputs(C, root, a.input, a.input_sha256, "source", __file__)
        result.update(run_source(C, F, root, W, own, output), actual_public_job=public,
                      complete_compiled_python=compiled)
    except BaseException as exc:
        result.update(status="FAIL_ACTUAL_TRUTH79_PARSER_SOURCE_PRESERVED",
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        try:
            C.stable()
        except BaseException as exc:
            result["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("truth_readonly_original_source", "truth_readonly_old_suite", "truth_readonly_new_suite"):
            sys.modules.pop(name, None)
    if result["retention"]:
        result["status"] = "FAIL_ACTUAL_TRUTH79_PARSER_SOURCE_PRESERVED"
    saved = C.put(output / "report.json", result)
    print(json.dumps({"status": result["status"], "complete_report": saved,
                      "actual_HIA": False, "native_numeric_qualification": False}, sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_ACTUAL_TRUTH79_AND_COMPLETE_ORIGINAL_ENCODER_SOURCE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
