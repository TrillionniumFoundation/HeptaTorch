"""Exact current3777 source with three immutable historical application contracts.

Only source bytes are inspected here. Historical HIA is reconstructed to run its
unchanged Python validators; no historical or current HIA is executed.
"""
import ast
import hashlib
import json
import re
import types
from pathlib import Path

SOURCE = {"bytes":12194906,"sha256":"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}
OWNER = {"bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}
INPUT = {"bytes":1589895,"sha256":"912e9f44dc36e5a8d87fd3c5316456eb04bf3291ba3bd5de1d4c800db25da77f"}
ORIGINAL69 = {"bytes":220402,"sha256":"fef798854a1c44435066d367a91752b2c3ac00829189bb78e494b0604fa35ffc"}
ORIGINAL_BOOL = {"bytes":11275915,"sha256":"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"}
ORIGINAL_SAVED6 = {"bytes":11342766,"sha256":"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"}
DONOR = {"bytes":11299969,"sha256":"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes, "entire immutable bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def unique_pairs(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "unique complete JSON field")
        value[key] = item
    return value

def reject_number(token):
    raise ValueError("noninteger source metadata: " + token)

def parse(raw):
    need(type(raw) is bytes and raw.decode("ascii").encode("ascii") == raw,
         "complete immutable ASCII JSON")
    return json.loads(raw, object_pairs_hook=unique_pairs,
                      parse_float=reject_number, parse_constant=reject_number)

def functions(raw):
    need(type(raw) is bytes and all(byte < 128 for byte in raw), "whole ASCII HIA")
    first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z0-9_]*\n", raw)
    need(first is not None, "whole aggregate header")
    pattern = re.compile(rb"fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    result, cursor = {}, first.end()
    while cursor < len(raw):
        found = pattern.match(raw, cursor)
        need(found is not None, "no unparsed source byte")
        name = found[1].decode("ascii")
        need(name not in result, "one complete function name")
        result[name] = found[0]
        cursor = found.end()
    need(cursor == len(raw), "whole aggregate EOF")
    return result

def parts(raw, declaration):
    need(identity(raw) == declaration["source"], "entire published aggregate")
    cursor, result = 0, []
    for ordinal, row in enumerate(declaration["parts"]):
        need(row["ordinal"] == ordinal and row["offset"] == cursor,
             "complete published part order and interval")
        piece = raw[cursor:cursor + row["bytes"]]
        pin = {key: row[key] for key in ("bytes", "sha256")}
        need(identity(piece) == pin, "entire fixed source interval")
        result.append(dict(ordinal=ordinal, offset=cursor, identity=pin,
                           original_blob=row["blob"], original_path=row["path"]))
        cursor += len(piece)
    need(cursor == len(raw), "source intervals exhaust the actual whole")
    return result

def whole_module(raw, module_name, expected_functions):
    need(type(raw) is bytes, "whole fixed validator source")
    tree = ast.parse(raw, filename=module_name)
    need(not any(isinstance(node, (ast.Lambda, ast.ClassDef)) for node in ast.walk(tree)),
         "original validator has no hidden lambda or class")
    definitions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    need(definitions == set(expected_functions)
         and all(not node.decorator_list for node in tree.body if isinstance(node, ast.FunctionDef)),
         "entire original validator definition population")
    module = types.ModuleType(module_name)
    module.__file__ = module_name + ".py"
    compiled = compile(tree, module.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, module.__dict__)
    codes = {item.co_name: item for item in compiled.co_consts if isinstance(item, types.CodeType)}
    actual = {name: value for name, value in vars(module).items()
              if isinstance(value, types.FunctionType) and value.__module__ == module_name}
    need(set(codes) == set(actual) == definitions
         and all(actual[name].__code__ is codes[name] for name in actual),
         "all executed complete source validators are the original compiled objects")
    return module

def record_extension(current, data):
    old = data["complete_record_original"].encode("ascii")
    new = data["complete_record_current"]["raw"].encode("ascii")
    need(current["record_body"] == new
         and identity(new) == data["complete_record_current"]["identity"]
         and old == data["complete_original69"]["record_body"].encode("ascii"),
         "both entire named record bodies")
    before = b"branch v222 b26(v212,v213,v214,v215,v216,v217,v218,v219,v219,v218"
    after = (b'mse_graph_tag:u64 = call(v214) {"function":"mse3608_selected"}\n'
             b"  mse_graph_selected:bool = compare.ne(mse_graph_tag,v220)\n"
             b"  mse_graph_requires:u64 = bit.or(v218,v219)\n"
             b"  mse_save_left:u64 = select(mse_graph_selected,mse_graph_requires,v219)\n"
             b"  mse_save_right:u64 = select(mse_graph_selected,mse_graph_requires,v218)\n"
             b"  mse_or_multiply:bool = bool.or(v222,mse_graph_selected)\n"
             b"  branch mse_or_multiply b26(v212,v213,v214,v215,v216,v217,v218,v219,mse_save_left,mse_save_right")
    need(old.count(before) == new.count(after) == 1, "one explicit MSE source extension")
    at = old.index(before)
    need(old.replace(before, after, 1) == new
         and new.replace(after, before, 1) == old
         and new[:at] + before + new[at + len(after):] == old
         and old.splitlines()[0] == new.splitlines()[0],
         "entire record forward, both inverses and original ABI")
    selector = data["complete_MSE_selector"]["raw"].encode("ascii")
    need(current["mse3608_selected"] == selector
         and identity(selector) == data["complete_MSE_selector"]["identity"],
         "whole exact MSE selector, including bounded63280..63282 predicate")
    return dict(original=identity(old), current=identity(new), at=at,
                complete_before=before.decode("ascii"), complete_after=after.decode("ascii"),
                selector=identity(selector), unchanged_record_ABI=True,
                whole_forward=True, whole_global_inverse=True, whole_coordinate_inverse=True,
                observation_decoder_changed=False)

def owner_abi(current, data):
    original = data["complete_original69"]
    canonical = json.dumps(original, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    need(identity(canonical) == ORIGINAL69 and len(original) == 69,
         "all69 immutable original observer bodies")
    expected = {row["name"]: row for row in data["complete_current69_facts"]}
    need(set(expected) == set(original), "same69 names; no omitted observer predicate")
    changed, accepted = [], {}
    for name, text in original.items():
        prior = text.encode("ascii")
        body = current[name]
        need(identity(body) == expected[name]["body"]
             and body.splitlines()[0] == prior.splitlines()[0],
             "exact current whole observer body and original ABI: " + name)
        if body != prior:
            changed.append(name)
        accepted[name] = identity(body)
    need(changed == ["record_body"], "only explicit main MSE record extension")
    return dict(original_complete69=ORIGINAL69, complete_functions=accepted,
                unchanged_complete_bodies=68, changed_complete_bodies=changed,
                complete_record_extension=record_extension(current, data),
                Memory_decoder_methods_changed=False)

def bool_source(current, data):
    original = parse(data["complete_original_Bool_contract"].encode("ascii"))
    lock = original["lock"]
    target, alias = "rankn_i64_unary_tensor", "rankn_bool_bitwise_not_previous_unary_tensor"
    wrapper = original["complete_wrapper"].encode("ascii")
    prior = original["complete_original_target"].encode("ascii")
    renamed = prior.replace(("fn " + target + "(").encode("ascii"),
                            ("fn " + alias + "(").encode("ascii"), 1)
    need(current[target] == wrapper and current[alias] == renamed
         and identity(wrapper) == lock["wrapper"]
         and identity(prior) == lock["original_target"]
         and identity(renamed) == lock["alias"],
         "unchanged complete Bool wrapper and declaration-only Int64 fallback")
    call = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')
    closure, pending = {}, [target, alias]
    while pending:
        name = pending.pop()
        if name in closure:
            continue
        need(name in current, "every complete Bool dependency provider")
        closure[name] = identity(current[name])
        pending.extend(value.decode("ascii") for value in call.findall(current[name]))
    expected = {row["name"]: row["body"] for row in data["complete_current_Bool_closure"]}
    need(len(expected) == len(data["complete_current_Bool_closure"]) == 256
         and dict(sorted(closure.items())) == dict(sorted(expected.items())),
         "all256 actual transitive current dependencies with no missing or extra node")
    previous = lock["complete_dependency_closure"]
    changed = sorted(name for name in previous if closure.get(name) != previous[name])
    additional = sorted(set(closure) - set(previous))
    need(len(previous) == 241 and changed == ["private_tensor", "rankn_descriptor_valid"]
         and len(additional) == 15 and set(previous) <= set(closure),
         "all original241 functions preserved or explicitly extended; only15 new dependencies")
    changed_bodies = {row["name"]: row for row in data["complete_current_Bool_changed_bodies"]}
    need(set(changed_bodies) == set(changed) | set(additional),
         "all17 changed or newly reached full bodies supplied")
    for name, row in changed_bodies.items():
        need(current[name] == row["raw"].encode("ascii")
             and identity(current[name]) == row["identity"],
             "complete current owned-extension source body")
    for name in changed:
        alias_name = "owned_rankn_adam_previous_" + name
        before = current[alias_name].replace(("fn " + alias_name + "(").encode("ascii"),
                                           ("fn " + name + "(").encode("ascii"), 1)
        need(identity(before) == previous[name],
             "entire historical validator retained under a declaration-only alias")
    callers = sorted(name for name, body in current.items() if target.encode("ascii") in call.findall(body))
    need(callers == ["rankn_i64_unary_command"], "same sole original public157 caller")
    return dict(source=SOURCE, functions=3777, original_dependency_count=241,
                complete_dependency_closure=dict(sorted(closure.items())),
                unchanged_original_dependencies=239, changed_original_dependencies=changed,
                added_dependencies=additional, original_I64_body_unchanged_except_declaration=True,
                complete_wrapper_unchanged=True, original_public_caller_unchanged=True)

def bind(raw, binding_raw, donor_raw):
    need(identity(raw) == SOURCE and identity(binding_raw) == INPUT
         and identity(donor_raw) == DONOR, "exact current source, fixed complete bridge and real donor")
    data = parse(binding_raw)
    need(data["schema"] == "heptatorch.main3777.three-application-source-bridge-input.v1"
         and data["source"] == SOURCE and data["Owner"] == OWNER,
         "independent current3777 source identity")
    current = functions(raw)
    need(len(current) == 3777, "all3777 current definitions, unchanged complete source EOF")
    current_parts = parts(raw, data["current_source_parts"])
    donor_parts = parts(donor_raw, data["donor_source_parts"])
    abi = owner_abi(current, data)
    bool_current = bool_source(current, data)
    views = parse(data["complete_original94_view_contracts"].encode("ascii"))
    need(len(views) == 10
         and all(current[name] == body.encode("ascii") for name, body in views.items()),
         "all ten complete original94 create/view/release bodies unchanged")
    old_binding_raw = data["complete_original_Saved6_binding"].encode("ascii")
    old_binding = parse(old_binding_raw)
    module_raw = data["complete_original_Saved6_module"].encode("ascii")
    old = whole_module(module_raw, "exact_original_saved6_source_binding",
        ("need", "identity", "unique_pairs", "reject_number", "parse", "function_body",
         "functions", "restore_append", "restore_argument", "previous_binding", "owner_derivation", "bind"))
    need(old.SOURCE == ORIGINAL_SAVED6 and old.OWNER == OWNER
         and old.BINDING == identity(old_binding_raw),
         "entire unchanged historical Saved6 source-validator interface")
    stages = old_binding["complete_stages"]
    need(len(stages) == 3 and stages[2]["parent"] == DONOR,
         "historical six-helper suffix starts at this exact donor")
    old_source = donor_raw + stages[2]["complete_append"].encode("ascii")
    need(identity(old_source) == ORIGINAL_SAVED6, "entire exact old3445 source reconstructed")
    historical, old_proof = old.bind(old_source, old_binding_raw)
    retained, argument_proof = old.restore_argument(donor_raw, stages[1])
    previous, retained_proof = old.restore_append(retained, stages[0])
    previous_binding = parse(old_binding["complete_previous_binding"].encode("ascii"))
    ordinary = previous_binding["complete_stages"][1]
    need(ordinary["name"] == "ordinary57" and ordinary["current"] == identity(previous),
         "exact fixed ordinary57 predecessor")
    replacement = ordinary["replacement"]
    before, after = replacement["before"].encode("ascii"), replacement["after"].encode("ascii")
    at = replacement["at"]
    need(previous.count(after) == 1 and previous[at:at + len(after)] == after,
         "one complete ordinary57 inverse context")
    old_bool = previous.replace(after, before, 1)
    need(old_bool == previous[:at] + before + previous[at + len(after):]
         and identity(old_bool) == ORIGINAL_BOOL == ordinary["parent"]
         and old_bool.count(before) == 1 and old_bool.replace(before, after, 1) == previous,
         "entire old Bool source, both inverse constructions and forward")
    original_bool = whole_module(data["complete_original_Bool_cases"].encode("ascii"),
        "exact_original_bool25_cases",
        ("need", "identity", "load", "validate_source", "planned_command", "execute"))
    bool_historical = original_bool.validate_source(
        old_bool, data["complete_original_Bool_contract"].encode("ascii"))
    original_bodies = data["complete_original69"]
    old_table = functions(old_source)
    bool_table = functions(old_bool)
    need(all(old_table[name] == bool_table[name] == text.encode("ascii")
             for name, text in original_bodies.items()),
         "all original69 bodies still validated in both exact historical sources")
    return historical, dict(
        schema="heptatorch.main3777.three-application-source-binding.v1",
        status="PASS_CURRENT3777_AND_COMPLETE_HISTORICAL_APPLICATION_SOURCE_BINDINGS",
        source=SOURCE, required_Owner=OWNER, binding_input=INPUT,
        complete_current_source_parts=current_parts, complete_donor_parts=donor_parts,
        complete_current_owner_ABI=abi, complete_current_Bool_source=bool_current,
        complete_original94_view_contracts={name: identity(body.encode("ascii"))
                                           for name, body in views.items()},
        complete_original_Saved6_source_binding=old_proof,
        complete_original_Bool_source_binding=bool_historical,
        complete_original_Int64_argument_inverse=argument_proof,
        complete_original_retained_helper_inverse=retained_proof,
        original_Bool_ordinary57_inverse=dict(original=identity(old_bool), current=identity(previous),
                                             whole_forward=True, whole_global_inverse=True,
                                             whole_coordinate_inverse=True),
        historical_HIA_executed=False, current_HIA_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        actual_current_Owner_bound_by_image_reader=False,
        actual_current_image_identity=None, qualification="HOLD")


def bind_received(raw, binding_raw, records, read_complete):
    """Re-read all four actual pinned donor files; never accept a synthetic report."""
    data = parse(binding_raw)
    expected = data["donor_source_parts"]["parts"]
    need(type(records) is list and len(records) == len(expected) == 4,
         "all four current same-workspace historical donor inputs")
    pieces = []
    for ordinal, (row, fixed) in enumerate(zip(records, expected)):
        pin = {key: fixed[key] for key in ("bytes", "sha256")}
        path = Path(row["path"])
        need(row["ordinal"] == fixed["ordinal"] == ordinal
             and row["source_path"] == fixed["path"] and row["identity"] == pin
             and path.is_absolute() and path == path.resolve(strict=True),
             "same complete donor origin and canonical current input path")
        piece = read_complete(path, pin)
        need(identity(piece) == pin, "whole independently read donor part")
        pieces.append(piece)
    return bind(raw, binding_raw, b"".join(pieces))
