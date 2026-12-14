#!/usr/bin/env python3
"""Reject mismatched portable F64 provenance using copies of actual metadata."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
PIN = "7ee26487bd7df7ae474d615608f2ee2e6ee6382d0f05631c6abc524bd48230b2"
raw = (HERE / "f64_portable.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != PIN:
    raise AssertionError("fixed complete portable F64 entry")
p = types.ModuleType("f64_entry_controls")
p.__file__ = str(HERE / "f64_portable.py")
exec(compile(raw, p.__file__, "exec"), p.__dict__)
s = p.s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated assertions")
    directory = args.reference.resolve(strict=True) / "original-reference"
    original = {name:s.read(directory / name) for name in ("report.json", "process.json")}
    report, process = (s.document(original[name]) for name in ("report.json", "process.json"))
    reader = p.reader()
    p.entry_metadata(reader, report, process)
    outcomes = []
    for name in ("historical_child_command", "different_shared_lock", "changed_adapter_bytes",
                 "different_override_field", "different_original_main"):
        row, record = copy.deepcopy(report), copy.deepcopy(process)
        if name == "historical_child_command":
            record["command"][3] = str(p.OLD / "reference.py")
        elif name == "different_shared_lock":
            path = str(Path(row["lock"]["path"]).with_name("different.lock"))
            row["lock"]["path"] = path
            record["command"][-1] = path
            record["reference_identity_override"]["actual_value"] = path
        elif name == "changed_adapter_bytes":
            for phase in ("before", "after"):
                record["adapter_source_" + phase]["sha256"] = "0" * 64
        elif name == "different_override_field":
            record["reference_identity_override"]["field"] = "MEMBERS"
        else:
            record["reference_identity_override"]["original_main_source_sha256"] = "0" * 64
        try:
            p.entry_metadata(reader, row, record)
        except (AssertionError, ValueError) as error:
            outcomes.append(dict(name=name, rejected=True, reason=str(error)))
        else:
            raise AssertionError("mismatched actual entry provenance accepted: " + name)
    s.need(all(s.read(directory/name) == data for name, data in original.items()),
           "no actual historical or portable receipt was modified")
    result = dict(schema="heptatorch.rankn-combined-float.reference-entry-controls.v1",
        status="PASS_EXPLICIT_F64_REFERENCE_ENTRY_METADATA_CONTROLS",
        actual_baseline_accepted=True, rejected_controls=outcomes,
        original_reader_complete_one_span_inverse_verified=True, original_files_modified=False,
        portable_entry_sha256=PIN, source_sha256=s.sha(s.read(HERE / "entry_controls.py")),
        actual_input_files={name:dict(bytes=len(data),sha256=s.sha(data)) for name,data in original.items()},
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    s.save(args.output,result)
    print(json.dumps(dict(status=result["status"],actual_baseline_accepted=True,rejections=len(outcomes)),sort_keys=True))


if __name__ == "__main__":
    main()

