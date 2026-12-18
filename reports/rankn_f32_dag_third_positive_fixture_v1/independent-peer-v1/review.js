function reviewThirdMatmulPositiveFixture(fixtureRaw,parentRaw,identity){
 const need=(ok,m)=>{if(!ok)throw Error("positive fixture peer: "+m);},canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,equal=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m),pin=(raw,p,m)=>equal(identity(raw),{bytes:p.bytes,sha256:p.sha256},m),ev=s=>new Function("return ("+s+");")();
 pin(fixtureRaw,{bytes:33171,sha256:"55ef11fd6869951dd5f158ad3fcf4429479c950ff0348f1129e3f56bc4030c63"},"whole subject");
 const p=JSON.parse(fixtureRaw),parent=JSON.parse(parentRaw);pin(parentRaw,p.parent,"whole original17 parent");
 need(p.parent.blob_sha==="9b9a5b45a71afc282d650b74d2390810ff603613"&&parent.complete_cases.length===17,"fixed original17");
 const oldAll=JSON.stringify(parent.complete_cases),before=parent.complete_cases[15],donor=parent.complete_cases[14],after=p.complete_derived.fixture;
 equal(p.complete_original_case15,before,"whole case15");equal(p.complete_wrong_seed_donor,donor,"whole case14");equal(p.complete_original_reference,parent.complete_reference_results[15],"whole original reference");
 need(p.complete_reverse_reference===parent.complete_reverse_reference&&p.complete_exact_verifier===parent.complete_independent_BigInt_polynomial_verifier,"complete unchanged reference programs");
 equal(ev(p.complete_generator)(parent,identity),p.complete_derived,"whole generator replay");
 const fields=["name","retained_first_cycle","freeing_second_cycle","forward_refusal","backward_not_reached_after_forward_refusal","wrong_seed","wrong_seed_expected_error"];
 const changed=[...new Set([...Object.keys(before),...Object.keys(after)])].filter(k=>JSON.stringify(before[k])!==JSON.stringify(after[k]));
 equal([...changed].sort(),[...fields].sort(),"only seven fields");
 const derived=JSON.parse(JSON.stringify(before));derived.name="f32-three-matmul-shared-c-positive";delete derived.forward_refusal;delete derived.backward_not_reached_after_forward_refusal;derived.retained_first_cycle=true;derived.freeing_second_cycle=true;derived.wrong_seed=JSON.parse(JSON.stringify(donor.wrong_seed));derived.wrong_seed_expected_error=donor.wrong_seed_expected_error;
 need(JSON.stringify(derived)===JSON.stringify(after),"independent entire seven-field forward");
 const inverse=Object.fromEntries(Object.keys(before).map(k=>[k,fields.includes(k)?before[k]:after[k]]));
 need(JSON.stringify(inverse)===JSON.stringify(before),"complete original case inverse including key order");
 for(const k of ["inputs","operations","seed"])need(JSON.stringify(before[k])===JSON.stringify(after[k]),"whole unchanged "+k);
 need(after.dtype===0&&after.initial_slots===64&&after.initial_pool===131072&&after.backward_opcode===57,"fixed F32/defaultOwner/public57");
 need(after.retained_first_cycle&&after.freeing_second_cycle&&after.clear_first_binding_while_public_gradient_held,"both successful cycles and held clear");
 need(after.wrong_seed_expected_error===2&&after.freed_backward_expected_error===7&&after.active_nonleaf_retains_grad_without_enable_expected===0,"wrong2/freed7/nonretaining");
 need(before.forward_refusal.error===7&&before.backward_not_reached_after_forward_refusal===true&&before.retained_first_cycle===false,"original refusal remains refusal");
 const reverse=ev(p.complete_reverse_reference)(after);equal(reverse,p.complete_derived.references[0].reference,"one complete reverse replay");equal(reverse,parent.complete_reference_results[15].reference,"original mathematics identical");
 need(p.complete_derived.references.length===1&&p.complete_derived.references[0].name===after.name,"one separate case");
 const exact=ev(p.complete_exact_verifier)([after],[{name:after.name,reference:reverse}]),exactScoped={...exact,status:"PASS_ONE_ADDED_F32_THREE_MATMUL_SHARED_C_EXACT_REFERENCE",original_verifier_label:exact.status,actual_case_count:1,legacy17_case_results_not_rerun_here:true};
 equal(exactScoped,p.complete_derived.exact_report,"whole scoped exact report");
 need(exact.cases.length===1&&exact.total_exact_forward_values===12&&exact.total_exact_derivative_directions===16&&exact.cases[0].matmul_polynomial_degree===4,"one quartic/12 forward/16 derivative");
 let arithmetic=0;
 const q=(n,p)=>{if(n===0n)return{n:0n,p:0};while((n&1n)===0n){n>>=1n;p--;}return{n,p};};
 function number(v){const n=Number(v.n);need(Number.isSafeInteger(n)&&BigInt(n)===v.n,"exact numerator");const x=n*2**(-v.p);need(Number.isFinite(x)&&Math.fround(x)===x,"each exact result fits F32");return x;}
 function add(a,b){const p=Math.max(a.p,b.p),r=q((a.n<<BigInt(p-a.p))+(b.n<<BigInt(p-b.p)),p);arithmetic++;number(r);return r;}
 function mul(a,b){const r=q(a.n*b.n,a.p+b.p);arithmetic++;number(r);return r;}
 function decode(row){
  need(row.dtype===0&&row.shape.length===5&&row.shape.slice(0,-2).every(x=>x===1)&&row.strides.length===5,"fixed full rank5 singleton batch geometry");
  need(row.physical_hex.length===row.storage_elements*8,"whole storage");const bytes=Uint8Array.from(row.physical_hex.match(/../g),x=>parseInt(x,16)),v=new DataView(bytes.buffer);
  const all=Array.from({length:row.storage_elements},(_,i)=>{const bits=v.getUint32(4*i,true),e=(bits>>>23)&255,f=bits&0x7fffff,sign=(bits>>>31)?-1n:1n;need(e!==255,"finite source bits");const n=e===0?q(sign*BigInt(f),149):q(sign*BigInt(0x800000+f),150-e);need(number(n)===v.getFloat32(4*i,true),"exact bit-decomposed physical value");return n;});
  const m=row.shape[3],n=row.shape[4],values=[];for(let i=0;i<m;i++)for(let j=0;j<n;j++){const at=row.offset+i*row.strides[3]+j*row.strides[4];need(Number.isSafeInteger(at)&&at>=0&&at<all.length,"strided physical coordinate");values.push(all[at]);}
  equal(values.map(number),row.logical_values,"all literal physical and logical values equal");return{m,n,values};
 }
 const transpose=a=>({m:a.n,n:a.m,values:Array.from({length:a.values.length},(_,k)=>a.values[(k%a.m)*a.n+Math.floor(k/a.m)])});
 function mm(a,b){need(a.n===b.m,"matrix dimensions");const values=[];for(let i=0;i<a.m;i++)for(let j=0;j<b.n;j++){let s=q(0n,0);for(let k=0;k<a.n;k++)s=add(s,mul(a.values[i*a.n+k],b.values[k*b.n+j]));values.push(s);}return{m:a.m,n:b.n,values};}
 function plus(a,b){need(a.m===b.m&&a.n===b.n,"fan-in dimensions");return{m:a.m,n:a.n,values:a.values.map((v,i)=>add(v,b.values[i]))};}
 function record(a){const values=a.values.map(number),bytes=new Uint8Array(values.length*4),v=new DataView(bytes.buffer);values.forEach((x,i)=>v.setFloat32(4*i,x,true));return{shape:[1,1,1,a.m,a.n],values,logical_hex:Array.from(bytes,x=>x.toString(16).padStart(2,"0")).join(""),exact_dyadics:a.values.map(x=>({numerator:String(x.n),denominator_power_of_two:x.p}))};}
 const A=decode(after.inputs.a),B=decode(after.inputs.b),C=decode(after.inputs.c),S=decode(after.seed),W=decode(after.wrong_seed);
 need(W.m===2&&W.n===1&&S.m===2&&S.n===2,"literal wrong seed shape differs");
 equal(after.operations,[{name:"m",kind:"matmul",a:"a",b:"b"},{name:"y",kind:"matmul",a:"m",b:"c"},{name:"third",kind:"matmul",a:"y",b:"c"}],"exact shared-c DAG");
 const M=mm(A,B),Y=mm(M,C),Z=mm(Y,C),dY=mm(S,transpose(C)),dM=mm(dY,transpose(C)),dA=mm(dM,transpose(B)),dB=mm(transpose(A),dM),lastC=mm(transpose(Y),S),middleC=mm(transpose(M),dY),dC=plus(lastC,middleC);
 const forward={m:record(M),y:record(Y),third:record(Z)},gradient={a:record(dA),b:record(dB),c:record(dC)},intermediate={m:record(dM),y:record(dY),third:record(S)};
 const compare=(a,b,m)=>{equal(a.shape,b.shape,m+" shape");equal(a.values,b.values,m+" every value");need(a.logical_hex===b.logical_hex,m+" full bytes");};
 for(const[k,v]of Object.entries(forward))compare(v,reverse.forward[k],"forward "+k);
 for(const[k,v]of Object.entries(gradient))compare(v,reverse.leaf_gradients[k],"leaf "+k);
 for(const[k,v]of Object.entries(intermediate))compare(v,reverse.mathematical_intermediate_gradients_not_runtime_retain_grad_qualification[k],"mathematical intermediate "+k);
 compare(record(S),reverse.seed,"seed");
 const events=[],observations=[],live=[],event=(opcode,label,expected_status=0)=>events.push({label,opcode,expected_status}),query="original-dtype/private-aware-202-or-147";
 function tensor(label){observations.push(label);event(query,label+":query");event(query,label+":read");}
 function create(name,row){event(147,"create:"+name);live.push(name);if(row.requires)event(202,"enable-required:"+name);}
 event(53,"initial-complete-Owner-audit");
 for(const[name,row]of Object.entries(after.inputs)){create(name,row);tensor("input:"+name);}
 create("seed",after.seed);tensor("seed-before");
 for(const op of after.operations){event(32,"forward:"+op.name);live.push(op.name);tensor("forward-result:"+op.name);event(53,"Owner-after-forward:"+op.name);}
 event(94,"current-nonleaf-retention-remains-disabled");create("wrong-seed",after.wrong_seed);event(57,"wrong-seed-atomic-refusal",2);event(57,"backward-first-retained");
 const required=Object.entries(after.inputs).filter(([,r])=>r.requires).map(([k])=>k);
 for(const name of required){event(91,"first-get-gradient:"+name);live.push("first-gradient:"+name);tensor("first-gradient:"+name);}
 event(53,"Owner-first-backward-all-gradients");for(const name of required)event(92,"clear-first-binding:"+name);
 event(53,"Owner-first-clear-with-held-public-gradients");for(const name of required)tensor("held-first-after-clear:"+name);
 event(57,"backward-second-freeing");
 for(const name of required){event(91,"second-get-gradient:"+name);live.push("second-gradient:"+name);tensor("second-gradient:"+name);}
 for(const name of required)tensor("held-first-after-second:"+name);
 for(const name of required)event(92,"clear-second-binding:"+name);
 event(53,"Owner-second-clear");event(57,"after-freed-ordinary57",7);tensor("seed-after-all-graph-actions");
 for(const name of Object.keys(after.inputs))tensor("input-final-before-release:"+name);
 for(const role of live.slice().reverse()){event(202,"release-public:\${"+role+"}");event(147,"released-public-handle-refusal:\${"+role+"}",1);}
 event(53,"final-complete-Owner-audit");
 const public57=events.filter(x=>x.opcode===57);
 equal(public57.map(x=>[x.label,x.expected_status]),[["wrong-seed-atomic-refusal",2],["backward-first-retained",0],["backward-second-freeing",0],["after-freed-ordinary57",7]],"four57 requests exactly two successes");
 need(events.every(x=>x.opcode!==93),"no setter93");
 const runner=parent.complete_runner,requirements=[
 'call([57,root,wh,1],"wrong-seed-atomic-refusal",case_.wrong_seed_expected_error)',
 'call([57,root,seedHandle,1],"backward-first-retained",expectedError)',
 'call([92,tokens[name],0],"clear-first-binding:"+name)',
 'tensor(h,"held-first-after-clear:"+name,reference.leaf_gradients[name])',
 'call([57,root,seedHandle,0],"backward-second-freeing")',
 'need(r.value!==held[name],"held first gradient object was not recycled")',
 'call([57,root,seedHandle,0],"after-freed-ordinary57",case_.freed_backward_expected_error)',
 'observeEmptyOwner(session.state,[])'];
 for(const text of requirements)need(runner.includes(text),"original fullpublic requirement "+text);
 need(JSON.stringify(parent.complete_cases)===oldAll,"all original17 unchanged after complete review");
 const refusals=events.filter(x=>x.expected_status!==0).length;
 return{schema:"heptatorch.third-matmul-positive-fixture-independent-peer.v1",status:"PASS_ONE_ADDITIONAL_FIXTURE_SOURCE_AND_EXACT_MATH_ONLY",qualification:"HOLD",
 subject:{blob:"9ecbbb065a61f3071fcb2d820bf1ff2013f42ebd",...identity(fixtureRaw)},parent:p.parent,
 generator_whole_replay_equal:true,
 seven_field_changes:changed.map(k=>({field:k,original_present:Object.hasOwn(before,k),current_present:Object.hasOwn(after,k),original_value:Object.hasOwn(before,k)?before[k]:null,current_value:Object.hasOwn(after,k)?after[k]:null})),
 independent_whole_forward:true,entire_original_case_inverse:true,original17:identity(oldAll),all_original17_unchanged:true,original_case15_refusal7_unchanged:true,historical_failure_not_reclassified:true,
 reverse_program:identity(p.complete_reverse_reference),exact_program:identity(p.complete_exact_verifier),
 actual_one_case_pure_JS_reverse:reverse,actual_one_case_exact_BigInt:exactScoped,
 independent_BigInt_matrix_math:{formulas:["M=A B","Y=M C","Z=Y C","dY=S C^T","dM=dY C^T","dA=dM B^T","dB=A^T dM","dC=Y^T S + M^T dY"],physical_F32_bits_decoded_directly:true,arithmetic_operations:arithmetic,every_intermediate_exactly_F32_representable:true,complete_forward:forward,complete_leaf_gradients:gradient,shared_c_last_contribution:record(lastC),shared_c_middle_contribution:record(middleC),shared_c_both_paths_summed:true,mathematical_intermediate_gradients:intermediate,mathematical_intermediates_are_not_runtime_retain_grad_evidence:true},
 prospective_fullpublic_plan:{scope:"One separate added case; no public request executed by this review.",original_runner:identity(runner),original3390_source_lock_is_not3424_admission:true,complete_noninitial_event_templates:events,complete_tensor_observation_labels:observations,public_frames:events.length+1,public_frame_count_includes_one_native_empty_initializer:true,public_commands:events.length,refusals,Owner_count_convention:"Original Native17 observation schedule: one initial whole Owner, one after each command, and two extra reads for each expected refusal; not a unique-state or internal-trial count.",whole_Owner_observations:events.length+1+2*refusals,complete_tensor_observations:observations.length,public57_requests:public57,two_successful57_retain_bits:[1,0],complete_original_runner_requirements:requirements,first_clear_while_gradient_public_handle_held:true,distinct_second_gradient_object_and_held_first_value_layout_Version_required:true,wrong_seed2_and_freed7_require_whole_Owner_rollback:true,all_public_references_released_then_full_empty_Owner_required:true,setter93_forbidden:true,actual_fullpublic_acceptance_received:false},
 executed_here:{hosted_JS_generator:true,one_case_reverse_math:true,one_case_BigInt_verifier:true,independent_F32_BigInt_matrix_math:true,HIA_VM:false,Python:false,native:false,Torch:false,all17_rerun:false,refs_changed:false},
 pending:["Whole new3424 source binding and original parser/type/ABI gates","Actual complete public case: wrongseed2, retained57 success, clear while held, freeing57 success, freed7","Whole Owner rollback, held gradients and final complete emptyOwner","Actual Python/native/Torch qualification"],production_qualified:false,full_PyTorch_rewrite_complete:false};
}
