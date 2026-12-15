function receiveSavedADleaf235(input,h){
const need=(x,m)=>{if(!x)throw Error(m)};
const pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const api=JSON.parse(input.api),run=JSON.parse(api.run.structuredContent.content),jobs=api.jobs.structuredContent.jobs,artifacts=api.artifacts.structuredContent.artifacts;
need(run.id===49524736400&&run.run_attempt===1&&run.head_sha==='e003318a37ae98edb2ff3b70a00e0931d3bd7b3a'&&run.event==='push'&&run.status==='completed'&&run.conclusion==='success','exact original reference run');
need(run.path==='.github/workflows/typed-saved-adleaf228-reference.yml','exact published reference workflow');
need(jobs.length===1&&jobs[0].id===152473214004&&jobs[0].run_id===run.id&&jobs[0].status==='completed'&&jobs[0].conclusion==='success','actual original terminal job');
need(jobs[0].steps.length===17,'entire original step census');
for(const step of jobs[0].steps)need(step.status==='completed'&&step.conclusion===([11,14].includes(step.number)?'skipped':'success'),'original step '+step.number);
need(input.log===api.log.structuredContent.content&&pin(input.log).bytes===4946269&&pin(input.log).sha256==='f716c6f8558866335ca1f77c319003e19f6910e0d9892feb9208594bbcce8f59','complete original job log');
const rows=[],boms=[];
for(const [i,line]of input.log.split('\n').entries()){
 const m=line.match(/^(\uFEFF?)(\d{4}-\d\d-\d\dT[0-9:.]+Z) (\{.*\})\r?$/);
 if(!m)continue;const value=h.losslessJson(m[3]);rows.push({line:i+1,timestamp:m[2],text:m[3],value});if(m[1])boms.push(i+1);
}
const all=s=>rows.filter(r=>r.value.status===s),one=s=>{const a=all(s);need(a.length===1,'unique original status '+s);return a[0].value};
need(one('PASS_RUNTIME_DISCOVERY_ISOLATION_AND_EXIT_PROPAGATION').cases===3,'actual runtime discovery');
const source=one('PASS_ALL_SOURCE_PINS_AND_AST_WITHOUT_IMPORTS');
need(source.Python_modules===14&&source.Torch_imported===false&&source.native_executed===false&&Object.keys(source.files).length===20,'all20 source pins and14 AST');
const counts={backward_calls:70,cases:20,checkpoints:670,errors:0,fields:45390,gradient_accesses:70,lifetimes:20,public_accesses:80,saved_events:200,snapshots:2670,success:20};
for(const s of ['PASS_REFERENCE_CAPTURE_COMPLETE20','PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION','PASS_COMPLETE_REFERENCE_OBSERVATIONS'])need(eq(one(s).counts,counts),'complete observed counts '+s);
need(one('PASS_COMPLETE_REFERENCE_OBSERVATIONS').observation_errors.length===0,'all errors preserved and actually absent');
const installed=all('PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION');
need(installed.length===3,'preparation and original before/after installation outputs');
for(const {value:v}of installed){
 need(v.installation_files===17449&&v.wheel_members===12567&&v.wheel_member_bytes===751277549&&v.wheel.bytes===209530490&&v.wheel.sha256==='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3','original complete fixed private installation');
 for(const k of ['all_private_inodes_unique','all_regular_files','all_single_link','complete_wheel_member_bytes_and_modes_verified','original_immutable_member_and_installed_mode_predicates_used','pip_rewritten_RECORD_checked_as_copied_installation_metadata','public_installation_not_reused'])need(v[k]===true,'original installation '+k);
 need(v.native_executed===false&&v.torch_executed===false,'installation did not execute native or Torch');
}
need(eq(installed[1].value,installed[2].value),'complete original before and after installation equality');
const wrappers=rows.filter(r=>r.value.schema==='heptatorch.saved-adleaf228.original-line.v1');
need(wrappers.length===20&&new Set(wrappers.map(r=>r.value.case_id)).size===20,'all20 complete original lines including BOM-prefixed timestamps');
let raw='',observed=[];for(const {value:v}of wrappers){const p=pin(v.original_line_utf8);need(p.bytes===v.bytes&&p.sha256===v.sha256&&v.original_line_utf8.endsWith('\n'),'whole original JSONL line');const j=h.losslessJson(v.original_line_utf8);need(j.case_id===v.case_id&&j.status==='ok','original case identity and actual result');raw+=v.original_line_utf8;observed.push(j);}
need(raw===input.observations&&pin(raw).bytes===2621637&&pin(raw).sha256==='d1079eeed12281c769a86b70a4c45b26843518e4f8080935ce5437f4023b5c99','entire original JSONL agrees with actual artifact');
const transport=h.losslessJson(input.transport),replay=h.losslessJson(input.replay),manifest=h.losslessJson(input.manifest);
need(transport.status==='PASS_ALL_ORIGINAL_COMPACT_BYTES_AND_MEMBER_METADATA'&&transport.run_id===run.id&&transport.job_id===jobs[0].id&&transport.artifact_id===16877146291,'whole compact transport original identity');
need(transport.logical_members===125&&transport.regular_files===95&&transport.regular_bytes===29256203&&transport.directories===25&&transport.symlinks===5&&transport.complete_records.length===125,'entire125 member census');
need(transport.symlinks_created===false&&transport.symlink_targets_followed===false&&transport.exact_PAX_nanoseconds===true&&transport.native_executed===false&&transport.Torch_executed===false,'transport did not execute archived source or follow links');
const files=new Map(transport.complete_records.filter(r=>r.kind==='file').map(r=>[r.path,r]));
need(files.size===95&&manifest.members.length===125&&manifest.missing_inputs.length===0,'complete unique original manifest and bodies');
for(const row of manifest.members){const t=transport.complete_records.find(r=>r.path===row.path);need(t&&eq(t.original,row),'entire original member metadata');if(row.kind==='file')need(t.identity.bytes===row.size&&t.identity.sha256===row.sha256,'entire original regular body');}
for(const[path,p]of Object.entries(source.files)){const r=files.get('workspace/'+path);need(r&&r.identity.bytes===p.bytes&&r.identity.sha256===p.sha256,'all20 original source bytes in actual compact');}
need(replay.status==='PASS_UNMODIFIED_ORIGINAL20_READER_AND_EXACT_SUMMARY'&&eq(replay.counts,counts)&&replay.original_complete_summary_proof_equal===true&&replay.all_twenty_readable_original_rows_equal===true,'actual original reader result');
need(replay.all_final_lifetime_failures.length===0&&replay.Torch_executed===false&&replay.native_executed===false&&replay.wheel_and_private_installed_bodies_locally_recovered===false,'reader boundary');
need(replay.reader.bytes===31409&&replay.reader.sha256==='4891829662ca9fadbb8dc4de097e390c1795f20f6b9c01badb9a9d475fcd66c0'&&Object.keys(replay.complete_new_local_inputs).length===33,'whole unmodified reader and all33 actual input bodies');
for(const v of Object.values(replay.complete_new_local_inputs)){const f=files.get(v.archive_path);need(f&&eq(v.original_archive_metadata,f.original)&&eq(v.complete_body,f.identity),'all original reader bodies bound to compact');}
need(eq(replay.observations,pin(raw)),'entire log and original archive JSONL are the same bytes');
const archives=all('EVIDENCE_ARCHIVED').map(r=>r.value);need(archives.length===2,'both original archive receipts');
need(archives[0].members===125&&archives[0].archive_sha256==='17b65953c8222099fe8c389b9e9a92b1ccf320403de7e274e889f1ff3f5a4555'&&archives[1].members===37518,'original compact and primary archive counts');
for(const a of archives)need(a.qualification==='transport-only'&&a.missing_inputs.length===0,'original complete archive selection');
const fixed=[{id:16877146291,size:3323858,sha:'1cabed5c52e006c2d72a32f708d7393722a06ccc6b6924e7e8746d43072e9460'},{id:16876496397,size:909873529,sha:'2d6e2b16edd25d0b6fb0e973d5e5cbe45150c43dd8d8039d19ef1e1d1d3d5694'}];
need(artifacts.length===2,'both exact original artifacts');
for(const f of fixed){const a=artifacts.find(v=>v.id===f.id);need(a&&a.size_in_bytes===f.size&&a.digest==='sha256:'+f.sha&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,'original artifact API binding');need(input.log.includes('SHA256 digest of uploaded artifact zip is '+f.sha)&&input.log.includes('Final size is '+f.size+' bytes. Artifact ID is '+f.id),'positive original complete upload receipt');}
let actualCheckpoints=0,actualSnapshots=0,actualAliases=0;
const observedCases=observed.map(r=>{
 actualCheckpoints+=r.timeline.length;actualSnapshots+=r.timeline.reduce((n,x)=>n+Object.keys(x.snapshots).length,0);actualAliases+=r.timeline.reduce((n,x)=>n+Object.keys(x.relations).length,0);
 need(r.final_storage_expired===true&&Object.values(r.final_tensor_weak_liveness).every(x=>x===false)&&Object.values(r.final_holder_weak_liveness).every(x=>x===false),'all actual terminal releases complete');
 return {case_id:r.case_id,release_order:r.release_order,save_phase:r.recipe.save_phase,status:r.status,checkpoints:r.timeline.length,original_identity:r.original_identity,public_accesses:r.public_accesses.map(x=>({name:x.name,version:x.version,identity:x.identity})),backwards:r.backward_calls.map(x=>({source:x.source,label:x.label,leaf_version_before:x.before.leaf.version,leaf_version_after:x.after.leaf.version,gradient_before:x.before.gradient_binding,gradient_after:x.after.gradient_binding})),final_tensor_weak_liveness:r.final_tensor_weak_liveness,final_holder_weak_liveness:r.final_holder_weak_liveness,final_storage_expired:r.final_storage_expired};
});
need(actualCheckpoints===670&&actualSnapshots===2670,'entire actual raw20 census');
return {schema:'heptatorch.saved-adleaf235.complete-original-result-receiver.v1',status:'PASS_ORIGINAL_SUCCESS_LOG_AND_COMPACT_READER_BINDING',run_id:run.id,job_id:jobs[0].id,head:run.head_sha,attempt:run.run_attempt,original_api:pin(input.api),original_log:pin(input.log),original_JSON_rows:rows.length,BOM_prefixed_JSON_lines_preserved:boms,source,counts,actual_directed_alias_pairs:actualAliases,observed_cases:observedCases,original_observations:pin(raw),actual_compact_transport:pin(input.transport),actual_original_reader_replay:pin(input.replay),manifest:pin(input.manifest),original_archive_receipts:archives,original_artifacts:artifacts,boundaries:['Original20 official reference collection and complete original record validation only. No HIA/native execution or cross-implementation numerical equality is asserted.','All95 compact regular bodies and125 logical original metadata entries were checked. Five archived node links were not created or followed.','Original private12567-member before/after reports and four900s custody processes were fully rebound; wheel and installed member bodies remain only in primary, not locally recovered.','Original raw Python/TensorImpl/Storage identities, actual gradient bindings, Versions, exceptions and terminal weak liveness were retained without normalization.']};
}