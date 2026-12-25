"use strict";
function reviewHeavisideObserved(terminal,H,decoder,codec,metadataReader){
  const checks=[],canon=x=>JSON.stringify(x),eq=(a,b)=>canon(a)===canon(b);
  function need(ok,label){if(!ok)throw Error("observed-heaviside: "+label);checks.push({label,passed:true});}
  const sameId=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const decoded=decoder.decode(terminal,"OWNED_LEAF"),exact=metadataReader(terminal,"OWNED_LEAF",H,codec);
  const rows=new Map(decoded.rows.map(x=>[x.role,x])),indexed=new Map(exact.indexes.map(x=>[x.role,x])),absent=new Map(exact.missing.map(x=>[x.role,x]));
  const read=role=>{need(rows.has(role),"whole body "+role);return codec.parseBody(rows.get(role).raw).value;};
  need(rows.size===145&&decoded.binary.length===0&&indexed.size===117&&absent.size===5,"complete observed role counts");
  need(new Set([...rows.keys(),...indexed.keys(),...absent.keys()]).size===267,"267 unique disjoint roles");
  const context=read("current-job-json"),required={GITHUB_ACTIONS:"true",GITHUB_JOB:"public-heaviside-profile",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ID:"51696693467",GITHUB_RUN_ATTEMPT:"1",GITHUB_SHA:"d0c8da938b08c36d0ff547a9e0c86bf62595d744",GITHUB_REF:"refs/heads/hia/continuation-20261215",RUNNER_OS:"Linux"};
  for(const[k,v]of Object.entries(required))need(context[k]===v,"actual context "+k);
  const summary=read("workflow-summary"),stdout=read("workflow-stdout");
  need(eq(summary,stdout),"whole workflow summary equals stdout");
  need(summary.status==="PASS_ACTUAL_ONE_PROFILE_AND_PUBLIC_HEAVISIDE52","actual workflow status");
  need(summary.profile==="operator-inputs-gc-775ed"&&summary.client_variant==="i64-heaviside-v1","exact source profile and client variant");
  const phases=["python-source","build","read","install","functional","variant-source","variant-install","prepare","heaviside","heaviside-read"];
  need(eq(summary.phases.map(x=>x.label),phases)&&summary.phases.every(x=>x.status==="PASS"),"all original ten phase statuses");
  need(summary.completed_original_cases===52&&summary.actual_fixed_Torch52===true&&summary.actual_public_Heaviside52===true,"producer reports original52 reference and native cases");
  need(summary.primary_failure===null&&summary.retention_errors.length===0,"no workflow failure or retention error");
  need(summary.full_PyTorch_qualification===false&&summary.source_version_equivalence_qualified===false&&summary.historical_numeric_qualification_transferred===false,"qualification boundaries retained");
  need(summary.second_profile_build_created===false,"no second profile selected");
  const parentRun=read("stage-heaviside-runner.stdout"),parentRead=read("stage-heaviside-read-runner.stdout");
  need(eq(parentRun,parentRead),"independent parent readback matches run stdout");
  need(parentRun.status==="PASS_COMPLETE_STOPPED_HEAVISIDE52_FUNCTIONAL_WORKFLOW"&&parentRun.native_cases===52&&parentRun.reference_cases===52&&parentRun.primary_calls===104&&parentRun.continuations===4&&parentRun.source19===true,"original parent counts and readback status");
  need(sameId(parentRun.report,indexed.get("heaviside-parent-report").value.fact.identity),"indexed original parent report identity");
  const index=read("heaviside-complete-case-index");
  need(index.completed_cases.length===52&&new Set(index.completed_cases.map(x=>x.case_id)).size===52,"52 unique original case index entries");
  need(index.original_complete_record_count===108&&index.original_current_failure===null,"108 original records without current failure");
  need(index.original_status==="PASS_INSTALLED_PUBLIC_HEAVISIDE52_METHOD_AND_FUNCTION","native original status");
  need(index.full_PyTorch_qualification===false&&index.new_execution===false,"extraction did not rerun cases");
  need(sameId(index.original_report,indexed.get("heaviside-native-report").value.fact.identity),"indexed complete native report identity");
  const source=read("variant-source-report");
  need(source.status==="PASS_COMPLETE_HEAVISIDE_VARIANT_SOURCE_ONLY"&&source.original_controls===19&&source.actual_CPython===true,"actual variant19 SOURCE");
  need(source.complete_original19.total===19&&source.complete_original19.status==="PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY","whole original19 result");
  need(source.actual_HIA_executed===false&&source.actual_Torch_executed===false&&source.native_numeric_qualification===false,"source report did not execute HIA or Torch");
  const transport=read("heaviside-native-transport");
  need(transport.attempted_frames===2160&&transport.completed_frames===2160,"all2160 original native frames completed");
  need(transport.exit_code===0&&transport.process_stopped===true&&transport.clean_eof===true&&transport.error===null&&transport.cleanup_errors.length===0&&transport.automatic_request_retry===false,"native transport stopped cleanly");
  const native={bytes:16232448,sha256:"12f94033793691e11d306dc612d022b6a033b2723906070bb98ed9307b15c22a"};
  need(eq(transport.binary_before,native)&&eq(transport.binary_after,native),"observed native identity before and after");
  for(const[role,field]of [["heaviside-native-requests.frames.bin","requests.frames.bin"],["heaviside-native-responses.frames.bin","responses.frames.bin"],["heaviside-native-frames.jsonl","frames.jsonl"]]){
    const id=indexed.get(role).value.fact.identity;need(id.bytes===transport[field].bytes&&id.sha256===transport[field].sha256,"complete indexed transport identity "+role);
  }
  const runners=[];
  for(const row of decoded.rows.filter(x=>x.role.endsWith("runner.json"))){
    const v=codec.parseBody(row.raw).value;
    need(v.started===true&&v.exit_code===0&&v.forced_cleanup===false&&v.stdout_EOF===true&&v.stderr_EOF===true&&v.cleanup_errors.length===0&&v.running_descendants_after_cleanup.length===0,"complete stopped runner "+row.role);
    need(Number.isFinite(v.elapsed_seconds)&&v.elapsed_seconds>=0&&v.elapsed_seconds<v.timeout_seconds,"within original deadline "+row.role);
    runners.push({role:row.role,identity:row.identity,elapsed_seconds:v.elapsed_seconds,timeout_seconds:v.timeout_seconds,exit_code:v.exit_code});
  }
  need(runners.length===17,"17 complete original supervised runner records");
  const cases=[],unavailable=[];let successes=0,refusals=0,continuations=0,unsafeCaseTokens=0;
  const metadataKeys=["dtype","width","shape","strides","offset","storage_bytes","numel","logical_hex","physical_hex"];
  function broadcast(a,b){const n=Math.max(a.length,b.length),out=[];for(let k=0;k<n;k++){const x=a[a.length-n+k]??1,y=b[b.length-n+k]??1;if(x!==y&&x!==1&&y!==1)return null;out.push(x===1?y:x);}return out;}
  function word(meta,coordinates){
    const integer=x=>typeof x==="number"&&Number.isSafeInteger(x)?BigInt(x):x&&typeof x.__exact_decimal_integer__==="string"?BigInt(x.__exact_decimal_integer__):(()=>{throw Error("exact observed integer required");})();
    const shift=coordinates.length-meta.shape.length;let p=integer(meta.offset);
    for(let k=0;k<meta.shape.length;k++)p+=BigInt(meta.shape[k]===1?0:coordinates[k+shift])*integer(meta.strides[k]);
    need(p>=0n&&(p+1n)*16n<=BigInt(meta.physical_hex.length),"original observed I64 element address");
    const offset=Number(p*16n),s=meta.physical_hex.slice(offset,offset+16);let v=0n;
    for(let k=7;k>=0;k--)v=(v<<8n)|BigInt("0x"+s.slice(k*2,k*2+2));
    return {signed:v>=(1n<<63n)?v-(1n<<64n):v,hex:s};
  }
  function expectedHex(left,right,shape){
    const count=shape.reduce((a,b)=>a*b,1);need(Number.isSafeInteger(count)&&count>=0,"finite original observed output size");let out="";
    for(let i=0;i<count;i++){let n=i;const at=Array(shape.length).fill(0);for(let k=shape.length-1;k>=0;k--){at[k]=n%shape[k];n=Math.floor(n/shape[k]);}const x=word(left,at);out+=x.signed<0n?"0000000000000000":x.signed>0n?"0100000000000000":word(right,at).hex;}return out;
  }
  for(const e of index.completed_cases){
    const role="whole-case-result-"+e.case_id;
    if(!rows.has(role)){need(indexed.has(role)&&sameId(indexed.get(role).value.fact.identity,e),"indexed unprinted original case "+e.case_id);unavailable.push({case_id:e.case_id,identity:indexed.get(role).value.fact.identity});continue;}
    const row=rows.get(role),parsed=codec.parseBody(row.raw),v=parsed.value,c=v.complete_original_case,ops=v.complete_original_operations;
    unsafeCaseTokens+=parsed.unsafe_integer_lexemes.length;
    need(sameId(row.identity,e),"whole case extraction identity "+e.case_id);
    need(v.original_values_copied_without_reconstruction===true&&v.new_execution===false&&v.new_numeric_qualification===false,"original observations preserved "+e.case_id);
    need(sameId(v.original_report,index.original_report)&&v.original_report_status===index.original_status,"original complete native report binding "+e.case_id);
    need(c.input.id===e.case_id&&c.family==="heaviside"&&c.mode==="both","original case identity and both forms "+e.case_id);
    need(c.record_end-c.record_first===ops.length,"complete operation interval "+e.case_id);
    need(c.all_public_and_geometry_owners_released===true&&eq(c.exact_eight_table_counts,[0,0,0,0,0,0,0,0]),"reported original eight table zeros "+e.case_id);
    const primary=ops.filter(o=>o.kind!=="recovery");
    need(primary.length===2&&eq(primary.map(o=>o.route.method),["method","function"]),"both original public forms "+e.case_id);
    const left=c.actual_inputs.left.metadata,right=c.actual_inputs.right.metadata;
    need(left.dtype===2&&right.dtype===2&&left.width===8&&right.width===8,"original signed I64 inputs "+e.case_id);
    const shape=broadcast(left.shape,right.shape),want=shape===null?null:expectedHex(left,right,shape);
    for(const o of ops){
      need(o.full_input_owned_regions_unchanged===true,"reported inputs unchanged "+e.case_id+"/"+o.route.method+"/"+o.kind);
      need(o.route.case_id===e.case_id&&o.route.family==="heaviside","original route case binding "+e.case_id);
      if(o.kind==="recovery"){
        continuations++;need(o.route.opcode===158&&o.route.action===1&&o.status===0&&o.route.name==="bitwise_and","original successful continuation "+e.case_id);
        need(eq(o.expected_command,[158,1,1,o.left_handle,o.left_handle,0,0,0]),"original continuation command "+e.case_id);
        need(o.result.metadata.logical_hex===left.logical_hex,"original continuation logical bytes "+e.case_id);
      }else{
        need(o.route.opcode===150&&o.route.action===7&&o.route.name==="heaviside","original Heaviside route "+e.case_id);
        need(eq(o.expected_command,[150,1,7,o.left_handle,o.right_handle,0,0,0]),"original eight-word command "+e.case_id);
        if(o.kind==="reference-success"){
          successes++;need(shape!==null&&o.status===0&&o.expected_reference.status==="success","successful broadcast and reference "+e.case_id);
          need(metadataKeys.every(k=>eq(o.result.metadata[k],o.expected_reference.default[k])),"all nine complete metadata fields match stored reference "+e.case_id+"/"+o.route.method);
          need(eq(o.result.metadata.shape,shape)&&o.result.metadata.logical_hex===want,"independent signed Heaviside byte calculation "+e.case_id+"/"+o.route.method);
          need(o.result.witness.version_row[2]===0&&o.result.witness.public[4]===0,"fresh result version zero "+e.case_id+"/"+o.route.method);
        }else{
          refusals++;need(o.kind==="reference-refusal"&&shape===null&&o.status===2&&o.expected_reference.status==="error","original incompatible shape refusal "+e.case_id);
          need(o.whole_owner_rollback===true&&sameId(o.owner_before.raw,o.owner_after.raw),"recorded whole Owner rollback identity "+e.case_id);
          need(o.exact_Torch_error_text_qualified===false,"error text qualification remains false "+e.case_id);
        }
      }
    }
    cases.push({case_id:e.case_id,whole_identity:row.identity,original_case:v.original_case,primary_calls:primary.length,operations:ops.length,rank:shape?.length??null,shape,output_elements:shape?.reduce((a,b)=>a*b,1)??null,eight_table_counts:c.exact_eight_table_counts,unsafe_integer_tokens_preserved:parsed.unsafe_integer_lexemes.length});
  }
  need(cases.length===42&&unavailable.length===10,"42 complete cases and10 indexed cases");
  need(successes===80&&refusals===4&&continuations===4,"complete subset80 successes4 refusals4 continuations");
  const smokeNames=["f32_square_sum_default_backward","f64_square_sum_default_backward","f32_square_sum_selected_leaf_backward"],smoke=read("functional-report");
  need(smoke.status==="PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE"&&smoke.passed_cases===3&&smoke.actual_Torch_execution===false,"original three public smoke cases");
  for(const name of smokeNames){const c=read(name+"-case");need(c.status==="PASS"&&c.name===name&&Object.keys(c.checks).length===13&&Object.values(c.checks).every(x=>x===true)&&c.session_closed_after_context===true,"all13 original smoke observations "+name);}
  return {schema:"heptatorch.actual-heaviside52-root-observed-review.v1",status:"PASS_COMPLETE_AVAILABLE_OBSERVED_EVIDENCE",run:51696693467,job:159807995699,head:required.GITHUB_SHA,whole_terminal_identity:H.identity(terminal),workflow_summary:summary,parent_readback_summary:parentRead,original_native_case_index_identity:rows.get("heaviside-complete-case-index").identity,profile:native,complete_UTF8_roles:145,complete_binary_roles:0,indexed_roles:117,missing_failure_only_roles:5,producer_reported_cases:52,producer_reported_primary_calls:104,producer_reported_continuations:4,root_complete_cases:42,root_complete_primary_calls:84,root_complete_successes:successes,root_complete_refusals:refusals,root_complete_continuations:continuations,root_complete_operations:successes+refusals+continuations,root_cases:cases,indexed_case_bodies:unavailable,complete_runner_records:runners,metadata_unsafe_integer_lexemes_preserved:exact.indexes.reduce((n,x)=>n+x.unsafe_integer_lexemes.length,0),case_unsafe_integer_lexemes_preserved:unsafeCaseTokens,checks,check_count:checks.length,qualification:{full_PyTorch_qualification:false,formal_acceptance:"HOLD",complete_gates:0,total_gates:17,exact_frozen31a_source_oracle_qualified:false,all52_root_body_numeric_review_complete:false,compressed_Owner_bodies_read_by_root:false,full_transport_frame_bodies_read_by_root:false,profile_F64_fix_or_integrated_result_transferred:false},evidence_boundary:"Producer run and independent readback report all52 cases and104 primary calls plus4 continuations. Root verified42 complete extracted case bodies (84 primary calls plus4 original continuations) and full identities of10 indexed case bodies. Original large reports, compressed Owner objects and transport frame bodies remain indexed. Stored reference observations do not establish exact frozen31a source equivalence."};
}
