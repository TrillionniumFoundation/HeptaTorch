def composition_binding(inputs, admission, contract, plan, prepared):
    directory = admission / "wide-source/prepared/source"
    component_path = contract["core_composition_lock_path"]
    component = decode(inputs.read(common.relative(common.ROOT, component_path),
                                   contract["repository_inputs"][component_path]))
    facts_path = contract["facts_path"]
    facts_raw = inputs.read(common.relative(common.ROOT, facts_path),
                            contract["repository_inputs"][facts_path])
    facts = decode(facts_raw)
    facts_canonical = (common.json.dumps(facts, indent=2, sort_keys=True,
                                        ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
    need(identity(facts_raw) == contract["current_facts_raw"]
         and identity(facts_canonical) == contract["current_facts_canonical"],
         "complete raw and canonical facts are independently pinned without conflation")
    raw, report, parts = complete_report(inputs, directory, "source-admission.json", prepared["source_report"])
    composition_raw = inputs.read(directory / "composition.json")
    composition = decode(composition_raw)
    need(component["schema"] == "heptatorch.current3884-step64.component.v1"
         and component["parent_functions"] == 3870 and component["functions"] == 3884
         and component["new_protocol"] == "HTOPT067"
         and component["protocol_magic_decimal"] == "3978420459511174216"
         and component["legacy_protocols_unchanged"] == ["HTOPT064", "HTOPT065", "HTOPT066"]
         and set(component["complete_replacements"]) == set(component["complete_old_dispatchers"])
             == {"entry", "frame_valid"}
         and [row["name"] for row in component["complete_dispatch_edits"]] == ["entry", "frame_valid"]
         and len(component["append_order"]) == len(set(component["append_order"])) == 14
         and set(component["append_order"]) == set(component["complete_additions"])
         and [row["name"] for row in component["complete_derivations"]] == component["append_order"],
         "fixed two-dispatcher and fourteen-function HTOPT067 component")
    need(report["schema"] == "heptatorch.main3884-step64.actual-Python-source-admission.v1"
         and report["status"] == "PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY"
         and report["parent"] == component["parent"] == contract["composition_parent"]
         and report["source"] == common.SOURCE and report["functions"] == component["functions"] == 3884
         and report["parent_functions"] == component["parent_functions"] == 3870
         and report["unchanged_parent_functions"] == 3868
         and report["changed_parent_functions"] == ["entry", "frame_valid"]
         and report["added_functions"] == component["append_order"]
         and report["complete_current_facts_recomputed"] is True
         and report["parent_facts_raw"] ==
             contract["repository_inputs"][contract["source_namespace"] + "/parent-facts.json"]
         and report["current_facts_raw"] == identity(facts_raw)
         and report["current_facts_canonical"] == identity(facts_canonical),
         "entire actual step-word composition and separate raw/canonical facts")
    need(report["complete_parent_inverse"] is True and report["all_original_ABIs_preserved"] is True
         and report["original_Python_checkers_executed"] is True
         and report["complete_source_inputs_unchanged"] is True
         and report["all_original_case_objects_unchanged"] is True
         and report["original_Adam16_gate_unchanged"] is True
         and report["original_protocols_64_65_66_unchanged"] is True
         and report["new_protocol"] == "HTOPT067"
         and report["step_domain"] == component["step_domain"] == contract["step_domain"]
         and component["original_48_8_cases_changed"] is False
         and component["original_Adam16_gates_changed"] is False
         and report["previous_four_platform_math_differences_preserved"] ==
             component["prior_four_platform_math_differences_identity"]
         and report["original_native_limits"] == component["original_native_limits"] == contract["source_partition_limits"]
         and report["original_packing_limits"] == component["original_packing_limits"] == contract["source_packing_limits"]
         and report["complete_support"] == dict(owners=contract["Owner_source"],
                rng03=contract["RNG_source"], Owner_imports=21)
         and component["Owner_source"] == contract["Owner_source"]
         and component["RNG_source"] == contract["RNG_source"]
         and report["previous_numerical_qualification_transferred"] is False
         and report["native_image"] is None and report["qualification"] == "HOLD"
         and all(report[key] is False for key in
                 ("compiler_executed", "linker_executed", "HIA_executed", "native_executed", "Torch_executed")),
         "original support, Adam16, wide48/8, three old protocols and four math differences preserved")
    expected_inputs = {path[len(contract["source_namespace"]) + 1:]: pin
                       for path, pin in contract["repository_inputs"].items()
                       if path.startswith(contract["source_namespace"] + "/")}
    need(report["source_inputs"] == prepared["complete_package_inputs"] == expected_inputs,
         "every complete source package input and original preparation inventory")
    need(composition["source"] == common.SOURCE
         and composition["stages"] == report["complete_stage_inverses"]
         and len(composition["stages"]) == 1
         and composition["complete_body_derivations"] == report["complete_original_donor_derivations"]
         and len(composition["complete_body_derivations"]) == 16,
         "one whole stage and all sixteen complete body derivation receipts")
    observed = composition["stages"][0]
    suffix = "".join(component["complete_additions"][name]
                     for name in component["append_order"]).encode("ascii")
    coordinates = observed["coordinates"]
    need(observed["name"] == "scalar67-step-word"
         and observed["before"] == contract["composition_parent"]
         and observed["after"] == common.SOURCE
         and observed["suffix"] == component["append_identity"] == identity(suffix)
         and observed["global_inverse"] is True and observed["coordinate_inverse"] is True
         and len(coordinates) == 2
         and [row["name"] for row in coordinates] == ["entry", "frame_valid"],
         "full source stage, exact suffix and both dispatcher inverses")
    before_end, delta = 0, 0
    for row in coordinates:
        before = component["complete_old_dispatchers"][row["name"]].encode("ascii")
        after = component["complete_replacements"][row["name"]].encode("ascii")
        need(type(row["before_offset"]) is int and row["before_offset"] >= before_end
             and row["before_bytes"] == len(before) and row["after_bytes"] == len(after)
             and row["after_offset"] == row["before_offset"] + delta,
             "each complete disjoint dispatcher coordinate and byte extent")
        before_end = row["before_offset"] + len(before)
        delta += len(after) - len(before)
    need(common.SOURCE["bytes"] == contract["composition_parent"]["bytes"] + delta + len(suffix),
         "complete step-word source byte conservation")
    expected_derivations = []
    for row in component["complete_derivations"] + component["complete_dispatch_edits"]:
        name = row["name"]
        body = (component["complete_additions"].get(name) or component["complete_replacements"][name]).encode("ascii")
        need(body == row["complete_after"].encode("ascii"), "complete frozen body derivation target")
        if "edits" in row:
            events = [dict(ordinal=ordinal, before=edit["before_source"], after=edit["after_source"],
                           occurrences=edit["count"], global_inverse=True, coordinate_inverse=True)
                      for ordinal, edit in enumerate(row["edits"])]
            need(all(edit["ordinal"] == ordinal and edit["global_inverse"] is True
                     and edit["coordinate_inverse"] is True
                     for ordinal, edit in enumerate(row["edits"]))
                 and row["global_inverse"] is True and row["coordinate_inverse"] is True,
                 "all complete original donor edit positions and both inverses")
            value = dict(name=name, whole_body=identity(body), edits=events)
            if "basis" in row:
                value["basis"] = row["basis"]
        else:
            need(row["literal_bytes"] == len(body) and row["whole_literal_equal"] is True,
                 "entire original literal donor body")
            value = dict(name=name, literal_source=row["literal_source"],
                         literal_offset=row["literal_offset"], literal_bytes=row["literal_bytes"],
                         whole_body=identity(body))
        expected_derivations.append(value)
    need(composition["complete_body_derivations"] == expected_derivations,
         "all fourteen donor functions and two dispatcher receipts match their full frozen ledgers")
    need(facts["source"] == common.SOURCE and facts["aggregate"] ==
             dict(functions=3884, blocks=42368, instructions=178708)
         and len(facts["core"]) == 3884 and len(facts["support"]) == 2,
         "fixed complete current3884 cost and ABI facts")
