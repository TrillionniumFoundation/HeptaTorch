"""Admit actual successor constructor bodies without a historical build object.

Twenty-four complete constructor/helper bodies remain byte-identical to the
recovered canonical800 source. Three changed bodies have an explicit original35
source-domain proof. The original three reverse edits still execute unchanged
on recovered canonical800 bytes before actual constructor pins are returned.
"""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_PROJECT = "e26d967ee0b7ee1c1c5d9fec9147b44c9e5d13ab88d66301aada5760b54ab99d"
TRANSITION = "08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
REPLACEMENTS = (
    ("def checked_transition(build, bodies, published_pins, constructor_names):",
     "def checked_transition(canonical_source, bodies, published_pins, constructor_names):"),
    ('    reviewed_image = (build["source_sha256"], build["native_sha256"]) == OWNER800\n',
     '    require(sha(canonical_source) == OWNER800[0], "complete recovered canonical800 source")\n'
     '    reviewed_image = sha(canonical_source) == OWNER800[0]\n'),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor original35 constructor: " + message)


def load(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def source_reader(original):
    need(sha(original) == TRANSITION, "the complete unchanged original constructor transition")
    current = original
    for before, after in REPLACEMENTS:
        old, new = before.encode(), after.encode()
        need(current.count(old) == 1 and new not in current, "one exact source-only admission anchor")
        current = current.replace(old, new, 1)
    restored = current
    for before, after in reversed(REPLACEMENTS):
        old, new = before.encode(), after.encode()
        need(restored.count(new) == 1, "one exact source-only inverse anchor")
        restored = restored.replace(new, old, 1)
    need(restored == original, "all original transition bytes recovered")
    def definitions(raw):
        text = raw.decode()
        return {n.name:ast.get_source_segment(text, n)
                for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    old, new = definitions(original), definitions(current)
    need(old.keys() == new.keys()
         and [name for name in old if old[name] != new[name]] == ["checked_transition"],
         "all numeric-independent journal, owner and reverse-edit predicates stay exact")
    compile(current, "successor-source-only-constructor-reader", "exec", dont_inherit=True, optimize=0)
    return current, dict(original_sha256=sha(original), derived_sha256=sha(current),
        replacements=[dict(before=a, after=b, count=1) for a,b in REPLACEMENTS],
        changed_definitions=["checked_transition"], whole_file_inverse_exact=True,
        historical_build_object_supplied=False, native_execution_performed=False)


def checked_transition(build, bodies, published_pins, constructor_names,
                       repository, directory, inputs, original_checked_transition):
    need(not sys.flags.optimize and __debug__, "all original assertions enabled")
    repository, directory = Path(repository).resolve(strict=True), Path(directory).resolve(strict=True)
    need(HERE == repository / "tools/current_runtime/successor_admission",
         "physical actual successor helper location")
    inputs.bind(Path(__file__).resolve())
    original_path = repository / "tools/current_runtime/canonical933_constructor_admission/project.py"
    helper = load(original_path, inputs.bind(original_path, ORIGINAL_PROJECT),
                  "successor_frozen_constructor_domain")
    data = helper.contract(inputs.bind)
    runtime_path = HERE / "runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "successor_constructor_actual_runtime")
    profile = runtime.profile(inputs.bind)
    need(directory == Path(profile["build_directory"]), "the exact admitted actual cold build directory")
    need(json.loads(inputs.bind(directory / "build.json", profile["build_sha256"])) == build,
         "the passed build is the complete actual physical receipt")
    actual_build, canonical, inverse = runtime.bind_actual_build(directory, inputs)
    need(actual_build == build and sha(canonical) == CANONICAL
         and inverse["source_sha256"] == profile["source_sha256"]
         and inverse["canonical_source_sha256"] == CANONICAL
         and inverse["functions"] == profile["functions"]
         and inverse["canonical_functions"] == 800
         and inverse["whole_round_trip_exact"] is True
         and inverse["whole_source_inverse_exact"] is True
         and inverse["all_definitions_and_order_accounted_for"] is True
         and inverse["source_lineage_only"] is True
         and inverse["native_execution_performed"] is False
         and inverse["numerical_qualification_transferred"] is False,
         "the complete actual-to-original800 source inverse, without native PASS transfer")
    actual_source = inputs.bind(directory / "runtime.hepta", profile["source_sha256"])
    inputs.bind(directory / "heptatorch", profile["native_sha256"])
    actual = helper.parse_functions(actual_source, profile["functions"])
    need(actual == bodies, "every passed body equals the entire actual physical source")
    historical = helper.parse_functions(canonical, 800)
    published_path = repository / data["profile"]["relative"]
    published_raw = inputs.bind(published_path, helper.PROFILE_SHA)
    need(len(published_raw) == data["profile"]["bytes"], "all original published profile bytes")
    published = json.loads(published_raw)
    domain_path = HERE / "constructor_domain.py"
    domain = load(domain_path, inputs.bind(domain_path), "successor_actual_constructor_domain")
    pins_path = HERE / "constructor-domain-pins.json"
    inputs.bind(pins_path, domain.PINS_SHA)
    partition_path = repository / "tools/current_runtime/successor_image16_v1/fe_partition.py"
    guard_path = repository / "tools/current_runtime/successor_image16_v1/bounded_guard.py"
    inputs.bind(partition_path, domain.PARTITION_SHA)
    inputs.bind(guard_path, "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6")
    selected, actual_domain = domain.semantic_domain(
        actual, historical, published_pins, constructor_names, published, data,
        pins_path=pins_path, partition_path=partition_path, guard_path=guard_path)
    original_transition_path = repository / data["transition"]["relative"]
    transition_raw = inputs.bind(original_transition_path, TRANSITION)
    need(len(transition_raw) == data["transition"]["bytes"], "complete original transition source")
    original = load(original_transition_path, transition_raw, "successor_original_constructor_transition")
    need(original.OWNER800 == (CANONICAL, helper.HISTORICAL_IMAGE)
         and original.HELPERS == data["expected_helpers"]
         and set(original.EDITS) == set(data["required_reverse_edits"]),
         "all original helper pins and all three original reverse-edit domains")
    need(original_checked_transition.__code__ == original.checked_transition.__code__
         and original_checked_transition.__globals__["EDITS"] == original.EDITS
         and original_checked_transition.__globals__["HELPERS"] == original.HELPERS
         and original_checked_transition.__globals__["OWNER800"] == original.OWNER800,
         "the caller still supplies the entire unchanged original source transition")
    source_raw, derivation = source_reader(transition_raw)
    path = HERE / "constructor_source_reader.py"
    need(inputs.bind(path, sha(source_raw)) == source_raw,
         "the entire derived source-only reader exists at its true physical path")
    source_only = load(path, source_raw, "successor_physical_constructor_source_reader")
    pins, old_proof = source_only.checked_transition(
        canonical, historical, published["function_pins"], tuple(constructor_names))
    need(old_proof is not None
         and old_proof["constructor_reverse_edits"] == data["required_reverse_edits"]
         and old_proof["observed_helper_pins"] == data["expected_helpers"]
         and old_proof["previously_qualified_runtime_result_transferred"] is False
         and pins == {name:sha(historical[name]) for name in constructor_names},
         "all three unchanged source inverses yield the recovered canonical constructor pins")
    historical_constructor_pins = dict(pins)
    pins = {name:selected[name] for name in constructor_names}
    need(pins == {name:sha(actual[name]) for name in constructor_names},
         "actual constructor pins follow the explicit complete source-domain proof")
    proof = dict(old_proof)
    proof.update(schema="heptatorch.successor.original35-constructor-source-proof.v1",
        actual_build_sha256=profile["build_sha256"], actual_source_sha256=profile["source_sha256"],
        actual_native_sha256=profile["native_sha256"], actual_functions=profile["functions"],
        actual_units=profile["units"], actual_build_directory=str(directory),
        historical_subject="recovered canonical800 source only; no historical build object supplied",
        historical_source_sha256=CANONICAL, historical_build_object_supplied=False,
        complete_actual_source_inverse=inverse,
        unchanged_actual_and_recovered_body_sha256={name:selected[name] for name in selected
                                                   if name not in domain.CHANGED},
        actual_selected_function_pins=selected,
        historical_selected_function_pins={name:sha(historical[name]) for name in selected},
        historical_constructor_pins=historical_constructor_pins,
        actual_constructor_domain=actual_domain,
        selected_whole_bodies=27, original_transition_helper_sha256=TRANSITION,
        original_profile_sha256=helper.PROFILE_SHA, source_only_reader_derivation=derivation,
        source_only_reader_path=str(path), source_only_reader_sha256=sha(source_raw),
        physical_observation_still_required=data["physical_domain"],
        original_observe_frozen_domain_unchanged=True, source_admission_only=True,
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return pins, proof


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
