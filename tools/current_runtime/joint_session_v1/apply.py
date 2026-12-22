#!/usr/bin/env python3
"""Compose exact SGD, softmax VJPs, and capability discovery on the newer peer runtime."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from composition import Composition, require

PARENT_SOURCE = "73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586"
PARENT_MANIFEST = "a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c"
FEATURE_BITS = 2003


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    home = Path(__file__).resolve().parent.parent
    c = Composition(args.parent, PARENT_SOURCE, PARENT_MANIFEST)
    require(c.parent_summary["functions"] == 3889, "complete newer peer source required")

    def function(capsule, name):
        return c.bind(home / capsule / "functions" / (name + ".hepta"))

    before = b'  v141:u64 = call(v122,v139) {"function":"mulf"}\n  v142:u64 = call(v140,v141) {"function":"subf"}\n'
    after = b'  v141:u64 = call(v122) {"function":"negf"}\n  v142:u64 = call(v139,v141,v140) {"function":"tsgd_ieee_fma32"}\n'
    c.replace("f64sgd2971_previous_sgd", before, after)
    require(c.definitions["f64sgd2971_previous_sgd"] == function("sgd_f32_exact_v1", "f64sgd2971_previous_sgd"),
            "exact F32 arithmetic body differs")

    step = c.old["f64sgd2971_step"]
    for before, after in (
        (b"fn f64sgd2971_step(", b"fn f64sgd_scalar64_step_v1("),
        (b'const() {"value":2139095039}', b'const() {"value":9218868437227405311}'),
        (b'const() {"value":2147483648}', b'const() {"value":9223372036854775808}'),
        (b"v14:bool = compare.eq(v12,v13)", b"v14:bool = compare.le(v12,v13)"),
        (b'v39:u64 = call(begin_lr) {"function":"widen32"}', b"v39:u64 = bit.or(begin_lr,begin_lr)"),
    ):
        require(step.count(before) == 1, "scalar64 parent delta changed")
        step = step.replace(before, after)
    require(step == function("sgd_f64_scalar64_v1", "f64sgd_scalar64_step_v1"), "scalar64 derivation differs")
    old_gate = b'v1:u64 = call(start_s,start_node) {"function":"f64ad_node_valid"}'
    new_gate = b'v1:u64 = call(start_s,start_node) {"function":"sgd_f64_node_valid_v1"}'
    require(step.count(old_gate) == 1, "scalar64 entry gate changed")
    step = step.replace(old_gate, new_gate)
    require(step == function("sgd_f32_exact_v1", "f64sgd_scalar64_step_v1"), "scalar64 leaf validator differs")
    c.add("f64sgd_scalar64_step_v1", step, "scan3920v1_23")
    scalar_command = function("sgd_f64_scalar64_v1", "sgd_scalar64_command_v1")
    legacy_opcode, joint_opcode = b'const() {"value":60130}', b'const() {"value":61130}'
    require(scalar_command.count(legacy_opcode) == 1, "scalar64 reply opcode changed")
    c.add("sgd_scalar64_command_v1", scalar_command.replace(legacy_opcode, joint_opcode), c.ownership["command"])
    c.replace("f64ad_audit_node", old_gate, new_gate)
    c.replace("f64_dtype_audit",
              b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafviewad_requires_v1"}',
              b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafview_valid_v1"}')
    c.add("sgd_f64_node_valid_v1", function("sgd_f32_exact_v1", "sgd_f64_node_valid_v1"), c.ownership["f64ad_audit_node"])
    for name in ("f64ad_audit_node", "f64_dtype_audit"):
        require(c.definitions[name] == function("sgd_f32_exact_v1", name), "leaf validator delta differs: " + name)
    c.ownership["ranknmmad3128_audit_private"] = "scan3920v1_20"
    # The newer peer already fills all 256 signatures in unit 22. These two
    # exported functions have no local callers; moving their complete bodies
    # makes room for the exact F32 math imports without changing any budget.
    c.ownership["owned_adam_config"] = "scan3920v1_24"
    c.ownership["scalar_i64_decimal_command"] = "scan3920v1_23"

    for name in ("classndlog3613_backward_exp", "classndlog3613_backward_value"):
        raw = function("softmax_axis_backward_v1", name)
        require(c.builder.HEADER.match(raw).groups() == c.builder.HEADER.match(c.old[name]).groups(),
                "softmax function signature differs")
        c.definitions[name] = raw

    capability = function("runtime_capabilities_v1", "runtime_capabilities_command_v1")
    before = ('const() {"value":%d}' % ((0x48544331 << 32) | 65)).encode()
    after = ('const() {"value":%d}' % ((0x48544331 << 32) | FEATURE_BITS)).encode()
    require(capability.count(before) == 1, "capability feature word changed")
    c.add("runtime_capabilities_command_v1", capability.replace(before, after), c.ownership["command"])

    original = c.old["command"]
    marker = b"entry(gradient_layout_dispatch)\n"
    require(original.count(marker) == 1, "peer command entry changed")
    routing = b'''entry(joint_dispatch)
block joint_dispatch(js_r:readbuf,js_o:mutbuf,js_s:mutbuf,js_rec:u64,js_at:u64,js_floor:u64)
  js_opcode:u64 = call(js_r,js_rec) {"function":"getr"}
  js_cap_code:u64 = const() {"value":61000}
  js_cap_selected:bool = compare.eq(js_opcode,js_cap_code)
  branch js_cap_selected joint_cap_selected(js_r,js_o,js_s,js_rec,js_at) joint_sgd_dispatch(js_r,js_o,js_s,js_rec,js_at,js_floor,js_opcode)
block joint_cap_selected(jc_r:readbuf,jc_o:mutbuf,jc_s:mutbuf,jc_rec:u64,jc_at:u64)
  jc_reply:u64 = call(jc_r,jc_o,jc_s,jc_rec,jc_at) {"function":"runtime_capabilities_command_v1"}
  ret(jc_reply)
block joint_sgd_dispatch(jd_r:readbuf,jd_o:mutbuf,jd_s:mutbuf,jd_rec:u64,jd_at:u64,jd_floor:u64,jd_opcode:u64)
  jd_sgd_code:u64 = const() {"value":61130}
  jd_sgd_selected:bool = compare.eq(jd_opcode,jd_sgd_code)
  branch jd_sgd_selected joint_sgd_selected(jd_r,jd_o,jd_s,jd_rec,jd_at) gradient_layout_dispatch(jd_r,jd_o,jd_s,jd_rec,jd_at,jd_floor)
block joint_sgd_selected(jp_r:readbuf,jp_o:mutbuf,jp_s:mutbuf,jp_rec:u64,jp_at:u64)
  jp_reply:u64 = call(jp_r,jp_o,jp_s,jp_rec,jp_at) {"function":"sgd_scalar64_command_v1"}
  ret(jp_reply)
'''
    old_header = original.split(b" entry(", 1)[0]
    new_header = old_header.replace(b"gl_", b"js_")
    c.definitions["command"] = original.replace(marker, routing).replace(old_header, new_header, 1)
    require(c.definitions["command"].replace(routing, marker).replace(new_header, old_header, 1) == original,
            "command wrapper inverse differs")
    require(len(c.definitions) == 3893, "unexpected complete function count")
    report = c.write(args.output, "-joint-session-v1", {
        "feature_bits": FEATURE_BITS, "capability_protocol_version": 1,
        "canonical_opcodes": {"capabilities": 61000, "f64_sgd_scalar64": 61130},
        "peer_control_opcodes_preserved": {"grad_mode": 60130, "resize": 60132, "gradient_layout_event": 60133},
        "canonical_peer_source_preserved_except_declared_deltas": True,
        "numerical_qualification_executed": False,
    })
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "changed_units", "feature_bits")}, sort_keys=True))


if __name__ == "__main__":
    main()
