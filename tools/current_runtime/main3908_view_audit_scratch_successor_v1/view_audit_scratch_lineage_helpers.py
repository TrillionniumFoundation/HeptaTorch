def restore_view_audit_scratch_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED
         and component["view_audit_scratch_revision"] == VIEW_AUDIT_SCRATCH_COMPONENT_REVISION,
         "entire exact fourteen-function placement and fixed view_audit_scratch revision")
    restored = decode(encode_insertion(component))
    need(len(restored["replacements"]) == 14
         and [row["name"] for row in restored["replacements"][13:]] == VIEW_AUDIT_SCRATCH_NAMES
         and len(restored["moves"]) == 7 and restored["additions"] == [],
         "one exact appended body with all seven original moves and zero additions")
    restored["replacements"] = restored["replacements"][:13]
    for name in VIEW_AUDIT_SCRATCH_NAMES:
        del restored["body_map"][name]
    del restored["view_audit_scratch_revision"]
    need(identity(encode(restored)) == VIEW_AUDIT_SCRATCH_PARENT_COMPONENT_NORMALIZED
         and full_identity(encode_insertion(restored)) == VIEW_AUDIT_SCRATCH_RESTORE["parent_component"],
         "entire original R7 placement raw bytes and complete identity restored")
    return restored


def validate_view_audit_scratch_sources(component, authored_raw):
    restore_view_audit_scratch_placement(component)
    authored = decode(whole(authored_raw,VIEW_AUDIT_SCRATCH_AUTHORED,"whole authored view_audit_scratch component"))
    need(authored["schema"] == "heptatorch.view-audit-scratch-order.function-component.v1"
         and authored["status"] == "SOURCE_CANDIDATE_UNQUALIFIED"
         and authored["actual_compiler"] is False and authored["actual_native"] is False
         and authored["actual_CPython"] is False
         and authored["complete_additions"] == [] and authored["complete_moves"] == []
         and [row["name"] for row in authored["complete_replacements"]] == VIEW_AUDIT_SCRATCH_NAMES
         and VIEW_AUDIT_SCRATCH_NAMES == ["halfclone2806_global_dtype_audit"]
         and authored["new_imports"] == VIEW_AUDIT_SCRATCH_COMPONENT_REVISION["required_external_declarations"] == []
         and authored["call_delta"] == 0 and authored["core_definition_delta"] == 0,
         "one exact audit phase-order body and existing audit declaration, without new function or declaration")
    rows = {row["name"]:row for row in component["replacements"]}
    parent_units = {row["name"]:row for row in VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]}
    for original in authored["complete_replacements"]:
        name = original["name"]
        row = rows[name]
        need(path_pin(original["source"]) == path_pin(parent_units[row["unit"]])
             and row["before"] == original["complete_before"]
             and row["after"] == original["complete_after"]
             and row["source_range"] == [original["range"]["start"],original["range"]["end"]]
             and pin_identity(row["before_identity"]) == pin_identity(original["before_identity"])
             and pin_identity(row["after_identity"]) == pin_identity(original["after_identity"])
             and [(e["before"],e["after"]) for e in row["edits"]]
                 == [(e["before"],e["after"]) for e in original["edits"]],
             "every full authored before/after, provider, original range and complete edit")
        exact_edits(ascii_body(row["before"],name),ascii_body(row["after"],name),row["edits"],name)
    need(authored["basis"]["source_contract"] == VIEW_AUDIT_SCRATCH_COMPONENT_REVISION["parent_source_contract"]
         and authored["basis"]["source_publication"]
             == VIEW_AUDIT_SCRATCH_COMPONENT_REVISION["parent_source_publication"]
         and VIEW_AUDIT_SCRATCH_COMPONENT_REVISION["already_declared_audit"] == "to_view_audit",
         "exact real R7 source basis and already declared audit ABI")
    return True


def restore_view_audit_scratch_plan(plan):
    need(full_identity(encode_insertion(plan)) == BINDING["current_plan"]
         and plan["source"] == BINDING["current_source"]
         and plan["view_audit_scratch_revision"] == VIEW_AUDIT_SCRATCH_REVISION,
         "complete bound successor plan before exact R7 restoration")
    old = decode(encode_insertion(plan))
    rows = {row["name"]:row for row in old["unit_roster"]}
    order = [row["name"] for row in VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]]
    need(len(rows) == len(old["unit_roster"]) == 64
         and list(rows) == order == old["original_physical_unit_order"],
         "all64 actual units retain the complete R7 module order")
    for row in VIEW_AUDIT_SCRATCH_RESTORE["old_changed_unit_rows"]:
        rows[row["name"]] = decode(encode_insertion(row))
    old["unit_roster"] = [rows[name] for name in order]
    for current, previous in (
        ("source","parent_source"),
        ("source_interface","old_source_interface"),
        ("canonical_component","old_component"),
        ("complete_counts","old_complete_counts"),
        ("qualification_calls","old_qualification_calls"),
        ("whole_current_topological_function_order","old_topological_order"),
    ):
        old[current] = decode(encode_insertion(VIEW_AUDIT_SCRATCH_RESTORE[previous]))
    del old["view_audit_scratch_revision"]
    need(full_identity(encode_insertion(old)) == VIEW_AUDIT_SCRATCH_RESTORE["parent_plan"],
         "complete original R7 plan byte-for-byte and all three identities")
    return old


def view_audit_scratch_parent_inverse(component,current,plan,new_units,builder):
    previous_component = restore_view_audit_scratch_placement(component)
    previous_plan = restore_view_audit_scratch_plan(plan)
    need(full_identity(encode_insertion(previous_component)) == VIEW_AUDIT_SCRATCH_RESTORE["parent_component"]
         and list(current["definitions"]) == plan["whole_current_aggregate_definition_order"]
             == previous_plan["whole_current_aggregate_definition_order"],
         "entire fixed R7 placement and unchanged complete aggregate order")
    parent_bodies = dict(current["definitions"])
    for row in component["replacements"][13:]:
        name = row["name"]
        need(parent_bodies[name] == ascii_body(row["after"],name),
             "entire actual current view_audit_scratch function")
        parent_bodies[name] = ascii_body(row["before"],name)
    raw = HEADER + b"".join(parent_bodies.values())
    need(full_identity(raw) == VIEW_AUDIT_SCRATCH_RESTORE["parent_source"],
         "entire R7 aggregate restored from all actual current bodies")
    previous = builder.parse_source(raw)
    changed = set(VIEW_AUDIT_SCRATCH_RESTORE["current_changed_units"])
    envelopes = {row["name"]:row for row in VIEW_AUDIT_SCRATCH_RESTORE["old_unit_envelopes"]}
    need(len(changed) == len(envelopes) == 1 and set(envelopes) == changed
         and set(new_units) == {p["name"] for p in VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]},
         "all64 current units and exactly one complete old envelope")
    previous_units, rows = {}, []
    for pin in VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]:
        name = pin["name"]
        current_unit = new_units[name]
        whole(current_unit["raw"],current_unit["pin"],"whole new unit before R7 inverse "+name)
        if name in changed:
            envelope = envelopes[name]
            prefix = ascii_body(envelope["prefix"],name+"/complete original envelope")
            unit_raw = prefix + b"".join(parent_bodies[n] for n in envelope["definition_order"])
            parsed = builder.parse_source(unit_raw,unit=True)
            need(list(parsed["definitions"]) == envelope["definition_order"],
                 "whole original R7 dependency-first definition order")
        else:
            unit_raw, parsed, prefix = current_unit["raw"],current_unit["parsed"],current_unit["prefix"]
        whole(unit_raw,pin,"entire restored R7 physical unit "+name)
        previous_units[name] = dict(pin=pin,raw=unit_raw,parsed=parsed,prefix=prefix)
        rows.append(dict(name=name,before=full_identity(unit_raw),
            after=full_identity(current_unit["raw"]),whole_inverse=True,
            whole_unchanged=unit_raw == current_unit["raw"]))
    need(len(rows) == 64 and sum(row["whole_unchanged"] for row in rows) == 63
         and {row["name"] for row in rows if not row["whole_unchanged"]} == changed,
         "exact one changed and sixty-three whole unchanged R7 units")
    for row in previous_plan["unit_roster"]:
        restored = previous_units[row["name"]]
        need(row["source"] == restored["pin"]
             and row["definition_order"] == list(restored["parsed"]["definitions"]),
             "every actual restored R7 plan pin and full definition order")
    proof = dict(schema="heptatorch.mse4005.view_audit_scratch-current-parent-whole-inverse.v1",
        parent_contract=VIEW_AUDIT_SCRATCH_RESTORE["parent_contract"],
        parent_source=VIEW_AUDIT_SCRATCH_RESTORE["parent_source"],
        parent_plan=VIEW_AUDIT_SCRATCH_RESTORE["parent_plan"],
        parent_component=VIEW_AUDIT_SCRATCH_RESTORE["parent_component"],
        current_source=BINDING["current_source"],current_plan=BINDING["current_plan"],
        complete_units=rows,whole_unchanged_units=63,replacements=1,exact_edits=2,
        new_functions=0,new_moves=0,whole_aggregate_inverse=True,
        whole_plan_inverse=True,whole_component_inverse=True,
        actual_native=False,actual_Torch=False)
    return previous,previous_plan,previous_units,proof


def validate_view_audit_scratch_inverse(value,binding):
    need(value["schema"] == "heptatorch.mse4005.view_audit_scratch-current-parent-whole-inverse.v1"
         and value["parent_contract"] == VIEW_AUDIT_SCRATCH_RESTORE["parent_contract"]
         and value["parent_source"] == VIEW_AUDIT_SCRATCH_RESTORE["parent_source"]
         and value["parent_plan"] == VIEW_AUDIT_SCRATCH_RESTORE["parent_plan"]
         and value["parent_component"] == VIEW_AUDIT_SCRATCH_RESTORE["parent_component"]
         and value["current_source"] == binding["current_source"]
         and value["current_plan"] == binding["current_plan"]
         and value["whole_unchanged_units"] == 63
         and value["replacements"] == 1 and value["exact_edits"] == 2
         and value["new_functions"] == value["new_moves"] == 0
         and value["whole_aggregate_inverse"] is True
         and value["whole_plan_inverse"] is True
         and value["whole_component_inverse"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire original R7 inverse proof, without qualification transfer")
    rows = value["complete_units"]
    current = {p["name"]:p for p in binding["current_units"]}
    need(len(rows) == len(current) == len(binding["current_units"]) == 64
         and [row["name"] for row in rows] == [p["name"] for p in VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]]
         and sum(row["whole_unchanged"] for row in rows) == 63,
         "complete64 exact R7 inverse report rows")
    for row,old in zip(rows,VIEW_AUDIT_SCRATCH_RESTORE["parent_units"]):
        new = current[old["name"]]
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "every complete R7 and new whole-unit identity")
    return True


