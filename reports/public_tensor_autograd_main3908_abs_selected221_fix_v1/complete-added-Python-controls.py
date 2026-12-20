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


