#!/usr/bin/env python3
"""Compose the fixed c55d runtime with frozen wide Adam components; source only."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=12195074, sha256="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53")
SOURCE = dict(bytes=12638503, sha256="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d")
COMPONENT = dict(bytes=1389315, sha256="ea20f698cb14184433319a9f8295a88bdc773aa4ff5da55a889595c14c31a1e6")
FACTS = dict(bytes=3744977, sha256="8149341040db912dfc111f417afc4257e206e6de0ab2df23375f4e66f5d5958a")
DONORS = dict(bytes=1149703, sha256="2d1695113e74c39a70410880467cadaa84831320c8960c854521ddbe724d4df8")
OWNER = dict(bytes=26483, sha256="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19")
RNG = dict(bytes=23515, sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
CHECKERS = {
    "checkers/basis-dense-builder.py": dict(bytes=18770, sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),
    "checkers/basis-source-checker.py": dict(bytes=9493, sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
    "checkers/basis-ssa-slot-checker.py": dict(bytes=3762, sha256="512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
}
PHYSICAL = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
CALL = re.compile(rb"^  (.+) = call\(([^)]*)\) \{\"function\"\s*:\s*\"(" + NAME + rb")\"\}$")
PART_LIMIT = 900000

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")

def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out

def document(raw):
    return json.loads(raw, object_pairs_hook=unique)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and
         all(getattr(before, k) == getattr(after, k) for k in PHYSICAL),
         "stable complete input: " + str(path))
    return raw

def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(read(path) == raw, "entire written payload read back: " + str(path))

def package():
    index_raw = read(HERE / "source-lock.json")
    index = document(index_raw)
    need(index["schema"] == "heptatorch.current-c55d-wide-adam.source-lock.v1",
         "exact new source package schema")
    expected = {**index["files"], "source-lock.json": pin(index_raw)}
    paths = list(HERE.rglob("*"))
    need(all(not p.is_symlink() for p in paths), "no package symlinks")
    actual = {p.relative_to(HERE).as_posix() for p in paths if p.is_file()}
    need(actual == set(expected), "complete fixed source package population")
    result = {}
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and
             relative.as_posix() == name, "canonical relative input")
        raw = read(HERE / relative)
        need(pin(raw) == wanted and stat.S_IMODE((HERE / relative).stat().st_mode) == 0o644,
             "entire source identity/mode: " + name)
        result[name] = raw
    for name, wanted in {
        "composition.json": COMPONENT, "parent-facts.json": FACTS,
        "donor-inputs.json": DONORS, "owners.hepta": OWNER, "rng03.hepta": RNG,
        **CHECKERS,
    }.items():
        need(pin(result[name]) == wanted, "fixed complete production input: " + name)
    return result

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def replace_bodies(raw, edits, source_key, target_key):
    rows = []
    for edit in edits:
        old = edit[source_key].encode("ascii")
        new = edit[target_key].encode("ascii")
        need(raw.count(old) == 1, "one complete original body: " + edit["name"])
        rows.append((raw.index(old), old, new, edit["name"]))
    rows.sort()
    pieces, cursor, delta, coordinates = [], 0, 0, []
    for at, old, new, name in rows:
        need(at >= cursor, "disjoint entire function ranges")
        pieces.extend((raw[cursor:at], new))
        coordinates.append(dict(name=name, before_offset=at, after_offset=at + delta,
                                before_bytes=len(old), after_bytes=len(new)))
        cursor = at + len(old)
        delta += len(new) - len(old)
    pieces.append(raw[cursor:])
    return b"".join(pieces), coordinates

def scoped_calls(modules):
    providers = {name: "aggregate" for name in modules["aggregate"]["definitions"]}
    for scope in ("rng03", "owners"):
        for name in modules[scope]["exports"]:
            need(name not in providers, "unique global export")
            providers[name] = scope
    graph, rows = {}, []
    for scope, parsed in modules.items():
        for name, raw in parsed["definitions"].items():
            types = {}
            def declare(text):
                if not text or text == b"_":
                    return
                if text.startswith(b"("):
                    need(text.endswith(b")"), "whole multi-result declaration")
                    text = text[1:-1]
                for part in text.split(b","):
                    match = re.fullmatch(rb"(" + NAME + rb"):(" + NAME + rb")", part)
                    need(match is not None, "whole typed declaration")
                    key, kind = match.groups()
                    need(key not in types or types[key] == kind, "consistent value type")
                    types[key] = kind
            for line in raw.splitlines():
                if line.startswith((b"fn ", b"block ")):
                    match = re.match(rb"^[^(]+\(([^)]*)\)", line)
                    need(match is not None, "complete header")
                    declare(match[1])
                elif line.startswith(b"  ") and b" = " in line:
                    declare(line[2:line.index(b" = ")])
            targets, count = set(), 0
            for line in raw.splitlines():
                if b" = call(" not in line:
                    continue
                match = CALL.fullmatch(line)
                need(match is not None, "entire call instruction")
                target = match[3].decode("ascii")
                target_scope = scope if target in parsed["definitions"] else providers.get(target)
                need(target_scope is not None, "complete callee provider: " + target)
                signature = modules[target_scope]["signatures"][target]
                if target_scope != scope and scope != "aggregate":
                    need(parsed["imports"].get(target) == signature, "exact support import ABI")
                arguments = match[2].split(b",") if match[2] else []
                need(all(arg in types for arg in arguments), "all arguments declared")
                results = tuple(part.split(b":")[1] for part in match[1].split(b","))
                need(tuple(types[arg] for arg in arguments) == signature[0] and
                     results == signature[1], "exact call/result ABI: " + name + " -> " + target)
                targets.add(target_scope + "::" + target)
                count += 1
            graph[scope + "::" + name] = sorted(targets)
            rows.append(dict(scope=scope, function=name, whole_body=pin(raw), calls=count,
                             callees=sorted(targets)))
    done, active = set(), set()
    def visit(node):
        need(node not in active and node in graph, "whole scoped DAG")
        if node in done:
            return
        active.add(node)
        for child in graph[node]:
            visit(child)
        active.remove(node)
        done.add(node)
    for node in graph:
        visit(node)
    need(len(done) == 3898, "all3870+18+10 complete scoped functions")
    return rows

def write_report_parts(output, name, raw):
    parts, assembled = [], bytearray()
    for offset in range(0, len(raw), PART_LIMIT):
        piece = raw[offset:offset + PART_LIMIT]
        piece.decode("utf-8", "strict")
        path = name + ".parts/part-" + format(len(parts), "04d") + ".json.txt"
        write(output / path, piece)
        parts.append(dict(ordinal=len(parts), offset=offset, path=path, **pin(piece)))
        assembled.extend(read(output / path))
    need(bytes(assembled) == raw and all(0 < p["bytes"] <= PART_LIMIT for p in parts),
         "all ordered UTF8 parts reconstruct the complete report")
    index = dict(schema="heptatorch.lossless-ordered-utf8-source-report.v1",
                 whole_path=name, whole=pin(raw), maximum_part_bytes=PART_LIMIT,
                 parts=parts, complete_original_report_retained=True,
                 all_part_payloads_read_back=True, whole_reconstruction_exact=True)
    write(output / (name + ".parts/index.json"), encode(index))
    return index

def compose(parent, output, inputs):
    composition = document(inputs["composition.json"])
    facts = document(inputs["parent-facts.json"])
    old = read(parent)
    need(pin(old) == PARENT and facts["source"] == PARENT, "whole exact current c55d parent")
    B = module(HERE / "checkers/basis-dense-builder.py", "wide_adam_original_dense")
    S = module(HERE / "checkers/basis-source-checker.py", "wide_adam_original_source")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "wide_adam_original_ssa")
    before = B.parse_source(old)
    need(before["functions"] == 3777 and list(before["definitions"]) ==
         [row["name"] for row in facts["core"]], "all3777 current names/order")
    fact_by_name = {row["name"]: row for row in facts["core"]}
    for name, body in before["definitions"].items():
        need(pin(body) == fact_by_name[name]["body"] and
             [list(x) for x in before["signatures"][name]] ==
             [[t.encode("ascii") for t in x] for x in fact_by_name[name]["ABI"]],
             "whole original body and ABI: " + name)
    need(len(composition["stages"]) == 6 and
         len(composition["changed_parent_functions"]) == 20 and
         len(composition["added_functions"]) == 93, "exact six-stage component")
    for name, text in composition["complete_old_originals"].items():
        need(before["definitions"][name] == text.encode("ascii"), "complete existing body before change")
    current, stage_reports = old, []
    for stage in composition["stages"]:
        previous = current
        changed = [e for e in stage["edits"] if e["kind"] == "replace"]
        added = [e for e in stage["edits"] if e["kind"] == "add"]
        core, coordinates = replace_bodies(current, changed, "before", "after")
        suffix = b"".join(e["after"].encode("ascii") for e in added)
        current = core + suffix
        inverse, _ = replace_bodies(core, changed, "after", "before")
        need(inverse == previous, "complete whole global stage inverse: " + stage["name"])
        parts, cursor = [], 0
        for row in coordinates:
            edit = next(e for e in changed if e["name"] == row["name"])
            at, size = row["after_offset"], row["after_bytes"]
            need(core[at:at+size] == edit["after"].encode("ascii"), "exact inverse coordinate")
            parts.extend((core[cursor:at], edit["before"].encode("ascii")))
            cursor = at + size
        parts.append(core[cursor:])
        need(b"".join(parts) == previous, "complete coordinate stage inverse")
        stage_reports.append(dict(name=stage["name"], before=pin(previous), after=pin(current),
                                  coordinates=coordinates, suffix=pin(suffix),
                                  global_inverse=True, coordinate_inverse=True))
    need(pin(current) == SOURCE, "exact independently constructed3870 source")
    write(output / "aggregate.hepta", current)
    write(output / "composition.json", encode(dict(source=SOURCE, stages=stage_reports)))
    restored = current
    for stage in reversed(composition["stages"]):
        suffix = b"".join(e["after"].encode("ascii") for e in stage["edits"] if e["kind"] == "add")
        need(suffix and restored.endswith(suffix), "complete trailing helper suffix")
        restored, _ = replace_bodies(restored[:-len(suffix)],
                                    [e for e in stage["edits"] if e["kind"] == "replace"], "after", "before")
    need(restored == old, "entire original c55d source inverse")
    after = B.parse_source(current)
    need(after["functions"] == 3870 and
         [n for n in after["definitions"] if n not in before["definitions"]] ==
         composition["added_functions"], "all3870 complete definitions")
    changed_names = [n for n in before["definitions"] if after["definitions"][n] != before["definitions"][n]]
    need(set(changed_names) == set(composition["changed_parent_functions"]) and len(changed_names) == 20,
         "only twenty exact original bodies changed")
    for name in before["definitions"]:
        need(after["signatures"][name] == before["signatures"][name], "all3777 original ABIs unchanged")
        if name not in changed_names:
            need(after["definitions"][name] == before["definitions"][name], "all3757 other full bodies unchanged")
    for key in ("complete_final_replacements", "complete_final_additions"):
        for name, text in composition[key].items():
            need(after["definitions"][name] == text.encode("ascii"), "complete frozen final body")
    support = {"rng03": B.parse_source(inputs["rng03.hepta"], unit=True),
               "owners": B.parse_source(inputs["owners.hepta"], unit=True)}
    need(support["rng03"]["functions"] == 18 and support["owners"]["functions"] == 10 and
         len(support["owners"]["imports"]) == 21, "original support functions and21 imports")
    rows = []
    for scope, parsed in {"aggregate": after, **support}.items():
        for name, body in parsed["definitions"].items():
            S.check_function(name, body)
            highest = A.highest_slot(body)
            need(highest <= 2047, "original SSA ceiling: " + scope + "::" + name)
            rows.append(dict(scope=scope, function=name, whole_body=pin(body),
                             highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate": after, **support})
    need(read(parent) == old, "complete parent remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "all complete immutable package files remain unchanged")
    report = dict(
        schema="heptatorch.current-c55d-wide-adam.actual-Python-source-admission.v1",
        status="PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY",
        parent=PARENT, source=SOURCE, functions=3870, parent_functions=3777,
        unchanged_parent_functions=3757, changed_parent_functions=changed_names,
        added_functions=composition["added_functions"], complete_stage_inverses=stage_reports,
        complete_parent_inverse=True, all_original_ABIs_preserved=True,
        complete_original_source_and_SSA_checks=rows, complete_scoped_calls=calls,
        complete_support=dict(owners=OWNER, rng03=RNG, Owner_imports=21),
        source_inputs={n: pin(r) for n, r in sorted(inputs.items())},
        original_native_limits=composition["original_native_limits"],
        original_packing_limits=composition["original_packing_limits"],
        original_Python_checkers_executed=True, complete_source_inputs_unchanged=True,
        all_original_case_objects_unchanged=True, original_Adam16_gate_unchanged=True,
        previous_four_platform_math_differences_preserved=composition["prior_four_platform_math_differences_identity"],
        compiler_executed=False, linker_executed=False, HIA_executed=False, native_executed=False,
        Torch_executed=False, partition_64_objects_verified=False, native_image=None,
        previous_numerical_qualification_transferred=False, qualification="HOLD")
    raw = encode(report)
    write(output / "source-admission.json", raw)
    parts = write_report_parts(output, "source-admission.json", raw)
    return report, parts

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke CPython -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = package()
    parent = args.parent.resolve(strict=True)
    output = args.output.resolve()
    need(output != HERE and HERE not in output.parents and output not in parent.parents,
         "fresh output outside immutable source inputs")
    output.mkdir(parents=True, exist_ok=False)
    try:
        report, parts = compose(parent, output, inputs)
        print(json.dumps(dict(schema=report["schema"], status=report["status"], source=SOURCE,
                              functions=3870, source_report=parts["whole"],
                              report_parts=len(parts["parts"]), native_executed=False,
                              qualification="HOLD"), sort_keys=True), flush=True)
        return 0
    except Exception as error:
        failure = dict(schema="heptatorch.current-c55d-wide-adam.source-failure.v1",
                       status="FAIL_SOURCE_ADMISSION", error_type=type(error).__name__,
                       error=str(error), complete_traceback=traceback.format_exc(),
                       compiler_executed=False, native_executed=False, Torch_executed=False)
        write(output / "source.failure.json", encode(failure))
        print(json.dumps(dict(status=failure["status"], error_type=type(error).__name__,
                              error=str(error)), sort_keys=True), file=sys.stderr, flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
