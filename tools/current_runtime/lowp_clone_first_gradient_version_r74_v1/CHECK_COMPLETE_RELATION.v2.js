function reviewCloneVersion(p,context,actual,C) {
 const checks=[];function need(v,n){if(!v)throw Error(n);checks.push(n);}
 const pin=s=>C.pin(C.bytes(s));
 need(p.changed.length===1 && p.added.length===0 && p.new_imports.length===0,"single old body and no new functions/imports");
 const q=p.changed[0],b=q.before,a=q.after,e=q.edits;
 need(q.name==="normalization_cast_backward_r46_v1"&&e.length===1,"one exact backward tail hunk");
 need(JSON.stringify(pin(b))===JSON.stringify(q.before_pin)&&JSON.stringify(pin(a))===JSON.stringify(q.after_pin),"complete before/after content pins");
 need(b.split(e[0].before).length===2&&a.split(e[0].after).length===2,"unique forward/reverse hunk");
 need(b.replace(e[0].before,e[0].after)===a&&a.replace(e[0].after,e[0].before)===b,"complete whole body forward/reverse");
 need(b.split("\n")[0]===a.split("\n")[0],"full HIA ABI/header unchanged");
 const calls=x=>[...x.matchAll(/^\s+[A-Za-z_][\w]*:[^\n]*=\s+call\([^\n]*\)\s+\{"function":"([^"]+)"\}/gm)].map(m=>m[1]);
 const unique=x=>[...new Set(x)].sort();
 need(JSON.stringify(unique(calls(b)))===JSON.stringify(unique(calls(a))),"no new callee target");
 need(calls(a).length-calls(b).length===3,"exactly three existing provider calls added");
 const ops=x=>(x.match(/^\s+[A-Za-z_][\w]*:[^\n]* = /gm)||[]).length;
 need(ops(a)-ops(b)===20,"exact twenty assignment operations added");
 need((a.match(/^block /gm)||[]).length-(b.match(/^block /gm)||[]).length===1,"exactly one new block");
 const newCalls=calls(e[0].after);
 need(JSON.stringify(newCalls)===JSON.stringify(["dptr","getw","getw"]),"new predicate only reads descriptor through existing providers");
 need(e[0].after.includes('hcv75_tag:u64 = const() {"value":17}')&&e[0].after.includes("compare.eq(v204,hcv75_tag)"),"current node must be clone kind17");
 need(b.includes('_ident157:u64 = const() {"value":5}')&&e[0].after.includes("compare.eq(_ident154,_ident157)")&&e[0].after.includes('hcv75_six:u64 = const() {"value":6}'),"parent typed Half/BF16 only");
 need(b.includes("compare.eq(_ident153,_ident154)")&&e[0].after.includes("bool.and(_ident167,hcv75_half)"),"original child/parent dtype equality required");
 need(e[0].after.includes('hcv75_four:u64 = const() {"value":4}')&&e[0].after.includes("compare.le(hcv75_rank,hcv75_four)")&&e[0].after.includes("compare.eq(hcv75_kind,hcv75_zero)"),"new value selected only for rank0..4 plain leaf parent");
 need(e[0].after.includes("loop(v197,v205,v199,v200,v206,_ident136,_ident172)")&&e[0].after.includes("select(hcv75_scope,hcv75_one,hcv75_layout)"),"all unselected cases preserve old loop arguments/layout flag");
 need(!/numel|count|empty/.test(e[0].after),"empty gradient not excluded by new predicate");
 need(context.changed.length===1&&context.changed[0].before===b&&context.changed[0].after===a,"complete provider context matches patch");
 const providers=context.unchanged_complete_providers;
 need(Object.keys(providers).length===11,"eleven complete provider bodies present");
 const cap=providers.normalization_cast_capture_r46_v1;
 need(cap.includes('call(v11,v12) {"function":"gradient_binding"}')&&cap.includes("branch v18 first(v11,v12,v13,v14,v15) existing(v11,v12,v13,v15,v16)"),"capture keeps original first/existing binding branch");
 need(cap.includes('call(v19,v20,v21,v25) {"function":"normalization_cast_copy_r46_v1"}')&&cap.includes("branch v40 first_layout(v29,v30,v35) first_assign(v29,v30,v35)")&&cap.includes('call(v41,v47) {"function":"bump_version"}'),"original copied first leaf gradient uses existing bounded bump provider");
 need(cap.includes("block existing(v66:mutbuf,v67:u64,v68:u64,v70:u64,v71:u64)")&&!cap.match(/block existing\([^\n]*layout/),"existing accumulation receives no new layout argument");
 need(cap.includes('call(v74,v79,v80) {"function":"version_can_bump"}')&&cap.includes('call(v84,v89,v89,v86) {"function":"normalization_cast_add_into_r46_v1"}'),"existing leaf accumulation check and add remain complete");
 need(actual.observed_stages===132&&actual.differences===12&&Array.isArray(actual.wire_errors)&&actual.wire_errors.length===0,"actual original132-stage failure retained");
 const ds=actual.stages.flatMap(c=>c.stages.flatMap(s=>s.differences.map(d=>({case:c.case,label:s.label,...d}))));
 need(ds.length===12&&ds.every(d=>d.label==="backward"&&d.path==="$.base_gradient.version"&&d.actual==="0"&&d.expected==="1"),"twelve original differences are only initial leaf-gradient version");
 return {schema:"heptatorch.clone-first-gradient-version.source-static-review.r74.v1",status:"PASS_COMPLETE_TEXT_INVERSE_AND_ORIGINAL_CAPTURE_PATH_CHECKS",checks,patch:pin(JSON.stringify(p)),before:pin(b),after:pin(a),providers:Object.fromEntries(Object.entries(providers).map(([n,t])=>[n,pin(t)])),actual_differences:ds,execution:{V8_static_source_check:true,HIA:false,SOURCE64:false,native:false,Torch:false,Owner_mutation:false},limits:{original_native_limits_unchanged:true},boundaries:["No whole-domain first-trap equivalence for malformed Owner is claimed.","Source owns the final combined113 construction and SOURCE64 gate.","The original3714 application remains FAIL32/44 despite all132 stages and fullwire completion.","No no-argument client or new reference behavior is qualified by this patch."]};
}