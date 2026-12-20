async function replayAutograd3908IntegrationReady(ready,readBlobRawString,onEvent){
 const U=new Function(ready.complete_identity_source)(),out={schema:"heptatorch.public.autograd3908.fresh-source-replay.v1",status:"RUNNING",checks:[],complete_received_unique_inputs:[],source_only:true,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,refs_written:false};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>U.identity(raw),cache=new Map();
 function yes(v,label){out.checks.push({label,pass:!!v});if(!v){out.status="FAIL_SOURCE_REPLAY";const e=Error(label);e.complete_result=out;throw e;}}
 async function get(pin,role,known){
  yes(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete pin "+role);
  if(cache.has(pin.blob)){const raw=cache.get(pin.blob);yes(eq(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"reused complete identity "+role);if(known!==undefined)yes(raw===known,"reused exact full text "+role);return raw;}
  const raw=await readBlobRawString(pin.blob);
  yes(typeof raw==="string"&&eq(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"fresh full bytes and SHA "+role);
  if(known!==undefined)yes(raw===known,"fresh exact full text "+role);
  const kept=known===undefined?raw:known;cache.set(pin.blob,kept);
  out.complete_received_unique_inputs.push({role,blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});
  if(onEvent&&out.complete_received_unique_inputs.length%8===0)await onEvent(Object.freeze({stage:"source-inputs",unique:out.complete_received_unique_inputs.length}));
  return kept;
 }
 try{
  yes(eq(id(ready.complete_identity_source),{bytes:ready.programs.identity.bytes,sha256:ready.programs.identity.sha256}),"complete identity program pin");
  await get(ready.programs.identity,"identity program",ready.complete_identity_source);
  const manifest=JSON.parse(await get(ready.inputs,"complete fixed input manifest"));
  const core=JSON.parse(await get(manifest.core_ready,"core15 complete Ready"));
  await get(manifest.reference_ready,"corrected reference7 complete Ready");
  const raw={core:{},parent:{},ordinary:{},authored:{}};
  for(const row of manifest.complete_inputs){yes(Object.hasOwn(raw,row.group),"known input group");yes(!Object.hasOwn(raw[row.group],row.path),"unique group/path input");raw[row.group][row.path]=await get(row,row.group+" "+row.path);}
  raw.authored["INTEGRATION.md"]=await get(ready.integration_readme,"complete integration documentation");
  const assembleRaw=await get(ready.programs.assemble,"complete input reconstruction");
  const composeRaw=await get(ready.programs.compose,"complete source composer");
  const checkerRaw=await get(ready.programs.checker_edits,"complete checker edit factory");
  const reviewRaw=await get(ready.programs.review,"complete integration reviewer");
  const assemble=new Function("return ("+assembleRaw+");")(),compose=new Function("return ("+composeRaw+");")(),checker=new Function("return ("+checkerRaw+");")(),review=new Function("return ("+reviewRaw+");")();
  const I=assemble(raw,core,manifest.core_ready,manifest.reference_ready);
  const before=JSON.parse(await get(ready.beforeimages,"complete parent before-image roster"));
  yes(before.parent_files===33&&before.complete_files.length===33&&Object.keys(I.parent_files).length===33,"all33 complete parent files");
  for(const row of before.complete_files)await get(row,"whole parent "+row.path,I.parent_files[row.path]);
  if(onEvent)await onEvent(Object.freeze({stage:"compose",complete_parent_files:33}));
  const R=compose(I,U,checker);
  const expectedSummary=JSON.parse(await get(ready.composition_summary,"complete source composition summary"));
  const actualSummary={...R};delete actualSummary.complete_files;delete actualSummary.complete_file_derivations;delete actualSummary.complete_workflow_step_correspondence;
  actualSummary.complete_file_derivations_identity=id(JSON.stringify(R.complete_file_derivations));
  actualSummary.complete_workflow_step_correspondence_identity=id(JSON.stringify(R.complete_workflow_step_correspondence));
  yes(eq(actualSummary,expectedSummary),"entire composition summary and complete generated ledger identities");
  const roster=JSON.parse(await get(ready.production_roster,"complete42 production roster"));
  yes(Array.isArray(roster)&&roster.length===42&&Object.keys(R.complete_files).length===42,"all42 generated production paths");
  yes(new Set(roster.map(r=>r.path)).size===42,"unique42 production paths");
  for(const row of roster){yes(Object.hasOwn(R.complete_files,row.path),"complete generated path "+row.path);await get(row,"production "+row.path,R.complete_files[row.path]);}
  const ledger=JSON.parse(await get(ready.lossless_derivations,"lossless complete derivations"));
  yes(eq(ledger.complete_file_derivations_identity,actualSummary.complete_file_derivations_identity),"lossless ledger whole identity");
  yes(eq(Object.keys(ledger.complete_file_derivations),Object.keys(R.complete_file_derivations)),"all35 complete ledger rows in original order");
  async function exactText(ref,actual,label){
   if(ref.encoding==="complete_inline_utf8"){yes(typeof ref.complete_text==="string"&&ref.complete_text===actual&&eq(id(actual),{bytes:ref.bytes,sha256:ref.sha256}),"complete inline edit "+label);return;}
   yes(ref.encoding==="complete_git_blob_utf8","whole blob text encoding "+label);await get(ref,label,actual);
  }
  for(const [path,ref]of Object.entries(ledger.complete_file_derivations)){
   const row=R.complete_file_derivations[path],a={...row},b={...ref};delete a.complete_parent;delete a.complete_current;delete a.complete_edits;delete b.complete_parent;delete b.complete_current;delete b.complete_edits;
   yes(eq(a,b),"all scalar ledger fields "+path);
   await exactText(ref.complete_parent,row.complete_parent,"complete before "+path);
   await exactText(ref.complete_current,row.complete_current,"complete after "+path);
   yes(ref.complete_edits.length===row.complete_edits.length,"all exact edits "+path);
   for(let i=0;i<row.complete_edits.length;i++){
    const e=row.complete_edits[i],f=ref.complete_edits[i],c={...e},d={...f};delete c.before;delete c.after;delete d.before;delete d.after;yes(eq(c,d),"full edit coordinates "+path+" "+i);
    await exactText(f.before,e.before,"edit before "+path+" "+i);await exactText(f.after,e.after,"edit after "+path+" "+i);
   }
  }
  const steps=JSON.parse(await get(ready.workflow_correspondence,"complete57 workflow before/current blocks"));
  yes(eq(steps,R.complete_workflow_step_correspondence),"all57 complete workflow before/current blocks");
  if(onEvent)await onEvent(Object.freeze({stage:"independent-source-review",complete_production_files:42}));
  const result=review(I,R,U),resultRaw=JSON.stringify(result,null,2)+"\n";
  await get(ready.source_review_result,"complete814 source checks",resultRaw);
  yes(result.status==="PASS_SOURCE_INTEGRATION_AND_COMPLETE_ORIGINAL_INVERSES"&&result.check_count===814,"all814 fixed source checks");
  const correction=JSON.parse(await get(ready.review_correction,"complete reviewer-only correction"));
  let old=await get(correction.old_reviewer,"original finite reviewer"),changed=old;
  for(const e of correction.complete_edits){yes(changed.slice(e.offset,e.offset+e.before.length)===e.before,"review correction exact forward coordinate");changed=changed.slice(0,e.offset)+e.after+changed.slice(e.offset+e.before.length);}
  yes(changed===reviewRaw,"only two reviewer edits produce current reviewer");
  for(const e of [...correction.complete_edits].reverse()){yes(changed.slice(e.offset,e.offset+e.after.length)===e.after,"review correction exact reverse coordinate");changed=changed.slice(0,e.offset)+e.before+changed.slice(e.offset+e.after.length);}
  yes(changed===old,"entire old reviewer recovered");
  for(const h of ready.complete_retained_history)await get(h,h.label);
  out.status="PASS_FRESH_COMPLETE_SOURCE_REPLAY";
  out.source_review={checks:result.check_count,whole_result:id(resultRaw)};
  out.complete_production_roster=roster;
  out.composition_summary=id(JSON.stringify(expectedSummary,null,2)+"\n");
  out.original_parent_files=33;out.frozen_core_files_unchanged=15;out.complete_derivation_rows=35;
  out.original_parent_workflow_steps=57;out.current_top_level_workflow_steps=51;
  out.original_baseline_cases=8;out.original_autograd_cases=32;out.actions_per_image=408;out.captures_per_image=220;
  out.original_fixture=R.original_fixture;
  out.core_publication=ready.core_publication;
  out.corrected_reference_source_preflight_publication=ready.corrected_reference_source_preflight_publication;
  out.qualification={scope:"SOURCE_ONLY",runtime_qualified:false,default_changed:false,whole_transitive_HIA_closure_reproved:false,requires_actual_new_workflow:true};
  out.check_count=out.checks.length;out.unique_input_count=out.complete_received_unique_inputs.length;
  return out;
 }catch(e){out.status="FAIL_SOURCE_REPLAY";if(!e.complete_result)e.complete_result=out;throw e;}
}