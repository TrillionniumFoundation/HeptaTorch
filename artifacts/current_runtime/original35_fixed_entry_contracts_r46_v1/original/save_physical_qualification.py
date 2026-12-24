def save_physical_qualification(name, proof, build_sha, directory, inputs):
    expected = {"f64_48": (48, "PASS_PHYSICAL_F64_48"),
                "half47": (47, "PASS_PHYSICAL_HALF47"),
                "half_refusals12": (12, "PASS_PHYSICAL_HALF12")}
    count, status = expected[name]
    require(proof["status"] == status and proof["cases"] == count
            and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
            and proof["actual_build_sha256"] == build_sha
            and proof["all_physical_inputs_unchanged"] is True,
            "complete original physical qualification and current build binding")
    require(all(proof[key] is False for key in ("native_executed_by_qualifier",
                "Torch_executed_by_qualifier", "compiler_executed_by_qualifier")),
            "the physical qualifier cannot claim a second native or reference execution")
    successor = {}
    if name == "half47":
        successor = dict(original_entry_requests=239, original_refusals=239,
                         retained_refusals=145, accepted_sqrt_successors=2, accepted_view_successors=4,
                         accepted_new_semantic_successors=6, accepted_multiplication_successors=22,
                         accepted_division_successors=22,
                         accepted_negation_successors=2, accepted_addsub_successors=42,
                         accepted_single_command_addsub_successors=40, accepted_FE_addsub_successors=2,
                         accepted_addition_successors=24, accepted_subtraction_successors=18,
                         retained_actual_Bool_subtraction_errors=4,
                         retained_private3_addsub_protocol_refusals=8,
                         retained_private3_division_protocol_refusals=4)
        require(all(proof.get(key) == value for key, value in successor.items()),
                "the exact original239 requests require145 refusals,22 multiplication,2 negation,42 add/sub,22 division,2sqrt and4view successes, including the unchanged2 FE add and explicit2 FE view requests")
    path = directory / "physical-qualification.json"
    require(not path.exists(), "new physical qualification; original report remains unchanged")
    dump(path, proof)
    raw = inputs.bind(path)
    return dict(cases=count, frames=proof["frames"], assertions=proof["checks"], **successor,
                native_sessions=count, physical_qualification=dict(
                    path=name + "/physical-qualification.json", bytes=len(raw),
                    sha256=sha(raw), status=status))
