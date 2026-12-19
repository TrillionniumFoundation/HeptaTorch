#!/usr/bin/env python3
"""Compose the fixed3870 runtime with original scalar67 step-word bodies; source only."""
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
PARENT = dict(bytes=12638503, sha256="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d")
SOURCE = dict(bytes=12706504, sha256="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6")
COMPONENT = dict(bytes=477385, sha256="593acf9679854b60b679a2cb0cbd19b288fcbf56390f432ca3393e8bef1a6e9a")
FACTS = dict(bytes=3838139, sha256="39c1ac14a8b5ec2d773cfdcd39bfc16d95dcf6ee29cbe9f4e3e2dcca84030659")
DONORS = dict(bytes=617172, sha256="7da58065fdb15e703065809b686fdb0bef32f163eaf0397cf1d4ccadf78f50c8")
CURRENT_FACTS = dict(bytes=3853553, sha256="3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5")
CURRENT_FACTS_CANONICAL = dict(bytes=3853553, sha256="1c1b1ade975e443b170490d771b310f999ec56c550893ca4f7bd316048cfc574")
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
    need(index["schema"] == "heptatorch.main3884-step64.source-lock.v1",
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
        "donor-inputs.json": DONORS, "facts.json": CURRENT_FACTS,
        "owners.hepta": OWNER, "rng03.hepta": RNG,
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
    need(len(done) == 3912, "all3884+18+10 complete scoped functions")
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

def replay_body_edits(row, basis):
    need(basis == row["complete_before"].encode("ascii"), "entire donor basis body")
    current, events = basis, []
    for ordinal, edit in enumerate(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and before != after and edit["ordinal"] == ordinal
             and pin(current) == edit["before_source"], "ordered full donor source edit")
        positions = []
        at = current.find(before)
        while at >= 0:
            positions.append(at)
            at = current.find(before, at + len(before))
        need(len(positions) == edit["count"] and positions == edit["before_offsets"],
             "complete donor edit occurrence census")
        previous = current
        current = current.replace(before, after)
        after_positions = [p + i * (len(after) - len(before)) for i, p in enumerate(positions)]
        need(after_positions == edit["after_offsets"] and pin(current) == edit["after_source"],
             "complete changed donor source identity and coordinates")
        need(current.replace(after, before) == previous, "whole donor global inverse")
        pieces, cursor = [], 0
        for start in after_positions:
            need(current[start:start + len(after)] == after, "exact donor inverse range")
            pieces.extend((current[cursor:start], before))
            cursor = start + len(after)
        pieces.append(current[cursor:])
        need(b"".join(pieces) == previous, "whole donor coordinate inverse")
        events.append(dict(ordinal=ordinal, before=pin(previous), after=pin(current),
                           occurrences=len(positions), global_inverse=True, coordinate_inverse=True))
    need(current == row["complete_after"].encode("ascii"), "complete derived donor result")
    return current, events

def compose(parent, output, inputs):
    composition = document(inputs["composition.json"])
    facts = document(inputs["parent-facts.json"])
    current_facts = document(inputs["facts.json"])
    donors = document(inputs["donor-inputs.json"])
    old = read(parent)
    need(pin(old) == PARENT and facts["source"] == PARENT, "whole exact current3870 parent")
    need(composition["schema"] == "heptatorch.current3884-step64.component.v1"
         and composition["parent"] == PARENT and composition["parent_functions"] == 3870
         and composition["functions"] == 3884 and composition["new_protocol"] == "HTOPT067"
         and composition["protocol_magic_decimal"] == "3978420459511174216"
         and composition["legacy_protocols_unchanged"] == ["HTOPT064", "HTOPT065", "HTOPT066"],
         "entire fixed scalar67 component and unchanged three prior protocol domains")
    need(current_facts["source"] == SOURCE and pin(encode(current_facts)) == CURRENT_FACTS_CANONICAL,
         "whole current facts retain separate raw and canonical JSON identities")
    B = module(HERE / "checkers/basis-dense-builder.py", "step64_original_dense")
    S = module(HERE / "checkers/basis-source-checker.py", "step64_original_source")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "step64_original_ssa")
    before = B.parse_source(old)
    need(before["functions"] == 3870 and list(before["definitions"]) ==
         [row["name"] for row in facts["core"]], "all3870 current names and order")
    fact_by_name = {row["name"]: row for row in facts["core"]}
    need(len(fact_by_name) == len(facts["core"]) == 3870, "unique entire parent fact population")
    for name, body in before["definitions"].items():
        need(pin(body) == fact_by_name[name]["body"] and
             [list(x) for x in before["signatures"][name]] ==
             [[t.encode("ascii") for t in x] for x in fact_by_name[name]["ABI"]],
             "whole original body and ABI: " + name)
    need(old.startswith(composition["old_header_preserved"].encode("ascii")),
         "complete original aggregate header retained")
    need(donors["donor_publication"] == composition["donor_publication"]
         and set(donors["complete_donor_files"]) == set(composition["donor_files"])
         and len(composition["donor_files"]) == 39, "fixed complete39 donor inputs")
    for name, wanted in composition["donor_files"].items():
        row = donors["complete_donor_files"][name]
        need(row["blob_sha"] == wanted["blob_sha"] and row["ref"] == composition["donor_publication"]
             and pin(row["raw"].encode("ascii")) == {k:wanted[k] for k in ("bytes", "sha256")}
             and row["identity"] == {k:wanted[k] for k in ("bytes", "sha256")},
             "entire fixed original donor: " + name)
    need(set(donors["parent_complete_basis"]) == set(composition["complete_original_basis_identities"])
         and len(composition["complete_original_basis_identities"]) == 19,
         "complete nineteen original current basis bodies")
    for name, wanted in composition["complete_original_basis_identities"].items():
        row = donors["parent_complete_basis"][name]
        need(before["definitions"][name] == row["raw"].encode("ascii")
             and pin(before["definitions"][name]) == wanted == row["identity"]
             and fact_by_name[name] == row["complete_parent_fact"],
             "whole current basis and exact original fact: " + name)
    need(len(composition["complete_direct_dependency_facts"]) == 68
         and len({row["name"] for row in composition["complete_direct_dependency_facts"]}) == 68,
         "complete68 direct original dependency fact population")
    for row in composition["complete_direct_dependency_facts"]:
        need(row == fact_by_name[row["name"]], "whole direct dependency body and ABI: " + row["name"])
    order = composition["append_order"]
    need(len(order) == len(set(order)) == len(composition["complete_additions"]) == 14
         and set(order) == set(composition["complete_additions"])
         and [r["name"] for r in composition["complete_derivations"]] == order,
         "complete fourteen ordered nonduplicated new functions")
    derivations = []
    for row in composition["complete_derivations"]:
        name = row["name"]
        expected = composition["complete_additions"][name].encode("ascii")
        donor = donors["complete_donor_files"][row["donor_path"]]["raw"].encode("ascii")
        need(expected == donor == row["complete_after"].encode("ascii") and name not in before["definitions"],
             "complete unmodified donor addition: " + name)
        if "basis" in row:
            result, events = replay_body_edits(row, before["definitions"][row["basis"]])
            need(result == expected, "complete donor derivation reproduced: " + name)
            derivations.append(dict(name=name, basis=row["basis"], whole_body=pin(result), edits=events))
        else:
            literal = donors["complete_donor_files"]["compose.py"]["raw"].encode("ascii")
            start, size = row["literal_offset"], row["literal_bytes"]
            need(pin(literal) == row["literal_source"] and literal[start:start + size] == expected
                 and size == len(expected) and literal.count(expected) == 1,
                 "whole original literal-source donor function: " + name)
            derivations.append(dict(name=name, literal_source=pin(literal),
                                    literal_offset=start, literal_bytes=size, whole_body=pin(expected)))
    dispatch = composition["complete_dispatch_edits"]
    need([r["name"] for r in dispatch] == ["entry", "frame_valid"]
         and set(composition["complete_old_dispatchers"]) ==
             set(composition["complete_replacements"]) == {"entry", "frame_valid"},
         "only the two complete public protocol dispatchers")
    for row in dispatch:
        name = row["name"]
        need(before["definitions"][name] == composition["complete_old_dispatchers"][name].encode("ascii"),
             "whole parent dispatcher before replacement")
        result, events = replay_body_edits(row, before["definitions"][name])
        need(result == composition["complete_replacements"][name].encode("ascii")
             == donors["complete_donor_files"]["source-v3/functions/" + name + ".hepta"]["raw"].encode("ascii"),
             "entire fixed donor dispatcher")
        derivations.append(dict(name=name, whole_body=pin(result), edits=events))
    edits = [dict(name=row["name"], before=row["complete_before"], after=row["complete_after"]) for row in dispatch]
    core, coordinates = replace_bodies(old, edits, "before", "after")
    suffix = b"".join(composition["complete_additions"][name].encode("ascii") for name in order)
    need(pin(suffix) == composition["append_identity"], "complete14 original donor suffix")
    current = core + suffix
    need(pin(current) == SOURCE and current.endswith(suffix), "exact complete3884 source")
    restored, _ = replace_bodies(core, edits, "after", "before")
    need(restored == old, "entire original3870 global inverse")
    pieces, cursor = [], 0
    for row in coordinates:
        edit = next(e for e in edits if e["name"] == row["name"])
        at, size = row["after_offset"], row["after_bytes"]
        need(core[at:at + size] == edit["after"].encode("ascii"), "exact whole dispatcher inverse coordinate")
        pieces.extend((core[cursor:at], edit["before"].encode("ascii")))
        cursor = at + size
    pieces.append(core[cursor:])
    need(b"".join(pieces) == old, "entire original3870 coordinate inverse")
    after = B.parse_source(current)
    need(after["functions"] == 3884 and list(after["definitions"]) == list(before["definitions"]) + order,
         "all3884 complete function definitions and exact append order")
    changed_names = [name for name in before["definitions"]
                     if after["definitions"][name] != before["definitions"][name]]
    need(changed_names == ["entry", "frame_valid"], "exact two changed original full bodies in source order")
    for name in before["definitions"]:
        need(after["signatures"][name] == before["signatures"][name], "all3870 original ABIs retained")
        if name not in changed_names:
            need(after["definitions"][name] == before["definitions"][name], "all3868 other complete bodies retained")
    for name, text in {**composition["complete_replacements"], **composition["complete_additions"]}.items():
        need(after["definitions"][name] == text.encode("ascii"), "whole frozen final body: " + name)
    need([row["name"] for row in current_facts["core"]] == list(after["definitions"]),
         "complete ordered new source facts")
    for ordinal, (name, body) in enumerate(after["definitions"].items()):
        call_names = [v.decode("ascii") for v in B.CALL.findall(body)]
        actual = dict(name=name, ordinal=ordinal, body=pin(body),
                      header=body[:body.index(b"\n") + 1].decode("ascii"),
                      ABI=[[v.decode("ascii") for v in part] for part in after["signatures"][name]],
                      instructions=body.count(b" = "), blocks=len(re.findall(rb"^block ", body, re.M)),
                      calls=[[target, call_names.count(target)] for target in sorted(set(call_names))],
                      call_sites=len(call_names))
        need(actual == current_facts["core"][ordinal], "complete independently recomputed current fact: " + name)
    support = {"rng03": B.parse_source(inputs["rng03.hepta"], unit=True),
               "owners": B.parse_source(inputs["owners.hepta"], unit=True)}
    need(support["rng03"]["functions"] == 18 and support["owners"]["functions"] == 10
         and len(support["owners"]["imports"]) == 21
         and composition["Owner_source"] == OWNER and composition["RNG_source"] == RNG,
         "entire original support functions and21 Owner imports")
    rows = []
    for scope, parsed in {"aggregate": after, **support}.items():
        for name, body in parsed["definitions"].items():
            S.check_function(name, body)
            highest = A.highest_slot(body)
            need(highest <= 2047, "original SSA ceiling: " + scope + "::" + name)
            rows.append(dict(scope=scope, function=name, whole_body=pin(body),
                             highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate": after, **support})
    need(sum(row["calls"] for row in calls) == 43559
         and sum(row["calls"] for row in calls if row["scope"] == "aggregate") == 43454,
         "all actual core and scoped source call sites")
    stage = dict(name="scalar67-step-word", before=PARENT, after=SOURCE, coordinates=coordinates,
                 suffix=pin(suffix), global_inverse=True, coordinate_inverse=True)
    write(output / "aggregate.hepta", current)
    write(output / "composition.json", encode(dict(source=SOURCE, stages=[stage],
                                                   complete_body_derivations=derivations)))
    need(read(parent) == old, "entire parent remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "all immutable source package files remain unchanged")
    report = dict(
        schema="heptatorch.main3884-step64.actual-Python-source-admission.v1",
        status="PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY",
        parent=PARENT, source=SOURCE, functions=3884, parent_functions=3870,
        unchanged_parent_functions=3868, changed_parent_functions=changed_names,
        added_functions=order, complete_stage_inverses=[stage],
        complete_original_donor_derivations=derivations, complete_parent_inverse=True,
        all_original_ABIs_preserved=True, complete_current_facts_recomputed=True,
        parent_facts_raw=pin(inputs["parent-facts.json"]),
        current_facts_raw=pin(inputs["facts.json"]),
        current_facts_canonical=pin(encode(current_facts)),
        complete_original_source_and_SSA_checks=rows, complete_scoped_calls=calls,
        complete_support=dict(owners=OWNER, rng03=RNG, Owner_imports=21),
        source_inputs={n:pin(r) for n,r in sorted(inputs.items())},
        original_native_limits=composition["original_native_limits"],
        original_packing_limits=composition["original_packing_limits"],
        original_Python_checkers_executed=True, complete_source_inputs_unchanged=True,
        all_original_case_objects_unchanged=True, original_Adam16_gate_unchanged=True,
        original_protocols_64_65_66_unchanged=True, new_protocol="HTOPT067",
        step_domain=composition["step_domain"],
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
                              functions=3884, source_report=parts["whole"],
                              report_parts=len(parts["parts"]), native_executed=False,
                              qualification="HOLD"), sort_keys=True), flush=True)
        return 0
    except Exception as error:
        failure = dict(schema="heptatorch.main3884-step64.source-failure.v1",
                       status="FAIL_SOURCE_ADMISSION", error_type=type(error).__name__,
                       error=str(error), complete_traceback=traceback.format_exc(),
                       compiler_executed=False, native_executed=False, Torch_executed=False)
        write(output / "source.failure.json", encode(failure))
        print(json.dumps(dict(status=failure["status"], error_type=type(error).__name__,
                              error=str(error)), sort_keys=True), file=sys.stderr, flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
