def verify_result(value, profile):
    need(len(GROUPS) == 35 and sum(count for _, count in GROUPS) == 16365,
         "fixed original denominator")
    identities(value, profile)
    need(value["schema"] == "heptatorch.current-runtime.qualification.v1"
         and value["status"] == "PASS_CURRENT_RUNTIME_FOCUSED"
         and value["functions"] == profile["functions"] and value["units"] == profile["units"],
         "complete current-source qualification")
    need(value["required_suites"] == [name for name, _ in GROUPS]
         and value["required_cases"] == dict(GROUPS)
         and value["required_cases_total"] == value["executed_cases_total"] == 16365,
         "all original groups and their exact individual case denominators")
    rows = value["suites"]
    need([row["name"] for row in rows] == [name for name, _ in GROUPS],
         "complete original group order")
    for row, (name, count) in zip(rows, GROUPS):
        need(row["status"] == "PASS" and row["qualified"] is True and row["cases"] == count
             and clean(row["runner"]), "complete original suite, raw process and census: " + name)
    need(value["all_suites_executed"] is True and value["all_inputs_unchanged"] is True
         and value["input_recheck_errors"] == [] and value["failures"] == []
         and value["full_pytorch_rewrite_complete"] is False and value["schema_closure"] is False
         and value["full_project_status"] == "HOLD", "complete custody and finite qualification scope")
    view = value["mandatory_public_f64_view"]
    identities(view, profile)
    need(view["status"] == "PASS_PHYSICAL_F64_VIEW"
         and view["original_case_denominator"] == 188 and view["new_gate_case_denominator"] == 1124
         and view["original35_case_denominator"] == 16365
         and view["same_build_and_strict_reference_required"] is True,
         "all original35 groups remain gated by the same complete F64 physical replay")
    return dict(groups=35, cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175)
