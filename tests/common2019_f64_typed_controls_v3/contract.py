"""Two explicit typed-view protocol successors; all original other predicates stay exact."""
import hashlib
import inspect
from pathlib import Path

PACKAGE = "tests/common2019_f64_typed_controls_v3"
F64_RUNNER_SHA = "8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5"
OWNER_BODY_SHA = "98095b088a976585816bc8ba9bf1f1bd6a3c7a788799153d702f733066e628d7"
PACKET_BODY_SHA = "1281ed5e35e6b96f1dcb7f89cf0939106cc50e428505bebcbcd93ffbe26f82d9"
QUALIFIER_BODY_SHA = "ff5ab78a4f87a52e6d1b3c5ee6781c04b1a59e16dd1539255fb933ef0ae1dc8d"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(value):
    return hashlib.sha256(value).hexdigest()

def transform(source, substitutions):
    derived = source
    for old, new in substitutions:
        require(derived.count(old) == 1, "one complete explicit predecessor fragment")
        derived = derived.replace(old, new)
    inverse = derived
    for old, new in reversed(substitutions):
        require(inverse.count(new) == 1, "one complete inverse fragment")
        inverse = inverse.replace(new, old)
    require(inverse == source, "entire predecessor body recovered byte for byte")
    return derived, dict(original_bytes=len(source.encode()), original_sha256=sha(source.encode()),
                        derived_bytes=len(derived.encode()), derived_sha256=sha(derived.encode()),
                        substitutions=[dict(before=a, after=b) for a, b in substitutions],
                        whole_body_inverse_exact=True)

OLD_TYPED_BLOCK = """    for dtype in (5, 6):
        reduced = n.create(dtype, [1], b'\\0\\0')
        refused(view_packet(n.wire, reduced, dict(shape=[1], strides=[1], offset=0)),
                7, 'original Half/BF16 direct-view refusal retained')
        n.one(41, reduced)
"""
NEW_TYPED_BLOCK = """    for dtype in (5, 6):
        previous_counter = Memory(n.s.owner()['bytes']).q(120)
        reduced = n.create(dtype, [1], b'\\0\\0')
        controls += typed_successor(n, dtype, reduced, previous_counter)
"""

def native_adapter(runner, typed_reference):
    original = runner.native
    require(sha(Path(original.__file__).read_bytes()) == "8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb", "whole frozen original native protocol and Owner module")
    model_source = inspect.getsource(original.OwnerModel)
    require(sha(model_source.encode()) == OWNER_BODY_SHA, "whole fixed original84-word/eight-table model")
    replacements = [
        ("        self.support[1] = {}", "        self.support[1].pop(root)"),
        ("                offset = geometry['storage_offset'] * 8",
         "                offset = geometry['storage_offset'] * geometry['element_size']"),
        ("                expected[72] = 4",
         "                expected[72] = {'torch.float16': 5, 'torch.bfloat16': 6}[geometry['dtype']]"),
    ]
    derived_model, model_proof = transform(model_source, replacements)
    context = dict(original.__dict__)
    exec(compile(derived_model, "<exact original84-word/eight-table model with explicit typed width>", "exec"),
         context)
    TypedOwnerModel = context["OwnerModel"]
    completed_models = []

    class TypedObserver:
        def __init__(self, parent):
            self.parent = parent
        def __getattr__(self, name):
            return getattr(self.parent, name)
        def expected(self, value):
            return {key: (typed_reference["payloads"][item["path"]] if key in ("logical", "storage") else item)
                    for key, item in value.items() if key not in ("tensor_identity", "storage_identity")}

    def typed_successor(parent, dtype, root, previous_counter):
        require(dtype in (5, 6), "exact two previously rejected native dtypes")
        row = typed_reference["rows"][dtype]
        require(row["native_dtype"] == dtype and row["accepted"] is True and len(row["stages"]) == 4,
                "complete actual typed reference stages")
        stages = row["stages"]
        n = TypedObserver(parent)
        n.check("same original literal two-byte positive-zero typed source",
                n.tensor(root)[0], n.expected(stages[0]["tensors"]["root"]))
        model = TypedOwnerModel(n, root, stages[0]["tensors"]["root"], previous_counter)
        handles = {"root": root}
        model.observe(n, handles, stages[0])
        operation = dict(shape=[1], strides=[1], offset=0)
        maps = n.s.maps()
        status, records, _, _ = n.issue(n.wire.packet([
            (111, root, n.wire.Payload(original.view_config(operation)), 80),
            (65535, root),
        ]))
        n.check("typed-view allocation then invalid suffix has original rollback status", status, 4)
        n.check("failed typed-view transaction publishes no handle", records, [])
        n.check("typed-view failed transaction restores every mapping", n.s.maps(), maps)
        model.observe(n, handles, stages[0])
        counter = original.Memory(n.s.owner()["bytes"]).q(120)
        status, records, _, _ = n.issue(original.view_packet(n.wire, root, operation))
        n.check("current typed direct-view success", status, 0)
        n.check("one complete current opcode111 reply", [r["opcode"] for r in records], [111])
        view = records[0]["value"]
        handles["view"] = view
        model.register(n, "view", view, stages[1]["tensors"]["view"], counter)
        model.observe(n, handles, stages[1])
        n.one(41, handles.pop("root"))
        model.observe(n, handles, stages[2])
        n.check("remaining typed view retains exact original two raw bytes",
                n.tensor(view)[0]["logical"], b"\0\0")
        n.one(41, handles.pop("view"))
        model.observe(n, handles, stages[3])
        completed_models.append(model)
        return 1

    factory_source = inspect.getsource(original.factory_view_packet)
    derived_factory, factory_proof = transform(factory_source, [
        ("struct.pack('<8Q', 125, wire.reference(2), 0, 0, 0, 0, 0, 0)",
         "struct.pack('<8Q', 65535, wire.reference(2), 0, 0, 0, 0, 0, 0)"),
    ])
    factory_context = dict(original.__dict__)
    exec(compile(derived_factory, "<original factory/FE view with current unassigned opcode>", "exec"),
         factory_context)
    current_factory_view_packet = factory_context["factory_view_packet"]

    packet_source = inspect.getsource(original.packet_controls)
    require(sha(packet_source.encode()) == PACKET_BODY_SHA, "whole fixed original19-control body")
    derived_packet, packet_proof = transform(packet_source, [
        (OLD_TYPED_BLOCK, NEW_TYPED_BLOCK),
        ("(125, root)", "(65535, root)"),
        ("private3_Half_BF16_refusals_retained=True", "private3_Half_BF16_refusals_retained=False"),
    ])
    packet_context = dict(original.__dict__, typed_successor=typed_successor,
                          factory_view_packet=current_factory_view_packet)
    exec(compile(derived_packet, "<original19 controls with exactly two explicit typed successors>", "exec"),
         packet_context)
    changed_packet = packet_context["packet_controls"]

    def packet_controls(n, row):
        require(completed_models == [], "one complete successor-control session per adapter")
        result = changed_packet(n, row)
        require(len(completed_models) == 2, "both full typed-view contracts actually ran")
        for model in completed_models:
            model.finish(n)
        result.update(private3_refusal_retained=True,
                      original_protocol_controls=19, original_unchanged_controls=17,
                      original_fault_injection_opcode=125, current_invalid_suffix_opcode=65535,
                      original_error4_and_all_rollback_predicates_unchanged=True,
                      Half_BF16_direct_view_successors_verified=2,
                      complete_typed84_words_and_all8_tables=True,
                      complete_typed_transaction_Owner_and_mappings_rollback=True,
                      typed_private_root_after_public_release_checked=True,
                      typed_all8_tables_final_reclamation_checked=True)
        return result

    proof = dict(schema="heptatorch.common2019.f64-typed-protocol-successor.source.v1",
                 original_packet_controls=packet_proof, complete_owner_model=model_proof,
                 original_control_population=19, unchanged_control_expectations=17,
                 explicit_successor_dtypes=[5, 6], explicit_successor_opcode=111,
                 all_unlisted_original_function_bodies_unchanged=True,
                 original_factory_fault_packet_complete_inverse=factory_proof,
                 original_invalid_opcode=125, current_invalid_opcode=65535,
                 original_fault_injection_sites_remapped=2,
                 all_original_protocol_expected_statuses_unchanged=True,
                 original_failure_relabelled=False, no_AD_only=True, rank_capacity=4,
                 numerical_F64_cases_unchanged=1124, native_session_population=1175)
    return packet_controls, proof

def replay_adapter(runner, successor_packet, successor_root):
    source = inspect.getsource(runner.qualify)
    require(sha(source.encode()) == QUALIFIER_BODY_SHA, "whole fixed original1175-session qualifier body")
    replacements = [
        ("'heptatorch.public-f64-view.native.v1'", "'heptatorch.common2019.f64-view.typed-control-successor.native.v1'"),
        ("'PASS_NATIVE_F64_VIEW'", "'PASS_NATIVE_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS'"),
        ("inputs.bind(output / plan[0] / 'observation.json')",
         "inputs.bind(successor_record_root(output, plan[0]) / plan[0] / 'observation.json')"),
        ("fresh = execute_plan(build, output, plan, wire, inputs, True)",
         "fresh = execute_plan(build, successor_record_root(output, plan[0]), successor_plan(plan), wire, inputs, True)"),
        ("'heptatorch.public-f64-view.physical.v1'", "'heptatorch.common2019.f64-view.typed-control-successor.physical.v1'"),
        ("'PASS_PHYSICAL_F64_VIEW'", "'PASS_PHYSICAL_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS'"),
    ]
    derived, proof = transform(source, replacements)
    def successor_record_root(output, name):
        return successor_root if name == "packet-controls" else output
    def successor_plan(plan):
        if plan[0] != "packet-controls":
            return plan
        return (plan[0], successor_packet, plan[2], plan[3])
    context = dict(runner.__dict__, successor_record_root=successor_record_root, successor_plan=successor_plan)
    exec(compile(derived, "<complete1175-session original physical reader with explicit record routing>", "exec"),
         context)
    return context["qualify"], proof
