#!/usr/bin/env python3
"""Apply or reverse the exact five-function native version query source change."""
import argparse
import base64
import gzip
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
    basis, output = Path(os.path.abspath(args.basis)), Path(os.path.abspath(args.output))
    home = Path(os.path.abspath(__file__)).parent
    no_links(basis); no_links(output); no_links(home)
    require(basis.is_dir() and output.parent.is_dir() and not output.exists(), "absent independent output required")
    require(output != basis and basis not in output.parents and output not in basis.parents, "independent source roots")
    watched = {}
    def bind(path, expected=None):
        raw, state = read(path, expected)
        key = str(path)
        if key in watched:
            require(watched[key] == state, "accepted input identity changed")
        watched[key] = state
        return raw
    index = parse(bind(home / "INPUTS.json"))
    require(index["schema"] == "heptatorch.native-version-query4.inputs.r40.v1", "fixed input schema")
    names = [row["path"] for row in index["files"]]
    require(len(names) == len(set(names)), "unique input names")
    assets = {row["path"]: bind(home / relative(row["path"]), row) for row in index["files"]}
    required = {"apply.py", "SOURCE_CONTRACT.json", "before-manifest.json", "after-manifest.json",
                "functions.json.gz.b64"}
    contract = parse(assets["SOURCE_CONTRACT.json"])
    require(contract["schema"] == "heptatorch.native-version-query4.source.r40.v1", "fixed source schema")
    layout_parts = contract["layout_parts"]
    require(isinstance(layout_parts, list) and layout_parts
            and len(set(layout_parts)) == len(layout_parts)
            and all(n.startswith("layouts.part") and n.endswith(".b64") for n in layout_parts),
            "fixed ordered layout parts")
    require(set(names) == required | set(layout_parts), "complete execution closure")
    function_raw = gzip.decompress(base64.b64decode(assets["functions.json.gz.b64"].strip(), validate=True))
    layout_raw = gzip.decompress(base64.b64decode(b"".join(assets[n].strip() for n in layout_parts), validate=True))
    require(pin(function_raw) == contract["decoded_functions"] and pin(layout_raw) == contract["decoded_layouts"],
            "whole decoded carriers")
    changes, layouts = parse(function_raw), parse(layout_raw)
    require(set(layouts) == {"before", "after"}, "two complete layouts")
    require({row["name"] for row in changes} == {"publicinspect_view_v1", "publicinspect_lookup_v1",
            "publicinspect_typed_body_v1", "publicinspect_frame_v1", "complex_command_refusal_v1"}
            and len(changes) == 5, "exact five whole-function changes")
    for row in changes:
        old, new = row["old"].encode(), row["new"].encode()
        require(pin(old) == row["before"] and pin(new) == row["after"], "whole function identity")
        value = old
        for edit in row["edits"]:
            a, b = edit["old"].encode(), edit["new"].encode()
            require(value.count(a) == 1, "unique forward literal")
            value = value.replace(a, b)
        require(value == new, "complete forward literal equality")
        for edit in reversed(row["edits"]):
            a, b = edit["old"].encode(), edit["new"].encode()
            require(value.count(b) == 1, "unique inverse literal")
            value = value.replace(b, a)
        require(value == old, "complete inverse literal equality")
    source = basis / "tools/current_runtime/source"
    builder_path, inspector_path = basis / "tools/current_runtime/build.py", basis / "tools/stack_budget/inspect_stack.py"
    builder_raw, inspector_raw = bind(builder_path, contract["builder"]), bind(inspector_path, contract["inspector"])
    B = types.ModuleType("fixed_complete_builder"); B.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), B.__dict__)
    require(B.LIMITS == contract["limits"], "all fourteen limits unchanged")
    start, finish = ("after", "before") if args.reverse else ("before", "after")
    starting, finishing = contract[start], contract[finish]
    manifest_raw = bind(source / "manifest.json", starting["manifest"])
    require(manifest_raw == assets[start+"-manifest.json"], "exact predecessor manifest")
    require(pin(assets[finish+"-manifest.json"]) == finishing["manifest"], "exact output manifest carrier")
    manifest = parse(manifest_raw)
    runtime, units, summary = B.check_sources(manifest, source, bind)
    require(pin(runtime) == starting["runtime"], "exact complete predecessor runtime")
    for key in ("functions", "blocks", "instructions", "global_exports", "units_planned"):
        require(summary[key] == starting["counts"][key], "predecessor source count " + key)
    source_calls = sum(t.decode() in u["imports"] for _, _, u in units
                       for body in u["definitions"].values() for t in B.CALL.findall(body))
    require(source_calls == starting["counts"]["external_calls"], "complete predecessor call census")
    wanted = {"manifest.json", manifest["runtime"]["path"]} | {e["path"] for e in manifest["units"]}
    membership = sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file())
    require(set(membership) == wanted, "complete source membership")
    parsed = B.parse_source(runtime); definitions = parsed["definitions"]; target = runtime
    for row in changes:
        frm, to = (row["new"], row["old"]) if args.reverse else (row["old"], row["new"])
        frm, to = frm.encode(), to.encode()
        require(definitions[row["name"]] == frm and target.count(frm) == 1, "exact changed body predecessor")
        target = target.replace(frm, to)
    inverse = target
    for row in reversed(changes):
        frm, to = (row["new"], row["old"]) if args.reverse else (row["old"], row["new"])
        frm, to = frm.encode(), to.encode()
        require(inverse.count(to) == 1, "unique complete changed body inverse")
        inverse = inverse.replace(to, frm)
    require(inverse == runtime and pin(target) == finishing["runtime"], "complete runtime forward and inverse")
    target_defs = B.parse_source(target)["definitions"]
    require(target_defs.keys() == definitions.keys(), "no function addition or deletion")
    changed = {row["name"] for row in changes}
    require(all(target_defs[n] == definitions[n] for n in definitions if n not in changed),
            "all 3901 other complete functions unchanged")
    originals = {e["name"]: (e, raw, u) for e, raw, u in units}
    def reconstruct(layout, defs):
        result = {}
        for row in layout:
            require(row["name"] in originals, "same named source units")
            entry, original, parsed_unit = originals[row["name"]]
            require(row["path"] == entry["path"], "fixed unit path")
            if row["name"] in B.SUPPORT:
                require(row["support"] is True and set(row) == {"name", "path", "support", "pin"},
                        "scoped unchanged support unit")
                body = original
            else:
                require(row["support"] is False and len(row["definitions"]) == len(set(row["definitions"])),
                        "unique complete ordinary definitions")
                require(all(n in defs for n in row["definitions"]), "all unit bodies come from exact runtime")
                body = row["prefix"].encode() + b"".join(defs[n] for n in row["definitions"])
            require(pin(body) == row["pin"] and row["path"] not in result, "exact reconstructed unit bytes")
            result[row["path"]] = body
        require(set(result) == {e["path"] for e in manifest["units"]}, "complete named partition")
        return result
    original_units = reconstruct(layouts[start], definitions)
    require(all(original_units[e["path"]] == raw for e, raw, _ in units), "complete predecessor layout bytes")
    target_units = reconstruct(layouts[finish], target_defs)
    target_manifest = assets[finish+"-manifest.json"]; target_obj = parse(target_manifest)
    require(set(target_units) == {e["path"] for e in target_obj["units"]}, "complete target source partition")
    require(all(pin(target_units[e["path"]])["sha256"] == e["sha256"] for e in target_obj["units"]),
            "every final manifest unit hash")
    for path, state in watched.items():
        require(read(Path(path), state)[1] == state, "inputs stable before writing")
    os.umask(0o077); output.mkdir(mode=0o700); written = {}
    def write(rel, raw):
        path = output / relative(rel); path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "short source write")
            stream.flush(); os.fsync(stream.fileno())
        actual, state = read(path); require(actual == raw, "complete output bytes")
        written[str(path)] = state
    for rel, raw in target_units.items():write("tools/current_runtime/source/"+rel, raw)
    write("tools/current_runtime/source/runtime.hepta", target)
    write("tools/current_runtime/source/manifest.json", target_manifest)
    write("tools/current_runtime/build.py", builder_raw)
    write("tools/stack_budget/inspect_stack.py", inspector_raw)
    def output_read(path, expected=None):
        raw, state = read(path, expected); require(written[str(path)] == state, "output identity unchanged")
        return raw
    final_source = output / "tools/current_runtime/source"
    nr, nu, ns = B.check_sources(target_obj, final_source, output_read)
    require(nr == target and B.LIMITS == contract["limits"], "complete final runtime and limits")
    for key in ("functions", "blocks", "instructions", "global_exports", "units_planned"):
        require(ns[key] == finishing["counts"][key], "target source count " + key)
    calls = sum(t.decode() in u["imports"] for _, _, u in nu
                for body in u["definitions"].values() for t in B.CALL.findall(body))
    require(calls == finishing["counts"]["external_calls"] <= 32768, "exact full-unit target call census")
    for path, state in watched.items():require(read(Path(path), state)[1] == state, "final input bytes and nine fields")
    for path, state in written.items():require(read(Path(path), state)[1] == state, "final output bytes and nine fields")
    require(sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()) == membership,
            "final predecessor membership")
    report = {"status": "PASS_EXACT_SOURCE_REVERSE" if args.reverse else "PASS_EXACT_SOURCE_FORWARD",
      "source_only": True, "native_compiler_or_image_executed": False, "source_check": ns, "external_calls": calls,
      "fixed_limits": B.LIMITS, "basis_runtime": starting["runtime"], "target_runtime": finishing["runtime"],
      "whole_runtime_and_all_unit_inverse": True, "changed_functions": 5, "unchanged_functions": 3901,
      "frontend_or_numerical_qualification_claimed": False,
      "all_input_output_bytes_nine_fields_unchanged": True, "input_states": watched, "output_states": written}
    write("report.json", encode(report))
    print(json.dumps({key:report[key] for key in("status","source_only","external_calls","target_runtime")},sort_keys=True))
if __name__ == "__main__":
    main()
