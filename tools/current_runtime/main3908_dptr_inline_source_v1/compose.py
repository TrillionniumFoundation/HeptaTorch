#!/usr/bin/env python3
"""Compose exact single-block dptr inlining while preserving original HIA and builder limits."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=12839315, sha256="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165")
SOURCE = dict(bytes=13712857, sha256="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38")
OWNER = dict(bytes=26483, sha256="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19")
RNG = dict(bytes=23515, sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
MODEL = dict(bytes=7482902, sha256="b8b4dbdbd2f0246edfa05f59074e5e0e0d25c0274d374adad719579e3b700a7a")
PARENT_FACTS = dict(bytes=3886216, sha256="0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6")
CURRENT_FACTS = dict(bytes=3855046, sha256="356e7983a34439c30ef148193e96d0862131b69ac27dfe164ba097e5f8b96422")
PARENT_PLAN = dict(bytes=2410378, sha256="8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b")
CURRENT_PLAN = dict(bytes=2412852, sha256="aa80dcc4512243c91936d0f4a72bbeeb2597bd031d0850143599d03601cea63a")
SOURCE_INDEX = dict(bytes=3813, sha256="7de6d8272eeeab6683c54c18689b7a430a9df80b941b2f965947651c4fd60fa6")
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
    need(lock["schema"] == "heptatorch.main3908.dptr-inline.source-lock.v1"
         and lock["parent"] == PARENT and lock["source"] == SOURCE
         and lock["functions"] == 3908 and lock["units"] == 64,
         "exact complete dptr-inline source package")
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
        "build_portable.py":BUILD,
        "packing-order-correction.json":dict(bytes=546769,sha256="cbd07cf3ababcb15916218158389adb8e7b6249d48a855bdebf95a5b877c0250"), **CHECKERS,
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
    need(pin(old) == PARENT and b"dptrinline3908_v1_" not in old,
         "whole original3908 and fresh inline SSA prefix")
    model = document(inputs["model.json"])
    parent_facts = document(inputs["parent-facts.json"])
    current_facts = document(inputs["facts.json"])
    parent_plan = document(inputs["parent-plan.json"])
    plan = document(inputs["complete-plan.json"])
    packing = document(inputs["packing-order-correction.json"])
    need(model["parent_source"] == parent_facts["source"] == parent_plan["source"] == PARENT
         and model["candidate_source"] == plan["source"] == current_facts["source"] == SOURCE
         and model["changed_original_functions"] == 642 and model["unchanged_original_functions"] == 3266
         and model["inline_sites"] == 1061 and model["all_original_ABIs_preserved"] == 3908
         and model["new_core_functions"] == model["new_objects"] == 0
         and model["private_core_definitions_added"] == model["duplicate_core_definitions_added"] == 0,
         "complete fixed inline derivation and unchanged whole population")
    B = module(HERE / "build_portable.py", "dptrinline3908_original_complete_builder")
    S = module(HERE / "checkers/basis-source-checker.py", "dptrinline3908_original_structure")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "dptrinline3908_original_slots")
    need(B.LIMITS == model["unchanged_hard_limits"]
         and plan["unchanged_original_builder_limits"] == B.LIMITS
         and parent_plan["unchanged_original_builder_limits"] == B.LIMITS
         and plan["unchanged_original_packing_limits"] == parent_plan["unchanged_original_packing_limits"]
         == model["unchanged_packing_limits"],
         "all original hard and packing limits unchanged")
    before = B.parse_source(old)
    need(before["functions"] == 3908 and
         list(before["definitions"]) == [row["name"] for row in parent_facts["core"]],
         "whole original ordered population")
    for ordinal, (name, raw) in enumerate(before["definitions"].items()):
        need(fact(name, raw, ordinal, before, B) == parent_facts["core"][ordinal],
             "all original full bodies, ABIs and costs: " + name)
    supports = {"rng03":B.parse_source(inputs["units/rng03.hepta"], unit=True),
                "owners":B.parse_source(inputs["units/owners.hepta"], unit=True)}
    need(supports["rng03"]["functions"] == 18 and supports["owners"]["functions"] == 10
         and len(supports["owners"]["imports"]) == 21, "whole unchanged support interfaces")
    old_unit_bindings, original_location = [], {}
    for ordinal, row in enumerate(parent_plan["unit_roster"]):
        if ordinal in (0,63):
            raw = inputs["units/" + row["name"] + ".hepta"]
        else:
            raw = emitted(row["complete_defined_function_order"], before["definitions"],
                          supports["rng03"], parent_plan["prefix"], ordinal - 1, B)
            for name in row["complete_defined_function_order"]:
                need(name not in original_location, "original unique function location")
                original_location[name] = row
        need(pin(raw) == row["source"], "all64 original full unit identities: " + row["name"])
        old_unit_bindings.append(dict(ordinal=ordinal, name=row["name"], source=pin(raw)))
    template = before["definitions"]["dptr"]
    need(pin(template) == dict(bytes=475,sha256="627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038")
         and template == model["complete_dptr_source"].encode("ascii")
         and template.splitlines()[1] == b"block b0(v0:mutbuf,v1:u64)"
         and template.splitlines()[-2:] == [b"  ret(v12)",b"end"],
         "exact complete single-block dptr with original operations and return")
    template_instructions = template.splitlines(keepends=True)[2:-2]
    need(len(template_instructions) == 11 and
         sum(b" = call(" in line for line in template_instructions) == 1,
         "all eleven original ordered dptr operations")
    edits = {row["name"]:row for row in model["complete_body_edits"]}
    need(len(edits) == 642 and len(model["complete_body_edits"]) == 642,
         "exact unique changed whole body population")
    header = old[:old.index(b"\n") + 1]
    bodies, coordinate_bodies, literal_bodies, actual_edits = [], [], [], []
    old_offset = new_offset = len(header)
    selected = 0
    for ordinal, (name, before_body) in enumerate(before["definitions"].items()):
        after_body = coordinate = literal = before_body
        if name in edits:
            edit = edits[name]
            need(edit["ordinal"] == ordinal and edit["original_source_offset"] == old_offset
                 and edit["candidate_source_offset"] == new_offset
                 and edit["before"] == pin(before_body)
                 and edit["original_ABI"] == parent_facts["core"][ordinal]["ABI"],
                 "entire body identity ABI and full-source edit coordinates")
            unit = original_location[name]
            aliases = [value for value in unit["complete_defined_function_order"]
                       if re.fullmatch(r"main3884calls_getw_[0-9]{2}",value)]
            need(len(aliases) == 1, "exact existing unit-local getw forwarder")
            alias = aliases[0]
            forwarder = before["definitions"][alias]
            expected_forwarder = (b"fn " + alias.encode("ascii") +
                b"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
                b"block b0(v0:mutbuf,v1:u64)\n"
                b"  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n")
            need(forwarder == expected_forwarder, "whole unchanged ABI forwarder")
            pieces, cursor, shift = [], 0, 0
            seen_ordinals = set()
            for item in edit["complete_edits"]:
                at, new_at = item["before_offset"], item["after_offset"]
                original_call = item["before"].encode("ascii")
                match = CALL.fullmatch(original_call[:-1])
                need(match is not None and original_call.endswith(b"\n")
                     and match[3] == b"dptr" and match[1].endswith(b":u64")
                     and b"," not in match[1], "entire original one-result dptr call")
                arguments = match[2].decode("ascii").split(",")
                result = match[1].split(b":")[0].decode("ascii")
                need(arguments == item["arguments"] and len(arguments) == 2 and result == item["result"],
                     "all original call arguments and result")
                number = item["call_ordinal"]
                need(type(number) is int and number >= 0 and number not in seen_ordinals,
                     "unique actual dptr call ordinal")
                seen_ordinals.add(number)
                substitution = {"v0":arguments[0], "v1":arguments[1], "v12":result}
                substitution.update({("v"+str(i)):("dptrinline3908_v1_"+format(number,"04d")+"_v"+str(i))
                                     for i in range(2,12)})
                need(substitution == item["complete_substitution"], "entire deterministic fresh SSA substitution")
                translated = b"".join(re.sub(rb"\bv(?:[0-9]|1[0-2])\b",
                    lambda m:substitution[m[0].decode("ascii")].encode("ascii"),line)
                    for line in template_instructions)
                need(translated.count(b'{"function":"getw"}') == 1, "one unchanged-position getw call")
                translated = translated.replace(b'{"function":"getw"}',
                    b'{"function":"' + alias.encode("ascii") + b'"}')
                need(translated == item["after"].encode("ascii")
                     and len(translated.splitlines()) == 11,
                     "all eleven exact original operations with names only substituted")
                need(at >= cursor and new_at == at + shift
                     and before_body[at:at + len(original_call)] == original_call,
                     "complete original call bytes and both edit coordinates")
                pieces.extend((before_body[cursor:at], translated))
                cursor = at + len(original_call)
                shift += len(translated) - len(original_call)
                selected += 1
            pieces.append(before_body[cursor:])
            after_body = b"".join(pieces)
            need(pin(after_body) == edit["after"], "whole exact transformed body")
            coordinate = after_body
            for item in reversed(edit["complete_edits"]):
                at = item["after_offset"]
                new, prior = item["after"].encode("ascii"), item["before"].encode("ascii")
                need(coordinate[at:at + len(new)] == new, "exact full inverse coordinate")
                coordinate = coordinate[:at] + prior + coordinate[at + len(new):]
            literal = after_body
            for item in edit["complete_edits"]:
                new, prior = item["after"].encode("ascii"), item["before"].encode("ascii")
                need(literal.count(new) == 1, "unique complete literal inline block")
                literal = literal.replace(new,prior)
            need(coordinate == literal == before_body, "both complete function-body inverses")
            need(after_body.count(b" = ") == before_body.count(b" = ") + 10*len(edit["complete_edits"])
                 and len(re.findall(rb"^block ",after_body,re.M)) == len(re.findall(rb"^block ",before_body,re.M)),
                 "exact instruction delta and original CFG")
            actual_edits.append(edit)
        bodies.append(after_body)
        coordinate_bodies.append(coordinate)
        literal_bodies.append(literal)
        old_offset += len(before_body)
        new_offset += len(after_body)
    current = header + b"".join(bodies)
    need(selected == 1061 and len(actual_edits) == 642 and
         actual_edits == model["complete_body_edits"], "complete actual edit census and ordered ledger")
    need(header + b"".join(coordinate_bodies) == header + b"".join(literal_bodies) == old,
         "both complete parent-source inverses")
    need(pin(current) == SOURCE and old_offset == len(old) and new_offset == len(current),
         "whole candidate bytes through EOF")
    after = B.parse_source(current)
    need(after["functions"] == 3908 and after["blocks"] == 42392 and after["instructions"] == 189342
         and list(after["definitions"]) == list(before["definitions"]), "complete candidate population order and costs")
    for name, raw in before["definitions"].items():
        need(after["signatures"][name] == before["signatures"][name], "every original ABI preserved")
        if name not in edits:
            need(after["definitions"][name] == raw, "entire unchanged original body")
    need(after["definitions"]["dptr"] == template and after["definitions"]["getw"] == before["definitions"]["getw"],
         "complete original dptr and getw retained")
    aliases = [name for name in before["definitions"] if re.fullmatch(r"main3884calls_getw_[0-9]{2}",name)]
    need(len(aliases) == 24 and all(after["definitions"][n] == before["definitions"][n] for n in aliases),
         "all24 original complete forwarders preserved")
    facts = [fact(name, raw, ordinal, after, B)
             for ordinal, (name, raw) in enumerate(after["definitions"].items())]
    need(facts == current_facts["core"], "independently rebuilt complete3908 normalized facts")
    rebuilt = dict(parent_facts)
    rebuilt.update(source=SOURCE, core=facts,
        aggregate=dict(functions=3908, blocks=42392, instructions=189342),
        source_transformation=dict(kind="exact_single_block_dptr_inline_using_unchanged_existing_local_getw_forwarders",
            parent=PARENT, original_functions=3908, original_ABIs_preserved=True,
            unchanged_original_bodies=3266, changed_original_bodies=642,
            inline_call_sites=1061, additional_core_functions=0, additional_source_calls=0),
        native_executed=False, actual_ELF_relocation_rows_received=False)
    need(rebuilt == current_facts and encode(rebuilt) == inputs["facts.json"],
         "full raw canonical candidate facts independently agree")
    rows = []
    for scope, parsed in {"aggregate":after, **supports}.items():
        for name, raw in parsed["definitions"].items():
            S.check_function(name, raw)
            highest = A.highest_slot(raw)
            need(highest <= 2047, "unchanged original SSA limit")
            rows.append(dict(scope=scope, function=name, whole_body=pin(raw),
                             highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate":after, **supports})
    need(len(rows) == len(calls) == 3936 and sum(row["calls"] for row in calls) == 43583,
         "all complete scoped function and source-call occurrences")
    need(packing["source"] == SOURCE and packing["changed_positions"] == [3,4]
         and packing["all_body_bytes_preserved"] is True and packing["all_ABIs_preserved"] is True,
         "entire fixed unit26 ordering adjustment")
    unit_bindings, changed_units = [], 0
    for ordinal, row in enumerate(plan["unit_roster"]):
        if ordinal in (0,63):
            raw = inputs["units/" + row["name"] + ".hepta"]
        else:
            need(set(row["complete_defined_function_order"]) ==
                 set(parent_plan["unit_roster"][ordinal]["complete_defined_function_order"]),
                 "every complete original group membership unchanged")
            raw = emitted(row["complete_defined_function_order"],after["definitions"],
                          supports["rng03"],plan["prefix"],ordinal - 1,B)
        need(raw == inputs[row["path"]] and pin(raw) == row["source"],
             "entire candidate unit emitted and frozen bytes equal")
        changed = row["source"] != parent_plan["unit_roster"][ordinal]["source"]
        changed_units += int(changed)
        if not changed:
            need(row == parent_plan["unit_roster"][ordinal], "whole unchanged original unit metadata")
        if ordinal == 27:
            need(raw == packing["complete_after"].encode("ascii")
                 and row["complete_defined_function_order"] == packing["complete_new_order"],
                 "complete ordered unit26 before native checks")
        unit_bindings.append(dict(ordinal=ordinal,name=row["name"],source=pin(raw),changed=changed))
    need(changed_units == 23 and len(unit_bindings) == 64, "exact23 changed and41 unchanged whole units")
    index = document(inputs["source-index.json"])
    source_parts, offset = [], 0
    for ordinal, row in enumerate(index["source_parts"]):
        need(row["ordinal"] == ordinal and row["offset"] == offset, "ordered whole source part range")
        piece = inputs[row["path"]]
        need(pin(piece) == {key:row[key] for key in ("bytes","sha256")}
             and current[offset:offset + len(piece)] == piece, "complete candidate source part equals frozen bytes")
        source_parts.append(piece)
        offset += len(piece)
    need(b"".join(source_parts) == current and offset == len(current), "whole candidate source parts retained")
    composition = dict(parent=PARENT,source=SOURCE,unchanged_original_bodies=3266,
        complete_body_edits=actual_edits,complete_original_units=old_unit_bindings,
        complete_candidate_units=unit_bindings,complete_packing_order_adjustment=pin(inputs["packing-order-correction.json"]),
        existing_forwarder_names=aliases,global_inverse=True,coordinate_inverse=True)
    write(output / "aggregate.hepta",current)
    write(output / "composition.json",encode(composition))
    need(read(parent) == old, "entire original parent remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "whole immutable package still unchanged")
    report = dict(schema="heptatorch.main3908.dptr-inline.actual-CPython-source-admission.v1",
        status="PASS_COMPLETE3908_DPTR_INLINE_SOURCE_ONLY",parent=PARENT,source=SOURCE,
        functions=3908,scoped_functions=3936,original_functions=3908,original_ABIs_preserved=3908,
        unchanged_original_bodies=3266,changed_original_bodies=642,complete_body_edits=actual_edits,
        inline_call_sites=1061,existing_forwarders=aliases,existing_forwarders_unchanged=True,
        complete_parent_unit_bindings=old_unit_bindings,complete_candidate_unit_bindings=unit_bindings,
        complete_packing_order_adjustment=pin(inputs["packing-order-correction.json"]),
        complete_parent_global_inverse=True,complete_parent_coordinate_inverse=True,
        complete_current_facts_recomputed=True,current_facts_raw=pin(inputs["facts.json"]),
        current_facts_canonical=pin(encode(rebuilt)),complete_original_source_and_SSA_checks=rows,
        complete_scoped_calls=calls,complete_support=dict(owners=OWNER,rng03=RNG,Owner_imports=21),
        source_inputs={name:pin(raw) for name,raw in sorted(inputs.items())},
        original_hard_limits=B.LIMITS,original_packing_limits=model["unchanged_packing_limits"],
        all_original_case_objects_unchanged=True,parent_external_calls=32732,
        candidate_all_source_calls=43583,candidate_external_source_calls=31671,
        strict_global_source_limit=32768,candidate_strict_global_prediction_accepted=True,
        source_prediction_independently_rechecked_by_partition_required=True,
        runtime_risks=dict(SSA_live_ranges_changed=True,stack_usage_requires_actual_original_gate=True,
                          actual_compiler_linker_and_ELF_required=True,original48x2_behavior_required=True,
                          performance_unknown=True),
        dynamic_overhead=dict(original_replaced_path="caller -> dptr -> getw",
                              current_replaced_path="caller inline eleven operations -> existing local getw forwarder -> getw",
                              extra_source_calls=0,actual_CPU_or_stack_measured=False),
        compiler_executed=False,linker_executed=False,HIA_executed=False,native_executed=False,
        Torch_executed=False,actual_ELF_relocation_rows_received=False,native_image=None,qualification="HOLD")
    raw = encode(report)
    write(output / "source-admission.json",raw)
    parts = write_report_parts(output,"source-admission.json",raw)
    return report,parts
