"use strict";
function createNestedF64BinaryCandidate(U,T) {
 function need(v,m){if(!v)throw Error(m);}
 function generate(sourceRaw,records){
  const expected={blob_sha:"c94d35bc60516b83316abdb89c28e8f8280645ee",bytes:174623,sha256:"2a3f0530ce07f749344b123b9bfd25dc525803015affcff346c0d1107bde1447"};
  const sourceId=U.identity(sourceRaw);need(sourceId.blob_sha===expected.blob_sha&&sourceId.bytes===expected.bytes&&sourceId.sha256===expected.sha256,"exact current SOURCE");
  const S=JSON.parse(sourceRaw),units={},before={},replacements=[],additions=[];
  for(const n of ["48","49","52"]){const pin=S.complete_units.find(x=>x.name==="main_callforward_3908_v1_"+n),raw=records[n];need(typeof raw==="string","whole unit");const id=U.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole unit "+n);units[n]={pin,raw,parsed:T.parse(raw,true)};}
  function body(n,name){const u=units[n],row=u.parsed.rows.find(r=>!r.external&&r.name===name);need(row,"actual function "+name);const raw=u.raw.slice(row.offset,row.end);before[name]={name,unit:u.pin,range:[row.offset,row.end],raw,ABI:row.ABI,identity:U.identity(raw)};return raw;}
  function change(name,n,transform,toUnit){
   let raw=body(n,name);const edits=[];
   function edit(a,b){need(a!==b&&raw.split(a).length===2,"unique edit "+name);raw=raw.replace(a,b);edits.push({before:a,after:b});}
   transform(edit);let restored=raw;for(const e of [...edits].reverse()){need(restored.split(e.after).length===2,"unique inverse "+name);restored=restored.replace(e.after,e.before);}need(restored===before[name].raw,"whole inverse "+name);
   const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 finite\n"+raw,false).rows[0];need(JSON.stringify(parsed.ABI)===JSON.stringify(before[name].ABI),"unchanged ABI "+name);
   replacements.push({name,from_unit:units[n].pin.name,to_unit:toUnit||units[n].pin.name,parent_unit:units[n].pin,parent_range:before[name].range,before:before[name].raw,after:raw,before_identity:before[name].identity,after_identity:U.identity(raw),ABI:parsed.ABI,edits});
  }
  const old=body("48","f64binaryad_node_valid"),terminal=old.replace("fn f64binaryad_node_valid(","fn f64binarydag_terminal_valid_v1(");
  let local=old.replace("fn f64binaryad_node_valid(","fn f64binarydag_local_valid_v1(");const localEdits=[];
  function localEdit(a,b){need(local.split(a).length===2,"unique local edit");local=local.replace(a,b);localEdits.push({before:a,after:b});}
  localEdit("  branch v268 right(lt_s,lt_node,lt_p,lt_left,lt_right,lt_op) no()\n","  branch v268 right(lt_s,lt_node,lt_p,lt_left,lt_right,lt_op) dag_left_geometry(lt_s,lt_node,lt_p,lt_left,lt_right,lt_op)\n");
  localEdit("  branch v271 shape(rt_s,rt_node,rt_p,rt_left,rt_right,rt_op) no()\n","  branch v271 shape(rt_s,rt_node,rt_p,rt_left,rt_right,rt_op) dag_right_geometry(rt_s,rt_node,rt_p,rt_left,rt_right,rt_op)\n");
  const localExtra = "block dag_left_geometry(lg_s:mutbuf,lg_node:u64,lg_p:u64,lg_left:u64,lg_right:u64,lg_op:u64)\n  lg_valid:u64 = call(lg_s,lg_left) {\"function\":\"f64ad_geometry\"}\n  lg_one:u64 = const() {\"value\":1}\n  lg_ok:bool = compare.eq(lg_valid,lg_one)\n  branch lg_ok dag_left_fields(lg_s,lg_node,lg_p,lg_left,lg_right,lg_op) no()\nblock dag_left_fields(lf_s:mutbuf,lf_node:u64,lf_p:u64,lf_left:u64,lf_right:u64,lf_op:u64)\n  lf_child:u64 = call(lf_s,lf_left) {\"function\":\"dptr\"}\n  lf_kind_off:u64 = const() {\"value\":40}\n  lf_kind_at:u64 = int.add.wrap(lf_child,lf_kind_off)\n  lf_kind:u64 = call(lf_s,lf_kind_at) {\"function\":\"main3884calls_getw_48\"}\n  lf_req_off:u64 = const() {\"value\":32}\n  lf_req_at:u64 = int.add.wrap(lf_child,lf_req_off)\n  lf_req:u64 = call(lf_s,lf_req_at) {\"function\":\"main3884calls_getw_48\"}\n  lf_one:u64 = const() {\"value\":1}\n  lf_three:u64 = const() {\"value\":3}\n  lf_lower:bool = compare.ge(lf_kind,lf_one)\n  lf_upper:bool = compare.le(lf_kind,lf_three)\n  lf_binary:bool = bool.and(lf_lower,lf_upper)\n  lf_tracked:bool = compare.eq(lf_req,lf_one)\n  lf_ok:bool = bool.and(lf_binary,lf_tracked)\n  branch lf_ok right(lf_s,lf_node,lf_p,lf_left,lf_right,lf_op) no()\nblock dag_right_geometry(rg_s:mutbuf,rg_node:u64,rg_p:u64,rg_left:u64,rg_right:u64,rg_op:u64)\n  rg_valid:u64 = call(rg_s,rg_right) {\"function\":\"f64ad_geometry\"}\n  rg_one:u64 = const() {\"value\":1}\n  rg_ok:bool = compare.eq(rg_valid,rg_one)\n  branch rg_ok dag_right_fields(rg_s,rg_node,rg_p,rg_left,rg_right,rg_op) no()\nblock dag_right_fields(rf_s:mutbuf,rf_node:u64,rf_p:u64,rf_left:u64,rf_right:u64,rf_op:u64)\n  rf_child:u64 = call(rf_s,rf_right) {\"function\":\"dptr\"}\n  rf_kind_off:u64 = const() {\"value\":40}\n  rf_kind_at:u64 = int.add.wrap(rf_child,rf_kind_off)\n  rf_kind:u64 = call(rf_s,rf_kind_at) {\"function\":\"main3884calls_getw_48\"}\n  rf_req_off:u64 = const() {\"value\":32}\n  rf_req_at:u64 = int.add.wrap(rf_child,rf_req_off)\n  rf_req:u64 = call(rf_s,rf_req_at) {\"function\":\"main3884calls_getw_48\"}\n  rf_one:u64 = const() {\"value\":1}\n  rf_three:u64 = const() {\"value\":3}\n  rf_lower:bool = compare.ge(rf_kind,rf_one)\n  rf_upper:bool = compare.le(rf_kind,rf_three)\n  rf_binary:bool = bool.and(rf_lower,rf_upper)\n  rf_tracked:bool = compare.eq(rf_req,rf_one)\n  rf_ok:bool = bool.and(rf_binary,rf_tracked)\n  branch rf_ok shape(rf_s,rf_node,rf_p,rf_left,rf_right,rf_op) no()\n";
  localEdit("block no()\n",localExtra+"block no()\n");
  let localInverse=local;for(const e of [...localEdits].reverse())localInverse=localInverse.replace(e.after,e.before);
  need(localInverse.replace("fn f64binarydag_local_valid_v1(","fn f64binaryad_node_valid(")===old,"complete local inverse");
  additions.push({name:"f64binarydag_terminal_valid_v1",to_unit:units["48"].pin.name,body:terminal,identity:U.identity(terminal),source_body:before.f64binaryad_node_valid,derivation:"Only original complete function header renamed; all original blocks unchanged."});
  additions.push({name:"f64binarydag_local_valid_v1",to_unit:units["48"].pin.name,body:local,identity:U.identity(local),source_body:before.f64binaryad_node_valid,header_rename:["f64binaryad_node_valid","f64binarydag_local_valid_v1"],edits:localEdits,role:"Local structural predicate; complete admission requires the finite traversal."});
  const validator="fn f64binaryad_node_valid(d0_s:mutbuf,d0_node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(d0_s:mutbuf,d0_node:u64)\n  d0_terminal:u64 = call(d0_s,d0_node) {\"function\":\"f64binarydag_terminal_valid_v1\"}\n  d0_one:u64 = const() {\"value\":1}\n  d0_fast:bool = compare.eq(d0_terminal,d0_one)\n  branch d0_fast yes() root_local(d0_s,d0_node)\nblock root_local(rl_s:mutbuf,rl_node:u64)\n  rl_valid:u64 = call(rl_s,rl_node) {\"function\":\"f64binarydag_local_valid_v1\"}\n  rl_one:u64 = const() {\"value\":1}\n  rl_ok:bool = compare.eq(rl_valid,rl_one)\n  branch rl_ok size(rl_s,rl_node) no()\nblock size(sz_s:mutbuf,sz_node:u64)\n  sz_one:u64 = const() {\"value\":1}\n  sz_count:u64 = int.add.wrap(sz_node,sz_one)\n  sz_eight:u64 = const() {\"value\":8}\n  sz_bytes:u64 = int.mul.wrap(sz_count,sz_eight)\n  sz_roundtrip:u64 = int.div.checked(sz_bytes,sz_eight)\n  sz_sum_ok:bool = compare.gt(sz_count,sz_node)\n  sz_product_ok:bool = compare.eq(sz_roundtrip,sz_count)\n  sz_ok:bool = bool.and(sz_sum_ok,sz_product_ok)\n  branch sz_ok preserve(sz_s,sz_node,sz_bytes) no()\nblock preserve(pr_s:mutbuf,pr_node:u64,pr_bytes:u64)\n  pr_zero:u64 = const() {\"value\":0}\n  pr_error:u64 = call(pr_s,pr_zero) {\"function\":\"main3884calls_getw_48\"}\n  pr_clean:bool = compare.eq(pr_error,pr_zero)\n  pr_hold_at:u64 = const() {\"value\":80}\n  pr_old_hold:u64 = call(pr_s,pr_hold_at) {\"function\":\"main3884calls_getw_48\"}\n  branch pr_clean allocate(pr_s,pr_node,pr_bytes,pr_old_hold) no()\nblock allocate(al_s:mutbuf,al_node:u64,al_bytes:u64,al_old_hold:u64)\n  al_work:u64 = call(al_s,al_bytes) {\"function\":\"alloc\"}\n  al_zero:u64 = const() {\"value\":0}\n  al_made:bool = compare.ne(al_work,al_zero)\n  branch al_made allocated(al_s,al_node,al_old_hold,al_work) restore_failed_allocation(al_s,al_old_hold)\nblock allocated(ad_s:mutbuf,ad_node:u64,ad_old_hold:u64,ad_work:u64)\n  ad_hold_at:u64 = const() {\"value\":80}\n  ad_new_hold:u64 = call(ad_s,ad_hold_at) {\"function\":\"main3884calls_getw_48\"}\n  ad_zero:u64 = const() {\"value\":0}\n  ad_error:u64 = call(ad_s,ad_zero) {\"function\":\"main3884calls_getw_48\"}\n  ad_clean:bool = compare.eq(ad_error,ad_zero)\n  branch ad_clean mark_root(ad_s,ad_node,ad_old_hold,ad_new_hold,ad_work) cleanup(ad_s,ad_old_hold,ad_new_hold,ad_zero)\nblock mark_root(mr_s:mutbuf,mr_node:u64,mr_old_hold:u64,mr_new_hold:u64,mr_work:u64)\n  mr_eight:u64 = const() {\"value\":8}\n  mr_offset:u64 = int.mul.wrap(mr_node,mr_eight)\n  mr_at:u64 = int.add.wrap(mr_work,mr_offset)\n  mr_one:u64 = const() {\"value\":1}\n  mr_put:u64 = call(mr_s,mr_at,mr_one) {\"function\":\"putw\"}\n  jump loop(mr_s,mr_old_hold,mr_new_hold,mr_work,mr_node)\nblock loop(lp_s:mutbuf,lp_old_hold:u64,lp_new_hold:u64,lp_work:u64,lp_node:u64)\n  lp_zero:u64 = const() {\"value\":0}\n  lp_done:bool = compare.eq(lp_node,lp_zero)\n  lp_one:u64 = const() {\"value\":1}\n  branch lp_done cleanup(lp_s,lp_old_hold,lp_new_hold,lp_one) marked(lp_s,lp_old_hold,lp_new_hold,lp_work,lp_node)\nblock marked(md_s:mutbuf,md_old_hold:u64,md_new_hold:u64,md_work:u64,md_node:u64)\n  md_eight:u64 = const() {\"value\":8}\n  md_offset:u64 = int.mul.wrap(md_node,md_eight)\n  md_at:u64 = int.add.wrap(md_work,md_offset)\n  md_mark:u64 = call(md_s,md_at) {\"function\":\"main3884calls_getw_48\"}\n  md_zero:u64 = const() {\"value\":0}\n  md_selected:bool = compare.ne(md_mark,md_zero)\n  branch md_selected validate(md_s,md_old_hold,md_new_hold,md_work,md_node) next(md_s,md_old_hold,md_new_hold,md_work,md_node)\nblock validate(va_s:mutbuf,va_old_hold:u64,va_new_hold:u64,va_work:u64,va_node:u64)\n  va_valid:u64 = call(va_s,va_node) {\"function\":\"f64binarydag_local_valid_v1\"}\n  va_one:u64 = const() {\"value\":1}\n  va_ok:bool = compare.eq(va_valid,va_one)\n  va_zero:u64 = const() {\"value\":0}\n  branch va_ok parent_begin(va_s,va_old_hold,va_new_hold,va_work,va_node) cleanup(va_s,va_old_hold,va_new_hold,va_zero)\nblock parent_begin(pb_s:mutbuf,pb_old_hold:u64,pb_new_hold:u64,pb_work:u64,pb_node:u64)\n  pb_p:u64 = call(pb_s,pb_node) {\"function\":\"dptr\"}\n  pb_zero:u64 = const() {\"value\":0}\n  jump parent_loop(pb_s,pb_old_hold,pb_new_hold,pb_work,pb_node,pb_p,pb_zero)\nblock parent_loop(pl_s:mutbuf,pl_old_hold:u64,pl_new_hold:u64,pl_work:u64,pl_node:u64,pl_p:u64,pl_i:u64)\n  pl_two:u64 = const() {\"value\":2}\n  pl_more:bool = compare.lt(pl_i,pl_two)\n  branch pl_more parent_flag(pl_s,pl_old_hold,pl_new_hold,pl_work,pl_node,pl_p,pl_i) next(pl_s,pl_old_hold,pl_new_hold,pl_work,pl_node)\nblock parent_flag(pf_s:mutbuf,pf_old_hold:u64,pf_new_hold:u64,pf_work:u64,pf_node:u64,pf_p:u64,pf_i:u64)\n  pf_eight:u64 = const() {\"value\":8}\n  pf_side_offset:u64 = int.mul.wrap(pf_i,pf_eight)\n  pf_flags:u64 = const() {\"value\":72}\n  pf_offset:u64 = int.add.wrap(pf_flags,pf_side_offset)\n  pf_at:u64 = int.add.wrap(pf_p,pf_offset)\n  pf_flag:u64 = call(pf_s,pf_at) {\"function\":\"main3884calls_getw_48\"}\n  pf_one:u64 = const() {\"value\":1}\n  pf_tracked:bool = compare.eq(pf_flag,pf_one)\n  branch pf_tracked parent_kind(pf_s,pf_old_hold,pf_new_hold,pf_work,pf_node,pf_p,pf_i,pf_side_offset) parent_next(pf_s,pf_old_hold,pf_new_hold,pf_work,pf_node,pf_p,pf_i)\nblock parent_kind(pk_s:mutbuf,pk_old_hold:u64,pk_new_hold:u64,pk_work:u64,pk_node:u64,pk_p:u64,pk_i:u64,pk_side_offset:u64)\n  pk_parents:u64 = const() {\"value\":48}\n  pk_offset:u64 = int.add.wrap(pk_parents,pk_side_offset)\n  pk_at:u64 = int.add.wrap(pk_p,pk_offset)\n  pk_parent:u64 = call(pk_s,pk_at) {\"function\":\"main3884calls_getw_48\"}\n  pk_parent_p:u64 = call(pk_s,pk_parent) {\"function\":\"dptr\"}\n  pk_kind_off:u64 = const() {\"value\":40}\n  pk_kind_at:u64 = int.add.wrap(pk_parent_p,pk_kind_off)\n  pk_kind:u64 = call(pk_s,pk_kind_at) {\"function\":\"main3884calls_getw_48\"}\n  pk_one:u64 = const() {\"value\":1}\n  pk_three:u64 = const() {\"value\":3}\n  pk_lower:bool = compare.ge(pk_kind,pk_one)\n  pk_upper:bool = compare.le(pk_kind,pk_three)\n  pk_binary:bool = bool.and(pk_lower,pk_upper)\n  branch pk_binary parent_mark(pk_s,pk_old_hold,pk_new_hold,pk_work,pk_node,pk_p,pk_i,pk_parent) parent_next(pk_s,pk_old_hold,pk_new_hold,pk_work,pk_node,pk_p,pk_i)\nblock parent_mark(pm_s:mutbuf,pm_old_hold:u64,pm_new_hold:u64,pm_work:u64,pm_node:u64,pm_p:u64,pm_i:u64,pm_parent:u64)\n  pm_eight:u64 = const() {\"value\":8}\n  pm_offset:u64 = int.mul.wrap(pm_parent,pm_eight)\n  pm_at:u64 = int.add.wrap(pm_work,pm_offset)\n  pm_one:u64 = const() {\"value\":1}\n  pm_put:u64 = call(pm_s,pm_at,pm_one) {\"function\":\"putw\"}\n  jump parent_next(pm_s,pm_old_hold,pm_new_hold,pm_work,pm_node,pm_p,pm_i)\nblock parent_next(pn_s:mutbuf,pn_old_hold:u64,pn_new_hold:u64,pn_work:u64,pn_node:u64,pn_p:u64,pn_i:u64)\n  pn_one:u64 = const() {\"value\":1}\n  pn_next:u64 = int.add.wrap(pn_i,pn_one)\n  jump parent_loop(pn_s,pn_old_hold,pn_new_hold,pn_work,pn_node,pn_p,pn_next)\nblock next(nx_s:mutbuf,nx_old_hold:u64,nx_new_hold:u64,nx_work:u64,nx_node:u64)\n  nx_one:u64 = const() {\"value\":1}\n  nx_next:u64 = int.sub.wrap(nx_node,nx_one)\n  jump loop(nx_s,nx_old_hold,nx_new_hold,nx_work,nx_next)\nblock cleanup(cl_s:mutbuf,cl_old_hold:u64,cl_new_hold:u64,cl_result:u64)\n  cl_zero:u64 = const() {\"value\":0}\n  cl_primary:u64 = call(cl_s,cl_zero) {\"function\":\"main3884calls_getw_48\"}\n  cl_released:u64 = call(cl_s,cl_new_hold) {\"function\":\"hold_release\"}\n  cl_hold_at:u64 = const() {\"value\":80}\n  cl_restored:u64 = call(cl_s,cl_hold_at,cl_old_hold) {\"function\":\"putw\"}\n  cl_secondary:u64 = call(cl_s,cl_zero) {\"function\":\"main3884calls_getw_48\"}\n  cl_had_primary:bool = compare.ne(cl_primary,cl_zero)\n  branch cl_had_primary preserve_primary(cl_s,cl_primary) completed(cl_result,cl_released,cl_secondary)\nblock preserve_primary(pp_s:mutbuf,pp_error:u64)\n  pp_zero:u64 = const() {\"value\":0}\n  pp_saved:u64 = call(pp_s,pp_zero,pp_error) {\"function\":\"putw\"}\n  ret(pp_zero)\nblock completed(co_result:u64,co_released:u64,co_error:u64)\n  co_one:u64 = const() {\"value\":1}\n  co_zero:u64 = const() {\"value\":0}\n  co_release_ok:bool = compare.eq(co_released,co_one)\n  co_error_ok:bool = compare.eq(co_error,co_zero)\n  co_ok:bool = bool.and(co_release_ok,co_error_ok)\n  co_out:u64 = select(co_ok,co_result,co_zero)\n  ret(co_out)\nblock restore_failed_allocation(rf_s:mutbuf,rf_old_hold:u64)\n  rf_hold_at:u64 = const() {\"value\":80}\n  rf_restored:u64 = call(rf_s,rf_hold_at,rf_old_hold) {\"function\":\"putw\"}\n  rf_zero:u64 = const() {\"value\":0}\n  ret(rf_zero)\nblock yes()\n  yes_one:u64 = const() {\"value\":1}\n  ret(yes_one)\nblock no()\n  no_zero:u64 = const() {\"value\":0}\n  ret(no_zero)\nend\n";
  change("f64binaryad_node_valid","48",edit=>edit(old,validator));

change("binary","52",edit=>{
edit("  branch v40 right_admit(left_admit_s,left_admit_operation,left_admit_left,left_admit_right) previous(left_admit_s,left_admit_operation,left_admit_left,left_admit_right)\n","  branch v40 right_admit(left_admit_s,left_admit_operation,left_admit_left,left_admit_right) dag_left(left_admit_s,left_admit_operation,left_admit_left,left_admit_right)\n");
edit("  branch v43 shape(right_admit_s,right_admit_operation,right_admit_left,right_admit_right) previous(right_admit_s,right_admit_operation,right_admit_left,right_admit_right)\n","  branch v43 shape(right_admit_s,right_admit_operation,right_admit_left,right_admit_right) dag_right(right_admit_s,right_admit_operation,right_admit_left,right_admit_right)\n");
edit("  branch ot_ok one_plain(ot_s,ot_op,ot_left,ot_right,ot_plain) previous(ot_s,ot_op,ot_left,ot_right)\n","  branch ot_ok one_plain(ot_s,ot_op,ot_left,ot_right,ot_plain) dag_one(ot_s,ot_op,ot_left,ot_right,ot_tracked,ot_plain)\n");
const extra=`block dag_left(dl_s:mutbuf,dl_op:u64,dl_left:u64,dl_right:u64)
  dl_valid:u64 = call(dl_s,dl_left) {"function":"f64binaryad_node_valid"}
  dl_one:u64 = const() {"value":1}
  dl_ok:bool = compare.eq(dl_valid,dl_one)
  branch dl_ok right_admit(dl_s,dl_op,dl_left,dl_right) dag_failed(dl_s,dl_op,dl_left,dl_right)
block dag_right(dr_s:mutbuf,dr_op:u64,dr_left:u64,dr_right:u64)
  dr_valid:u64 = call(dr_s,dr_right) {"function":"f64binaryad_node_valid"}
  dr_one:u64 = const() {"value":1}
  dr_ok:bool = compare.eq(dr_valid,dr_one)
  branch dr_ok shape(dr_s,dr_op,dr_left,dr_right) dag_failed(dr_s,dr_op,dr_left,dr_right)
block dag_one(do_s:mutbuf,do_op:u64,do_left:u64,do_right:u64,do_tracked:u64,do_plain:u64)
  do_valid:u64 = call(do_s,do_tracked) {"function":"f64binaryad_node_valid"}
  do_one:u64 = const() {"value":1}
  do_ok:bool = compare.eq(do_valid,do_one)
  branch do_ok one_plain(do_s,do_op,do_left,do_right,do_plain) dag_failed(do_s,do_op,do_left,do_right)
block dag_failed(df_s:mutbuf,df_op:u64,df_left:u64,df_right:u64)
  df_zero:u64 = const() {"value":0}
  df_error:u64 = call(df_s,df_zero) {"function":"getw"}
  df_clean:bool = compare.eq(df_error,df_zero)
  branch df_clean previous(df_s,df_op,df_left,df_right) zero()
`;
edit("block previous(previous_s:mutbuf,previous_operation:u64,previous_left:u64,previous_right:u64)\n",extra+"block previous(previous_s:mutbuf,previous_operation:u64,previous_left:u64,previous_right:u64)\n");
});
change("mse_f64_v1_preflight","49",edit=>edit("  branch v3 allocate(a_s,a_node) bad(a_s)\n",`  branch v3 allocate(a_s,a_node) dag_root(a_s,a_node)
block dag_root(dr_s:mutbuf,dr_node:u64)
  dr_valid:u64 = call(dr_s,dr_node) {"function":"f64binaryad_node_valid"}
  dr_one:u64 = const() {"value":1}
  dr_ok:bool = compare.eq(dr_valid,dr_one)
  branch dr_ok allocate(dr_s,dr_node) dag_error(dr_s)
block dag_error(de_s:mutbuf)
  de_zero:u64 = const() {"value":0}
  de_error:u64 = call(de_s,de_zero) {"function":"getw"}
  de_clean:bool = compare.eq(de_error,de_zero)
  branch de_clean bad(de_s) zero()
`));
change("mse_f64_v1_backward","49",edit=>edit("  branch v3 flags(a_s,a_node,a_seed,a_retain) unsupported(a_s)\n",`  branch v3 flags(a_s,a_node,a_seed,a_retain) dag_root(a_s,a_node,a_seed,a_retain)
block dag_root(dr_s:mutbuf,dr_node:u64,dr_seed:u64,dr_retain:u64)
  dr_valid:u64 = call(dr_s,dr_node) {"function":"f64binaryad_node_valid"}
  dr_one:u64 = const() {"value":1}
  dr_ok:bool = compare.eq(dr_valid,dr_one)
  branch dr_ok flags(dr_s,dr_node,dr_seed,dr_retain) dag_error(dr_s)
block dag_error(de_s:mutbuf)
  de_zero:u64 = const() {"value":0}
  de_error:u64 = call(de_s,de_zero) {"function":"getw"}
  de_clean:bool = compare.eq(de_error,de_zero)
  branch de_clean unsupported(de_s) zero()
`));
change("f64ad_chain_check","49",edit=>edit("  branch binary_selected binary_saved(binary_s,binary_node) unary(binary_s,binary_node,binary_p,binary_op)\n",`  branch binary_selected dag_route(binary_s,binary_node) unary(binary_s,binary_node,binary_p,binary_op)
block dag_route(dr_s:mutbuf,dr_node:u64)
  dr_terminal:u64 = call(dr_s,dr_node) {"function":"f64binarydag_terminal_valid_v1"}
  dr_one:u64 = const() {"value":1}
  dr_old:bool = compare.eq(dr_terminal,dr_one)
  branch dr_old binary_saved(dr_s,dr_node) dag_preflight(dr_s,dr_node)
block dag_preflight(dp_s:mutbuf,dp_node:u64)
  dp_ok:u64 = call(dp_s,dp_node) {"function":"mse_f64_v1_preflight"}
  ret(dp_ok)
`));
change("f64binaryad_backward","48",edit=>{
const oldHeader=before.f64binaryad_backward.raw.split("\n")[0]+"\n";
edit(oldHeader,`fn f64binaryad_backward(dg_s:mutbuf,dg_node:u64,dg_seed:u64,dg_retain:u64) -> (u64) effects(read,write,trap) entry(dag_route)
block dag_route(dg_s:mutbuf,dg_node:u64,dg_seed:u64,dg_retain:u64)
  dg_terminal:u64 = call(dg_s,dg_node) {"function":"f64binarydag_terminal_valid_v1"}
  dg_one:u64 = const() {"value":1}
  dg_old:bool = compare.eq(dg_terminal,dg_one)
  branch dg_old start(dg_s,dg_node,dg_seed,dg_retain) dag_queue(dg_s,dg_node,dg_seed,dg_retain)
block dag_queue(dq_s:mutbuf,dq_node:u64,dq_seed:u64,dq_retain:u64)
  dq_result:u64 = call(dq_s,dq_node,dq_seed,dq_retain) {"function":"mse_f64_v1_backward"}
  ret(dq_result)
`);
},"main_callforward_3908_v1_49");
return{schema:"heptatorch.f64-binary-dag.candidate.v1",status:"UNREVIEWED_SOURCE_CANDIDATE",source_contract:expected,source_complete_counts:S.complete_counts,replacements,additions,moves:[{name:"f64binaryad_backward",from_unit:units["48"].pin.name,to_unit:units["49"].pin.name,body_changed:true}],actual_native:false,actual_Python:false,actual_Torch:false};

 }
 return{generate};
}
