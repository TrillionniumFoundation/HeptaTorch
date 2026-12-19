function reviewOriginal94CaseValues(side,native,pure,strict,reference,source,image,U,writeExact,makeMath,checkOwner){
 let checks=0;const need=(v,s)=>{if(!v)throw Error("Original94 "+side+": "+s);checks++;},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"],math=makeMath(need,eq);
 need(native.status==="PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER"&&native.native_executed===true&&native.Torch_executed===false&&native.cases===94&&native.rows.length===94&&native.failed_cases.length===0,"entire actual native94 outcome");
 need(same(native.source,source)&&same(native.native,image)&&same(pure.source,source)&&same(pure.native,image)&&same(strict.source,source)&&same(strict.native,image),"native/pure/strict source and image");
 need(pure.status==="PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY"&&pure.cases===94&&pure.rows.length===94&&pure.complete_original_case_reports_equal===true&&pure.all_inputs_unchanged===true&&!pure.native_executed&&!pure.Torch_executed&&pure.error===null&&eq(pure.audit,{process_attempts:0,torch_import_attempts:0}),"complete original pure94 replay");
 need(strict.rows.length===94&&strict.cases===94&&strict.failures.length===0&&strict.all11_original_predicates===true&&strict.entire_before_after_custody_equal===true&&strict.all_native_pure_input_files_reread===true&&strict.error===null&&!strict.new_numerical_execution&&!strict.processes_launched&&!strict.Torch_imported,"complete original fixed92 join");
 need(reference.cases===92&&reference.rows.length===92&&reference.Torch_executed===true&&!reference.native_executed&&reference.observed_successes===80&&reference.observed_exceptions===12&&reference.error===null&&reference.rng_unchanged===true,"whole historical actual fixed Torch92");
 const pids=new Set(),names=new Set(),rows=[];let frames=0,owners=0,comparisons=0,values=0,normal=0,refusals=0,factory=0,resources=0;
 for(let i=0;i<94;i++){
  const a=native.rows[i],p=pure.rows[i],s=strict.rows[i];
  need(!names.has(a.name)&&Number.isSafeInteger(a.actual_pid)&&a.actual_pid>0&&!pids.has(a.actual_pid),"unique actual case and PID "+i);names.add(a.name);pids.add(a.actual_pid);
  need(p.index===i&&p.name===a.name&&s.name===a.name&&p.original_actual_native_pid===a.actual_pid&&s.native_pid===a.actual_pid&&!p.new_native_executed,"same native/pure/strict case "+i);
  need(a.status==="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER"&&a.error===null&&a.native_exit_code===0&&Number.isSafeInteger(a.frames)&&a.frames>0&&a.frames===p.frames&&a.complete_Owner_endpoints===2*a.frames,"whole native case outcome "+i);
  const caseIdentity=U.identity(writeExact(a));need(same(caseIdentity,p.original_case_report),"entire embedded case reproduces original independent-pure case pin "+i);
  checkOwner(a.final_complete_lifetime,i+"/final",true,need,eq);checkOwner(a.lifetime_before_matmul??a.lifetime_before_factory,i+"/before",false,need,eq);
  let fieldsForCase=0,computed=null;
  if(i<91){
   const ref=reference.rows[i];need(ref.index===i&&ref.name===a.name&&eq(ref.spec,a.spec)&&ref.actual_pid===s.Torch_pid,"same original actual reference and complete recipe "+i);
   const roles=i<80?["input_a","input_b","result"]:["input_a","input_b"];need(Array.isArray(s.comparisons)&&s.comparisons.length===roles.length,"all reference roles "+i);
   for(let j=0;j<roles.length;j++){const role=roles[j],c=s.comparisons[j];need(c.role===role&&c.all_equal===true&&eq(c.fields,fields),"all14 original fields "+i+"/"+role);math.geometry(a[role],i+"/"+role);for(const field of fields){need(eq(a[role][field],ref[role][field]),"exact native/Torch field "+i+"/"+role+"/"+field);fieldsForCase++;}}
   if(i<80){need(a.observed_matmul_status===0&&s.native_status===0&&ref.exception===null&&ref.result!==null,"actual forward "+i);computed=math.matmul(a.input_a,a.input_b,a.result);values+=computed.values;normal++;}
   else{need(a.spec.error===(i<86?2:7)&&a.observed_matmul_status===a.spec.error&&s.native_status===a.spec.error&&ref.exception&&ref.result===null&&s.scope==="native refusal and actual Torch exception","shape/dtype refusal "+i);refusals++;}
  }else if(i===91){
   const ref=reference.rows[i];need(ref.index===i&&ref.name===a.name&&eq(ref.spec,a.spec)&&ref.actual_pid===s.Torch_pid&&ref.exception&&ref.result===null,"original UInt64 reference exception");
   need(a.matmul_executed===false&&a.UInt64_tensor_creation_supported===false&&a.observed_matmul_status===null&&a.factory_observations.length===2&&s.native_factory_refusals===2&&s.native_Torch_tensor_comparisons===0&&s.native_scope==="factory-only refusal; matmul not executed","factory-only scope");
   for(let j=0;j<2;j++){const v=a.factory_observations[j];need(v.role===["a","b"][j]&&v.opcode===97&&v.native_status===7&&v.entire_before_after_Owner_equal===true,"recorded entire refused factory Owner endpoints unchanged");}factory++;
  }else{
   need(a.observed_matmul_status===2&&s.native_status===2&&s.scope==="native-only resource bound; no Torch parity claimed"&&!Object.hasOwn(s,"Torch_pid"),"native-only resource case "+i);resources++;
  }
  frames+=a.frames;owners+=a.complete_Owner_endpoints;comparisons+=fieldsForCase;
  rows.push({index:i,name:a.name,actual_native_pid:a.actual_pid,frames:a.frames,Owner_endpoints:a.complete_Owner_endpoints,entire_original_case:caseIdentity,native_Torch_fields:fieldsForCase,independent_exact_Int64:computed});
 }
 need(normal===80&&values===351&&refusals===11&&factory===1&&resources===2&&comparisons===3668,"all94 category/value/field counts");
 need(frames===1725&&owners===3450&&native.frames===frames&&native.complete_Owner_endpoints===owners&&pure.frames===frames&&pure.Owner_endpoints===owners&&strict.whole_report_native_frames===frames&&strict.whole_report_Owner_endpoints===owners,"whole frame/Owner census");
 need(strict.native_Torch_tensor_field_comparisons===comparisons&&strict.forward_values===values&&strict.numeric_forward_cases===normal,"entire strict counters independently recomputed");
 return {schema:"heptatorch.original94.complete-report.root-case-review.v1",status:"PASS_ALL94_WHOLE_CASE_PINS_EXACT_INT64_AND14_FIELDS",side,checks,source,image,cases:94,normal_forward_cases:normal,independent_exact_Int64_output_values:values,native_Torch_field_comparisons:comparisons,shape_dtype_refusals:refusals,factory_only_controls:factory,native_only_resource_cases:resources,frames,Owner_endpoints:owners,complete_case_reviews:rows,
 unsafe64bit_integer_lexemes_preserved:true,all94_embedded_case_bytes_reconstructed_to_original_pure_pins:true,recorded_complete_Owner_metadata_consistency_checked:true,complete_original_raw_Owner_payload_bytes_received:false,native_executed_here:false,Torch_executed_here:false,original_failures_reclassified:false,full_PyTorch_qualification:"HOLD"};
}