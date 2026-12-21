"""Narrow CPython controls for the real forwarding transformer; no native tools."""
import traceback


def verify(C, inputs, spec):
    pin = spec["dependencies"]["builder"]
    B = inputs.module(C.relative(C.ROOT, pin["path"]), pin,
                      "local_forwarder_control_original_parser")
    F = inputs.module(C.HERE / "forward.py", spec["local_inputs"]["forward.py"],
                      "local_forwarder_control_real_transformer")
    pin = spec["state_copy_parent"]["unit_source"]
    before = inputs.bind(C.relative(C.ROOT, pin["path"]), pin)
    forwarders = inputs.bind(C.HERE / "forwarders.hepta", spec["local_inputs"]["forwarders.hepta"])
    wanted = inputs.bind(C.HERE / "unit60.hepta", spec["candidate_unit"])
    after, complete = F.rewrite_unit(C, B, before, forwarders)
    C.need(after == wanted and complete["whole_inverse"]
           and complete["call_target_edits"] == 213 and complete["changed_old_bodies"] == 49
           and complete["external_reduction"] == 211,
           "actual CPython complete forward, inverse and declared cardinalities")
    outcomes = [{"label": "complete-real-transformer-positive",
                 "status": "PASS_SOURCE_ONLY", "whole_result": C.identity(after)}]

    def refusal(label, source, new, reason):
        caught = None
        try:
            F.rewrite_unit(C, B, source, new)
        except BaseException as error:
            caught = {"type": type(error).__name__, "message": str(error),
                      "traceback": traceback.format_exc()}
        C.need(caught is not None and caught["type"] == "ValueError"
               and reason in caught["message"], "specific real transformer refusal: " + label)
        outcomes.append({"label": label, "status": "EXPECTED_SOURCE_REFUSAL", "error": caught})

    wrong = forwarders.replace(b'call(v0,v1,v2) {"function":"putw"}',
                               b'call(v0,v2,v1) {"function":"putw"}', 1)
    C.need(wrong != forwarders, "exact wrong-order mutation")
    refusal("same-types-wrong-argument-order", before, wrong,
            "one call forwards exact ordered arguments and its own result")
    wrong = forwarders.replace(b"  ret(v3)\n", b"  ret(v2)\n", 1)
    C.need(wrong != forwarders, "exact wrong-result mutation")
    refusal("same-type-wrong-return-value", before, wrong,
            "one call forwards exact ordered arguments and its own result")
    wrong = forwarders.replace(b"v0:mutbuf", b"v0:readbuf", 2)
    C.need(wrong != forwarders, "exact wrong-buffer-ABI mutation")
    refusal("readbuf-is-not-mutbuf", before, wrong,
            "complete original target and forwarder typed ABI")
    parsed = B.parse_source(before, unit=True)
    old_shim = parsed["definitions"]["state_copy60200_getw"]
    wrong_shim = old_shim.replace(b"  ret(v2)\n", b"  ret(v1)\n", 1)
    C.need(old_shim != wrong_shim and before.count(old_shim) == 1,
           "complete original excluded shim mutation")
    refusal("excluded-getw-shim-must-still-forward-result",
            before.replace(old_shim, wrong_shim, 1), forwarders,
            "one call forwards exact ordered arguments and its own result")
    refusal("already-transformed-unit-cannot-be-applied-again", after, forwarders,
            "fixed complete57-body unit60")
    C.need(len(outcomes) == 6, "one whole positive and five specific source refusals")
    return {"schema": "heptatorch.state-copy60200.local-forwarders.CPython-controls.v1",
            "status": "PASS_SOURCE_ONLY", "complete_outcomes": outcomes,
            "complete_positive_result": C.identity(after), "whole_inverse": True,
            "native_executed": False, "Torch_executed": False,
            "source_controls_are_not_actual_behavior_or_stack_qualification": True}
