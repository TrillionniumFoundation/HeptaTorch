#!/usr/bin/env python3
"""Whole Saved6 source and exact immutable historical validation bridge.

The actual native image always uses SOURCE and OWNER below. Restored ancestors
serve the unchanged complete original source validators and are never executed.
"""
import hashlib
import json
import re
import types

SOURCE = {"bytes":11342766,"sha256":"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"}
PARENT = {"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}
BINDING = {"bytes":439653,"sha256":"bef17e9e47d2d600282848d8d12ab2edc57224ec66a71fe8e0f164492caf828e"}
PREVIOUS = {"bytes":11275912,"sha256":"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"}
PREVIOUS_MODULE = {"bytes":14253,"sha256":"98810b568a13287ca130babe3fa79568ec864258ea1cc33f0c8e3561e7912089"}
PREVIOUS_BINDING = {"bytes":255350,"sha256":"03875e63a83562abb20bfaa7867a315cce30439fe7e074412fb8fecd817b878e"}
OWNER = {"bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete immutable source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate complete source binding JSON key")
        result[key] = value
    return result


def reject_number(token):
    raise ValueError("noninteger source binding JSON number: " + token)


def parse(raw):
    need(type(raw) is bytes and raw.decode("ascii").encode("ascii") == raw,
         "complete canonical ASCII source binding")
    return json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                      parse_float=reject_number, parse_constant=reject_number)


def function_body(raw, name):
    need(type(name) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None,
         "whole fixed source function name")
    matches = list(re.finditer(rb"^fn " + re.escape(name.encode("ascii")) + rb"\(.*?^end\n", raw, re.M | re.S))
    need(len(matches) == 1, "one complete source function: " + name)
    return matches[0].start(), matches[0].group()


def functions(raw):
    need(type(raw) is bytes and all(byte < 128 for byte in raw), "whole immutable ASCII HIA source")
    first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z0-9_]*\n", raw)
    need(first is not None, "complete original aggregate header")
    pattern = re.compile(rb"fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    result, offsets, cursor = {}, {}, first.end()
    while cursor < len(raw):
        found = pattern.match(raw, cursor)
        need(found is not None, "no unparsed aggregate source at byte " + str(cursor))
        name = found[1].decode("ascii")
        need(name not in result, "one complete function definition: " + name)
        result[name], offsets[name] = found[0], cursor
        cursor = found.end()
    need(cursor == len(raw) and result, "entire aggregate including EOF consumed")
    return result, offsets



def restore_append(raw, row):
    need(identity(raw) == row["current"], "entire actual append-stage source")
    suffix = row["complete_append"].encode("ascii")
    at = row["parent"]["bytes"]
    need(identity(suffix) == row["append"] and at + len(suffix) == len(raw)
         and raw[at:] == suffix and raw.count(suffix) == 1,
         "complete fixed appended functions and physical source EOF")
    parent = raw[:at]
    global_inverse = raw.replace(suffix, b"", 1)
    need(global_inverse == parent and identity(parent) == row["parent"]
         and parent + suffix == raw, "both whole append inverses and complete forward")
    old_table, _ = functions(parent)
    table, _ = functions(raw)
    need(len(old_table) == row["original_functions"] and len(table) == row["current_functions"]
         and list(table) == list(old_table) + row["added_names"]
         and all(table[name] == value for name, value in old_table.items())
         and b"".join(table[name] for name in row["added_names"]) == suffix,
         "every existing complete body and only fixed appended function order")
    return parent, dict(name=row["name"], parent=identity(parent), current=identity(raw),
                        append=identity(suffix), at=at, added_names=row["added_names"],
                        all_original_bodies_equal=True, whole_global_inverse=True,
                        whole_coordinate_inverse=True, whole_forward=True)


def restore_argument(raw, row):
    need(identity(raw) == row["current"], "whole actual Int64 stage")
    before, after = row["complete_before"].encode("ascii"), row["complete_after"].encode("ascii")
    need(identity(before) == row["before"] and identity(after) == row["after"]
         and before.splitlines()[0] == after.splitlines()[0],
         "complete exact argument donor and original ABI")
    at, body = function_body(raw, row["target"])
    need(body == after and raw.count(after) == 1, "unique whole current argument body")
    global_inverse = raw.replace(after, before, 1)
    coordinate_inverse = raw[:at] + before + raw[at + len(after):]
    need(global_inverse == coordinate_inverse and identity(global_inverse) == row["parent"],
         "two independent complete argument source inverses")
    parent = global_inverse
    need(parent.count(before) == 1 and function_body(parent, row["target"]) == (at, before)
         and parent.replace(before, after, 1) == raw
         and parent[:at] + after + parent[at + len(before):] == raw,
         "both exact full argument forwards")
    a, _ = functions(parent)
    b, _ = functions(raw)
    need(len(a) == len(b) == row["current_functions"] == row["original_functions"]
         and list(a) == list(b) and [name for name in a if a[name] != b[name]] == [row["target"]],
         "one changed full function and every other body unchanged")
    return parent, dict(name=row["name"], parent=identity(parent), current=identity(raw),
                        target=row["target"], at=at, before=identity(before), after=identity(after),
                        whole_global_inverse=True, whole_coordinate_inverse=True,
                        whole_global_forward=True, whole_coordinate_forward=True,
                        all_other_bodies_equal=True, original_ABI_unchanged=True)


def previous_binding(raw, binding):
    code = binding["complete_previous_binding_module"].encode("ascii")
    data = binding["complete_previous_binding"].encode("ascii")
    need(identity(code) == PREVIOUS_MODULE == binding["previous_binding_module"]
         and identity(data) == PREVIOUS_BINDING == binding["previous_binding"],
         "entire original fixed3435 module and complete input")
    module = types.ModuleType("native22_exact_previous3435_source_binding")
    module.__file__ = "complete-previous3435-source-binding.py"
    compiled = compile(code, module.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, module.__dict__)
    codes = {item.co_name: item for item in compiled.co_consts if isinstance(item, types.CodeType)}
    actual = {name: value for name, value in vars(module).items()
              if isinstance(value, types.FunctionType) and value.__module__ == module.__name__}
    need(set(codes) == set(actual) == {"need", "identity", "unique_pairs", "reject_number", "parse",
                                      "function_body", "functions", "restore_stage", "original_binding", "bind"}
         and all(actual[name].__code__ is codes[name] for name in actual)
         and module.SOURCE == PREVIOUS and module.PARENT == PARENT and module.BINDING == PREVIOUS_BINDING,
         "all ten complete original validators and unchanged original constants")
    historical, report = module.bind(raw, data)
    need(identity(historical) == PARENT and report["source"] == PREVIOUS
         and report["reconstructed_parent_executed"] is False,
         "entire original source admission really replayed, no ancestral execution")
    return historical, report


def owner_derivation(binding):
    original = binding["complete_original_Owner"].encode("ascii")
    current = original
    pin = {key: binding["original_Owner"][key] for key in ("bytes", "sha256")}
    need(identity(current) == pin, "entire exact original23247 Owner")
    rows = binding["complete_Owner_source_edits"]
    need(len(rows) == 3, "only three approved Owner source changes")
    for row in rows:
        before, after, at = row["before"].encode("ascii"), row["after"].encode("ascii"), row["offset"]
        need(identity(current) == row["whole_before"] and current.count(before) == 1
             and current[at:at + len(before)] == before, "entire approved Owner intermediate")
        new = current.replace(before, after, 1)
        need(identity(new) == row["whole_after"] and new.count(after) == 1
             and new[at:at + len(after)] == after
             and new.replace(after, before, 1) == current
             and new[:at] + before + new[at + len(after):] == current,
             "complete Owner forward and both inverses")
        current = new
    need(current == binding["complete_current_Owner"].encode("ascii")
         and identity(current) == OWNER == binding["Owner"],
         "entire current26483 Owner, not an older transaction adapter")
    return dict(original=pin, current=OWNER, complete_three_source_edits=rows,
                whole_forward_and_two_inverses=True, actual_image_Owner_validation_required=True, actual_image_Owner_verified_here=False)


def bind(raw, binding_raw):
    need(identity(raw) == SOURCE and identity(binding_raw) == BINDING,
         "whole exact current source and complete frozen bridge")
    binding = parse(binding_raw)
    need(binding["schema"] == "heptatorch.saved6-prefix3445.native22-source-binding-plan.v1"
         and binding["current"] == SOURCE and binding["parent"] == PARENT
         and binding["previous_application_source"] == PREVIOUS
         and binding["previous_application_commit"] == "665af54df3d146bd48b41fa6cb0774b9f5b0d05e",
         "exact new source and separate immutable old22 ancestry")
    stages = binding["complete_stages"]
    need(len(stages) == 3 and [row["name"] for row in stages] ==
         ["retained_freed7_four_helpers", "Int64_exact_argument", "Saved6_six_helpers"]
         and stages[0]["parent"] == PREVIOUS and stages[-1]["current"] == SOURCE
         and stages[0]["current"] == stages[1]["parent"]
         and stages[1]["current"] == stages[2]["parent"],
         "complete three-stage source chain with no omitted intermediate")
    index = binding["source_index"]
    need(index["source"] == SOURCE and index["functions"] == 3445 and index["Owner"] ==
         dict(path="owners.hepta", **OWNER), "actual published current source/Owner index")
    cursor, parts = 0, []
    for ordinal, part in enumerate(index["parts"]):
        need(part["part"] == ordinal and part["offset"] == cursor, "all source intervals in published order")
        piece = raw[cursor:cursor + part["bytes"]]
        need(identity(piece) == {key: part[key] for key in ("bytes", "sha256")}, "entire published source part")
        parts.append(dict(part=ordinal, offset=cursor, identity=identity(piece)))
        cursor += len(piece)
    need(cursor == len(raw) and len(parts) == 4, "complete published source coverage and EOF")
    original, p6 = restore_append(raw, stages[2])
    retained, pi = restore_argument(original, stages[1])
    previous, p4 = restore_append(retained, stages[0])
    old, _ = functions(previous)
    new, offsets = functions(raw)
    changed = [name for name in old if old[name] != new[name]]
    added = stages[0]["added_names"] + stages[2]["added_names"]
    need(len(old) == 3435 and len(new) == 3445 and changed == [stages[1]["target"]]
         and list(new) == list(old) + added
         and all(old[name].splitlines()[0] == new[name].splitlines()[0] for name in old),
         "3434 old bodies unchanged, one approved argument and ten additions; all old ABI preserved")
    historical, prior_proof = previous_binding(previous, binding)
    owner_proof = owner_derivation(binding)
    return historical, dict(
        schema="heptatorch.saved6-prefix3445.actual-native22-source-binding.v1",
        status="PASS_WHOLE_CURRENT_SOURCE_AND_EXACT_HISTORICAL_PARENT_BINDING",
        source=SOURCE, historical_parent=PARENT, previous_application_source=PREVIOUS,
        binding_input=BINDING, complete_published_source_parts=parts,
        complete_source_stages=[p4, pi, p6], complete_previous_source_binding=prior_proof,
        original_function_count=3435, current_function_count=3445,
        changed_original_functions=changed, added_functions=added,
        all_other3434_bodies_unchanged=True, all_original_ABI_unchanged=True,
        complete_actual_Owner_source_contract=owner_proof, required_actual_Owner=OWNER,
        original_source_rules_replayed_without_changes=True,
        historical_HIA_executed=False, reconstructed_parent_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False, qualification="HOLD")
