def partial_source_alignment(C, repository, spec, inputs, base_result):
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
        C.need(inputs.bind(C.relative(repository, name), row["after"]) == after,
               "the real current workspace contains the complete allowed afterimage")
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
           and spec["active402_package_inputs"] == current["package_files"]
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


