"""Verify two complete activation contracts, one F64 proof repair, and fresh402 source results."""

GENERATOR = "tools/current_runtime/main3908_generator131_v1/contract.json"
COORDINATOR = "tests/main3908_original35_candidate_v1/coordinator-contract.json"
CHECKER = "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py"
F64 = "tests/main3908_original35_candidate_v1/f64_view.py"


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
        actual = inputs.bind(C.relative(repository, row["path"]), row["after"])
        C.need(actual == after == result["complete_active_files"][row["path"]].encode("ascii")
               and row["after"] == result["complete_active_identities"][row["path"]],
               "actual current contracts equal the fully reviewed generated files")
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
            "active_coordinator":active, "active_Generator":new_generator,
            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),
            "active_Generator_raw":rows[GENERATOR]["complete_after"].encode("ascii"),
            "active_coordinator_identity":rows[COORDINATOR]["after"]}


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
