def verify_hia(root, A, R, B, before, after, D, capsule, effect, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                        (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"], "complete actual Pool SOURCE census")
    require(old_external == 24242 and new_external == 24239
            and old_summary["blocks"] - new_summary["blocks"] == 11
            and old_summary["instructions"] - new_summary["instructions"] == 10,
            "current-source counts retain the exact original local projection deltas")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and list(old["definitions"]) == list(new["definitions"])
            and old_owners[TARGET] == "scan3920v1_19",
            "all4396 original function signatures, order and owners preserved")
    item, E, V, raws, G, J = capsule
    row = V["changed"][TARGET]
    require(row["owner"] == old_owners[TARGET]
            and row["typed_ABI"] == repr(old["signatures"][TARGET])
            and old["definitions"][TARGET] == raws[row["before"]["path"]]
            and new["definitions"][TARGET] == raws[row["after"]["path"]],
            "complete original Pool scope, typed ABI and whole endpoints")
    for name, raw in old["definitions"].items():
        require(raw.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0],
                "all original complete function headers")
        if name != TARGET:
            require(raw == new["definitions"][name], "all4395 other complete runtime functions")
    generated, proof = G.apply(old["definitions"][TARGET],
                               dict(name=TARGET, gate="b14", tensor_parameters=["v2"]))
    scope = R.decode(raws[V["scope"]["path"]])
    require(generated == new["definitions"][TARGET]
            and J.enc(proof) == J.enc(effect) == raws[V["effect"]["path"]],
            "original Pool projection independently recomputed with full effect bytes")
    require(J.enc(proof["F32_gate"])
            == J.enc(scope["unchanged_literal_zero_valid_f32_and_rank4_test"]),
            "complete original arbitrary prefix contract")
    require(proof["before_blocks"] == 45 and proof["after_blocks"] == 34
            and proof["after_nonterminator_instructions"] - proof["before_nonterminator_instructions"] == -10
            and proof["pure_removed_blocks"] == ["b16", "b18", "b22", "b34"]
            and proof["duplicate_terminal_aliases"] == {
                "b19": "b13", "b23": "b11", "b25": "b1", "b27": "b13",
                "b29": "b1", "b37": "b1", "b43": "b1"}
            and proof["complete_function_inverse"]
            and proof["all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged"]
            and proof["dynamic_memory_FP_error_and_checked_operation_order_preserved"],
            "all original transparent-CFG effect predicates retained")
    head, entry, old_blocks = G.parse(old["definitions"][TARGET], TARGET)
    new_head, new_entry, new_blocks = G.parse(generated, TARGET)
    require(head == new_head and entry == new_entry == "b0",
            "complete entry and ABI unchanged")
    G.typed(old_blocks)
    G.typed(new_blocks)
    prefix = G.pool_rank4_prefix_proof(old["definitions"][TARGET], old_blocks, entry, "b14")
    require(J.enc(prefix) == J.enc(proof["F32_gate"]),
            "actual original rank-four prefix proof called on the current complete body")
    protected_dominators = G.dominators(old_blocks, entry)
    protected = sorted(n for n in old_blocks if "b14" not in protected_dominators[n])
    require(protected == scope["all_non_rank4_success_blocks_whole_unchanged"]
            and set(protected) == {"b" + str(i) for i in range(14)},
            "all original b0 through b13 protected blocks")
    for name in protected:
        require(old_blocks[name] == new_blocks[name],
                "whole original non-rank-four-success block retained")
    require(set(scope["full_guards"]) == {"tensor_dtype", "valid", "valid_f32"},
            "exact three original guard functions")
    for name, expected in scope["full_guards"].items():
        require(J.get(root / item["prefix"], expected)
                == old["definitions"][name] == new["definitions"][name],
                "complete original guard body retained")
    callers = sorted(name for name, body in old["definitions"].items()
                     if TARGET.encode() in B.CALL.findall(body))
    require(callers == scope["actual_all_callers"] == ["softmin_protocol_previous_command"],
            "all current aggregate callers equal the complete original caller roster")
    caller = callers[0]
    require(J.get(root / item["prefix"], scope["complete_actual_caller"])
            == old["definitions"][caller] == new["definitions"][caller]
            and scope["actual_owner"] == new_owners[TARGET],
            "whole original caller and owner retained")
    all_unit_callers = []
    for unit, _, parsed in new_units:
        for name, body in parsed["definitions"].items():
            count = B.CALL.findall(body).count(TARGET.encode())
            if count:
                require(name == caller and body == new["definitions"][caller],
                        "all64 units contain only the original complete Pool caller")
                all_unit_callers.append({"owner": unit["name"], "function": name,
                                         "count": count, "whole": identity(body),
                                         "ABI": repr(parsed["signatures"][name])})
    require(len(all_unit_callers) == 1
            and all_unit_callers[0]["count"] == B.CALL.findall(old["definitions"][caller]).count(TARGET.encode()),
            "complete all64 caller count and whole ABI binding")
    require(set(B.CALL.findall(generated)) == set(B.CALL.findall(old["definitions"][TARGET]))
            and len(B.CALL.findall(old["definitions"][TARGET])) == 67
            and len(B.CALL.findall(generated)) == 64,
            "all call targets preserved; exact original three duplicated call sites folded")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine current86 whole repairs preserved")
    for row in D["retained_remaining9_functions"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine whole remaining-CFG repairs preserved")
    require(R.same(identity(new["definitions"][D["retained_Conv_parameter_function"]["name"]]),
                   D["retained_Conv_parameter_function"]["identity"])
            and old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[D["whole_fourteen_Silu_unit"]["source_path"]]
            == after[D["whole_fourteen_Silu_unit"]["source_path"]],
            "complete Conv parameter, AdamW and fourteen-forward repairs retained")
    old_maps = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_maps = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_maps) == list(new_maps) and len(old_maps) == 64,
            "all64 original module names and order")
    changed_units = []
    for name, (_, raw, parsed) in old_maps.items():
        _, following, follow = new_maps[name]
        require(parsed["imports"] == follow["imports"]
                and parsed["exports"] == follow["exports"]
                and parsed["signatures"] == follow["signatures"],
                "all64 complete imports, exports and typed ABI retained")
        if raw != following:
            changed_units.append(name)
    require(changed_units == ["scan3920v1_19"]
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "one changed unit,63 complete original units and all module edges preserved")
    typed = {"before": verify_typed(R, G, old, [TARGET]),
             "after": verify_typed(R, G, new, [TARGET])}
    J.verify_history(root / item["prefix"], V)
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4395_other_functions_whole_unchanged": True,
            "all63_other_units_whole_unchanged": True,
            "all_original_current86_AdamW_fourteen_Conv_CFG9_parameter_repairs_preserved": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "actual_original_projection": "TRANSFORM.apply",
            "complete_original_effect": identity(J.enc(proof)),
            "complete_original_rank4_prefix": R.decode(J.enc(prefix)),
            "complete_original_scope": scope, "actual_all64_callers": all_unit_callers,
            "typed_complete_states": typed,
            "original_verify_history_called": True,
            "original8_history_records_1failure_and_2rejected_options_preserved": True,
            "original14_limits": B.LIMITS, "source_bytes_removed": 1427,
            "native_image_size_not_measured": True}
