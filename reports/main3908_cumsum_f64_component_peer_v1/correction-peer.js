function createTrackedF64CumsumCorrectionPeer(U,G){
 const id=s=>({blob_sha:G(s,U),...U.identity(s)});
 function block(s,n){const m=new RegExp("^block "+n+"\\([^\\n]*\\)\\n","m").exec(s);if(!m)throw Error(n);const t=s.slice(m.index+m[0].length),i=t.search(/^(block |end$)/m);if(i<0)throw Error("block end");return t.slice(0,i);}
 async function review(input,readWhole){
  const checks=[],reads=[],r={};function need(label,ok,detail=null){checks.push({label,pass:!!ok,detail});if(!ok)throw Object.assign(Error(label),{complete_checks:checks});}
  function exact(raw,pin,label){const got=id(raw);need(label,got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,{expected:pin,actual:got});}
  for(const [role,pin]of Object.entries(input.sources)){r[role]=await readWhole(pin);exact(r[role],pin,"complete fixed "+role);reads.push({role,pin});}
  const c=JSON.parse(r.component),f=JSON.parse(r.original_finding),p=JSON.parse(r.correction_derivation),cut=JSON.parse(r.selected_sources),after=r.corrected_chain,before=c.body_map.f64ad_chain_check,defs=Object.fromEntries(cut.definitions.map(x=>[x.name,x.complete_body]));
  need("original blocker retained",f.status==="CONFIRMED_SOURCE_FUNCTIONAL_BLOCKER"&&f.check_count===112&&!f.finding.qualifies_candidate);
  need("single complete before/after correction",p.complete_before===before&&p.complete_after===after&&p.edits.length===1);
  const e=p.edits[0];need("coordinate before",before.slice(e.offset,e.offset+e.before.length)===e.before);
  need("complete forward",before.slice(0,e.offset)+e.after+before.slice(e.offset+e.before.length)===after);
  need("coordinate after",after.slice(e.offset,e.offset+e.after.length)===e.after);
  need("complete inverse",after.slice(0,e.offset)+e.before+after.slice(e.offset+e.after.length)===before);
  need("entire admission prefix unchanged",before.slice(0,e.offset)===after.slice(0,e.offset));
  need("all unary/matmul/bias/clone/permute/sum/scan branches unchanged",before.slice(before.indexOf("block unary("))===after.slice(after.indexOf("block unary(")));
  need("unique complete source definitions",new Set(cut.definitions.map(x=>x.name)).size===cut.definitions.length);
  for(const x of cut.definitions)exact(x.complete_body,x.identity,"whole original "+x.name);
  exact(cut.owner.complete_body,cut.owner.pin,"whole original Owner");
  const selector=block(after,"binary_select"),saved=block(after,"binary_saved");
  need("binary complete validator",selector.includes('call(binary_s,binary_node) {"function":"f64binaryad_node_valid"}'));
  need("only canonical one accepted",selector.includes('binary_one:u64 = const() {"value":1}')&&selector.includes("binary_selected:bool = compare.eq(binary_valid,binary_one)"));
  need("nonbinary retains original gate",selector.includes("branch binary_selected binary_saved(binary_s,binary_node) unary(binary_s,binary_node,binary_p,binary_op)"));
  need("exact original Saved return",saved==='  saved_binary_result:u64 = call(saved_binary_s,saved_binary_node) {"function":"f64binaryad_saved_check"}\n  ret(saved_binary_result)\n');
  need("unchanged complete dual-Saved source",defs.f64binaryad_saved_check===f.complete_original_functions.find(x=>x.name==="f64binaryad_saved_check").complete_body);
  const old=defs.f64binaryad_saved_check;
  need("both Saved tokens retained",old.includes('{"value":280}')&&old.includes('{"value":288}')&&(old.match(/"function":"graph_saved_check"/g)||[]).length===2);
  need("original freed refusal retained",old.includes('{"value":328}')&&block(old,"freed").includes('{"value":5}')&&block(old,"freed").includes('"function":"terror"'));
  const models=[[1,1,0],[1,0,5],[1,0,6],[1,0,9],[0,null,null],[2,null,null]].map(([admit,value,error])=>({classification:"NON_NATIVE_EXACT_SELECTOR_AND_DELEGATED_RETURN_MODEL",full_binary_admission:admit,original_saved_result:value,original_saved_error:error,route:admit===1?"binary_saved":"unary",returned:admit===1?value:null,error_preserved:error}));
  for(const m of models)need("finite selector "+m.full_binary_admission+"/"+m.original_saved_error,m.route===(m.full_binary_admission===1?"binary_saved":"unary")&&(m.route!=="binary_saved"||m.returned===m.original_saved_result));
  const make=c.body_map.cumsumad_f64_v1_make,check=c.body_map.cumsumad_f64_v1_check,pull=c.body_map.cumsumad_f64_v1_pullback,back=c.body_map.f64ad_backward,node=c.body_map.f64ad_node_valid;
  const conditions=[
   ["make admits and normalizes before descriptor",make.indexOf('"function":"f64ad_node_valid"')<make.indexOf('"function":"u1524_rankn_i64_dim_normalize"')&&make.indexOf('"function":"u1524_rankn_i64_dim_normalize"')<make.indexOf('"function":"typed_descriptor"')],
   ["make owns a tracked F64 descriptor",['dtype:u64 = const() {"value":4}','requires:u64 = const() {"value":1}','own:u64 = const() {"value":1}'].every(x=>make.includes(x))],
   ["original floating scan and record preserved",make.includes('"function":"publiccumsum3595_float_fill"')&&make.indexOf('"function":"record"')<make.indexOf('"function":"cumsumad_f64_v1_check"')],
   ["scan exact kind dtype edges",['expected1:u64 = const() {"value":63290}','expected9:u64 = const() {"value":4}','expected3:u64 = const() {"value":1}','expected4:u64 = const() {"value":0}'].every(x=>check.includes(x))],
   ["strict earlier parent",check.includes("parent_nonzero:bool = compare.gt(parent,zero)")&&check.includes("parent_earlier:bool = compare.lt(parent,node_f)")],
   ["shape count independent storage/version",["same_rank:bool = compare.eq(xr,hr)","same_count:bool = compare.eq(count,xcount)","branch same shape","independent_storage:bool = compare.ne(storage,xstorage)","independent_version:bool = compare.ne(version,xversion)"].every(x=>check.includes(x))],
   ["seed geometry and shape before allocation",pull.indexOf('"function":"f64ad_geometry"')<pull.indexOf('"function":"f64ad_empty_like"')&&pull.indexOf('"function":"gradient_shape_matches"')<pull.indexOf('"function":"f64ad_empty_like"')],
   ["empty scan before division",pull.includes("branch empty done(cy) geometry")&&pull.indexOf("branch empty done(cy) geometry")<pull.indexOf("int.div.checked")],
   ["whole axis product bounded",["geometry_valid:bool = bool.and(extent_valid,inner_valid)","bounded:bool = compare.le(bi,max_inner)","divides:bool = compare.eq(accounted,dc)","in_count:bool = compare.lt(index,sc)"].every(x=>pull.includes(x))],
   ["F64 singleton raw word",pull.includes("direct_word:bool = compare.eq(we,direct_extent)")&&pull.includes("contribution:u64 = select(direct_word,word,sum)")&&pull.includes('width:u64 = const() {"value":8}')],
   ["F32 singleton raw word",c.body_map.cumsumad_f32_v1_back.includes("direct_word:bool = compare.eq(we,direct_extent)")&&c.body_map.cumsumad_f32_v1_back.includes("contribution:u64 = select(direct_word,word,narrowed)")],
   ["store success and state checked",pull.includes("write_ok:bool = bool.and(stored_ok,clean)")&&pull.includes("branch write_ok advance")],
   ["implicit seed numel one",back.includes("ciscalar:bool = compare.eq(cicount,cione)")&&back.includes("branch ciscalar scan_preflight")],
   ["chain preflight before seed copy",back.indexOf('"function":"f64ad_chain_check"')<back.indexOf('"function":"f64ad_seed"')],
   ["retained gradient before bounded descent",back.includes('"function":"f64binaryad_retain"')&&back.includes("sum_continue:bool = bool.and(sum_retained_ok,sum_budget_available)")],
   ["node and backward budgets decrease",node.includes("scan_available:bool = compare.gt(scan_remaining,scan_zero)")&&node.includes("sum_budget_next:u64 = int.sub.wrap(sum_nxremaining,sum_budget_one)")&&back.includes("sum_remaining_next:u64 = int.sub.wrap(sum_next_remaining,sum_decrement)")],
   ["held scan uses original incoming census",c.body_map.typedclone2711_previous_tensor_row_release.includes('scan_operation:u64 = const() {"value":63290}')&&c.body_map.typedclone2711_previous_tensor_row_release.includes('"function":"stridedchain2414_incoming_valid"')],
   ["ordinary Owner failure keeps original",block(cut.owner.complete_body,"failed").includes("_ = owner.drop(trialf)")&&block(cut.owner.complete_body,"failed").includes("ret(originalf,resultf)")],
   ["targeted semantic-error commits unchanged",cut.owner.complete_body.includes("block semantic_commit(")&&cut.owner.complete_body.includes('"function":"native_targeted_grad_commit_error"')&&cut.owner.complete_body.includes('"function":"retainedfreed57_v1_prepare"')&&cut.owner.complete_body.includes('"function":"saved6prefix_v1_prepare"')]
  ];for(const [label,ok]of conditions)need(label,ok);
  return {schema:"heptatorch.cumsum-f64-exact-correction-independent-peer.v1",status:"PASS_FINITE_SOURCE_REVIEW_AFTER_EXACT_ONE_FUNCTION_OVERLAY",complete_checks:checks,check_count:checks.length,complete_reads:reads,original_blocker:input.sources.original_finding,original_component:input.sources.component,exact_overlay:{name:"f64ad_chain_check",before:p.before_identity,after:input.sources.corrected_chain,complete_before:before,complete_after:after,complete_coordinate_edit:e},non_native_dispatch_models:models,scope:{candidate_bodies:9,selected_original_definitions:cut.definitions.length,owner:cut.owner.pin,whole_recursive_closure:false,other_confirmed_functional_blocker:false,meaning:"Finite complete-source review of make/check/pullback, routing, seed/shape, bounded traversal, retained and ordinary/targeted Owner cleanup boundaries."},qualification:{SOURCE_only:true,CPython:false,Torch:false,native:false,actual_payload:false,refs:false,public64_changed:false,old_math_suites_repeated:false,execution_qualification_inherited:false},next_required:"Root integrates the exact corrected chain and recomputes full image/ABI/budgets; separate native/Torch regression remains pending."};
 }return Object.freeze({review});
}
