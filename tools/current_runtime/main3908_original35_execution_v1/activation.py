"""Verify original activation, exact source-consumer and partial alignment, and fresh402 results."""

GENERATOR = "tools/current_runtime/main3908_generator131_v1/contract.json"
COORDINATOR = "tests/main3908_original35_candidate_v1/coordinator-contract.json"
CHECKER = "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py"
F64 = "tests/main3908_original35_candidate_v1/f64_view.py"


def final_composition_consumer_alignment(C, repository, spec, inputs, base_result):
    """Bind one complete four-source consumer successor; original receipts stay immutable."""
    import copy
    gen = "tools/current_runtime/main3908_generator131_v1/"
    qual = "tools/current_runtime/main3908_original35_qualification_v1/"
    paths = [gen + name for name in ("common.py", "preparation.py", "preparation_readback.py",
             "bridge.py", "source.py", "run.py", "check_source.py")]
    paths += [qual + "generator-run.py", qual + "generator-run-edits.json",
              "tests/main3908_original35_candidate_v1/coordinator_generator.py", GENERATOR]
    location = spec["source_receipt_shape_repair"]
    C.need(type(location) is dict and set(location) == {"path", "blob_sha", "bytes", "sha256"}
           and location["path"] ==
             "tools/current_runtime/main3908_original35_execution_v1/basis/final-composition-consumer-repair.json"
           and spec["support_files"]["basis/final-composition-consumer-repair.json"] ==
             {key:location[key] for key in ("blob_sha", "bytes", "sha256")},
           "complete explicitly pinned final-composition consumer derivation")
    raw = inputs.bind(C.relative(repository, location["path"]), location)
    proof = C.decode(raw)
    C.need(proof["schema"] == "heptatorch.main3908.original35.final-composition-consumer-repair.v1"
           and proof["status"] == "SOURCE_FIX_REQUIRES_FRESH_CPYTHON_AND_ACTUAL_ORIGINAL35"
           and proof["source_base_commit"] == "7da930798817a655f956df803cf78e1d8d2bcb34"
           and proof["parent_three_file_activation"] ==
             {key:spec["actual_source_activation"][key] for key in ("blob_sha", "bytes", "sha256")}
           and proof["parent_partial_alignment"] ==
             {key:spec["source_compatibility_layer"][key] for key in ("blob_sha", "bytes", "sha256")}
           and proof["changed_active402_paths"] == paths
           and [row["path"] for row in proof["complete_derivations"]] == paths + [COORDINATOR],
           "only eleven exact current402 inputs and their complete coordinator may change")
    C.need(all(proof[key] is False for key in
             ("original_numeric_predicates_changed", "original_source_receipts_modified",
              "old402_source_receipt_reused_as_fresh", "CPython_executed", "native_executed",
              "Torch_executed", "numeric_qualification_granted", "refs_written"))
           and proof["changed_HIA_source_files"] == 0
           and proof["original_failure_status_preserved"] is True
           and proof["fresh_active402_CPython_required"] is True
           and proof["all_original_private_run_four_edits_retained"] is True,
           "this source correction transfers no actual or numerical qualification")
    partial_location = spec["source_compatibility_layer"]
    partial = C.decode(inputs.bind(C.relative(repository, partial_location["path"]), partial_location))
    partial_row = next(row for row in partial["complete_derivations"] if row["path"] == COORDINATOR)
    parent = C.decode(partial_row["complete_after"].encode("ascii", "strict"))
    C.need(proof["parent_active_coordinator"] == partial_row["after"] ==
             {"blob_sha":"0384278afe4b802c623ecf222b0f42448326f823","bytes":121389,
              "sha256":"dd9b8b37a11e4fdcd6b7d38e586856d404f6849f77e66000a3d93f4091881c76"},
           "the complete published partial-alignment coordinator is the only repair parent")
    rows = {}
    counts = {name:1 for name in paths}
    counts.update({qual + "generator-run-edits.json":6,
                   "tests/main3908_original35_candidate_v1/coordinator_generator.py":4,
                   GENERATOR:7, COORDINATOR:19})
    for row in proof["complete_derivations"]:
        name = row["path"]
        before, after = (row[key].encode("ascii", "strict")
                         for key in ("complete_before", "complete_after"))
        expected = partial_row["after"] if name == COORDINATOR else parent["package_files"][name]
        C.need(row["before"] == expected
               and len(row["complete_edits"]) == counts[name]
               and C.identity(before) == {key:row["before"][key] for key in ("bytes", "sha256")}
               and C.git_blob(before) == row["before"]["blob_sha"]
               and C.identity(after) == {key:row["after"][key] for key in ("bytes", "sha256")}
               and C.git_blob(after) == row["after"]["blob_sha"],
               "every entire source beforeimage, afterimage and exact edit count")
        current = before
        for edit in row["complete_edits"]:
            old, new = (edit[key].encode("ascii", "strict") for key in ("before", "after"))
            offset = edit["byte_offset"]
            C.need(old and old != new and type(offset) is int and offset >= 0
                   and offset == edit["character_offset"] and current.count(old) == 1
                   and current[offset:offset + len(old)] == old
                   and C.identity(current) == edit["complete_input"],
                   "one complete exact source change, without an unlisted edit")
            current = current[:offset] + new + current[offset + len(old):]
            C.need(C.identity(current) == edit["complete_output"], "complete forward source identity")
        C.need(current == after, "complete forward consumer source reproduction")
        for edit in reversed(row["complete_edits"]):
            old, new = (edit[key].encode("ascii", "strict") for key in ("before", "after"))
            offset = edit["byte_offset"]
            C.need(C.identity(current) == edit["complete_output"]
                   and current[offset:offset + len(new)] == new, "whole inverse source location")
            current = current[:offset] + old + current[offset + len(new):]
            C.need(C.identity(current) == edit["complete_input"], "whole inverse source identity")
        C.need(current == before and row["whole_forward"] is True
               and row["whole_reverse"] is True and row["whole_second_forward"] is True
               and inputs.bind(C.relative(repository, name), row["after"]) == after,
               "complete original recovery and actual workspace afterimage")
        rows[name] = row
    C.need(rows[COORDINATOR]["complete_before"] == partial_row["complete_after"]
           and proof["complete_after_identities"] == {name:row["after"] for name,row in rows.items()},
           "all complete source locations and final coordinator agree")
    old_generator, generator = (C.decode(rows[GENERATOR][key].encode("ascii"))
                                 for key in ("complete_before", "complete_after"))
    expected_generator = copy.deepcopy(old_generator)
    for name in ("common.py", "preparation.py", "preparation_readback.py", "bridge.py",
                 "source.py", "run.py", "check_source.py"):
        expected_generator["package_inputs"][name] = rows[gen + name]["after"]
    C.need(generator == expected_generator
           and rows[GENERATOR]["before"] == base_result["complete_active_identities"][GENERATOR],
           "only seven complete Generator package pins change; actual receipts and all limits remain")
    original_row = next(row for row in base_result["complete_derivations"] if row["path"] == COORDINATOR)
    original = C.decode(original_row["complete_before"].encode("ascii"))
    current = C.decode(rows[COORDINATOR]["complete_after"].encode("ascii"))
    expected = copy.deepcopy(parent)
    for name in paths:
        expected["package_files"][name] = rows[name]["after"]
    changed = [name for name in expected["package_files"]
               if expected["package_files"][name] != original["package_files"][name]]
    previously_changed = [name for name in parent["package_files"]
                          if parent["package_files"][name] != original["package_files"][name]]
    inherited = set(parent["file_roles"]["inherited_candidate87"]
                    + parent["file_roles"]["published_generator19"])
    newly_changed = [name for name in paths if name in inherited and name not in previously_changed]
    C.need(len(paths) == 11 and len(changed) == 15 and len(previously_changed) == 5
           and len(newly_changed) == 7, "exact current391 and original387 unchanged input populations")
    failure = {"run":50603748454,"job":156144303036,
               "head":"7da930798817a655f956df803cf78e1d8d2bcb34","status":"FAIL",
               "complete_log":{"blob_sha":"ab82647c21162612c374a391728c799ec103416a","bytes":293892,
                 "sha256":"91500d1c985cda997f118b87b5ba5b131dcac893f01b1a4fc740ecf11884e95a"}}
    C.need(proof["original_failure"] == failure
           and proof["original_composition"] ==
             {"path":"reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/composition.json",
              "blob_sha":"fcc894a7c091029aa52845c04a3432cd49d2c249","bytes":86444,
              "sha256":"28c84b797f9e0df5da06a4147c44754694fcb8635aca7751a6a1e6f310177ed4"}
           and proof["original_final_producer"] ==
             {"path":"tools/current_runtime/main3908_generator_probe64_v1/preflight.py",
              "blob_sha":"5d3e64c2f788a0fb085f72a22f3c33d8f01fae8b","bytes":31411,
              "sha256":"0c31c711a1380acbe9a00f483411694364ed44a942428ff4adc8373a97785568"},
           "the actual failure and unchanged final producer remain explicit fixed evidence")
    metadata = {
        "schema":"heptatorch.main3908.original35.final-composition-consumer-alignment.v1",
        "original_failure":failure,"parent_active_coordinator":rows[COORDINATOR]["before"],
        "original_final_composition":proof["original_composition"],
        "original_final_producer":proof["original_final_producer"],
        "required_complete_source_roles":["frozen_probe","joint","owners","probe"],
        "changed_active402_paths":paths,
        "complete_before":{name:rows[name]["before"] for name in paths},
        "complete_after":{name:rows[name]["after"] for name in paths},
        "complete_original_owners_probe_joint_predicate_preserved":True,
        "complete_frozen_probe_identity_and_four_edits_required":True,
        "all_other391_current402_inputs_unchanged":True,
        "all_other387_original402_inputs_unchanged":True,"original285_lineage_inputs_unchanged":True,
        "newly_changed_original106_members":newly_changed,
        "unchanged_original_source_count":387,"unchanged_parent_active_source_count":391,
        "changed_Python_source_files_this_layer":9,"changed_HIA_source_files":0,
        "original35_groups":35,"original35_comparisons":16365,
        "separate_F64_cases":1124,"separate_F64_sessions":1175,
        "original_Generator_prepare":9,"original_Generator_compile":11,
        "original_Generator_processes":71,"original_Generator_comparisons":131,
        "original402_source_receipt_reused_as_fresh":False,
        "fresh_active402_CPython_required":True,"native_or_numeric_qualification_granted":False}
    expected["complete_source_bytes"] = sum(
        pin["bytes"] for pin in {**expected["original_files"], **expected["package_files"]}.values())
    expected["unchanged_existing_source_files"] -= 7
    expected["explicitly_repaired_Generator_receipt_source_files"] = 7
    expected["complete_source_activation"]["complete_active_Generator"] = rows[GENERATOR]["after"]
    expected["complete_source_activation"]["changed_Python_source_files"] = 10
    expected["complete_source_activation"]["complete_other397_inputs_unchanged"] = False
    expected["complete_source_activation"]["complete_other387_inputs_unchanged"] = True
    expected["complete_receipt_consumer_alignment"] = metadata
    C.need(current == expected and proof["complete_manifest_alignment"] == metadata
           and spec["active402_package_inputs"] == current["package_files"]
           and spec["fixed402_original_inputs"] == current["original_files"] == original["original_files"]
           and proof["complete_current402_source_count"] == current["complete_source_file_count"] == 402
           and proof["complete_current402_source_bytes"] == current["complete_source_bytes"] == 40008060,
           "complete final402 manifest matches the exact allowed source repair")
    return {"complete_proof":proof,"complete_proof_identity":C.identity(raw),
            "rows":rows,"coordinator":current,"coordinator_identity":rows[COORDINATOR]["after"],
            "coordinator_raw":rows[COORDINATOR]["complete_after"].encode("ascii"),
            "Generator":generator,"Generator_identity":rows[GENERATOR]["after"],
            "Generator_raw":rows[GENERATOR]["complete_after"].encode("ascii")}


def partial_source_alignment(C, repository, spec, inputs, base_result, source_alignment):
    """Bind one exact metadata-only successor to the preserved three-file activation."""
    import copy
    namespace = "tools/current_runtime/main3908_original35_qualification_v1"
    ledger_path = namespace + "/source-ledger.json"
    contract_path = namespace + "/source-contract.json"
    workflow_path = ".github/workflows/hia-main3908-original35-source-preflight.yml"
    checker_path = namespace + "/source-check.py"
    paths = [ledger_path, contract_path, workflow_path]
    location = spec["source_compatibility_layer"]
    C.need(type(location) is dict
           and set(location) == {"path", "blob_sha", "bytes", "sha256"}
           and location["path"] == "tools/current_runtime/main3908_original35_execution_v1/basis/partial-source-alignment.json"
           and spec["support_files"]["basis/partial-source-alignment.json"] ==
               {key:location[key] for key in ("blob_sha", "bytes", "sha256")},
           "one complete explicit partial-source compatibility proof")
    raw = inputs.bind(C.relative(repository, location["path"]), location)
    proof = C.decode(raw)
    C.need(proof["schema"] == "heptatorch.main3908.original35.partial-source-alignment.v1"
           and proof["status"] == "SOURCE_DERIVATION_REQUIRES_FRESH_ACTIVE402_AND_PARTIAL_CPYTHON"
           and proof["changed_existing_source_paths"] == paths
           and proof["parent_three_file_activation"] ==
               {key:spec["actual_source_activation"][key] for key in ("blob_sha", "bytes", "sha256")}
           and proof["parent_active_coordinator"] == base_result["complete_active_identities"][COORDINATOR]
           and len(proof["complete_derivations"]) == 4
           and [row["path"] for row in proof["complete_derivations"]] == paths + [COORDINATOR],
           "exact parent activation and three metadata paths plus coordinator")
    C.need(all(proof[key] is False for key in
               ("Python_executed", "native_executed", "Torch_executed",
                "original402_receipt_modified", "original17_peer_modified",
                "old402_source_receipt_reused_as_fresh", "native_or_numeric_qualification_granted")),
           "follow-up source proof grants no actual execution or inherited qualification")
    base = C.decode(base_result["complete_active_files"][COORDINATOR].encode("ascii", "strict"))
    rows = {}
    for row in proof["complete_derivations"]:
        name = row["path"]
        before, after = (row[key].encode("ascii", "strict")
                         for key in ("complete_before", "complete_after"))
        expected_before = (proof["parent_active_coordinator"] if name == COORDINATOR
                           else base["package_files"][name])
        C.need(row["before"] == expected_before
               and C.identity(before) == {key:row["before"][key] for key in ("bytes", "sha256")}
               and C.git_blob(before) == row["before"]["blob_sha"]
               and C.identity(after) == {key:row["after"][key] for key in ("bytes", "sha256")}
               and C.git_blob(after) == row["after"]["blob_sha"],
               "entire immutable beforeimage and complete successor identity")
        if name == COORDINATOR:
            C.need(before == base_result["complete_active_files"][COORDINATOR].encode("ascii"),
                   "the unchanged original activation is the complete follow-up beforeimage")
        C.need(len(row["complete_edits"]) ==
               {ledger_path:1, contract_path:2, workflow_path:2, COORDINATOR:7}[name],
               "exact edit counts for the four allowed metadata paths")
        current = before
        for edit in row["complete_edits"]:
            old, new = (edit[key].encode("ascii", "strict") for key in ("before", "after"))
            offset = edit["byte_offset"]
            C.need(old and old != new and type(offset) is int
                   and offset == edit["character_offset"]
                   and current.count(old) == 1
                   and current[offset:offset + len(old)] == old
                   and C.identity(current) == edit["complete_input"],
                   "every complete forward source edit has one exact bounded location")
            current = current[:offset] + new + current[offset + len(old):]
            C.need(C.identity(current) == edit["complete_output"], "complete forward source edit output")
        C.need(current == after, "whole metadata successor is reconstructed")
        for edit in reversed(row["complete_edits"]):
            old, new = (edit[key].encode("ascii", "strict") for key in ("before", "after"))
            offset = edit["byte_offset"]
            C.need(C.identity(current) == edit["complete_output"]
                   and current[offset:offset + len(new)] == new,
                   "complete inverse source edit location")
            current = current[:offset] + old + current[offset + len(new):]
            C.need(C.identity(current) == edit["complete_input"], "complete inverse source edit input")
        C.need(current == before and row["whole_forward"] is True
               and row["whole_reverse"] is True and row["whole_second_forward"] is True,
               "every complete original metadata beforeimage is preserved")
        current_pin = source_alignment["coordinator_identity"] if name == COORDINATOR else row["after"]
        current_raw = source_alignment["coordinator_raw"] if name == COORDINATOR else after
        C.need(inputs.bind(C.relative(repository, name), current_pin) == current_raw,
               "the actual final coordinator or unchanged partial afterimage is completely bound")
        rows[name] = row
    old_ledger, new_ledger = (C.decode(rows[ledger_path][key].encode("ascii"))
                              for key in ("complete_before", "complete_after"))
    C.need(len(old_ledger["rows"]) == len(new_ledger["rows"]) == 19,
           "all nineteen original source derivations remain")
    expected_ledger = copy.deepcopy(old_ledger)
    matches = [index for index,row in enumerate(expected_ledger["rows"]) if row["path"] == F64]
    C.need(matches == [17], "the original eighteenth ledger row is F64")
    f64 = next(row for row in base_result["complete_derivations"] if row["path"] == F64)
    C.need(len(f64["complete_edits"]) == 1
           and len(expected_ledger["rows"][17]["edits"]) == 11
           and expected_ledger["rows"][17]["after"] ==
               {key:f64["before"][key] for key in ("bytes", "sha256")},
           "append only the already-reviewed F64 complete-proof repair")
    edit = f64["complete_edits"][0]
    expected_ledger["rows"][17]["after"] = {key:f64["after"][key] for key in ("bytes", "sha256")}
    expected_ledger["rows"][17]["edits"].append(
        {"label":edit["label"], "before":edit["before"], "after":edit["after"], "count":1,
         "character_offsets":[edit["character_offset"]],
         "input":edit["complete_input"], "output":edit["complete_output"]})
    C.need(new_ledger == expected_ledger, "all other ledger fields and eighteen rows are exactly unchanged")
    old_contract, new_contract = (C.decode(rows[contract_path][key].encode("ascii"))
                                   for key in ("complete_before", "complete_after"))
    expected_contract = copy.deepcopy(old_contract)
    expected_contract["package_files"][F64] = {key:f64["after"][key] for key in ("bytes", "sha256")}
    expected_contract["package_files"][ledger_path] = {
        key:rows[ledger_path]["after"][key] for key in ("bytes", "sha256")}
    C.need(new_contract == expected_contract
           and new_contract["package_files"][checker_path] ==
               {key:base["package_files"][checker_path][key] for key in ("bytes", "sha256")},
           "only two partial-contract identities change; the full checker stays original")
    old_sha, new_sha = (rows[contract_path][key]["sha256"] for key in ("before", "after"))
    old_workflow = rows[workflow_path]["complete_before"]
    C.need(old_workflow.count(old_sha) == 2
           and old_workflow.replace(old_sha, new_sha) == rows[workflow_path]["complete_after"],
           "the original four-step partial workflow changes only its two source-contract pins")
    checker_pin = {"path":checker_path, **base["package_files"][checker_path]}
    C.need(proof["unchanged_partial_checker"] == checker_pin,
           "the original ABI, context and inverse controls are retained as complete source")
    inputs.bind(C.relative(repository, checker_path), base["package_files"][checker_path])
    metadata = {
        "schema":"heptatorch.main3908.original35.partial-source-alignment-manifest.v1",
        "parent_active_coordinator":proof["parent_active_coordinator"],
        "parent_three_file_activation":proof["parent_three_file_activation"],
        "changed_existing_source_paths":paths,
        "complete_before":{name:rows[name]["before"] for name in paths},
        "complete_after":{name:rows[name]["after"] for name in paths},
        "unchanged_partial_checker":checker_pin,
        "original19_source_derivations_preserved":True,
        "original_F64_11_edits_preserved":True,
        "existing_F64_representation_edit_appended":1,
        "original_ABI_and_context_controls_preserved":True,
        "Python_source_files_changed_by_this_layer":0,
        "HIA_source_files_changed_by_this_layer":0,
        "fresh_active402_CPython_required":True,
        "old402_receipt_reused_as_fresh":False,
        "native_or_numeric_qualification_granted":False}
    current = C.decode(rows[COORDINATOR]["complete_after"].encode("ascii"))
    expected = copy.deepcopy(base)
    for name in paths:
        expected["package_files"][name] = rows[name]["after"]
    expected["complete_source_bytes"] = sum(
        pin["bytes"] for pin in {**expected["original_files"], **expected["package_files"]}.values())
    expected["unchanged_existing_source_files"] -= 3
    expected["explicitly_aligned_existing_source_metadata_files"] = 3
    expected["complete_source_activation"]["complete_other400_inputs_unchanged"] = False
    expected["complete_source_activation"]["complete_other397_inputs_unchanged"] = True
    expected["complete_partial_source_alignment"] = metadata
    C.need(current == expected and proof["manifest_alignment"] == metadata
           and spec["active402_package_inputs"] == source_alignment["coordinator"]["package_files"]
           and spec["fixed402_original_inputs"] == current["original_files"]
           and proof["fixed_source_paths"] == current["complete_source_file_count"] == 402
           and proof["complete_source_bytes"] == current["complete_source_bytes"]
           and proof["complete_coordinator"] == {"path":COORDINATOR, **rows[COORDINATOR]["after"]},
           "strict whole final coordinator and actual402 manifest whitelist")
    C.need(proof["original19_source_derivations"] == 19
           and proof["old_F64_edits"] == 11 and proof["current_F64_edits"] == 12
           and proof["unchanged_other18_ledger_rows"] is True
           and proof["unchanged_other399_active_source_inputs"] is True
           and proof["unchanged_other397_original402_source_inputs"] is True
           and proof["original35_groups"] == 35 and proof["original35_comparisons"] == 16365
           and proof["separate_F64_cases"] == 1124 and proof["separate_F64_sessions"] == 1175,
           "all original groups, numerical obligations and unchanged-source counts")
    return {"complete_proof":proof, "complete_proof_identity":C.identity(raw),
            "coordinator":current, "coordinator_identity":rows[COORDINATOR]["after"],
            "coordinator_raw":rows[COORDINATOR]["complete_after"].encode("ascii", "strict")}


def activate(C, repository, spec, inputs):
    location = spec["actual_source_activation"]
    C.need(type(location) is dict and set(location) == {"path", "blob_sha", "bytes", "sha256"},
           "whole reviewed activation result; pending is rejected")
    raw = inputs.bind(C.relative(repository, location["path"]), location)
    result = C.decode(raw)
    C.need(result["schema"] == "heptatorch.main3908.original35.receipt-activation-result.v1"
           and result["status"] == "COMPLETE_SOURCE_DERIVATION_REQUIRES_RUNTIME_RECEIPT_ADMISSION"
           and result["native_or_Torch_executed"] is False
           and result["numerical_qualification_granted"] is False
           and set(result["complete_active_files"]) == {GENERATOR, COORDINATOR, F64}
           and len(result["complete_derivations"]) == 3
           and {row["path"] for row in result["complete_derivations"]} == {GENERATOR, COORDINATOR, F64},
           "two reviewed contracts and the one complete-proof expression repair")
    source_alignment = final_composition_consumer_alignment(C, repository, spec, inputs, result)
    alignment = partial_source_alignment(C, repository, spec, inputs, result, source_alignment)
    C.need(alignment["coordinator_identity"] == source_alignment["complete_proof"]["parent_active_coordinator"],
           "exact original partial afterimage is the new source-consumer beforeimage")
    for row in result["complete_derivations"]:
        before = row["complete_before"].encode("ascii", "strict")
        after = row["complete_after"].encode("ascii", "strict")
        for data, pin in ((before, row["before"]), (after, row["after"])):
            C.need(C.identity(data) == {key:pin[key] for key in ("bytes", "sha256")}
                   and C.git_blob(data) == pin["blob_sha"], "whole activation before and after")
        current = before
        C.need(len(row["complete_edits"]) == {GENERATOR:4, COORDINATOR:6, F64:1}[row["path"]],
               "exact complete edit count for each fixed production file")
        for edit in row["complete_edits"]:
            old = edit["before"].encode("ascii", "strict")
            new = edit["after"].encode("ascii", "strict")
            offset = edit["byte_offset"]
            C.need(type(offset) is int and offset == edit["character_offset"]
                   and C.identity(current) == edit["complete_input"]
                   and current[offset:offset + len(old)] == old and current.count(old) == 1,
                   "exact unique ordered complete before span")
            current = current[:offset] + new + current[offset + len(old):]
            C.need(C.identity(current) == edit["complete_output"], "entire forward edit identity")
        C.need(current == after, "whole first forward")
        for edit in reversed(row["complete_edits"]):
            old, new = (edit[key].encode("ascii", "strict") for key in ("before", "after"))
            offset = edit["byte_offset"]
            C.need(current[offset:offset + len(new)] == new
                   and C.identity(current) == edit["complete_output"], "whole ordered reverse span")
            current = current[:offset] + old + current[offset + len(new):]
            C.need(C.identity(current) == edit["complete_input"], "entire reverse edit identity")
        C.need(current == before, "whole reverse returns the complete immutable parent")
        current_pin = (source_alignment["rows"][row["path"]]["after"]
                       if row["path"] in (GENERATOR, COORDINATOR) else row["after"])
        current_raw = (source_alignment["rows"][row["path"]]["complete_after"].encode("ascii")
                       if row["path"] in (GENERATOR, COORDINATOR) else after)
        actual = inputs.bind(C.relative(repository, row["path"]), current_pin)
        C.need(actual == current_raw
               and after == result["complete_active_files"][row["path"]].encode("ascii")
               and row["after"] == result["complete_active_identities"][row["path"]],
               "actual final Generator/coordinator or unchanged F64 equals its complete reviewed source")
        C.need(row["whole_forward"] is True and row["whole_reverse"] is True
               and row["whole_second_forward"] is True, "source derivation includes both inverse images")
    rows = {row["path"]:row for row in result["complete_derivations"]}
    parent, active = (C.decode(rows[COORDINATOR][key].encode("ascii"))
                      for key in ("complete_before", "complete_after"))
    old_generator, new_generator = (C.decode(rows[GENERATOR][key].encode("ascii"))
                                    for key in ("complete_before", "complete_after"))
    C.need(rows[COORDINATOR]["before"] == {"blob_sha":"7491f9d6965f390247fc2c674c46315b8d0e097f",
        "bytes":111707,"sha256":"4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16"}
        and rows[GENERATOR]["before"] == {"blob_sha":"9068828bd5b05d3eef9d4439d3869989682e3298",
        "bytes":41327,"sha256":"4decd7ea8af55bdf1e6c049536239d019411cb61cbb97739b5d2f7eb5c81e14a"},
        "the published original402 and Generator19 parents, without new numerical code")
    C.need(rows[F64]["before"] == {"blob_sha":"be9095b5c6947a50614a95ef8daeaa5cbef79f07",
        "bytes":16350,"sha256":"64e9142b8780a365f3ef788a6d1bf528df928095966fd47094333f2ab80bd862"}
        and rows[F64]["after"] == {"blob_sha":"dedc167bd653e437f533b214788e9dbd60c23ec4",
        "bytes":16486,"sha256":"d9a9692dedef32e47752c4db78a4b9da3d8e6d145f27155b2364fe01c6652b21"},
        "the complete F64 single-expression beforeimage and correction")
    C.need(active["complete_source_activation"] == result["complete_source_activation"]
        and active["complete_source_activation"]["parent14_publication"] ==
            "31e2b01c57b1965f75beb2e89fbe2c5c35129cee"
        and active["complete_source_file_count"] == 402
        and active["original_files"] == parent["original_files"]
        and len(active["package_files"]) == len(parent["package_files"]) == 117
        and all(row == parent["package_files"][name] for name,row in active["package_files"].items()
                if name not in (GENERATOR, F64))
        and active["package_files"][GENERATOR] == rows[GENERATOR]["after"]
        and active["package_files"][F64] == rows[F64]["after"]
        and active["complete_source_activation"]["complete_other400_inputs_unchanged"] is True
        and active["complete_source_activation"]["changed_Python_source_files"] == 1
        and active["complete_source_activation"]["changed_HIA_source_files"] == 0,
        "all400 other complete source inputs remain byte-identical")
    restored = dict(new_generator)
    restored["status"] = old_generator["status"]
    restored["native_execution_enabled"] = False
    restored["actual_source_qualification"] = None
    restored["future_execution"] = dict(restored["future_execution"], enabled=False)
    C.need(restored == old_generator and new_generator["native_execution_enabled"] is True
           and new_generator["actual_source_qualification"] is not None
           and new_generator["future_execution"]["enabled"] is True,
           "only the four reviewed Generator source-admission fields change")
    return {"complete_activation":result, "parent_coordinator":parent,
            "active_coordinator":source_alignment["coordinator"], "active_Generator":source_alignment["Generator"],
            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),
            "active_Generator_raw":source_alignment["Generator_raw"],
            "active_coordinator_identity":source_alignment["coordinator_identity"],
            "complete_source_alignment":alignment["complete_proof"],
            "complete_receipt_consumer_alignment":source_alignment["complete_proof"]}


def F64_complete_proof_controls(C, repository, active, inputs):
    """Execute the actual equality AST on pure data; no numerical/native oracle."""
    import ast
    import copy
    import json
    raw = inputs.bind(C.relative(repository, F64), active["active_coordinator"]["package_files"][F64])
    tree = ast.parse(raw, filename=str(C.relative(repository, F64)))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "qualify")
    expected = 'json.dumps(report[\'source_proof\'], sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(proof, sort_keys=True, separators=(",", ":"), allow_nan=False)'
    expected_ast = ast.dump(ast.parse(expected, mode="eval").body, include_attributes=False)
    matches = [node for node in ast.walk(function) if isinstance(node, ast.Compare)
               and ast.dump(node, include_attributes=False) == expected_ast]
    C.need(len(matches) == 1, "one exact complete proof comparison in the actual qualify function")
    expression = ast.Expression(body=matches[0])
    ast.fix_missing_locations(expression)
    code = compile(expression, str(C.relative(repository, F64)), "eval", dont_inherit=True, optimize=0)
    fresh = {"candidate_profile":"main3908","complete_candidate_build":{
        "complete_original_public_build_readback":{"image_physical_facts":{
            "a":(11,12,33188,14401536,1797685553986579978,1797685553986579981,1),
            "b":(11,13,33188,14401536,1797685553986579982,1797685553986579983,1)},
            "ordered_phases":["source","linker-source","toolchain","streamed-a",
                              "streamed-b","linker-bind","cold","custody"]}},
        "source_only_control":True,"physical_fields_omitted":False}
    stored = json.loads(json.dumps(fresh, sort_keys=True, separators=(",", ":"), allow_nan=False))
    def accepted(candidate):
        return eval(code, {"__builtins__":{}, "json":json}, {"report":{"source_proof":candidate},"proof":fresh})
    C.need(stored != fresh and accepted(stored) is True,
           "only tuple-to-JSON-list representation is repaired at the real full-value expression")
    negative_rows = []
    def leaves(value, path=()):
        if isinstance(value, dict):
            for key,item in value.items():
                yield from leaves(item,path+(key,))
        elif isinstance(value, list):
            for index,item in enumerate(value):
                yield from leaves(item,path+(index,))
        else:
            yield path,value
    for path,value in leaves(stored):
        changed = copy.deepcopy(stored)
        cursor = changed
        for key in path[:-1]:
            cursor = cursor[key]
        cursor[path[-1]] = (not value if type(value) is bool else value+1 if type(value) is int
                           else value+"-changed" if type(value) is str else None)
        C.need(accepted(changed) is False, "every complete original proof field remains required")
        negative_rows.append({"path":list(path),"change_rejected":True})
    reordered = copy.deepcopy(stored)
    phases = reordered["complete_candidate_build"]["complete_original_public_build_readback"]["ordered_phases"]
    phases[0],phases[1] = phases[1],phases[0]
    C.need(accepted(reordered) is False, "ordered arrays remain ordered")
    missing = copy.deepcopy(stored)
    del missing["complete_candidate_build"]["complete_original_public_build_readback"]["image_physical_facts"]["a"][-1]
    C.need(accepted(missing) is False, "no physical row field may be omitted")
    extra = copy.deepcopy(stored)
    extra["extra_unobserved_field"] = True
    C.need(accepted(extra) is False, "extra complete proof fields remain visible")
    invalid = copy.deepcopy(stored)
    invalid["invalid_nonfinite"] = float("nan")
    try:
        accepted(invalid)
    except ValueError:
        nonfinite_rejected = True
    else:
        nonfinite_rejected = False
    C.need(nonfinite_rejected, "the canonical comparison rejects nonfinite data")
    return {"schema":"heptatorch.main3908.original35.F64-proof-JSON-controls.v1",
            "status":"PASS_COMPLETE_F64_PROOF_REPRESENTATION_CONTROLS_ONLY",
            "actual_source_identity":C.identity(raw), "complete_actual_expression":expected,
            "old_direct_comparison_rejected":True,"complete_JSON_roundtrip_accepted":True,
            "complete_per_field_rejections":negative_rows,"array_reordering_rejected":True,
            "missing_physical_field_rejected":True,"extra_field_rejected":True,
            "nonfinite_rejected":True,"actual_runtime_proof_claimed":False,
            "native_executed":False,"Torch_executed":False,
            "original1124_numerical_cases_executed":False}

def Generator_composition_controls(C, repository, active, inputs):
    """Run the exact revised source-consumer block on complete saved data, with no HIA execution."""
    import ast
    import copy
    import re
    import textwrap
    import traceback
    name = "tools/current_runtime/main3908_generator131_v1/common.py"
    row = next(row for row in active["complete_receipt_consumer_alignment"]["complete_derivations"]
               if row["path"] == name)
    raw = inputs.bind(C.relative(repository, name), row["after"])
    C.need(len(row["complete_edits"]) == 1, "one exact final-composition consumer block")
    edit = row["complete_edits"][0]
    new_text = textwrap.dedent(edit["after"])
    expected_nodes = ast.parse(new_text, filename=str(C.relative(repository, name))).body
    tree = ast.parse(raw, filename=str(C.relative(repository, name)))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name == "actual_source_gate")
    signature = lambda nodes: [ast.dump(node, include_attributes=False) for node in nodes]
    target = signature(expected_nodes)
    positions = [index for index in range(len(function.body) - len(target) + 1)
                 if signature(function.body[index:index + len(target)]) == target]
    C.need(len(positions) == 1, "one exact complete source block in the actual gate AST")
    nodes = function.body[positions[0]:positions[0] + len(target)]
    code = compile(ast.Module(body=nodes, type_ignores=[]), str(C.relative(repository, name)),
                   "exec", dont_inherit=True, optimize=0)
    old_code = compile(ast.parse(textwrap.dedent(edit["before"])),
                       str(C.relative(repository, name)) + ":preserved-original-block",
                       "exec", dont_inherit=True, optimize=0)
    reports = active["active_Generator"]["actual_source_qualification"]["complete_original_files"]
    complete = {}
    report_identities = {}
    for member in ("composition.json", "result.json", "source-check.json"):
        declared = reports[member]
        C.need(len(declared["parts"]) == 1 and declared["parts"][0]["index"] == 0
               and declared["parts"][0]["byte_offset"] == 0,
               "these three complete saved source reports are single storage members")
        part = declared["parts"][0]
        data = inputs.bind(C.relative(repository, part["path"]), part)
        C.need(C.identity(data) == declared["identity"], "complete original report bytes")
        complete[member] = C.decode(data)
        report_identities[member] = {"path":part["path"],"blob_sha":part["blob_sha"],
                                    **C.identity(data)}
    result = complete["result.json"]
    check = complete["source-check.json"]
    composition = complete["composition.json"]
    C.need(result["complete_reports"]["composition.json"] == reports["composition.json"]["identity"]
           and result["complete_reports"]["source-check.json"] == reports["source-check.json"]["identity"]
           and result["joint_source"] == check["joint_source"]
           and result["status"] == "PASS_COMPLETE_GENERATOR_PROBE64_SOURCE_PREFLIGHT_ONLY"
           and check["status"] == "PASS_COMPLETE_ORIGINAL_AND_JOINT_SOURCES_ONLY",
           "the actual saved source result binds this entire composition and joint source")
    # Only the block's joint-source input is projected here. The following receipts
    # phase still executes the full unchanged report/plan/official admission.
    projected_plan = {"joint_source":copy.deepcopy(result["joint_source"])}
    def evaluate(selected, value):
        scope = {"need":C.need,"identity":C.identity,"re":re,
                 "composition":value,"spec":active["active_Generator"],
                 "result":result,"check":check,"plan":projected_plan}
        exec(selected, scope, scope)
        return scope["sources"]
    try:
        evaluate(old_code, copy.deepcopy(composition))
    except ValueError:
        original_rejection = traceback.format_exc()
    else:
        raise ValueError("the preserved original three-source predicate must reject the actual four-source report")
    sources = evaluate(code, copy.deepcopy(composition))
    C.need(set(sources) == {"owners","probe","joint","frozen_probe"}
           and all(C.identity(data) == composition["complete_sources"][role]["identity"]
                   for role,data in sources.items()), "all four complete original source byte identities")
    rejected = []
    def reject(label, changed):
        try:
            evaluate(code, changed)
        except ValueError:
            rejected.append({"label":label,"rejected":True,"complete_exception":traceback.format_exc()})
        else:
            raise ValueError("source-consumer negative control was accepted: " + label)
    changed = copy.deepcopy(composition)
    changed["schema"] += ".unknown"
    reject("unknown final producer schema", changed)
    changed = copy.deepcopy(composition)
    changed["source_only"] = False
    reject("source-only flag changed", changed)
    changed = copy.deepcopy(composition)
    changed["native_qualification"] = "PASS"
    reject("unearned native status", changed)
    changed = copy.deepcopy(composition)
    del changed["complete_sources"]["frozen_probe"]
    reject("missing complete frozen probe", changed)
    changed = copy.deepcopy(composition)
    changed["complete_sources"]["extra"] = copy.deepcopy(changed["complete_sources"]["probe"])
    reject("unlisted complete source role", changed)
    changed = copy.deepcopy(composition)
    changed["complete_sources"]["owners"]["extra"] = True
    reject("unlisted embedded row field", changed)
    changed = copy.deepcopy(composition)
    changed["complete_sources"]["frozen_probe"]["identity"]["bytes"] += 1
    reject("wrong complete frozen-probe identity", changed)
    changed = copy.deepcopy(composition)
    frozen = changed["complete_sources"]["frozen_probe"]
    frozen["complete_text"] += "\n"
    frozen["identity"] = C.identity(frozen["complete_text"].encode("ascii"))
    reject("changed frozen bytes with a self-consistent local identity", changed)
    changed = copy.deepcopy(composition)
    changed["original_four_probe_name_edits"].pop()
    reject("omitted fourth exact original rename", changed)
    changed = copy.deepcopy(composition)
    changed["original_four_probe_name_edits"][3]["after_start"] += 1
    reject("wrong final rename coordinate", changed)
    changed = copy.deepcopy(composition)
    probe = changed["complete_sources"]["probe"]
    probe["complete_text"] += "\n"
    probe["identity"] = C.identity(probe["complete_text"].encode("ascii"))
    reject("changed complete probe inverse with a self-consistent local identity", changed)
    changed = copy.deepcopy(composition)
    changed["complete_sources"]["joint"]["identity"]["sha256"] = "0" * 64
    reject("wrong complete original joint identity", changed)
    C.need(len(rejected) == 12, "all concrete final-composition boundary controls were executed")
    return {"schema":"heptatorch.main3908.original35.final-composition-controls.v1",
            "status":"PASS_EXACT_FINAL_COMPOSITION_SOURCE_BOUNDARY_ONLY",
            "scope":"NON_NATIVE source-block controls on three complete saved source reports",
            "actual_consumer_identity":C.identity(raw),"complete_actual_source_block":edit["after"],
            "complete_report_identities":report_identities,
            "original_three_source_rejection":original_rejection,
            "actual_four_source_boundary_accepted":True,
            "complete_four_source_identities":{role:C.identity(data) for role,data in sources.items()},
            "complete_negative_controls":rejected,"negative_control_count":12,
            "projected_plan_joint_identity_only":True,"full_plan_admission_replaced":False,
            "native_executed":False,"Torch_executed":False,"numerical_qualification_granted":False}


def admit_fresh_active402(C, repository, path, active, inputs):
    raw = inputs.bind(path)
    report = C.decode(raw)
    manifest = active["active_coordinator"]
    expected = {**manifest["original_files"], **manifest["package_files"]}
    C.need(report["schema"] == "heptatorch.main3908.original35.complete-source-preflight.v1"
           and report["status"] == "PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY"
           and report["CPython_executed"] is True and report["runtime_qualification"] == "HOLD"
           and report["error"] is None, "fresh complete active402 CPython source result")
    for key in ("native_executed", "Torch_executed", "reference_programs_executed",
                "archive_decoded", "original35_complete_numerical_qualification"):
        C.need(report[key] is False, "active source preflight remains source-only: " + key)
    custody = report["complete_source_custody"]
    C.need(custody["complete_file_count"] == 402
           and custody["original_file_count"] == 285
           and custody["current_package_file_count"] == 117
           and custody["complete_source_bytes"] == manifest["complete_source_bytes"]
           and set(custody["complete_files"]) == set(expected),
           "exact active source census and changed contract byte count")
    C.need(custody["contract"]["identity"] ==
           {key:active["active_coordinator_identity"][key] for key in ("bytes", "sha256")},
           "fresh active contract replaces no historical402 receipt")
    for name, pin in expected.items():
        physical = custody["complete_files"][name]
        data = inputs.bind(C.relative(repository, name), pin)
        C.need(physical["identity"] == C.identity(data)
               and {key:physical[key] for key in ("identity", "physical", "mode")} ==
                   inputs.rows[str(C.relative(repository, name))]
               and report["complete_inputs"][str(C.relative(repository, name))] ==
                   inputs.rows[str(C.relative(repository, name))],
               "same-workspace complete current source and seven physical fields")
    compiled = report["compiled_complete_sources"]
    C.need(set(compiled) == {name for name in expected if name.endswith(".py")},
           "every active Python input was actually compiled")
    for name, row in compiled.items():
        C.need(row == {"identity":{key:expected[name][key] for key in ("bytes", "sha256")},
                       "co_filename":str(C.relative(repository,name)),
                       "complete_compilation":True, "executed_by_compile":False},
               "complete isolated compilation keeps actual source filenames")
    C.need(set(report["all_input_rechecks"]) == set(report["complete_inputs"])
           and all(value is True for value in report["all_input_rechecks"].values()),
           "every active source and interpreter rechecked by the actual producer")
    C.need(report["audit_counts"] == {"process_starts":0,"Torch_imports":0,
                                      "network_connections":0,"FFI_calls":0}
           and report["complete_original_groups"] == 35
           and report["original_comparison_obligations"] == 16365
           and report["separate_F64_view_obligations"] == 1124
           and report["separate_F64_view_sessions"] == 1175,
           "all original active source and numerical obligations")
    interfaces = report["complete_actual_source_interfaces"]
    C.need(interfaces["Generator_contract_native_enabled"] is True
           and interfaces["Generator_actual_source_qualification_present"] is True
           and interfaces["source_and_preparation_execute_in_separate_CPython"] is True
           and interfaces["preparation9_is_not_original11_or_original71"] is True
           and interfaces["preparation_outer_deadline_invented"] is False,
           "the fresh source interfaces see the exact activated Generator contract")
    return {"schema":"heptatorch.main3908.original35.fresh-active402-source-admission.v1",
            "status":"PASS_FRESH_ACTIVE402_SOURCE_ONLY",
            "complete_report":report, "complete_report_identity":C.identity(raw),
            "complete_F64_proof_boundary_controls":F64_complete_proof_controls(C,repository,active,inputs),
            "original402_report_reused_as_active":False,
            "native_or_numeric_qualified":False}
