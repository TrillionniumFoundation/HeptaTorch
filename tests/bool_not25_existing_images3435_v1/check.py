#!/usr/bin/env python3
"""Compile and bind the exact Bool25 source interfaces before any native/reference application."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "133f79f6449f67eb9d68c59971ef7bbd2686e95334e78afe84d4b6868eb64714"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


import argparse
import json
import struct
import sys

def inverse(original, ledger):
    G.need(G.identity(original) == ledger["original"], "whole original source derivation")
    current = original
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        G.need(current.count(before) == 1 and current.find(before) == edit["at"]
               and G.identity(current) == edit["before_source"], "one exact complete forward context")
        current = current.replace(before, after, 1)
        G.need(G.identity(current) == edit["after_source"], "whole forward intermediate")
    G.need(G.identity(current) == ledger["current"], "whole derived source identity")
    global_inverse = coordinate = current
    for edit in reversed(ledger["edits"]):
        before, after, at = edit["before"].encode(), edit["after"].encode(), edit["at"]
        G.need(global_inverse.count(after) == 1 and coordinate[at:at+len(after)] == after,
               "whole global and coordinate inverse contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate = coordinate[:at] + before + coordinate[at+len(after):]
    G.need(global_inverse == coordinate == original, "both complete original source inverses")
    return current

def gather(row, width):
    physical = bytes.fromhex(row["physical_hex"])
    shape, strides = row["shape"], row["strides"]
    count = 1
    for size in shape:
        count *= size
    result = bytearray()
    for index in range(count):
        left, at = index, row["offset"] * width
        for size, stride in reversed(list(zip(shape, strides))):
            at += left % size * stride * width
            left //= size
        G.need(left == 0 and at + width <= len(physical), "every independent finite gather extent")
        result.extend(physical[at:at+width])
    return bytes(result)

def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "original source-checker CPython flags")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    contract = G.source_inventory(reads)
    result = dict(status="FAIL_BOOL_NOT25_SOURCE_ONLY", source=contract["source"],
                  HIA_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
                  runtime_qualified=False, qualification="HOLD")
    try:
        code = {}
        for name, pin in contract["local_inputs"].items():
            raw = reads.bind(HERE / name, pin)
            if name.endswith(".py"):
                compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        provenance = G.parse(reads.bind(HERE / "source-provenance.json", contract["local_inputs"]["source-provenance.json"]))
        restored = {}
        for name, chain in provenance["complete_source_derivations"].items():
            current = provenance["complete_original_files"][name].encode("ascii")
            for row in chain:
                current = inverse(current, row)
            G.need(current == reads.bind(HERE / name, contract["local_inputs"][name]),
                   "entire final source exact after full forward and both inverses: " + name)
            restored[name] = G.identity(current)
        for name in ("cases.py", "observer.py", "torch_case.py", "native.py", "replay.py", "reference.py", "qualify.py", "cold_binding.py"):
            module, actual = G.local(name)
            code[name] = actual
        try:
            G.local("receipt_download.py")
        except ValueError as error:
            G.need(str(error) == "unchanged original plain class",
                   "the unchanged generic loader retains its exact original class rule")
        else:
            raise ValueError("generic plain-class loader unexpectedly accepted inheritance")
        materializer, materializer_code = G.local("receipt_materialize.py")
        downloader, downloader_code = materializer.load_download()
        G.need(downloader.NoRedirect().redirect_request(None, None, 302, "Found", {},
                   "https://example.invalid/never-requested") is None,
               "the actual pinned redirect handler refuses automatic redirects without network access")
        code["receipt_materialize.py"] = materializer_code
        code["receipt_download.py"] = downloader_code
        cases, _ = G.local("cases.py")
        fixture = cases.load()
        item = fixture["cases"][0]
        recipe, plan = item["recipe"], item["plan"]
        boolean = gather(recipe["bool_input"], 1)
        G.need(boolean.hex() == recipe["bool_input_logical_hex"]
               and bytes(0 if value else 1 for value in boolean).hex() == recipe["bool_output"]["logical_hex"]
               and gather(recipe["bool_output"], 1).hex() == recipe["bool_output"]["logical_hex"],
               "independent noncanonical Bool zero/nonzero rule and full transposed output physical placement")
        integer = gather(recipe["i64_input"], 8)
        expected = b"".join(((int.from_bytes(integer[i:i+8], "little") ^ ((1 << 64) - 1))).to_bytes(8, "little")
                            for i in range(0, len(integer), 8))
        G.need(expected.hex() == recipe["i64_output"]["logical_hex"]
               and gather(recipe["i64_output"], 8) == expected,
               "all original exact I64 extremes without floating conversion")
        source_events = G.parse(reads.bind(HERE / "source-public-events.json",
                                         contract["local_inputs"]["source-public-events.json"]))
        original, wire, cas, original_code = G.runner_modules()
        handles = {key: int(value) for key, value in source_events["actual_created_handles"].items()}
        G.need(len(source_events["complete25_events"]) == len(plan["complete_noninitial_event_templates"]) == 25,
               "all original source public commands, no source retry converted to native frame")
        encoded = []
        for actual, event in zip(source_events["complete25_events"], plan["complete_noninitial_event_templates"]):
            command, raw = cases.planned_command(event, recipe, handles, wire)
            G.need(raw.hex() == actual["request_hex"] and event["label"] == actual["label"]
                   and event["expected_status"] == actual["expected_status"], "all complete original protocol request bytes")
            encoded.append(dict(ordinal=event["ordinal"], label=event["label"], request=G.identity(raw)))
        G.need(plan["public_frames"] == 1 + len(encoded) == 26 and plan["refusals"] == 3
               and plan["owner_observations"] == plan["public_frames"] + 2 * plan["refusals"] == 32
               and plan["tensors"] == 5 and plan["release_references"] == 5,
               "planned actual process interfaces; no execution claimed")
        result.update(status="PASS_COMPLETE_BOOL_NOT25_SOURCE_ONLY", complete_source_derivations=restored,
                      complete_actual_source_code=code, complete_original_protocol_code=original_code,
                      complete_encoded_source_correspondence=encoded, complete_local_inputs=reads.unchanged(),
                      actual_native_processes=None, actual_Torch_processes=None,
                      original_inputs_unchanged=True)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        result["captured_inputs"] = dict(sorted(reads.rows.items()))
        G.dump(output / "source-admission.json", result)
        print(json.dumps({key: result[key] for key in ("status", "native_executed", "Torch_executed", "qualification")}), flush=True)

if __name__ == "__main__":
    main()
