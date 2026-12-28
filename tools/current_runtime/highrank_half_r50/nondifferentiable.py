"""Native stop-gradient casts and empty gradient queries for checked half leaves."""
SOURCE = "tools/current_runtime/source"
RUNTIME = SOURCE + "/runtime.hepta"

GRAD_BEFORE = b'''  branch integral integral_rank(ig_s,ig_handle,ig_node,integral_pointer) complex_type(ig_s,ig_handle,ig_node,integral_type)
'''
GRAD_AFTER = b'''  branch integral integral_rank(ig_s,ig_handle,ig_node,integral_pointer) h50_half_gradient_select(ig_s,ig_handle,ig_node,integral_type,integral_pointer)
block h50_half_gradient_select(h50_gs:mutbuf,h50_gh:u64,h50_gn:u64,h50_gdt:u64,h50_gp:u64)
  h50_gfive:u64 = const() {"value":5}
  h50_gsix:u64 = const() {"value":6}
  h50_gfour:u64 = const() {"value":4}
  h50_gf16:bool = compare.eq(h50_gdt,h50_gfive)
  h50_gbf16:bool = compare.eq(h50_gdt,h50_gsix)
  h50_ghalf:bool = bool.or(h50_gf16,h50_gbf16)
  h50_grank:u64 = call(h50_gs,h50_gp) {"function":"getw"}
  h50_ghigh:bool = compare.gt(h50_grank,h50_gfour)
  h50_gselected:bool = bool.and(h50_ghalf,h50_ghigh)
  branch h50_gselected h50_half_gradient_validate(h50_gs,h50_gh,h50_gn,h50_gdt) complex_type(h50_gs,h50_gh,h50_gn,h50_gdt)
block h50_half_gradient_validate(h50_gvs:mutbuf,h50_gvh:u64,h50_gvn:u64,h50_gvdt:u64)
  h50_gvalid:u64 = call(h50_gvs,h50_gvn) {"function":"rankn_descriptor_valid"}
  h50_gone:u64 = const() {"value":1}
  h50_gokay:bool = compare.eq(h50_gvalid,h50_gone)
  branch h50_gokay h50_half_gradient_empty(h50_gvs,h50_gvh,h50_gvn,h50_gvdt) complex_type(h50_gvs,h50_gvh,h50_gvn,h50_gvdt)
block h50_half_gradient_empty(h50_es:mutbuf,h50_eh:u64,h50_en:u64,h50_edt:u64)
  h50_ep:u64 = call(h50_es,h50_en) {"function":"dptr"}
  h50_e24:u64 = const() {"value":24}
  h50_e40:u64 = const() {"value":40}
  h50_e64:u64 = const() {"value":64}
  h50_e360:u64 = const() {"value":360}
  h50_e384:u64 = const() {"value":384}
  h50_e392:u64 = const() {"value":392}
  h50_ea24:u64 = int.add.wrap(h50_ep,h50_e24)
  h50_ea40:u64 = int.add.wrap(h50_ep,h50_e40)
  h50_ea64:u64 = int.add.wrap(h50_ep,h50_e64)
  h50_ea360:u64 = int.add.wrap(h50_ep,h50_e360)
  h50_ea384:u64 = int.add.wrap(h50_ep,h50_e384)
  h50_ea392:u64 = int.add.wrap(h50_ep,h50_e392)
  h50_egradient:u64 = call(h50_es,h50_ea24) {"function":"getw"}
  h50_ekind:u64 = call(h50_es,h50_ea40) {"function":"getw"}
  h50_eroot:u64 = call(h50_es,h50_ea64) {"function":"getw"}
  h50_eflag:u64 = call(h50_es,h50_ea360) {"function":"getw"}
  h50_ebound:u64 = call(h50_es,h50_ea384) {"function":"getw"}
  h50_ebirth:u64 = call(h50_es,h50_ea392) {"function":"getw"}
  h50_ehistory:u64 = bit.or(h50_egradient,h50_ekind)
  h50_ebinding:u64 = bit.or(h50_eflag,h50_ebound)
  h50_ebound_history:u64 = bit.or(h50_ebinding,h50_ebirth)
  h50_eall:u64 = bit.or(h50_ehistory,h50_ebound_history)
  h50_ezero:u64 = const() {"value":0}
  h50_eempty:bool = compare.eq(h50_eall,h50_ezero)
  h50_eown:bool = compare.eq(h50_eroot,h50_en)
  h50_eokay:bool = bool.and(h50_eempty,h50_eown)
  branch h50_eokay zero() complex_type(h50_es,h50_eh,h50_en,h50_edt)
'''
CAST_BEFORE = b'''  castad_cs_selected:bool = bool.and(castad_cs_real,castad_cs_tracked)
'''
CAST_AFTER = b'''  h50_cfive:u64 = const() {"value":5}
  h50_csix:u64 = const() {"value":6}
  h50_ctwo:u64 = const() {"value":2}
  h50_cnine:u64 = const() {"value":9}
  h50_ctwelve:u64 = const() {"value":12}
  h50_cf16:bool = compare.eq(castad_cs_dtype,h50_cfive)
  h50_cbf16:bool = compare.eq(castad_cs_dtype,h50_csix)
  h50_chalf:bool = bool.or(h50_cf16,h50_cbf16)
  h50_cbool:bool = compare.eq(castad_cs_target,castad_cs_one)
  h50_ci64:bool = compare.eq(castad_cs_target,h50_ctwo)
  h50_csmall_low:bool = compare.ge(castad_cs_target,h50_cnine)
  h50_csmall_high:bool = compare.le(castad_cs_target,h50_ctwelve)
  h50_csmall:bool = bool.and(h50_csmall_low,h50_csmall_high)
  h50_cpair:bool = bool.or(h50_cbool,h50_ci64)
  h50_cinteger:bool = bool.or(h50_cpair,h50_csmall)
  h50_cstop:bool = bool.and(h50_chalf,h50_cinteger)
  h50_cadmitted:bool = bool.or(castad_cs_real,h50_cstop)
  castad_cs_selected:bool = bool.and(h50_cadmitted,castad_cs_tracked)
'''

BACKWARD_TYPE_BEFORE = b'''  umeta_accepted:bool = bool.and(umeta_untracked,umeta_float)
'''
BACKWARD_TYPE_AFTER = b'''  h50_bone:u64 = const() {"value":1}
  h50_btwo:u64 = const() {"value":2}
  h50_bfive:u64 = const() {"value":5}
  h50_bsix:u64 = const() {"value":6}
  h50_bnine:u64 = const() {"value":9}
  h50_btwelve:u64 = const() {"value":12}
  h50_bthirteen:u64 = const() {"value":13}
  h50_bf16:bool = compare.eq(umeta_dtype,h50_bfive)
  h50_bbf16:bool = compare.eq(umeta_dtype,h50_bsix)
  h50_bc32:bool = compare.eq(umeta_dtype,h50_bthirteen)
  h50_bhalf:bool = bool.or(h50_bf16,h50_bbf16)
  h50_breduced:bool = bool.or(h50_bhalf,h50_bc32)
  h50_bbool:bool = compare.eq(umeta_dtype,h50_bone)
  h50_bi64:bool = compare.eq(umeta_dtype,h50_btwo)
  h50_bsmall_min:bool = compare.ge(umeta_dtype,h50_bnine)
  h50_bsmall_max:bool = compare.le(umeta_dtype,h50_btwelve)
  h50_bsmall:bool = bool.and(h50_bsmall_min,h50_bsmall_max)
  h50_binteger_pair:bool = bool.or(h50_bbool,h50_bi64)
  h50_binteger:bool = bool.or(h50_binteger_pair,h50_bsmall)
  h50_badded:bool = bool.or(h50_breduced,h50_binteger)
  h50_bsupported:bool = bool.or(umeta_float,h50_badded)
  umeta_accepted:bool = bool.and(umeta_untracked,h50_bsupported)
'''
BACKWARD_SEED_BEFORE = b'''  branch uv_plain untracked_shape(uv_s,uv_handle,uv_seedhandle,uv_retain,uv_node,uv_seed) previous(uv_s,uv_handle,uv_seedhandle,uv_retain)
'''
BACKWARD_SEED_AFTER = b'''  h50_bdt:u64 = call(uv_s,uv_node) {"function":"tensor_dtype"}
  h50_bz:u64 = const() {"value":0}
  h50_b4:u64 = const() {"value":4}
  h50_bisf32:bool = compare.eq(h50_bdt,h50_bz)
  h50_bisf64:bool = compare.eq(h50_bdt,h50_b4)
  h50_boldtype:bool = bool.or(h50_bisf32,h50_bisf64)
  branch h50_boldtype h50_untracked_seed_previous(uv_s,uv_handle,uv_seedhandle,uv_retain,uv_node,uv_seed,uv_plain) h50_untracked_seed_descriptor(uv_s,uv_handle,uv_seedhandle,uv_retain,uv_node,uv_seed,h50_bdt)
block h50_untracked_seed_previous(h50_os:mutbuf,h50_oh:u64,h50_osh:u64,h50_or:u64,h50_on:u64,h50_oseed:u64,h50_oplain:bool)
  branch h50_oplain untracked_shape(h50_os,h50_oh,h50_osh,h50_or,h50_on,h50_oseed) previous(h50_os,h50_oh,h50_osh,h50_or)
block h50_untracked_seed_descriptor(h50_ds:mutbuf,h50_dh:u64,h50_dsh:u64,h50_dr:u64,h50_dn:u64,h50_dseed:u64,h50_ddt:u64)
  h50_dvalid:u64 = call(h50_ds,h50_dseed) {"function":"rankn_descriptor_valid"}
  h50_done:u64 = const() {"value":1}
  h50_dokay:bool = compare.eq(h50_dvalid,h50_done)
  branch h50_dokay h50_untracked_seed_category(h50_ds,h50_dh,h50_dsh,h50_dr,h50_dn,h50_dseed,h50_ddt) previous(h50_ds,h50_dh,h50_dsh,h50_dr)
block h50_untracked_seed_category(h50_ts:mutbuf,h50_th:u64,h50_tsh:u64,h50_tr:u64,h50_tn:u64,h50_tseed:u64,h50_tdt:u64)
  h50_tseed_dt:u64 = call(h50_ts,h50_tseed) {"function":"tensor_dtype"}
  h50_tseven:u64 = const() {"value":7}
  h50_teight:u64 = const() {"value":8}
  h50_tthirteen:u64 = const() {"value":13}
  h50_toutput_complex:bool = compare.eq(h50_tdt,h50_tthirteen)
  h50_tc64:bool = compare.eq(h50_tseed_dt,h50_tseven)
  h50_tc128:bool = compare.eq(h50_tseed_dt,h50_teight)
  h50_tc32:bool = compare.eq(h50_tseed_dt,h50_tthirteen)
  h50_tcomplex_pair:bool = bool.or(h50_tc64,h50_tc128)
  h50_tseed_complex:bool = bool.or(h50_tcomplex_pair,h50_tc32)
  h50_tone:u64 = const() {"value":1}
  h50_tzero:u64 = const() {"value":0}
  h50_toutput_class:u64 = select(h50_toutput_complex,h50_tone,h50_tzero)
  h50_tseed_class:u64 = select(h50_tseed_complex,h50_tone,h50_tzero)
  h50_tcategory:bool = compare.eq(h50_toutput_class,h50_tseed_class)
  branch h50_tcategory untracked_shape(h50_ts,h50_th,h50_tsh,h50_tr,h50_tn,h50_tseed) previous(h50_ts,h50_th,h50_tsh,h50_tr)
'''

SPECS = [
    ("gradient_get_public", "scan3920v1_28.hepta",
     "1d5aeb04459b4501f151fda1999b4417676c93a688ebf164b8cec76c9df6c22c",
     [(GRAD_BEFORE, GRAD_AFTER)]),
    ("rankn_to_copy_tensor", "scan3920v1_08.hepta",
     "ed0126ae3cf439a552db03b41acd24a1b2a90b12a5dc6f536ef65948479538bd",
     [(CAST_BEFORE, CAST_AFTER)]),
    ("backward_command", "scan3920v1_21.hepta",
     "37e0af221b1e1f07bb46727e6e62b2384c812daea0d89f3bb03d45057fc15c48",
     [(BACKWARD_TYPE_BEFORE, BACKWARD_TYPE_AFTER), (BACKWARD_SEED_BEFORE, BACKWARD_SEED_AFTER)]),
]

def apply(files, parsed, need, pin):
    changed = {}
    for name, unit, digest, edits in SPECS:
        before = parsed["definitions"][name]
        need(pin(before)["sha256"] == digest, "nondifferentiable function preimage: " + name)
        after = before
        for old, new in edits:
            need(after.count(old) == 1, "exact function edit: " + name)
            after = after.replace(old, new, 1)
        inverse = after
        for old, new in reversed(edits):
            need(inverse.count(new) == 1, "exact function inverse: " + name)
            inverse = inverse.replace(new, old, 1)
        need(inverse == before, "complete function inverse: " + name)
        owner = SOURCE + "/units/" + unit
        for member in (RUNTIME, owner):
            need(files[member].count(before) == 1, "definition custody: " + member)
            files[member] = files[member].replace(before, after, 1)
        changed[name] = {"owner": owner, "before": pin(before), "after": pin(after)}
    return changed

