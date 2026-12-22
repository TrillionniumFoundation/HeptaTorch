def restore_parameter_reply_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED
         and component["parameter_reply_revision"] == PARAMETER_REPLY_COMPONENT_REVISION,
         "entire exact thirteen-function placement and fixed parameter_reply revision")
    restored = decode(encode_insertion(component))
    need(len(restored["replacements"]) == 13
         and [row["name"] for row in restored["replacements"][12:]] == PARAMETER_REPLY_NAMES
         and len(restored["moves"]) == 7 and restored["additions"] == [],
         "one exact appended body with all seven original moves and zero additions")
    restored["replacements"] = restored["replacements"][:12]
    for name in PARAMETER_REPLY_NAMES:
        del restored["body_map"][name]
    del restored["parameter_reply_revision"]
    need(identity(encode(restored)) == PARAMETER_REPLY_PARENT_COMPONENT_NORMALIZED
         and full_identity(encode_insertion(restored)) == PARAMETER_REPLY_RESTORE["parent_component"],
         "entire original R5 placement raw bytes and complete identity restored")
    return restored


def validate_parameter_reply_sources(component, authored_raw):
    restore_parameter_reply_placement(component)
    authored = decode(whole(authored_raw,PARAMETER_REPLY_AUTHORED,"whole authored parameter_reply component"))
    need(authored["schema"] == "heptatorch.parameter-local-reference.complete-function-component.v1"
         and authored["status"] == "SOURCE_CANDIDATE_NATIVE_PENDING"
         and authored["actual_compiler"] is False and authored["actual_native"] is False
         and authored["actual_CPython"] is False
         and authored["complete_additions"] == [] and authored["complete_moves"] == []
         and [row["name"] for row in authored["complete_replacements"]] == PARAMETER_REPLY_NAMES
         and PARAMETER_REPLY_NAMES == ["leaf_requires_grad"]
         and authored["new_imports"] == PARAMETER_REPLY_COMPONENT_REVISION["required_external_declarations"] == []
         and authored["call_delta"] == 1 and authored["core_definition_delta"] == 0,
         "one exact actual Parameter reply body and existing resolver, without new function or declaration")
    rows = {row["name"]:row for row in component["replacements"]}
    parent_units = {row["name"]:row for row in PARAMETER_REPLY_RESTORE["parent_units"]}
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
    need(authored["basis"]["source_contract"] == PARAMETER_REPLY_COMPONENT_REVISION["parent_source_contract"]
         and authored["basis"]["source_publication"]
             == PARAMETER_REPLY_COMPONENT_REVISION["parent_source_publication"]
         and PARAMETER_REPLY_COMPONENT_REVISION["already_declared_resolver"] == "resolve_handle",
         "exact real R5 source basis and already declared resolver ABI")
    return True


def restore_parameter_reply_plan(plan):
    need(full_identity(encode_insertion(plan)) == BINDING["current_plan"]
         and plan["source"] == BINDING["current_source"]
         and plan["parameter_reply_revision"] == PARAMETER_REPLY_REVISION,
         "complete bound successor plan before exact R5 restoration")
    old = decode(encode_insertion(plan))
    rows = {row["name"]:row for row in old["unit_roster"]}
    order = [row["name"] for row in PARAMETER_REPLY_RESTORE["parent_units"]]
    need(len(rows) == len(old["unit_roster"]) == 64
         and list(rows) == order == old["original_physical_unit_order"],
         "all64 actual units retain the complete R5 module order")
    for row in PARAMETER_REPLY_RESTORE["old_changed_unit_rows"]:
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
        old[current] = decode(encode_insertion(PARAMETER_REPLY_RESTORE[previous]))
    del old["parameter_reply_revision"]
    need(full_identity(encode_insertion(old)) == PARAMETER_REPLY_RESTORE["parent_plan"],
         "complete original R5 plan byte-for-byte and all three identities")
    return old


def parameter_reply_parent_inverse(component,current,plan,new_units,builder):
    previous_component = restore_parameter_reply_placement(component)
    previous_plan = restore_parameter_reply_plan(plan)
    need(full_identity(encode_insertion(previous_component)) == PARAMETER_REPLY_RESTORE["parent_component"]
         and list(current["definitions"]) == plan["whole_current_aggregate_definition_order"]
             == previous_plan["whole_current_aggregate_definition_order"],
         "entire fixed R5 placement and unchanged complete aggregate order")
    parent_bodies = dict(current["definitions"])
    for row in component["replacements"][12:]:
        name = row["name"]
        need(parent_bodies[name] == ascii_body(row["after"],name),
             "entire actual current parameter_reply function")
        parent_bodies[name] = ascii_body(row["before"],name)
    raw = HEADER + b"".join(parent_bodies.values())
    need(full_identity(raw) == PARAMETER_REPLY_RESTORE["parent_source"],
         "entire R5 aggregate restored from all actual current bodies")
    previous = builder.parse_source(raw)
    changed = set(PARAMETER_REPLY_RESTORE["current_changed_units"])
    envelopes = {row["name"]:row for row in PARAMETER_REPLY_RESTORE["old_unit_envelopes"]}
    need(len(changed) == len(envelopes) == 1 and set(envelopes) == changed
         and set(new_units) == {p["name"] for p in PARAMETER_REPLY_RESTORE["parent_units"]},
         "all64 current units and exactly one complete old envelope")
    previous_units, rows = {}, []
    for pin in PARAMETER_REPLY_RESTORE["parent_units"]:
        name = pin["name"]
        current_unit = new_units[name]
        whole(current_unit["raw"],current_unit["pin"],"whole new unit before R5 inverse "+name)
        if name in changed:
            envelope = envelopes[name]
            prefix = ascii_body(envelope["prefix"],name+"/complete original envelope")
            unit_raw = prefix + b"".join(parent_bodies[n] for n in envelope["definition_order"])
            parsed = builder.parse_source(unit_raw,unit=True)
            need(list(parsed["definitions"]) == envelope["definition_order"],
                 "whole original R5 dependency-first definition order")
        else:
            unit_raw, parsed, prefix = current_unit["raw"],current_unit["parsed"],current_unit["prefix"]
        whole(unit_raw,pin,"entire restored R5 physical unit "+name)
        previous_units[name] = dict(pin=pin,raw=unit_raw,parsed=parsed,prefix=prefix)
        rows.append(dict(name=name,before=full_identity(unit_raw),
            after=full_identity(current_unit["raw"]),whole_inverse=True,
            whole_unchanged=unit_raw == current_unit["raw"]))
    need(len(rows) == 64 and sum(row["whole_unchanged"] for row in rows) == 63
         and {row["name"] for row in rows if not row["whole_unchanged"]} == changed,
         "exact one changed and sixty-three whole unchanged R5 units")
    for row in previous_plan["unit_roster"]:
        restored = previous_units[row["name"]]
        need(row["source"] == restored["pin"]
             and row["definition_order"] == list(restored["parsed"]["definitions"]),
             "every actual restored R5 plan pin and full definition order")
    proof = dict(schema="heptatorch.mse4005.parameter_reply-current-parent-whole-inverse.v1",
        parent_contract=PARAMETER_REPLY_RESTORE["parent_contract"],
        parent_source=PARAMETER_REPLY_RESTORE["parent_source"],
        parent_plan=PARAMETER_REPLY_RESTORE["parent_plan"],
        parent_component=PARAMETER_REPLY_RESTORE["parent_component"],
        current_source=BINDING["current_source"],current_plan=BINDING["current_plan"],
        complete_units=rows,whole_unchanged_units=63,replacements=1,exact_edits=1,
        new_functions=0,new_moves=0,whole_aggregate_inverse=True,
        whole_plan_inverse=True,whole_component_inverse=True,
        actual_native=False,actual_Torch=False)
    return previous,previous_plan,previous_units,proof


def validate_parameter_reply_inverse(value,binding):
    need(value["schema"] == "heptatorch.mse4005.parameter_reply-current-parent-whole-inverse.v1"
         and value["parent_contract"] == PARAMETER_REPLY_RESTORE["parent_contract"]
         and value["parent_source"] == PARAMETER_REPLY_RESTORE["parent_source"]
         and value["parent_plan"] == PARAMETER_REPLY_RESTORE["parent_plan"]
         and value["parent_component"] == PARAMETER_REPLY_RESTORE["parent_component"]
         and value["current_source"] == binding["current_source"]
         and value["current_plan"] == binding["current_plan"]
         and value["whole_unchanged_units"] == 63
         and value["replacements"] == 1 and value["exact_edits"] == 1
         and value["new_functions"] == value["new_moves"] == 0
         and value["whole_aggregate_inverse"] is True
         and value["whole_plan_inverse"] is True
         and value["whole_component_inverse"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire original R5 inverse proof, without qualification transfer")
    rows = value["complete_units"]
    current = {p["name"]:p for p in binding["current_units"]}
    need(len(rows) == len(current) == len(binding["current_units"]) == 64
         and [row["name"] for row in rows] == [p["name"] for p in PARAMETER_REPLY_RESTORE["parent_units"]]
         and sum(row["whole_unchanged"] for row in rows) == 63,
         "complete64 exact R5 inverse report rows")
    for row,old in zip(rows,PARAMETER_REPLY_RESTORE["parent_units"]):
        new = current[old["name"]]
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "every complete R5 and new whole-unit identity")
    return True


