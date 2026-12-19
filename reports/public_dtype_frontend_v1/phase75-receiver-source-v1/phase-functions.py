def phase_scope(contract):
    phase = contract["phase"]
    return dict(phase_id=phase["id"], original_selected_count=phase["original_selected_count"],
        original_selected_bytes=phase["original_selected_bytes"],
        phase_selected_count=phase["phase_selected_count"],
        phase_selected_bytes=phase["phase_selected_bytes"],
        complete_deferred_original_scope=phase["complete_deferred_original_scope"],
        deferred_original_members_received=False, all_original_77_members_received=False,
        original_selection_limit_failure_preserved=True,
        prior_receiver=phase["prior_receiver"], original_manifest=phase["manifest_identity"],
        manifest_bytes_reemitted=False, public_dtype_qualified=False)


def selected_phase_names(contract, members, output):
    phase = contract["phase"]
    selected = set(contract["source_pins"]) | set(contract["required_members"])
    for name, row in members.items():
        if row["kind"] != "file":
            continue
        if name.startswith(contract["frontend_prefix"]) or any(
                name.startswith(prefix) for prefix in contract["archived_source_prefixes"]):
            selected.add(name)
    need(all(name in members and members[name]["kind"] == "file" for name in selected),
         "all original selected source and application members remain present")
    complete = {name: dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
                for name in sorted(selected)}
    prior_raw, _ = stable(HERE / "prior-selection-reproduction.json",
                          phase["prior_selection_identity"])
    prior = json.loads(prior_raw)
    recorded = {row["path"]: dict(bytes=row["size"], sha256=row["sha256"])
                for row in prior["complete_selected_file_rows"]}
    need(prior["status"] == "COMPLETE_ORIGINAL_MANIFEST_SELECTION_LIMIT_FAILURE_REPRODUCED"
         and prior["manifest_identity"] == phase["manifest_identity"]
         and len(prior["complete_selected_file_rows"]) == len(recorded)
         and complete == recorded == phase["complete_original_scope"]
         and len(complete) == prior["selected_count"] == phase["original_selected_count"] == 77
         and sum(row["bytes"] for row in complete.values())
             == prior["selected_bytes"] == phase["original_selected_bytes"] == 78922870,
         "the entire exact original 77-file scope and original failure evidence")
    limit = contract["limits"]
    predicates = dict(file_count=len(selected) <= limit["maximum_export_files"],
        individual_size=all(members[name]["size"] <= limit["maximum_selected_member_bytes"]
                            for name in selected),
        total_size=sum(members[name]["size"] for name in selected)
                   <= limit["maximum_selected_total_bytes"])
    need(predicates == dict(file_count=True, individual_size=False, total_size=False)
         and predicates == prior["original_predicates"],
         "the original unchanged 77-file predicate still refuses this exact scope")
    original_refusal = None
    try:
        selected_names(contract, members)
    except ValueError as error:
        need(str(error) == "fixed public dtype failure receipt: complete selected files obey "
             "the original per-file, count and total bounds",
             "only the exact original selection-size refusal is retained")
        original_refusal = str(error)
    else:
        raise ValueError("the unchanged original 77-file selection unexpectedly passed")
    deferred = phase["complete_deferred_original_scope"]
    need(len(deferred) == 2
         and all(name in complete and complete[name] == pin for name, pin in deferred.items())
         and not (set(deferred) & (set(contract["source_pins"]) | set(contract["required_members"])))
         and {name: pin for name, pin in complete.items()
              if pin["bytes"] > limit["maximum_selected_member_bytes"]} == deferred,
         "only the two complete fixed oversized successful argument journals are deferred")
    phase_members = {name: row for name, row in members.items() if name not in deferred}
    phase_selected = selected_names(contract, phase_members)
    phase_complete = {name: complete[name] for name in phase_selected}
    failed_child = phase["first_failed_child"]
    need(phase_complete == phase["complete_phase_scope"]
         and len(phase_selected) == phase["phase_selected_count"] == 75
         and sum(row["bytes"] for row in phase_complete.values())
             == phase["phase_selected_bytes"] == 6605222
         and phase_complete[failed_child["path"]] == dict(
             bytes=failed_child["bytes"], sha256=failed_child["sha256"])
         and set(phase_selected) | set(deferred) == selected
         and not set(phase_selected) & set(deferred),
         "the exact disjoint 75-plus-two partition retains the whole failed child stderr")
    report = dict(schema="heptatorch.public.dtype-child-failure-phase75-selection.v1",
        status="PASS_EXACT_PHASE75_SELECTION_WITH_ORIGINAL77_FAILURE_PRESERVED",
        complete_original_selection=complete, complete_original_predicates=predicates,
        complete_original_refusal=original_refusal,
        complete_original_manifest_rows=[members[name] for name in sorted(selected)],
        selected_original_members=phase_selected, complete_phase_selection=phase_complete,
        phase_scope=phase_scope(contract), original_limits=limit,
        original_failure_reclassified=False, original_owner_predicate_changed=False,
        archived_code_executed=False, native_reexecuted=False, public_dtype_qualified=False)
    save(output / "phase-selection.json", report)
    return phase_selected, report


def save_manifest_reference(contract, manifest_raw, cache, output):
    phase = contract["phase"]
    need(identity(manifest_raw) == phase["manifest_identity"],
         "the entire freshly received original manifest matches its previously received whole identity")
    prior_raw, _ = stable(HERE / "prior-receiver-result.json", phase["prior_host_identity"])
    prior = json.loads(prior_raw)
    prior_result = prior["complete_result"]
    prior_files = prior_result["complete_transport"]["complete_files"]
    original = [row for row in prior_files if row["path"] == "original-manifest.json"]
    parts = [row for row in prior["complete_part_storage"]
             if row["path"] == "original-manifest.json"]
    need(prior["status"] == "COMPLETE" and len(original) == 1
         and original[0]["complete_identity"] == phase["manifest_identity"]
         and parts == phase["complete_prior_manifest_parts"]
         and prior_result["profile"]["run_id"] == phase["prior_receiver"]["run_id"]
         and prior_result["profile"]["job_id"] == phase["prior_receiver"]["job_id"]
         and prior_result["profile"]["head"] == phase["prior_receiver"]["head"]
         and prior_result["profile"]["attempt"] == phase["prior_receiver"]["attempt"]
         and prior_result["original_run_failure_preserved"] is True
         and prior_result["public_dtype_qualified"] is False
         and prior_result["receiver_failure_reclassified"] is False,
         "the fixed complete earlier failure receipt and all original manifest part references")
    cursor = 0
    for ordinal, part in enumerate(parts):
        need(part["index"] == ordinal and part["start"] == cursor
             and part["end"] - part["start"] == part["raw_identity"]["bytes"]
             and 0 < part["raw_identity"]["bytes"] <= contract["limits"]["raw_part_bytes"],
             "all prior original manifest parts are ordered and contiguous")
        cursor = part["end"]
    need(cursor == phase["manifest_identity"]["bytes"],
         "the prior complete original manifest references reach exact whole EOF")
    destination = cache / "original-manifest.json"
    written = write_raw(destination, manifest_raw)
    report = dict(schema="heptatorch.public.dtype-child-failure-phase75-manifest-reference.v1",
        status="COMPLETE_FRESH_MANIFEST_WITH_FIXED_PRIOR_WHOLE_BYTE_REFERENCE",
        original_manifest=phase["manifest_identity"],
        complete_prior_manifest_parts=parts,
        prior_complete_host_receipt=phase["prior_host_receipt"],
        prior_receiver=phase["prior_receiver"],
        current_manifest=dict(path=str(destination), **written),
        fresh_entire_manifest_readback=True, fresh_entire_manifest_matches_prior_identity=True,
        complete_prior_bytes_reemitted=False, cache_is_outside_export=True,
        original_failure_reclassified=False, public_dtype_qualified=False)
    save(output / "original-manifest-reference.json", report)
    return report


