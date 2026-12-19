#!/usr/bin/env python3
"""Compose the exact3908 forwarder source while preserving all original HIA and builder limits."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=12706504, sha256="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6")
SOURCE = dict(bytes=12839315, sha256="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165")
OWNER = dict(bytes=26483, sha256="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19")
RNG = dict(bytes=23515, sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
MODEL = dict(bytes=2615529, sha256="13b9922702c47c2ed0a44f8e2058b310a51b1a5459c5a349f218cba82b2bd288")
PARENT_FACTS = dict(bytes=3853553, sha256="3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5")
CURRENT_FACTS = dict(bytes=3886216, sha256="0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6")
PARENT_PLAN = dict(bytes=2384103, sha256="c70324e647f063d3f83209339c9b945be3ac49958b815835bc63e73a864ff207")
CURRENT_PLAN = dict(bytes=2410378, sha256="8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b")
SOURCE_INDEX = dict(bytes=3519, sha256="44f09b56448466136b08632a0d802160fd753382e990a9237455cbbcd030b241")
BUILD = dict(bytes=18770, sha256="d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20")
CHECKERS = {
 "checkers/basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "checkers/basis-dense-builder.py":dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),
 "checkers/basis-ssa-slot-checker.py":dict(bytes=3762,sha256="512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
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

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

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
    need(len(done) == 3936, "all3908+18+10 complete scoped functions")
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

def package():
    lock_raw = read(HERE / "source-lock.json")
    lock = document(lock_raw)
    need(lock["schema"] == "heptatorch.main3884-call-forwarders.source-lock.v1"
         and lock["parent"] == PARENT and lock["source"] == SOURCE
         and lock["functions"] == 3908 and lock["units"] == 64,
         "exact complete forwarder source package")
    expected = dict(lock["files"])
    expected["source-lock.json"] = pin(lock_raw)
    paths = list(HERE.rglob("*"))
    need(all(not path.is_symlink() for path in paths), "no source package symlinks")
    actual = {path.relative_to(HERE).as_posix() for path in paths if path.is_file()}
    need(actual == set(expected), "complete exact source package population")
    result = {}
    for name, identity in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts
             and relative.as_posix() == name, "canonical package input path")
        raw = read(HERE / relative)
        need(pin(raw) == identity and stat.S_IMODE((HERE / relative).stat().st_mode) == 0o644,
             "whole immutable package bytes/mode: " + name)
        result[name] = raw
    for name, identity in {
        "model.json":MODEL, "parent-facts.json":PARENT_FACTS,
        "parent-plan.json":PARENT_PLAN, "facts.json":CURRENT_FACTS,
        "complete-plan.json":CURRENT_PLAN, "source-index.json":SOURCE_INDEX,
        "units/rng03.hepta":RNG, "units/owners.hepta":OWNER,
        "build_portable.py":BUILD, **CHECKERS,
    }.items():
        need(pin(result[name]) == identity, "whole fixed source dependency: " + name)
    return result


def fact(name, body, ordinal, parsed, builder):
    call_names = [value.decode("ascii") for value in builder.CALL.findall(body)]
    need(len(call_names) == body.count(b" = call("), "all call occurrences consumed")
    return dict(name=name, ordinal=ordinal, body=pin(body),
                header=body[:body.index(b"\n")+1].decode("ascii"),
                ABI=[[value.decode("ascii") for value in part] for part in parsed["signatures"][name]],
                instructions=body.count(b" = "), blocks=len(re.findall(rb"^block ", body, re.M)),
                calls=[[target, call_names.count(target)] for target in sorted(set(call_names))],
                call_sites=len(call_names))


def emitted(names, core, rng, prefix, ordinal, builder):
    called = {value.decode("ascii") for name in names for value in builder.CALL.findall(core[name])}
    declarations = []
    for name in sorted(called - set(names)):
        body = core[name] if name in core else rng["definitions"][name]
        declarations.append(re.sub(rb" entry\(\w+\)$", b" external()", body.split(b"\n")[0]) + b"\n")
    module_name = prefix + "_" + format(ordinal, "02d")
    return (("hia-asm.v1 hepta.hia.program.v8 " + module_name + "\nexports(" +
             ",".join(names) + ")\n").encode("ascii") +
            b"".join(declarations) + b"".join(core[name] for name in names))


def compose(parent, output, inputs):
    old = read(parent)
    need(pin(old) == PARENT and b"main3884calls_getw_" not in old,
         "whole original3884 and fresh explicit helper prefix")
    model = document(inputs["model.json"])
    parent_facts = document(inputs["parent-facts.json"])
    current_facts = document(inputs["facts.json"])
    parent_plan = document(inputs["parent-plan.json"])
    plan = document(inputs["complete-plan.json"])
    need(model["parent_source"] == parent_facts["source"] == parent_plan["source"] == PARENT
         and model["candidate"]["core_functions"] == 3908
         and model["candidate"]["external_calls"] == 32732
         and model["candidate"]["strict_cap"] == 32768
         and model["original_builder_changed"] is False
         and model["private_core_functions_added"] == model["duplicated_core_definitions"] == 0,
         "complete fixed alias derivation with original core gates")
    B = module(HERE / "build_portable.py", "forwarder3908_original_complete_builder")
    S = module(HERE / "checkers/basis-source-checker.py", "forwarder3908_original_structure")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "forwarder3908_original_slots")
    need(B.LIMITS == model["unchanged_hard_limits"]
         and plan["unchanged_original_builder_limits"] == B.LIMITS
         and plan["unchanged_original_packing_limits"] == model["unchanged_packing_limits"],
         "all original numeric source limits")
    before = B.parse_source(old)
    need(before["functions"] == 3884 and
         list(before["definitions"]) == [row["name"] for row in parent_facts["core"]],
         "whole original ordered population")
    before_facts = []
    for ordinal, (name, raw) in enumerate(before["definitions"].items()):
        row = fact(name, raw, ordinal, before, B)
        need(row == parent_facts["core"][ordinal], "all original full bodies, ABIs and costs: " + name)
        before_facts.append(row)
    supports = {"rng03":B.parse_source(inputs["units/rng03.hepta"], unit=True),
                "owners":B.parse_source(inputs["units/owners.hepta"], unit=True)}
    need(supports["rng03"]["functions"] == 18 and supports["owners"]["functions"] == 10
         and len(supports["owners"]["imports"]) == 21, "whole unchanged support interfaces")
    old_unit_bindings = []
    for ordinal, row in enumerate(parent_plan["unit_roster"]):
        if ordinal == 0:
            raw = inputs["units/rng03.hepta"]
        elif ordinal == 62:
            raw = inputs["units/owners.hepta"]
        else:
            raw = emitted(row["complete_defined_function_order"], before["definitions"],
                          supports["rng03"], parent_plan["prefix"], ordinal - 1, B)
        need(pin(raw) == row["source"], "all63 original full unit identities: " + row["name"])
        old_unit_bindings.append(dict(ordinal=ordinal, name=row["name"], source=pin(raw)))
    incoming = {name:0 for name in before["definitions"]}
    for raw in before["definitions"].values():
        for called in B.CALL.findall(raw):
            name = called.decode("ascii")
            if name in incoming:
                incoming[name] += 1
    for row in model["complete_moved_originals"]:
        name = row["name"]
        need(incoming[name] == 0 and name not in supports["owners"]["imports"]
             and row["core_incoming_calls"] == 0 and row["Owner_imported"] is False,
             "actual moved body has no core or Owner incoming edge")
    edits = {row["name"]:row for row in model["complete_call_name_edits"]}
    need(len(edits) == 982 and len(model["complete_forwarders"]) == 24
         and len(model["complete_moved_originals"]) == 22, "exact edit/addition/move populations")
    header = old[:old.index(b"\n") + 1]
    bodies, restored_bodies, actual_edits = [], [], []
    old_offset = new_offset = len(header)
    literal = re.compile(rb'\{"function"\s*:\s*"getw"\}')
    for ordinal, (name, before_body) in enumerate(before["definitions"].items()):
        after_body, restored = before_body, before_body
        coordinates = []
        if name in edits:
            edit = edits[name]
            need(pin(before_body) == edit["complete_original_body"], "full exact callee-edit before image")
            target = edit["callee_after"].encode("ascii")
            shift = 0
            def replace(match):
                nonlocal shift
                raw = match[0]
                inner = raw.index(b'"getw"') + 1
                at = match.start() + inner
                coordinates.append(dict(original_byte_offset=at, candidate_byte_offset=at + shift,
                                        before="getw", after=target.decode("ascii")))
                shift += len(target) - 4
                return raw[:inner] + target + raw[inner + 4:]
            after_body = literal.sub(replace, before_body)
            need(len(coordinates) == edit["exact_call_sites"], "all exact original getw call sites")
            inverse = re.sub(rb'(\{"function"\s*:\s*")' + target + rb'("\})', rb'\1getw\2', after_body)
            need(inverse == before_body, "entire literal body inverse")
            pieces, cursor = [], 0
            for coordinate in coordinates:
                at = coordinate["candidate_byte_offset"]
                need(after_body[at:at + len(target)] == target, "complete inverse coordinate")
                pieces.extend((after_body[cursor:at], b"getw"))
                cursor = at + len(target)
            pieces.append(after_body[cursor:])
            restored = b"".join(pieces)
            need(restored == before_body, "entire coordinate body inverse")
            actual_edits.append(dict(name=name, ordinal=ordinal, original_offset=old_offset,
                                     candidate_offset=new_offset, before=pin(before_body),
                                     after=pin(after_body), complete_call_edits=coordinates))
        bodies.append(after_body)
        restored_bodies.append(restored)
        old_offset += len(before_body)
        new_offset += len(after_body)
    core = header + b"".join(bodies)
    aliases, suffixes = set(), []
    for row in model["complete_forwarders"]:
        name = row["name"]
        need(name not in before["definitions"] and name not in aliases, "unique complete new function")
        raw = row["complete_source"].encode("ascii")
        expected_header = before["definitions"]["getw"].split(b"\n")[0].replace(
            b"fn getw(", b"fn " + name.encode("ascii") + b"(") + b"\n"
        expected = (expected_header + b'block b0(v0:mutbuf,v1:u64)\n'
                    b'  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n')
        need(raw == expected and pin(raw) == row["source"], "exact one-call same-ABI forwarding body")
        aliases.add(name)
        suffixes.append(raw)
    suffix = b"".join(suffixes)
    current = core + suffix
    need(pin(current) == SOURCE and current.endswith(suffix), "whole exact3908 candidate")
    def global_inverse(match):
        name = match[1].decode("ascii")
        need(name in aliases, "only fixed call-name inverses")
        return match[0].replace(b'"' + match[1] + b'"', b'"getw"')
    global_back = re.sub(rb'\{"function"\s*:\s*"(main3884calls_getw_[0-9]{2})"\}', global_inverse, core)
    coordinate_back = header + b"".join(restored_bodies)
    need(global_back == coordinate_back == old, "both complete original-source inverses")
    need(len(actual_edits) == 982 and
         sum(len(row["complete_call_edits"]) for row in actual_edits) == 7571,
         "complete exact body and call-name edit census")
    after = B.parse_source(current)
    need(after["functions"] == 3908 and after["blocks"] == 42392 and after["instructions"] == 178732,
         "all actual complete candidate source metrics")
    need(list(after["definitions"]) == list(before["definitions"]) +
         [row["name"] for row in model["complete_forwarders"]], "original order plus exact helper suffix")
    for name, raw in before["definitions"].items():
        need(after["signatures"][name] == before["signatures"][name], "every original ABI preserved")
        if name not in edits:
            need(after["definitions"][name] == raw, "entire unchanged original body")
    facts = [fact(name, raw, ordinal, after, B)
             for ordinal, (name, raw) in enumerate(after["definitions"].items())]
    need(facts == current_facts["core"], "independently rebuilt complete3908 normalized facts")
    rebuilt = dict(parent_facts)
    rebuilt.update(source=SOURCE, core=facts,
                   aggregate=dict(functions=3908, blocks=42392, instructions=178732),
                   complete_body_bytes_preserved=False,
                   source_transformation=dict(kind="exact_callee_name_replacement_and24_explicit_ABI_forwarders",
                       parent=PARENT, original_functions=3884, original_ABIs_preserved=True,
                       unchanged_original_bodies=2902, changed_original_bodies=982),
                   native_executed=False, actual_ELF_relocation_rows_received=False)
    need(rebuilt == current_facts and encode(rebuilt) == inputs["facts.json"],
         "full raw and canonical current facts independently agree")
    rows = []
    for scope, parsed in {"aggregate":after, **supports}.items():
        for name, raw in parsed["definitions"].items():
            S.check_function(name, raw)
            highest = A.highest_slot(raw)
            need(highest <= 2047, "unchanged original SSA limit")
            rows.append(dict(scope=scope, function=name, whole_body=pin(raw),
                             highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate":after, **supports})
    need(len(rows) == len(calls) == 3936 and sum(row["calls"] for row in calls) == 43583
         and sum(row["calls"] for row in calls if row["scope"] == "aggregate") == 43478,
         "all actual scoped functions and source call occurrences")
    index = document(inputs["source-index.json"])
    source_parts, offset = [], 0
    for ordinal, row in enumerate(index["source_parts"]):
        need(row["ordinal"] == ordinal and row["offset"] == offset, "ordered whole source part range")
        piece = inputs[row["path"]]
        need(pin(piece) == {key:row[key] for key in ("bytes","sha256")}
             and current[offset:offset + len(piece)] == piece, "complete emitted source part equals frozen bytes")
        source_parts.append(piece)
        offset += len(piece)
    need(b"".join(source_parts) == current and offset == len(current), "all whole source parts retained")
    write(output / "aggregate.hepta", current)
    write(output / "composition.json", encode(dict(
        parent=PARENT, source=SOURCE, unchanged_original_bodies=2902,
        complete_body_edits=actual_edits, complete_forwarders=model["complete_forwarders"],
        complete_original_units=old_unit_bindings, global_inverse=True, coordinate_inverse=True)))
    need(read(parent) == old, "entire original parent remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "whole immutable package still unchanged")
    report = dict(
        schema="heptatorch.main3884-call-forwarders.actual-CPython-source-admission.v1",
        status="PASS_COMPLETE3908_FORWARDER_SOURCE_ONLY", parent=PARENT, source=SOURCE,
        functions=3908, scoped_functions=3936, original_functions=3884,
        original_ABIs_preserved=3884, unchanged_original_bodies=2902, changed_original_bodies=982,
        complete_body_edits=actual_edits, complete_forwarders=model["complete_forwarders"],
        complete_parent_unit_bindings=old_unit_bindings, complete_moved_originals=model["complete_moved_originals"],
        complete_parent_global_inverse=True, complete_parent_coordinate_inverse=True,
        complete_current_facts_recomputed=True, current_facts_raw=pin(inputs["facts.json"]),
        current_facts_canonical=pin(encode(rebuilt)),
        complete_original_source_and_SSA_checks=rows, complete_scoped_calls=calls,
        complete_support=dict(owners=OWNER, rng03=RNG, Owner_imports=21),
        source_inputs={name:pin(raw) for name,raw in sorted(inputs.items())},
        original_hard_limits=B.LIMITS, original_packing_limits=model["unchanged_packing_limits"],
        all_original_case_objects_unchanged=True, original_global_prediction_refusal_preserved=40265,
        candidate_all_source_calls=43583, candidate_external_source_calls=32732,
        strict_global_source_limit=32768, candidate_strict_global_prediction_accepted=True,
        source_prediction_independently_rechecked_by_partition_required=True,
        runtime_risks=model["runtime_obligations"], dynamic_overhead=model["dynamic_overhead"],
        compiler_executed=False, linker_executed=False, HIA_executed=False, native_executed=False,
        Torch_executed=False, actual_ELF_relocation_rows_received=False, native_image=None, qualification="HOLD")
    raw = encode(report)
    write(output / "source-admission.json", raw)
    parts = write_report_parts(output, "source-admission.json", raw)
    return report, parts
