#!/usr/bin/env python3
"""Apply or reverse the exact F64 untracked-view audit call-target repair."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def parse(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, "duplicate JSON key")
            obj[key] = value
        return obj
    return json.loads(raw, object_pairs_hook=unique)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def no_links(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path")

def read(path, expected=None):
    path = Path(path)
    require(path.is_absolute(), "absolute file path required")
    no_links(path)
    with path.open("rb") as stream:
        first = os.fstat(stream.fileno())
        require(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "single-link regular file")
        physical = {key: str(getattr(first, key)) for key in PHYSICAL}
        raw = stream.read()
        require(physical == {key: str(getattr(os.fstat(stream.fileno()), key))
                             for key in PHYSICAL}, "file changed during read")
    no_links(path)
    require(physical == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL},
            "file replaced after read")
    if expected is not None:
        required = expected if isinstance(expected, str) else expected["sha256"]
        require(pin(raw)["sha256"] == required, "file SHA256 mismatch: " + str(path))
        if isinstance(expected, dict):
            require(len(raw) == expected["bytes"], "file length mismatch")
    return raw, {**pin(raw), "physical": physical}

def relative(text):
    p = PurePosixPath(text)
    require(isinstance(text, str) and text and not p.is_absolute()
            and ".." not in p.parts and "\\" not in text and str(p) == text,
            "canonical relative path required")
    return p

def main():
    require(not sys.flags.optimize, "optimized Python is unsupported")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    require(args.basis.is_absolute() and args.output.is_absolute(), "absolute roots required")
    basis = Path(os.path.abspath(args.basis))
    output = Path(os.path.abspath(args.output))
    home = Path(os.path.abspath(__file__)).parent
    no_links(basis); no_links(output); no_links(home)
    require(basis.is_dir() and output.parent.is_dir() and not output.exists(),
            "output must be absent and its parent must exist")
    require(output != basis and basis not in output.parents and output not in basis.parents,
            "independent source output required")
    watched = {}
    def bind(path, expected=None):
        raw, state = read(path, expected)
        key = str(path)
        if key in watched:
            require(watched[key] == state, "accepted identity changed")
        watched[key] = state
        return raw
    index = parse(bind(home / "INPUTS.json"))
    require(index["schema"] == "heptatorch.f64-untracked-view-audit.inputs.r40.v1",
            "exact input schema")
    names = [row["path"] for row in index["files"]]
    require(len(names) == len(set(names)) and set(names) == {
        "apply.py", "SOURCE_CONTRACT.json", "before.hepta", "after.hepta",
        "before-manifest.json", "after-manifest.json"}, "complete execution closure")
    assets = {row["path"]: bind(home / relative(row["path"]), row) for row in index["files"]}
    contract = parse(assets["SOURCE_CONTRACT.json"])
    require(contract["schema"] == "heptatorch.f64-untracked-view-audit.source.r40.v1",
            "exact source contract")
    old_body, new_body = assets["before.hepta"], assets["after.hepta"]
    require(pin(old_body) == contract["before_function"] and pin(new_body) == contract["after_function"],
            "whole-function carrier identity")
    a, b = contract["literal"]["old"].encode(), contract["literal"]["new"].encode()
    require(old_body.count(a) == new_body.count(b) == 1 and old_body.replace(a, b) == new_body
            and new_body.replace(b, a) == old_body, "single call-target exact inverse")
    before_manifest = assets["before-manifest.json"]
    after_manifest = assets["after-manifest.json"]
    require(pin(before_manifest) == contract["basis"]["manifest"]
            and pin(after_manifest) == contract["target"]["manifest"], "both exact manifests")
    source = basis / "tools/current_runtime/source"
    builder_path = basis / "tools/current_runtime/build.py"
    builder_raw = bind(builder_path, contract["builder"])
    inspector_path = basis / "tools/stack_budget/inspect_stack.py"
    inspector_raw = bind(inspector_path, contract["inspector"])
    B = types.ModuleType("fixed_complete_builder")
    B.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), B.__dict__)
    starting = contract["target"] if args.reverse else contract["basis"]
    finishing = contract["basis"] if args.reverse else contract["target"]
    expected_manifest = after_manifest if args.reverse else before_manifest
    target_manifest = before_manifest if args.reverse else after_manifest
    manifest_raw = bind(source / "manifest.json", starting["manifest"])
    require(manifest_raw == expected_manifest, "exact predecessor manifest bytes")
    manifest = parse(manifest_raw)
    runtime, units, summary = B.check_sources(manifest, source, bind)
    require(pin(runtime) == starting["runtime"], "complete predecessor runtime")
    wanted = {"manifest.json", manifest["runtime"]["path"]} | {e["path"] for e in manifest["units"]}
    membership = sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file())
    require(set(membership) == wanted, "complete source membership")
    frm, to = (new_body, old_body) if args.reverse else (old_body, new_body)
    require(runtime.count(frm) == 1, "exact complete function in runtime")
    target_runtime = runtime.replace(frm, to)
    require(pin(target_runtime) == finishing["runtime"] and target_runtime.replace(to, frm) == runtime,
            "complete aggregate forward/inverse bytes")
    unit_rel = contract["unit"]["path"]
    declaration = contract["added_import"].encode()
    transformed = {}
    for entry, raw, parsed in units:
        changed = raw
        if entry["path"] == unit_rel:
            require(raw.count(frm) == 1, "exact complete function in owning unit")
            changed = raw.replace(frm, to)
            if args.reverse:
                require(changed.count(declaration) == 1, "one added import for exact inverse")
                changed = changed.replace(declaration, b"", 1)
            else:
                require(declaration not in changed, "import already present")
                at = changed.index(b"\n", changed.index(b"\n") + 1) + 1
                require(changed[:at].splitlines()[1].startswith(b"exports("), "unit export envelope")
                changed = changed[:at] + declaration + changed[at:]
            expected = contract["unit"]["before" if args.reverse else "after"]
            require(pin(changed) == expected, "exact complete modified unit bytes")
        if entry["name"] in B.SUPPORT:
            require(changed == raw, "support bytes unchanged")
        transformed[entry["path"]] = changed
    target_obj = parse(target_manifest)
    require(set(transformed) == {e["path"] for e in target_obj["units"]}, "same complete source partition")
    for entry in target_obj["units"]:
        require(pin(transformed[entry["path"]])["sha256"] == entry["sha256"], "every target unit SHA256")
    for path, state in watched.items():
        require(read(Path(path), state)[1] == state, "all source and carrier inputs stable")
    os.umask(0o077)
    output.mkdir(mode=0o700)
    written = {}
    def write(rel, raw):
        path = output / relative(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "short source write")
            stream.flush(); os.fsync(stream.fileno())
        actual, state = read(path)
        require(actual == raw, "complete output bytes")
        written[str(path)] = state
    base_rel = "tools/current_runtime/source/"
    for rel, raw in transformed.items():
        write(base_rel + rel, raw)
    write(base_rel + "runtime.hepta", target_runtime)
    write(base_rel + "manifest.json", target_manifest)
    write("tools/current_runtime/build.py", builder_raw)
    write("tools/stack_budget/inspect_stack.py", inspector_raw)
    out_source = output / "tools/current_runtime/source"
    def output_read(path, expected=None):
        raw, state = read(path, expected)
        require(written[str(path)] == state, "output identity changed")
        return raw
    nr, nu, ns = B.check_sources(target_obj, out_source, output_read)
    require(nr == target_runtime, "whole target body equality")
    counts = contract["source_counts"]
    for key in ("functions", "blocks", "instructions", "global_exports"):
        require(ns[key] == counts[key], "fixed source count: " + key)
    require(ns["units_planned"] == counts["units"], "fixed unit count")
    calls = sum(t.decode() in parsed["imports"] for _, _, parsed in nu
                for body in parsed["definitions"].values() for t in B.CALL.findall(body))
    require(calls == counts["external_calls"] == 32768, "all-unit external call count")
    for path, state in watched.items():
        require(read(Path(path), state)[1] == state, "final input bytes and nine fields")
    for path, state in written.items():
        require(read(Path(path), state)[1] == state, "final output bytes and nine fields")
    require(sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()) == membership,
            "final source membership")
    report = {"status": "PASS_EXACT_SOURCE_REVERSE" if args.reverse else "PASS_EXACT_SOURCE_FORWARD",
              "source_only": True, "native_compiler_or_image_executed": False,
              "source_check": ns, "external_calls": calls, "fixed_limits": B.LIMITS,
              "basis_runtime": starting["runtime"], "target_runtime": finishing["runtime"],
              "whole_function_inverse": True, "only_one_call_target_and_import_changed": True,
              "all_input_output_bytes_nine_fields_unchanged": True,
              "input_states": watched, "output_states": written}
    write("report.json", encode(report))
    print(json.dumps({key: report[key] for key in
                      ("status", "source_only", "external_calls", "target_runtime")}, sort_keys=True))
if __name__ == "__main__":
    main()
