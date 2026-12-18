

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
