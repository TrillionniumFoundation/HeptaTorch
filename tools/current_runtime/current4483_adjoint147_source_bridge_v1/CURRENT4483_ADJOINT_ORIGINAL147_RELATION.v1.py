"""Exact source relation for the current Adjoint scalar cutpoint.

The original ADJOINT_MODEL.verify and READ_MODEL.multi bytes stay unchanged.
Only the admitted dtype0/dtype4 primitive source relation is normalized after
the complete current result has been checked against the complete prior result.
No HIA compiler, native process, Torch, or SOURCE admission is performed here.
"""
import copy, hashlib, json, re, zlib

NAME = "normalization_cast_add_word_r46_v1"
MODEL = dict(bytes=13314, sha256="c483c4b79704dc4729764b47062ba6f756df3ac22442130c86da6e492f1dd7ae")
VM = dict(bytes=15125, sha256="0429a8987d7aee1c3d97bb74dad0a46fc2df0138abfab3dba062fdab04783dcb")
BEFORE = dict(bytes=1169, sha256="c67def37254a857b8ef2fdf918254fd0dc3a7c66e7393a6626ccc4f6b3ab9f03")
AFTER = dict(bytes=2831, sha256="6b9ebfd965ba73b138628682a1f03d86214962205cf5f382e666097e793f7b50")
CURRENT_SEMANTIC = dict(bytes=15713632, sha256="45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c")
MAIN = ("normalization_cast_view_backward_r46_v1", "rankn_cast_ad_low_scatter_r46_v1")
LEAVES = ("addf", "half_addsub_f64")

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def functions(raw):
    text = raw.decode("utf-8")
    result = {}
    for match in re.finditer(r"^fn (\w+)\([^\n]*\) -> [^\n]* entry\(\w+\)\n", text, re.M):
        end = text.find("\nend\n", match.end())
        need(end >= 0 and match[1] not in result, "complete unique source function")
        result[match[1]] = text[match.start():end + 5]
    need(result, "complete function population")
    return result

def callees(body):
    result = set()
    for line in body.splitlines():
        if " = call(" not in line:
            continue
        match = re.fullmatch(r"\s*(?:\w+:\w+,)*\w+:\w+ = call\([^)]*\) (\{.*\})", line)
        need(match is not None, "complete direct call syntax")
        attributes = json.loads(match[1])
        need(type(attributes.get("function")) is str, "explicit direct call target")
        result.add(attributes["function"])
    return result

def blocks(body):
    header = body[:body.index("\n") + 1]
    matches = list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n", body, re.M))
    result = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else body.rfind("end\n")
        need(match[1] not in result and end > match.end(), "complete unique scalar block")
        parameters = [] if not match[2] else match[2].split(",")
        need(all(re.fullmatch(r"\w+:u64", value) for value in parameters), "whole u64 block parameters")
        lines = [line.strip() for line in body[match.end():end].splitlines() if line.strip()]
        need(sum(line.startswith(("branch ", "ret(")) for line in lines) == 1
             and lines[-1].startswith(("branch ", "ret(")), "one final complete scalar block terminator")
        result[match[1]] = dict(
            parameters=[value.split(":")[0] for value in parameters],
            whole_utf8=body[match.start():end],
            lines=lines)
    need(result, "scalar block population")
    return header, result

def scalar_route(body, dtype):
    need(type(dtype) is int and dtype in (0, 4), "only the original model dtype0/dtype4 domain")
    header, table = blocks(body)
    need(header == "fn normalization_cast_add_word_r46_v1(dtype:u64,left:u64,right:u64) -> (u64) effects(read,write,trap) entry(start)\n",
         "whole original scalar ABI")
    left, right = ("original-argument", "left"), ("original-argument", "right")
    target, values = "start", [dtype, left, right]
    route, calls, pure_prefix = [], [], []
    for _ in range(8):
        need(target in table, "complete route block")
        block = table[target]
        need(len(block["parameters"]) == len(values), "route block argument arity")
        environment = dict(zip(block["parameters"], values))
        route.append(target)
        jumped = False
        def take(arguments):
            names = [] if not arguments else arguments.split(",")
            need(all(name in environment for name in names), "defined route operands")
            return [environment[name] for name in names]
        for line in block["lines"]:
            branch = re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
            if branch:
                condition = environment[branch[1]]
                need(type(condition) is bool, "exact route condition")
                target, arguments = (branch[2], branch[3]) if condition else (branch[4], branch[5])
                values = take(arguments)
                jumped = True
                break
            returned = re.fullmatch(r"ret\((\w+)\)", line)
            if returned:
                need(len(calls) == 1 and environment[returned[1]] == ("original-call-result", 0),
                     "return exactly the one original scalar addition")
                wanted = dict(function="addf", arguments=[left, right]) if dtype == 0 else dict(
                    function="half_addsub_f64", arguments=[left, right, 1, 1])
                need(calls[0] == wanted, "original scalar callee, operand order and flags")
                return dict(dtype=dtype, blocks=route, calls=calls,
                            pure_prefix=pure_prefix, returned_call=0)
            instruction = re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?", line)
            need(instruction is not None, "complete scalar prefix instruction")
            name, value_type, operation, arguments, attributes = instruction.groups()
            need(name not in environment, "unique scalar SSA definition")
            operands = take(arguments)
            attributes = json.loads(attributes) if attributes else {}
            if operation == "const":
                need(value_type == "u64" and not operands and set(attributes) == {"value"}
                     and type(attributes["value"]) is int and 0 <= attributes["value"] < 1 << 64,
                     "pure bounded scalar constant")
                value = attributes["value"]
            elif operation in ("compare.eq", "compare.ge", "compare.le"):
                need(value_type == "bool" and len(operands) == 2
                     and all(type(value) is int for value in operands) and not attributes,
                     "pure exact integer comparison")
                a, b = operands
                value = (a == b) if operation == "compare.eq" else (a >= b) if operation == "compare.ge" else (a <= b)
            elif operation == "bool.and":
                need(value_type == "bool" and len(operands) == 2
                     and all(type(value) is bool for value in operands) and not attributes,
                     "pure exact boolean conjunction")
                value = operands[0] and operands[1]
            elif operation == "call":
                need(value_type == "u64" and set(attributes) == {"function"}
                     and attributes["function"] in LEAVES and not calls,
                     "only the one original terminal scalar call")
                calls.append(dict(function=attributes["function"], arguments=operands))
                value = ("original-call-result", 0)
            else:
                raise AssertionError("unadmitted effect or arithmetic in scalar guard: " + operation)
            environment[name] = value
            if operation != "call":
                pure_prefix.append(dict(block=route[-1], instruction=line, value=value))
        need(jumped, "scalar block complete terminator")
    raise AssertionError("bounded acyclic scalar route")

def primitive_relation(before, after):
    need(pin(before.encode()) == BEFORE and pin(after.encode()) == AFTER, "complete fixed primitive endpoints")
    old_header, old_blocks = blocks(before)
    new_header, new_blocks = blocks(after)
    need(old_header == new_header, "unchanged whole scalar ABI")
    need(set(old_blocks) == {"start", "half_select", "half_add", "f32", "f64"}, "whole original block set")
    need(set(new_blocks) == set(old_blocks) | {"complex32_select", "complex32_add"}, "only two added blocks")
    for name in ("start", "half_add", "f32", "f64"):
        need(old_blocks[name]["whole_utf8"] == new_blocks[name]["whole_utf8"], "whole retained scalar block " + name)
    old_branch = "branch half half_add(hd,hl,hr) f64(hl,hr)"
    new_branch = "branch half half_add(hd,hl,hr) complex32_select(hd,hl,hr)"
    need(before.count(old_branch) == after.count(new_branch) == 1, "unique exact false-edge change")
    inserted = new_blocks["complex32_select"]["whole_utf8"] + new_blocks["complex32_add"]["whole_utf8"]
    anchor = "block f32(v4:u64,v5:u64)\n"
    need(before.count(anchor) == after.count(anchor) == 1, "unique whole insertion anchor")
    forward = before.replace(old_branch, new_branch, 1).replace(anchor, inserted + anchor, 1)
    need(forward == after, "whole primitive forward transformation")
    need(after.replace(inserted, "", 1).replace(new_branch, old_branch, 1) == before,
         "whole primitive inverse transformation")
    expected_calls = {"addf", "half_addsub_f64", "normalization_cast_word_r46_v1"}
    need(callees(before) == callees(after) == expected_calls, "whole direct callee sets")
    routes = []
    for dtype in (0, 4):
        original = scalar_route(before, dtype)
        current = scalar_route(after, dtype)
        need(original["calls"] == current["calls"] and original["returned_call"] == current["returned_call"],
             "all original scalar operands and return provenance")
        need(current["blocks"] == (["start", "f32"] if dtype == 0 else
                                  ["start", "half_select", "complex32_select", "f64"]),
             "complete admitted current route")
        need("complex32_add" not in current["blocks"] and "half_add" not in current["blocks"],
             "new complex and half conversion arms unreachable in original scalar domain")
        routes.append(dict(dtype=dtype, original=original, current=current))
    return dict(whole_before=BEFORE, whole_after=AFTER, exact_forward_inverse=True,
                whole_unchanged_blocks=["start", "half_add", "f32", "f64"],
                inserted_complete_blocks=inserted, domain=[0, 4], symbolic_routes=routes,
                all_left_right_values_preserved_symbolically=True,
                complex32_behavior_not_admitted_by_this_relation=True)

def read_row(read, row):
    return read(row["path"], row)

def inflate(read, entry):
    packed = read_row(read, entry["compressed"])
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, entry["decoded"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "one complete bounded original zlib stream")
    raw += decoder.flush()
    need(pin(raw) == ident(entry["decoded"]), "whole original decoded bytes")
    return raw

def whole_record(row):
    need(set(row) == {"bytes", "sha256", "whole_utf8"}, "complete source/spec text record")
    raw = row["whole_utf8"].encode("utf-8")
    need(pin(raw) == ident(row), "complete source/spec text identity")
    return raw

def invert_two(semantic, spec):
    base = semantic
    need(set(spec["functions"]) == set(MAIN), "exactly the two original Adjoint loop transformations")
    for name in MAIN:
        row = spec["functions"][name]
        before, after = row["before"]["text"].encode(), row["after"]["text"].encode()
        need(pin(before) == ident(row["before"]) and pin(after) == ident(row["after"]),
             "whole original model loop endpoints " + name)
        transformed = before
        for edit in row["exact_edits"]:
            a, b = edit["before"].encode(), edit["after"].encode()
            need(transformed.count(a) == 1, "one exact original loop edit")
            transformed = transformed.replace(a, b, 1)
        need(transformed == after, "all original exact loop edits retained")
        reversed_body = after
        for edit in reversed(row["exact_edits"]):
            a, b = edit["before"].encode(), edit["after"].encode()
            need(reversed_body.count(b) == 1, "one exact original loop inverse")
            reversed_body = reversed_body.replace(b, a, 1)
        need(reversed_body == before, "complete original loop inverse")
        need(base.count(after) == 1, "one complete current loop after body")
        base = base.replace(after, before, 1)
    replay = base
    for name in MAIN:
        before, after = (spec["functions"][name][key]["text"].encode() for key in ("before", "after"))
        need(replay.count(before) == 1, "one complete original loop before body")
        replay = replay.replace(before, after, 1)
    need(replay == semantic, "entire semantic source reconstructed from the independent Adjoint base")
    alternate = semantic
    for name in reversed(MAIN):
        before, after = (spec["functions"][name][key]["text"].encode() for key in ("before", "after"))
        need(alternate.count(after) == 1, "one complete opposite-order loop inverse")
        alternate = alternate.replace(after, before, 1)
    need(alternate == base, "both original whole loop inverse orders equal")
    return base

def prepare(read, request):
    model_raw = read_row(read, request["original_model"])
    vm_raw = read_row(read, request["original_vm"])
    need(pin(model_raw) == MODEL and pin(vm_raw) == VM, "whole unchanged original model and VM")
    old_spec_raw = read_row(read, request["prior_composed_spec"])
    effective_spec_raw = read_row(read, request["original_effective_spec"])
    old_spec, effective_spec = json.loads(old_spec_raw), json.loads(effective_spec_raw)
    need(enc(old_spec) == old_spec_raw and enc(effective_spec) == effective_spec_raw,
         "complete original canonical spec bytes")
    need(set(old_spec) == set(effective_spec) and
         all(old_spec[key] == effective_spec[key] for key in old_spec if key != "parent_runtime"),
         "complete original effective spec retained except the declared model-base identity")
    prior_result_raw = inflate(read, request["prior_complete_result"])
    prior_results = json.loads(prior_result_raw)
    prior_relation_raw = inflate(read, request["prior_complete_relation"])
    prior_relation = json.loads(prior_relation_raw)
    need(set(prior_relation) == {"before", "after", "original_spec", "current_spec",
                                "original_two_exact_function_inverses",
                                "all4460_definitions_equal_current", "verifier"},
         "complete original e09 source relation fields")
    need(prior_relation["original_two_exact_function_inverses"] is True
         and prior_relation["all4460_definitions_equal_current"] is True
         and prior_relation["verifier"] == MODEL, "original complete e09 source relation predicates")
    old_runtime_raw = whole_record(prior_relation["before"])
    old_semantic_raw = whole_record(prior_relation["after"])
    historical_spec_raw = whole_record(prior_relation["original_spec"])
    need(whole_record(prior_relation["current_spec"]) == old_spec_raw,
         "actual prior composed spec equals the complete prior relation spec")
    historical_spec = json.loads(historical_spec_raw)
    need(enc(historical_spec) == historical_spec_raw and set(historical_spec) == set(old_spec)
         and all(historical_spec[key] == old_spec[key] for key in old_spec if key != "parent_runtime"),
         "complete actual historical spec differs only by the model-base identity")
    need(pin(old_runtime_raw) == ident(old_spec["parent_runtime"])
         and invert_two(old_semantic_raw, old_spec) == old_runtime_raw,
         "complete original e09 semantic-to-Adjoint-base inverse retained")
    semantic_raw = read_row(read, request["current_semantic_runtime"])
    need(pin(semantic_raw) == CURRENT_SEMANTIC, "whole actual current4470 semantic endpoint")
    runtime_raw = invert_two(semantic_raw, old_spec)
    old_functions, current_functions = functions(old_runtime_raw), functions(runtime_raw)
    old_semantic_functions, current_semantic_functions = functions(old_semantic_raw), functions(semantic_raw)
    need(len(old_functions) == len(old_semantic_functions) == 4460
         and len(current_functions) == len(current_semantic_functions) == 4470,
         "complete actual original4460/current4470 model-base function populations")
    need(set(old_functions) == set(old_semantic_functions)
         and set(current_functions) == set(current_semantic_functions),
         "all semantic and base definitions retained")
    for name in current_functions:
        expected = old_spec["functions"][name]["before"]["text"] if name in MAIN else current_semantic_functions[name]
        need(current_functions[name] == expected, "every complete current model-base definition " + name)
    for name in old_functions:
        expected = old_spec["functions"][name]["before"]["text"] if name in MAIN else old_semantic_functions[name]
        need(old_functions[name] == expected, "every complete prior model-base definition " + name)
    delta_raw = read_row(read, request["primitive_delta"])
    delta = json.loads(delta_raw)
    need(delta["name"] == NAME and delta["entry"]["ABI_unchanged"] is True, "exact scalar primitive delta")
    entry = delta["entry"]
    need(ident(entry["before"]) == BEFORE and ident(entry["after"]) == AFTER,
         "fixed full primitive byte identities")
    need(old_functions[NAME] == entry["before"]["text"] and current_functions[NAME] == entry["after"]["text"],
         "whole primitive bodies in complete prior/current model bases")
    route_proof = primitive_relation(old_functions[NAME], current_functions[NAME])
    need(sorted(callees(old_functions[NAME])) == entry["before_calls"]
         and sorted(callees(current_functions[NAME])) == entry["after_calls"], "declared whole callee lists")
    for name in MAIN:
        need(old_functions[name] == current_functions[name] == old_spec["functions"][name]["before"]["text"],
             "both complete original model loop baseline bodies unchanged " + name)
        need(old_semantic_functions[name] == current_semantic_functions[name] == old_spec["functions"][name]["after"]["text"],
             "both complete original model loop semantic bodies unchanged " + name)
    pending, closure = list(LEAVES), {}
    while pending:
        name = pending.pop()
        if name in closure:
            continue
        need(name in old_functions and name in current_functions, "complete scalar callee closure " + name)
        need(old_functions[name] == current_functions[name], "whole scalar callee body unchanged " + name)
        body = old_functions[name]
        targets = sorted(callees(body))
        closure[name] = dict(whole_utf8=body, **pin(body.encode()), callees=targets)
        pending.extend(targets)
    need(set(prior_results) == {"current", "original", "only_source_identities_changed"},
         "complete prior original/current result relation")
    prior_current, historical_result = prior_results["current"], prior_results["original"]
    need(prior_current["runtime"] == pin(old_runtime_raw) and prior_current["spec"] == pin(old_spec_raw)
         and prior_current["vm"] == VM, "whole prior current result input identities")
    need(historical_result["runtime"] == ident(historical_spec["parent_runtime"])
         and historical_result["spec"] == pin(historical_spec_raw) and historical_result["vm"] == VM,
         "actual original historical result and complete historical spec identities")
    prior_identities = [dict(path="/" + field, before=copy.deepcopy(historical_result[field]),
                             after=copy.deepcopy(prior_current[field])) for field in ("runtime", "spec")]
    need(prior_results["only_source_identities_changed"] == prior_identities,
         "both exact original source-identity change records, in their original order")
    for name, primitive in prior_current["primitives"].items():
        need(name in old_functions and primitive["whole_utf8"] == old_functions[name]
             and ident(primitive) == pin(old_functions[name].encode()), "all prior complete primitive records")
        need(name in current_functions and (name == NAME or current_functions[name] == old_functions[name]),
             "only one changed complete primitive " + name)
    expected = copy.deepcopy(prior_current)
    expected["runtime"], expected["spec"] = (copy.deepcopy(historical_result[field]) for field in ("runtime", "spec"))
    need(enc(expected) == enc(historical_result), "complete prior e09-to-historical result relation retained")
    current_spec = copy.deepcopy(old_spec)
    current_spec["parent_runtime"] = pin(runtime_raw)
    current_spec_raw = enc(current_spec)
    reversed_spec = copy.deepcopy(current_spec)
    reversed_spec["parent_runtime"] = old_spec["parent_runtime"]
    need(enc(reversed_spec) == old_spec_raw, "complete current spec inverse")
    proof = dict(
        schema="r54.unified.copy-phase64.current-adjoint-scalar.complete-source-relation.v1",
        prior_model_base=pin(old_runtime_raw), prior_semantic_runtime=pin(old_semantic_raw),
        current_model_base=pin(runtime_raw), current_semantic_runtime=pin(semantic_raw),
        prior_spec=pin(old_spec_raw), current_spec=pin(current_spec_raw), historical_spec=pin(historical_spec_raw),
        original_effective_spec=pin(effective_spec_raw),
        original_model=MODEL, original_vm=VM, primitive=NAME, primitive_relation=route_proof,
        full_scalar_callee_closure=closure, scalar_callee_count=len(closure),
        both_original_main_loop_baseline_and_semantic_bodies_unchanged=True,
        all_other_cutpoint_bodies_unchanged=True, complete_two_loop_inverse_both_orders=True,
        full_current_model_base_reconstructs_every4470_semantic_definition=True,
        complete_current_spec_forward_inverse=True, original_model_and_VM_whole_bytes_unchanged=True,
        original_historical_identity_changes=prior_identities,
        complete_prior_result=pin(prior_result_raw), complete_prior_source_relation=pin(prior_relation_raw),
        complete_source_relation_not_SOURCE_admission=True, full_SOURCE_admission=None,
        full3043_qualification=False, compiler_executed=False, native_executed=False)
    source_relation = dict(
        before=dict(pin(runtime_raw), whole_utf8=runtime_raw.decode()),
        after=dict(pin(semantic_raw), whole_utf8=semantic_raw.decode()),
        original_spec=dict(pin(historical_spec_raw), whole_utf8=historical_spec_raw.decode()),
        prior_spec=dict(pin(old_spec_raw), whole_utf8=old_spec_raw.decode()),
        current_spec=dict(pin(current_spec_raw), whole_utf8=current_spec_raw.decode()),
        original_two_exact_function_inverses=True, both_inverse_orders_equal=True,
        all4470_definitions_equal_current=True, verifier=MODEL)
    return dict(runtime_raw=runtime_raw, semantic_raw=semantic_raw, spec_raw=current_spec_raw,
                model_raw=model_raw, vm_raw=vm_raw, prior_results=prior_results,
                prior_functions=old_functions, current_functions=current_functions,
                proof=proof, source_relation=source_relation, request=request)

def normalize(current_result, context):
    prior = context["prior_results"]["current"]
    need(current_result["runtime"] == pin(context["runtime_raw"])
         and current_result["spec"] == pin(context["spec_raw"]) and current_result["vm"] == VM,
         "actual complete current model result identities")
    need(current_result["total_controls"] == 1115 and current_result["legacy_complete_trace_matches"] == 745
         and len(current_result["mutants"]) == 5 and all(row["detected"] is True for row in current_result["mutants"]),
         "entire original1115 controls745 legacy traces and all five original mutants")
    need(set(current_result["primitives"]) == set(prior["primitives"]), "complete original primitive population")
    for name, primitive in current_result["primitives"].items():
        need(primitive["whole_utf8"] == context["current_functions"][name]
             and ident(primitive) == pin(context["current_functions"][name].encode()),
             "each actual current whole primitive result record")
    need(ident(current_result["primitives"][NAME]) == AFTER and ident(prior["primitives"][NAME]) == BEFORE,
         "the exact independently proved scalar endpoint identities")
    result = copy.deepcopy(current_result)
    result["runtime"], result["spec"] = copy.deepcopy(prior["runtime"]), copy.deepcopy(prior["spec"])
    for field in ("bytes", "sha256", "whole_utf8"):
        result["primitives"][NAME][field] = copy.deepcopy(prior["primitives"][NAME][field])
    need(enc(result) == enc(prior), "every other complete current result field equals prior e09 current")
    proof = copy.deepcopy(context["proof"])
    proof.update(status="PASS_CURRENT_ADJOINT_ORIGINAL_MODEL_COMPLETE_RELATION_ONLY",
                 exact_normalized_fields=["/runtime", "/spec", "/primitives/" + NAME + "/bytes",
                                          "/primitives/" + NAME + "/sha256", "/primitives/" + NAME + "/whole_utf8"],
                 all_other_complete_result_fields_equal=True, original_controls=1115,
                 original_legacy_complete_trace_matches=745, original_mutants=5,
                 current_result=pin(enc(current_result)), normalized_e09_current_result=pin(enc(result)),
                 historical_result=pin(enc(context["prior_results"]["original"])),
                 original_e09_to_historical_comparison_still_required=True)
    return result, proof


def negative_controls(context, current_result):
    rows = []
    def rejected(label, action, fixture):
        try:
            action()
        except (AssertionError, KeyError, TypeError, ValueError) as error:
            rows.append(dict(name=label, rejected=True, fixture=fixture,
                             error=dict(type=type(error).__name__, message=str(error))))
            return
        raise AssertionError("relation negative control was accepted: " + label)
    source = context["current_functions"][NAME]
    for label, dtype, before, after in (
        ("dtype4-cannot-enter-added-complex-arm", 4,
         'cx32_tag:u64 = const() {"value":13}', 'cx32_tag:u64 = const() {"value":4}'),
        ("dtype4-guard-cannot-add-a-read-effect", 4,
         'cx32_selected:bool = compare.eq(cx32_dtype,cx32_tag)',
         'probe:u64 = memory.load(cx32_left)\n  cx32_selected:bool = compare.eq(cx32_dtype,cx32_tag)'),
        ("dtype4-original-left-right-order", 4,
         'call(v8,v9,v10,v10)', 'call(v9,v8,v10,v10)'),
        ("dtype4-original-f64-flags", 4,
         'v10:u64 = const() {"value":1}', 'v10:u64 = const() {"value":0}'),
        ("dtype0-must-take-original-f32-arm", 0,
         'v1:u64 = const() {"value":0}', 'v1:u64 = const() {"value":1}'),
        ("no-hidden-instruction-after-terminal", 0,
         '  ret(v6)\nblock f64', '  ret(v6)\n  hidden:u64 = const() {"value":0}\nblock f64')):
        need(source.count(before) == 1, "one full relation-negative source anchor")
        altered = source.replace(before, after, 1)
        rejected(label, lambda altered=altered, dtype=dtype: scalar_route(altered, dtype),
                 dict(kind="symbolic-full-primitive", dtype=dtype, before=pin(source.encode()),
                      after=pin(altered.encode()), exact_before=before, exact_after=after))
    for label, path, value in (
        ("current-runtime-identity", ("runtime", "sha256"), "0" * 64),
        ("current-spec-identity", ("spec", "sha256"), "0" * 64),
        ("original-vm-identity", ("vm", "sha256"), "0" * 64),
        ("primitive-byte-count", ("primitives", NAME, "bytes"), AFTER["bytes"] + 1),
        ("primitive-digest", ("primitives", NAME, "sha256"), "0" * 64),
        ("primitive-whole-text", ("primitives", NAME, "whole_utf8"), source + "\n"),
        ("primitive-semantics-must-stay-original", ("primitives", NAME, "semantics"), "changed scalar contract"),
        ("original-control-population", ("total_controls",), 1114),
        ("original-full-numeric-row", ("controls", 0, "output", "sha256"), "0" * 64),
        ("original-failure-transaction", ("failures", 0, "return_value"), 1),
        ("original-mutant-result", ("mutants", 0, "detected"), False)):
        altered = copy.deepcopy(current_result)
        node = altered
        for key in path[:-1]:
            node = node[key]
        need(node[path[-1]] != value, "negative result value differs")
        node[path[-1]] = value
        rejected(label, lambda altered=altered: normalize(altered, context),
                 dict(kind="complete-result", changed_path=list(path), before=pin(enc(current_result)),
                      after=pin(enc(altered))))
    need(len(rows) == 17 and all(row["rejected"] for row in rows),
         "all seventeen independent relation boundary controls")
    return dict(schema="r47.current-adjoint-relation.negatives.v1",
                status="PASS_ALL17_RELATION_BOUNDARY_CONTROLS", controls=rows,
                original_model_five_mutants_unchanged=True, complete_original_model_rerun_by_caller=True)

# Current4483 extends the exact original147 relation; every byte above is retained.
import ast as _adjoint4483_ast
import types as _adjoint4483_types

CURRENT4483_ADJOINT_ORIGINAL_REQUEST=json.loads("{\"current_semantic_runtime\":{\"bytes\":15713632,\"path\":\"/heptatorch/current110-source147-inputs-v1/CURRENT_SEMANTIC_VIEW.hepta\",\"sha256\":\"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c\"},\"original_effective_spec\":{\"bytes\":24829,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/MODEL_ADJOINT_EFFECTIVE_SPEC.original.json\",\"sha256\":\"25a8e60a487cd0f425368cf12f7a55adb3aa3435a35a8e022284f5971c80c3d4\"},\"original_model\":{\"bytes\":13314,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/ADJOINT_MODEL.py\",\"sha256\":\"c483c4b79704dc4729764b47062ba6f756df3ac22442130c86da6e492f1dd7ae\"},\"original_vm\":{\"bytes\":15125,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/READ_MODEL.multi.py\",\"sha256\":\"0429a8987d7aee1c3d97bb74dad0a46fc2df0138abfab3dba062fdab04783dcb\"},\"primitive_delta\":{\"bytes\":5134,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.ADJOINT_ADD_WORD_EXACT_DELTA.v1.json\",\"sha256\":\"b3606b96e281268b1d781e66ab2640ee467cdfc502c3f333ed18199f89fef04d\"},\"prior_complete_relation\":{\"compressed\":{\"bytes\":7415199,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v5a/full-semantic-core/ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib\",\"sha256\":\"3161f120c04b00d81c6db3f5b4bc9c94ee51e038ca47a445186892b4c0d6370c\"},\"decoded\":{\"bytes\":32709790,\"sha256\":\"d41ab4bb7209945f243a9b210fb95ab01229c72cd3b30c2455f5610a7d34eaf5\"}},\"prior_complete_result\":{\"compressed\":{\"bytes\":71774,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v5a/full-semantic-core/COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib\",\"sha256\":\"acc94b73137a60f0a1fae1d9aaf31c769b3437122287ef3ad7a9cf7f82981d81\"},\"decoded\":{\"bytes\":905979,\"sha256\":\"2869885f3995bbdf86b6ac7b0fd95e92f19503efa8da58b3c62d0b0cb118197b\"}},\"prior_composed_spec\":{\"bytes\":24829,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v5a/full-semantic-core/ADJOINT_CURRENT_COMPOSED_SPEC.json\",\"sha256\":\"aafa9e42ef96715ef63bf733fbbdbb7b653481fe1eb5158210adc9d267698b25\"}}")
CURRENT4483_ADJOINT_PINS={
 "getter_controller":{"bytes":81671,"sha256":"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0"},
 "reference_physical":{"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"},
 "reference_result":{"bytes":409304,"sha256":"d151b7c51272577eb3e8badc4ad5d48e6c8a7b06e14436d2140b70d962a520dd"}
}
CURRENT4483_ADJOINT_CUTS={
 "dptr","getw","tensor_dtype","dtype_width","taddr","tget","typed_load","typed_store",
 "normalization_cast_allocate_r46_v1","normalization_cast_add_word_r46_v1","terror"
}
def adjoint4483_unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate current4483 Adjoint JSON key")
  result[key]=value
 return result

def adjoint4483_document(raw):
 need(type(raw)is bytes,"complete current4483 Adjoint JSON bytes")
 result=json.loads(raw,object_pairs_hook=adjoint4483_unique,
  parse_constant=lambda word: (_ for _ in ()).throw(AssertionError("nonfinite current4483 Adjoint JSON")))
 need(enc(result)==raw,"entire canonical current4483 Adjoint JSON inverse")
 return result

def prepare_current4483(read,request,bridge):
 need(enc(request)==enc(CURRENT4483_ADJOINT_ORIGINAL_REQUEST),
      "all eight original Adjoint inputs, logical paths and complete pins remain unchanged")
 need(type(bridge)is dict and set(bridge)==set(CURRENT4483_ADJOINT_PINS)|{"current_source_bridge"},
      "all complete current4483 Adjoint bridge input roles")
 for name,want in CURRENT4483_ADJOINT_PINS.items():
  need(type(bridge[name])is bytes and pin(bridge[name])==want,"entire fixed Adjoint bridge role "+name)
 # The original preparation runs unchanged against all original eight roles.
 reference=prepare(read,request)
 need(pin(reference["semantic_raw"])==CURRENT_SEMANTIC and pin(reference["model_raw"])==MODEL
      and pin(reference["vm_raw"])==VM,"actual original prepare returned the fixed original source/model/VM")
 B=_adjoint4483_types.ModuleType("_adjoint4483_fixed_getter_source_relation")
 B.__file__="CURRENT4483_GETTER_BINDING.v1.py"
 exec(compile(bridge["getter_controller"],B.__file__,"exec"),B.__dict__)
 source=bridge["current_source_bridge"]
 source_proof=B.current4483_prepare_source(bridge["reference_physical"],reference["semantic_raw"],source)
 need(source_proof["Core_grant"]is False and source_proof["full_SOURCE_admission"]is None,
      "source proof gives no Core or SOURCE permission")
 semantic=source["semantic"];old_spec=adjoint4483_document(reference["spec_raw"])
 runtime=invert_two(semantic,old_spec)
 current_functions=functions(runtime);current_semantic=functions(semantic)
 reference_functions=reference["current_functions"];reference_semantic=functions(reference["semantic_raw"])
 need(len(current_functions)==len(current_semantic)==4483
      and len(reference_functions)==len(reference_semantic)==4470,
      "complete original4470 and current4483 model-base/semantic populations")
 need(set(reference_functions)==set(reference_semantic)and set(current_functions)==set(current_semantic)
      and set(reference_functions)<set(current_functions)
      and len(set(current_functions)-set(reference_functions))==13,
      "all4470 original definitions preserved and exactly13 added definitions")
 for name,body in current_functions.items():
  expected=old_spec["functions"][name]["before"]["text"]if name in MAIN else current_semantic[name]
  need(body==expected,"every current4483 model-base definition reconstructs its full semantic body "+name)
 for name in MAIN:
  need(reference_functions[name]==current_functions[name]==old_spec["functions"][name]["before"]["text"],
       "both original full baseline loop bodies remain identical "+name)
  need(reference_semantic[name]==current_semantic[name]==old_spec["functions"][name]["after"]["text"],
       "both original full semantic loop bodies remain identical "+name)
 module_tree=_adjoint4483_ast.parse(reference["model_raw"])
 cut_assignments=[node for node in module_tree.body if isinstance(node,_adjoint4483_ast.Assign)
  and len(node.targets)==1 and isinstance(node.targets[0],_adjoint4483_ast.Name)and node.targets[0].id=="CUT"]
 need(len(cut_assignments)==1,"one complete original model CUT declaration")
 cuts=_adjoint4483_ast.literal_eval(cut_assignments[0].value)
 need(type(cuts)is dict and set(cuts)==CURRENT4483_ADJOINT_CUTS
      and all(type(v)is str for v in cuts.values()),"all eleven original synthetic memory/allocation/scalar contracts")
 cutproof={}
 for name,contract in cuts.items():
  need(name in reference_functions and name in current_functions
       and reference_functions[name]==current_functions[name],"every complete original cutpoint body unchanged "+name)
  body=current_functions[name]
  cutproof[name]=dict(**pin(body.encode()),whole_utf8=body,original_contract=contract,
                      semantics="unchanged original model synthetic cutpoint; no new physical qualification")
 pending=list(MAIN);loop_closure={}
 while pending:
  name=pending.pop()
  if name in loop_closure or name in cuts:continue
  need(name in reference_semantic and name in current_semantic
       and reference_semantic[name]==current_semantic[name],"whole transitive actual loop body unchanged "+name)
  body=current_semantic[name];targets=sorted(callees(body))
  need(all(target in cuts or target in current_semantic for target in targets),"every loop call is an explicit original cut or full definition")
  loop_closure[name]=dict(**pin(body.encode()),whole_utf8=body,callees=targets)
  pending.extend(target for target in targets if target not in cuts)
 scalar={}
 for name,row in reference["proof"]["full_scalar_callee_closure"].items():
  body=current_functions[name]
  need(body==reference_functions[name]==row["whole_utf8"]
       and pin(body.encode())==ident(row)and sorted(callees(body))==row["callees"],
       "entire original proved scalar callee closure retained "+name)
  scalar[name]=copy.deepcopy(row)
 need(current_functions[NAME]==reference_functions[NAME]and pin(current_functions[NAME].encode())==AFTER,
      "same entire original147 scalar addition primitive")
 required=set(cuts)|set(loop_closure)|set(scalar)
 differences=[];inventory=[]
 for name in sorted(current_functions):
  before=reference_functions.get(name);after=current_functions[name]
  inventory.append(dict(function=name,before=None if before is None else pin(before.encode()),
    after=pin(after.encode()),entire_body_equal=before==after,
    reached_or_cut_by_original_Adjoint_model=name in required))
  if before!=after:
   need(name not in required,"no changed or added body participates in the complete original model closure")
   differences.append(dict(function=name,before=None if before is None else dict(**pin(before.encode()),whole_utf8=before),
     after=dict(**pin(after.encode()),whole_utf8=after),outside_original_model_closure=True))
 reference_raw=bridge["reference_result"];reference_result=adjoint4483_document(reference_raw)
 normalized_reference,reference_normalization_proof=normalize(reference_result,reference)
 need(enc(normalized_reference)==enc(reference["prior_results"]["current"]),
      "complete original147 reference result still reduces through unchanged original relation")
 spec=copy.deepcopy(old_spec);spec["parent_runtime"]=pin(runtime);spec_raw=enc(spec)
 back=copy.deepcopy(spec);back["parent_runtime"]=old_spec["parent_runtime"]
 need(enc(back)==reference["spec_raw"],"complete current spec changes only its model-base identity")
 proof=dict(schema="heptatorch.current4483.complete-original-adjoint-source-bridge.v1",
   status="PASS_COMPLETE_CURRENT4483_ADJOINT_SOURCE_PREPARATION_ONLY",
   original147_relation_prefix_bytes=29484,original_model=MODEL,original_VM=VM,
   original_request=copy.deepcopy(request),reference147_runtime=pin(reference["runtime_raw"]),
   reference147_semantic=pin(reference["semantic_raw"]),reference147_spec=pin(reference["spec_raw"]),
   reference147_result=pin(reference_raw),current4483_runtime=pin(runtime),
   current4483_semantic=pin(semantic),current4483_spec=pin(spec_raw),
   full_getter_physical_to_semantic_source_binding=source_proof,
   complete11_original_synthetic_cutpoints=cutproof,complete_transitive_loop_closure=loop_closure,
   complete_original_scalar_callee_closure=scalar,complete_current4483_definition_inventory=inventory,
   complete_changes_outside_original_model_closure=differences,
   both_original_loop_inverse_orders_equal=True,all_current4483_model_base_definitions_equal_semantic=True,
   only_current_result_normalizable_fields=["/runtime","/spec"],
   original147_to_e09_to_historical_relation_still_required=True,
   original_reference_normalization=reference_normalization_proof,
   original_controls=1115,original_legacy_complete_traces=745,original_mutants=5,original_relation_rejections=17,
   original_models_executed=False,Core_models_started=False,Core_grant=False,
   full_SOURCE_admission=None,native_executed=False)
 relation=dict(before=dict(pin(runtime),whole_utf8=runtime.decode()),
   after=dict(pin(semantic),whole_utf8=semantic.decode()),
   reference147_spec=dict(pin(reference["spec_raw"]),whole_utf8=reference["spec_raw"].decode()),
   current_spec=dict(pin(spec_raw),whole_utf8=spec_raw.decode()),
   original_two_exact_function_inverses=True,both_inverse_orders_equal=True,
   all4483_definitions_equal_current=True,verifier=MODEL)
 return dict(runtime_raw=runtime,semantic_raw=semantic,spec_raw=spec_raw,
   model_raw=reference["model_raw"],vm_raw=reference["vm_raw"],current_functions=current_functions,
   reference_context=reference,reference_result_raw=reference_raw,reference_result=reference_result,
   proof=proof,source_relation=relation)

def adjoint4483_reduce_actual_result(current,context):
 need(type(current)is dict and type(context)is dict,"actual complete Adjoint result and prepared context")
 need(pin(context["model_raw"])==MODEL and pin(context["vm_raw"])==VM,
      "unchanged entire original model and VM remain bound")
 need(pin(context["runtime_raw"])==context["proof"]["current4483_runtime"]
      and pin(context["semantic_raw"])==context["proof"]["current4483_semantic"]
      and pin(context["spec_raw"])==context["proof"]["current4483_spec"],
      "complete actual source bytes still equal prepared identities")
 need(pin(context["reference_result_raw"])==CURRENT4483_ADJOINT_PINS["reference_result"]
      and enc(context["reference_result"])==context["reference_result_raw"],
      "whole independent original147 actual result remains unchanged")
 need(current["runtime"]==pin(context["runtime_raw"])and current["spec"]==pin(context["spec_raw"])
      and current["vm"]==VM,"actual complete current4483 model inputs")
 need(current["total_controls"]==1115 and current["legacy_complete_trace_matches"]==745
      and len(current["mutants"])==5 and all(row["detected"]is True for row in current["mutants"]),
      "all original1115 controls745 full traces and five semantic mutants")
 need(set(current["primitives"])==CURRENT4483_ADJOINT_CUTS,
      "all eleven original actual primitive records")
 for name,row in current["primitives"].items():
  body=context["current_functions"][name]
  need(row["whole_utf8"]==body and ident(row)==pin(body.encode()),
       "actual complete primitive metadata binds current source "+name)
 result=copy.deepcopy(current)
 result["runtime"]=copy.deepcopy(context["reference_result"]["runtime"])
 result["spec"]=copy.deepcopy(context["reference_result"]["spec"])
 need(enc(result)==context["reference_result_raw"],
      "all complete observations and original cut contracts equal original147 after only two source identities")
 return result

def normalize_current4483(current,context):
 reference=adjoint4483_reduce_actual_result(current,context)
 e09,original_proof=normalize(reference,context["reference_context"])
 proof=copy.deepcopy(context["proof"])
 proof.update(status="PASS_COMPLETE_ACTUAL_CURRENT4483_ADJOINT_TO_ORIGINAL147_TO_E09_ONLY",
    actual_current_result=pin(enc(current)),actual_reduced_reference147_result=pin(enc(reference)),
    actual_normalized_e09_result=pin(enc(e09)),
    actual_original147_relation_proof=original_proof,
    only_new_normalized_fields=["/runtime","/spec"],
    all_other_current4483_to147_observation_fields_equal=True,
    original_e09_to_historical_comparison_still_required=True,
    actual_original1115_745_5_model_result_checked=True)
 return e09,proof

def negative_controls_current4483(context,current):
 reference=adjoint4483_reduce_actual_result(current,context)
 original=negative_controls(context["reference_context"],reference)
 need(len(original["controls"])==17 and all(row["rejected"]is True for row in original["controls"]),
      "all seventeen unchanged original147 relation controls")
 rows=[]
 for field in sorted(current):
  mutant=copy.deepcopy(current);mutant[field]={"independently_changed_complete_field":True}
  need(enc(mutant)!=enc(current),"one changed actual top-level model observation")
  try:adjoint4483_reduce_actual_result(mutant,context)
  except (AssertionError,KeyError,TypeError,ValueError)as error:
   rows.append(dict(field=field,rejected=True,before=pin(enc(current)),after=pin(enc(mutant)),
                    error_type=type(error).__name__,error=str(error)))
  else:raise AssertionError("changed complete current4483 Adjoint field accepted: "+field)
 need(len(rows)==14 and len(rows)==len(current)and all(row["rejected"]is True for row in rows),
      "each of all fourteen complete actual model fields refuses a changed record")
 return dict(schema="heptatorch.current4483.original-adjoint-complete-relation-rejections.v1",
   status="PASS_ORIGINAL17_AND_CURRENT14_COMPLETE_RESULT_REFUSALS",
   original17_controls=original,current14_controls=rows,
   fixture_source_or_VM_changed=False,original_model_population_reduced=False,
   Core_grant=False,full_SOURCE_admission=None)

def verify_current4483(current,context):
 e09,proof=normalize_current4483(current,context)
 rejected=negative_controls_current4483(context,current)
 historical=context["reference_context"]["prior_results"]["original"]
 projected=copy.deepcopy(e09)
 changes=[]
 for field in("runtime","spec"):
  changes.append(dict(path="/"+field,before=copy.deepcopy(historical[field]),after=copy.deepcopy(e09[field])))
  projected[field]=copy.deepcopy(historical[field])
 need(enc(projected)==enc(historical)and
      changes==context["reference_context"]["prior_results"]["only_source_identities_changed"],
      "entire original e09-to-historical comparison and both exact original identity records")
 return dict(status="PASS_CURRENT4483_ORIGINAL_ADJOINT_COMPLETE_MODEL_RELATION_ONLY",
   current4483=copy.deepcopy(current),reference147=adjoint4483_reduce_actual_result(current,context),
   normalized_e09=e09,historical_original=copy.deepcopy(historical),
   original_e09_identity_changes=changes,complete_source_and_result_proof=proof,
   complete_relation_refusals=rejected,full_SOURCE_admission=None,Core_grant=False)
