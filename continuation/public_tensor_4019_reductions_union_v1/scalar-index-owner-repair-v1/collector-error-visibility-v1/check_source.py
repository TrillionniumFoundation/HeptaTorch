#!/usr/bin/env python3
"""Actual file-only controls for prioritizing the original seven error chains."""
import argparse
import ast
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def whole(path):
    path = path.absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical regular source path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= 1048576,
         "bounded complete regular source")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "same opened source")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) ==
         getattr(final, key) for key in FIELDS), "complete unchanged source")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key:getattr(final, key) for key in FIELDS})

def fixed(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "exact source pin")
    relative = PurePosixPath(pin["path"])
    need(not relative.is_absolute() and str(relative) == pin["path"]
         and relative.parts and all(part not in ("", ".", "..") for part in relative.parts),
         "closed repository path")
    raw, fact = whole(root / relative)
    need(fact["identity"] == {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}, "whole fixed source")
    return raw, fact

def module(raw, filename, name):
    result = types.ModuleType(name)
    result.__file__ = str(filename)
    exec(compile(raw, str(filename), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def definitions(raw):
    text = raw.decode("utf-8")
    return {node.name:ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def verify_sources(root, config):
    need(config["schema"] == "heptatorch.owner-seven.priority-error-emitter.source-input.v1",
         "fixed SOURCE-only input")
    pins = config["files"]
    need(len(pins) == len({pin["path"] for pin in pins}), "unique full input paths")
    bodies, facts, compiled = {}, {}, []
    for pin in pins:
        raw, fact = fixed(root, pin)
        bodies[pin["path"]], facts[pin["path"]] = raw, fact
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(config["program"] in pins and identity(Path(__file__).read_bytes()) ==
         {key:config["program"][key] for key in ("blob_sha", "bytes", "sha256")},
         "executing complete SOURCE program")
    for pin in config["roles"].values():
        need(pin in pins, "every role is a full declared fixed input")
    return bodies, facts, compiled

def run(root, config, output):
    bodies, facts, compiled = verify_sources(root, config)
    roles = config["roles"]
    original = bodies[roles["parent_emitter"]["path"]]
    candidate = bodies[roles["emitter"]["path"]]
    proof = json.loads(bodies[roles["derivation"]["path"]])
    checks = []
    def checked(name):
        checks.append(dict(name=name, status="PASS", source_only=True))
    need(proof["before"] == roles["parent_emitter"] and proof["after"] == roles["emitter"]
         and len(proof["edits"]) == 1, "complete literal endpoints")
    edit = proof["edits"][0]
    old, new = edit["before"].encode(), edit["after"].encode()
    offset = edit["offset_bytes"]
    need(original.count(old) == 1 and original[offset:offset + len(old)] == old
         and candidate == original[:offset] + new + original[offset + len(old):],
         "one whole forward literal edit")
    need(candidate.count(new) == 1 and candidate[:offset] + old +
         candidate[offset + len(new):] == original, "complete inverse to original emitter")
    checked("complete-one-literal-emitter-forward-and-inverse")
    need(definitions(candidate) == definitions(original) and len(definitions(candidate)) == 6,
         "all six original complete function AST regions preserved")
    checked("all-six-original-function-regions-unchanged")
    parent = module(original, root / roles["parent_emitter"]["path"], "original_owner_error_emitter")
    current = module(candidate, root / roles["emitter"]["path"], "current_owner_error_emitter")
    rows = config["collectors"]
    need(len(rows) == 7 and len({row["key"] for row in rows}) == 7, "seven exact collectors")
    priority = [[row["key"] + "-collector-stderr", row["outer_output"] + "/collector.stderr"]
                for row in rows]
    priority += [[row["key"] + "-" + side + "-runner",
                  row["qualification_output"] + "/processes/" + side + "/runner.json"]
                 for row in rows for side in ("torch", "native-a", "native-b")]
    need(current.ROLES["source"] == parent.ROLES["source"]
         and current.ROLES["native"] == priority + parent.ROLES["native"]
         and current.LIMIT == parent.LIMIT == 2097152
         and len(priority) == 28 and len(parent.ROLES["source"]) == 26
         and len(parent.ROLES["native"]) == 53 and len(current.ROLES["native"]) == 81
         and len({row[0] for row in current.ROLES["native"]}) == 81,
         "all original roles and order retained after exact 28 priority roles")
    checked("exact-seven-plus-twenty-one-priority-and-original-role-populations")
    prefix = config["original_scope"]
    for row in rows:
        pin = row["original_outer_receipt"]
        need(pin in config["files"], "original whole outer receipt declared")
        value = json.loads(bodies[pin["path"]])
        seal = value["complete_stream_sealing"]["complete_manifest"]["value"]
        stderr = seal["complete_streams"]["stderr"]
        need(seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS" and seal["raw_bytes_changed"] is False
             and stderr["path"] == prefix + "/" + row["outer_output"] + "/collector.stderr"
             and stderr["identity"] == row["original_stderr_identity"]
             and value["fixed_context"]["original_collector_output"] ==
                 prefix + "/" + row["qualification_output"],
             "exact stopped original stderr and original collector output paths")
    need(sum(row["original_stderr_identity"]["bytes"] for row in rows) == 13442,
         "complete seven original stderr byte census")
    checked("seven-whole-original-outer-receipts-bind-error-and-runner-directories")
    supervisor = bodies[roles["original_supervisor"]["path"]]
    need(b"(directory / 'runner.json').write_text" in supervisor and b"receipt['timed_out']" in supervisor
         and b"receipt['forced_cleanup']" in supervisor and b"finally:" in supervisor,
         "unchanged actual supervisor writes the original runner receipts")
    checked("unchanged-original-supervisor-runner-writer-source")
    current.controls(output)
    inherited = json.loads((output / "emitter-source-controls" / "report.json").read_bytes())
    need(inherited["passed_controls"] == 2 and inherited["actual_native"] is False
         and inherited["actual_Torch"] is False, "both unchanged real-file emitter controls")
    trial = output / "controlled-priority-files"
    trial.mkdir()
    expected = {}
    for index, (role, relative) in enumerate(priority):
        path = trial / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = encode(dict(controlled_SOURCE_fixture=True, role=role, ordinal=index,
                          actual_native=False, actual_Torch=False))
        path.write_bytes(raw)
        expected[role] = raw
    large = trial / "unified-qualification.json"
    large.write_bytes(b"x" * (current.LIMIT - 4096))
    stream = io.BytesIO()
    result = current.emit_complete_or_index(trial, current.ROLES["native"], stream)
    rendered = stream.getvalue()
    need(len(rendered) <= current.LIMIT and result["actual_console_bytes"] == len(rendered),
         "unchanged total actual rendered console limit")
    entries = result["entries"]
    need([row["role"] for row in entries[:28]] == [row[0] for row in priority]
         and all(row["mode"] == "complete" for row in entries[:28]),
         "all 28 small errors and receipts precede large original reports")
    need(next(row for row in entries if row["role"] == "unified-joint")["mode"] == "index-only",
         "large original report retains its complete readback and index")
    packets = [(label.decode(), json.loads(body)) for label, body in
               (line.split(b" ", 1) for line in rendered.splitlines())]
    for role, raw in expected.items():
        headers = [body for label, body in packets if label == current.PREFIX + "-COMPLETE"
                   and body["role"] == role]
        parts = [body for label, body in packets if label == current.PREFIX + "-PART"
                 and body["role"] == role]
        need(len(headers) == 1 and headers[0]["identity"] == identity(raw)
             and len(parts) == headers[0]["parts"], "complete priority file header and parts")
        restored = []
        for index, part in enumerate(parts):
            block = base64.b64decode(part["base64"], validate=True)
            need(part["index"] == index and len(block) == part["bytes"]
                 and hashlib.sha256(block).hexdigest() == part["sha256"], "exact priority part")
            restored.append(block)
        need(b"".join(restored) == raw, "whole priority file restored exactly")
    current.save(output / "controlled-priority-console.txt", rendered)
    checked("actual-file-28-priority-whole-body-reconstruction-before-large-report")
    after = {pin["path"]:fixed(root, pin)[1] for pin in config["files"]}
    need(after == facts, "all fixed original inputs remained byte and physically unchanged")
    return dict(schema="heptatorch.owner-seven.priority-error-emitter.source-report.v1",
        status="PASS_ACTUAL_CPYTHON_PRIORITY_ERROR_EMITTER_SOURCE_ONLY",
        actual_CPython=True, actual_file_IO=True, source_only=True,
        actual_native=False, actual_Torch=False, actual_HTTP=False,
        original_run_reexecuted=False, original_failure_reclassified=False,
        native_qualification=False, original_comparisons_changed=False,
        new_source_control_count=len(checks), original_emitter_control_count=2,
        priority_file_count=28, original_source_role_count=26, original_native_role_count=53,
        current_native_role_count=81, console_bytes_limit=current.LIMIT,
        complete_source_controls=checks, complete_original_emitter_controls=inherited,
        complete_compiled_inputs=compiled, complete_inputs_before=facts,
        complete_inputs_after=after, complete_priority_emitter_receipt=result)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated CPython3.12")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical SOURCE output")
    output.mkdir(parents=True)
    primary = None
    report = dict(schema="heptatorch.owner-seven.priority-error-emitter.source-report.v1",
                  status="FAIL_SOURCE_ONLY", source_only=True, actual_native=False,
                  actual_Torch=False, actual_HTTP=False)
    try:
        raw, input_fact = whole(args.input)
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
        report = run(root, json.loads(raw), output)
        report["complete_input"] = input_fact
    except BaseException as error:
        primary = error
        report["complete_error"] = "".join(traceback.format_exception(error))
    finally:
        target = output / "source-report.json"
        with target.open("xb") as stream:
            stream.write(encode(report))
        need(target.read_bytes() == encode(report), "whole saved SOURCE report")
        print(json.dumps(dict(status=report["status"], source_only=True, actual_native=False,
                              actual_Torch=False, report=identity(target.read_bytes())), sort_keys=True))
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
