function reviewAbsoluteValueFocusedPeer(input,U){
 "use strict";
 const checks=[],need=(ok,label)=>{if(!ok)throw new Error(label);checks.push(label);};
 const S=input.complete_sources,P=input.source_pins;
 function equal(a,b){if(Object.is(a,b))return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a),bk=Object.keys(b);return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));}
 for(const role of Object.keys(S)){const p=P[role];need(p&&equal(U.identity(S[role]),{bytes:p.bytes,sha256:p.sha256}),"complete source identity "+role);}
 const ready=JSON.parse(S.ready),roster=JSON.parse(S.reports_roster),H=JSON.parse(S.hia_cut),D=JSON.parse(S.api_derivation);
 const bp=JSON.parse(S.profile_before),ap=JSON.parse(S.profile_after),bf=JSON.parse(S.fixture_before),af=JSON.parse(S.fixture_after);
 need(ready.production_replacement_permitted===false&&ready.actual_production_paths_replaced===false&&roster.all_paths_reports_only===true,"component scope remains reports-only");
 need(ready.parent_neg_publication==="536caffa5d1ca10e1e19f432e3444b4488d64042","exact published Neg parent");
 let api=S.api_before;
 need(D.complete_edits.length===5,"only five complete API edits");
 for(const e of D.complete_edits){need(api.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward edit "+e.label);api=api.slice(0,e.offset)+e.after+api.slice(e.offset+e.before.length);}
 need(api===S.api_after&&D.API===api&&D.profile===S.profile_after,"generated API/profile match entire frozen afterimages");
 for(const e of [...D.complete_edits].reverse()){need(api.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse edit "+e.label);api=api.slice(0,e.offset)+e.before+api.slice(e.offset+e.after.length);}
 need(api===S.api_before,"complete API restored byte for byte");
 function methods(raw){
  const lines=raw.split("\n"),out={},occurrences={};let cls="";
  for(let i=0;i<lines.length;i++){
   const c=/^class ([A-Za-z_]\w*)/.exec(lines[i]);
   if(c){cls=c[1];continue;}
   if(/^\S/.test(lines[i])&&!/^#/.test(lines[i]))cls="";
   const m=/^    def ([A-Za-z_]\w*)\(/.exec(lines[i]);if(!m||!cls)continue;
   const base=cls+"."+m[1],ordinal=(occurrences[base]||0)+1;occurrences[base]=ordinal;
   const key=base+(ordinal===1?"":"#"+ordinal);
   let end=i+1;while(end<lines.length&&!/^    (?:@|def )|^class |^def /.test(lines[end]))end++;
   out[key]=lines.slice(i,end).join("\n");
  }return out;
 }
 const bm=methods(S.api_before),am=methods(S.api_after);
 need(Object.keys(bm).length===68&&Object.keys(am).length===71,"all classes68 to71 including unchanged NativeError method");
 need(Object.keys(bm).filter(n=>/^(Tensor|Runtime)\./.test(n)).length===67,"reported67 means Tensor plus Runtime, excluding NativeError");
 need(equal(Object.keys(am).filter(k=>!Object.hasOwn(bm,k)),["Tensor.abs","Tensor.__abs__","Runtime._abs"]),"only three added methods");
 for(const k of Object.keys(bm))need(bm[k]===am[k],"unchanged complete method "+k);
 need(am["Tensor.abs"].includes("return self._live()._abs(self)")&&am["Tensor.__abs__"].includes("return self.abs()"),"public method/operator delegate to same owned Runtime");
 const abs=am["Runtime._abs"],ordered=["with self._lock:","self._check_open()","self._drain_locked()","self._require_tensor(value)","self._exchange_locked([(3, 26, value._handle)])","self._adopt_locked(record)","self._metadata_locked(result)","return result"];
 need((abs.match(/_exchange_locked/g)||[]).length===1&&ordered.every((s,i)=>abs.indexOf(s)>=0&&(i===0||abs.indexOf(s)>abs.indexOf(ordered[i-1]))),"one public3 operation26 with original lock/drain/adoption order");
 need(abs.includes("except BaseException as primary:")&&abs.includes("result.close()")&&abs.includes("primary.add_note(")&&abs.trimEnd().endsWith("raise"),"cleanup preserves primary exception and release");
 need(am["Tensor.__init__"].includes("self._matmul_operand, self._grad_acquires = False, False")&&!abs.includes("_matmul_operand")&&!abs.includes("_grad_acquires"),"abs cannot gain matmul or selected-grad provenance");
 need(am["Runtime._retain_grad"].includes("if not value._matmul_operand:")&&am["Runtime._matmul"].includes("if not left._matmul_operand or not right._matmul_operand:"),"retain/matmul admission remains old provenance rule");
 const restored=JSON.parse(S.profile_after);delete restored.absolute_value_extension;delete restored.domain.abs;
 restored.autograd_contract.metadata_dtype_origin=restored.autograd_contract.metadata_dtype_origin.replace("/neg/abs/gradient","/neg/gradient");
 need(restored.autograd_contract.ordinary_operations.pop()==="abs"&&restored.autograd_contract.created_node_operations.pop()===54,"only abs operation/kind appended");
 need(JSON.stringify(restored,null,2)+"\n"===S.profile_before,"entire previous source-owned profile reconstructed");
 need(equal(ap.source,bp.source)&&equal(ap.native,bp.native)&&equal(ap.Owner,bp.Owner)&&equal(ap.helper_sources,bp.helper_sources),"same complete HIA image Owner and helper bindings");
 need(equal(ap.absolute_value_extension.request,[3,26])&&ap.absolute_value_extension.created_graph_kind===54&&ap.absolute_value_extension.actual_native_executed===false&&ap.absolute_value_extension.actual_reference_executed===false,"fixed operation and pending actual profile");
 const byName=new Map(H.complete_selected_functions.map(r=>[r.name,r]));
 need(byName.size===92&&H.complete_unexpanded_callee_boundary.length===203&&H.scope.complete_dependency_closure_claimed===false,"selected-source boundary explicitly excludes203 unexpanded callees");
 for(const r of H.complete_selected_functions)need(equal(U.identity(r.body),{bytes:r.bytes,sha256:r.sha256}),"selected complete HIA body "+r.name);
 const verifiedModules=[],verifiedBodies=[];
 for(const row of input.complete_module_inputs){
  const raw=S[row.role],selected=H.complete_selected_functions.filter(f=>f.module_pin.blob_sha===row.blob_sha);
  need(selected.length>0,"selected complete original module "+row.module);
  for(const f of selected){need(raw.slice(f.offset,f.offset+f.body.length)===f.body,"complete module body coordinate "+f.name);verifiedBodies.push({name:f.name,offset:f.offset,bytes:f.bytes,sha256:f.sha256,module_blob:row.blob_sha});}
  verifiedModules.push({path:row.module,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
 }
 need(verifiedModules.length===12&&verifiedBodies.length===57,"twelve original modules bind57 whole selected bodies");
 const body=n=>{const r=byName.get(n);if(!r)throw new Error("missing HIA body "+n);return r.body;};
 const dispatch=body("half_sign_previous_unary"),forward=body("opt_in_abs_f32"),word=body("opt_in_word_abs_f32");
 need(dispatch.includes('absc_code:u64 = const() {"value":26}')&&dispatch.includes('absc_is32:bool = compare.eq(absc_dtype,absc_zero)')&&dispatch.includes('call(absc_s32,absc_x32,absc_o32) {"function":"opt_in_abs_f32"}'),"actual op26 dtype0 F32 branch");
 need(forward.includes('offset_at:u64 = const() {"value":232}')&&forward.includes('"function":"is_contiguous"')&&forward.includes('admitted:bool = bool.and(offset_ok,contiguous)')&&forward.includes('codeu:u64 = const() {"value":7}'),"original offset0 contiguous geometry/status7");
 need(forward.includes('call(sa,rank,shape,grad) {"function":"tnew"}')&&forward.includes('branch ngd plain(yd) record_abs(sd,xd,yd,zd)')&&forward.includes('graph_op:u64 = const() {"value":54}')&&forward.includes('call(sr,yr,graph_op,xr,zr) {"function":"record"}'),"same rank shape tracking; only tracked output records54");
 need(word.includes('signless:u64 = const() {"value":2147483647}')&&word.includes('out:u64 = bit.and(wm,signless)'),"forward removes sign bit including both zero signs");
 const route=body("leaky_relu_previous_apply_node"),back=body("opt_in_abs_f32_backward"),gradient=body("opt_in_abs_f32_gradient_word");
 need(route.includes('abs_graph_op:u64 = const() {"value":54}')&&route.includes('call(sa,ya) {"function":"opt_in_abs_f32_backward"}'),"actual graphkind54 backward branch");
 need(back.includes('parentoff:u64 = const() {"value":48}')&&back.includes('slot:u64 = const() {"value":160}')&&back.includes('call(g,x) {"function":"opt_in_abs_f32_gradient_word"}')&&back.includes('call(se,xe,ie,contribution) {"function":"gadd"}'),"backward actual parent/upstream and original gadd");
 need(gradient.includes('signed_zero_word:u64 = bit.and(gs,zero_sign_mask)')&&gradient.includes('product_word:u64 = bit.xor(gp,product_sign)')&&gradient.includes('branch zero_sign zero_product(gi,mgi,infi) signed_product(gi,xi)'),"finite zero preserves upstream sign; nonzero input sign xor");
 const incoming=body("incoming_gadd");
 need(incoming.includes('branch v143 b13(v117,v121,v125,v138) b15(v117,v121,v125)')&&incoming.includes('v169:u64 = call(v144,v152,v148) {"function":"put4"}')&&incoming.includes('v181:u64 = call(v180,v174) {"function":"addf"}'),"first marked gradient word copied; later contribution added");
 const record=body("record_body");
 need(record.includes('abs_graph_op:u64 = const() {"value":54}')&&record.includes('unary_saves_input:bool = bool.or(square_saves_input,abs_saves_input)')&&record.includes('v505:u64 = call(v482,v485,v504) {"function":"saved_create"}')&&record.includes('v158:u64 = call(v110,v113) {"function":"node_retain"}'),"kind54 Saved input and parent-node retain");
 const save=body("saved_create"),release=body("saved_release"),releaseBack=body("release_backward_saved_body");
 need(save.includes('"function":"so_storage_retain"')&&save.includes('"function":"so_version_retain"')&&save.includes('"function":"tversion"'),"Saved original Storage/Version retention");
 need(release.includes('"function":"so_version_release"')&&release.includes('"function":"so_storage_release"')&&release.includes('"function":"so_slot_drop"')&&release.includes('"function":"hold_release"')&&releaseBack.includes('"function":"saved_release"'),"original Saved/backward release code retained");
 function arrayTexts(raw,key){
  const marker='\n  "'+key+'": [',at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+1)===-1,"one root array "+key);
  let i=at+marker.length,out=[];const white=()=>{while(i<raw.length&&/\s/.test(raw[i]))i++;};white();
  while(raw[i]!=="]"){let start=i,depth=0,str=false,esc=false;
   for(;i<raw.length;i++){const c=raw[i];if(str){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')str=false;continue;}if(c==='"'){str=true;continue;}if(c==="{"||c==="[")depth++;else if(c==="}"||c==="]"){depth--;if(depth===0){i++;break;}}}
   if(depth!==0||str)throw Error("truncated root array "+key);out.push(raw.slice(start,i));white();if(raw[i]===","){i++;white();}else if(raw[i]!=="]")throw Error("array delimiter "+key);
  }return out;
 }
 const oldCases=arrayTexts(S.fixture_before,"cases"),newCasesRaw=arrayTexts(S.fixture_after,"cases");
 need(oldCases.length===40&&newCasesRaw.length===48,"old40 plus new8 cases");
 for(let i=0;i<40;i++)need(oldCases[i]===newCasesRaw[i],"complete old case lexemes "+i);
 const oldHost=arrayTexts(S.fixture_before,"host_rejections"),newHost=arrayTexts(S.fixture_after,"host_rejections");
 need(oldHost.length===18&&newHost.length===20&&oldHost.every((x,i)=>x===newHost[i]),"all18 old host boundaries plus2 close refusals");
 const restoredFixture=JSON.parse(S.fixture_after);restoredFixture.cases.splice(40);restoredFixture.host_rejections.splice(18);delete restoredFixture.absolute_value_extension;
 need(equal(restoredFixture,bf),"all other fixture data and negative zero identities unchanged");
 need(JSON.parse(S.baseline_fixture).cases.length===8,"original eight baseline whole input");
 const cases=af.cases.slice(40),expectedNames=["abs_scalar_operator_and_method_shared_leaf","abs_explicit_seed_zero_point_and_upstream_signs","abs_rank2_saved_released_neg_intermediate","abs_rank3_shared_branch_retained_graph_accumulation","abs_rank4_untracked_operator_method_and_idempotence","abs_empty_backward","abs_multiplication_loss_two_leaf_gradients","abs_after_matmul_retained_gradient_and_held_clear"];
 need(equal(cases.map(c=>c.name),expectedNames),"exact eight append-only case names");
 const buf=new ArrayBuffer(4),dv=new DataView(buf);
 const wordOf=n=>{if(!Number.isFinite(n))throw Error("nonfinite fixture word");dv.setFloat32(0,n,true);return dv.getUint32(0,true);};
 const valueOf=w=>{dv.setUint32(0,w>>>0,true);return dv.getFloat32(0,true);};
 const words=xs=>xs.map(wordOf),hx=ws=>ws.map(w=>[0,8,16,24].map(n=>((w>>>n)&255).toString(16).padStart(2,"0")).join("")).join("");
 const forwardAbs=x=>valueOf((wordOf(x)&0x7fffffff)>>>0);
 const pull=(g,x)=>valueOf(((wordOf(x)&0x7fffffff)===0?(wordOf(g)&0x80000000):(wordOf(g)^(wordOf(x)&0x80000000)))>>>0);
 const mul=(a,b)=>Math.fround(a*b),add=(a,b)=>Math.fround(a+b);
 const matrix=(a,b)=>[add(mul(a[0],b[0]),mul(a[1],b[2])),add(mul(a[0],b[1]),mul(a[1],b[3])),add(mul(a[2],b[0]),mul(a[3],b[2])),add(mul(a[2],b[1]),mul(a[3],b[3]))];
 const transpose=a=>[a[0],a[2],a[1],a[3]];
 const lookupCreate=(c,id)=>c.actions.find(a=>a.op==="create"&&a.id===id).values;
 const x0=lookupCreate(cases[0],"x"),x1=lookupCreate(cases[1],"x"),s1=lookupCreate(cases[1],"seed"),x2=lookupCreate(cases[2],"x"),x3=lookupCreate(cases[3],"x"),x6=lookupCreate(cases[6],"x"),w6=lookupCreate(cases[6],"w");
 const a7=lookupCreate(cases[7],"a"),b7=lookupCreate(cases[7],"b"),m7=matrix(a7,b7),s7=lookupCreate(cases[7],"seed"),gm7=s7.map((g,i)=>pull(g,m7[i]));
 const tables=[
 {g:[add(pull(1,x0[0]),pull(1,x0[0]))]},
 {g:s1.map((g,i)=>pull(g,x1[i]))},
 {g:x2.map(x=>Math.fround(-pull(1,Math.fround(-x))))},
 {g:x3.map(x=>pull(2,x)),current:x3.map(x=>add(pull(2,x),pull(2,x)))},
 {},{g:[]},
 {gx:x6.map((x,i)=>mul(pull(1,mul(x,w6[i])),w6[i])),gw:x6.map((x,i)=>mul(pull(1,mul(x,w6[i])),x))},
 {gm:gm7,ga:matrix(gm7,transpose(b7)),gb:matrix(transpose(a7),gm7)}
 ];
 const fixtureRows=[],gradientRows=[],zeroRows=[],newNone=[],retainRows=[],matmulRows=[];
 let newActions=0,newCaptures=0,wordCount=0;
 for(let ci=0;ci<cases.length;ci++){
  const c=cases[ci],states=new Map(),cleared=new Set();let count=0;
  for(let ai=0;ai<c.actions.length;ai++){
   const a=c.actions[ai];newActions++;let st=null;
   if(a.op==="create")st={shape:a.shape,values:a.values,requires_grad:a.requires_grad,origin:"create",retained:false};
   else if(a.op==="abs"||a.op==="neg"){const x=states.get(a.input);need(!!x,"existing unary input "+c.name+"/"+ai);need(a.method==="operator"||a.method==="method","explicit method/operator "+c.name+"/"+ai);st={shape:x.shape,values:x.values.map(a.op==="abs"?forwardAbs:v=>Math.fround(-v)),requires_grad:x.requires_grad,origin:a.op,retained:false};}
   else if(a.op==="add"||a.op==="mul"){const l=states.get(a.left),r=states.get(a.right);need(!!l&&!!r&&equal(l.shape,r.shape),"same-shape source binary "+c.name+"/"+ai);st={shape:l.shape,values:l.values.map((v,i)=>(a.op==="add"?add:mul)(v,r.values[i])),requires_grad:l.requires_grad||r.requires_grad,origin:a.op,retained:false};}
   else if(a.op==="sum"){const x=states.get(a.input);st={shape:[],values:[x.values.reduce(add,0)],requires_grad:x.requires_grad,origin:"sum",retained:false};}
   else if(a.op==="matmul"){const l=states.get(a.left),r=states.get(a.right);need(l.origin==="create"&&r.origin==="create"&&equal(l.shape,[2,2])&&equal(r.shape,[2,2]),"new matmul uses only old admitted leaves");st={shape:[2,2],values:matrix(l.values,r.values),requires_grad:l.requires_grad||r.requires_grad,origin:"matmul",retained:false};matmulRows.push({case:c.name,action:ai});}
   else if(a.op==="retain_grad"){const x=states.get(a.target);need(x&&x.origin==="matmul"&&a.target==="m","only prior tracked matmul retained");x.retained=true;retainRows.push({case:c.name,action:ai,target:a.target});}
   else if(a.op==="clear"){need(states.has(a.target),"clear existing target");cleared.add(a.target);}
   else if(a.op==="grad"){
    const target=states.get(a.target);need(!!target,"complete gradient target "+c.name+"/"+ai);
    if(a.expected===null){need(!target.requires_grad||cleared.has(a.target),"None is untracked or cleared "+c.name+"/"+ai);newNone.push({case:c.name,action:ai,target:a.target,origin:target.origin,requires_grad:target.requires_grad,retained:target.retained,cleared:cleared.has(a.target)});}
    else{need(Object.hasOwn(tables[ci],a.id),"independent derivative formula "+c.name+"/"+a.id);st={shape:target.shape,values:tables[ci][a.id],requires_grad:false,origin:"gradient",retained:false};gradientRows.push({case:c.name,action:ai,target:a.target,expected_binary32_hex:hx(words(st.values))});}
   }else if(a.op==="capture"){st=states.get(a.target);need(!!st,"complete held capture "+c.name+"/"+ai);}
   else if(a.op==="same_grad")need(states.has(a.target)&&states.has(a.existing),"repeat existing gradient wrapper "+c.name+"/"+ai);
   else if(a.op==="close")need(a.targets.every(n=>states.has(n)),"existing close targets "+c.name+"/"+ai);
   else if(a.op==="forget")need(states.has(a.target),"forgotten intermediate still represented in fixture graph");
   else need(["collect","backward"].includes(a.op),"only original lifetime/backward actions "+a.op);
   if(st&&a.id)states.set(a.id,st);
   if(a.expected!==undefined&&a.expected!==null){
    need(!!st&&equal(st.shape,a.expected.shape)&&st.requires_grad===a.expected.requires_grad,"complete expected geometry/tracking "+c.name+"/"+ai);
    const actualWords=words(st.values),expectedWords=words(a.expected.values);
    need(equal(actualWords,expectedWords),"independent forward/derivative words "+c.name+"/"+ai);
    const hex=hx(actualWords);wordCount+=actualWords.length;
    if(st.values.some(v=>v===0)){need(a.expected.values_binary32_hex===hex,"complete zero-bit expectation "+c.name+"/"+ai);zeroRows.push({case:c.name,action:ai,hex});}
    else if(a.expected.values_binary32_hex!==undefined)need(a.expected.values_binary32_hex===hex,"explicit whole word encoding "+c.name+"/"+ai);
    newCaptures++;count++;
   }
  }
  fixtureRows.push({name:c.name,actions:c.actions.length,captures:count});
 }
 need(newActions===100&&newCaptures===57&&gradientRows.length===11&&newNone.length===7,"new100 actions57 captures11 tensor-grad7 None");
 need(af.cases.reduce((n,c)=>n+c.actions.length,0)===608&&af.cases.flatMap(c=>c.actions).filter(a=>a.op==="grad").length===113,"whole48-case608-action113-grad population");
 need(retainRows.length===1&&matmulRows.length===1&&newNone.filter(r=>r.origin==="abs").every(r=>r.requires_grad===false),"no new unretained tracked abs warning or retain/matmul targets");
 need(af.cases.flatMap(c=>c.actions).filter(a=>"native_status" in a).length===6&&equal(af.cases.slice(0,40).flatMap(c=>c.actions).filter(a=>"native_status" in a),bf.cases.flatMap(c=>c.actions).filter(a=>"native_status" in a)),"six original native refusals exact");
 const integration=JSON.parse(S.integration);
 need(integration.reference_warning_parent===null&&integration.production_replacement_permitted===false&&integration.execution.native===false&&integration.execution.Torch===false,"warning/consumer integration and actual execution remain pending");
 return {schema:"heptatorch.public.tensor-main3908.abs-focused-independent-peer.v1",status:"PASS_FOCUSED_SOURCE_ONLY",check_count:checks.length,checks,
  complete_input_identities:P,complete_direct_module_bindings:verifiedModules,complete_direct_body_bindings:verifiedBodies,
  complete_method_population:{Tensor_and_Runtime_before:67,all_classes_before:68,all_classes_after:71,new_methods:["Tensor.abs","Tensor.__abs__","Runtime._abs"],all_old_methods_whole_equal:true,scope_clarification:"The component's67 count excludes unchanged NativeError.__init__; no production defect."},
  confirmed_production_defects:[],
  native_route:{request:[3,26],dtype:"F32",rank_domain:[0,1,2,3,4],graph_kind:54,geometry:{contiguous:true,storage_offset:0,old_refusal:7},forward_zero:"both zero signs become positive zero",finite_backward_zero:"upstream sign bit retained",first_gradient_store:"unchanged first-marked put4; subsequent accumulation uses original addf",selected_source_closure:false,unexpanded_callees:203},
  complete_new_case_checks:fixtureRows,complete_independent_gradient_words:gradientRows,complete_zero_bit_checks:zeroRows,checked_expected_words:wordCount,
  complete_new_None_provenance:newNone,complete_new_retain_actions:retainRows,complete_new_matmul_actions:matmulRows,
  preserved:{old_case_objects_and_number_lexemes:40,old_baseline_cases:8,old_native_refusals:6,old_HIA_Owner_or_getter_changed:false,new_Python_numerical_fallback:false,new_retain_or_matmul_permission:false},
  scope:{source_only:true,Python_executed:false,native_executed:false,Torch_executed:false,actual_logs_read:false,actual_archives_read:false,actual_zero_point_agreement:null,complete_dependency_closure:false,consumer_contract_workflow_reviewed:false,refs_written:false},
  next_required:"Explicit warning-afterimage consumer/contract/WF integration and actual native/Torch full fixture qualification; this source review grants no actual PASS."};
}