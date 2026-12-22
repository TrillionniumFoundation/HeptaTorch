function deriveBoundedUpstreamTransport(I,B,H){
 const checks=[];
 function need(ok,reason){if(!ok)throw Error(reason);checks.push(reason);}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function pin(raw,path){return {path,...H.identity(raw)};}
 function checkIdentity(raw,p){const q=H.identity(raw);need(q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256,"whole three-part identity: "+p.path);return raw;}
 function read(p){need(typeof B[p.blob_sha]==="string","whole input available: "+p.path);return checkIdentity(B[p.blob_sha],p);}
 function charIndex(raw,bytes){let n=0,i=0;for(const char of raw){if(n===bytes)return i;n+=H.utf8(char).length;i+=char.length;if(n>bytes)throw Error("non-boundary UTF8 offset");}if(n===bytes)return i;throw Error("out of range byte offset");}
 function apply(raw,edits){let x=raw;for(const e of edits){const at=charIndex(x,e.offset_in_current_before_bytes);need(x.slice(at,at+e.before.length)===e.before,"complete old literal at its actual sequential byte offset");need(e.expected_before_occurrences>0&&x.split(e.before).length-1===e.expected_before_occurrences,"exact complete old literal multiplicity");x=x.slice(0,at)+e.after+x.slice(at+e.before.length);}return x;}
 function inverse(raw,edits){let x=raw;for(const e of [...edits].reverse()){const at=charIndex(x,e.offset_in_current_before_bytes);need(x.slice(at,at+e.after.length)===e.after,"complete new literal at its inverse byte offset");x=x.slice(0,at)+e.before+x.slice(at+e.after.length);}return x;}
 function steps(raw){const ms=[...raw.matchAll(/^      - name: /gm)];return ms.map((m,i)=>raw.slice(m.index,ms[i+1]?.index??raw.length));}
 need(I.schema==="heptatorch.fixed-upstream.transport-construction-input.v1","fixed construction schema");
 need(I.author_parts.length===5&&I.author_assembly_edits.length===2&&I.dual_root_edits.length===12,"five complete authored chunks and two explicit reviewed correction layers");
 const assembled=I.author_parts.map(read).join("");
 const initial=apply(assembled,I.author_assembly_edits);
 need(inverse(initial,I.author_assembly_edits)===assembled,"whole error-retention correction inverse");
 const beforeNormalization=apply(initial,I.dual_root_edits);
 need(inverse(beforeNormalization,I.dual_root_edits)===initial,"whole dual-checkout correction inverse");
 need(I.delta_seconds_normalization_edits.length===1,"one exact delta-seconds numeric normalization");
 const beforeResponseRetention=apply(beforeNormalization,I.delta_seconds_normalization_edits);
 need(inverse(beforeResponseRetention,I.delta_seconds_normalization_edits)===beforeNormalization,"whole Retry-After leading-zero correction inverse");
 need(I.returned_response_retention_edits.length===1,"one complete successful-response observation retention block");
 const program=apply(beforeResponseRetention,I.returned_response_retention_edits);
 need(inverse(program,I.returned_response_retention_edits)===beforeResponseRetention,"whole returned-response attempt retention inverse");
 checkIdentity(program,I.expected_program);
 need(I.transport_input.transport_program.blob_sha===I.expected_program.blob_sha,"transport input binds the exact complete executable");
 const inputRaw=JSON.stringify(I.transport_input,null,2)+"\n";
 checkIdentity(inputRaw,I.expected_transport_input);
 const originalPins=[I.transport_input.original_supervisor,...["reference","properties","object"].map(k=>I.transport_input.entries[k]),...["reference","properties","object"].map(k=>I.transport_input.agreements[k])];
 need(originalPins.length===7&&new Set(originalPins.map(p=>p.path)).size===7,"all seven unchanged original runtime source inputs");
 const originalSources=originalPins.map(p=>{read(p);const r=I.original_inputs_in_that_tree.find(x=>x.pin.path===p.path);need(r&&eq(r.pin,p)&&r.actual.sha===p.blob_sha&&r.actual.type==="blob"&&r.actual.mode==="100644","unchanged original input in the actual fixed dtype checkout: "+p.path);return p;});
 need(I.original_checkout.commit==="670904d2fa16aa29a18d986ae4f2b7d1a0842bf4"&&I.original_checkout.tree==="ab86b5cf6a0655994cd390b5c479eb8fde508ff1","actual immutable original checkout");
 const workflowRows=[];
 need(I.workflows.length===2&&I.workflows[0].kind==="mean"&&I.workflows[1].kind==="arg","only the requested Mean100 and Arg164 workflows");
 for(const row of I.workflows){
  const before=read(row.before);
  need(row.edits.length===4&&row.edits.every(e=>e.expected_before_occurrences===1),"only four exact unique literals for runtime triggers, two invocations and archive sources");
  const after=apply(before,row.edits);
  checkIdentity(after,row.expected_after);
  const restored=inverse(after,row.edits);
  need(restored===before,"whole workflow inverse: "+row.kind);
  const oldSteps=steps(before),newSteps=steps(after);
  need(oldSteps.length===50&&newSteps.length===50,"all fifty original workflow steps remain");
  const changed=[];
  for(let j=0;j<oldSteps.length;j++){if(oldSteps[j]!==newSteps[j])changed.push(j+1);else need(true,"whole unchanged original step "+row.kind+" "+(j+1));}
  need(eq(changed,[34,39,48])&&eq(changed,row.changed_step_indices),"only the two capture steps and original archive source list change");
  need(after.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"original activation display-name equality retained");
  need(after.includes("  cancel-in-progress: false\n")&&after.includes("    timeout-minutes: 360\n"),"original execution concurrency and whole-job limit retained");
  need(after.includes("          ref: 670904d2fa16aa29a18d986ae4f2b7d1a0842bf4\n")&&after.includes("          path: .frontend\n"),"original old and new checkout roots retained");
  need(after.includes("            /continuation/\n            /.github/workflows/\n"),"unchanged current checkout includes the two transport files");
  for(const role of ["properties","object"]){
   const edit=row.edits.find(e=>e.purpose.includes("complete "+role+" source capture"));
   need(Boolean(edit),"both exact original capture blocks are bound");
   need(edit.after.includes('--repository "$GITHUB_WORKSPACE" --transport-repository "$GITHUB_WORKSPACE/.frontend"'),"explicit original and transport repositories");
   need(edit.after.includes("--input-sha256 "+I.expected_transport_input.sha256+" --entry "+role),"exact transport manifest and original role");
   need(edit.after.includes(I.expected_program.sha256+"  .frontend/"+I.expected_program.path)&&edit.after.includes(I.expected_transport_input.sha256+"  .frontend/"+I.expected_transport_input.path),"whole executable and manifest hashes before execution");
   const output=role==="properties"?"$RUNNER_TEMP/hia-dtype-properties-runtime/evidence/upstream-sources":"$RUNNER_TEMP/hia-public-dtype-object/evidence/upstream-sources";
   need(edit.before.includes('--output "'+output+'"')&&edit.after.includes('--output "'+output+'"'),"original fresh source-output path retained");
   need(edit.after.includes('--transport-output "$'+row.scope+"/transport/"+role+'"'),"complete transport evidence inside the existing candidate archive scope");
  }
  need(row.edits[3].after.includes("workspace/.frontend/"+I.expected_program.path)&&row.edits[3].after.includes("workspace/.frontend/"+I.expected_transport_input.path),"complete new sources included in original PAX archive");
  need(newSteps[48]===oldSteps[48]&&newSteps[49]===oldSteps[49],"both whole original always-upload steps unchanged");
  const oldPaths=before.slice(before.indexOf("    paths:\n"),before.indexOf("  workflow_dispatch:"));
  const newPaths=after.slice(after.indexOf("    paths:\n"),after.indexOf("  workflow_dispatch:"));
  need(newPaths.split("\n").length===oldPaths.split("\n").length+2,"only two exact new runtime triggers");
  workflowRows.push({path:row.before.path,before:row.before,after:row.expected_after,complete_before_utf8:before,complete_after_utf8:after,edits:row.edits,complete_inverse_identity:H.identity(restored),whole_inverse_equals_complete_before:true,unchanged_whole_step_count:47,changed_step_indices:changed});
 }
 return {schema:"heptatorch.fixed-upstream.transport-construction-return.v1",status:"PASS_COMPLETE_SOURCE_AND_WORKFLOW_DERIVATION",
  program:{pin:I.expected_program,complete_utf8:program,whole_original_assembly_inverse_identity:H.identity(assembled),author_parts:I.author_parts,author_assembly_edits:I.author_assembly_edits,dual_root_edits:I.dual_root_edits,delta_seconds_normalization_edits:I.delta_seconds_normalization_edits,returned_response_retention_edits:I.returned_response_retention_edits},
  input:{pin:I.expected_transport_input,complete_utf8:inputRaw},
  original_sources:originalSources,original_checkout:I.original_checkout,workflows:workflowRows,
  checks,check_count:checks.length,
  actual_CPython_executed:false,actual_network_executed:false,actual_HIA_executed:false,actual_Torch_executed:false,
  numerical_qualification:false,reference_or_source_content_predicates_changed:false,
  limits:{max_attempts:5,per_opening_real_signal_deadline_seconds:180,original_supervisor_capture_deadline_seconds:900},
  scope:"same immutable source URLs and complete original content validators; two workflow transport invocations only"};
}
