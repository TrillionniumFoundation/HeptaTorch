function verifySaved36Terminal(U,apiText,logText,compactText){
 const ok=(b,m)=>{if(!b)throw Error(m);};
 const pin=U.pin, canon=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
 const eq=(a,b,m)=>ok(canon(a)===canon(b),m);
 const need=(s,p,m)=>eq(pin(s),p,m);
 need(apiText,{bytes:1568243,sha256:"076e437ed5b88fdcdd54d5b34e8f23317403276ee3e6dcaf77191a791faf7d5c",git_blob_sha1:"cc6fd3440e345b6cc59848158e81482522790b6e"},"complete original API");
 need(logText,{bytes:1357059,sha256:"fcb4a983f1c911dd47c63c4dd15723f196f21af0e975dc44371ff077802035ef",git_blob_sha1:"9bab920fa779f9ce3117cbe64058ce06d7dedc92"},"whole original log");
 need(compactText,{bytes:124357,sha256:"541456fa1932018a780f9dfe3e287fb70a075285032c0701ff3b95cb3e028859",git_blob_sha1:"cea49d2c1ff60906c052a646617b4fdecdb71809"},"whole compact review");
 const api=JSON.parse(apiText),compact=JSON.parse(compactText);
 const unwrap=a=>{for(let i=0;i<5;i++){if(a.id||a.jobs||a.artifacts)return a;ok(a.isError!==true,"original API error");if(a.structuredContent)a=a.structuredContent;else if(typeof a.content==="string")a=JSON.parse(a.content);else throw Error("SDK schema");}throw Error("SDK nesting");};
 const run=unwrap(api.terminal_run),jobs=unwrap(api.jobs).jobs,artifacts=unwrap(api.artifacts).artifacts;
 ok(run.id===49490207168&&run.run_attempt===1&&run.head_sha==="674fd69a248df58d82b22681ee6fe54f86a06f8d"&&run.event==="push"&&run.path===".github/workflows/typed-saved219-reference.yml","original run identity");
 ok(run.status==="completed"&&run.conclusion==="success","original terminal");
 ok(jobs.length===1&&jobs[0].id===152354754040&&jobs[0].run_id===run.id&&jobs[0].name==="reference-only-typed-saved36"&&jobs[0].status==="completed"&&jobs[0].conclusion==="success","original job");
 const skipped=[11,14];for(const s of jobs[0].steps)ok(s.status==="completed"&&s.conclusion===(skipped.includes(s.number)?"skipped":"success"),"original step "+s.number);
 ok(jobs[0].steps.length===17,"complete job steps");
 eq(api.complete_log,pin(logText),"API log locator");
 ok(api.original_log_sdk.structuredContent.content===logText,"log equals original SDK");
 eq(artifacts.map(a=>({id:a.id,bytes:a.size_in_bytes,digest:a.digest,expired:a.expired})).sort((a,b)=>a.id-b.id),[
 {id:16857382967,bytes:909569161,digest:"sha256:5562f5ac3bbaf5eda6f20b9baa79aa0cb97dc195a443b93cecbf3fe5a94e277e",expired:false},
 {id:16857392936,bytes:3056862,digest:"sha256:ca468ad8ddb64b40c9cdb26d0f425a73ce3e8b7e7cf8cab7d83ea66947c0eadb",expired:false}],"original two finalized artifacts");
 const wrappers=[];
 for(const line of logText.split("\n")){
  const t=line.replace(/^\uFEFF?/,"").replace(/^\d{4}-\d\d-\d\dT[^ ]+Z /,"");
  if(!t.startsWith("{"))continue;
  let a;try{a=JSON.parse(t);}catch(e){continue;}
  if(a.schema==="heptatorch.saved219.original-line.v1")wrappers.push(a);
 }
 ok(wrappers.length===36,"all 36 original lines");
 const shapes=["scalar","rank1-overlap","rank4-holes","rank5-holes","rank64-singletons","empty-offset"];
 const ids=[0,1,2,4,5,6].flatMap(d=>shapes.map(s=>"dtype"+d+"-"+s));
 const columns=["base_is_none","channels_last","contiguous","dtype","element_width","grad_fn","is_leaf","is_view","logical_hex","numel","physical_hex","requires_grad","shape","storage_bytes","storage_offset","strides","version"].sort();
 const readable=["shape","strides","storage_offset","storage_bytes","logical_hex","version","numel","requires_grad","is_leaf","grad_fn","is_view","base_is_none"];
 let raw="",checkpoints=0,snapshots=0,relations=0,events=0;const rows=[];
 wrappers.forEach((w,i)=>{
  const p=pin(w.original_line_utf8);ok(p.bytes===w.bytes&&p.sha256===w.sha256&&w.original_line_utf8.endsWith("\n")&&!w.original_line_utf8.slice(0,-1).includes("\n"),"whole raw line "+i);
  const r=JSON.parse(w.original_line_utf8);ok(r.case_id===ids[i]&&w.case_id===ids[i]&&r.recipe.case_id===ids[i],"plan order "+i);
  ok(r.status==="ok"&&r.stage==="complete"&&r.actual_SavedVariable===true&&r.public_unpack_explicit_detach===true&&r.no_model_expectation_used===true&&r.backward_executed===false&&r.candidate_executed===false&&r.does_not_claim_autograd_metadata_restoration===true,"observed finite scope "+i);
  ok(r.timeline.length===13&&r.saved_events.length===8,"all original checkpoints/events");
  r.timeline.forEach(t=>{checkpoints++;for(const s of Object.values(t.snapshots)){eq(Object.keys(s).sort(),columns,"17 fields");snapshots++;}
   for(const [pair,v]of Object.entries(t.relations)){eq(Object.keys(v).sort(),["left_version","right_version","same_storage","same_tensor"],"four directed relation fields");const ab=pair.split("--");ok(ab.length===2&&t.snapshots[ab[0]]&&t.snapshots[ab[1]],"directed role pair");ok(v.left_version===t.snapshots[ab[0]].version&&v.right_version===t.snapshots[ab[1]].version,"both original Versions");relations++;}});
  events+=r.saved_events.length;
  const projected={case_id:r.case_id,dtype:r.dtype,status:r.status,actual_error:r.error??null,final_storage_expired:r.final_storage_expired,final_tensor_weak_liveness:r.final_tensor_weak_liveness,actual_saved_events:r.saved_events,actual_checkpoints:r.timeline.map(t=>({label:t.label,actual_roles:Object.fromEntries(Object.entries(t.snapshots).map(([n,s])=>[n,Object.fromEntries(readable.map(k=>[k,s[k]]))]))}))};
  eq(w.readable_actual,projected,"readable projection of complete original row");
  raw+=w.original_line_utf8;rows.push({case_id:r.case_id,original_line:p,checkpoints:r.timeline.length,snapshots:r.timeline.reduce((n,t)=>n+Object.keys(t.snapshots).length,0),saved_events:r.saved_events.length,final_storage_expired:r.final_storage_expired,final_tensor_weak_liveness:r.final_tensor_weak_liveness});
 });
 const counts={cases:36,checkpoints,snapshots,fields:snapshots*17,relations,saved_events:events,errors:0};
 eq(counts,{cases:36,checkpoints:468,snapshots:756,fields:12852,relations:396,saved_events:288,errors:0},"full observed counts");
 const manifest=JSON.parse(compact.files["original-manifest.json"]),proof=JSON.parse(compact.files["reader-result.json"]);
 const path="runner-temp/typed-saved219-reference-ci/saved-reference/reference/observations.jsonl";
 const member=manifest.members.filter(x=>x.path===path);ok(member.length===1&&member[0].kind==="file","original compact member");
 const rp=pin(raw);ok(member[0].size===rp.bytes&&member[0].sha256===rp.sha256,"log raw lines equal whole compact original");
 const original=proof.inputs_current_physical_metadata["/home/runner/work/_temp/typed-saved219-reference-ci/saved-reference/reference/observations.jsonl"];
 ok(original.bytes===rp.bytes&&original.sha256===rp.sha256,"unchanged full reader source");
 ok(compact.actual_transport.exit_code===0&&compact.actual_unchanged_reader.exit_code===0,"actual compact full transport and original reader");
 eq(proof.proof.counts,{cases:36,checkpoints:468,errors:0,fields:12852,lifetimes:36,saved_events:288,snapshots:756,success:36},"unchanged reader counts");
 ok(proof.full_installed12567_member_bodies_not_present_in_compact===true,"honest installation body boundary");
 return {report:{schema:"heptatorch.saved219.original213.complete-api-log-closure.v1",status:"PASS_ORIGINAL_TERMINAL_FULL_LOG_AND_RAW36_COMPACT_BINDING",run:{id:run.id,job_id:jobs[0].id,attempt:run.run_attempt,head:run.head_sha,path:run.path,status:run.status,conclusion:run.conclusion},inputs:{original_apis:pin(apiText),complete_original_log:pin(logText),complete_compact_review:pin(compactText)},raw_observations:rp,counts,original_lines:rows,compact_original_manifest:pin(compact.files["original-manifest.json"]),compact_original_reader_result:pin(compact.files["reader-result.json"]),compact_reader_pretty_json_is_separate_from_raw_jsonl:true,compact_transport_and_original_reader_executed_by:"runtime_validation (original SDK retained in referenced complete review)",all_original_metadata_text_preserved_without_numeric_roundtrip:true,full_installed12567_bodies_not_present_in_compact:true,primary909569161_artifact_body_not_fetched:true,new_Torch_execution:false,new_native_execution:false,autograd_metadata_restoration_qualification:false,raw_savedoriginal220_qualification:false},raw_observations:raw};
}