async function reviewFourComponentProductionInterface(IO,H,RI){
 "use strict";
 let checks=0;const reads=[],Raws={},V={};
 function need(x,m){checks++;if(!x)throw Error("four-component production interface: "+m);}
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const count=(s,x)=>s.split(x).length-1;
 const norm=s=>s.replace(/\s+/g," ").trim();
 async function read(p){
  const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),pin3(p)),"whole three-identity read "+p.path);
  reads.push(p);return raw;
 }
 const roles=Object.entries(RI.roles);
 for(let at=0;at<roles.length;at+=6){
  const group=roles.slice(at,at+6),results=await Promise.allSettled(group.map(async([name,p])=>[name,await read(p)]));
  for(const r of results){if(r.status!=="fulfilled")throw r.reason;Raws[r.value[0]]=r.value[1];}
 }
 for(const [name,raw] of Object.entries(Raws))if(RI.roles[name].path.endsWith(".json"))V[name]=JSON.parse(raw);
 const P=Raws.program,K=Raws.projection,I=V.input,PI=V.parent_input,D=V.source_derivation,SD=V.hosted_source_binding,PD=V.parent_derivation,S=V.source_artifact_ready,ID=V.interface_derivation;
 function split(raw){
  const ms=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],end=raw.indexOf('\nif __name__ == "__main__":');
  need(ms.length>0,"complete top-level definitions");const defs={};
  ms.forEach((m,i)=>{defs[m[1]]=raw.slice(m.index,i+1<ms.length?ms[i+1].index:end<0?raw.length:end+1);});
  return {header:raw.slice(0,ms[0].index),order:ms.map(m=>m[1]),defs,suffix:end<0?"":raw.slice(end+1)};
 }
 const old=split(Raws.parent_program),now=split(P),projection=split(K);
 const params=(defs,n)=>{const m=defs[n].match(/^def [A-Za-z_][A-Za-z0-9_]*\(([\s\S]*?)\):\n/);need(!!m,"complete function signature "+n);return m[1].split(",").map(x=>x.trim()).filter(Boolean);};
 const constant=(name)=>{const m=P.match(new RegExp("^"+name+" = (.+)$","m"));need(!!m,"actual constant "+name);return JSON.parse(m[1]);};
 const contains=(body,fragment,label)=>need(norm(body).includes(norm(fragment)),label);
 const no=(body,regex,label)=>need(!regex.test(body),label);
 const expanded=["root","P","R","shared_ua_binding","I","input_fact"];
 const previous=["recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","batchnorm_output","closed_round_output"];
 for(const n of ["calculate","run_source","read_source"])need(same(params(now.defs,n),[...expanded,...previous,"shared_ua_output","output"]),"complete22-argument "+n);
 for(const n of ["run_stage","read_stage"])need(same(params(now.defs,n),[...expanded,...previous,"output"]),"complete21-argument "+n);
 need(same(params(now.defs,"bind"),["repository","input_path","input_sha256"]),"three bind arguments");
 need(same(params(projection.defs,"project_components"),["B","R","before","CD","take","identity","manifest_suffix"]),"projection actual seven positions");
 for(const n of ["require","identity","initial_read","module"])need(old.defs[n]===now.defs[n],"whole original utility definition "+n);
 need(old.order.length===16&&now.order.length===21,"complete definition counts");
 let f=Raws.parent_program;
 for(const e of ID.program.complete_literal_edits){need(e.before!==e.after&&e.before&&count(f,e.before)===1,"complete forward source "+e.role);f=f.replace(e.before,e.after);}
 need(f===P,"whole source forward");
 for(const e of [...ID.program.complete_literal_edits].reverse()){need(count(f,e.after)===1,"complete reverse source "+e.role);f=f.replace(e.after,e.before);}
 need(f===Raws.parent_program&&old.suffix===now.suffix,"whole source inverse and main guard");
 need(ID.program.complete_literal_edits.length===13&&ID.program.complete_definition_mapping.length===16,"full header and definition derivation coverage");
 const allTargets=ID.program.complete_definition_mapping.flatMap(r=>r.after_names);
 need(same(allTargets,now.order),"all new definitions accounted for once");
 for(const row of ID.program.complete_definition_mapping){
  need(same(H.identity(old.defs[row.before_name]),row.before),"complete old definition identity");
  const body=row.after_names.map(n=>now.defs[n]).join("");
  need(same(H.identity(body),row.after)&&row.entire_text_unchanged===(body===old.defs[row.before_name]),"complete new definition mapping");
 }
 function patch(base,rows,reverse,order){
  const value=JSON.parse(JSON.stringify(base));
  for(const e of rows){const exists=reverse?e.before_present:e.after_present,next=reverse?e.before:e.after;
   const prior=reverse?e.after:e.before,priorExists=reverse?e.after_present:e.before_present;
   need(Object.hasOwn(value,e.key)===priorExists&&(!priorExists||same(value[e.key],prior)),"whole actual JSON field preimage "+e.key);
   if(exists)value[e.key]=next;else delete value[e.key];
  }
  need(same(Object.keys(value).sort(),[...order].sort()),"whole resulting JSON field domain");
  return Object.fromEntries(order.map(k=>[k,value[k]]));
 }
 need(JSON.stringify(patch(PI,ID.input.whole_field_changes,false,ID.input.new_field_order),null,2)+"\n"===Raws.input,"whole input forward bytes");
 need(JSON.stringify(patch(I,ID.input.whole_field_changes,true,ID.input.old_field_order),null,2)+"\n"===Raws.parent_input,"whole input reverse bytes");
 need(ID.input.whole_field_changes.length===23,"all changed input fields");
 const paths=new Map();let bytes=0,py=0,empty=0;
 for(const p of I.files){need(!paths.has(p.path)&&typeof p.path==="string"&&!p.path.includes("\\")&&!p.path.split("/").includes(".."),"unique normalized runtime path");
  need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256),"complete runtime identity");
  paths.set(p.path,p);bytes+=p.bytes;py+=p.path.endsWith(".py")?1:0;empty+=p.bytes===0?1:0;
 }
 need(I.file_count===paths.size&&I.python_files===py&&I.full_file_bytes===bytes,"actual input census");
 need(paths.size===1011&&py===126&&bytes===129916571&&empty===2,"fixed final runtime counts");
 for(const p of PI.files)need(JSON.stringify(paths.get(p.path))===JSON.stringify(p),"entire retained descriptor including key order "+p.path);
 need(PI.files.length===843,"all original843 dependencies");
 const expected=new Map(PI.files.map(p=>[p.path,p]));
 function add(p){need(p&&typeof p.path==="string","explicit runtime role pin");const old=expected.get(p.path);if(old)need(same(old,p),"collision-free union role "+p.path);else expected.set(p.path,p);}
 for(const key of ["program","parent_program","parent_input","parent_ready","source_artifact_ready","hosted_source_binding","projection","structural_auditor","graph","derivation"])add(I[key]);
 for(const p of Object.values(D.complete_static_call_graphs))add(p);
 for(const rows of Object.values(D.component_runtime_files))for(const p of rows)add(p);
 function addLogical(c){if(c.whole)add(c.whole);else {add(c.parts_manifest);for(const row of c.parts)add(row.pin);}}
 addLogical(D.complete_findings_carrier);for(const c of Object.values(D.candidate_carriers))addLogical(c);
 need(expected.size===paths.size,"exact full dependency union size");
 for(const [path,p] of paths)need(same(p,expected.get(path)),"exact independently derived runtime union "+path);
 const added=I.files.filter(p=>!PI.files.some(q=>q.path===p.path));
 need(added.length===168&&same(added,ID.input.complete_runtime_delta.added)
      &&ID.input.complete_runtime_delta.changed.length===0&&ID.input.complete_runtime_delta.removed.length===0,"complete168 addition, no changed/removed parent descriptors");
 for(const [k,role] of Object.entries({program:"program",projection:"projection",derivation:"source_derivation",parent_program:"parent_program",parent_input:"parent_input",hosted_source_binding:"hosted_source_binding",source_artifact_ready:"source_artifact_ready"}))
  need(same(I[k],RI.roles[role]),"actual input authority "+k);
 for(const [k,role] of Object.entries({PARENT:"parent_program",PARENT_INPUT:"parent_input",SOURCE_ARTIFACT_READY:"source_artifact_ready",HOSTED_BINDING:"hosted_source_binding",PROJECTION:"projection",STRUCTURAL_AUDITOR:"structural_auditor",GRAPH:"graph",OBJECT_PROGRAM:"object_program",OBJECT_CONTRACT:"object_contract",RETAINED_CONTRACT_INPUT:"retained_input"}))
  need(same(constant(k),RI.roles[role]),"whole executing constant "+k);
 need(constant("PROFILE")===I.profile&&I.profile===D.profile&&D.profile===SD.profile,"all actual profile contracts");
 need(same(constant("ORIGINAL_LIMITS"),I.original14_limits)&&same(I.original14_limits,PI.original14_limits)&&same(I.original14_limits,D.original14_limits)&&Object.keys(I.original14_limits).length===14,"all original fourteen limits");
 const retainedKeys=Object.keys(SD).filter(k=>!["schema","status","production_SOURCE_program","production_input"].includes(k)).sort();
 need(same(retainedKeys,D.retained_hosted_binding_keys),"exhaustive original constructed-source field domain");
 for(const k of retainedKeys)need(same(D[k],SD[k]),"whole retained source binding field "+k);
 need(same(PD.source82_after,D.source82_before)&&same(PD.after_counts,D.before_counts)&&same(PD.after_runtime,D.before_runtime)&&same(PD.client14,D.client14),"entire original shared-UA source endpoints");
 need(same(I.source82,D.source82_after)&&same(I.source_counts,D.after_counts)&&same(I.source_runtime,D.after_runtime)&&same(I.client14,D.client14),"whole new input endpoints");
 need(same(S.source82,I.source82)&&same(S.client14,I.client14)&&same(S.after_counts,I.source_counts)&&same(S.after_runtime,I.source_runtime)&&S.execution_ready===false,"pure artifact endpoints without execution transfer");
 const source="tools/current_runtime/source/",mp=RI.roles.manifest;
 need(same(pin3(mp),I.source82[source+"manifest.json"])&&same(paths.get(mp.path),mp),"complete actual manifest carrier is runtime dependency");
 const manifest=V.manifest;
 for(const k of ["functions","blocks","instructions"])need(manifest.runtime[k]===D.after_counts[k],"manifest original canonical census "+k);
 need(manifest.runtime.sha256===D.after_runtime.sha256&&manifest.units.length===64,"complete manifest runtime and64");
 need(Object.keys(I.source82).length===82&&Object.keys(I.client14).length===14&&same(I.client14,PI.client14),"complete82 and exact14");
 const changed=Object.keys(I.source82).filter(p=>!same(I.source82[p],PI.source82[p])).sort();
 need(same(changed,D.changed_source_paths.slice().sort())&&changed.length===4,"two units plus runtime/manifest only");
 need(same(D.original_object_domain_after.counts,RI.expected.object_domain_counts)&&D.original_object_domain_after.counts.unchanged_original_objects===22&&D.original_object_domain_after.counts.changed_original_units===30&&D.original_object_domain_after.counts.new_units===12&&D.original_object_domain_after.counts.without_original_object_equality===42,"complete real22/30/12/42 domain");
 need(same(D.retained68.files,V.retained_input.retained_files)&&D.retained68.files.length===68&&same(D.retained68.input,RI.roles.retained_input),"all original68 retained descriptors");
 contains(now.defs.bind,"return root, P, R, shared_ua_binding, I, input_fact","real new six-slot binding");
 contains(now.defs.services,"return P.services(shared_ua_binding[1], shared_ua_binding[3])","real original A/C service binding");
 contains(now.defs.construct,"parent = P.read_source( *shared_ua_binding, recovery_output, source_output, client_output, adamw_output, fourteen_output, conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output, pure_shrink_output, batchnorm_output, closed_round_output, shared_ua_output)","first real parent21 reader");
 need(now.defs.construct.indexOf("P.read_source(")<now.defs.construct.indexOf("A, C = services"),"parent reader precedes every new source projection");
 contains(now.defs.run_stage,"saved_parent = P.run_source(*shared_ua_binding, *previous, history)","actual old parent materialization");
 contains(now.defs.run_stage,"independently_read_parent = P.read_source(*shared_ua_binding, *previous, history)","independent complete old parent read");
 contains(now.defs.run_stage,"R.same(saved_parent, independently_read_parent)","full parent result equality");
 contains(now.defs.run_stage,"return run_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)","true adapter22 call");
 contains(now.defs.read_stage,"return read_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)","read-only adapter22 call");
 no(now.defs.read_stage,/\b(?:P\.)?run_source\s*\(/,"no stage reader run/repair");
 need(constant("HISTORY_BASENAME")==="shared-ua-entry-4397-history"&&constant("STAGE_BASENAME")==="shared-ua-entry","fixed distinct history sibling and final logical stage");
 contains(now.defs.stage_history,"history = output.parent / HISTORY_BASENAME","actual history sibling");
 contains(now.defs.stage_history,"for base in (root, output, *previous)","complete history disjointness");
 contains(now.defs.stage_history,"history.is_dir() and output.is_dir()","read requires both physical outputs");
 contains(now.defs.calculate,'"parent_complete_shared_UA_source_readback": parent','entire parent fact/value retained');
 contains(now.defs.calculate,'"parent_shared_UA_output": str(shared_ua_output)','actual absolute parent history retained');
 contains(now.defs.calculate,'R.inventory(output) in (expected, sorted(expected + ["REPORT.json"]))','exact final96/97 output contract');
 contains(now.defs.read_source,"raw == R.encode(value) and R.same(R.decode(raw), value)","whole independent report byte and value equality");
 contains(now.defs.calculate,"prior = A.check_sources(B, R, shared_ua_output / \"source82\", before)","complete actual before physical builder check");
 contains(now.defs.calculate,"candidate = A.check_sources(B, R, output / \"source82\", after)","complete actual after physical builder check");
 contains(now.defs.calculate,"imports = C.import_complete_client(R, output, D[\"client14\"])","entire real14-module private import");
 contains(now.defs.verify_global_authorities,"actual = G.complete_graph(B, state[1])","real full original graph function");
 contains(now.defs.verify_global_authorities,"actual = O.derive_domain(contract, {n: identity(raw) for n, raw in source.items()}, R.decode(source[MANIFEST]))","real complete physical source-derived O domain");
 contains(now.defs.verify_source_maps,"structural[label][name] = T.audit_function( parsed[\"definitions\"][name], parsed[\"signatures\"], R.decode)","original generic full SSA/edge/call auditor");
 contains(now.defs.verify_source_maps,"historical_body != current_body","historical full caller mismatch retained");
 contains(now.defs.verify_source_maps,'"original_new_component_scope_or_opaque_engines_executed": False',"no fictional new historical engine execution");
 no(P,/\b(?:subprocess|socket|urllib|requests)\b/,"no new native/network launch authority");
 for(const n of ["run_stage","read_stage","run_source","read_source","calculate"])no(now.defs[n],/\bsignal\.(?:alarm|setitimer)|\btimeout\s*=/,"no new or widened time budget "+n);
 need(/def audit_function\(body, signatures, decode\):/.test(Raws.structural_auditor)&&/def complete_graph\(B, units\):/.test(Raws.graph),"complete real original checker signatures");
 need(/def derive_domain\(contract, source82, manifest\):/.test(Raws.object_program),"complete real original O signature");
 need(/def check_sources\(B, R, base, expected\):/.test(Raws.source_services)&&/return raw, units, summary, external/.test(Raws.source_services),"original physical builder wrapper four-return contract");
 need(/def import_complete_client\(R, output, expected\):/.test(Raws.client_services),"original complete import call contract");
 contains(Raws.builder,'instructions": raw.count(b" = ")',"frozen assignment census");
 contains(Raws.graph,'"mode_specialization_used_for_graph": False',"unpruned actual graph mode contract");
 contains(Raws.recovery_services,"def same(left, right):","original complete strict same present");
 for(const key of ["native_executed","Torch_executed","numerical_qualification","compatibility_qualification","qualification_transferred"])
  contains(now.defs.read_source,'"'+key+'": False',"no readback qualification transfer "+key);
 const c=D.complete_findings_carrier,pm=JSON.parse(await read(c.parts_manifest));
 need(same(pm.original,c.identity)&&same(pm.parts,c.parts),"whole original finding parts manifest");
 let raw="",offset=0;
 for(let j=0;j<c.parts.length;j++){const row=c.parts[j];need(row.ordinal===j&&row.byte_offset===offset,"complete finding byte sequence");const part=await read(row.pin);raw+=part;offset+=row.pin.bytes;}
 need(offset===c.identity.bytes&&same(H.identity(raw),c.identity),"complete original finding all three identities");
 const F=JSON.parse(raw);raw="";
 for(const k of ["source82_before","source82_after","client14","before_counts","after_counts","module_plan"])need(same(F[k],D[k]),"entire finding and production "+k);
 const operations=[],aggregate=[];
 function replace(path,before,after,stage){const op={kind:"replace",stage,path,before,after};operations.push(op);if(before.startsWith("fn "))aggregate.push(op);}
 function append(path,body,stage){const name=body.match(/^fn ([A-Za-z_][A-Za-z0-9_]*)\(/)[1],op={kind:"append",stage,path,name,body};operations.push(op);aggregate.push(op);}
 const u19=source+"units/scan3920v1_19.hepta";
 const BN=V.bn_derivation,NLL=V.nll_derivation,GA=V.gather_derivation,AF=V.affine_derivation;
 const route=BN.application.complete_function_replacement;
 replace(u19,route.before,route.after,"BN-dead-parameters");
 for(const e of NLL.complete_forward_edits){const path=source+"units/"+e.owner+".hepta";if(e.kind==="append_complete_function_to_final_LF")append(path,e.body,"NLL-helper");else replace(path,e.before,e.after,"NLL-"+(e.name||"exports"));}
 for(const e of GA.full_forward_literals)replace(u19,e.before,e.after,"Gather-"+e.name);
 append(u19,GA.helper_append.raw,"Gather-helper");
 for(const e of AF.complete_unit_literal_edits)replace(u19,e.before,e.after,"Affine-"+e.role);
 append(u19,AF.complete_helper_append,"Affine-helper");
 need(same(operations,F.complete_forward_and_inverse.unit_edits)&&same(aggregate,F.complete_forward_and_inverse.aggregate_edits),"every selected whole original component operation agrees with complete actual construction");
 need(BN.complete_literal_edits.length===7&&NLL.complete_forward_edits.length===8&&GA.full_forward_literals.length===3&&AF.complete_unit_literal_edits.length===3,"complete component operation domains");
 const expectedStages=[
  ["BN-after-unit",u19,BN.complete_source_files.after_unit],
  ["NLL-after-unit19",u19,NLL.complete_source_files["after/units/scan3920v1_19.hepta"]],
  ["NLL-after-alpha",source+"units/alpha_view_partition_r40_v1_extra_1.hepta",NLL.complete_source_files["after/units/alpha_view_partition_r40_v1_extra_1.hepta"]],
  ["Gather-after-unit19",u19,GA.complete_units.after],["Affine-after-unit19",u19,AF.complete_units.after]
 ].map(([stage,source_path,pin])=>({stage,source_path,pin}));
 need(same(expectedStages,F.component_stage_units),"all five original intermediate whole carriers");
 for(const row of D.added_functions)need(same(F.current_complete_callers.after[row.name],row.complete_callers),"entire new helper caller set from original construction");
 const tracked=[...constant("TARGETS"),...constant("HELPERS")].sort();
 need(same(Object.keys(F.current_complete_callers.before).sort(),tracked)&&same(Object.keys(F.current_complete_callers.after).sort(),tracked),"whole fixed caller domains");
 need(same(F.original_object_domain_after,D.original_object_domain_after),"whole fixed original52 object domain");
 const unique=new Map(reads.map(p=>[p.blob_sha,p]));
 return {
  schema:"heptatorch.four-component.production-interface-review.v1",
  status:"PASS_LIMITED_COMPLETE_SOURCE_INTERFACE_REVIEW",
  checks,scope:"Author finite static code/API and whole metadata review; no Python or SOURCE execution.",
  executing_authority:RI.roles.program,input:RI.roles.input,source_derivation:RI.roles.source_derivation,
  whole_program_forward_inverse:{literal_edits:ID.program.complete_literal_edits.length,old_definitions:old.order.length,new_definitions:now.order.length,preserved_full_definitions:ID.program.unchanged_complete_definitions,whole_both_directions:true},
  complete_input_forward_inverse:{fields:ID.input.whole_field_changes.length,files:paths.size,python_files:py,full_file_bytes:bytes,retained_original:843,added:168,zero_byte_files:empty,exact_union:true,original_key_order_preserved:true},
  API:{bind:3,returned_slots:6,natural_run_read:22,stage_run_read:21,parent_read:21,old_parent_materialized_and_independently_read:true,read_stage_runs_no_producer:true,history_sibling:constant("HISTORY_BASENAME"),final_stage:constant("STAGE_BASENAME"),explicit_Batch_two_hop_required:true},
  source_contract:{source82:82,client14:14,changed_source_paths:changed,census:D.after_counts,original_object_domain:D.original_object_domain_after.counts,manifest:mp,component_whole_operations:operations.length,aggregate_whole_operations:aggregate.length,all_retained_hosted_binding_fields:retainedKeys.length},
  actual_coverage:{whole_code_and_metadata_only:true,aggregate_or64unit_body_read:false,whole1011_dependency_bodies_read:false,parent_closed_review_replayed:false,actual_python_source_executed:false,component_opaque_engines_executed:false,fixture_or_native_executed:false,refs_or_workflows_modified:false},
  pending:["Independent limited producer peer and final READY","Actual CPython complete physical SOURCE and all structural calls","Original fixed compiler ownership semantics and object/stack/RELA/link","Fresh original two-cold run and full physical admission","Batch600 and existing report/output-capacity fit"],
  whole_read_summary:{logical:reads.length,unique:unique.size,bytes:reads.reduce((n,p)=>n+p.bytes,0),unique_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0)},
  complete_whole_read_roster:[...reads].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0)
 };
}
