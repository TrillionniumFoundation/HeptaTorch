#!/usr/bin/env python3
"""Rebuild a single expf arithmetic repair with the original full source, SSA, typed-call and64-unit gates."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = {"bytes":12839315,"sha256":"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}
SOURCE = {"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
OWNER = {"bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}
RNG = {"bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"}
MODEL = {"bytes":66180,"sha256":"5aa839c9f8affaedd6630b3c5ad323869707271778a9d8c67b38321227d436ca"}
PARENT_FACTS = {"bytes":3886216,"sha256":"0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"}
CURRENT_FACTS = {"bytes":3886080,"sha256":"3535687ff2ee12ee6347235cc3030267f6c7afba3f515ef6d9400b35a121d950"}
PARENT_PLAN = {"bytes":2410378,"sha256":"8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"}
CURRENT_PLAN = {"bytes":2450178,"sha256":"f71882f351677de661ef18d80545b4955df25fb0687d4cac9a73f078ad045ff3"}
SOURCE_INDEX = {"bytes":6316,"sha256":"e36bcf983a3e9b677235f1d0e19572a50874298865f3d224983a1333a79be9aa"}
BUILD = {"bytes":18770,"sha256":"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"}
CHECKERS = {"checkers/basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},"checkers/basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}}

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
    need(lock["schema"] == "heptatorch.main3908-exp.source-lock.v1"
         and lock["parent"] == PARENT and lock["source"] == SOURCE
         and lock["functions"] == 3908 and lock["units"] == 64,
         "exact complete expf source package")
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
        "packing-order-correction.json":dict(bytes=14219,sha256="e04536b5432450fb7bce3d7f55b84f9ddfa54b5623c270469fe69c5bb8fd1cd7"), **CHECKERS,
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


def emitted(names, core, rng, module_name, builder):
    called = {value.decode("ascii") for name in names for value in builder.CALL.findall(core[name])}
    declarations = []
    for name in sorted(called - set(names)):
        body = core[name] if name in core else rng["definitions"][name]
        declarations.append(re.sub(rb" entry\(\w+\)$", b" external()", body.split(b"\n")[0]) + b"\n")
    return (("hia-asm.v1 hepta.hia.program.v8 " + module_name + "\nexports(" +
             ",".join(names) + ")\n").encode("ascii") +
            b"".join(declarations) + b"".join(core[name] for name in names))


def compose(parent, output, inputs):
    old = read(parent)
    need(pin(old) == PARENT, "entire original3908 source before arithmetic repair")
    model = document(inputs["model.json"])
    parent_facts = document(inputs["parent-facts.json"])
    current_facts = document(inputs["facts.json"])
    parent_plan = document(inputs["parent-plan.json"])
    plan = document(inputs["complete-plan.json"])
    need(model["parent_source"] == parent_facts["source"] == parent_plan["source"] == PARENT
         and model["candidate_source"] == current_facts["source"] == plan["source"] == SOURCE
         and model["original_functions"] == model["all_original_ABIs_preserved"] == 3908
         and model["changed_original_functions"] == 1 and model["unchanged_original_functions"] == 3907
         and model["new_core_functions"] == model["new_objects"] == 0
         and model["private_core_definitions_added"] == model["duplicate_core_definitions_added"] == 0
         and model["actual_source_CPython_receipt"] is None and model["actual_native_image"] is None
         and model["qualification"] == "HOLD", "fixed complete repair model and no inherited image")
    B = module(HERE / "build_portable.py", "exp3908_unchanged_original_builder")
    S = module(HERE / "checkers/basis-source-checker.py", "exp3908_original_structure")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "exp3908_original_slots")
    need(B.LIMITS == model["unchanged_hard_limits"] == plan["unchanged_original_builder_limits"]
         and model["unchanged_packing_limits"] == plan["unchanged_original_packing_limits"],
         "every original builder and packing limit")
    before = B.parse_source(old)
    need(before["functions"] == 3908 and list(before["definitions"]) ==
         [row["name"] for row in parent_facts["core"]], "whole original definition order")
    before_facts = [fact(name, raw, ordinal, before, B)
                    for ordinal, (name, raw) in enumerate(before["definitions"].items())]
    need(before_facts == parent_facts["core"], "every original whole body ABI and cost fact")
    edits = model["complete_body_edits"]
    need(len(edits) == 1 and edits[0]["name"] == "expf", "single existing expf edit")
    edit = edits[0]
    before_body = inputs["expf.before.hepta"]
    after_body = inputs["expf.after.hepta"]
    need(before_body == before["definitions"]["expf"] == edit["complete_before"].encode("ascii")
         and after_body == edit["complete_after"].encode("ascii")
         and pin(before_body) == edit["before"] and pin(after_body) == edit["after"]
         and edit["prefix_bytes_retained"] == 870 and before_body[:870] == after_body[:870]
         and old.count(before_body) == 1 and old.find(before_body) == edit["aggregate_offset"],
         "complete expf before and exact untouched original guards")
    current = old.replace(before_body, after_body, 1)
    at = edit["aggregate_offset"]
    literal = current.replace(after_body, before_body, 1)
    coordinate = current[:at] + before_body + current[at + len(after_body):]
    need(current.count(after_body) == 1 and pin(current) == SOURCE
         and literal == coordinate == old
         and all(row == PARENT for row in model["whole_inverse_identities"].values()),
         "entire aggregate literal and coordinate inverses")
    after = B.parse_source(current)
    need(after["functions"] == 3908 and after["blocks"] == 42390 and after["instructions"] == 178691
         and list(after["definitions"]) == list(before["definitions"]), "complete repaired ordered population")
    for name, raw in before["definitions"].items():
        need(before["signatures"][name] == after["signatures"][name], "all3908 original typed signatures")
        need(name == "expf" or after["definitions"][name] == raw, "every other complete body unchanged")
    supports = {"rng03":B.parse_source(inputs["units/rng03.hepta"], unit=True),
                "owners":B.parse_source(inputs["units/owners.hepta"], unit=True)}
    need(pin(inputs["units/rng03.hepta"]) == RNG and pin(inputs["units/owners.hepta"]) == OWNER
         and supports["rng03"]["functions"] == 18 and supports["owners"]["functions"] == 10
         and len(supports["owners"]["imports"]) == 21, "whole unchanged RNG/Owner and imports")
    facts = [fact(name, raw, ordinal, after, B)
             for ordinal, (name, raw) in enumerate(after["definitions"].items())]
    rebuilt = dict(parent_facts)
    rebuilt.update(source=SOURCE, core=facts,
        aggregate=dict(functions=3908, blocks=42390, instructions=178691),
        complete_body_bytes_preserved=False,
        source_transformation=dict(kind="single_existing_expf_finite_block_repair_with_original_typed_helpers",
            parent=PARENT, original_functions=3908, original_ABIs_preserved=True,
            unchanged_original_bodies=3907, changed_original_bodies=1,
            complete_module_placement_is_separately_bound=True),
        native_executed=False, actual_ELF_relocation_rows_received=False)
    need(rebuilt == current_facts and encode(rebuilt) == inputs["facts.json"],
         "all complete raw and canonical facts independently recomputed")
    old_provider = {}
    for row in parent_plan["unit_roster"][1:-1]:
        for name in row["complete_defined_function_order"]:
            need(name not in old_provider, "unique old module assignment")
            old_provider[name] = row["name"]
    old_units, new_units, new_provider = [], [], {}
    for ordinal, row in enumerate(parent_plan["unit_roster"]):
        if row["name"] in supports:
            raw = inputs["units/" + row["name"] + ".hepta"]
        else:
            raw = emitted(row["complete_defined_function_order"], before["definitions"],
                          supports["rng03"], row["name"], B)
        need(pin(raw) == row["source"], "entire original emitted unit: " + row["name"])
        old_units.append(dict(ordinal=ordinal, name=row["name"], source=pin(raw)))
    for ordinal, row in enumerate(plan["unit_roster"]):
        if row["name"] in supports:
            raw = inputs["units/" + row["name"] + ".hepta"]
        else:
            raw = emitted(row["complete_defined_function_order"], after["definitions"],
                          supports["rng03"], row["name"], B)
            for name in row["complete_defined_function_order"]:
                need(name not in new_provider, "unique new module assignment")
                new_provider[name] = row["name"]
        need(pin(raw) == row["source"] and raw == inputs[row["path"]],
             "entire newly emitted/frozen unit: " + row["name"])
        old_row = next(item for item in parent_plan["unit_roster"] if item["name"] == row["name"])
        new_units.append(dict(ordinal=ordinal, name=row["name"], source=pin(raw),
                              changed=row["source"] != old_row["source"]))
    need(old_units == model["complete_parent_unit_bindings"]
         and new_units == model["complete_candidate_unit_bindings"]
         and sum(row["changed"] for row in new_units) == 6
         and len(old_provider) == len(new_provider) == 3908,
         "both complete64 rosters, exact6 changed and58 whole unchanged units")
    moved = [name for name in before["definitions"] if old_provider[name] != new_provider[name]]
    wanted_moves = {row["name"]:row for row in model["complete_body_relocations"]}
    need(len(moved) == len(wanted_moves) == 19 and set(moved) == set(wanted_moves),
         "exact19 unchanged definition relocations")
    for name in moved:
        row = wanted_moves[name]
        need(row["before_module"] == old_provider[name] and row["after_module"] == new_provider[name]
             and row["complete_body_identity"] == pin(after["definitions"][name])
             and row["body_changed"] is False
             and row["ABI"] == [[v.decode("ascii") for v in part] for part in after["signatures"][name]]
             and before["definitions"][name] == after["definitions"][name],
             "relocated full body and all typed ABI preserved")
    incoming = {name:0 for name in before["definitions"]}
    for raw in before["definitions"].values():
        for called in B.CALL.findall(raw):
            name = called.decode("ascii")
            if name in incoming:
                incoming[name] += 1
    tail_moves = [name for name in moved if old_provider[name].endswith("_61")]
    need(len(tail_moves) == 16 and all(incoming[name] == 0
         and name not in supports["owners"]["imports"] for name in tail_moves),
         "sixteen relocated tail definitions retain original zero core/Owner incoming edges")
    packing = document(inputs["packing-order-correction.json"])
    need(packing["source"] == SOURCE and packing["complete_module_order"] ==
         [row["name"] for row in plan["unit_roster"]]
         and packing["complete_group_order_corrections"] == model["complete_packing_order_adjustment"]
         and packing["all_body_bytes_preserved"] is True and packing["all_ABIs_preserved"] is True,
         "complete original-DFS body-order corrections separately bound")
    callers = []
    for name, raw in after["definitions"].items():
        multiplicity = B.CALL.findall(raw).count(b"expf")
        if multiplicity:
            callers.append(dict(name=name, original_module=old_provider[name],
                current_module=new_provider[name], multiplicity=multiplicity,
                body=pin(raw), complete_body_unchanged=raw == before["definitions"][name]))
    need(callers == model["complete_original_exp_callers"] and len(callers) == 16
         and sum(row["multiplicity"] for row in callers) == 17
         and all(row["complete_body_unchanged"] for row in callers),
         "every original17 expf call site and complete caller body")
    rows = []
    for scope, parsed in {"aggregate":after, **supports}.items():
        for name, raw in parsed["definitions"].items():
            S.check_function(name, raw)
            highest = A.highest_slot(raw)
            need(highest <= 2047, "unchanged original SSA-slot limit")
            rows.append(dict(scope=scope, function=name, whole_body=pin(raw),
                highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate":after, **supports})
    need(len(rows) == len(calls) == 3936 and sum(row["calls"] for row in calls) == 43561
         and sum(row["calls"] for row in calls if row["scope"] == "aggregate") == 43456,
         "all3936 scoped functions and43561 actual typed call occurrences")
    index = document(inputs["source-index.json"])
    pieces, offset = [], 0
    for ordinal, row in enumerate(index["source_parts"]):
        need(row["ordinal"] == ordinal and row["offset"] == offset
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 800000,
             "bounded exact source parts")
        piece = inputs[row["path"]]
        need(pin(piece) == {key:row[key] for key in ("bytes", "sha256")}
             and current[offset:offset + len(piece)] == piece,
             "every complete source part equals reconstructed bytes")
        pieces.append(piece)
        offset += len(piece)
    need(offset == len(current) and b"".join(pieces) == current, "entire new source EOF exact")
    write(output / "aggregate.hepta", current)
    composition = dict(parent=PARENT, source=SOURCE, unchanged_original_bodies=3907,
        complete_body_edits=edits, complete_original_units=old_units,
        complete_candidate_units=new_units, complete_body_relocations=model["complete_body_relocations"],
        complete_packing_order_adjustment=pin(inputs["packing-order-correction.json"]),
        complete_original_exp_callers=callers, global_inverse=True, coordinate_inverse=True)
    write(output / "composition.json", encode(composition))
    need(read(parent) == old, "entire original source remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "whole immutable package bytes and modes remain unchanged")
    report = dict(schema="heptatorch.main3908-exp.actual-CPython-source-admission.v1",
        status="PASS_COMPLETE3908_EXP_SOURCE_ONLY", parent=PARENT, source=SOURCE,
        functions=3908, original_functions=3908, original_ABIs_preserved=3908, scoped_functions=3936,
        unchanged_original_bodies=3907, changed_original_bodies=1,
        complete_body_edits=edits, complete_parent_unit_bindings=old_units,
        complete_candidate_unit_bindings=new_units, complete_body_relocations=model["complete_body_relocations"],
        complete_packing_order_adjustment=pin(inputs["packing-order-correction.json"]),
        complete_original_exp_callers=callers, complete_parent_global_inverse=True,
        complete_parent_coordinate_inverse=True, complete_current_facts_recomputed=True,
        current_facts_raw=pin(inputs["facts.json"]), current_facts_canonical=pin(encode(rebuilt)),
        complete_original_source_and_SSA_checks=rows, complete_scoped_calls=calls,
        complete_support=dict(owners=OWNER, rng03=RNG, Owner_imports=21),
        source_inputs={name:pin(raw) for name,raw in sorted(inputs.items())},
        original_hard_limits=B.LIMITS, original_packing_limits=model["unchanged_packing_limits"],
        all_original_case_objects_unchanged=True, parent_external_calls=32732,
        candidate_all_source_calls=43561, candidate_external_source_calls=32729,
        strict_global_source_limit=32768, candidate_strict_global_prediction_accepted=True,
        source_prediction_independently_rechecked_by_partition_required=True,
        every_affected_caller_actual_regression_required=True,
        numerical_evidence_is_bounded_SOURCE_only=True, full_binary32_domain_proved=False,
        compiler_executed=False, linker_executed=False, HIA_executed=False, native_executed=False,
        Torch_executed=False, actual_ELF_relocation_rows_received=False, native_image=None, qualification="HOLD")
    raw = encode(report)
    write(output / "source-admission.json", raw)
    parts = write_report_parts(output, "source-admission.json", raw)
    return report, parts
