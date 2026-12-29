#!/usr/bin/env python3
"""Compose C32 rank-N unary cast/view routes with complete original guards.

Only explicit dtype 13 is added to the existing bounded half routes. Packed
complex-half accumulation adds real and imaginary lanes independently. The
unmodified complete110 driver retains all64 units, original14 limits and all
8950 SSA/CFG function bodies. Native qualification remains a separate gate.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

ASSEMBLER_SHA = "541110990f78ad847baea8279940e896c60b47cbe6caa5dc597c1f1175ca3e50"
PARENT_SHA = "b849858e27d5256e991cc19fbe623130cbd68c86b3f624dc3e60efc903fd63aa"


def replacement(body, before, after):
    a, b = before.encode(), after.encode()
    assert body.count(a) == 1, "unique complete edit: " + before
    at = body.index(a)
    changed = body[:at] + b + body[at + len(a):]
    assert changed[:at] + a + changed[at + len(b):] == body
    return changed


def native_edits(definitions):
    changed = {}

    def edit(name, before, after):
        changed[name] = replacement(changed.get(name, definitions[name]), before, after)

    def add_type(name, flag, expression, dtype, prefix):
        before = f"  {flag}:bool = {expression}\n"
        after = (f"  {prefix}_prior:bool = {expression}\n"
                 f"  {prefix}_thirteen:u64 = const() {{\"value\":13}}\n"
                 f"  {prefix}_complex:bool = compare.eq({dtype},{prefix}_thirteen)\n"
                 f"  {flag}:bool = bool.or({prefix}_prior,{prefix}_complex)\n")
        edit(name, before, after)

    # These gates retain the existing high-rank checks and complete graph,
    # geometry, birth, ownership, version and gradient-binding validation.
    gates = [
        ("leaf_requires_grad", "hho_leaf_half", "bool.or(hho_leaf_f16,hho_leaf_bf16)", "a7", "c32_leaf"),
        ("rankn_views_tensor", "hho_cfs_half", "bool.or(hho_cfs_f16,hho_cfs_bf16)", "cfs_dtype", "c32_view_source"),
        ("rankn_views_tensor", "hho_ces_half", "bool.or(hho_ces_f16,hho_ces_bf16)", "ces_dtype", "c32_view_edge"),
        ("rankn_to_copy_tensor", "hho_cs_half", "bool.or(hho_cs_f16,hho_cs_bf16)", "castad_cs_dtype", "c32_cast_source"),
        ("rankn_to_copy_tensor", "hho_co_half", "bool.or(hho_co_source_f16,hho_co_source_bf16)", "hho_co_dtype", "c32_cast_options"),
        ("rankn_to_copy_tensor", "hho_rg_half", "bool.or(hho_rg_source_f16,hho_rg_source_bf16)", "hho_rg_source_dtype", "c32_cast_record"),
        ("rankn_cast_ad_header_r46_v1", "hho_cp_half", "bool.or(hho_cp_f16,hho_cp_bf16)", "cp_dtype", "c32_cast_parent"),
        ("normalization_cast_selected_r46_v1", "hho_if_half", "bool.or(hho_if_f16,hho_if_bf16)", "hho_if_dtype", "c32_identity"),
        ("normalization_cast_backward_r46_v1", "hho_bf_half", "bool.or(hho_bf_f16,hho_bf_bf16)", "hho_bf_dtype", "c32_backward"),
        ("retainedlayout_leaf_valid", "r41_double", "bool.and(hh196_leaf_lower,hh196_leaf_upper)", "r41_dtype", "c32_retained_leaf"),
        ("retainedlayout_gradient_valid", "a52", "bool.and(hh196_grad_lower,hh196_grad_upper)", "a7", "c32_retained_gradient"),
        ("strided60015_header", "av17", "bool.and(hh196_header_lower,hh196_header_upper)", "av11", "c32_strided_header"),
        ("strided60015_shape_equal", "hh196_shape_half", "bool.and(hh196_shape_lower,hh196_shape_upper)", "a6", "c32_shape"),
        ("r41_rankn_strided_header", "hh196_header_half", "bool.and(hh196_header_lower,hh196_header_upper)", "av11", "c32_rankn_header"),
        ("r43_view_edge_epoch_valid", "hhet_half", "bool.and(hhet_lower,hhet_upper)", "hhet_dtype", "c32_view_epoch"),
        ("stridedretain60025_root_structure", "hh196_named_half", "bool.and(hh196_named_lower,hh196_named_upper)", "r43_origin_dtype", "c32_named"),
        ("stridedretain60025_readonly_root_structure", "hh196_named_half", "bool.and(hh196_named_lower,hh196_named_upper)", "r43_origin_dtype", "c32_named"),
        ("r45_leaf_view_state_mode", "a249", "bool.and(hh196_view_lower,hh196_view_upper)", "a220", "c32_view_state"),
        ("r45_leaf_view_root_basic", "hh196_r45_half", "bool.and(hh196_r45_lower,hh196_r45_upper)", "rv_dtype", "c32_view_child"),
        ("scanad3845_basic", "hh196_child_half", "bool.and(hh196_child_lower,hh196_child_upper)", "rv_dtype", "c32_child"),
        ("stridedlayout60021_reduce", "hh196_rs_half", "bool.and(hh196_rs_lower,hh196_rs_upper)", "hh196_rs_dtype", "c32_reduce_scope"),
    ]
    for gate in gates:
        add_type(*gate)

    # Geometry remains bounded to rank <=64 and checks every shape/stride and
    # private geometry hold. C32 is added only above the inline rank threshold.
    for name in ("ranknf64suffix_geometry", "u1542_rankn_adview_geometry_valid",
                 "strided60015_gradient_structure"):
        edit(name, "  v364:bool = bool.and(v361,v363)\n",
             "  c32_geometry_prior:bool = bool.and(v361,v363)\n"
             "  c32_geometry_four:u64 = const() {\"value\":4}\n"
             "  c32_geometry_high:bool = compare.gt(rank_data,c32_geometry_four)\n"
             "  c32_geometry_thirteen:u64 = const() {\"value\":13}\n"
             "  c32_geometry_type:bool = compare.eq(v359,c32_geometry_thirteen)\n"
             "  c32_geometry_new:bool = bool.and(c32_geometry_high,c32_geometry_type)\n"
             "  v364:bool = bool.or(c32_geometry_prior,c32_geometry_new)\n")

    # Restrict the new scanad admission to a plain leaf/gradient descriptor;
    # scan/product nodes retain their original dtype admission.
    for name, getw in (("scanad3845_basic", "r43_local_getw_alpha_f64_partition_r39_v1"),
                       ("r45_leaf_view_root_basic", "r45_leaf_view_getw")):
        edit(name, "  hh196_basic_half:bool = bool.and(hh196_basic_lower,hh196_basic_upper)\n",
             "  c32_basic_prior:bool = bool.and(hh196_basic_lower,hh196_basic_upper)\n"
             "  c32_basic_thirteen:u64 = const() {\"value\":13}\n"
             "  c32_basic_type:bool = compare.eq(v8,c32_basic_thirteen)\n"
             "  c32_basic_kind_offset:u64 = const() {\"value\":40}\n"
             "  c32_basic_kind_at:u64 = int.add.wrap(v4,c32_basic_kind_offset)\n"
             f"  c32_basic_kind:u64 = call(metadata_s,c32_basic_kind_at) {{\"function\":\"{getw}\"}}\n"
             "  c32_basic_leaf:bool = compare.eq(c32_basic_kind,v9)\n"
             "  c32_basic_selected:bool = bool.and(c32_basic_type,c32_basic_leaf)\n"
             "  hh196_basic_half:bool = bool.or(c32_basic_prior,c32_basic_selected)\n")

    # Storage width stays four bytes. The arithmetic tag must remain 13 so
    # accumulation never treats the packed two-half word as one float32.
    for name, block in (("strided60015_scatter", "start"),
                        ("strided60015_add_gradient", "begin")):
        edit(name,
             f"  hh196_{block}_arithmetic_tag:u64 = select(hh196_{block}_half,{block}_num_dtype,hh196_{block}_original_width)\n",
             f"  c32_{block}_thirteen:u64 = const() {{\"value\":13}}\n"
             f"  c32_{block}_selected:bool = compare.eq({block}_num_dtype,c32_{block}_thirteen)\n"
             f"  c32_{block}_typed:bool = bool.or(hh196_{block}_half,c32_{block}_selected)\n"
             f"  hh196_{block}_arithmetic_tag:u64 = select(c32_{block}_typed,{block}_num_dtype,hh196_{block}_original_width)\n")

    edit("strided_numeric_real_add_v1",
         "  branch hh196_is_half hh196_half_add(hh196_hl,hh196_hr,hh196_ht,hh196_hm) single(hh196_hl,hh196_hr,hh196_hm)\n",
         "  branch hh196_is_half hh196_half_add(hh196_hl,hh196_hr,hh196_ht,hh196_hm) c32_select(hh196_hl,hh196_hr,hh196_ht,hh196_hm)\n"
         "block c32_select(c32_sl:u64,c32_sr:u64,c32_st:u64,c32_sm:u64)\n"
         "  c32_thirteen:u64 = const() {\"value\":13}\n"
         "  c32_selected:bool = compare.eq(c32_st,c32_thirteen)\n"
         "  branch c32_selected c32_components(c32_sl,c32_sr,c32_sm) single(c32_sl,c32_sr,c32_sm)\n"
         "block c32_components(c32_cl:u64,c32_cr:u64,c32_cm:u64)\n"
         "  c32_mask:u64 = const() {\"value\":65535}\n"
         "  c32_shift:u64 = const() {\"value\":16}\n"
         "  c32_five:u64 = const() {\"value\":5}\n"
         "  c32_left_real:u64 = bit.and(c32_cl,c32_mask)\n"
         "  c32_right_real:u64 = bit.and(c32_cr,c32_mask)\n"
         "  c32_left_imag:u64 = int.shr.checked(c32_cl,c32_shift)\n"
         "  c32_right_imag:u64 = int.shr.checked(c32_cr,c32_shift)\n"
         "  c32_lr32:u64 = call(c32_left_real,c32_five) {\"function\":\"half_mul_to_f32\"}\n"
         "  c32_rr32:u64 = call(c32_right_real,c32_five) {\"function\":\"half_mul_to_f32\"}\n"
         "  c32_li32:u64 = call(c32_left_imag,c32_five) {\"function\":\"half_mul_to_f32\"}\n"
         "  c32_ri32:u64 = call(c32_right_imag,c32_five) {\"function\":\"half_mul_to_f32\"}\n"
         "  c32_one:u64 = const() {\"value\":1}\n"
         "  c32_reduction:bool = compare.eq(c32_cm,c32_one)\n"
         "  branch c32_reduction c32_reduce(c32_lr32,c32_rr32,c32_li32,c32_ri32) c32_accumulate(c32_lr32,c32_rr32,c32_li32,c32_ri32)\n"
         "block c32_reduce(c32_rlr:u64,c32_rrr:u64,c32_rli:u64,c32_rri:u64)\n"
         "  c32_rreal:u64 = call(c32_rlr,c32_rrr) {\"function\":\"to_sum_first_add\"}\n"
         "  c32_rimag:u64 = call(c32_rli,c32_rri) {\"function\":\"to_sum_first_add\"}\n"
         "  jump c32_pack(c32_rreal,c32_rimag)\n"
         "block c32_accumulate(c32_alr:u64,c32_arr:u64,c32_ali:u64,c32_ari:u64)\n"
         "  c32_areal:u64 = call(c32_alr,c32_arr) {\"function\":\"scalar_add_preserving_bits\"}\n"
         "  c32_aimag:u64 = call(c32_ali,c32_ari) {\"function\":\"scalar_add_preserving_bits\"}\n"
         "  jump c32_pack(c32_areal,c32_aimag)\n"
         "block c32_pack(c32_pr:u64,c32_pi:u64)\n"
         "  c32_pzero:u64 = const() {\"value\":0}\n"
         "  c32_pfive:u64 = const() {\"value\":5}\n"
         "  c32_pnan:u64 = const() {\"value\":32704}\n"
         "  c32_pshift:u64 = const() {\"value\":16}\n"
         "  c32_pre:u64 = call(c32_pr,c32_pzero,c32_pfive,c32_pnan) {\"function\":\"half_mul_cast\"}\n"
         "  c32_pim:u64 = call(c32_pi,c32_pzero,c32_pfive,c32_pnan) {\"function\":\"half_mul_cast\"}\n"
         "  c32_phigh:u64 = int.shl.checked(c32_pim,c32_pshift)\n"
         "  c32_result:u64 = bit.or(c32_pre,c32_phigh)\n"
         "  ret(c32_result)\n")
    # The native graph lease reader already admits rank-N cast outputs. Add
    # C32 leaf/view endpoints under the same bounded rank and kind checks.
    edit("native_half_owned_graph_type_admit_r47_v1",
         "  high_half_node:bool = bool.and(half,high_leaf_view)\n",
         "  c32_high_leaf_type:bool = bool.or(half,high_complex_half)\n"
         "  high_half_node:bool = bool.and(c32_high_leaf_type,high_leaf_view)\n")
    edit("capacity_graph_classification_shared_r46_v1",
         "  cxg_complex_inline:bool = bool.and(cxg_complex_type,half_gcl_inline)\n",
         "  c32_class_original:bool = bool.and(cxg_complex_type,half_gcl_inline)\n"
         "  c32_class_thirteen:u64 = const() {\"value\":13}\n"
         "  c32_class_type:bool = compare.eq(gcl_dtype,c32_class_thirteen)\n"
         "  c32_class_high_named:bool = bool.and(c32_class_type,high_gcl_named_rank)\n"
         "  cxg_complex_inline:bool = bool.or(c32_class_original,c32_class_high_named)\n")
    # The enclosing ax_fields admits exactly 5,6,7,8,13. The wrapped interval
    # test excludes only 7 and 8, preserving their inline-rank restriction.
    # Reusing the existing one keeps this large reader below original SSA2047.
    edit("native_f32_owned_graph_query_r46_v1",
         '  cxq_half_last:u64 = const() {"value":6}\n'
         '  cxq_half_dtype:bool = compare.le(cxq_al_dtype,cxq_half_last)\n',
         '  cxq_half_last:u64 = const() {"value":7}\n'
         '  al_one:u64 = const() {"value":1}\n'
         '  c32_ax_type_delta:u64 = int.sub.wrap(cxq_al_dtype,cxq_half_last)\n'
         '  cxq_half_dtype:bool = compare.gt(c32_ax_type_delta,al_one)\n')
    edit("native_f32_owned_graph_query_r46_v1",
         '  al_flags:u64 = call(al_s,al_flags_at) {"function":"getw"}\n'
         '  al_one:u64 = const() {"value":1}\n',
         '  al_flags:u64 = call(al_s,al_flags_at) {"function":"getw"}\n')
    # Releasing the view's Tensor row changes the root's complete incoming
    # census. As with the existing high-rank f64 path, validate the tracked C32
    # root while that row is live, then use the stable generation-bound release.
    edit("ua2019_tensor_row_release",
         '  nf_selected:bool = bool.and(nf_pair,nf_created)\n',
         '  c32_release_original:bool = bool.and(nf_pair,nf_created)\n'
         '  c32_release_thirteen:u64 = const() {"value":13}\n'
         '  c32_release_type:bool = compare.eq(nf_dtype,c32_release_thirteen)\n'
         '  c32_release_high:bool = bool.and(nf_high,c32_release_type)\n'
         '  c32_release_tracked:bool = bool.and(c32_release_high,r41_selected)\n'
         '  nf_selected:bool = bool.or(c32_release_original,c32_release_tracked)\n')
    assert len(changed) == 28, sorted(changed)
    return changed


def main():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--assembler", required=True, type=Path)
    a, rest = p.parse_known_args()
    raw = a.assembler.read_bytes()
    assert len(raw) == 17870 and hashlib.sha256(raw).hexdigest() == ASSEMBLER_SHA
    text = raw.decode()
    for before, after in (
        ('(4461, 44278, 211471), "exact source-v3"', '(4461, 44278, 211493), "exact source-v6"'),
        ('"complex32_complete_native_routes_r47_v1"', '"complex32_rankn_native_routes_r47_v1"'),
        ('"r47.complex32-native-integration.index.v3"', '"r47.complex32-rankn-native.index.v1"'),
        ('"exact seven function changes"', '"exact selected rank-N function changes"'),
        ('"PASS_C32_COMPLETE110_ROUTES_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"',
         '"PASS_C32_RANKN_COMPLETE110_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"'),
    ):
        assert text.count(before) == 1
        text = text.replace(before, after, 1)
    driver = types.ModuleType("complete_original_c32_rankn_driver")
    driver.__file__ = str(a.assembler)
    exec(compile(text, str(a.assembler), "exec"), driver.__dict__)
    driver.PARENT_SHA = PARENT_SHA
    driver.native_edits = native_edits
    driver.client_edit = lambda value: (value, {"unchanged_tensor_client": True})
    sys.argv = [sys.argv[0]] + rest
    driver.main()
    output = Path(rest[rest.index("--output") + 1])
    generator = Path(__file__).read_bytes()
    record = {"assembler": {"path": str(a.assembler), "bytes": len(raw), "sha256": ASSEMBLER_SHA},
              "generator": {"path": str(Path(__file__).absolute()), "bytes": len(generator),
                            "sha256": hashlib.sha256(generator).hexdigest()},
              "parent_index_sha256": PARENT_SHA,
              "native_qualification": None}
    with (output / "RANKN_DRIVER_BINDING.json").open("x") as stream:
        json.dump(record, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
