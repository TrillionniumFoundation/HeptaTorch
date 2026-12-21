# SOURCE fragments inserted into the exact bound activation reader; no standalone execution.

def mse_profile_traceback(raw, prefix, bound, label):
    """Project only the three complete source-fixed profile exception prefixes."""
    templates = {"default-dtype":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 76, in collect_profiled_reference\n  File \"<exact-profile-source>\", line 71, in <lambda>\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 41, in set_default_dtype\n    raise RuntimeError(\"NON_NATIVE_RESTORE_DTYPE_FAILURE\")\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\n","threads":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 76, in collect_profiled_reference\n  File \"<exact-profile-source>\", line 73, in <lambda>\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 47, in set_num_threads\n    raise RuntimeError(\"NON_NATIVE_RESTORE_THREAD_FAILURE\")\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\n","original":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 56, in collect_profiled_reference\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 68, in observe\n    raise sentinel\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\n"}
    producers = {
        "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile.py": {
            "bytes": 5701, "sha256": "67d233eee963935175cda61343f52c7c9a7c14803d616e50a244fbd8b5d6cc75"},
        "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py": {
            "bytes": 7248, "sha256": "b8d9f85ef970eed1d4f9e7cca48c9469572da223c4928c5aabb319a0664f2ac4"}}
    C.need(type(raw) is str and label in templates
           and all(bound.get(path) == pin for path, pin in producers.items()),
           "COMPLETE_EXACT_MSE_PROFILE_AND_CONTROL_PRODUCERS")
    expected = templates[label].replace("<source-root>", prefix)
    normalized = templates[label].replace("<source-root>", "<repository>")
    C.need(not raw.startswith(normalized), "MSE_PROFILE_TRACEBACK_CANNOT_ALREADY_BE_PROJECTED")
    if not raw.startswith(expected):
        return raw
    return normalized + raw[len(expected):]


def mse_profile_note_suffix(secondary):
    """Rebuild the exact original producer insertion order, independently of JSON key order."""
    C.need(type(secondary) is list and len(secondary) == 2,
           "BOTH_ORDERED_MSE_RESTORATION_SECONDARY_ERRORS")
    notes = []
    for stage, row in zip(("default-dtype", "threads"), secondary):
        C.need(type(row) is dict and set(row) == {"stage", "complete_error"}
               and row["stage"] == stage, "EXACT_MSE_RESTORATION_STAGE_ORDER")
        error = row["complete_error"]
        C.need(type(error) is dict and set(error) == {"type", "message", "complete_traceback"}
               and all(type(error[key]) is str for key in error),
               "ENTIRE_MSE_SECONDARY_ERROR_STRINGS")
        ordered = dict(stage=row["stage"], complete_error=dict(
            type=error["type"], message=error["message"],
            complete_traceback=error["complete_traceback"]))
        notes.append("reference restoration also failed: " + repr(ordered) + "\n")
    return "".join(notes)


def public_mse_profile_tracebacks(value, prefix, bound):
    if "complete_MSE_SOURCE_controls" not in value:
        return value
    controls = value["complete_MSE_SOURCE_controls"]
    C.need(type(controls) is dict, "COMPLETE_MSE_SOURCE_CONTROLS")
    profile = controls["complete_reference_profile_controls"]
    C.need(type(profile) is dict
           and profile.get("schema") == "heptatorch.f64-mse.profile-controls.v1"
           and profile.get("classification") == "NON_NATIVE_EXACT_WRAPPER_WITH_FAKE_TORCH"
           and profile.get("actual_native") is False and profile.get("actual_Torch") is False
           and profile.get("model_cases") == 14 and type(profile.get("complete_results")) is list
           and len(profile["complete_results"]) == 14, "FIXED_COMPLETE_MSE_PROFILE_MODEL_POPULATION")
    names = (
        "successful-observation-restoration-failure",
        "original-observer-throw-restores-defaults",
        "original-throw-before-two-restoration-failures")
    results = list(profile["complete_results"])
    for index, name in enumerate(names, 11):
        original = results[index]
        C.need(type(original) is dict and original.get("name") == name
               and original.get("classification") == "NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH",
               "EXACT_MSE_PROFILE_EXCEPTION_CASE_AND_POSITION")
        retained = original["complete_retained"]
        C.need(type(retained) is dict and type(retained.get("secondary")) is list,
               "COMPLETE_MSE_PROFILE_RETAINED_EXCEPTION")
        secondary = retained["secondary"]
        primary = retained["complete_primary"]
        C.need(type(primary) is dict and type(primary.get("complete_traceback")) is str,
               "COMPLETE_MSE_PROFILE_PRIMARY_TRACEBACK")
        # Validate the original note association before changing any secondary value.
        if index == 13:
            old_suffix = mse_profile_note_suffix(secondary)
            original_primary = primary["complete_traceback"]
            C.need(original_primary.endswith(old_suffix),
                   "ORIGINAL_MSE_PRIMARY_NOTES_MATCH_BOTH_COMPLETE_SECONDARIES")
            primary_body = original_primary[:-len(old_suffix)]
        elif index == 12:
            C.need(not secondary, "MSE_RESTORED_OBSERVER_FAILURE_HAS_NO_SECONDARY")
            primary_body = primary["complete_traceback"]
        else:
            mse_profile_note_suffix(secondary)
        after_retained = dict(retained)
        if index in (11, 13):
            projected_secondary = []
            for stage, row in zip(("default-dtype", "threads"), secondary):
                error = dict(row["complete_error"])
                error["complete_traceback"] = mse_profile_traceback(
                    error["complete_traceback"], prefix, bound, stage)
                projected_secondary.append(dict(row, complete_error=error))
            after_retained["secondary"] = projected_secondary
        if index in (12, 13):
            after_primary = dict(primary)
            after_primary["complete_traceback"] = mse_profile_traceback(
                primary_body, prefix, bound, "original")
            if index == 13:
                after_primary["complete_traceback"] += mse_profile_note_suffix(projected_secondary)
            after_retained["complete_primary"] = after_primary
        results[index] = dict(original, complete_retained=after_retained)
    return dict(value, complete_MSE_SOURCE_controls=dict(controls,
        complete_reference_profile_controls=dict(profile, complete_results=results)))


def mse_profile_projection_controls(S, spec):
    """Only explicit NON_NATIVE models of the three complete source-bound profile cases."""
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_profile_projection_controls")
    public_spec = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))
    paths = ("tests/public_tensor_training_f64_mse_main3908_v1/reference_profile.py",
             "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py")
    pins = [dict(public_spec["production_files"][path], path=path) for path in paths]
    for pin in pins:
        S.check("profile-projection-whole-producer-" + Path(pin["path"]).name,
                C.identity(C.source_file(pin)) == C.pin(pin, C.E.MAX_FILE_BYTES))
    seed = json.loads("{\"schema\":\"heptatorch.f64-mse.profile-controls.v1\",\"classification\":\"NON_NATIVE_EXACT_WRAPPER_WITH_FAKE_TORCH\",\"actual_Torch\":false,\"actual_native\":false,\"model_cases\":14,\"all_passed\":true,\"complete_results\":[{\"name\":\"old-wrapper-rejects-original-custody-avx2\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"new-wrapper-accepts-exact-original-custody-avx2\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"missing-original-environment\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"other-capability-override\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"original-provenance-failed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"missing-one-original-check\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"integer-check-not-bool\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"public-capability-changed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"private-capability-changed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"wrong-fixed-git\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"whole-incomplete-observer-return-retained\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"reference profile restoration failed; complete retained result is required\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":{\"complete\":true,\"complete_observations\":[{\"ordinal\":0},{\"ordinal\":1},{\"ordinal\":2},{\"ordinal\":3},{\"ordinal\":4},{\"ordinal\":5},{\"ordinal\":6},{\"ordinal\":7},{\"ordinal\":8},{\"ordinal\":9},{\"ordinal\":10},{\"ordinal\":11},{\"ordinal\":12},{\"ordinal\":13},{\"ordinal\":14},{\"ordinal\":15},{\"ordinal\":16},{\"ordinal\":17},{\"ordinal\":18},{\"ordinal\":19},{\"ordinal\":20}],\"complete_parent_environment_provenance\":{\"checks\":{\"direct_url_archive_sha256_matches\":true,\"direct_url_matches\":true,\"distribution_version_matches\":true,\"git_matches_oracle_build_pin\":true,\"pip_report_archive_sha256_matches\":true,\"pip_report_requested\":true,\"pip_report_url_matches\":true,\"pip_report_version_matches\":true,\"platform_matches\":true,\"python_matches\":true,\"version_backend_matches\":true},\"status\":\"PASS\"},\"complete_population\":{\"NON_NATIVE_POPULATION\":true},\"num_threads\":1,\"torch_git_version\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\"},\"complete_primary\":{\"complete_traceback\":\"RuntimeError: reference profile restoration failed; complete retained result is required\\n\",\"message\":\"reference profile restoration failed; complete retained result is required\",\"type\":\"RuntimeError\"},\"defaults_restored\":false,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_DTYPE_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"default-dtype\"},{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_THREAD_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"threads\"}],\"status\":\"FAILED_REFERENCE_PROFILE_RESTORATION\"},\"complete_return\":null,\"expected\":\"REFUSE\",\"name\":\"successful-observation-restoration-failure\",\"original_throw_identity_preserved\":false,\"passed\":true},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":null,\"complete_primary\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 56, in collect_profiled_reference\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 68, in observe\\n    raise sentinel\\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\\n\",\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"defaults_restored\":true,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[],\"status\":\"FAILED_REFERENCE_PROFILE\"},\"complete_return\":null,\"expected\":\"ORIGINAL_THROW\",\"name\":\"original-observer-throw-restores-defaults\",\"original_throw_identity_preserved\":true,\"passed\":true},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":null,\"complete_primary\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 56, in collect_profiled_reference\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 68, in observe\\n    raise sentinel\\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\\nreference restoration also failed: {'stage': 'default-dtype', 'complete_error': {'type': 'RuntimeError', 'message': 'NON_NATIVE_RESTORE_DTYPE_FAILURE', 'complete_traceback': 'Traceback (most recent call last):\\\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\\\n'}}\\nreference restoration also failed: {'stage': 'threads', 'complete_error': {'type': 'RuntimeError', 'message': 'NON_NATIVE_RESTORE_THREAD_FAILURE', 'complete_traceback': 'Traceback (most recent call last):\\\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\\\n'}}\\n\",\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"defaults_restored\":false,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_DTYPE_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"default-dtype\"},{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_THREAD_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"threads\"}],\"status\":\"FAILED_REFERENCE_PROFILE_RESTORATION\"},\"complete_return\":null,\"expected\":\"ORIGINAL_THROW\",\"name\":\"original-throw-before-two-restoration-failures\",\"original_throw_identity_preserved\":true,\"passed\":true}]}")
    original_root = "/home/runner/work/HeptaTorch/HeptaTorch"
    current_root = original_root + "/.optimizer"
    def fixed_notes(secondary):
        # Original profile.py insertion order; JSON sort_keys order is not repr order.
        return "".join("reference restoration also failed: " + repr(dict(
            stage=row["stage"], complete_error=dict(type=row["complete_error"]["type"],
                message=row["complete_error"]["message"],
                complete_traceback=row["complete_error"]["complete_traceback"]))) + "\n"
            for row in secondary)
    def record(value, index):
        return value["complete_MSE_SOURCE_controls"]["complete_reference_profile_controls"][
            "complete_results"][index]["complete_retained"]
    def trace(value, index=13, secondary=None):
        retained = record(value, index)
        return retained["complete_primary"] if secondary is None else retained["secondary"][secondary]["complete_error"]
    def repair_notes(value):
        retained = record(value, 13)
        body = retained["complete_primary"]["complete_traceback"].split(
            "reference restoration also failed: ", 1)[0]
        retained["complete_primary"]["complete_traceback"] = body + fixed_notes(retained["secondary"])
    def model(root):
        rows = {}
        for pin in [spec["dependencies"]["interface_contract"],
                    spec["dependencies"]["public_joint_runner"]] + pins:
            raw = C.source_file(pin)
            physical = (C.ROOT / pin["path"]).stat()
            name = root + "/" + pin["path"]
            rows[name] = dict(path=name, identity=C.pair(C.identity(raw)),
                physical={key: getattr(physical, key) for key in C.FIELDS})
        profile = clone(seed)
        for index in (11, 12, 13):
            retained = profile["complete_results"][index]["complete_retained"]
            primary_body = retained["complete_primary"]["complete_traceback"]
            if index == 13:
                tail = fixed_notes(retained["secondary"])
                C.need(primary_body.endswith(tail), "FIXTURE_ORIGINAL_COMPLETE_NOTE_ASSOCIATION")
                primary_body = primary_body[:-len(tail)]
            for row in retained["secondary"]:
                error = row["complete_error"]
                error["complete_traceback"] = error["complete_traceback"].replace(
                    '  File "' + original_root + '/', '  File "' + root + '/')
            if index in (12, 13):
                primary_body = primary_body.replace(
                    '  File "' + original_root + '/', '  File "' + root + '/')
                retained["complete_primary"]["complete_traceback"] = primary_body + (
                    fixed_notes(retained["secondary"]) if index == 13 else "")
        return dict(schema="heptatorch.training-unified.public-source-interface.v1",
            status="PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY",
            actual_Python_SOURCE=True, candidate_source=C.SOURCE,
            actual_native=False, actual_Torch=False, actual_compiler=False,
            actual_Owner_started=False, native_image=None, full_Optimizer_qualified=False,
            full_Module_qualified=False, full_training_qualified=False,
            family_process_isolation=True, old_image_qualification_transferred=False,
            source_contract=C.pair(spec["dependencies"]["interface_contract"]),
            complete_inputs=rows, complete_inputs_after=clone(rows),
            complete_MSE_SOURCE_controls=dict(complete_reference_profile_controls=profile),
            other_source_text="opaque unchanged text: " + original_root)
    prior, fresh = model(original_root), model(current_root)
    prior_raw, fresh_raw = C.encode(prior), C.encode(fresh)
    result = R.compare_public(prior_raw, fresh_raw, spec)
    projected, bound = R.public_projection(prior, spec)
    expected = model("<repository>")
    expected_profile = expected["complete_MSE_SOURCE_controls"]
    S.check("all-three-profile-cases-include-exact-two-ordered-notes",
        projected["complete_MSE_SOURCE_controls"] == expected_profile
        and projected["other_source_text"] == prior["other_source_text"]
        and C.encode(prior) == prior_raw and C.encode(fresh) == fresh_raw)
    S.check("original-case13-note-suffix-recreated-before-projection",
        trace(prior)["complete_traceback"].endswith(fixed_notes(record(prior, 13)["secondary"]))
        and trace(projected)["complete_traceback"].endswith(
            fixed_notes(record(projected, 13)["secondary"])))
    mutations = [
        ("secondary-stage-order", lambda v: record(v, 13)["secondary"].reverse()),
        ("missing-secondary", lambda v: record(v, 13)["secondary"].pop()),
        ("secondary-message-with-original-note", lambda v: trace(v, secondary=0).update(message="CHANGED")),
        ("missing-primary-note", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].split("reference restoration also failed: ", 1)[0])),
        ("changed-note-order", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].split("reference restoration also failed: ", 1)[0]
                + fixed_notes(list(reversed(record(v, 13)["secondary"]))))),
        ("changed-note-repr-key-order", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].replace(
                "{'stage': 'default-dtype', 'complete_error': {",
                "{'complete_error': 'default-dtype', 'stage': {", 1))),
        ("wrong-fixed-case-name", lambda v: v["complete_MSE_SOURCE_controls"][
            "complete_reference_profile_controls"]["complete_results"][13].update(name="OTHER")),
        ("wrong-fixed-model-count", lambda v: v["complete_MSE_SOURCE_controls"][
            "complete_reference_profile_controls"].update(model_cases=13)),
        ("ordinary-text-unchanged", lambda v: v.update(other_source_text="opaque unchanged text: " + current_root)),
        ("missing-producer", lambda v: (v["complete_inputs"].pop(current_root + "/" + paths[0]),
            v["complete_inputs_after"].pop(current_root + "/" + paths[0])))]
    for label, mutate in mutations:
        altered = clone(fresh); mutate(altered)
        S.refuses("mse-profile-" + label,
                  lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    changes = [
        ("line", "line 41", "line 42"),
        ("function", "in set_default_dtype", "in different_function"),
        ("source-code", '    raise RuntimeError("NON_NATIVE_RESTORE_DTYPE_FAILURE")',
                        '    raise ValueError("NON_NATIVE_RESTORE_DTYPE_FAILURE")'),
        ("source-file", paths[1], "other/source.py"),
        ("foreign-prefix", current_root + "/", "/FOREIGN/"),
        ("prefix-lookalike", current_root + "/", current_root + "-other/"),
        ("already-projected", current_root + "/", "<repository>/"),
        ("exception-message", "RuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE", "RuntimeError: changed")]
    for label, before, after in changes:
        altered = clone(fresh)
        error = trace(altered, secondary=0)
        C.need(before in error["complete_traceback"], "MODEL_HAS_EXACT_TRACEBACK_TOKEN")
        error["complete_traceback"] = error["complete_traceback"].replace(before, after, 1)
        repair_notes(altered)
        S.refuses("mse-profile-trace-" + label,
                  lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    for label, suffix in (
            ("file", '\n  File "{root}/' + paths[1] + '", line 999, in message_not_a_frame\n'),
            ("traceback", '\nTraceback (most recent call last):\n  File "{root}/'
                + paths[1] + '", line 999, in message_not_a_frame\n')):
        left, right = clone(prior), clone(fresh)
        trace(left, secondary=0)["complete_traceback"] += suffix.replace("{root}", original_root)
        trace(right, secondary=0)["complete_traceback"] += suffix.replace("{root}", current_root)
        repair_notes(left); repair_notes(right)
        S.refuses("mse-profile-note-message-lookalike-" + label,
                  lambda left=left, right=right: R.compare_public(C.encode(left), C.encode(right), spec))
        trace(right, secondary=0)["complete_traceback"] = trace(right, secondary=0)["complete_traceback"].replace(
            suffix.replace("{root}", current_root), suffix.replace("{root}", original_root))
        repair_notes(right)
        S.check("mse-profile-note-opaque-tail-preserved-" + label,
            R.compare_public(C.encode(left), C.encode(right), spec)[
                "original_physical_fields_retained_in_both_whole_reports"])
    wrong_bound = dict(bound)
    wrong_bound[paths[0]] = dict(bound[paths[0]], sha256="0" * 64)
    S.refuses("mse-profile-exact-producer-identity",
        lambda: R.mse_profile_traceback(trace(prior, 12)["complete_traceback"],
                                        original_root, wrong_bound, "original"))
    return dict(classification="EXPLICIT_NON_NATIVE_COMPLETE_PROFILE_TRACE_MODELS",
        whole_prior_model=C.identity(prior_raw), whole_current_model=C.identity(fresh_raw),
        complete_actual_affected_case_seeds=seed["complete_results"][11:],
        complete_projection=projected["complete_MSE_SOURCE_controls"],
        complete_comparison=result, actual_fresh_report_received=False,
        actual_native=False, actual_Torch=False)


def preparation_return_controls(S, spec):
    """Execute the exact return expression and both real unpacking targets, not validator stubs."""
    reports_raw = C.source_file(spec["local_inputs"]["reports.py"])
    activate_raw = C.source_file(spec["local_inputs"]["activate.py"])
    report_tree, entry_tree = ast.parse(reports_raw), ast.parse(activate_raw)
    functions = [node for node in report_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "preparation_report"]
    C.need(len(functions) == 1, "ONE_ACTUAL_PREPARATION_REPORT_FUNCTION")
    returns = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Return)]
    C.need(len(returns) == 1, "ONE_ACTUAL_PREPARATION_RETURN_EXPRESSION")
    callers = []
    for role, tree, name in (("admit", report_tree, "apply_original_native_gate"),
                             ("consume", entry_tree, "consume")):
        enclosing = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        C.need(len(enclosing) == 1, "ONE_ACTUAL_PREPARATION_CALLER_" + role)
        selected = []
        for node in ast.walk(enclosing[0]):
            if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
                continue
            function = node.value.func
            called = (function.id if isinstance(function, ast.Name)
                      else function.attr if isinstance(function, ast.Attribute) else None)
            if called == "preparation_report":
                selected.append(node)
        C.need(len(selected) == 1 and len(selected[0].targets) == 1
               and isinstance(selected[0].targets[0], ast.Tuple)
               and len(selected[0].targets[0].elts) == 2, "EXACT_TWO_VALUE_PREPARATION_CALLER_" + role)
        callers.append((role, selected[0]))
    body = ast.parse("def extracted_return(value, normalized):\n    pass\n").body[0]
    body.body = [copy.deepcopy(returns[0])]
    def execute(selected_return, assignment, value, normalized):
        derived = copy.deepcopy(body)
        derived.body = [copy.deepcopy(selected_return)]
        call = copy.deepcopy(assignment)
        # Preserve the complete actual target; arguments are explicit model objects.
        call.value = ast.Call(func=ast.Name(id="extracted_return", ctx=ast.Load()),
            args=[ast.Name(id="value", ctx=ast.Load()), ast.Name(id="normalized", ctx=ast.Load())],
            keywords=[])
        tree = ast.fix_missing_locations(ast.Module(body=[derived, call], type_ignores=[]))
        scope = dict(value=value, normalized=normalized)
        exec(compile(tree, "<actual-preparation-return-and-unpacking>", "exec",
                     dont_inherit=True, optimize=0), scope, scope)
        return [scope[node.id] for node in assignment.targets[0].elts]
    names = ["actual_Torch","actual_compiler","actual_linker","actual_native","all_three_source_inverse_layers_completed","complete_Owner_probe_inverse","complete_current_source_reconstruction","complete_immediate_component_inverse","complete_inputs","complete_inputs_after","complete_original_source_summary","complete_parent3963_source_report","complete_qualification_facts","complete_source_facts","native_image","old_image_qualification_transferred","original_Owner_unchanged","original_compiler_bounds_preserved","original_source_check","packing_strategy","qualification_calls","schema","source","source_calls","status"]
    C.need(len(names) == 25 and len(set(names)) == 25, "ACTUAL_FAILURE_REPORT_HAS_TWENTY_FIVE_KEYS")
    value = {key: "EXPLICIT_NON_NATIVE_" + str(index) for index, key in enumerate(names)}
    normalized = {"repository/explicit-model.py": {"bytes": 1, "sha256": "0" * 64}}
    old_return = ast.parse("def original_return(value):\n    return value\n").body[0].body[0]
    for role, assignment in callers:
        actual = execute(returns[0], assignment, value, normalized)
        S.check("complete-preparation-return-pair-" + role,
                actual[0] is value and actual[1] is normalized)
        S.refuses("original-twenty-five-key-dict-unpacking-reproducer-" + role,
                  lambda assignment=assignment: execute(old_return, assignment, value, normalized))
        two_keys = {"first-key": "EXPLICIT_NON_NATIVE_ONE", "second-key": "EXPLICIT_NON_NATIVE_TWO"}
        silent = execute(old_return, assignment, two_keys, normalized)
        S.check("two-key-dict-does-not-equal-required-object-protocol-" + role,
                silent == ["first-key", "second-key"]
                and all(item is not two_keys and item is not normalized for item in silent))
    return dict(classification="EXPLICIT_NON_NATIVE_ACTUAL_RETURN_EXPRESSION_AND_CALL_TARGETS",
        reports_source=C.identity(reports_raw), entry_source=C.identity(activate_raw),
        complete_actual_return_AST=ast.dump(returns[0], include_attributes=False),
        complete_actual_caller_assignments=[
            dict(role=role, complete_AST=ast.dump(node, include_attributes=False)) for role, node in callers],
        original_failure_report_key_population=names, complete_validator_predicates_executed=False,
        actual_source_report_revalidation=False, actual_native=False, actual_Torch=False)


