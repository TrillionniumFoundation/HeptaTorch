function reviewMulReluSignedZeroSource(I,U){
 "use strict";
 const checks=[];const need=(ok,label,detail=null)=>{checks.push({ordinal:checks.length,ok:!!ok,label,detail});if(!ok)throw Error(label);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(I.schema==="heptatorch.public.tensor.mul-relu-signed-zero-source-inputs.v1","exact source-input schema");
 need(same(I.source,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}),"whole current HIA identity");
 need(I.fixed_Torch_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed Torch commit");
 const H=I.complete_HIA_functions,T=I.complete_Torch_sources;
 need(Object.keys(H).length===26,"26 complete HIA definitions");
 for(const [n,r]of Object.entries(H)){
  need(r.name===n&&typeof r.complete_source==="string","HIA name and complete text "+n);
  need(same(U.identity(r.complete_source),r.identity),"whole HIA body identity "+n,r.identity);
  const first=r.complete_source.split("\n")[0];
  need(first.startsWith("fn "+n+"(")&&first.includes(" entry(")&&!first.includes("external"),"definition header not external "+n);
  need((r.complete_source.match(/^fn /gm)||[]).length===1&&r.complete_source.endsWith("\nend\n"),"one complete definition "+n);
 }
 need(Object.keys(T).length===7,"seven whole official Torch sources");
 for(const[n,r]of Object.entries(T))need(same(U.identity(r.complete_source),r.identity),"complete pinned Torch "+n,r.identity);
 const has=(n,s)=>need(H[n].complete_source.includes(s),"HIA exact branch "+n,s);
 has("back_unary",'v42:u64 = const() {"value":5}');
 has("back_unary",'v60:u64 = call(v44,v45,v50) {"function":"tget"}');
 has("back_unary",'v62:u64 = call(v60,v61) {"function":"ltf"}');
 has("back_unary",'v84:u64 = call(v72) {"function":"absf"}');
 has("back_unary",'v87:u64 = const() {"value":0}\n  v88:u64 = select(v83,v87,v81)');
 const reluMask=H.back_unary.complete_source.slice(H.back_unary.complete_source.indexOf("block b4("),H.back_unary.complete_source.indexOf("block b8("));
 need(!reluMask.includes('"function":"mulf"'),"ReLU inactive branch selects literal positive-zero bits, no mask multiplication");
 has("scalar_previous_back_binary",'v122:u64 = call(v105,v121) {"function":"mulf"}');
 has("scalar_previous_back_binary",'"function":"incoming_gadd_first"');
 has("scalar_previous_back_binary",'"function":"incoming_gadd_second"');
 has("mulf",'v5:u64 = bit.xor(v3,v4)\n  v6:u64 = const() {"value":2147483648}\n  v7:u64 = bit.and(v5,v6)');
 has("mulf","branch v51 b5(v37) b6(v35,v36,v37)");
 has("mulf","block b5(v54:u64)\n  ret(v54)");
 const direct=["gradient_direct","mse3608_previous_gradient_direct","classnll3410_previous_gradient_direct","triangle60011_previous_gradient_direct","sd_previous_gradient_direct","shape_previous_gradient_direct","view_previous_gradient_direct","to_original_gradient_direct"];
 for(let i=0;i<direct.length-1;i++)has(direct[i],'"function":"'+direct[i+1]+'"');
 has("to_original_gradient_direct",'v7:u64 = const() {"value":1}');
 has("to_original_gradient_direct",'v9:u64 = const() {"value":4}');
 has("to_original_gradient_direct",'v25:bool = compare.ne(v24,v23)');
 has("gradient_prepare",'"function":"gradient_direct"');
 has("incoming_gadd","branch v143 b13(v117,v121,v125,v138) b15(v117,v121,v125)");
 has("incoming_gadd",'v169:u64 = call(v144,v152,v148) {"function":"put4"}');
 const firstWrite=H.incoming_gadd.complete_source.split("block b13(")[1].split("block b15(")[0];
 need(!firstWrite.includes('"function":"addf"'),"first direct contribution stores original binary32 word");
 has("incoming_merge_edge",'"function":"tanhshrink_previous_incoming_merge_edge"');
 has("tanhshrink_previous_incoming_merge_edge",'v157:u64 = call(v143,v156,v153) {"function":"put4"}');
 has("gradient_accumulate",'v237:u64 = call(v227,v235,v236) {"function":"put4"}');
 has("gradient_accumulate",'"function":"scalar_add_preserving_bits"');
 const th=(n,s)=>need(T[n].complete_source.includes(s),"Torch exact branch "+n,s);
 th("tools/autograd/derivatives.yaml","- name: relu(Tensor self) -> Tensor\n  self: threshold_backward(grad, result, 0)");
 th("tools/autograd/derivatives.yaml","mul_tensor_backward(grad, other, self.scalar_type())");
 th("aten/src/ATen/native/Activation.cpp","threshold_stub(device_type(), *this, threshold, 0);");
 th("aten/src/ATen/native/cpu/Activation.cpp","return x <= threshold ? value : other;");
 th("aten/src/ATen/native/cpu/Activation.cpp","Vec::blendv(other, value_v, x <= threshold_v)");
 th("torch/csrc/autograd/FunctionsManual.cpp","auto out = grad * other.conj();");
 th("input_buffer.cpp","if (!buffer[pos].defined()) {\n      buffer[pos] = std::move(var);");
 th("accumulate_grad.h","if (!variable_grad.defined()) {");
 th("accumulate_grad.h","update_grad(new_grad.detach());");
 th("accumulate_grad.h","utils::clone_obey_contract(new_grad, variable)");
 th("grad_layout_contract.h",".copy_(new_grad)");
 const pack=(v)=>{const b=new Uint8Array(v.length*4),d=new DataView(b.buffer);v.forEach((x,i)=>d.setFloat32(i*4,x,true));return [...b].map(x=>x.toString(16).padStart(2,"0")).join("");};
 const x=[-1,2,3,-4],w=[2,-1],product=x.map((v,i)=>Math.fround(v*w[i%2])),activation=product.map(v=>v<=0?0:v),toProduct=product.map(v=>v<=0?0:1),gx=toProduct.map((v,i)=>Math.fround(v*w[i%2]));
 let gw=[0,0];for(let i=0;i<4;i++)gw[i%2]=Math.fround(gw[i%2]+Math.fround(toProduct[i]*x[i]));
 need(same(product,[-2,-2,6,4]),"negative-weight forward product");
 need(same(activation,[0,0,6,4])&&activation.reduce((a,b)=>a+b,0)===10,"negative-weight ReLU and scalar loss");
 need(pack(toProduct)==="00000000000000000000803f0000803f","ReLU first derivative is [+0,+0,1,1]");
 need(pack(gx)==="000000000000008000000040000080bf","mul first leaf gradient exact [+0,-0,2,-1]");
 need(Object.is(gx[1],-0)&&!Object.is(gx[0],-0),"zero signs are individually observable");
 need(pack(gw)==="00004040000080c0","broadcast-weight gradient [3,-4]");
 const incorrect=pack([0,0,2,-1]);
 need(incorrect!==pack(gx),"old source-draft expected positive zero at ordinal1 is not bit-exact");
 const reluX=[-2,0,3],negativeSeed=[-2,-3,-4],reluGrad=reluX.map((v,i)=>v<=0?0:negativeSeed[i]);
 need(pack(reluGrad)==="0000000000000000000080c0","negative ReLU upstream still selects positive zero on inactive inputs");
 need(pack(reluX.map((v,i)=>Math.fround((v>0?1:0)*negativeSeed[i])))!==
      pack(reluGrad),"mask multiplication would be a distinct counterexample and is not either source branch");
 need(JSON.stringify([-0])==="[0]"&&!Object.is(JSON.parse(JSON.stringify([-0]))[0],-0),"JSON.stringify loses numeric negative-zero sign");
 need(Object.is(JSON.parse("[-0.0]")[0],-0),"JSON.parse accepts lexical negative zero; regeneration remains lossy");
 const fixture=JSON.parse(I.complete_current_fixture);
 need(fixture.cases.length===26,"current 26 source cases retained as original inputs");
 need(I.complete_original_design_revision.actual_execution===false,"old positive-weight substitution was source-only and remains in history");
 need(I.excluded_incomplete_slice.rejected===true,"external-header cut rejected and excluded");
 return {schema:"heptatorch.public.tensor.mul-relu-signed-zero-source-review.v1",status:"PASS_SOURCE_ANALYSIS_ONLY",source:I.source,fixed_Torch_commit:I.fixed_Torch_commit,checks,check_count:checks.length,
   complete_HIA_body_identities:Object.fromEntries(Object.entries(H).map(([n,r])=>[n,r.identity])),
   complete_Torch_source_identities:Object.fromEntries(Object.entries(T).map(([n,r])=>[n,r.identity])),
   case_negative_weight:{x,w,product,activation,to_product_binary32_hex:pack(toProduct),gradient_x_binary32_hex:pack(gx),old_incorrect_gradient_x_binary32_hex:incorrect,gradient_weight_binary32_hex:pack(gw),conclusion:"The old source-draft expected value lost the second zero sign. Both fixed source paths preserve this first -0 contribution. This is a source-derived expectation, not an executed native/Torch result."},
   case_negative_upstream:{x:reluX,seed:negativeSeed,gradient_binary32_hex:pack(reluGrad),conclusion:"Both fixed ReLU backward implementations select literal positive zero for inactive elements, rather than multiplying negative upstream by zero."},
   required_fixture_change:"Append both cases; preserve existing 26; add explicit canonical expected binary32 hex with differences from numeric values restricted to the zero sign.",
   actual_native_executed:false,actual_Torch_executed:false,HIA_modified:false,original_source_draft_retained:true,runtime_qualification:"PENDING"};
}