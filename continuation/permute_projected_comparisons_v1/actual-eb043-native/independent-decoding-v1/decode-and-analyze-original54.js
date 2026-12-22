function decodePermuteProjectedConsole(log,H,expected) {
 const marker="HEPTATORCH_PERMUTE_COMPARISONS_V1 ",bound=32768;
 const need=(v,m)=>{if(!v)throw Error(m);};
 const equal=(a,b)=>a&&b&&a.bytes===b.bytes&&a.blob_sha===b.blob_sha&&a.sha256===b.sha256;
 const exact=(raw,id)=>equal(H.identity(raw),id);
 function b64(s){
  need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64");
  const t="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let p=0;
  for(let i=0;i<s.length;i+=4){const a=t.indexOf(s[i]),b=t.indexOf(s[i+1]),c=s[i+2]==="="?0:t.indexOf(s[i+2]),d=s[i+3]==="="?0:t.indexOf(s[i+3]);if(i+4===s.length){if(pad===2)need((b&15)===0,"pad bits2");if(pad===1)need((c&3)===0,"pad bits1");}const x=(a<<18)|(b<<12)|(c<<6)|d;if(p<out.length)out[p++]=(x>>>16)&255;if(p<out.length)out[p++]=(x>>>8)&255;if(p<out.length)out[p++]=x&255;}return out;
 }
 function utf8(a){
  const out=[];for(let i=0;i<a.length;){let x=a[i++],n=0,v=x;if(x>=128){if(x>=194&&x<=223){n=1;v=x&31;}else if(x>=224&&x<=239){n=2;v=x&15;}else if(x>=240&&x<=244){n=3;v=x&7;}else throw Error("UTF8 lead");need(i+n<=a.length,"short UTF8");for(let j=0;j<n;j++){const y=a[i++];need(y>=128&&y<=191,"UTF8 continuation");v=(v<<6)|(y&63);}need((n!==1||v>=128)&&(n!==2||v>=2048)&&(n!==3||v>=65536)&&v<=1114111&&!(v>=55296&&v<=57343),"UTF8 canonical");}out.push(String.fromCodePoint(v));}return out.join("");
 }

 let begin=null,done=false;const pieces=[],parts=[],events=[];
 const lines=log.split("\n");
 for(let i=0;i<lines.length;i++){
  const line=lines[i].replace(/\r$/,"").replace(/^\uFEFF/,"").replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z /,"");
  if(!line.startsWith(marker))continue;
  const r=JSON.parse(line.slice(marker.length));events.push({line:i+1,kind:r.kind,path:r.path,log_container_BOM_before_timestamp:lines[i].startsWith("\uFEFF")});
  if(r.kind==="begin"){need(begin===null&&!done,"one begin");need(equal(r.complete_identity,expected),"declared whole identity");need(r.part_bytes_bound===bound&&r.part_count===Math.ceil(expected.bytes/bound),"declared part bounds");begin=r;}
  else if(r.kind==="part"){need(begin&&!done&&r.path===begin.path,"active exact path");need(r.ordinal===pieces.length&&r.offset_bytes===r.ordinal*bound&&r.ordinal<begin.part_count,"part order and offset");const a=b64(r.base64);need(a.length===Math.min(bound,expected.bytes-r.offset_bytes)&&exact(a,r),"part three identities");pieces.push(a);parts.push({line:i+1,ordinal:r.ordinal,offset_bytes:r.offset_bytes,identity:H.identity(a)});}
  else if(r.kind==="end"){need(begin&&!done&&r.path===begin.path,"one exact end");need(equal(r.complete_identity,expected)&&r.complete_bytes===expected.bytes&&r.part_count===begin.part_count&&pieces.length===r.part_count,"end identities and all parts");done=true;}
  else throw Error("unknown exact marker kind");
 }
 need(begin&&done,"complete begin/end");const a=new Uint8Array(expected.bytes);let at=0;for(const p of pieces){a.set(p,at);at+=p.length;}need(at===a.length&&exact(a,expected),"whole reconstructed bytes");const raw=utf8(a);need(exact(raw,expected),"whole UTF8 roundtrip");
 return {schema:"heptatorch.permute-fixed27.original-console-decoding.v1",status:"COMPLETE_ORIGINAL_PROJECTED_BYTES_VERIFIED",source_log_identity:H.identity(log),complete_identity:expected,path:begin.path,part_count:parts.length,complete_marker_events:events,complete_parts:parts,complete_raw_utf8:raw,new_experiment_executed:false,original_verdict_reclassified:false};
}

function diffs(a,b,path=""){
 if(a===b)return [];
 const ta=a===null?"null":Array.isArray(a)?"array":typeof a,tb=b===null?"null":Array.isArray(b)?"array":typeof b;
 if(ta!==tb||!(a&&typeof a==="object"))return [{path,kind:ta===tb?"value":"type",complete_native:a,complete_Torch:b}];
 const out=[];for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])]){
  const q=path+"/"+k.replace(/~/g,"~0").replace(/\//g,"~1");
  if(!Object.hasOwn(a,k)||!Object.hasOwn(b,k))out.push({path:q,kind:"presence",native_present:Object.hasOwn(a,k),Torch_present:Object.hasOwn(b,k),...(Object.hasOwn(a,k)?{complete_native:a[k]}:{}),...(Object.hasOwn(b,k)?{complete_Torch:b[k]}:{})});
  else out.push(...diffs(a[k],b[k],q));
 }
 return out;
}

function analyzeEb043OriginalComparisons(I,log,H) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256&&a.blob_sha===b.blob_sha;
 need(same(H.identity(log),I.complete_terminal),"exact original terminal");
 const decoded=decodePermuteProjectedConsole(log,H,I.complete_projection),raw=decoded.complete_raw_utf8;
 const P=JSON.parse(raw),checks=P.complete_projected_checks;
 need(P.schema==="heptatorch.permute.fixed27.complete-projected-comparison-retention.v1"&&P.status==="COMPLETE_PROJECTED_COMPARISONS_RETAINED","original projection schema");
 need(P.comparison_count===54&&Array.isArray(checks)&&checks.length===54&&P.complete_population.cases.length===27,"original complete population");
 need(P.original_gate_changed===false&&P.original_report_changed===false&&P.comparison_or_numeric_rules_changed===false&&P.actual_native_executed_by_capture===false&&P.actual_Torch_executed_by_capture===false&&P.no_inner_projected_field_filtered===true,"unchanged original capture scope");
 need(P.complete_capture_source_pin.path===I.capture_source.path&&same(P.complete_capture_source_pin,I.capture_source),"exact original capture source");
 need(JSON.stringify(P.retained_comparison_fields)===JSON.stringify(["side","ordinal","name","equal","complete_native","complete_Torch"]),"complete six original fields");
 let scalar_numbers=0;
 function numeric_domain(x,path) {
  if(typeof x==="number"){need(Number.isFinite(x),"nonfinite JSON number");need(!Number.isInteger(x)||Number.isSafeInteger(x),"unsafe integer needs lossless parsing "+path);scalar_numbers++;}
  else if(x&&typeof x==="object")for(const [key,value]of Object.entries(x))numeric_domain(value,path+"/"+key);
 }
 numeric_domain(P,"");
 const rows=checks.map((r,index)=>{
  need(r.side===(index<27?"a":"b")&&r.ordinal===index%27&&r.name===P.complete_population.cases[index%27].name,"exact side, ordinal, fixed case name");
  need(typeof r.equal==="boolean"&&JSON.stringify(Object.keys(r).sort())===JSON.stringify(["side","ordinal","name","equal","complete_native","complete_Torch"].sort()),"exact retained row fields");
  const differences=diffs(r.complete_native,r.complete_Torch);
  need(r.equal===(differences.length===0),"original equality verdict agrees with complete untouched projections");
  for(const item of differences)item.classification=/\/(?:complete_gradients|final_gradients)\//.test(item.path)&&/\/stride\/\d+$/.test(item.path)?"retained_gradient_stride":/\/root\/version_decimal$/.test(item.path)?"root_gradient_version":"other_original_field";
  return {side:r.side,ordinal:r.ordinal,name:r.name,original_equal:r.equal,source_JSON_pointer:"/complete_projected_checks/"+index,complete_differences:differences,difference_count:differences.length};
 });
 const cold=[];
 for(let index=0;index<27;index++)cold.push({ordinal:index,name:checks[index].name,complete_native_a_equals_b:diffs(checks[index].complete_native,checks[index+27].complete_native).length===0,complete_Torch_a_equals_b:diffs(checks[index].complete_Torch,checks[index+27].complete_Torch).length===0});
 const categories={},paths={};
 for(const row of rows)for(const item of row.complete_differences){categories[item.classification]=(categories[item.classification]||0)+1;paths[item.path]=(paths[item.path]||0)+1;}
 const matched=rows.filter(row=>row.original_equal).length,verdict=matched===54?"MATCH_OBSERVED_DIAGNOSTIC_ONLY":"SEMANTIC_DIFFERENCE_OBSERVED";
 need(P.original_report_status===verdict&&P.complete_comparison_envelope.status===verdict&&P.complete_comparison_envelope.complete===true,"original report/envelope verdict");
 for(const name of ["numeric_qualified","included_in_core61","old_populations_replaced","full_PyTorch_qualified"])need(P.complete_comparison_envelope[name]===false,"original qualification boundary "+name);
 const receipt={...decoded};delete receipt.complete_raw_utf8;
 return {
  schema:"heptatorch.permute-fixed27.original54-complete-difference-analysis.v1",
  status:"COMPLETE_ORIGINAL_54_PROJECTIONS_AND_DIFFERENCES_RETAINED",
  original_execution:I.original_execution,
  original_terminal_manifest:I.terminal_manifest,
  complete_decoding:receipt,
  complete_original_projection_identity:H.identity(raw),
  complete_original_report_identity:P.complete_report_identity,
  original_report_status:P.original_report_status,
  original_primary_present:P.original_primary_present,
  original_complete_primary:P.original_complete_primary,
  complete_original_comparison_envelope:P.complete_comparison_envelope,
  complete_original_declaration_pins:P.complete_declaration_pins,
  original_scope:{retained_fields:P.retained_comparison_fields,unprojected_original_fields:P.unprojected_original_fields_retained_in_original_report,no_inner_projected_field_filtered:P.no_inner_projected_field_filtered},
  original_comparisons:54,original_equal:matched,original_unequal:54-matched,
  complete_54_comparison_analysis:rows,
  complete_27_cold_consistency: cold,
  complete_difference_category_counts:categories,complete_exact_path_counts:paths,
  total_original_difference_leaves:rows.reduce((n,row)=>n+row.difference_count,0),
  original_step66_failure:I.original_step66_failure,
  analysis_scope:{hosted_JavaScript_only:true,original_log_requested_again:false,new_tensor_experiments:false,numeric_or_address_normalization:false,numerical_tolerance_used:false,source_projected_UTF8_rewritten:false,complete_scalar_JSON_numbers_checked:scalar_numbers,unsafe_integer_coercions:0,original_gate_or_numeric_verdict_changed:false,new_numeric_qualification:false,unprojected_773MB_report_recovered:false},
  transport_note:"Two original log lines begin with U+FEFF before their timestamp. Only that log-container prefix is accepted during marker detection; every payload byte and all 108 part identities plus whole projection identities are verified unchanged."
 };
}
