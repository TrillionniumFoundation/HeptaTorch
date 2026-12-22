def restore_permute_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED
         and component["permute_revision"] == PERMUTE_COMPONENT_REVISION,
         "entire exact twenty-function placement and fixed permute revision")
    restored = decode(encode_insertion(component))
    need(len(restored["replacements"]) == 20
         and [row["name"] for row in restored["replacements"][14:]] == PERMUTE_NAMES
         and len(restored["moves"]) == 7 and restored["additions"] == [],
         "six exact appended bodies with all seven original moves and zero additions")
    restored["replacements"] = restored["replacements"][:14]
    for name in PERMUTE_NAMES:
        del restored["body_map"][name]
    del restored["permute_revision"]
    need(identity(encode(restored)) == PERMUTE_PARENT_COMPONENT_NORMALIZED
         and full_identity(encode_insertion(restored)) == PERMUTE_RESTORE["parent_component"],
         "entire original R8 placement raw bytes and complete identity restored")
    return restored


def validate_permute_sources(component, authored_raw):
    restore_permute_placement(component)
    authored = decode(whole(authored_raw,PERMUTE_AUTHORED,"whole authored permute component"))
    need(authored["schema"] == "heptatorch.native-permute.complete-function-component.v1"
         and authored["source_only"] is True and authored["public_opcode"] == 116
         and authored["complete_additions"] == [] and authored["moves"] == []
         and [row["name"] for row in authored["complete_replacements"]] == PERMUTE_NAMES
         and authored["required_external_declarations"]
             == PERMUTE_COMPONENT_REVISION["required_external_declarations"]
         and len(authored["required_external_declarations"]) == 1,
         "exact six actual permute bodies and existing provider import, without new function")
    rows = {row["name"]:row for row in component["replacements"]}
    parent_units = {row["name"]:row for row in PERMUTE_RESTORE["parent_units"]}
    scalar_units = {row["name"]:row for row in PERMUTE_PARENT_BINDING["parent_units"]}
    ranges = PERMUTE_COMPONENT_REVISION["complete_current_and_scalar_before_ranges"]
    need([row["name"] for row in ranges] == PERMUTE_NAMES and len(ranges) == 6,
         "all six fixed current and immutable scalar source ranges")
    ranges = {row["name"]:row for row in ranges}
    for original in authored["complete_replacements"]:
        name = original["name"]
        row = rows[name]
        span = ranges[name]
        need(path_pin(original["placement"]) == path_pin(parent_units[row["unit"]])
             == path_pin(span["current_source_unit"])
             and [original["before"]["start"],original["before"]["end"]]
                 == span["current_source_range"]
             and path_pin(row["source_unit"]) == path_pin(scalar_units[row["unit"]])
                 == path_pin(span["scalar_source_unit"])
             and pin_identity(span["before_identity"]) == pin_identity(original["before"])
             and row["before"] == original["complete_before"]
             and row["after"] == original["complete_after"]
             and row["source_range"] == span["scalar_source_range"]
             and pin_identity(row["before_identity"]) == pin_identity(original["before"])
             and pin_identity(row["after_identity"]) == pin_identity(original["after"])
             and [(e["before"],e["after"]) for e in row["edits"]]
                 == [(e["before"],e["after"]) for e in original["unique_literal_edits"]],
             "every full authored before/after, provider, original range and complete edit")
        exact_edits(ascii_body(row["before"],name),ascii_body(row["after"],name),row["edits"],name)
    declaration = authored["required_external_declarations"][0]
    need(declaration["function"] == "f64stridedview_unique_v1"
         and declaration["previously_declared"] is False
         and pin_identity(declaration["consumer_unit"])
             == pin_identity(parent_units["main_callforward_3908_v1_54"])
         and pin_identity(declaration["provider_unit"])
             == pin_identity(parent_units["main_callforward_3908_v1_08"])
         and full_identity(ascii_body(declaration["complete_provider"],declaration["function"]))
             == pin_identity(declaration["provider_body"]),
         "one exact existing whole provider from unit08 to unit54")
    return True


def restore_permute_plan(plan):
    need(full_identity(encode_insertion(plan)) == BINDING["current_plan"]
         and plan["source"] == BINDING["current_source"]
         and plan["permute_revision"] == PERMUTE_REVISION,
         "complete bound successor plan before exact R8 restoration")
    old = decode(encode_insertion(plan))
    rows = {row["name"]:row for row in old["unit_roster"]}
    order = [row["name"] for row in PERMUTE_RESTORE["parent_units"]]
    need(len(rows) == len(old["unit_roster"]) == 64
         and list(rows) == order == old["original_physical_unit_order"],
         "all64 actual units retain the complete R8 module order")
    for row in PERMUTE_RESTORE["old_changed_unit_rows"]:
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
        old[current] = decode(encode_insertion(PERMUTE_RESTORE[previous]))
    del old["permute_revision"]
    need(full_identity(encode_insertion(old)) == PERMUTE_RESTORE["parent_plan"],
         "complete original R8 plan byte-for-byte and all three identities")
    return old


def permute_parent_inverse(component,current,plan,new_units,builder):
    previous_component = restore_permute_placement(component)
    previous_plan = restore_permute_plan(plan)
    need(full_identity(encode_insertion(previous_component)) == PERMUTE_RESTORE["parent_component"]
         and list(current["definitions"]) == plan["whole_current_aggregate_definition_order"]
             == previous_plan["whole_current_aggregate_definition_order"],
         "entire fixed R8 placement and unchanged complete aggregate order")
    parent_bodies = dict(current["definitions"])
    for row in component["replacements"][14:]:
        name = row["name"]
        need(parent_bodies[name] == ascii_body(row["after"],name),
             "entire actual current permute function")
        parent_bodies[name] = ascii_body(row["before"],name)
    raw = HEADER + b"".join(parent_bodies.values())
    need(full_identity(raw) == PERMUTE_RESTORE["parent_source"],
         "entire R8 aggregate restored from all actual current bodies")
    previous = builder.parse_source(raw)
    changed = set(PERMUTE_RESTORE["current_changed_units"])
    envelopes = {row["name"]:row for row in PERMUTE_RESTORE["old_unit_envelopes"]}
    need(len(changed) == len(envelopes) == 3 and set(envelopes) == changed
         and set(new_units) == {p["name"] for p in PERMUTE_RESTORE["parent_units"]},
         "all64 current units and exactly three complete old envelopes")
    previous_units, rows = {}, []
    for pin in PERMUTE_RESTORE["parent_units"]:
        name = pin["name"]
        current_unit = new_units[name]
        whole(current_unit["raw"],current_unit["pin"],"whole new unit before R8 inverse "+name)
        if name in changed:
            envelope = envelopes[name]
            prefix = ascii_body(envelope["prefix"],name+"/complete original envelope")
            unit_raw = prefix + b"".join(parent_bodies[n] for n in envelope["definition_order"])
            parsed = builder.parse_source(unit_raw,unit=True)
            need(list(parsed["definitions"]) == envelope["definition_order"],
                 "whole original R8 dependency-first definition order")
        else:
            unit_raw, parsed, prefix = current_unit["raw"],current_unit["parsed"],current_unit["prefix"]
        whole(unit_raw,pin,"entire restored R8 physical unit "+name)
        for span in PERMUTE_COMPONENT_REVISION["complete_current_and_scalar_before_ranges"]:
            if span["current_source_unit"]["name"] == name:
                start,end = span["current_source_range"]
                before = next(row["before"] for row in component["replacements"] if row["name"] == span["name"])
                need(type(start) is int and type(end) is int and 0 <= start < end <= len(unit_raw)
                     and unit_raw[start:end] == ascii_body(before,span["name"])
                     and full_identity(unit_raw[start:end]) == span["before_identity"],
                     "actual restored R8 unit exact full authored before coordinate")
        previous_units[name] = dict(pin=pin,raw=unit_raw,parsed=parsed,prefix=prefix)
        rows.append(dict(name=name,before=full_identity(unit_raw),
            after=full_identity(current_unit["raw"]),whole_inverse=True,
            whole_unchanged=unit_raw == current_unit["raw"]))
    need(len(rows) == 64 and sum(row["whole_unchanged"] for row in rows) == 61
         and {row["name"] for row in rows if not row["whole_unchanged"]} == changed,
         "exact three changed and sixty-one whole unchanged R8 units")
    for row in previous_plan["unit_roster"]:
        restored = previous_units[row["name"]]
        need(row["source"] == restored["pin"]
             and row["definition_order"] == list(restored["parsed"]["definitions"]),
             "every actual restored R8 plan pin and full definition order")
    proof = dict(schema="heptatorch.mse4005.permute-current-parent-whole-inverse.v1",
        parent_contract=PERMUTE_RESTORE["parent_contract"],
        parent_source=PERMUTE_RESTORE["parent_source"],
        parent_plan=PERMUTE_RESTORE["parent_plan"],
        parent_component=PERMUTE_RESTORE["parent_component"],
        current_source=BINDING["current_source"],current_plan=BINDING["current_plan"],
        complete_units=rows,whole_unchanged_units=61,replacements=6,exact_edits=13,
        new_functions=0,new_moves=0,whole_aggregate_inverse=True,
        whole_plan_inverse=True,whole_component_inverse=True,
        actual_native=False,actual_Torch=False)
    return previous,previous_plan,previous_units,proof


def validate_permute_inverse(value,binding):
    need(value["schema"] == "heptatorch.mse4005.permute-current-parent-whole-inverse.v1"
         and value["parent_contract"] == PERMUTE_RESTORE["parent_contract"]
         and value["parent_source"] == PERMUTE_RESTORE["parent_source"]
         and value["parent_plan"] == PERMUTE_RESTORE["parent_plan"]
         and value["parent_component"] == PERMUTE_RESTORE["parent_component"]
         and value["current_source"] == binding["current_source"]
         and value["current_plan"] == binding["current_plan"]
         and value["whole_unchanged_units"] == 61
         and value["replacements"] == 6 and value["exact_edits"] == 13
         and value["new_functions"] == value["new_moves"] == 0
         and value["whole_aggregate_inverse"] is True
         and value["whole_plan_inverse"] is True
         and value["whole_component_inverse"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire original R8 inverse proof, without qualification transfer")
    rows = value["complete_units"]
    current = {p["name"]:p for p in binding["current_units"]}
    need(len(rows) == len(current) == len(binding["current_units"]) == 64
         and [row["name"] for row in rows] == [p["name"] for p in PERMUTE_RESTORE["parent_units"]]
         and sum(row["whole_unchanged"] for row in rows) == 61,
         "complete64 exact R8 inverse report rows")
    for row,old in zip(rows,PERMUTE_RESTORE["parent_units"]):
        new = current[old["name"]]
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "every complete R8 and new whole-unit identity")
    return True


