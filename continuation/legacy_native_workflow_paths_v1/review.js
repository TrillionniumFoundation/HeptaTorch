"use strict";
async function reviewLegacyNativeWorkflowPaths(IO,H,I) {
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const checks=[],groups={},contents=new Map(),facts=new Map(),identities=new Map();
 function need(ok,group,label){if(!ok)throw new Error(group+": "+label);checks.push(group+": "+label);groups[group]=(groups[group]||0)+1;}
 function identity(raw){if(!identities.has(raw))identities.set(raw,H.identity(raw));return identities.get(raw);}
 function pinOK(p){return p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>x===".."||x==="")&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256);}
 function record(p,raw,method="complete-immutable-Git-body"){
  const key=p.path+"@"+p.blob_sha;
  if(facts.has(key))return;
  need(pinOK(p),"whole","valid fixed descriptor "+key);
  const id=identity(raw);
  need(same(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole","complete three identities "+key);
  facts.set(key,{path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,method});
 }
 async function readAll(pins) {
  const wanted=[...new Map(pins.filter(p=>!contents.has(p.blob_sha)).map(p=>[p.blob_sha,p])).values()];
  for(let start=0;start<wanted.length;start+=8){
   const batch=wanted.slice(start,start+8);
   const results=await Promise.allSettled(batch.map(p=>IO.read(p)));
   for(let i=0;i<results.length;i++){
    const r=results[i];if(r.status!=="fulfilled")throw new Error("Complete read failed: "+batch[i].path+" "+String(r.reason));
    need(typeof r.value==="string","whole","complete UTF-8 returned "+batch[i].path);
    contents.set(batch[i].blob_sha,r.value);
   }
  }
  for(const p of pins)record(p,contents.get(p.blob_sha));
  return pins.map(p=>contents.get(p.blob_sha));
 }
 async function read(p){return (await readAll([p]))[0];}
 const value=p=>JSON.parse(contents.get(p.blob_sha));
 need(I.schema==="heptatorch.legacy-workflow.complete-review-input.v1","input","exact complete review schema");
 need(I.repository==="TrillionniumFoundation/HeptaTorch"&&I.fixed_source_snapshot==="a3385119279b80086103dd75e9c414f4a3f343c1","input","fixed repository and snapshot");
 need(I.actual_execution===false&&I.no_ci_logs_or_artifacts===true&&I.no_ref_mutation===true,"input","read-only static review boundary");
 const docs=[I.partial_handoff,I.declared_roster,I.original_read_corpus,I.lineage_parts,I.dependency_model,I.physical_domains,I.classified_paths,I.derivation,...I.closure_models];
 await readAll(docs);
 const R=value(I.declared_roster),C=value(I.original_read_corpus),L=value(I.lineage_parts),D=value(I.derivation),domains=value(I.physical_domains),classified=value(I.classified_paths);
 const F=Function(contents.get(I.dependency_model.blob_sha)+"\nreturn {classifyLegacyLiteral,legacyDependencyModels,legacyCovered,legacyPinDeclarations,legacyQuoteScan,legacyWorkflowScan,legacyPushPaths};")();
 need(L.parts.length===4&&L.source.path==="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/lineage.py","lineage","exact original four-part complete source");
 const parts=await readAll(L.parts);
 const lineage=parts.join("");
 need(same(identity(lineage),L.complete_identity)&&same(identity(lineage),{blob_sha:L.source.blob_sha,bytes:L.source.bytes,sha256:L.source.sha256}),"lineage","whole ordered no-separator lineage identity");
 need(L.source.bytes===1242869&&L.parts.reduce((a,p)=>a+p.bytes,0)===L.source.bytes,"lineage","all original lineage bytes");
 contents.set(L.source.blob_sha,lineage);record(L.source,lineage,"reconstructed-from-all-four-complete-parts");
 const sourceKeys=I.whole_source_inputs.map(p=>p.path+"@"+p.blob_sha);
 need(new Set(sourceKeys).size===sourceKeys.length&&sourceKeys.length===I.expected.review_whole_source_pin_versions,"corpus","exact whole source path-version set");
 need(new Set(I.whole_source_inputs.map(p=>p.blob_sha)).size===I.expected.review_unique_source_contents,"corpus","distinct whole source identities");
 await readAll(I.whole_source_inputs);
 const bodyByKey=new Map(I.whole_source_inputs.map(p=>[p.path+"@"+p.blob_sha,contents.get(p.blob_sha)]));
 for(const p of C.whole_reads)need(bodyByKey.has(p.path+"@"+p.blob_sha),"corpus","retain original complete source "+p.path+"@"+p.blob_sha);
 need(C.whole_reads.length===I.expected.original_whole_pin_versions,"corpus","retain original 409 complete file-version reads");
 need(R.pins.length===I.expected.declared_pin_versions&&new Set(R.pins.map(r=>r.pin.path)).size===I.expected.declared_paths,"roster","original 901 versions and 811 paths unchanged");
 need(C.source_ancestor_chain.length===7,"roster","all seven SOURCE ancestor contracts");
 for(const row of C.source_ancestor_chain){
  need(bodyByKey.has(row.contract.path+"@"+row.contract.blob_sha),"roster","complete ancestor contract "+row.contract.path);
  const contract=value(row.contract),units=contract.complete_units;
  need((Array.isArray(units)?units.length:Object.keys(units).length)===64,"roster","all 64 declared source units "+row.contract.path);
 }
 for(const p of I.supplemental_whole_reads)need(bodyByKey.has(p.path+"@"+p.blob_sha),"corpus","complete supplemental actual carrier "+p.path);
 const Wraw=await readAll(I.original_workflows),WF=I.original_workflows.map((pin,i)=>({pin,raw:Wraw[i]}));
 const afterRaw=await readAll(I.candidate_workflows);
 need(same(C.original_workflows,I.original_workflows),"workflow","same original three workflow identities");
 const pending=C.literal_cross_module_paths_pending_classification;
 need(pending.length===I.expected.cross_module_rows,"literal","all original 336 pending cross-module paths");
 const evidence=pending.map((r,ordinal)=>{
  const contexts=[];
  for(const p of C.whole_reads.filter(p=>p.path===r.source)){
   const lines=bodyByKey.get(p.path+"@"+p.blob_sha).split("\n");
   if(lines[r.line-1]&&lines[r.line-1].includes(r.path))
    contexts.push({source_pin:p,exact_source_line:lines[r.line-1],preceding_line:lines[r.line-2],following_line:lines[r.line]});
  }
  need(contexts.length>0,"literal","whole original source line "+ordinal);
  return {...r,ordinal,contexts};
 });
 need(evidence.reduce((a,r)=>a+r.contexts.length,0)===I.expected.complete_line_contexts,"literal","all historical matching source-line contexts retained");
 const literals=evidence.map(r=>F.classifyLegacyLiteral(r,R.plan_manifests));
 need(same(literals,classified.rows),"literal","complete physical-domain classification replay");
 const B=value(I.final_native_contracts.broadcast),V=value(I.final_native_contracts.view44);
 const bdecl=F.legacyPinDeclarations(B,I.final_native_contracts.broadcast.path),vdecl=F.legacyPinDeclarations(V,I.final_native_contracts.view44.path);
 need(bdecl.length===I.expected.current_broadcast_native_descriptors&&vdecl.length===I.expected.current_view44_native_descriptors,"roster","whole final native contracts traversed");
 for(const [label,c,p] of [["broadcast",B,I.final_native_contracts.broadcast],["view44",V,I.final_native_contracts.view44]]){
  need(Object.keys(c.local_inputs).length===14,"roster","all fourteen final "+label+" local inputs");
  const base=p.path.slice(0,p.path.lastIndexOf("/")+1);
  for(const [name,pin] of Object.entries(c.local_inputs))need(bodyByKey.has(base+name+"@"+pin.blob_sha),"roster","whole final local "+label+"/"+name);
 }
 const models=F.legacyDependencyModels(R,C,WF,I.supplemental_whole_reads,literals,bdecl,vdecl);
 for(let i=0;i<3;i++){
  need(same(models[i],value(I.closure_models[i])),"model","complete dependency closure replay "+i);
  need(models[i].dependencies.length===I.expected.dependency_path_populations[i]&&models[i].patterns.length===I.expected.new_path_pattern_populations[i],"model","fixed path/pattern census "+i);
  for(const row of models[i].dependencies)need(F.legacyCovered(row.path,models[i].patterns),"coverage",i+" "+row.path);
  need(new Set(models[i].patterns).size===models[i].patterns.length&&same([...models[i].patterns].sort(),models[i].patterns),"coverage","sorted unique positive patterns "+i);
  need(!models[i].patterns.some(p=>["tools/**","tests/**","compatibility/**","validation/**","continuation/**","reports/**"].includes(p)),"coverage","no repository-wide component wildcard "+i);
  for(const p of I.separate_component_paths_not_triggering)need(!F.legacyCovered(p,models[i].patterns),"separate-components",i+" "+p);
  need(F.legacyCovered(WF[i].pin.path,models[i].patterns),"coverage","workflow's own source remains a trigger "+i);
 }
 need(!models[0].patterns.includes("heptatorch/**")&&!models[1].patterns.includes("heptatorch/**")&&models[2].patterns.includes("heptatorch/**"),"domains","current package archive limited to combined workflow");
 const quoteScan=F.legacyQuoteScan(I.whole_source_inputs,bodyByKey,models),workflowScan=F.legacyWorkflowScan(WF,models);
 need(same(quoteScan,classified.uncovered_complete_python_quote_scan),"literal","complete quoted Python path scan replay");
 need(same(workflowScan,classified.uncovered_complete_workflow_path_scan),"literal","complete inline workflow path scan replay");
 need(same(quoteScan.map(r=>r.length),I.expected.quoted_uncovered_populations)&&same(workflowScan.map(r=>r.length),I.expected.workflow_uncovered_populations),"literal","all remaining literal populations explicitly classified");
 for(let i=0;i<3;i++)for(const row of quoteScan[i])for(const p of row.physical_current_paths)
  need(F.legacyCovered(p.replace(/\/$/,""),models[i].patterns),"coverage","rebased quoted file "+i+" "+p);
 need(R.bootstrap_packages.length===I.expected.bootstrap_manifests,"bootstrap","all five original complete package manifests");
 let members=0;
 for(const pkg of R.bootstrap_packages){
  const raw=contents.get(pkg.manifest.blob_sha);
  need(typeof raw==="string","bootstrap","whole original package manifest "+pkg.manifest.path);
  let actual;
  if(pkg.manifest.path.endsWith(".json"))actual=Object.entries(JSON.parse(raw).packaged_tools_sha256).map(([path,sha256])=>({path,sha256}));
  else actual=raw.trim().split(/\r?\n/).filter(Boolean).map(line=>{
   const match=/^([0-9a-f]{64})\s+[* ]?(.+)$/.exec(line);
   need(!!match,"bootstrap","exact original SHA manifest entry");
   return {path:match[2],sha256:match[1]};
  });
  const sorted=rows=>[...rows].sort((a,b)=>a.path.localeCompare(b.path));
  need(same(sorted(actual),sorted(pkg.entries)),"bootstrap","entire original member list "+pkg.manifest.path);
  members+=actual.length;
  for(const row of actual)for(let i=0;i<3;i++)need(F.legacyCovered(row.path,models[i].patterns),"bootstrap","member coverage "+i+" "+row.path);
 }
 need(members===I.expected.bootstrap_members,"bootstrap","all original ninety bound members");
 need(R.plan_manifests.length===I.expected.plan_manifests,"plans","seven exact physical plan manifests");
 let totalParts=0;
 const planFacts=[];
 for(const plan of R.plan_manifests){
  const actual=value(plan.pin);
  need(same(actual,plan.value),"plans","whole original manifest value "+plan.pin.path);
  const parts=actual.complete_ordered_parts||actual.ordered_parts;
  let offset=0;
  const physical=[];
  for(let i=0;i<parts.length;i++){
   const part=parts[i],start=part.start===undefined?part.offset:part.start;
   need(part.ordinal===i&&start===offset,"plans","ordered contiguous original part "+plan.pin.path+" "+i);
   offset+=part.bytes;
   need(part.end_exclusive===undefined||part.end_exclusive===offset,"plans","complete original part end "+plan.pin.path+" "+i);
   const path=part.path.startsWith("tools/")?part.path:plan.pin.path.slice(0,plan.pin.path.lastIndexOf("/")+1)+part.path;
   physical.push(path);
   for(const wi of plan.pin.path.includes("scalar_view44")?[1,2]:[0,1,2])need(F.legacyCovered(path,models[wi].patterns),"plans","physical part coverage "+wi+" "+path);
  }
  const whole=actual.whole||actual.logical_output;
  need(whole&&whole.bytes===offset,"plans","declared logical total equals all physical part bytes "+plan.pin.path);
  totalParts+=parts.length;planFacts.push({manifest:plan.pin,parts:parts.length,complete_declared_bytes:offset,physical_paths:physical,bodies_fetched_in_this_review:false});
 }
 need(totalParts===I.expected.physical_plan_parts,"plans","all forty-eight original physical plan parts");
 const downstream=value(I.frozen_public_source_manifest),publicFiles=downstream.source_files;
 need(Array.isArray(publicFiles)&&publicFiles.length===I.expected.current_public_source_files,"public","all 447 original current frontend files");
 need(publicFiles.filter(p=>p.path.endsWith(".py")).length===I.expected.current_public_Python_files,"public","all 261 original current frontend Python files");
 for(const p of publicFiles)need(F.legacyCovered(p.path,models[2].patterns),"public","complete frontend source coverage "+p.path);
 for(const e of domains.whole_source_evidence){
  const raw=contents.get(e.pin.blob_sha);
  need(typeof raw==="string","domains","whole evidence file "+e.role);
  for(const text of e.required_complete_source_substrings)need(raw.includes(text),"domains","original source anchor "+e.role+" "+text);
 }
 need(domains.actual_CPython_executed===false&&domains.actual_HIA_executed===false&&domains.actual_native_executed===false&&domains.Actions_logs_or_artifacts_read===false,"domains","accurate static-only qualification");
 const layout=contents.get(domains.whole_source_evidence.find(x=>x.role==="layout-helper-call-boundary").pin.blob_sha);
 need(!layout.includes("custody.source_identities(")&&!layout.includes("custody.main("),"domains","standalone expand main not invoked by bound layout helper");
 const bootstrap=contents.get(domains.whole_source_evidence.find(x=>x.role==="shared-bootstrap").pin.blob_sha);
 need(!bootstrap.includes("qualify_application.py"),"domains","optional application qualifier is not a bootstrap call");
 for(let i=0;i<2;i++)need(WF[i].raw.includes("ref: f33d8da316de8fdf27b504371f1a5310997ff548")&&WF[i].raw.includes("ref: \u0024{{ github.sha }}"),"domains","standalone current and fixed upstream checkouts "+i);
 need(WF[2].raw.includes("ref: 670904d2fa16aa29a18d986ae4f2b7d1a0842bf4")&&WF[2].raw.includes("path: .native-active")&&WF[2].raw.includes("path: .frontend")&&WF[2].raw.includes("ref: f33d8da316de8fdf27b504371f1a5310997ff548"),"domains","all four actual combined checkout domains");
 need(D.changes.length===3&&same(D.changes.map(c=>c.before),I.original_workflows)&&same(D.changes.map(c=>c.after),I.candidate_workflows),"workflow","exact three before and after pins");
 const workflowFacts=[];
 for(let i=0;i<3;i++){
  const old=WF[i].raw,after=afterRaw[i],change=D.changes[i],b=F.legacyPushPaths(old),a=F.legacyPushPaths(after);
  const expected="    paths:\n"+models[i].patterns.map(p=>"      - "+p+"\n").join("");
  need(b.text===change.before_literal&&a.text===change.after_literal&&a.text===expected,"workflow","complete path blocks "+i);
  need(change.expected_replacement_count===1&&old.split(b.text).length===2&&after.split(a.text).length===2,"workflow","unique exact replacement "+i);
  need(old.replace(b.text,a.text)===after&&after.replace(a.text,b.text)===old,"workflow","entire forward and inverse workflow bytes "+i);
  need(old.slice(0,b.start)===after.slice(0,a.start)&&old.slice(b.stop)===after.slice(a.stop),"workflow","all bytes outside push.paths unchanged "+i);
  need(same(identity(old.slice(0,b.start)),change.unchanged_prefix)&&same(identity(old.slice(b.stop)),change.unchanged_suffix),"workflow","complete unchanged prefix/suffix identities "+i);
  const jobs=old.slice(old.indexOf("jobs:")),afterJobs=after.slice(after.indexOf("jobs:"));
  need(jobs===afterJobs&&same(identity(jobs),change.unchanged_complete_jobs),"workflow","complete jobs steps gates and deadlines identical "+i);
  need(old.includes("cancel-in-progress: false")&&after.includes("cancel-in-progress: false"),"workflow","existing runs remain uncancelled "+i);
  need(!a.patterns.some(p=>p.startsWith("!")||p.includes("[")),"workflow","simple positive path grammar "+i);
  workflowFacts.push({before:change.before,after:change.after,old_patterns:b.patterns.length,new_patterns:a.patterns.length,
   complete_jobs:identity(jobs),dependencies:models[i].dependencies.length,whole_forward_inverse:true,
   jobs_steps_budgets_and_all_gates_unchanged:true,retained_narrow_historical_triggers:change.retained_narrow_historical_triggers});
 }
 const wholeFacts=[...facts.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 const physical=new Map(wholeFacts.filter(p=>p.method==="complete-immutable-Git-body").map(p=>[p.blob_sha,p]));
 const counts={};
 for(const r of literals)counts[r.category]=(counts[r.category]||0)+1;
 return {
  schema:"heptatorch.legacy-workflow.complete-trigger-review.v1",
  status:"PASS_COMPLETE_STATIC_TRIGGER_DERIVATION",
  fixed_source_snapshot:I.fixed_source_snapshot,
  checks:checks.length,predicate_groups:groups,predicate_record_identity:identity(JSON.stringify(checks)+"\n"),
  whole_read_pin_versions:wholeFacts.length,distinct_complete_Git_bodies:physical.size,
  distinct_complete_Git_body_bytes:[...physical.values()].reduce((s,p)=>s+p.bytes,0),
  whole_read_facts:wholeFacts,
  reconstructed_lineage:{source:L.source,all_four_parts:L.parts,complete_identity:identity(lineage)},
  original_declarations:{versions:R.pins.length,paths:new Set(R.pins.map(r=>r.pin.path)).size,original_whole_file_versions:C.whole_reads.length,final_native_contracts:I.final_native_contracts},
  classified_cross_module_paths:{rows:literals.length,complete_line_contexts:evidence.reduce((s,r)=>s+r.contexts.length,0),categories:counts},
  remaining_quote_scans:quoteScan.map(rows=>({rows:rows.length,paths:new Set(rows.map(r=>r.path)).size})),
  remaining_workflow_scans:workflowScan.map(rows=>({rows:rows.length,paths:new Set(rows.map(r=>r.path)).size})),
  bootstrap_members:members,physical_plan_manifests:planFacts,
  public_frontend_files:publicFiles.length,public_frontend_python:publicFiles.filter(p=>p.path.endsWith(".py")).length,
  workflows:workflowFacts,
  source_data_leaf_coverage_is_not_a_whole_body_read_claim:true,
  current_branch_fresh_lease_performed:false,root_publication_required:true,
  independent_peer_review_claimed:false,
  actual_CPython_executed:false,actual_HIA_executed:false,actual_native_executed:false,
  Actions_logs_or_artifacts_read:false,refs_changed:false,
  runtime_or_numerical_qualification_transferred:false
 };
}
