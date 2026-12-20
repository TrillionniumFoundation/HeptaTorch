#!/usr/bin/env python3
"""Run the fixed getw source binding and refusal controls without native execution."""
import argparse
import ast
import copy
import importlib.util
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_autograd3908_getw_common", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def abs_callee_order_regression(c, contract, inputs, previous):
    """Exercise the current source predicate on one whole original HIA body."""
    checker_name = "tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"
    checker_raw, checker_fact = c.whole(ROOT / checker_name,
        contract["production_files"][checker_name])
    inputs[checker_fact["path"]] = checker_fact
    source = checker_raw.decode("ascii", "strict")
    tree = ast.parse(source, filename=checker_name)
    selected = [node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "c"
        and node.func.attr == "need" and len(node.args) == 2
        and isinstance(node.args[1], ast.BinOp) and isinstance(node.args[1].op, ast.Add)
        and isinstance(node.args[1].left, ast.Constant)
        and node.args[1].left.value == "all direct calls, multiplicities and complete typed signature: "]
    c.need(len(selected) == 1, "one complete actual Abs callee/multiplicity/ABI predicate")
    predicate = selected[0].args[0]
    code = compile(ast.fix_missing_locations(ast.Expression(body=copy.deepcopy(predicate))),
        checker_name + ":callee-order-regression", "eval", dont_inherit=True, optimize=0)
    extension_raw, extension_fact = c.whole(
        ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/abs-extension.json",
        contract["absolute_value_extension"]["source_extension"])
    inputs[extension_fact["path"]] = extension_fact
    rows = c.decode(extension_raw)["complete_current_HIA_source"]["complete_selected_functions"]
    selected_rows = [row for row in rows if row["name"] == "softmin_protocol_previous_command"]
    c.need(len(selected_rows) == 1, "one complete original softmin source row")
    row = selected_rows[0]
    names = re.findall(r'\{"function":"([A-Za-z0-9_]+)"\}', row["body"])
    reverse = list(reversed(names))
    c.need(len(names) == 113 and len(set(names)) == 49 and names != reverse
           and list(dict.fromkeys(names)) != row["callees"]
           and sorted(set(names)) == row["callees"],
           "the actual failure distinguishes occurrence order from canonical unique order")
    wrong_signature = copy.deepcopy(row)
    c.need(wrong_signature["ABI"][1] == ["u64"], "original complete typed result")
    wrong_signature["ABI"][1] = ["u32"]
    cases = [
        ("original_call_order", names, row, True),
        ("same_multiset_reversed_call_order", reverse, row, True),
        ("one_original_call_removed", names[:-1], row, False),
        ("changed_complete_typed_result", names, wrong_signature, False),
    ]
    results = []
    for name, candidate_names, candidate_row, expected in cases:
        scope = dict(__builtins__={"sorted": sorted, "set": set, "list": list,
            "dict": dict, "len": len}, names=candidate_names, row=candidate_row,
            previous=previous, c=c)
        actual = eval(code, scope, scope)
        c.need(type(actual) is bool and actual is expected,
               "actual compiled Abs predicate: " + name)
        results.append(dict(name=name, expected=expected, actual=actual))
    return dict(schema="heptatorch.public.abs-callee-order-regression.v1",
        status="PASS_ACTUAL_PREDICATE_ORDER_ACCEPTANCE_AND_EXACT_REFUSALS",
        source_checker=c.identity(checker_raw), source_extension=c.identity(extension_raw),
        body={key: row[key] for key in ("name", "module", "offset", "bytes", "sha256", "ABI")},
        complete_predicate_source=ast.get_source_segment(source, predicate),
        original_calls=len(names), distinct_original_calls=len(set(names)),
        complete_controls=results, complete_control_count=len(results),
        original_body_and_module_checks_unchanged=True,
        Python_source_predicate_executed=True, HIA_executed=False,
        Tensor_executed=False, Torch_executed=False, full_frontend_qualified=False)


def abs_selected221_order_regression(c, contract, inputs):
    """Compile the actual join predicate against both complete original tables."""
    checker_name = "tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"
    checker_raw, checker_fact = c.whole(ROOT / checker_name,
        contract["production_files"][checker_name])
    inputs[checker_fact["path"]] = checker_fact
    source = checker_raw.decode("ascii", "strict")
    tree = ast.parse(source, filename=checker_name)
    selected = [node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "c"
        and node.func.attr == "need" and len(node.args) == 2
        and isinstance(node.args[1], ast.BinOp) and isinstance(node.args[1].op, ast.Add)
        and isinstance(node.args[1].left, ast.Constant)
        and node.args[1].left.value == "existing selected221 evidence unchanged: "]
    c.need(len(selected) == 1, "one complete actual Abs selected221 join predicate")
    predicate = selected[0].args[0]
    code = compile(ast.fix_missing_locations(ast.Expression(body=copy.deepcopy(predicate))),
        checker_name + ":selected221-order-regression", "eval", dont_inherit=True, optimize=0)
    old_expression = 'all(row[key] == original[row["name"]][key]\n                       for key in ("name", "module", "offset", "body", "bytes", "sha256", "ABI", "callees"))'
    old_code = compile(old_expression, checker_name + ":archived-selected221-predicate",
        "eval", dont_inherit=True, optimize=0)
    extension_name = "tools/public_tensor_autograd_main3908_frontend_v1/abs-extension.json"
    extension_raw, extension_fact = c.whole(ROOT / extension_name,
        contract["production_files"][extension_name])
    inputs[extension_fact["path"]] = extension_fact
    abi_name = "tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json"
    abi_raw, abi_fact = c.whole(ROOT / abi_name, contract["production_files"][abi_name])
    inputs[abi_fact["path"]] = abi_fact
    rows = c.decode(extension_raw)["complete_current_HIA_source"]["complete_selected_functions"]
    original_rows = c.decode(abi_raw)["complete_selected_functions"]
    original = {row["name"]: row for row in original_rows}
    selected_rows = [row for row in rows if row["name"] in original]
    c.need(len(rows) == 92 and len(original_rows) == len(original) == 221
           and len(selected_rows) == 49, "complete fixed92/221 tables and all49 shared definitions")

    def evaluate(program, row, originals, names):
        scope = dict(__builtins__={"all": all, "sorted": sorted, "list": list, "dict": dict},
            row=row, original=originals, names=names)
        actual = eval(program, scope, scope)
        c.need(type(actual) is bool, "compiled complete source predicate returns bool")
        return actual

    results = []
    old_rejections = 0
    for row in selected_rows:
        names = re.findall(r'\{"function":"([A-Za-z0-9_]+)"\}', row["body"])
        prior = evaluate(old_code, row, original, names)
        current = evaluate(code, row, original, names)
        expected_prior = row["callees"] == original[row["name"]]["callees"]
        c.need(prior is expected_prior and current is True,
               "actual complete selected221 predicate accepts: " + row["name"])
        old_rejections += int(not prior)
        results.append(dict(name=row["name"], old_predicate=prior, current_predicate=current,
            complete_body_identity={key: row[key] for key in ("bytes", "sha256")},
            module=row["module"], offset=row["offset"], complete_ABI=row["ABI"],
            original_first_occurrence_callees=original[row["name"]]["callees"],
            abs_canonical_unique_callees=row["callees"], actual_direct_calls=len(names)))
    c.need(old_rejections == 48, "all48 archived order-only refusals are retained as source evidence")
    target = next(row for row in selected_rows if row["name"] == "softmin_protocol_previous_command")
    target_names = re.findall(r'\{"function":"([A-Za-z0-9_]+)"\}', target["body"])
    negatives = []
    for name in ("original_callee_order_reversed", "original_callee_removed",
                 "original_callee_duplicated", "original_callee_replaced",
                 "abs_callee_order_reversed", "original_complete_body_changed",
                 "original_typed_ABI_changed", "original_byte_offset_changed"):
        row = copy.deepcopy(target)
        originals = {row["name"]: copy.deepcopy(original[row["name"]])}
        old_row = originals[row["name"]]
        if name == "original_callee_order_reversed":
            old_row["callees"] = list(reversed(old_row["callees"]))
        elif name == "original_callee_removed":
            old_row["callees"] = old_row["callees"][:-1]
        elif name == "original_callee_duplicated":
            old_row["callees"].append(old_row["callees"][0])
        elif name == "original_callee_replaced":
            old_row["callees"][0] = "not_an_original_callee"
        elif name == "abs_callee_order_reversed":
            row["callees"] = list(reversed(row["callees"]))
        elif name == "original_complete_body_changed":
            old_row["body"] += "\n"
        elif name == "original_typed_ABI_changed":
            c.need(old_row["ABI"][1] == ["u64"], "original fixed typed result for refusal")
            old_row["ABI"][1] = ["u32"]
        elif name == "original_byte_offset_changed":
            old_row["offset"] += 1
        actual = evaluate(code, row, originals, target_names)
        c.need(actual is False, "actual compiled selected221 predicate refuses: " + name)
        negatives.append(dict(name=name, expected=False, actual=actual))
    return dict(schema="heptatorch.public.abs-selected221-order-regression.v1",
        status="PASS_ACTUAL_SELECTED221_PREDICATE_AND_EXACT_REFUSALS_ONLY",
        source_checker=c.identity(checker_raw), source_extension=c.identity(extension_raw),
        complete_original_ABI=c.identity(abi_raw),
        complete_current_predicate_source=ast.get_source_segment(source, predicate),
        complete_archived_predicate_source=old_expression,
        complete_shared_definition_results=results, complete_shared_definitions=len(results),
        archived_order_only_refusals=old_rejections, complete_refusal_controls=negatives,
        complete_refusal_count=len(negatives), Python_source_predicate_executed=True,
        original_run_failure_reclassified=False, actual_HIA_executed=False,
        actual_Tensor_executed=False, actual_Torch_executed=False, full_frontend_qualified=False)


def readback_dispatch_regression(c, contract, inputs, *, exp=False):
    """Compile only the three actual reader predicates; execute no Tensor code."""
    reader_name = "tests/public_tensor_autograd_main3908_frontend_v1/readback.py"
    api_name = "tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/tensors.py"
    fixture_name = "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json"
    saved = {}
    for name in (reader_name, api_name, fixture_name):
        raw, fact = c.whole(ROOT / name, contract["production_files"][name])
        inputs[fact["path"]] = fact
        saved[name] = raw
    source = saved[reader_name].decode("utf-8", "strict")
    tree = ast.parse(source, filename=reader_name)
    sessions = [node for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "load_session"]
    c.need(len(sessions) == 1, "one complete original load_session definition")
    reasons = {
        "binary": "actual source-bound add or mul operands",
        "unary": "the exact native F32 ReLU, neg or abs command",
        "refusal": "only the original backward refusals or the fixed mul shape refusal",
    }
    expressions, programs = {}, {}
    for kind, reason in reasons.items():
        selected = [node for node in ast.walk(sessions[0])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name) and node.func.value.id == "c"
            and node.func.attr == "need" and len(node.args) == 2
            and isinstance(node.args[1], ast.Constant) and node.args[1].value == reason]
        c.need(len(selected) == 1, "one complete actual reader predicate: " + kind)
        expression = selected[0].args[0]
        expressions[kind] = ast.get_source_segment(source, expression)
        programs[kind] = compile(ast.fix_missing_locations(ast.Expression(
            body=copy.deepcopy(expression))), reader_name + ":dispatch-" + kind,
            "eval", dont_inherit=True, optimize=0)
    api_tree = ast.parse(saved[api_name], filename=api_name)
    runtimes = [node for node in api_tree.body
                if isinstance(node, ast.ClassDef) and node.name == "Runtime"]
    c.need(len(runtimes) == 1, "one complete source Runtime class")
    methods = {node.name: node for node in runtimes[0].body
               if isinstance(node, ast.FunctionDef)}
    expected = {"_add": (2, 1), "_sub": (2, 2), "_mul": (2, 3),
                "_div": (2, 4), "_relu": (3, 5), "_neg": (3, 6),
                "_sqrt": (3, 11), "_square": (3, 16), "_abs": (3, 26)}
    if exp:
        expected["_exp"] = (3, 12)
    bound = []
    for name, pair in expected.items():
        c.need(name in methods, "fixed actual Runtime method: " + name)
        calls = [node for node in ast.walk(methods[name])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
            and node.func.attr == "_exchange_locked"]
        c.need(len(calls) == 1 and len(calls[0].args) == 1 and not calls[0].keywords
               and isinstance(calls[0].args[0], ast.List)
               and len(calls[0].args[0].elts) == 1
               and isinstance(calls[0].args[0].elts[0], ast.Tuple),
               "one exact literal native exchange: " + name)
        words = calls[0].args[0].elts[0].elts
        c.need(len(words) == (4 if pair[0] == 2 else 3)
               and all(isinstance(node, ast.Constant) and type(node.value) is int
                       for node in words[:2])
               and tuple(node.value for node in words[:2]) == pair,
               "complete source-bound command pair: " + name)
        bound.append(dict(method=name, native_command=list(pair),
            complete_call_source=ast.get_source_segment(
                saved[api_name].decode("utf-8", "strict"), calls[0])))
    fixture = c.decode(saved[fixture_name])
    operations = [action["op"] for case in fixture["cases"] for action in case["actions"]]
    c.need(len(fixture["cases"]) == (88 if exp else 80)
           and len(operations) == (1127 if exp else 1036),
           "complete unchanged fixture case/action population")
    required = ("add", "sub", "mul", "div", "relu", "neg", "abs", "square", "sqrt",
                "sub_refusal", "mul_refusal", "div_refusal") + (("exp",) if exp else ())
    c.need(all(name in operations for name in required),
           "every admitted operator and fixed binary shape refusal has an original fixture")

    active = (4311744513, 4311744514)
    left, right, dead = active[0], active[1], 4311744515
    rows = []
    def evaluate(kind, name, words, opcode, status, expected_value, program=None):
        scope = dict(__builtins__={}, words=tuple(words), active=active,
                     opcode=opcode, status=status)
        actual = eval(program if program is not None else programs[kind], scope, scope)
        c.need(type(actual) is bool and actual is expected_value,
               "actual compiled reader dispatch predicate: " + name)
        rows.append(dict(name=name, predicate=kind, words=list(words),
            active=list(active), opcode=opcode, status=status,
            expected=expected_value, actual=actual,
            archived_predicate=program is not None))
    binary = lambda code, a=left, b=right, tail=0: (2, code, a, b, tail, 0, 0, 0)
    unary = lambda code, a=left, tail=0: (3, code, a, tail, 0, 0, 0, 0)
    for code in (1, 2, 3, 4):
        evaluate("binary", "binary_code_" + str(code), binary(code), 2, 0, True)
    for code in (5, 6, 11, 16, 26) + ((12,) if exp else ()):
        evaluate("unary", "unary_code_" + str(code), unary(code), 3, 0, True)
    for code in (2, 3, 4):
        evaluate("refusal", "binary_shape_status2_code_" + str(code),
                 binary(code), 2, 2, True)
    for status in (2, 5, 10):
        evaluate("refusal", "backward_status_" + str(status),
                 (57, left, 0, 0, 0, 0, 0, 0), 57, status, True)
    refused = [
        ("binary", "unknown_binary_code", binary(5), 2, 0),
        ("binary", "binary_dead_left", binary(4, a=dead), 2, 0),
        ("binary", "binary_dead_right", binary(4, b=dead), 2, 0),
        ("binary", "binary_reserved_word", binary(4, tail=1), 2, 0),
        ("unary", "unknown_unary_code", unary(7), 3, 0),
        ("unary", "unary_dead_handle", unary(11, a=dead), 3, 0),
        ("unary", "unary_reserved_word", unary(16, tail=1), 3, 0),
        ("refusal", "add_shape_status_is_not_admitted", binary(1), 2, 2),
        ("refusal", "div_wrong_status", binary(4), 2, 5),
        ("refusal", "unary_shape_status_is_not_admitted", unary(11), 3, 2),
        ("refusal", "backward_wrong_status", (57, left, 0, 0, 0, 0, 0, 0), 57, 7),
    ]
    if not exp:
        refused.append(("unary", "unpublished_exp_code", unary(12), 3, 0))
    for kind, name, words, opcode, status in refused:
        evaluate(kind, name, words, opcode, status, False)
    archived = {
        "binary": "words[1] in (1, 2, 3) and words[2] in active and words[3] in active and words[4:] == (0,) * 4",
        "unary": "words[1] in (5, 6, 26) and words[2] in active and words[3:] == (0,) * 5",
        "refusal": "(opcode == 57 and status in (2, 5, 10)) or (opcode == 2 and words[1] in (2, 3) and status == 2)",
    }
    old_cases = [("binary", "archived_div_refused", binary(4), 2, 0),
                 ("unary", "archived_sqrt_refused", unary(11), 3, 0),
                 ("unary", "archived_square_refused", unary(16), 3, 0),
                 ("refusal", "archived_div_shape_refused", binary(4), 2, 2)]
    if exp:
        old_cases.append(("unary", "archived_exp_refused", unary(12), 3, 0))
    for kind, name, words, opcode, status in old_cases:
        program = compile(archived[kind], reader_name + ":archived-" + kind,
                          "eval", dont_inherit=True, optimize=0)
        evaluate(kind, name, words, opcode, status, False, program=program)
    return dict(schema="heptatorch.public.autograd-reader-dispatch-source-controls.v1",
        status="PASS_ACTUAL_THREE_SOURCE_PREDICATES_ONLY",
        complete_reader_identity=c.identity(saved[reader_name]),
        complete_API_identity=c.identity(saved[api_name]),
        complete_fixture_identity=c.identity(saved[fixture_name]),
        complete_actual_predicates=expressions, complete_archived_predicates=archived,
        complete_source_bound_commands=bound,
        fixture_operations={name: operations.count(name) for name in sorted(set(operations))},
        complete_controls=rows, complete_control_count=len(rows),
        Exp_source_candidate=exp, active_and_reserved_word_checks_preserved=True,
        original_numeric_Owner_and_lifecycle_predicates_unchanged=True,
        original_actual_run=50660731861, original_actual_run_failure_preserved=True,
        original_actual_first_failed_wire_frame=None, actual_wire_received=False,
        Python_source_predicates_executed=True, actual_Tensor_executed=False,
        actual_HIA_executed=False, actual_Torch_executed=False, full_frontend_qualified=False)


def run(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "getw controls use isolated unoptimized CPython3.12")
    contract, inputs = c.sources()
    namespace = ROOT / "tools/public_tensor_autograd_main3908_frontend_v1"
    package = namespace / "package"
    native = args.native_producer.resolve(strict=True)
    lineage_name = "tests/public_tensor_autograd_main3908_frontend_v1/source_lineage.py"
    lineage = c.module(ROOT / lineage_name, "public_autograd3908_getw_lineage",
                       contract["production_files"][lineage_name])
    abi = c.decode(c.whole(namespace / "current-ABI.json")[0])
    core = c.decode(c.whole(namespace / "package-derivations.json")[0])
    original_abi = c.decode(core["complete_parent_ABI"].encode("utf-8"))
    spec = c.decode(c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0])
    plan_item = spec["helper_sources"]["source_plan"]
    plan = c.decode(c.whole(package / "heptatorch" / plan_item["path"], plan_item["identity"])[0])
    api = c.whole(package / "heptatorch/tensors.py")[0]
    binding_name = "tools/public_tensor_autograd_main3908_frontend_v1/getw-provider-sources.json"
    binding = c.decode(c.whole(ROOT / binding_name, contract["production_files"][binding_name])[0])
    unit = c.whole(native / binding["current"]["repository_path"], binding["current"]["unit"]["source"])[0]
    neg_guard = c.module(HERE / "neg_source.py", "public_autograd3908_getw_neg_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/neg_source.py"])
    abs_guard = c.module(HERE / "abs_source.py", "public_autograd3908_getw_abs_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"])
    modules = {}
    exp_guard = c.module(HERE / "exp_source.py", "public_autograd3908_getw_exp_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/exp_source.py"])
    exp = exp_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)
    sqrt_guard = c.module(HERE / "sqrt_source.py", "public_autograd3908_getw_sqrt_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sqrt_source.py"])
    sqrt = sqrt_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, exp=exp)
    square_guard = c.module(HERE / "square_source.py", "public_autograd3908_getw_square_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/square_source.py"])
    square = square_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, sqrt=sqrt, exp=exp)
    div_guard = c.module(HERE / "div_source.py", "public_autograd3908_getw_div_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/div_source.py"])
    division = div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, square=square, sqrt=sqrt, exp=exp)
    sub_guard = c.module(HERE / "sub_source.py", "public_autograd3908_getw_sub_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"])
    subtraction = sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, division=division, square=square, sqrt=sqrt, exp=exp)
    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard,
        subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs,
        absolute=absolute, subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    exp_controls = c.module(HERE / "exp_source_controls.py", "public_autograd3908_exp_source_controls",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/exp_source_controls.py"])
    exp_regression = exp_controls.run_controls(c, ROOT, native, package, contract, spec, inputs, exp_guard)
    abs_order_regression = abs_callee_order_regression(c, contract, inputs, neg_guard)
    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)
    reader_dispatch_regression = readback_dispatch_regression(c, contract, inputs, exp=True)
    before_input = c.identity(c.canonical(inputs))
    controls = []

    def reject(name, operation, required_reason):
        try:
            operation()
        except ValueError as error:
            c.need(required_reason in str(error), "precise refusal branch: " + name)
            controls.append(dict(name=name, status="PASS_EXPECTED_SOURCE_REFUSAL",
                exception=type(error).__name__, message=str(error),
                complete_traceback=traceback.format_exc(), native_executed=False))
        else:
            raise AssertionError("source control was unexpectedly accepted: " + name)

    old_rows = {row["name"]: row for row in original_abi["complete_selected_functions"]}
    new_rows = {row["name"]: row for row in abi["complete_selected_functions"]}
    c.need(len(old_rows) == 204 and len(new_rows) == 221
           and "getw" not in old_rows and "getw" not in new_rows,
           "the actual two selected tables omit the exported provider")
    try:
        unused = new_rows["getw"]["body"] == old_rows["getw"]["body"]
    except KeyError as error:
        c.need(error.args == ("getw",), "the exact archived missing provider key")
        controls.append(dict(name="original_selected_lookup_reproduces_KeyError",
            status="PASS_EXPECTED_OLD_SOURCE_DEFECT", exception=type(error).__name__,
            message=str(error), complete_traceback=traceback.format_exc(),
            original_run_failure_reclassified=False))
    else:
        raise AssertionError("the original selected lookup unexpectedly succeeded")

    proof = lineage.bind(c, ROOT, package, contract, abi, api, spec, native, plan, inputs,
        negation=negation, absolute=absolute, subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    c.need(proof["admission"]["exact_forwarded_calls"] == 326
           and proof["admission"]["getw_source_binding"]["original_provider"]["body"]
               == proof["admission"]["getw_source_binding"]["current_provider"]["body"],
           "actual complete patched source lineage with all326 sites")
    controls.append(dict(name="complete_actual_fixed_lineage_accepts",
        status="PASS_COMPLETE_SOURCE_BINDING_ONLY", admission=proof["admission"],
        native_executed=False, Tensor_executed=False))

    def verify(record=binding, current_plan=plan, raw=unit,
               old_abi=original_abi, new_abi=abi, plan_identity=plan_item["identity"]):
        return lineage.verify_getw_providers(c, record, current_plan, plan_identity, raw, old_abi, new_abi)

    row = binding["current"]["unit"]
    off = binding["current"]["offset"]
    identity = binding["body"]
    reject("wrong_original_byte_offset",
        lambda: lineage.getw_definition(c, unit, row, off + 1, identity, "control"),
        "unique complete provider definition")
    changed = unit[:off] + unit[off:].replace(b'{"value":8}', b'{"value":7}', 1)
    changed_row = copy.deepcopy(row)
    changed_row["source"] = c.identity(changed)
    reject("changed_body_even_after_recomputing_module_identity",
        lambda: lineage.getw_definition(c, changed, changed_row, off, identity, "control"),
        "complete getw typed header")
    changed_header = unit[:off] + unit[off:].replace(b" -> (u64) effects", b" -> (u32) effects", 1)
    changed_row_header = copy.deepcopy(row)
    changed_row_header["source"] = c.identity(changed_header)
    reject("changed_typed_result_header",
        lambda: lineage.getw_definition(c, changed_header, changed_row_header, off, identity, "control"),
        "complete getw typed header")
    reject("CRLF_conversion_is_not_the_original_complete_unit",
        lambda: verify(raw=unit.replace(b"\n", b"\r\n")), "whole getw provider unit identity")
    duplicate = copy.deepcopy(plan)
    duplicate["unit_roster"][0]["exports"].append("getw")
    reject("private_RNG_row_cannot_become_a_second_exported_provider",
        lambda: verify(current_plan=duplicate), "unique global exported provider")
    wrong_storage = copy.deepcopy(plan)
    wrong_storage["unit_storage_receipts"][5]["blob_sha"] = "0" * 40
    reject("changed_original_storage_identity",
        lambda: verify(current_plan=wrong_storage), "complete original unit storage receipt")
    wrong_plan_id = dict(plan_item["identity"], sha256="0" * 64)
    reject("changed_complete_current_plan_pin",
        lambda: verify(plan_identity=wrong_plan_id), "both original whole plans")
    wrong_source = copy.deepcopy(original_abi)
    wrong_source["source"]["sha256"] = "0" * 64
    reject("changed_original_source_identity",
        lambda: verify(old_abi=wrong_source), "both original whole plans")

    shortened = copy.deepcopy(abi)
    inverse = shortened["current3908_rebinding"]["complete_forwarder_target_inverse"]
    target = next(item for item in inverse if len(item["replacements"]) > 1)
    selected = next(item for item in shortened["complete_selected_functions"] if item["name"] == target["name"])
    pattern = r'\{"function":"(main3884calls_getw_[0-9]+)"\}'
    first = next(re.finditer(pattern, selected["body"]))
    selected["body"] = (selected["body"][:first.start(1)] + "getw"
                        + selected["body"][first.end(1):])
    selected.update(c.identity(selected["body"].encode("ascii")))
    target["current_identity"] = c.identity(selected["body"].encode("ascii"))
    target["replacements"] = [dict(offset=match.start() + 1, forwarder=match.group(1))
                              for match in re.finditer(pattern, selected["body"])]
    c.need(sum(len(item["replacements"]) for item in inverse) == 325,
           "single-site source-control input has exactly325 substitutions")
    reject("missing_one_of_the_original326_sites",
        lambda: lineage.bind(c, ROOT, package, contract, shortened, api, spec, native, plan, inputs,
            negation=negation, absolute=absolute, subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp),
        "all326 exact substitutions reach unchanged getw")

    c.recheck(inputs)
    result = dict(schema="heptatorch.public.autograd.main3908-getw-source-controls.v1",
        status="PASS_GETW_SOURCE_BINDING_AND_EXACT_REFUSAL_CONTROLS_ONLY",
        complete_controls=controls, complete_control_count=len(controls),
        abs_callee_order_regression=abs_order_regression,
        abs_selected221_order_regression=abs_selected_regression,
        readback_dispatch_regression=reader_dispatch_regression,
        complete_exp_source_regression=exp_regression,
        original_selected_interfaces=len(old_rows), current_selected_interfaces=len(new_rows),
        expected_forwarded_calls=326, complete_inputs=inputs,
        initial_input_census_identity=before_input,
        actual_Python_source_controls_executed=True, actual_HIA_executed=False,
        actual_Tensor_executed=False, actual_Torch_executed=False,
        original_run_failure_reclassified=False, full_frontend_qualified=False)
    c.dump(args.output, result)
    print(result["status"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-producer", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        return run(args)
    except BaseException:
        helper().dump(args.output, dict(status="FAIL_GETW_SOURCE_CONTROLS",
            complete_traceback=traceback.format_exc(), actual_HIA_executed=False,
            actual_Tensor_executed=False, original_run_failure_reclassified=False))
        raise


if __name__ == "__main__":
    main()
