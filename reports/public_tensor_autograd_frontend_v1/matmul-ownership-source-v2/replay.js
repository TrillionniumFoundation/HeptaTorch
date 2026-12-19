async function replayMatmulWeakrefAndDtypeSource(readBlob,U,M){
 if(!M||M.schema!=="heptatorch.public-tensor-matmul.complete-rebase-inputs.v2"||!M.actual_published_parent||!M.final_production_roster||!M.final_complete_change_ledger||!M.expected_complete_output)throw Error("complete fixed final source manifest required");
 const memo=new Map();
 async function get(pin){
  if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("exact whole blob locator");
  let raw=memo.get(pin.blob_sha);
  if(raw===undefined){raw=await readBlob(pin);if(typeof raw!=="string")throw Error("whole UTF8 blob required");memo.set(pin.blob_sha,raw);}
  const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("complete blob identity "+pin.blob_sha);return raw;
 }
 async function joined(pin){
  const x=JSON.parse(await get(pin));let raw="",at=0;
  for(let k=0;k<x.parts.length;k++){const p=x.parts[k];if(p.ordinal!==k||p.start!==at||p.end-p.start!==p.bytes||p.bytes>800000)throw Error("whole source contiguous part identity");raw+=await get(p);at=p.end;}
  const id=U.identity(raw);if(at!==x.identity.bytes||id.bytes!==x.identity.bytes||id.sha256!==x.identity.sha256)throw Error("whole reassembled source identity");return raw;
 }
 const baseRaw=await joined(M.base_input_index),base=JSON.parse(baseRaw);
 if(base.parent_publication!=="a0f0cbabe63c2bfc780357e76cf6e8eac4d91b3c")throw Error("exact original signedzero parent");
 const cap=JSON.parse(await get(M.weakref_repair_capsule));
 if(U.identity(cap.complete_identity_source).sha256!=="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565")throw Error("exact identity implementation");
 const repair=new Function("return ("+cap.complete_generator+");")()(cap.complete_input,U);
 if(JSON.stringify(repair)!==JSON.stringify(cap.complete_result))throw Error("entire weakref repair output differs");
 const T="tools/public_tensor_autograd_frontend_v1/",A="tests/public_tensor_autograd_frontend_v1/";
 const core=[T+"package/heptatorch/tensors.py",A+"ownership_controls.py",A+"readback.py",T+"README.md"];
 const I={...base,complete_staged_files:{...base.complete_staged_files},complete_Runtime_edits:[...base.complete_Runtime_edits,repair.complete_Runtime_followup_edit]};
 for(const p of core){
  if(base.complete_staged_files[p]!==cap.complete_input.complete_before[p])throw Error("exact held core beforeimage "+p);
  I.complete_staged_files[p]=repair.complete_files[p];
 }
 const g=await get(M.weakref_assembly_generator),q=await get(M.weakref_finite_reviewer);
 if(g!==repair.complete_files["assembly-generator.js"]||q!==repair.complete_files["finite-source-review.js"])throw Error("complete repaired source generators differ");
 async function sourceSet(pin){
  const roster=JSON.parse(await get(pin)),rows=roster.production;
  if(!Array.isArray(rows)||rows.length!==33||roster.changed_count!==19||roster.unchanged_count!==14)throw Error("exact complete production roster");
  const files={};for(const row of rows){if(Object.hasOwn(files,row.path))throw Error("duplicate whole source path");files[row.path]=await get(row);}return {roster,files};
 }
 const held=await sourceSet(M.base_production_roster),weak=await sourceSet(M.weakref_production_roster);
 const integrated=new Function("return ("+await get(M.weakref_integrated_reviewer)+");")()(I,repair,{complete_files:weak.files},held.files,U);
 const Dinput=JSON.parse(await get(M.dtype_input)),D=JSON.parse(await get(M.dtype_result)),published=JSON.parse(await get(M.actual_published_parent));
 for(const row of published.origins){
  const raw=await get({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
  if(raw!==published.complete_current_files[row.path])throw Error("whole published dtype source "+row.path);
 }
 if(published.origins.length!==8||Object.keys(published.complete_current_files).length!==8)throw Error("complete fixed dtype eight source set");
 const assemble=new Function("return ("+g+");")(),review=new Function("return ("+q+");")();
 const composer=new Function("return ("+await get(M.dtype_rebase_program)+");")();
 const merged=composer(I,{complete_files:weak.files},Dinput,D,published,U,assemble,review);
 const final=await sourceSet(M.final_production_roster);
 if(final.roster.parent_publication!==published.commit)throw Error("exact current parent publication");
 for(const[p,raw]of Object.entries(final.files))if(raw!==merged.assembly.complete_files[p])throw Error("entire final generated source differs "+p);
 const ledgerRaw=await joined(M.final_complete_change_ledger),expectedLedger=JSON.stringify({schema:"heptatorch.public-tensor-matmul.complete-final-production-changes.v2",parent_publication:published.commit,original_signedzero_parent:base.parent_publication,complete_changes:merged.assembly.complete_changes,all_other_production_unchanged:true,original_candidate_ready:M.held_candidate_ready},null,2)+"\n";
 if(ledgerRaw!==expectedLedger)throw Error("complete final forward/inverse ledger mismatch");
 const actualBefore=published.complete_matmul_parent_bindings;
 if(!Array.isArray(actualBefore)||actualBefore.length!==32)throw Error("all actual32 parent source bindings");
 const seen=new Set();
 for(const row of actualBefore){
  if(seen.has(row.path)||row.commit!==published.commit||typeof merged.input.complete_parent_sources[row.path]!=="string")throw Error("whole exact parent path");
  seen.add(row.path);
  const before=await get(row);
  if(before!==merged.input.complete_parent_sources[row.path])throw Error("actual published parent bytes differ "+row.path);
 }
 const result={schema:"heptatorch.public-tensor-matmul.complete-source-replay-result.v2",status:"PASS_COMPLETE_SOURCE_WEAKREF_REPAIR_AND_DTYPE_TWO_ORDER_COMPOSITION_ONLY",parent_publication:published.commit,original_signedzero_parent:base.parent_publication,complete_repair_checks:repair.checks,complete_assembly_checks:merged.assembly.checks,complete_finite_source_review:merged.finite_review,complete_expired_weakref_integrated_review:integrated,complete_dtype_rebase_review:merged.review,complete_final_production_roster:final.roster.production,complete_input_identity:U.identity(baseRaw),complete_final_change_ledger_identity:U.identity(ledgerRaw),complete_actual_parent_bindings:actualBefore,whole33production_readback_equal:true,whole32parent_readback_equal:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,actual_race_or_leak_observed:false,canonical_default_changed:false,global_coverage_counts_changed:false};
 const raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==await get(M.expected_complete_output))throw Error("entire final source replay output differs byte for byte");
 return result;
}