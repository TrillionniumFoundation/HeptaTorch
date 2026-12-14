(function(U,I){
 const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>U.canon(a)===U.canon(b),pin=t=>U.pin(t);
 const payload=JSON.parse(I.payload),config=JSON.parse(I.stdin),intent=JSON.parse(I.intent),oldH=U.lossless(I.parent_H);
 const contract=JSON.parse(payload.inline_files["source-contract.json"].text),build=JSON.parse(payload.auxiliary_files["source-build-contract.json"].text);
 const controller=payload.auxiliary_files["source-controller.py"].text,origin=payload.auxiliary_files["source-controller-origin.py"].text;
 const deriv=JSON.parse(payload.auxiliary_files["source-controller-derivation.json"].text),actualManifest=JSON.parse(I.parent_manifest),memberIndex=JSON.parse(I.parent_member_index);
 const fn=t=>{const a=[...t.matchAll(/^def (\w+)\(/gm)];return Object.fromEntries(a.map((m,i)=>[m[1],t.slice(m.index,a[i+1]?.index??t.length).trimEnd()]));};
 const oldFns=fn(origin),newFns=fn(controller);
 need(eq(Object.keys(oldFns),Object.keys(newFns))&&Object.keys(oldFns).length===10,"all10 original controller functions retained");
 need(eq(Object.keys(oldFns).filter(n=>oldFns[n]!==newFns[n]),["main"]),"only controller main changed");
 let x=origin;need(deriv.before_text===origin&&deriv.after_text===controller&&eq(pin(origin),deriv.before)&&eq(pin(controller),deriv.after),"whole controller endpoints");
 need(deriv.edits.length===2,"all2 whole controller segments");
 for(const e of deriv.edits){need(x.split(e.before).length===2,"one controller forward");x=x.replace(e.before,e.after);}need(x===controller,"whole controller forward");
 for(const e of [...deriv.edits].reverse()){need(x.split(e.after).length===2,"one controller inverse");x=x.replace(e.after,e.before);}need(x===origin,"whole actual174c5 controller inverse");
 x=oldFns.main;for(const e of deriv.main_literal_generation_edits){need(x.split(e.before).length===2,"one exact inner main edit");x=x.replace(e.before,e.after);}need(x===newFns.main,"complete recorded inner main changes");
 for(const e of [...deriv.main_literal_generation_edits].reverse()){need(x.split(e.after).length===2,"one inner reverse");x=x.replace(e.after,e.before);}need(x===oldFns.main,"whole original main inverse");
 const copies=config.copy_files,inline=payload.inline_files,all={...copies,...inline};
 need(Object.keys(copies).length===231&&Object.keys(inline).length===30&&Object.keys(all).length===261,"complete231+30 source census");
 need(Object.keys(contract.local_inputs).length===260&&eq(Object.keys(contract.local_inputs).sort(),Object.keys(contract.local_modes).sort())&&eq(Object.keys(all).sort(),[...Object.keys(contract.local_inputs),"source-contract.json"].sort()),"complete261 contract membership");
 for(const [n,r]of Object.entries(all)){
  need(n&&!n.startsWith("/")&&!n.split("/").includes("..")&&!n.includes("\\")&&n.split("/").every(Boolean),"strict source path "+n);
  need(r.mode===384||r.mode===420,"exact public mode domain");
  if("text"in r)need(eq(pin(r.text),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1}),"whole inline identity "+n);
  if(n!=="source-contract.json")need(contract.local_inputs[n]===r.sha256&&contract.local_modes[n]===r.mode,"exact current contract "+n);
 }
 for(const [n,r]of Object.entries(payload.auxiliary_files))need(eq(pin(r.text),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1})&&r.mode===420,"all9 auxiliary bodies "+n);
 need(Object.keys(payload.auxiliary_files).length===9,"complete original auxiliary denominator");
 need(pin(I.payload).bytes<=4194304&&pin(I.stdin).bytes<=1048576&&pin(controller).bytes<131072,"all original materialization and argv bounds");
 need(eq(pin(I.payload),{bytes:config.materialization.bytes,sha256:config.materialization.sha256,git_blob_sha1:config.materialization.git_blob_sha1})&&config.materialization.mode===384,"whole payload identity");
 need(config.source_contract_sha256===pin(inline["source-contract.json"].text).sha256&&config.source_build_contract_sha256===pin(payload.auxiliary_files["source-build-contract.json"].text).sha256,"whole source/build contracts");
 const root=U.lossless(I.parent_root),pconfig=JSON.parse(inline["composition.json"].text);
 need(eq(pin(I.parent_H),pconfig.parent_authority)&&eq(pin(I.parent_root),pconfig.parent_root_closure),"actual174c5 whole H/root");
 need(oldH.request.args[4]===origin&&oldH.request.args[5]===pin(oldH.request.stdin).sha256,"whole original actual request controller/stdin");
 need(oldH.job_id===pconfig.parent_job&&root.job_id===pconfig.parent_job&&root.status==="PASS_COMPLETE_SOURCE_METADATA_AND_ORIGINAL_H","actual parent identity");
 need(actualManifest.length===216&&new Set(actualManifest.map(x=>x.path)).size===216,"entire216 actual source manifest");
 const initial=Object.fromEntries(memberIndex.filter(x=>x.kind==="complete_planned_source").map(x=>[x.path.slice("source/".length),x]));
 need(Object.keys(initial).length===216,"complete original source index");
 for(const r of actualManifest){const c=copies["history/parent1555/"+r.path],f=initial[r.path];need(c&&f&&c.path===r.source_path,"actual source copy path");for(const k of ["bytes","sha256","git_blob_sha1","mode"])need(c[k]===r[k]&&f[k]===r[k],"entire216 original/current field "+k);}
 const physical=JSON.parse(I.parent_actual_master).physical_members;
 need(physical.length===16,"complete16 parent physical descriptors");
 for(const r of physical){
  if(r.name==="parent1542.hepta")continue;
  const key=r.name==="aggregate.hepta"?"origin/parent1555.hepta":"history/actual174c5/"+r.name,c=copies[key];
  need(c&&c.path===r.path&&c.bytes===r.bytes&&c.sha256===r.sha256&&c.mode===r.mode,"every actual copied metadata identity "+r.name);
  if(r.git_blob_sha1)need(c.git_blob_sha1===r.git_blob_sha1,"whole actual body Git");
 }
 need(Object.values(copies).filter(r=>r.mode===384).length===2,"retain the two original0600 bodies");
 const compact=deriv.compact_copies.compact_rows,expanded={};for(const [n,r]of Object.entries(compact)){expanded[n]={...r};if(!("path"in r)){if(n.startsWith("history/parent1555/"))expanded[n].path=pconfig.parent_namespace+"/"+n.slice("history/parent1555/".length);else if(n.startsWith("history/actual174c5/"))expanded[n].path=pconfig.parent_output+"/"+n.slice("history/actual174c5/".length);else throw Error("unknown compact path");}}
 need(eq(expanded,copies)&&eq(deriv.compact_copies.complete_original_rows,copies),"entire prefix-factored original copies");
 for(const name of ["project-derivation.json","source-controls-derivation.json","typed-ssa-derivation.json"]){
  const d=JSON.parse(inline[name].text);need(eq(pin(d.before_text),d.parent)&&eq(pin(d.after_text),d.candidate),"full module endpoints "+name);
  let t=d.before_text;for(const e of d.edits){need(t.split(e.before).length===2,"unique module forward");t=t.replace(e.before,e.after);}need(t===d.after_text,"whole module forward");
  for(const e of [...d.edits].reverse()){need(t.split(e.after).length===2,"unique module inverse");t=t.replace(e.after,e.before);}need(t===d.before_text,"whole module inverse");
 }
 need(contract.functions===1565&&contract.source_bytes===5119719&&contract.source_sha256===pconfig.candidate.sha256,"new whole source");
 need(contract.parent_functions===1555&&contract.unchanged_parent_functions===1547&&contract.changed_parent_functions.length===8&&contract.added_functions.length===10,"all18 current functions");
 need(contract.source_variants===18&&contract.source_identity_refusals===36&&contract.source_identity_positive_checks===2&&contract.typed_SSA_bodies===18&&contract.fixed_parser_regression_refusals===1&&contract.fixed_parameter_limit===16,"unchanged bounds and full new source denominators");
 need(build.source_contract_sha256===pin(inline["source-contract.json"].text).sha256&&build.expected_manifest.units.length===30&&build.own_fresh_object_count===30&&build.own_tool_processes===31,"new source/build link");
 need(eq(build.expected_manifest,I.partition_prediction.manifest)&&eq(build.limits,I.partition_prediction.limits),"exact unchanged-parser V8 prediction");
 need(build.actual_SOURCE===null&&build.actual_cold===null&&build.actual_ELF===null&&contract.actual_SOURCE===null&&contract.actual_reference===null&&contract.actual_native===null,"all future actual slots remain null");
 need(I.request.args[4]===controller&&I.request.args[5]===pin(I.stdin).sha256&&I.request.stdin===I.stdin&&eq(I.request,intent.request)&&intent.request_canonical_sha256===pin(U.canon(I.request)).sha256,"entire exact request/intent");
 let old=JSON.parse(JSON.stringify(I.request));for(const e of intent.request_inverse.changes){let a=old;for(const k of e.path.slice(0,-1))a=a[k];a[e.path.at(-1)]=e.before;}need(eq(old,oldH.request),"whole original174c5 request restored");
 need(eq(intent.request_inverse.changes.map(e=>e.path),[["args",4],["args",5],["stdin"],["idempotency_key"]]),"exact four request changes");
 need(I.request.timeout_seconds===600&&I.request.cpu_quota_percent===100&&I.request.memory_max_bytes===4294967296&&eq(I.request.env,{})&&intent.session_timeout_seconds===120,"all original resource limits");
 const C=I.four_C;need(C.length===4&&new Set(C.map(r=>r.path)).size===4,"four independent C paths");
 const sourceByKind={controller,derivation:payload.auxiliary_files["source-controller-derivation.json"].text,payload:I.payload,intent:I.intent};
 for(const r of C)need(r.expected_version==="absent"&&r.mode===384&&r.nlink===1&&eq(pin(sourceByKind[r.kind]),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1}),"whole exact create-only C "+r.kind);
 need(!intent.self_hash_in_this_intent&&intent.identity_order.at(-1)==="external root approval","explicit acyclic external approval");
 need(I.SSA_port_result.changed_bodies===18&&I.SSA_port_result.Python_checker_executed===false&&I.SSA_port_result.HIA_or_Tensor_executed===false&&eq(I.SSA_port_result.source_checker,pin(inline["frozen1565/verify_ssa18.py"].text)),"narrow V8 check source and execution boundary");
 return {schema:"scope.overlap1565.complete-source-packet-verification.v2",status:"PASS_COMPLETE_STATIC_TEXT_AND_EXACT_REQUEST_ONLY",source_files:261,copied_originals:231,inline_files:30,auxiliary_files:9,parent_sources:216,parent_actual_metadata_copies:14,local_inputs:260,new_changed_functions:8,new_added_functions:10,source_variants:18,identity_refusals:36,positive_checks:2,typed_SSA_bodies:18,fixed_parser_regression_refusals:1,planned_units:30,controller_whole_edits:2,unchanged_controller_helpers:9,project_whole_edits:4,complete_module_inverses:3,original_request_changes:intent.request_inverse.changes.map(e=>e.path),request_canonical_sha256:intent.request_canonical_sha256,C_inputs:4,own_actual_SOURCE:null,own_actual_cold:null,own_actual_ELF:null,Python_AST_executed:false,Python_parser_executed:false,HIA_or_Tensor_executed:false,H_submitted:false,C_materialized:false};
})