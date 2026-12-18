

def checked_viewinfo_roots(build, bodies, published_pins, root_names, transition):
    """Bind the original six Owner root contracts to the proved actual bodies.

    checked_transition has just executed the complete 27-body source-domain
    proof on the physical build. Keep the published historical pins, replay
    each entire ViewInfo call-site inverse, and require the complete graph-reset
    induction. This only admits source identities; all original per-frame
    reference, allocation, rollback and 84-word predicates still execute.
    """
    need(not sys.flags.optimize and __debug__, "ViewInfo assertions enabled")
    names = ("to_view_root_retain", "to_view_base_node", "to_view_base_release",
             "node_retain", "node_release", "graph_reset")
    need(tuple(root_names) == names, "all six original ViewInfo root functions in order")
    need(isinstance(transition, dict)
         and transition.get("schema") == "heptatorch.successor.original35-constructor-source-proof.v1",
         "the complete actual constructor source transition")
    need(transition["actual_source_sha256"] == build["source_sha256"]
         and transition["actual_native_sha256"] == build["native_sha256"]
         and transition["actual_functions"] == build["functions"]
         and transition["selected_whole_bodies"] == 27
         and transition["source_admission_only"] is True
         and transition["native_execution_performed"] is False
         and transition["numerical_qualification_transferred"] is False
         and transition["original_observe_frozen_domain_unchanged"] is True,
         "same complete actual build; source proof never transfers numerical results")
    actual = transition["actual_selected_function_pins"]
    historical = transition["historical_selected_function_pins"]
    domain = transition["actual_constructor_domain"]
    need(set(actual) == set(historical) == set(domain["actual_body_sha256"])
         == set(domain["historical_body_sha256"])
         and len(actual) == 27
         and domain["selected_whole_bodies"] == 27
         and domain["unchanged_whole_bodies"] == 24
         and domain["changed_functions"] ==
             ["graph_reset", "to_view_base_node", "to_view_base_release"]
         and domain["actual_body_sha256"] == actual
         and domain["historical_body_sha256"] == historical
         and domain["source_admission_only"] is True
         and domain["native_execution_performed"] is False
         and domain["numerical_qualification_transferred"] is False
         and domain["complete_original35_numeric_owner_and_journal_gate_still_required"] is True,
         "entire original constructor and root domain, including all three changed functions")
    pins = {}
    inverse_records = {}
    before = b'"function":"rankn_adview_common_private_base"'
    after = b'"function":"private_tensor"'
    for name in names:
        need(name in bodies and name in actual and name in published_pins,
             "every original ViewInfo root body and published pin present: " + name)
        need(sha(bodies[name]) == actual[name],
             "same complete actual root body admitted by the constructor proof: " + name)
        need(historical[name] == published_pins[name],
             "the original published root contract remains exact: " + name)
        if name in ("to_view_base_node", "to_view_base_release"):
            inv = domain["ViewInfo_body_inverses"][name]
            need(inv["actual_sha256"] == actual[name]
                 and inv["historical_sha256"] == historical[name]
                 and inv["before"] == before.decode()
                 and inv["after"] == after.decode()
                 and inv["count"] == 1
                 and inv["whole_body_inverse_exact"] is True
                 and inv["all_other_instructions_and_old_writes_unchanged"] is True,
                 "the entire explicitly proved ViewInfo call-site inverse: " + name)
            body = bodies[name]
            need(body.count(before) == 1 and after not in body,
                 "one exact actual common-private-base call: " + name)
            restored = body.replace(before, after, 1)
            need(sha(restored) == published_pins[name],
                 "all original published root bytes recovered: " + name)
            inverse_records[name] = dict(inv)
        elif name != "graph_reset":
            need(actual[name] == historical[name],
                 "entire retain/release reference-count body unchanged: " + name)
        pins[name] = actual[name]
    private = domain["private_base_domain"]
    need(private["rank_bounds"] == [0, 4] and private["dtype"] == 0
         and private["full_opaque_descriptor_address_domain"] is True
         and private["all_original_ViewInfo_markers_allowed"] == [0, 1, 3]
         and private["ViewInfo_fields_640_648_656_664_assumed_zero"] is False
         and private["unfinished_branches"] == 0 and private["discarded_branches"] == 0
         and private["completed_leaves"] > 0
         and len(private["partitions"]) == 8,
         "complete original35 private-base domain with no discarded branches")
    reset = domain["graph_reset_domain"]
    alias_record = reset["original_alias"]
    need(alias_record["actual_name"] == "softmin_protocol_previous_graph_reset"
         and alias_record["original_name"] == "graph_reset"
         and alias_record["historical_sha256"] == published_pins["graph_reset"]
         and alias_record["whole_body_inverse_exact"] is True
         and alias_record["only_function_declaration_changed"] is True
         and reset["all_lengths_proved_by_induction"] is True
         and reset["cutpoint"]["whole_inverse_exact"] is True
         and reset["cutpoint"]["production_body_modified"] is False
         and reset["original_physical_validation_still_required"] is True,
         "the entire original graph_reset and the completed zero-effect audit induction")
    alias_name = alias_record["actual_name"]
    old_decl, new_decl = b"fn " + alias_name.encode() + b"(", b"fn graph_reset("
    need(alias_name in bodies and sha(bodies[alias_name]) == alias_record["actual_sha256"]
         and bodies[alias_name].startswith(old_decl)
         and bodies[alias_name].count(old_decl) == 1,
         "entire physical old graph_reset alias")
    need(sha(new_decl + bodies[alias_name][len(old_decl):]) == published_pins["graph_reset"],
         "whole old graph_reset declaration inverse equals original published bytes")
    return pins, dict(
        schema="heptatorch.successor.original35-viewinfo-root-source-proof.v1",
        actual_source_sha256=build["source_sha256"],
        actual_native_sha256=build["native_sha256"],
        original_published_root_body_sha256={name:published_pins[name] for name in names},
        actual_root_body_sha256=pins,
        unchanged_root_bodies=["to_view_root_retain", "node_retain", "node_release"],
        ViewInfo_whole_body_inverses=inverse_records,
        graph_reset_alias=alias_record,
        completed_private_base_leaves=private["completed_leaves"],
        graph_reset_all_lengths_proved_by_induction=True,
        original_fixed35_equations_and_allocation_predicates_unchanged=True,
        original_full84_word_owner_and_transition_predicates_unchanged=True,
        original_numeric_and_journal_gate_still_required=True,
        source_admission_only=True, native_execution_performed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

def checked_owner_source_tag(bodies, original_source_tag):
    """Read the actual Owner tag through the exact strengthening wrapper.

    Every nonzero predecessor result returns unchanged. Only an already valid
    nonempty predecessor reaches the read-only family check. Its success result
    remains zero for families0/217/220 and becomes7 for every other u64 family.
    Empty Owner buffers retain the original zero result. The complete predecessor
    body and all eleven transitive reader bodies are independently pinned.
    """
    import re
    need(not sys.flags.optimize and __debug__, "owner tag assertions enabled")
    expected_pins = {"getw":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a","object_address":"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549","so_data_base":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5","so_slot_at":"87f3950735aec7163a2ea8f81ccba005ca67a2250989f46a6c32851d021d6bec","so_slot_lookup":"c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4","so_state_header":"3cae67ee831d0d05264a172b8463f16654c646be92e55789bb7723751f9c4b27","so_state_size":"48848091fbd7683051aba74a68cdff5a6a1a1b49f8c92cbd8a84c2e2243de835","so_storage_live":"7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7","so_uget":"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf","state_header":"53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86","ua2019_state_header":"2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb","init_state":"8305c482c7c3837f32e0c8378bc5b036cc074c114d1a4cd8683f6c3626fcaae4"}
    for name, expected in expected_pins.items():
        need(name in bodies and sha(bodies[name]) == expected,
             "entire admitted owner tag/reader body: " + name)
    wrapper = "fn state_header(v0:mutbuf) -> (u64) effects(read,write,trap) entry(start)\nblock start(v0:mutbuf)\n  v1:u64 = call(v0) {\"function\":\"ua2019_state_header\"}\n  v2:u64 = const() {\"value\":0}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 size(v0) previous(v1)\nblock previous(v4:u64)\n  ret(v4)\nblock size(v5:mutbuf)\n  v6:usize = buffer.len(v5)\n  v7:u64 = int.cast(v6) {\"mode\":\"wrap\"}\n  v8:u64 = const() {\"value\":0}\n  v9:bool = compare.eq(v7,v8)\n  branch v9 empty() family(v5)\nblock empty()\n  v10:u64 = const() {\"value\":0}\n  ret(v10)\nblock family(v11:mutbuf)\n  v12:u64 = const() {\"value\":4088}\n  v13:u64 = call(v11,v12) {\"function\":\"getw\"}\n  v14:u64 = const() {\"value\":0}\n  v15:bool = compare.eq(v13,v14)\n  v16:u64 = const() {\"value\":217}\n  v17:bool = compare.eq(v13,v16)\n  v18:u64 = const() {\"value\":220}\n  v19:bool = compare.eq(v13,v18)\n  v20:bool = bool.or(v17,v19)\n  v21:bool = bool.or(v15,v20)\n  v22:u64 = const() {\"value\":0}\n  v23:u64 = const() {\"value\":7}\n  v24:u64 = select(v21,v22,v23)\n  ret(v24)\nend\n".encode()
    predecessor_prefix = "fn ua2019_state_header(v0:mutbuf) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf)\n  v1:usize = buffer.len(v0)\n  v2:u64 = int.cast(v1) {\"mode\":\"wrap\"}\n  v3:u64 = const() {\"value\":0}\n  v4:bool = compare.eq(v2,v3)\n  branch v4 b1(v0) b2(v0)\nblock b1(v5:mutbuf)\n  v7:u64 = const() {\"value\":0}\n  ret(v7)\nblock b2(v6:mutbuf)\n  v8:usize = buffer.len(v6)\n  v9:u64 = int.cast(v8) {\"mode\":\"wrap\"}\n  v10:u64 = const() {\"value\":139264}\n  v11:u64 = const() {\"value\":2352}\n  v12:u64 = int.add.wrap(v10,v11)\n  v13:u64 = const() {\"value\":131072}\n  v14:u64 = int.add.wrap(v12,v13)\n  v15:bool = compare.lt(v9,v14)\n  branch v15 b3(v6) b4(v6)\nblock b3(v16:mutbuf)\n  v18:u64 = const() {\"value\":7}\n  ret(v18)\nblock b4(v17:mutbuf)\n  v19:u64 = call(v17) {\"function\":\"so_state_header\"}\n  v20:u64 = const() {\"value\":0}\n  v21:bool = compare.ne(v19,v20)\n  branch v21 b6(v17,v21) b5(v17)\nblock b5(v22:mutbuf)\n  v26:u64 = const() {\"value\":64}\n  v27:u64 = call(v22,v26) {\"function\":\"getw\"}\n  v28:u64 = const() {\"value\":3616483195992888392}\n  v29:bool = compare.ne(v27,v28)\n  jump b6(v22,v29)\nblock b6(v24:mutbuf,v25:bool)\n  branch v25 b7(v24) b8(v24)\nblock b7(v30:mutbuf)\n  v32:u64 = const() {\"value\":7}\n  ret(v32)\n".encode()
    need(bodies["state_header"] == wrapper,
         "all instructions and branches of the actual strengthening wrapper")
    need(bodies["ua2019_state_header"].startswith(predecessor_prefix),
         "entire empty/size/backing/tag predecessor rejection path")
    call = re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')
    allowed = {
        "bit.and", "bit.or", "bool.or", "buffer.len", "buffer.load", "call",
        "compare.eq", "compare.ge", "compare.gt", "compare.lt", "compare.ne",
        "const", "int.add.wrap", "int.cast", "int.mul.wrap", "int.shl.checked",
        "int.shr.checked", "int.sub.wrap", "select",
    }
    pending = ["state_header", "so_state_header"]
    closure = {}
    while pending:
        name = pending.pop()
        if name in closure:
            continue
        need(name in expected_pins and name != "init_state", "every whole header callee declared")
        body = bodies[name]
        operations = set(re.findall(rb" = ([A-Za-z0-9_.]+)\(", body))
        need(operations and all(op.decode() in allowed for op in operations),
             "no writes, allocation, I/O, or unknown operations in the complete header closure")
        calls = sorted(set(x.decode() for x in call.findall(body)))
        need(all(x in expected_pins and x != "init_state" for x in calls),
             "every transitive reader remains within the whole pinned closure")
        closure[name] = dict(sha256=sha(body), calls=calls,
                             operations=sorted(x.decode() for x in operations))
        pending.extend(calls)
    need(set(closure) == set(expected_pins) - {"init_state"} and len(closure) == 11,
         "all eleven complete actual header reader functions reached")
    tag = original_source_tag(bodies, "init_state", "ua2019_state_header")
    need(len(tag) == 8 and int.from_bytes(tag, "little") == 3616483195992888392,
         "unchanged original tag extraction agrees with the complete actual producer")
    return tag, dict(
        schema="heptatorch.original35.actual-owner-tag-strengthening-wrapper.v1",
        actual_wrapper_sha256=sha(wrapper),
        complete_predecessor_sha256=sha(bodies["ua2019_state_header"]),
        predecessor_empty_size_backing_tag_prefix_sha256=sha(predecessor_prefix),
        complete_init_state_sha256=sha(bodies["init_state"]),
        format_tag=tag.decode("ascii"),
        complete_reader_closure=closure,
        original_tag_extractor_executed_unchanged=True,
        all_nonzero_predecessor_results_propagated_unchanged=True,
        no_wrapper_acceptance_after_predecessor_rejection=True,
        zero_length_owner_keeps_original_zero_result=True,
        nonempty_predecessor_success_minimum_bytes=272688,
        family_read_offset=4088, family_read_width=8,
        added_read_in_bounds_after_nonempty_predecessor_success=True,
        family_success_exact_u64_values=[0,217,220],
        all_other_u64_families_return_status=7,
        state_writes_in_complete_reader_closure=0,
        actual_original_84_word_observer_still_required=True,
        native_execution_performed=False, numerical_qualification_transferred=False)
