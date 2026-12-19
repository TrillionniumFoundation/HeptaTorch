#!/usr/bin/env python3
"""Exact Bool+ordinary57 source binding for the unchanged22 application.

Only immutable source text is restored. Actual native execution and Memory use
the current combined source; reconstructed ancestors serve original validators.
"""
import hashlib
import json
import re
import types

SOURCE = {"bytes":11275912,"sha256":"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"}
PARENT = {"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}
BINDING = {"bytes":255350,"sha256":"03875e63a83562abb20bfaa7867a315cce30439fe7e074412fb8fecd817b878e"}
ANCESTOR3434 = {"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
BOOL_PARENT = {"bytes":11275915,"sha256":"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"}
OLD_MODULE = {"bytes":9960,"sha256":"f7f221ca2ffce61b5d0dba383b6354334f39c20d628b7eacf3b5c01dc9e21815"}
OLD_BINDING = {"bytes":206024,"sha256":"e924da0978e621f5979b294e16da301751663bb87390470c9f048168c3860dfa"}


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


def restore_stage(raw, row):
    need(identity(raw) == row["current"], "whole current source at each inverse stage")
    edit = row["replacement"]
    at, before, after = edit["at"], edit["before"].encode("ascii"), edit["after"].encode("ascii")
    need(type(at) is int and 0 <= at < len(raw) and before and after
         and identity(before) == edit["before_identity"] and identity(after) == edit["after_identity"],
         "entire fixed replacement bytes and coordinate")
    suffix = b""
    if "appended" in row:
        append = row["appended"]
        suffix = append["complete_body"].encode("ascii")
        need(type(append["at"]) is int and identity(suffix) == append["identity"]
             and append["at"] + len(suffix) == len(raw) and raw[append["at"]:] == suffix,
             "complete one-function appended suffix and physical EOF")
        prefix = raw[:append["at"]]
    else:
        prefix = raw
    need(prefix.count(after) == 1 and prefix[at:at + len(after)] == after,
         "one entire current replacement at its fixed coordinate")
    global_inverse = prefix.replace(after, before, 1)
    coordinate_inverse = prefix[:at] + before + prefix[at + len(after):]
    need(global_inverse == coordinate_inverse and identity(global_inverse) == row["parent"],
         "both full inverse constructions restore exact stage parent")
    parent = global_inverse
    need(parent.count(before) == 1 and parent[at:at + len(before)] == before
         and parent.replace(before, after, 1) + suffix == raw
         and parent[:at] + after + parent[at + len(before):] + suffix == raw,
         "both full forward constructions reproduce exact stage current source")
    return parent, dict(stage=row["name"], parent=identity(parent), current=identity(raw),
                        replacement_name=edit["name"], coordinate=at,
                        before=identity(before), after=identity(after), suffix=identity(suffix),
                        whole_global_inverse_equal=True, whole_coordinate_inverse_equal=True,
                        whole_global_forward_equal=True, whole_coordinate_forward_equal=True)


def original_binding(ancestor, binding):
    module_raw = binding["complete_original3434_module"].encode("ascii")
    data_raw = binding["complete_original3434_binding"].encode("ascii")
    need(identity(module_raw) == OLD_MODULE == binding["original3434_module_identity"]
         and identity(data_raw) == OLD_BINDING == binding["original3434_binding_identity"],
         "entire immutable prior3434 module and its complete source binding input")
    module = types.ModuleType("native22_exact_original3434_source_binding")
    module.__file__ = "complete-original3434-source-binding.py"
    compiled = compile(module_raw, module.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, module.__dict__)
    codes = {code.co_name: code for code in compiled.co_consts if isinstance(code, types.CodeType)}
    actual = {name: value for name, value in vars(module).items()
              if isinstance(value, types.FunctionType) and value.__module__ == module.__name__}
    need(set(codes) == set(actual) == {"need", "identity", "unique_pairs", "reject_number",
                                      "parse", "function_body", "bind"}
         and all(actual[name].__code__ is codes[name] for name in actual),
         "all seven unchanged original source-binding function bodies")
    need(module.SOURCE == ANCESTOR3434 and module.PARENT == PARENT and module.BINDING == OLD_BINDING,
         "the original module retains all original source constants without overrides")
    historical, report = module.bind(ancestor, data_raw)
    need(identity(historical) == PARENT and report["source"] == ANCESTOR3434
         and report["historical_parent"] == PARENT and report["reconstructed_parent_executed"] is False,
         "entire exact historical parent returned by unchanged original source validation")
    return historical, report, module.parse(data_raw)


def bind(raw, binding_raw):
    need(identity(raw) == SOURCE, "entire actual Bool+ordinary57 source, no source override")
    need(identity(binding_raw) == BINDING, "entire combined-source application binding map")
    binding = parse(binding_raw)
    need(binding["schema"] == "heptatorch.bool-ordinary57-affinity3435.native22-source-binding-plan.v1"
         and binding["current"] == SOURCE and binding["parent"] == PARENT
         and binding["ancestor3434"] == ANCESTOR3434 and binding["bool_parent"] == BOOL_PARENT
         and binding["original_application_commit"] == "39a1718248241ca58634e7f2abaada5dd75f2bfc",
         "fixed source, source order and unchanged application ancestry")
    stages = binding["complete_stages"]
    need(type(stages) is list and len(stages) == 2
         and [row["name"] for row in stages] == ["bool3435", "ordinary57"]
         and stages[0]["parent"] == ANCESTOR3434 and stages[0]["current"] == BOOL_PARENT
         and stages[1]["parent"] == BOOL_PARENT and stages[1]["current"] == SOURCE,
         "only the two full approved source stages")
    boolean, ordinary = stages
    need(boolean["replacement"]["name"] == "rankn_i64_unary_tensor"
         and boolean["appended"]["name"] == "rankn_bool_bitwise_not_previous_unary_tensor"
         and ordinary["replacement"]["name"] == "backward_command" and "appended" not in ordinary,
         "two replaced whole functions and one original I64 alias only")
    old_command = ordinary["replacement"]["before"].encode("ascii")
    new_command = ordinary["replacement"]["after"].encode("ascii")
    old_call, new_call = b'{"function":"ranknf32dag_extended"}', b'{"function":"ranknf32dag_graph"}'
    need(old_command.count(old_call) == new_command.count(new_call) == 1
         and old_command.replace(old_call, new_call, 1) == new_command
         and new_command.replace(new_call, old_call, 1) == old_command,
         "ordinary57 changes only the one complete callee token; all other command logic remains")
    bool_source, ordinary_proof = restore_stage(raw, ordinary)
    ancestor, boolean_proof = restore_stage(bool_source, boolean)
    old_table, old_offsets = functions(ancestor)
    table, offsets = functions(raw)
    alias = boolean["appended"]["name"]
    target = boolean["replacement"]["name"]
    need(len(old_table) == 3434 and len(table) == 3435
         and list(table) == list(old_table) + [alias] and alias not in old_table,
         "all original function names and order plus the sole Bool alias")
    need(table[alias] == old_table[target].replace(
             ("fn " + target + "(").encode("ascii"), ("fn " + alias + "(").encode("ascii"), 1)
         and table[target] == boolean["replacement"]["after"].encode("ascii")
         and table["backward_command"] == new_command and old_table["backward_command"] == old_command,
         "whole approved Bool dispatch, exact old I64 alias and ordinary57 command")
    changed = [name for name in old_table if old_table[name] != table[name]]
    need(set(changed) == {target, "backward_command"} and len(changed) == 2,
         "every other3432 original function body remains byte identical")
    historical, historical_report, old_binding = original_binding(ancestor, binding)
    groups = {}
    populations = (
        ("complete_created_leaf_current_bindings", 127, 0),
        ("complete_inline_current_bindings", 35, 0),
        ("complete_error_current_bindings", 48, 1),
        ("complete_retained_count_current_bindings", 9, 0),
    )
    for key, count, changed_expected in populations:
        records = old_binding[key]
        need(len(records) == count and len({row["name"] for row in records}) == count,
             "entire original application source population: " + key)
        checks, changed_count = [], 0
        for row in records:
            name = row["name"]
            old_body, current_body = old_table[name], table[name]
            need(old_offsets[name] == row["current_offset"] and identity(old_body) == row["current_identity"],
                 "whole previously admitted3434 body: " + name)
            if name == "backward_command":
                need(key == "complete_error_current_bindings" and old_body == old_command
                     and current_body == new_command, "only the declared ordinary57 routing change")
                disposition = "EXPLICIT_SINGLE_CALLEE_ORDINARY57_ROUTING_CHANGE"
                changed_count += 1
            else:
                need(old_body == current_body, "whole unchanged current application contract body: " + name)
                disposition = "UNCHANGED_COMPLETE_BODY_FROM3434"
            checks.append(dict(name=name, ancestor_offset=old_offsets[name], current_offset=offsets[name],
                               ancestor_identity=identity(old_body), current_identity=identity(current_body),
                               disposition=disposition, entire_bodies_checked=True))
        need(changed_count == changed_expected, "exact current changed/unchanged count: " + key)
        groups[key] = dict(total=count, changed_from3434=changed_count,
                           unchanged_from3434=count - changed_count, complete_functions=checks)
    names = old_binding["original69_ABI_unchanged_names"]
    need(len(names) == len(set(names)) == 69, "all original69 observer ABI bodies")
    abi = {}
    for name in names:
        need(old_table[name] == table[name], "entire current observer ABI unchanged: " + name)
        abi[name] = dict(ancestor_offset=old_offsets[name], current_offset=offsets[name],
                         identity=identity(table[name]))
    unchanged = [[name, identity(old_table[name])] for name in old_table if name not in changed]
    canonical = json.dumps(unchanged, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return historical, dict(
        schema="heptatorch.bool-ordinary57-affinity3435.actual-native22-source-binding.v1",
        status="PASS_WHOLE_CURRENT_SOURCE_AND_EXACT_HISTORICAL_PARENT_BINDING",
        source=SOURCE, historical_parent=PARENT, ancestor3434=ANCESTOR3434, bool_parent=BOOL_PARENT,
        binding_input=BINDING, complete_source_stages=[boolean_proof, ordinary_proof],
        complete_unchanged_original3434_binding=historical_report,
        original_function_order_preserved=True, original_function_count=3434, current_function_count=3435,
        changed_original_functions=changed, added_function=alias,
        complete_unchanged_body_count=3432, complete_unchanged_body_map_identity=identity(canonical),
        all_unchanged_bodies_compared_byte_for_byte=True,
        complete_contract_groups=groups, complete_original69_ABI=abi,
        original_error_contract_population=dict(total=48, unchanged=47,
                                                approved_single_callee_change="backward_command"),
        original_fixture_source_identity_preserved=True, historical_HIA_executed=False,
        reconstructed_parent_executed=False, source_decode_only=True, compiler_executed=False,
        native_executed=False, Torch_executed=False, qualification="HOLD")
