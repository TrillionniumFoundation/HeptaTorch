#!/usr/bin/env python3
"""Check the exact current4403 client-only attribute insertion; never import a client."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

PREFIX = "continuation/main64_requires_grad_attribute_component_v1/"
SCHEMA = "heptatorch.current4403.requires-grad-attribute.static-input.v1"
STATUS = "PASS_CURRENT4403_REQUIRES_GRAD_ATTRIBUTE_SOURCE_STRUCTURE_ONLY"

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def identity(raw):
    return {
        "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }

def decode(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    def nonfinite(value):
        raise ValueError("nonfinite JSON value: " + value)
    text = raw.decode("utf-8", "strict")
    need(text.encode("utf-8") == raw, "complete UTF8 round trip")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)

def checked_read(root, relative, expected=None, maximum=None):
    need(type(relative) is str and relative != "", "relative source path")
    part = PurePosixPath(relative)
    need(not part.is_absolute() and part.as_posix() == relative, "canonical relative source path")
    need(all(x not in ("", ".", "..") for x in relative.split("/")), "source path components")
    path = root.joinpath(*part.parts)
    cursor = root
    for component in part.parts:
        cursor = cursor / component
        need(not cursor.is_symlink(), "source symlink")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source file")
        if expected is not None:
            need(set(expected) == {"path", "blob_sha", "bytes", "sha256"}, "full source pin")
            need(expected["path"] == relative and type(expected["bytes"]) is int, "source pin path/size")
            need(before.st_size == expected["bytes"], "source size before read")
            limit = expected["bytes"]
        else:
            need(type(maximum) is int and 0 <= before.st_size <= maximum, "bounded input size")
            limit = maximum
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(limit + 1)
        after = os.fstat(fd)
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(tuple(getattr(before, key) for key in fields) == tuple(getattr(after, key) for key in fields), "stable complete source")
        need(len(raw) == after.st_size and len(raw) <= limit, "complete source bytes")
        if expected is not None:
            need(identity(raw) == {key: expected[key] for key in ("blob_sha", "bytes", "sha256")}, "complete source identity")
        return raw
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12), "fixed CPython 3.12")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    need(sys.flags.optimize == 0, "original source assertions must remain enabled")
    need(re.fullmatch(r"[0-9a-f]{64}", args.input_sha256) is not None, "input digest")
    root = Path(args.repository_root).absolute()
    need(root.resolve() == root and root.is_dir() and not root.is_symlink(), "explicit repository root")
    need(args.input == PREFIX + "static/input.json", "fixed component input path")
    input_raw = checked_read(root, args.input, maximum=262144)
    need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "bound input digest")
    value = decode(input_raw)
    need(value["schema"] == SCHEMA and value["status"] == "SOURCE_ONLY_NOT_EXECUTED", "static input schema")
    need(value["namespace"] == PREFIX, "component namespace")
    roster = value["files"]
    need(type(roster) is list and len(roster) == value["file_count"], "complete fixed roster count")
    paths = [pin["path"] for pin in roster]
    need(len(paths) == len(set(paths)) and paths == sorted(paths), "unique sorted source roster")
    need(sum(pin["bytes"] for pin in roster) == value["full_file_bytes"], "complete source byte sum")
    data = {pin["path"]: checked_read(root, pin["path"], pin) for pin in roster}
    need(value["program"]["path"] in data, "self source in roster")
    need(Path(__file__).resolve() == root / value["program"]["path"], "exact checker placement")
    need(identity(data[value["program"]["path"]]) == {key: value["program"][key] for key in ("blob_sha", "bytes", "sha256")}, "checker source identity")
    need(all(pin["path"] in data for pin in value["donors"].values()), "all original donors present")
    output = Path(args.output).absolute()
    need(output.resolve() == output and not output.exists(), "fresh output")
    need(output != root and root not in output.parents and output not in root.parents, "output outside source repository")
    output.mkdir(parents=True, exist_ok=False)

    def audit(event, arguments):
        if event in ("subprocess.Popen", "os.system", "os.fork", "os.posix_spawn", "ctypes.dlopen") or event.startswith("socket.") or event.startswith("os.exec"):
            raise RuntimeError("source check forbids process/network/native execution: " + event)
        if event == "open":
            target, mode = arguments[0], arguments[1] or ""
            flags = arguments[2] if len(arguments) > 2 else 0
            writing = any(c in mode for c in "wax+") or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writing:
                need(not isinstance(target, int), "no descriptor write outside fixed report")
                absolute = Path(os.path.abspath(os.fsdecode(target)))
                need(absolute == output / "REPORT.json", "only the new source report may be written")
    sys.addaudithook(audit)

    manifest = decode(data[value["client14_manifest"]["path"]])
    materializer = decode(data[value["materializer_input"]["path"]])
    need(manifest["schema"] == "heptatorch.current4403.requires-grad-attribute.client14-source-component.v1", "client component schema")
    need(manifest["status"] == "SOURCE_CANDIDATE_NOT_EXECUTED", "component remains unqualified")
    need(manifest["current_materializer_input"] == value["materializer_input"], "actual source authority")
    need(manifest["HIA_boundary"]["final_census"] == materializer["final_census"] == value["final_census"], "unchanged declared census")
    need(manifest["HIA_boundary"]["original14_limits"] == materializer["original14_limits"] == value["original14_limits"], "all original limits")
    need(len(materializer["original14_limits"]) == 14 and len(materializer["source82_after"]) == 82, "original source domains")
    clients = manifest["clients"]
    need(len(clients) == 14 and [row["logical_path"] for row in clients] == sorted(materializer["client14"]), "exact final client14 names")
    need(manifest["before_client14_bytes"] == sum(row["before"]["bytes"] for row in clients) == 351053, "original current client bytes")
    need(manifest["after_client14_bytes"] == sum(row["after"]["bytes"] for row in clients) == 352637, "candidate client bytes")
    target = "heptatorch/_tensor.py"
    changed = []
    plain = {}
    expected_runtime = [value["program"], value["client14_manifest"], value["materializer_input"], value["native_manifest"], value["native_preparation"]]
    expected_runtime.extend(value["donors"].values())
    for row in clients:
        name = row["logical_path"]
        expected_runtime.extend((row["before"], row["after"]))
        need({key: row["before"][key] for key in ("blob_sha", "bytes", "sha256")} == materializer["client14"][name], "actual current before client identity")
        before_raw, after_raw = data[row["before"]["path"]], data[row["after"]["path"]]
        need(row["after"]["path"] == PREFIX + "after/client/" + name, "prepared current client layout")
        if name != target:
            need(before_raw == after_raw and row["body_changed"] is False, "unchanged complete sibling client")
        else:
            need(row["body_changed"] is True, "the one changed client")
            changed.append(name)
        compile(after_raw, str(root / row["after"]["path"]), "exec", dont_inherit=True)
        plain[name] = {"bytes": row["after"]["bytes"], "sha256": row["after"]["sha256"]}
    expected_map = {}
    for pin in expected_runtime:
        if pin["path"] in expected_map:
            need(expected_map[pin["path"]] == pin, "same-path source identity")
        expected_map[pin["path"]] = pin
    need([expected_map[path] for path in sorted(expected_map)] == roster, "exact runtime file union")
    need(changed == manifest["changed_clients"] == [target], "only one client changes")
    need(manifest["unchanged_client_count"] == 13, "thirteen unchanged clients")
    selected = next(row for row in clients if row["logical_path"] == target)
    before = data[selected["before"]["path"]].decode("utf-8", "strict")
    after = data[selected["after"]["path"]].decode("utf-8", "strict")

    transform_pin = value["donors"]["transform"]
    verifier_pin = value["donors"]["verifier"]
    transform = types.ModuleType("fixed_original_requires_grad_transform")
    verifier = types.ModuleType("fixed_original_requires_grad_verifier")
    exec(compile(data[transform_pin["path"]], str(root / transform_pin["path"]), "exec", dont_inherit=True), transform.__dict__)
    exec(compile(data[verifier_pin["path"]], str(root / verifier_pin["path"]), "exec", dont_inherit=True), verifier.__dict__)
    need(len(transform.ADDITION.encode("utf-8")) == 1584, "complete fixed insertion")
    donor_main = data[value["donors"]["main_client"]["path"]].decode("utf-8", "strict")
    need(donor_main.count(transform.ADDITION) == 1, "exact insertion exists in fixed main")
    need(transform.transform(before) == after and transform.inverse(after) == before, "whole forward/inverse")
    need(after.replace(transform.ADDITION, "", 1) == before, "every other original byte retained")
    verified = verifier.verify(
        before, after, transform.ADDITION,
        data[value["donors"]["upstream_setter"]["path"]].decode("utf-8", "strict"),
        data[value["donors"]["upstream_errors"]["path"]].decode("utf-8", "strict"),
    )
    need(verified["status"] == "PASS_FINITE_CLIENT_SOURCE_STRUCTURE_AND_WHOLE_BYTE_INVERSE", "unchanged original source verifier")
    need(verified["native_execution"] is False and verified["upstream_method_execution"] is False and verified["full_qualification"] is False, "source-only verifier scope")
    native_manifest = decode(data[value["native_manifest"]["path"]])
    need(native_manifest == plain, "original thirteen-case script bound to actual candidate fourteen")
    old_native_manifest = decode(data[value["donors"]["old_native_manifest"]["path"]])
    need(set(old_native_manifest) == set(native_manifest), "same original fourteen logical names")
    preparation = decode(data[value["native_preparation"]["path"]])
    need(preparation["status"] == "UNBOUND_NOT_EXECUTED" and preparation["original_case_count"] == 13, "native entry remains unbound")
    need(preparation["client_manifest"] == value["native_manifest"] and preparation["script"] == value["donors"]["regression"], "exact unchanged native script and new manifest")
    for field in ("actual_source", "actual_cold", "actual_native_image", "actual_native_image_sha256", "actual_complete_client14_root", "actual_native_regression"):
        need(preparation[field] is None, "no fabricated native authority")
    need(manifest["future_SOURCE_binding"]["production_source82_or_manifest_rebuilt"] is False, "component is not a production binding")
    report = {
        "schema": "heptatorch.current4403.requires-grad-attribute.static-report.v1",
        "status": STATUS,
        "input_identity": identity(input_raw),
        "complete_verified_files": roster,
        "source_file_count": len(roster),
        "source_file_bytes": sum(pin["bytes"] for pin in roster),
        "client14_before_bytes": 351053,
        "client14_after_bytes": 352637,
        "exact_added_bytes": 1584,
        "whole_current_client_forward_and_inverse": True,
        "unchanged_complete_clients": 13,
        "original_verifier": verified,
        "HIA_payloads_read": False,
        "HIA_files_changed": [],
        "current_NLL_and_all_other_original_client_bytes_preserved": True,
        "native_regression_script_imported_or_executed": False,
        "original_native_case_population": 13,
        "native_actual_bindings": None,
        "candidate_client_imported_or_instantiated": False,
        "SOURCE_producer_or_cold_or_native_or_Torch_executed": False,
        "production_SOURCE_binding_complete": False,
        "qualification": {"SOURCE": False, "cold": False, "native": False, "numerical": False, "whole_PyTorch": False},
        "actual_Python": {"implementation": sys.implementation.name, "version": list(sys.version_info[:3]), "isolated": sys.flags.isolated, "no_site": sys.flags.no_site, "optimize": sys.flags.optimize},
    }
    report_raw = (json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    report_path = output / "REPORT.json"
    with report_path.open("xb") as stream:
        stream.write(report_raw)
    print(json.dumps({"status": STATUS, "report": dict(path=str(report_path), **identity(report_raw)), "native_executed": False, "production_SOURCE_bound": False}, sort_keys=True, allow_nan=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
