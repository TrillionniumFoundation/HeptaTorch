"use strict";
function buildPermuteCandidate(input, readWhole, U, G) {
  let checks=0; const check=(ok,label)=>{checks++;if(!ok)throw new Error(label);};
  const expected={
  "schema": "heptatorch.native-permute.candidate-input.v1",
  "parent_source_publication": "0f65949fafdec90976b30d1bce92a4d6ad5b9f9d",
  "roles": {
    "source": {
      "role": "source",
      "path": "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json",
      "blob_sha": "c94d35bc60516b83316abdb89c28e8f8280645ee",
      "bytes": 174623,
      "sha256": "2a3f0530ce07f749344b123b9bfd25dc525803015affcff346c0d1107bde1447"
    },
    "unit41": {
      "role": "unit41",
      "path": "tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta",
      "blob_sha": "b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3",
      "bytes": 371085,
      "sha256": "a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"
    },
    "unit54": {
      "role": "unit54",
      "path": "tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta",
      "blob_sha": "1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20",
      "bytes": 270875,
      "sha256": "8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"
    },
    "runtime": {
      "role": "runtime",
      "path": "tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py",
      "blob_sha": "99b4b66b42e1c9d2ea614ed3f9fbd8e0907cfcca",
      "bytes": 121262,
      "sha256": "98a86a894bbcf93dccb8233e95bfedce2e07a3ecccaf5bd6c6ef0b4622f3781d"
    },
    "unit08": {
      "role": "unit08",
      "path": "tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta",
      "blob_sha": "f9788b96840b0bf71fa069f4d2d140491243b030",
      "bytes": 421144,
      "sha256": "b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"
    },
    "unit55": {
      "role": "unit55",
      "path": "tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta",
      "blob_sha": "e715ef5447cf7ea3e738bc9cbb4038831f715ed6",
      "bytes": 298832,
      "sha256": "fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"
    }
  }
};
  check(JSON.stringify(input)===JSON.stringify(expected),"exact fixed six complete inputs");
  const raw={}; for(const role of Object.keys(expected.roles)){const pin=expected.roles[role];const text=readWhole(role,pin);check(typeof text==="string","whole UTF8 "+role);check(G(text,U)===pin.blob_sha,"Git identity "+role);check(JSON.stringify(U.identity(text))===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),"whole identity "+role);raw[role]=text;}
  const source=JSON.parse(raw.source); check(source.complete_counts.core_functions===4005 && source.complete_counts.native_definitions===4033 && source.complete_counts.objects===64,"exact parent function/object counts");
  const rows=[
  {
    "name": "f64permview_source_v1",
    "unit": "unit41",
    "edits": [
      {
        "before": "  branch pv3 layout(s,node) no()\n",
        "after": "  branch pv3 layout(s,node) permutation(s,node)\n"
      },
      {
        "before": "block no()\n",
        "after": "block permutation(pms:mutbuf,pmn:u64)\n  pm_valid:u64 = call(pms,pmn) {\"function\":\"f64permview_valid_v1\"}\n  pm_one:u64 = const() {\"value\":1}\n  pm_ok:bool = compare.eq(pm_valid,pm_one)\n  branch pm_ok dense_view(pms,pmn) no()\nblock dense_view(pds:mutbuf,pdn:u64)\n  pd_dense:u64 = call(pds,pdn) {\"function\":\"is_dense\"}\n  pd_one:u64 = const() {\"value\":1}\n  pd_ok:bool = compare.eq(pd_dense,pd_one)\n  branch pd_ok unique(pds,pdn) no()\nblock unique(pus:mutbuf,pun:u64)\n  pu_unique:u64 = call(pus,pun) {\"function\":\"f64stridedview_unique_v1\"}\n  ret(pu_unique)\nblock no()\n"
      }
    ]
  },
  {
    "name": "f64permview_valid_v1",
    "unit": "unit41",
    "edits": [
      {
        "before": "fn f64permview_valid_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64)\n  pv1:u64 = call(s,node) {\"function\":\"f64permview_plain_v1\"}\n  pv2:u64 = const() {\"value\":1}\n  pv3:bool = compare.eq(pv1,pv2)\n  branch pv3 parent(s,node) no()\nblock parent(ps:mutbuf,pn:u64)\n  pv4:u64 = const() {\"value\":48}\n  pv5:u64 = call(ps,pn,pv4) {\"function\":\"cumprodad3845_field\"}\n  pv6:u64 = call(ps,pv5) {\"function\":\"f64cloneview_parent_v1\"}\n  ret(pv6)\nblock no()\n  pv7:u64 = const() {\"value\":0}\n  ret(pv7)\nend\n",
        "after": "fn f64permview_valid_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64)\n  jump chain(s,node,node)\nblock chain(cs:mutbuf,cn:u64,cb:u64)\n  cv_zero:u64 = const() {\"value\":0}\n  cv_live:bool = compare.gt(cb,cv_zero)\n  branch cv_live inspect(cs,cn,cb) no()\nblock inspect(ins:mutbuf,inn:u64,inb:u64)\n  cv_plain:u64 = call(ins,inn) {\"function\":\"f64permview_plain_v1\"}\n  cv_one:u64 = const() {\"value\":1}\n  cv_ok:bool = compare.eq(cv_plain,cv_one)\n  branch cv_ok parent(ins,inn,inb) no()\nblock parent(ps:mutbuf,pn:u64,pb:u64)\n  cv_parent_offset:u64 = const() {\"value\":48}\n  cv_parent:u64 = call(ps,pn,cv_parent_offset) {\"function\":\"cumprodad3845_field\"}\n  cv_parent_zero:u64 = const() {\"value\":0}\n  cv_positive:bool = compare.gt(cv_parent,cv_parent_zero)\n  cv_older:bool = compare.lt(cv_parent,pn)\n  cv_link:bool = bool.and(cv_positive,cv_older)\n  branch cv_link kind(ps,cv_parent,pb) no()\nblock kind(ks:mutbuf,kn:u64,kb:u64)\n  cv_kind_offset:u64 = const() {\"value\":40}\n  cv_kind:u64 = call(ks,kn,cv_kind_offset) {\"function\":\"cumprodad3845_field\"}\n  cv_view:u64 = const() {\"value\":44}\n  cv_is_view:bool = compare.eq(cv_kind,cv_view)\n  cv_step:u64 = const() {\"value\":1}\n  cv_next:u64 = int.sub.wrap(kb,cv_step)\n  branch cv_is_view chain(ks,kn,cv_next) terminal(ks,kn)\nblock terminal(ts:mutbuf,tn:u64)\n  cv_result:u64 = call(ts,tn) {\"function\":\"f64cloneview_parent_v1\"}\n  ret(cv_result)\nblock no()\n  cv_no:u64 = const() {\"value\":0}\n  ret(cv_no)\nend\n"
      }
    ]
  },
  {
    "name": "f64permview_relation_v1",
    "unit": "unit41",
    "edits": [
      {
        "before": "  pv48:bool = compare.eq(pv47,pv43)\n",
        "after": "  pr_root_positive:bool = compare.gt(pv47,pv1)\n  pr_root_older:bool = compare.lt(pv47,node)\n  pv48:bool = bool.and(pr_root_positive,pr_root_older)\n"
      },
      {
        "before": "  branch pv63 layout(ps,pn,pp) no()\n",
        "after": "  branch pv63 parent_kind(ps,pn,pp) no()\n"
      },
      {
        "before": "block layout(ls:mutbuf,ln:u64,lp:u64)\n",
        "after": "block parent_kind(pks:mutbuf,pkn:u64,pkp:u64)\n  pr_kind_offset:u64 = const() {\"value\":40}\n  pr_kind:u64 = call(pks,pkp,pr_kind_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_view:u64 = const() {\"value\":44}\n  pr_is_view:bool = compare.eq(pr_kind,pr_view)\n  branch pr_is_view view_layout(pks,pkn,pkp) layout(pks,pkn,pkp)\nblock view_layout(vls:mutbuf,vln:u64,vlp:u64)\n  pr_requires_offset:u64 = const() {\"value\":32}\n  pr_requires:u64 = call(vls,vlp,pr_requires_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_one:u64 = const() {\"value\":1}\n  pr_tracked:bool = compare.eq(pr_requires,pr_one)\n  pr_alias_offset:u64 = const() {\"value\":408}\n  pr_alias:u64 = call(vls,vlp,pr_alias_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_is_alias:bool = compare.eq(pr_alias,pr_one)\n  pr_flags_offset:u64 = const() {\"value\":664}\n  pr_flags:u64 = call(vls,vlp,pr_flags_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_flags_ok:bool = compare.eq(pr_flags,pr_one)\n  pr_count_offset:u64 = const() {\"value\":8}\n  pr_count:u64 = call(vls,vln,pr_count_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_parent_count:u64 = call(vls,vlp,pr_count_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_limit:u64 = const() {\"value\":256}\n  pr_small:bool = compare.le(pr_count,pr_limit)\n  pr_parent_small:bool = compare.le(pr_parent_count,pr_limit)\n  pr_shape0:bool = bool.and(pr_tracked,pr_is_alias)\n  pr_shape1:bool = bool.and(pr_shape0,pr_flags_ok)\n  pr_shape2:bool = bool.and(pr_shape1,pr_small)\n  pr_shape3:bool = bool.and(pr_shape2,pr_parent_small)\n  branch pr_shape3 view_roots(vls,vln,vlp,pr_count,pr_parent_count) no()\nblock view_roots(vrs:mutbuf,vrn:u64,vrp:u64,vrc:u64,vrpc:u64)\n  pr_parent_root:u64 = call(vrs,vrp) {\"function\":\"to_view_base_node\"}\n  pr_child_root:u64 = call(vrs,vrn) {\"function\":\"to_view_base_node\"}\n  pr_zero:u64 = const() {\"value\":0}\n  pr_root_live:bool = compare.gt(pr_parent_root,pr_zero)\n  pr_same_root:bool = compare.eq(pr_child_root,pr_parent_root)\n  pr_version_offset:u64 = const() {\"value\":656}\n  pr_saved_version:u64 = call(vrs,vrn,pr_version_offset) {\"function\":\"cumprodad3845_field\"}\n  pr_current_version:u64 = call(vrs,vrn) {\"function\":\"tversion\"}\n  pr_version_ok:bool = compare.le(pr_saved_version,pr_current_version)\n  pr_roots0:bool = bool.and(pr_root_live,pr_same_root)\n  pr_roots1:bool = bool.and(pr_roots0,pr_version_ok)\n  branch pr_roots1 view_unique(vrs,vrn,vrp,vrc,vrpc) no()\nblock view_unique(vus:mutbuf,vun:u64,vup:u64,vuc:u64,vupc:u64)\n  pr_unique:u64 = call(vus,vup) {\"function\":\"f64stridedview_unique_v1\"}\n  pr_unique_one:u64 = const() {\"value\":1}\n  pr_unique_ok:bool = compare.eq(pr_unique,pr_unique_one)\n  pr_initial:u64 = const() {\"value\":0}\n  branch pr_unique_ok outer(vus,vun,vup,vuc,vupc,pr_initial) no()\nblock layout(ls:mutbuf,ln:u64,lp:u64)\n"
      }
    ]
  },
  {
    "name": "f64permview_accumulate_v1",
    "unit": "unit41",
    "edits": [
      {
        "before": "  branch pv16 retain_clone(vs,vn,vg,vb) no()\n",
        "after": "  branch pv16 retain_clone(vs,vn,vg,vb) permutation(vs,vn,vg,vb,vk)\n"
      },
      {
        "before": "block retain_clone(rcs:mutbuf,rcn:u64,rcg:u64,rcb:u64)\n",
        "after": "block permutation(pvs:mutbuf,pvn:u64,pvg:u64,pvb:u64,pvk:u64)\n  pa_view:u64 = const() {\"value\":44}\n  pa_is_view:bool = compare.eq(pvk,pa_view)\n  branch pa_is_view pullback(pvs,pvn,pvg,pvb) no()\nblock pullback(pbs:mutbuf,pbn:u64,pbg:u64,pbb:u64)\n  pa_gradient:u64 = call(pbs,pbn,pbg) {\"function\":\"f64permview_gradient_v1\"}\n  pa_zero:u64 = const() {\"value\":0}\n  pa_has_gradient:bool = compare.ne(pa_gradient,pa_zero)\n  branch pa_has_gradient retain_view(pbs,pbn,pbg,pbb,pa_gradient) no()\nblock retain_view(rvs:mutbuf,rvn:u64,rvg:u64,rvb:u64,rvm:u64)\n  pa_retained:u64 = call(rvs,rvn,rvg) {\"function\":\"f64binaryad_retain\"}\n  pa_one:u64 = const() {\"value\":1}\n  pa_retain_ok:bool = compare.eq(pa_retained,pa_one)\n  branch pa_retain_ok previous(rvs,rvn,rvm,rvb) no()\nblock retain_clone(rcs:mutbuf,rcn:u64,rcg:u64,rcb:u64)\n"
      }
    ]
  },
  {
    "name": "sd_permute_tensor",
    "unit": "unit54",
    "edits": [
      {
        "before": "  v7:u64 = call(v0,v6) {\"function\":\"valid_f32\"}\n",
        "after": "  v7:u64 = call(v0,v6) {\"function\":\"valid\"}\n"
      },
      {
        "before": "  branch v9 b1(v0) b2(v0,v2,v3,v4,v5,v6)\n",
        "after": "  branch v9 b1(v0) pm_dtype(v0,v2,v3,v4,v5,v6)\n"
      },
      {
        "before": "block b2(v17:mutbuf,v19:u64,v20:u64,v21:u64,v22:u64,v23:u64)\n",
        "after": "block pm_dtype(pds:mutbuf,pdr:u64,pdd:u64,pdsh:u64,pdst:u64,pdn:u64)\n  pd_dtype:u64 = call(pds,pdn) {\"function\":\"tensor_dtype\"}\n  pd_f64:u64 = const() {\"value\":4}\n  pd_is_f64:bool = compare.eq(pd_dtype,pd_f64)\n  branch pd_is_f64 pm_requires(pds,pdr,pdd,pdsh,pdst,pdn) pm_f32(pds,pdr,pdd,pdsh,pdst,pdn,pd_dtype)\nblock pm_f32(pfs:mutbuf,pfr:u64,pfd:u64,pfsh:u64,pfst:u64,pfn:u64,pft:u64)\n  pf_zero:u64 = const() {\"value\":0}\n  pf_ok:bool = compare.eq(pft,pf_zero)\n  branch pf_ok b2(pfs,pfr,pfd,pfsh,pfst,pfn) b3(pfs)\nblock pm_requires(prs:mutbuf,prr:u64,prd:u64,prsh:u64,prst:u64,prn:u64)\n  pr_ptr:u64 = call(prs,prn) {\"function\":\"dptr\"}\n  pr_offset:u64 = const() {\"value\":32}\n  pr_address:u64 = int.add.wrap(pr_ptr,pr_offset)\n  pr_flag:u64 = call(prs,pr_address) {\"function\":\"getw\"}\n  pr_zero:u64 = const() {\"value\":0}\n  pr_plain:bool = compare.eq(pr_flag,pr_zero)\n  branch pr_plain b2(prs,prr,prd,prsh,prst,prn) pm_tracked(prs,prr,prd,prsh,prst,prn,pr_flag)\nblock pm_tracked(pts:mutbuf,ptrank:u64,ptdims:u64,ptshape:u64,ptstride:u64,ptnode:u64,ptflag:u64)\n  pt_one:u64 = const() {\"value\":1}\n  pt_exact:bool = compare.eq(ptflag,pt_one)\n  branch pt_exact pm_source(pts,ptrank,ptdims,ptshape,ptstride,ptnode) b7(pts)\nblock pm_source(pss:mutbuf,psr:u64,psd:u64,pssh:u64,psst:u64,psn:u64)\n  ps_source:u64 = call(pss,psn) {\"function\":\"f64permview_source_v1\"}\n  ps_one:u64 = const() {\"value\":1}\n  ps_ok:bool = compare.eq(ps_source,ps_one)\n  branch ps_ok b2(pss,psr,psd,pssh,psst,psn) pm_view_source(pss,psr,psd,pssh,psst,psn)\nblock pm_view_source(pvss:mutbuf,pvsr:u64,pvsd:u64,pvssh:u64,pvsst:u64,pvsn:u64)\n  pvs_valid:u64 = call(pvss,pvsn) {\"function\":\"f64permview_valid_v1\"}\n  pvs_one:u64 = const() {\"value\":1}\n  pvs_ok:bool = compare.eq(pvs_valid,pvs_one)\n  branch pvs_ok pm_unique_source(pvss,pvsr,pvsd,pvssh,pvsst,pvsn) b7(pvss)\nblock pm_unique_source(puss:mutbuf,pusr:u64,pusd:u64,pussh:u64,pusst:u64,pusn:u64)\n  pus_unique:u64 = call(puss,pusn) {\"function\":\"f64stridedview_unique_v1\"}\n  pus_one:u64 = const() {\"value\":1}\n  pus_ok:bool = compare.eq(pus_unique,pus_one)\n  branch pus_ok b2(puss,pusr,pusd,pussh,pusst,pusn) b7(puss)\nblock b2(v17:mutbuf,v19:u64,v20:u64,v21:u64,v22:u64,v23:u64)\n"
      },
      {
        "before": "block b17(v269:mutbuf,v273:u64,v274:u64,v275:u64,v277:u64,v278:u64,v279:u64)\n  v284:u64 = const() {\"value\":48}\n  v285:u64 = call(v269,v275,v277,v273,v274,v284) {\"function\":\"shape_alias\"}\n  v286:u64 = const() {\"value\":0}\n  v287:bool = compare.eq(v285,v286)\n  branch v287 b18(v269) b19(v269,v278,v279,v285)\n",
        "after": "block b17(v269:mutbuf,v273:u64,v274:u64,v275:u64,v277:u64,v278:u64,v279:u64)\n  pm_result_dtype:u64 = call(v269,v275) {\"function\":\"tensor_dtype\"}\n  pm_result_f64:u64 = const() {\"value\":4}\n  pm_result_is_f64:bool = compare.eq(pm_result_dtype,pm_result_f64)\n  branch pm_result_is_f64 pm_allocate(v269,v275,v277,v273,v274) pm_original_alias(v269,v273,v274,v275,v277,v278,v279)\nblock pm_original_alias(pos:mutbuf,posh:u64,post:u64,pop:u64,por:u64,popk:u64,poneg:u64)\n  v284:u64 = const() {\"value\":48}\n  v285:u64 = call(pos,pop,por,posh,post,v284) {\"function\":\"shape_alias\"}\n  v286:u64 = const() {\"value\":0}\n  v287:bool = compare.eq(v285,v286)\n  branch v287 b18(pos) b19(pos,popk,poneg,v285)\nblock pm_allocate(pas:mutbuf,pap:u64,par:u64,pash:u64,past:u64)\n  pa_zero:u64 = const() {\"value\":0}\n  pa_dtype:u64 = const() {\"value\":4}\n  pa_output:u64 = call(pas,par,pash,pa_zero,pa_zero,pa_dtype) {\"function\":\"typed_descriptor\"}\n  pa_created:bool = compare.ne(pa_output,pa_zero)\n  branch pa_created pm_count(pas,pap,past,pa_output) b18(pas)\nblock pm_count(pcs:mutbuf,pcp:u64,pcst:u64,pco:u64)\n  pc_parent_ptr:u64 = call(pcs,pcp) {\"function\":\"dptr\"}\n  pc_output_ptr:u64 = call(pcs,pco) {\"function\":\"dptr\"}\n  pc_offset:u64 = const() {\"value\":8}\n  pc_parent_address:u64 = int.add.wrap(pc_parent_ptr,pc_offset)\n  pc_output_address:u64 = int.add.wrap(pc_output_ptr,pc_offset)\n  pc_parent_count:u64 = call(pcs,pc_parent_address) {\"function\":\"getw\"}\n  pc_output_count:u64 = call(pcs,pc_output_address) {\"function\":\"getw\"}\n  pc_equal:bool = compare.eq(pc_parent_count,pc_output_count)\n  branch pc_equal pm_alias(pcs,pcp,pcst,pco,pc_parent_ptr,pc_output_ptr) b16(pcs)\nblock pm_alias(pals:mutbuf,palp:u64,palst:u64,palo:u64,palpp:u64,palop:u64)\n  pal_bound:u64 = call(pals,palo,palp) {\"function\":\"bind_alias\"}\n  pal_one:u64 = const() {\"value\":1}\n  pal_ok:bool = compare.eq(pal_bound,pal_one)\n  branch pal_ok pm_fields(pals,palp,palst,palo,palpp,palop) b18(pals)\nblock pm_fields(pfls:mutbuf,pflp:u64,pflst:u64,pflo:u64,pflpp:u64,pflop:u64)\n  pfl_data_offset:u64 = const() {\"value\":16}\n  pfl_parent_data_address:u64 = int.add.wrap(pflpp,pfl_data_offset)\n  pfl_output_data_address:u64 = int.add.wrap(pflop,pfl_data_offset)\n  pfl_data:u64 = call(pfls,pfl_parent_data_address) {\"function\":\"getw\"}\n  pfl_data_set:u64 = call(pfls,pfl_output_data_address,pfl_data) {\"function\":\"putw\"}\n  pfl_base_offset:u64 = const() {\"value\":64}\n  pfl_base_address:u64 = int.add.wrap(pflop,pfl_base_offset)\n  pfl_base_set:u64 = call(pfls,pfl_base_address,pflo) {\"function\":\"putw\"}\n  pfl_requires_offset:u64 = const() {\"value\":32}\n  pfl_parent_requires_address:u64 = int.add.wrap(pflpp,pfl_requires_offset)\n  pfl_output_requires_address:u64 = int.add.wrap(pflop,pfl_requires_offset)\n  pfl_requires:u64 = call(pfls,pfl_parent_requires_address) {\"function\":\"getw\"}\n  pfl_requires_set:u64 = call(pfls,pfl_output_requires_address,pfl_requires) {\"function\":\"putw\"}\n  pfl_index:u64 = const() {\"value\":0}\n  jump pm_strides(pfls,pflp,pflst,pflo,pflop,pfl_requires,pfl_index)\nblock pm_strides(psls:mutbuf,pslp:u64,pslst:u64,pslo:u64,pslop:u64,pslr:u64,psli:u64)\n  psl_four:u64 = const() {\"value\":4}\n  psl_more:bool = compare.lt(psli,psl_four)\n  branch psl_more pm_stride(psls,pslp,pslst,pslo,pslop,pslr,psli) pm_record_choice(psls,pslp,pslo,pslr)\nblock pm_stride(pscs:mutbuf,pscp:u64,pscst:u64,psco:u64,pscop:u64,pscr:u64,psci:u64)\n  psc_width:u64 = const() {\"value\":8}\n  psc_delta:u64 = int.mul.wrap(psc_width,psci)\n  psc_source:u64 = int.add.wrap(pscst,psc_delta)\n  psc_offset:u64 = const() {\"value\":128}\n  psc_base:u64 = int.add.wrap(pscop,psc_offset)\n  psc_target:u64 = int.add.wrap(psc_base,psc_delta)\n  psc_stride:u64 = call(pscs,psc_source) {\"function\":\"getw\"}\n  psc_set:u64 = call(pscs,psc_target,psc_stride) {\"function\":\"putw\"}\n  psc_one:u64 = const() {\"value\":1}\n  psc_next:u64 = int.add.wrap(psci,psc_one)\n  jump pm_strides(pscs,pscp,pscst,psco,pscop,pscr,psc_next)\nblock pm_record_choice(prcs:mutbuf,prcp:u64,prco:u64,prcr:u64)\n  prc_zero:u64 = const() {\"value\":0}\n  prc_plain:bool = compare.eq(prcr,prc_zero)\n  branch prc_plain pm_root(prcs,prcp,prco,prcr) pm_record(prcs,prcp,prco,prcr)\nblock pm_record(prds:mutbuf,prdp:u64,prdo:u64,prdr:u64)\n  prd_kind:u64 = const() {\"value\":44}\n  prd_zero:u64 = const() {\"value\":0}\n  prd_record:u64 = call(prds,prdo,prd_kind,prdp,prd_zero) {\"function\":\"record\"}\n  prd_ok:bool = compare.ne(prd_record,prd_zero)\n  branch prd_ok pm_root(prds,prdp,prdo,prdr) b18(prds)\nblock pm_root(pros:mutbuf,prop:u64,proo:u64,pror:u64)\n  pro_retained:u64 = call(pros,proo,prop) {\"function\":\"to_view_root_retain\"}\n  pro_one:u64 = const() {\"value\":1}\n  pro_ok:bool = compare.eq(pro_retained,pro_one)\n  branch pro_ok pm_validate(pros,proo,pror) b18(pros)\nblock pm_validate(pvs:mutbuf,pvo:u64,pvr:u64)\n  pvv_zero:u64 = const() {\"value\":0}\n  pvv_plain:bool = compare.eq(pvr,pvv_zero)\n  branch pvv_plain pm_plain_valid(pvs,pvo) pm_tracked_valid(pvs,pvo)\nblock pm_plain_valid(ppvs:mutbuf,ppvo:u64)\n  ppv_valid:u64 = call(ppvs,ppvo) {\"function\":\"valid\"}\n  ppv_zero:u64 = const() {\"value\":0}\n  ppv_ok:bool = compare.ne(ppv_valid,ppv_zero)\n  branch ppv_ok b22(ppvs,ppvo) b7(ppvs)\nblock pm_tracked_valid(ptvs:mutbuf,ptvo:u64)\n  ptv_valid:u64 = call(ptvs,ptvo) {\"function\":\"f64permview_valid_v1\"}\n  ptv_one:u64 = const() {\"value\":1}\n  ptv_ok:bool = compare.eq(ptv_valid,ptv_one)\n  branch ptv_ok b22(ptvs,ptvo) b7(ptvs)\n"
      }
    ]
  },
  {
    "name": "to_command",
    "unit": "unit55",
    "edits": [
      {
        "before": "  rejected_f64:bool = bool.and(v45,other_f64_command)\n",
        "after": "  permute_opcode:u64 = const() {\"value\":116}\n  other_permute_command:bool = compare.ne(v19,permute_opcode)\n  rejected_f64_opcode:bool = bool.and(other_f64_command,other_permute_command)\n  rejected_f64:bool = bool.and(v45,rejected_f64_opcode)\n"
      }
    ]
  }
];
  function identity(text){return {blob_sha:G(text,U),...U.identity(text)};}
  function apply(text,edits,label){let after=text;for(const e of edits){check(after.split(e.before).length===2,label+" unique before");after=after.replace(e.before,e.after);}let inverse=after;for(const e of [...edits].reverse()){check(inverse.split(e.after).length===2,label+" unique after");inverse=inverse.replace(e.after,e.before);}check(inverse===text,label+" full inverse");return after;}
  const complete_replacements=[];
  for(const row of rows){const unit=raw[row.unit],needle="\nfn "+row.name+"(";const start=unit.indexOf(needle)+1;check(start>0 && unit.indexOf(needle,start)===-1,"unique complete definition "+row.name);const end=unit.indexOf("\nend\n",start)+5;check(end>start,"complete function terminator");const before=unit.slice(start,end),after=apply(before,row.edits,row.name);const bhead=before.split("\n")[0],ahead=after.split("\n")[0];check(bhead===ahead,"unchanged function ABI/effects "+row.name);complete_replacements.push({name:row.name,placement:expected.roles[row.unit],before:{...identity(before),start,end},after:identity(after),abi:bhead,complete_before:before,complete_after:after,unique_literal_edits:row.edits});}
  const providerPin=expected.roles.unit08;
  const providerRows=source.complete_units.filter(p=>p.path===providerPin.path);
  check(providerRows.length===1 && ["blob_sha","bytes","sha256"].every(k=>providerRows[0][k]===providerPin[k]),"actual fixed provider belongs to current whole source");
  const providerName="f64stridedview_unique_v1",providerStart=raw.unit08.indexOf("\nfn "+providerName+"(")+1;
  check(providerStart>0,"complete unique provider starts");
  const providerEnd=raw.unit08.indexOf("\nend\n",providerStart)+5;
  const providerBody=raw.unit08.slice(providerStart,providerEnd);
  check(providerBody.startsWith("fn f64stridedview_unique_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\n"),"actual provider ABI");
  const externalABI=providerBody.split("\n")[0].replace("entry(start)","external()");
  check(!raw.unit54.includes(externalABI),"one new explicit unit54 import is necessary");
  const required_external_declarations=[{consumer_unit:expected.roles.unit54,provider_unit:providerPin,function:providerName,abi:externalABI,complete_provider:providerBody,provider_body:{...identity(providerBody),start:providerStart,end:providerEnd},previously_declared:false}];
  const functions=complete_replacements.map(row=>row.complete_after).join("");
  const runtimeEdits=[
  {
    "before": "    def view(self, *shape):\n",
    "after": "    def permute(self, *dims):\n        if len(dims) == 1 and type(dims[0]) in (list, tuple):\n            dims = dims[0]\n        return self._live()._permute(self, dims)\n\n    def view(self, *shape):\n"
  },
  {
    "before": "    def _view(self, value, shape):\n",
    "after": "    def _permute(self, value, dims):\n        if type(dims) not in (tuple, list) or len(dims) > 4:\n            raise ValueError(\"native permute accepts an explicit rank0..4 axis sequence\")\n        dims = tuple(dims)\n        if any(type(dim) is not int for dim in dims):\n            raise TypeError(\"native permute axes must be integers\")\n        if any(not -(1 << 63) <= dim < 1 << 63 for dim in dims):\n            raise ValueError(\"native permute axes must fit signed int64\")\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            before = self._metadata_locked(value)\n            axes = (self._wire.Payload(struct.pack(\"<\" + str(len(dims)) + \"q\", *dims))\n                    if dims else 0)\n            record, = self._exchange_locked([(116, value._handle, len(dims), axes)])\n            result = self._adopt_locked(record)\n            try:\n                fact = self._metadata_locked(result)\n                self._postcondition(\n                    len(fact[\"shape\"]) == len(fact[\"strides\"]) == len(dims)\n                    and all(fact[key] == before[key] for key in\n                        (\"dtype_code\", \"dtype_width\", \"numel\", \"storage_offset\",\n                         \"storage_numel\", \"storage\", \"version_handle\", \"version\",\n                         \"requires_grad\")),\n                    \"native permute preserves its complete alias and dtype identity\")\n                result._training_f64_graph = fact[\"dtype_code\"] == 4 and bool(fact[\"requires_grad\"])\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"native permute wrapper cleanup also failed: \" + repr(cleanup))\n                raise\n\n    def _view(self, value, shape):\n"
  }
];
  const runtime=apply(raw.runtime,runtimeEdits,"Tensor and Runtime permute");
  check((runtime.match(/    def permute\(/g)||[]).length===1,"one public Tensor permute");
  check((runtime.match(/    def _permute\(/g)||[]).length===1,"one native Runtime permute");
  const runtime_ledger={schema:"heptatorch.native-permute.runtime-complete-inverse.v1",before:expected.roles.runtime,after:identity(runtime),complete_before:raw.runtime,complete_after:runtime,unique_literal_edits:runtimeEdits,unchanged_spec_is_parent_only:true,public_installation_admitted:false};
  const component={schema:"heptatorch.native-permute.complete-function-component.v1",status:"SOURCE_CANDIDATE_REVIEW_PENDING",source_only:true,parent_source:expected.roles.source,parent_source_publication:expected.parent_source_publication,complete_replacements,required_external_declarations,complete_additions:[],moves:[],public_opcode:116,unchanged_public_command_abi:true,functions:identity(functions),scope:{ranks:[0,1,2,3,4],dtypes:["float32 existing path unchanged","float64 new kind44 alias path"],tracked_f64_max_numel:256,tracked_f64_parents:"dense leaves or existing clone chains; fully validated kind44 chains with nonoverlapping direct parents",plain_f64:"existing valid nonnegative-stride alias geometry",unsupported_tracked_f64:"overlapping parents, other graph nodes, and element counts above256",root_and_gradient_parent:"field640 is the retained flattened storage root; field48 remains the direct differentiable parent"},qualification:{compiler:false,python:false,native:false,torch:false,full64_graph:false},integration:"Replace four unit41 view helpers, unit54 sd_permute_tensor, and the unit55 to_command F64 opcode116 gate. Preserve the complete old half-precision rejection and every other opcode selector. Recompute actual imports and full main/probe graphs before integration; no fixed limits or public opcode ABI change. The independent Runtime candidate keeps its parent Spec and is not installable until new exact SOURCE/native/Spec bindings exist. The shared source helper admits only dense kind44 parents; only the permute entry admits valid noncontiguous unique parents, preserving existing reshape selection."};
  return {schema:"heptatorch.native-permute.complete-generation-return.v1",checks,classification:"HOSTED_JAVASCRIPT_SOURCE_ONLY",component,functions,runtime,runtime_ledger};
}
return buildPermuteCandidate;
