def encode_insertion(value):
    return (json.dumps(value, sort_keys=False, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def restore_pure_math_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED
         and component["pure_math_group_revision"] == PURE_MATH_COMPONENT_REVISION,
         "entire exact seven-move placement and six-function revision")
    restored = decode(encode_insertion(component))
    need(len(restored["moves"]) == 7
         and restored["pure_math_group_revision"]["complete_inverse"]
             == PURE_MATH_COMPONENT_REVISION["complete_inverse"],
         "one historical move plus six exact whole-body moves")
    restored["moves"] = restored["moves"][:1]
    del restored["pure_math_group_revision"]
    need(identity(encode(restored)) == PURE_MATH_PARENT_COMPONENT_NORMALIZED
         and full_identity(encode_insertion(restored))
             == PURE_MATH_RESTORE["parent_component"],
         "complete original R4 placement byte-for-byte inverse")
    return restored


def validate_pure_math_sources(component, authored_raw):
    restore_pure_math_placement(component)
    authored = decode(whole(authored_raw, PURE_MATH_AUTHORED,
                            "whole authored six-function relocation"))
    need(authored["schema"] == "heptatorch.pure-math-six-function-relocation.v1"
         and authored["status"] == "SOURCE_CANDIDATE_MODULE_DAG_CHECKED_NO_NATIVE"
         and authored["source_contract"] == PURE_MATH_REVISION["parent_source_contract"]
         and authored["replacements"] == [] and authored["additions"] == []
         and len(authored["moves"]) == 6
         and component["moves"][1:] == authored["moves"]
         and authored["complete_module_order"] == PURE_MATH_REVISION["complete_module_order"]
         and authored["source_delta"] == dict(definitions=0,exports=0,
                                              all_calls=0,external_calls=-870)
         and all(authored[k] is False for k in ("actual_CPython","actual_native","actual_Torch")),
         "exact six complete bodies, ABIs, source homes and new homes; no numerical claim")
    return True


def restore_pure_math_plan(plan):
    need(full_identity(encode_insertion(plan)) == BINDING["current_plan"]
         and plan["pure_math_group_revision"] == PURE_MATH_REVISION
         and plan["original_physical_unit_order"]
             == PURE_MATH_RESTORE["current_module_order"],
         "entire bound current plan before its exact R4 inverse")
    old = decode(encode_insertion(plan))
    rows = {row["name"]:row for row in old["unit_roster"]}
    need(len(rows) == len(old["unit_roster"]) == 64
         and [row["name"] for row in old["unit_roster"]]
             == PURE_MATH_RESTORE["current_module_order"],
         "all64 unique current physical units in verified module order")
    for row in PURE_MATH_RESTORE["old_changed_unit_rows"]:
        rows[row["name"]] = decode(encode_insertion(row))
    old["unit_roster"] = [rows[name] for name in PURE_MATH_RESTORE["old_unit_order"]]
    old["original_physical_unit_order"] = list(PURE_MATH_RESTORE["old_unit_order"])
    providers = {row["name"]:row for row in old["complete_provider_ABIs"]}
    need(len(providers) == len(old["complete_provider_ABIs"]) == 4016
         and set(providers) == set(PURE_MATH_RESTORE["original_provider_order"]),
         "entire unchanged exported ABI population, exact old order retained")
    for move in PURE_MATH_RESTORE["moved_providers"]:
        name = move["name"]
        need(old["placements"][name] == move["to_unit"]
             and providers[name]["unit"] == move["to_unit"],
             "each whole moved provider starts in its exact current unit")
        old["placements"][name] = move["from_unit"]
        providers[name]["unit"] = move["from_unit"]
    old["complete_provider_ABIs"] = [
        providers[name] for name in PURE_MATH_RESTORE["original_provider_order"]]
    for current, previous in (
        ("source_interface","old_source_interface"),
        ("canonical_component","old_component"),
        ("complete_counts","old_complete_counts"),
        ("qualification_calls","old_qualification_calls"),
        ("old_function_moves","old_moves"),
        ("complete_function_moves","old_complete_moves"),
    ):
        old[current] = decode(encode_insertion(PURE_MATH_RESTORE[previous]))
    del old["pure_math_group_revision"]
    need(full_identity(encode_insertion(old)) == PURE_MATH_RESTORE["parent_plan"],
         "complete prior R4 plan raw bytes, SHA256 and Git identity restored")
    return old


def pure_math_parent_inverse(component, current, plan, new_units, old_units, builder):
    restore_pure_math_placement(component)
    previous_plan = restore_pure_math_plan(plan)
    need(list(current["definitions"]) == plan["whole_current_aggregate_definition_order"]
         == previous_plan["whole_current_aggregate_definition_order"],
         "unchanged complete aggregate order across the six moves")
    aggregate = HEADER + b"".join(current["definitions"].values())
    need(full_identity(aggregate) == PURE_MATH_RESTORE["parent_source"]
         == BINDING["current_source"],
         "complete current and R4 aggregate bytes are identical")
    changed = set(PURE_MATH_RESTORE["current_changed_units"])
    need(len(changed) == 4 and set(new_units) == set(old_units)
         == set(PURE_MATH_RESTORE["old_unit_order"]),
         "all64 actual current and original units, exactly four relocation units")
    previous_units, rows = {}, []
    for pin in PURE_MATH_RESTORE["parent_units"]:
        name = pin["name"]
        after = new_units[name]
        if name in changed:
            original = old_units[name]
            need(pin_identity(original["pin"]) == pin_identity(pin),
                 "all four R4 relocation units are unchanged from the bound scalar parent")
            raw = original["prefix"] + b"".join(
                current["definitions"][n] for n in original["parsed"]["definitions"])
            need(raw == original["raw"],
                 "whole original unit regenerated from actual relocated current bodies")
            parsed, prefix = original["parsed"], original["prefix"]
        else:
            raw, parsed, prefix = after["raw"], after["parsed"], after["prefix"]
        whole(raw,pin,"complete R4 inverse unit "+name)
        need(full_identity(after["raw"]) == pin_identity(after["pin"]),
             "complete bound successor unit before R4 inverse report")
        previous_units[name] = dict(pin=pin,raw=raw,parsed=parsed,prefix=prefix)
        rows.append(dict(name=name,before=full_identity(raw),
            after=full_identity(after["raw"]),whole_inverse=True,
            whole_unchanged=raw == after["raw"]))
    need(len(rows) == 64 and sum(row["whole_unchanged"] for row in rows) == 60
         and {row["name"] for row in rows if not row["whole_unchanged"]} == changed,
         "exact four changed and sixty whole unchanged R4 units")
    for row in previous_plan["unit_roster"]:
        prior = previous_units[row["name"]]
        need(row["source"] == prior["pin"]
             and row["definition_order"] == list(prior["parsed"]["definitions"]),
             "complete restored R4 plan unit identity and definition order")
    proof = dict(schema="heptatorch.mse4005.pure-math-current-parent-whole-inverse.v1",
        parent_contract=PURE_MATH_RESTORE["parent_contract"],
        parent_source=PURE_MATH_RESTORE["parent_source"],
        parent_plan=PURE_MATH_RESTORE["parent_plan"],
        current_source=BINDING["current_source"],current_plan=BINDING["current_plan"],
        complete_units=rows,whole_unchanged_units=60,
        complete_current_functions_unchanged=4033,new_whole_body_moves=6,
        body_edits=0,new_functions=0,whole_aggregate_inverse=True,
        whole_plan_inverse=True,actual_native=False,actual_Torch=False)
    return previous_units, previous_plan, proof


def validate_pure_math_inverse(value, binding):
    need(value["schema"] == "heptatorch.mse4005.pure-math-current-parent-whole-inverse.v1"
         and value["parent_contract"] == PURE_MATH_RESTORE["parent_contract"]
         and value["parent_source"] == PURE_MATH_RESTORE["parent_source"]
         and value["parent_plan"] == PURE_MATH_RESTORE["parent_plan"]
         and value["current_source"] == binding["current_source"]
         and value["current_plan"] == binding["current_plan"]
         and value["whole_unchanged_units"] == 60
         and value["complete_current_functions_unchanged"] == 4033
         and value["new_whole_body_moves"] == 6
         and value["body_edits"] == value["new_functions"] == 0
         and value["whole_aggregate_inverse"] is True
         and value["whole_plan_inverse"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire strict R4 inverse proof for six unchanged complete mathematical functions")
    rows = value["complete_units"]
    current = {p["name"]:p for p in binding["current_units"]}
    need(len(rows) == len(current) == len(binding["current_units"]) == 64
         and [row["name"] for row in rows] == PURE_MATH_RESTORE["old_unit_order"]
         and sum(row["whole_unchanged"] for row in rows) == 60,
         "complete sixty-four R4 inverse rows with exact names and whole-unchanged count")
    for row,old in zip(rows,PURE_MATH_RESTORE["parent_units"]):
        new = current[old["name"]]
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old)
             and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "every exact R4-to-current whole-unit identity and inverse")
    return True


