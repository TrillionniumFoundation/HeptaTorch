return async function replayRootActualSharedUAWorkflow(IO,H) {
 "use strict";
 const fixed={"reviewer":{"path":"continuation/main64_shared_ua_source_cold_v1/actual-workflow-v1/review_workflow.js","blob_sha":"3c8ce659799f6c7705fd7177357d2b2637a40f32","bytes":18877,"sha256":"63cdb87a25aa71796c1c3fc14288c5a576f600f53b4b3f275325f30b194e5873"},"input":{"path":"continuation/main64_shared_ua_source_cold_v1/actual-workflow-v1/review-input.json","blob_sha":"ebe1f13cdd53be6c6f7bd6ee3c69d89494395bdf","bytes":3311,"sha256":"1e87306e1b84cd27a6015d0cd8b11f72659a80756a51ab1041c414bc56a3abce"},"finding":{"path":"continuation/main64_shared_ua_source_cold_v1/actual-workflow-v1/peer-root-workflow-review.json","blob_sha":"b23409ef0559cebe7c429ccccbd2b27c749c6513","bytes":21416,"sha256":"4da1cecb57e0badf0d93e95a40b42735ccdd2e88ccd19b6eecd7446ee73299d5"},"workflow":{"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"bbf1cd36d1f1cc8f41cd7ce445d297a40691cd4b","bytes":219369,"sha256":"c16a478abd5b779398d9a0020d247cf4fa4cef9eeb80d0dc7083328292b3cecf"},"root_derivation":{"path":"continuation/main64_shared_ua_source_cold_v1/authoring/actual-workflow-derivation.json","blob_sha":"7eeaa06c544e41f8febc2ec3b3aa5bf05a741abb","bytes":524433,"sha256":"2a2ec7f3b964adedc4e10769faaf02a975992b21a1f6978d65ee45608c8a64d0"},"author_derivation":{"path":"continuation/main64_shared_ua_source_cold_v1/actual-workflow-v1/complete-workflow-derivation.json","blob_sha":"d43cf5bca11e73eb927a74e25a5c9857cd12d908","bytes":525267,"sha256":"0dde006503971120f7af85fec49620fd0156e3e19f0e346e1acf76e0d601dfa1"}};
 const finish=function finishRootWorkflowPeer(base,authorRaw,rootRaw,fixed,H) {
 let checks=0;const need=(ok,m)=>{checks++;if(!ok)throw Error(m);};
 const ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(base.status==="COMPLETE_ACTUAL_WORKFLOW_SOURCE_REVIEW_ONLY"&&base.assertion_count===6725,"complete actual workflow review result");
 need(same(base.inputs.successor_workflow,fixed.workflow),"exact same root and reviewed YAML authority");
 need(same(H.identity(authorRaw),ident(fixed.author_derivation)),"entire author derivation identity");
 need(same(H.identity(rootRaw),ident(fixed.root_derivation)),"entire root derivation identity");
 need(same(base.inputs.derivation,fixed.author_derivation),"complete reviewed author derivation binding");
 const author=JSON.parse(authorRaw),core={...author};
 const metadata=["generator","generator_zero_byte_predicate_addendum","authoring_scope"];
 need(metadata.every(k=>Object.hasOwn(core,k)),"exact author-only metadata fields exist");
 for(const key of metadata)delete core[key];
 need(rootRaw===JSON.stringify(core,null,2)+"\n","complete root derivation equals exact reviewed core bytes");
 need(core.after_workflow.path===fixed.workflow.path&&same(ident(core.after_workflow),ident(fixed.workflow)),"root derivation binds exact reviewed actual YAML");
 need(core.edits.length===9&&core.current_paths===901&&core.retained_files===68,"root complete nine edit classes and path counts");
 const facts=[...Object.values(base.inputs),fixed.root_derivation];
 need(facts.length===10&&new Set(facts.map(p=>p.path+"@"+p.blob_sha)).size===10,"complete unique ten input versions");
 return {
  schema:"heptatorch.shared-ua-actual-workflow.root-output-interface-review.v1",
  status:"COMPLETE_ROOT_ACTUAL_WORKFLOW_INTERFACE_REVIEW_SOURCE_ONLY",
  actual_workflow:fixed.workflow,actual_root_derivation:fixed.root_derivation,
  complete_review:base,
  root_output_agreement:{checks,whole_actual_YAML_identity_equal:true,whole_actual_root_derivation_core_bytes_equal:true,author_derivation:fixed.author_derivation,extra_author_metadata_fields:metadata,extra_author_document_bytes:fixed.author_derivation.bytes-fixed.root_derivation.bytes,original_complete_review_repeated:false},
  complete_unique_input_facts:facts,
  whole_read_count:facts.length,whole_read_bytes:facts.reduce((n,p)=>n+p.bytes,0),
  authoring:"One complete nine-input review followed by one whole root-derivation agreement check using the already verified complete result.",
  qualification:base.qualification
 };
};
 async function whole(p) {
  const raw=await IO.read(p),a=H.identity(raw);
  if(a.blob_sha!==p.blob_sha||a.bytes!==p.bytes||a.sha256!==p.sha256)
   throw Error("complete actual workflow peer entry input differs: "+p.path);
  return raw;
 }
 const [reviewRaw,inputRaw,findingRaw]=await Promise.all([whole(fixed.reviewer),whole(fixed.input),whole(fixed.finding)]);
 const base=await Function("return "+reviewRaw)()(IO,H,JSON.parse(inputRaw));
 const [authorRaw,rootRaw]=await Promise.all([whole(fixed.author_derivation),whole(fixed.root_derivation)]);
 const result=finish(base,authorRaw,rootRaw,fixed,H);
 if(JSON.stringify(result,null,2)+"\n"!==findingRaw)
  throw Error("complete root actual workflow peer finding differs");
 return result;
};
