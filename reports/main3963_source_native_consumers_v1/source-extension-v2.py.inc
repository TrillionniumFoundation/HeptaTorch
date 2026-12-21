def full_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                     + b"\0" + raw).hexdigest(), **identity(raw))


def check_body_identity(raw, pin, label):
    got = full_identity(raw)
    need(all(got[key] == pin[key] for key in pin if key in got),
         "complete function bytes and Git identity: " + label)


def validate_parent_source_report(value, parent_source):
    need(value["schema"] == "heptatorch.unified3960.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE3960_SOURCE_ONLY"
         and value["source"] == parent_source
         and value["actual_CPython_SOURCE"] is True
         and value["actual_compiler"] is False and value["actual_linker"] is False
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["native_image"] is None and value["actual_qualification_inherited"] is False
         and value["all_calls"] == 44405 and value["external_calls"] == 31812
         and value["native_definitions"] == 3988 and value["original_functions_bound"] == 35
         and value["whole_original_Owner_bound"] is True
         and len(value["complete_new_unit_inverses"]) == 64
         and all(row["whole_inverse"] is True for row in value["complete_new_unit_inverses"])
         and len(value["complete_ordered_provider_ABIs"]) == 3971
         and len(value["complete_structure_and_SSA"]) == 3988
         and len(value["complete_typed_calls"]) == 3988
         and sum(row["calls"] for row in value["complete_typed_calls"]) == 44405
         and len(value["complete_original_DFS"]) == 3960
         and len(value["changed_original_functions"]) == 25
         and len(value["new_native_functions"]) == 20
         and value["complete_inputs_after"] == value["complete_inputs"]
         and value["actual_native_qualification"] == "HOLD",
         "complete original3960 SOURCE execution includes its entire3940 inverse")
    names = ["old-source","old-population","native-enabled","old-image",
             "relaxed-call-limit","missing-unit","duplicate-unit","swapped-pieces"]
    need(value["complete_contract_controls"] == [
        dict(name=name,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL")
        for name in names], "all eight original ancestor source controls retained")


def component_inverse(C, component, current, prior, original_order, parent_raw, plan, prior_placements):
    replacements = ["u1524_rankn_i64_cumsum_tensor","f64ad_node_valid",
        "f64ad_chain_check","f64ad_backward","typedclone2711_previous_tensor_row_release",
        "cumsumad_f32_v1_back"]
    additions = ["cumsumad_f64_v1_make","cumsumad_f64_v1_check","cumsumad_f64_v1_pullback"]
    need(component["schema"] == "heptatorch.unified3960.tracked-f64-cumsum.function-component.v3"
         and component["status"] == "SOURCE_ONLY_UNPLACED_FUNCTION_COMPONENT"
         and component["source_only"] is True and component["native_executed"] is False
         and component["CPython_executed"] is False and component["Torch_executed"] is False
         and component["edit_count"] == 48
         and [row["name"] for row in component["replacements"]] == replacements
         and [row["name"] for row in component["additions"]] == additions,
         "one complete original nine-body48-edit SOURCE component")
    rows, edits = [], 0
    def exact_edits(start, finish, sequence, name):
        nonlocal edits
        raw = start
        for edit in sequence:
            check_body_identity(raw,edit["complete_before"],name + "/edit-before")
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            at = edit["offset"]
            need(type(at) is int and 0 <= at <= len(raw)
                 and raw[at:at+len(before)] == before,
                 "complete component literal forward: " + name)
            raw = raw[:at] + after + raw[at+len(before):]
            check_body_identity(raw,edit["complete_after"],name + "/edit-after")
            edits += 1
        need(raw == finish, "whole component forward result: " + name)
        for edit in reversed(sequence):
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            at = edit["offset"]
            need(raw[at:at+len(after)] == after, "exact component inverse location: " + name)
            raw = raw[:at] + before + raw[at+len(after):]
            check_body_identity(raw,edit["complete_before"],name + "/inverse-before")
        need(raw == start, "whole component reverse result: " + name)
    before_by_name = {}
    for row in component["replacements"]:
        name = row["name"]
        before, after = row["complete_before"].encode("ascii"), row["complete_after"].encode("ascii")
        need(before == prior[name] and after == current["definitions"][name],
             "entire actual replaced function before and after: " + name)
        check_body_identity(before,row["before_identity"],name + "/old")
        check_body_identity(after,row["after_identity"],name + "/new")
        exact_edits(before,after,row["edits"],name)
        before_by_name[name] = before
        rows.append(dict(name=name,before=full_identity(before),after=full_identity(after),
                         ABI=row["ABI"],exact_edits=len(row["edits"]),whole_inverse=True))
    for row in component["additions"]:
        name = row["name"]
        after = row["complete_body"].encode("ascii")
        need(name not in prior and current["definitions"][name] == after,
             "only exact new whole function: " + name)
        check_body_identity(after,row["identity"],name)
        start = (prior[row["derived_from"]] if row["derived_from"] is not None
                 else component["new_F64_pullback_initial_body"].encode("ascii"))
        exact_edits(start,after,row["edits"],name)
        rows.append(dict(name=name,before=None,after=full_identity(after),
                         ABI=row["ABI"],exact_edits=len(row["edits"]),whole_inverse=True))
    for row in rows:
        sig = current["signatures"][row["name"]]
        actual_ABI = dict(parameters=[v.decode("ascii") for v in sig[0]],
                          results=[v.decode("ascii") for v in sig[1]],
                          effects=[v.decode("ascii") for v in sig[2]])
        need(actual_ABI == row["ABI"], "complete current typed component ABI: " + row["name"])
    need(edits == 48, "all48 component literal forward and reverse edits")
    for name in component["unchanged_F32_helpers"]:
        need(current["definitions"][name] == prior[name],
             "complete existing F32 and partial helper unchanged: " + name)
    need(component["F32_backward_behavior_changed_only_for_axis_extent_one"] is True
         and component["inherited_alias_validators_unchanged"] is True,
         "F32 singleton correction and unchanged alias-validator scope")
    restored = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    restored += b"".join(before_by_name.get(name,current["definitions"][name])
                          for name in original_order)
    need(restored == parent_raw and identity(restored) == C["parent_source"],
         "entire current inverse equals complete3960 parent, including every unchanged byte")
    need(len(original_order) == 3960 and len(current["definitions"]) == 3963
         and set(current["definitions"]) - set(prior) == set(additions)
         and {name for name in prior if prior[name] != current["definitions"][name]}
             == set(replacements), "3954 unchanged original bodies, six replacements, three additions")
    for name in original_order:
        need(plan["placements"][name] == prior_placements[name],
             "every original function retains its exact unit")
    return dict(component=C["tracked_cumsum_component"],complete_functions=rows,
        exact_edits=48,unchanged_original_functions=3954,replaced_original_functions=6,
        new_functions=3,old_function_moves=0,parent_source=identity(restored),
        F32_singleton_behavior_corrected=True,whole_inverse=True,
        actual_native=False,actual_Torch=False)


def execute_original_parent_source(C, parent_raw, output, bind, source_module):
    parent = decode(bind(C["immediate_parent_contract"]))
    need(parent["source"] == C["parent_source"]
         and parent["schema"] == "heptatorch.unified-training3960.source-contract.v1"
         and parent["complete_units"] == C["parent_units"]
         and parent["complete_changed_function_model"] == C["ancestor_model"]
         and parent["complete_plan_manifest"] == C["ancestor_plan_manifest"]
         and identity(parent_raw) == parent["source"],
         "the exact reconstructed3960 parent retains the published3940 lineage")
    original = source_module(C["immediate_parent_checker"],"unified3963_unchanged_parent3960_checker")
    original.validate_contract(parent)
    directory = output / "complete-parent3960-source"
    directory.mkdir(parents=True,exist_ok=False)
    original.run(directory)
    path = directory / "source-report.json"
    before = path.lstat()
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(stat.S_ISREG(opened.st_mode) and not path.is_symlink()
             and all(getattr(before,k) == getattr(opened,k) for k in FIELDS),
             "whole original parent SOURCE report descriptor")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k)
         == getattr(final,k) for k in FIELDS), "entire original parent report stable through EOF")
    report = decode(raw)
    validate_parent_source_report(report,parent["source"])
    for name,row in report["complete_inputs"].items():
        actual = bind(dict(path=name,**row["identity"]))
        need(identity(actual) == row["identity"], "whole ancestor input propagated into current custody")
        info = relative(name).lstat()
        need({k:getattr(info,k) for k in FIELDS} == row["physical"],
             "every original ancestor seven-field input identity retained")
    return dict(complete_report=report,complete_report_identity=identity(raw),
        relative_output="complete-parent3960-source/source-report.json",
        complete_original_checker=C["immediate_parent_checker"],
        parent_source=parent["source"],ancestor3940_source=parent["parent_source"],
        parent_inverse_completed_before_ancestor=True,ancestor_complete_SOURCE_executed=True)


def validate_two_layer_source_report(value, C):
    need(value["schema"] == "heptatorch.unified3963.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE3963_SOURCE_ONLY"
         and value["source"] == C["source"]
         and value["source_interface"] == C["source_interface"],
         "one actual corrected3963 SOURCE report and immutable interface")
    proof = value["complete_immediate_component_inverse"]
    names = ["u1524_rankn_i64_cumsum_tensor","f64ad_node_valid",
             "f64ad_chain_check","f64ad_backward","typedclone2711_previous_tensor_row_release",
             "cumsumad_f32_v1_back","cumsumad_f64_v1_make",
             "cumsumad_f64_v1_check","cumsumad_f64_v1_pullback"]
    need(proof["component"] == C["tracked_cumsum_component"]
         and [row["name"] for row in proof["complete_functions"]] == names
         and all(row["whole_inverse"] is True for row in proof["complete_functions"])
         and sum(row["exact_edits"] for row in proof["complete_functions"]) == 48
         and proof["exact_edits"] == 48 and proof["unchanged_original_functions"] == 3954
         and proof["replaced_original_functions"] == 6 and proof["new_functions"] == 3
         and proof["old_function_moves"] == 0 and proof["parent_source"] == C["parent_source"]
         and proof["F32_singleton_behavior_corrected"] is True and proof["whole_inverse"] is True
         and proof["actual_native"] is False and proof["actual_Torch"] is False,
         "all nine exact bodies and48 complete literal reversals are present")
    ancestor = value["complete_parent3960_source"]
    validate_parent_source_report(ancestor["complete_report"], C["parent_source"])
    need(ancestor["complete_original_checker"] == C["immediate_parent_checker"]
         and ancestor["parent_source"] == C["parent_source"]
         and ancestor["ancestor3940_source"] == {
             "bytes":12949240,"sha256":"57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35"}
         and ancestor["relative_output"] == "complete-parent3960-source/source-report.json"
         and ancestor["parent_inverse_completed_before_ancestor"] is True
         and ancestor["ancestor_complete_SOURCE_executed"] is True
         and identity(encode(ancestor["complete_report"])) == ancestor["complete_report_identity"],
         "complete original3960 report retains the whole3940 inverse and its exact report bytes")
    need(value["actual_CPython_SOURCE"] is True
         and value["actual_compiler"] is False and value["actual_linker"] is False
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["native_image"] is None and value["actual_qualification_inherited"] is False
         and value["actual_native_qualification"] == "HOLD"
         and value["complete_inputs_after"] == value["complete_inputs"],
         "SOURCE-only execution cannot inherit any native or numerical qualification")

