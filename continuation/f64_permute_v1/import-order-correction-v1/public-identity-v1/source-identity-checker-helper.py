def source_import_order_identity_inverse(inputs, public, packet, core, after, row):
    """Reverse the one fixed SPEC identity change before the unchanged producer and permute proofs."""
    import json
    expected_pin = json.loads(r'''{"path":"continuation/f64_permute_v1/import-order-correction-v1/public-identity-v1/complete-runtime-source-identity-component.json","blob_sha":"e9d169cb257b3651fb0650e6c9f15a4054874f31","bytes":327228,"sha256":"889b6d88e3abd997b71bb3226f7b8da6b0b2ebea2dd6e316ab2ce36d17839bd6"}''')
    expected_before = json.loads(r'''{"blob_sha":"49f9113ece098da52cabaa15c5c8dd61de3b093d","bytes":123475,"sha256":"09527f7bc985d8b6b9ca862d332d9bbbe98c4249f10a82845e030c474c1438b2"}''')
    expected_spec_before = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"93edd16cd314cc5ddd1fd4d71d70bb9171f11e81","bytes":28872,"sha256":"12b94899a3ae81d9df9bc7a5059c3efd00447092d12849ffc0bdd8094272da44"}''')
    expected_source = json.loads(r'''{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"}''')
    expected_snapshot = "a24b1caec67232f57cc04624359bfe0aac4e1707"
    field = "source_import_order_identity_component"
    method = "permute-functional-then-literal-then-owner-event-retention-then-source-identity"
    C.need(public.get(field) == packet.get(field) == core.get(field) == row.get(field) == expected_pin
           and public["basis_files"].get(expected_pin["path"]) == expected_pin,
           "one fixed complete source identity component across every declaration")
    C.need(row["role"] == "runtime" and row["method"] == method
           and row["after"]["path"] == row["before"]["path"] == PUBLIC + "/package/heptatorch/tensors.py",
           "only the explicitly declared Runtime SPEC identity tail")
    component = C.decode(read(inputs, expected_pin))
    C.need(component["schema"] == "heptatorch.public.runtime.source-import-order-identity-component.v1"
           and component["canonical_parent_commit"] == "6db683cf0d09b29b0ae16fd56ebdf4c7956c7868"
           and component["SOURCE_snapshot"] == expected_snapshot
           and component["source_after"] == expected_source == public["source_contract"]
           and component["native_after"] == public["native_contract"]
           and component["map_after"] == public["source_native_consumer_map"]
           and component["before"] == expected_before
           and component["spec_before"] == expected_spec_before
           and component["actual_CPython"] is False and component["actual_native"] is False
           and component["actual_Torch"] is False and component["qualification"] is False,
           "exact source snapshot and immutable pure identity component")
    spec_pin = public["installed_package"]["heptatorch/profiles/training-source-spec.json"]
    C.need(component["spec_after"] == spec_pin
           and component["after"] == {k:row["after"][k] for k in ("blob_sha","bytes","sha256")},
           "complete current Runtime and installed specification identities")
    def exact(text, pin, label):
        C.need(type(text) is str and C.identity(text.encode("utf-8")) == pair(pin)
               and git_identity(text.encode("utf-8")) == pin["blob_sha"],
               "complete fixed identity bytes: " + label)
    parent = component["complete_before"]
    exact(parent, expected_before, "original event-retaining Runtime")
    exact(after, component["after"], "current Runtime")
    C.need(component["complete_after"] == after, "whole current Runtime equals fixed component")
    old_spec_raw, new_spec_raw = component["complete_spec_before"], component["complete_spec_after"]
    exact(old_spec_raw, expected_spec_before, "original installed specification")
    exact(new_spec_raw, spec_pin, "current installed specification")
    C.need(read(inputs, spec_pin) == new_spec_raw.encode("utf-8"),
           "current complete specification is physically read")
    old_spec, new_spec = C.decode(old_spec_raw.encode("utf-8")), C.decode(new_spec_raw.encode("utf-8"))
    expected_paths = [
        ["native_contract_template", "identity"],
        ["complete_lowlevel_interface"],
        ["publication", "own_MSE_source_contract"],
        ["publication", "view44_SOURCE", "complete_interface"],
        ["publication", "view44_SOURCE", "source_interface"]]
    expected_values = [pair(public["native_template"]), public["source_native_consumer_map"],
        public["source_contract"], public["source_native_consumer_map"], public["complete_lowlevel_interface"]]
    edits = component["complete_spec_field_edits"]
    C.need(type(edits) is list and [e["path"] for e in edits] == expected_paths
           and old_spec["source"] == new_spec["source"] == component["unchanged_source"]
               == public["candidate_source"],
           "only five fixed specification identity fields and unchanged HIA source")
    json_text = lambda value: json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    C.need(json_text(old_spec) == old_spec_raw, "whole original specification writer")
    value = C.decode(old_spec_raw.encode("utf-8"))
    for edit, wanted in zip(edits, expected_values):
        parent_value = value
        for key in edit["path"][:-1]:
            C.need(type(parent_value) is dict and key in parent_value, "existing specification parent")
            parent_value = parent_value[key]
        key = edit["path"][-1]
        C.need(type(parent_value) is dict and key in parent_value
               and parent_value[key] == edit["before"] and edit["after"] == wanted,
               "exact specification identity before and current binding")
        parent_value[key] = edit["after"]
    C.need(json_text(value) == new_spec_raw, "complete specification forward with no other changes")
    for edit in reversed(edits):
        parent_value = value
        for key in edit["path"][:-1]:
            parent_value = parent_value[key]
        key = edit["path"][-1]
        C.need(parent_value[key] == edit["after"], "exact specification inverse after")
        parent_value[key] = edit["before"]
    C.need(json_text(value) == old_spec_raw, "whole specification identity inverse")
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    old, new = "_SPEC = " + compact(pair(expected_spec_before)), "_SPEC = " + compact(pair(spec_pin))
    literal = component["unique_literal_edits"]
    offset = parent.encode("utf-8").find(old.encode("utf-8"))
    C.need(literal == [dict(before=old, after=new, occurrences=1, source_byte_offset=offset)]
           and type(literal[0]["occurrences"]) is int and type(literal[0]["source_byte_offset"]) is int
           and offset >= 0 and parent.count(old) == 1 and after.count(new) == 1
           and parent.replace(old, new, 1) == after and after.replace(new, old, 1) == parent,
           "only one precise SPEC constant update; additional method or SPEC edits are rejected")
    parent_row = dict(row)
    parent_row.pop(field)
    parent_row["method"] = "permute-functional-then-literal-then-owner-event-retention"
    parent_row["after"] = dict(path=row["after"]["path"], complete_utf8=parent, **expected_before)
    # Restore only the fixed SPEC declaration for the five-edit historical inverse.
    parent_public = dict(public)
    parent_public["installed_package"] = dict(public["installed_package"])
    parent_public["installed_package"]["heptatorch/profiles/training-source-spec.json"] = expected_spec_before
    spec_key = "heptatorch/profiles/training-source-spec.json"
    C.need({k:v for k,v in parent_public.items() if k != "installed_package"}
               == {k:v for k,v in public.items() if k != "installed_package"}
           and dict(parent_public["installed_package"], **{spec_key:spec_pin}) == public["installed_package"]
           and parent_public["installed_package"][spec_key] == expected_spec_before,
           "historical inverse view restores exactly the fixed original SPEC identity and nothing else")
    return parent, parent_row, parent_public


