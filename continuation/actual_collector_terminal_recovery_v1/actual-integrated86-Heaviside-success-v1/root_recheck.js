function reviewIntegratedHeaviside(H, strictDecoderRaw, decoded) {
 const parse=Function(strictDecoderRaw+";return createStoppedDiagnosticSourceDecoder")()(H).parseBody;
 let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error(m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const rows=new Map(decoded.rows.map(r=>[r.role,r]));
 const body=role=>{need(rows.has(role),"whole role "+role);return parse(rows.get(role).raw).value;};
 const index=body("heaviside-complete-case-index"), summary=body("workflow-summary");
 need(index.completed_cases.length===52&&new Set(index.completed_cases.map(x=>x.case_id)).size===52,"original52 case index");
 need(index.original_complete_record_count===108&&summary.completed_original_cases===52,"original52/108 scope");
 need(summary.status==="PASS_ACTUAL_INTEGRATED_PROFILE_AND_PUBLIC_HEAVISIDE52"&&summary.full_PyTorch_qualification===false,"actual limited job result");
 const roster=new Map(index.completed_cases.map(x=>[x.case_id,x]));
 const counts={complete_cases:0,success_comparisons:0,shape_refusals:0,recovery_comparisons:0,unsafe_integer_lexemes:0};
 const evidence=[];
 for(const r of decoded.rows.filter(x=>x.role.startsWith("whole-case-result-"))) {
   const p=parse(r.raw),v=p.value,c=v.complete_original_case,id=c.input.id,decl=roster.get(id);
   need(decl&&["blob_sha","bytes","sha256"].every(k=>decl[k]===r.identity[k]),"whole case joins actual original index "+id);
   need(v.schema==="heptatorch.public-heaviside-profile.complete-case-observations.v1"
    &&v.new_execution===false&&v.new_numeric_qualification===false
    &&v.original_values_copied_without_reconstruction===true,"original observation envelope "+id);
   need(c.all_public_and_geometry_owners_released===true&&same(c.exact_eight_table_counts,[0,0,0,0,0,0,0,0]),"recorded original release observations "+id);
   const primary=v.complete_original_operations.filter(o=>o.kind!=="recovery");
   need(primary.length===2&&same(primary.map(o=>o.route.method).sort(),["function","method"]),"both original public routes "+id);
   for(const op of v.complete_original_operations) {
     need(op.route.case_id===id&&op.full_input_owned_regions_unchanged===true,"original case and unchanged-input observation");
     if(op.kind==="reference-success") {
       need(op.status===0&&op.expected_reference.status==="success","recorded successful reference/native statuses");
       need(same(op.result.metadata,op.expected_reference.default),"all logical bits and complete result metadata "+id);
       need(op.route.action===7&&op.route.opcode===150&&op.route.name==="heaviside","original public operation");
       counts.success_comparisons++;
     } else if(op.kind==="reference-refusal") {
       need(op.status===2&&op.error.status===2&&op.expected_reference.status==="error","original shape refusal");
       need(op.whole_owner_rollback===true&&same(op.owner_before.raw,op.owner_after.raw),"reported full-owner rollback identity");
       need(op.exact_Torch_error_text_qualified===false,"error text equivalence is not claimed");
       counts.shape_refusals++;
     } else {
       need(op.kind==="recovery"&&op.status===0&&op.expected_reference===null,"original recovery operation");
       need(op.route.opcode===158&&op.route.action===1&&op.left_handle===op.right_handle,"original self bitwise-and recovery");
       need(same(op.result.metadata,c.actual_inputs.left.metadata),"complete recovery result equals recorded left input");
       counts.recovery_comparisons++;
     }
   }
   counts.complete_cases++;counts.unsafe_integer_lexemes+=p.unsafe_integer_lexemes.length;
   evidence.push({case_id:id,complete_observation:r.identity,operations:v.complete_original_operations.length});
 }
 need(counts.complete_cases===43&&counts.success_comparisons===82&&counts.shape_refusals===4&&counts.recovery_comparisons===4,"available complete43/82/4/4 scope");
 const missing=index.completed_cases.filter(x=>!evidence.some(e=>e.case_id===x.case_id));
 need(missing.length===9,"nine unavailable whole cases remain metadata only");
 function hex(values,width){const b=new ArrayBuffer(values.length*width),v=new DataView(b);values.forEach((x,i)=>width===4?v.setFloat32(i*width,x,true):v.setFloat64(i*width,x,true));return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join("");}
 const smoke=[];
 for(const name of ["f32_square_sum_default_backward","f64_square_sum_default_backward","f32_square_sum_selected_leaf_backward"]) {
   const v=body(name+"-case"),e=v.expected,o=v.observed,w=e.format==="f"?4:8;
   const loss=e.values.reduce((s,x)=>s+x*x,0),gradient=e.values.map(x=>2*x);
   need(v.status==="PASS"&&v.error===null&&v.session_closed_after_context===true,"original finite smoke completed");
   need(e.loss===loss&&same(e.gradient,gradient)&&o.loss_bytes_hex===hex([loss],w)&&o.gradient_bytes_hex===hex(gradient,w),"independent finite loss/gradient arithmetic and IEEE bytes");
   need(o.loss_dtype===e.dtype&&o.gradient_dtype===e.dtype&&same(o.loss_shape,[])&&same(o.gradient_shape,[gradient.length]),"original dtype and shape");
   need(o.backward_returned_none===true&&o.gradient_present===true,"original backward behavior");
   need(v.transport.original_report.exit_code===0&&v.transport.original_report.process_stopped===true&&v.transport.original_report.automatic_request_retry===false,"original child stopped without retry");
   smoke.push({name,loss,gradient,record:rows.get(name+"-case").identity});
 }
 const coldA=body("cold-a-runner.stdout"),coldB=body("cold-b-runner.stdout"),built=body("stage-build-runner.stdout"),read=body("stage-read-runner.stdout");
 need(same(coldA,coldB)&&same(built,read),"two original cold summaries and stopped builder summary agree");
 need(coldA.functions===4230&&coldA.units_planned===53&&coldA.native_sha256===built.binary.sha256,"exact separate4230 profile");
 return {schema:"heptatorch.actual-integrated-heaviside.root-recheck.v1",checks,counts,complete_cases:evidence,unavailable_whole_cases:missing,finite_smoke:smoke,actual_build_stdout:coldA,actual_binary_declared:built.binary,job_reported_original52:summary,full_native_owner_binary_bytes_reloaded:false,whole_profile_REPORT_reloaded:false,exact_frozen31a_CPU_qualification:false,main4393_4394_4395_4396_qualification_transferred:false,full_PyTorch_qualification:false};
}
