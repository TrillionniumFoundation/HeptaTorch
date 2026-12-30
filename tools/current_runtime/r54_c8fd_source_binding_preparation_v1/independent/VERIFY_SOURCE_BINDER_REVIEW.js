function verify_complete_source_binding_review(A,B) {
"use strict";
function need(v,m){if(!v)throw Error(m)}
function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object"){const o={};for(const k of Object.keys(v).sort())o[k]=norm(v[k]);return o}return v}
function eq(a,b){return JSON.stringify(norm(a))===JSON.stringify(norm(b))}
function pin(s){return B.pin(s)}
function one(s,t){need(t.length>0&&s.indexOf(t)>=0&&s.indexOf(t)===s.lastIndexOf(t),"one complete text anchor");return s.indexOf(t)}
function block(s,name){const at=s.indexOf("\ndef "+name+"(");need(at>=0,"whole function "+name);let end=s.indexOf("\ndef ",at+1);return s.slice(at+1,end<0?s.length:end)}
function pyjson(s,name){const re=new RegExp("^"+name+"=json\\.loads\\((.*)\\)$","m"),m=s.match(re);need(m,"fixed JSON constant "+name);return JSON.parse(JSON.parse(m[1]))}
function inverse(raw,old,now,count){
 const v=JSON.parse(raw);need(v.before.whole_utf8===old&&v.after.whole_utf8===now&&eq(pin(old),{bytes:v.before.bytes,sha256:v.before.sha256})&&eq(pin(now),{bytes:v.after.bytes,sha256:v.after.sha256}),"entire original/current inverse endpoints");
 need(v.edits.length===count,"all ordered whole edits");let s=old;const out=[];
 for(let i=0;i<v.edits.length;i++){const e=v.edits[i];need(eq(pin(s),e.whole_before)&&s.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward "+i);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);need(eq(pin(s),e.whole_after),"complete forward pin "+i);out.push({id:i+1,label:e.label,offset:e.offset,before:e.whole_before,after:e.whole_after})}
 need(s===now,"whole current reconstruction");
 for(let i=v.edits.length-1;i>=0;i--){const e=v.edits[i];need(s.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse "+i);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);need(eq(pin(s),e.whole_before),"complete reverse pin "+i)}
 need(s===old,"whole original reconstruction");return {before:pin(old),after:pin(now),edits:out,all_forward_reverse:true}
}
const manifest=JSON.parse(A.manifest);need(manifest.file_count===manifest.files.length&&manifest.file_count===29,"complete review asset count");
for(const r of manifest.files){need(typeof A[r.name]==="string"&&eq(pin(A[r.name]),{bytes:r.bytes,sha256:r.sha256})&&B.gitsha(A[r.name])===r.git_sha,"full input identity "+r.name)}
const changes=inverse(A.binder_inverse,A.binder_original,A.binder_current,56);
const inv=JSON.parse(A.binder_inverse);need(inv.machine_binding_still_original_pending_current_replacement===true&&inv.ready===false,"declared machine-unbound source draft");
const operator=inverse(A.operator_inverse,A.operator_original,A.operator_source,1);
need(pin(A.operator_source).bytes-pin(A.operator_original).bytes===27,"one exact CPUWeight token");
const binder=A.binder_current,runner=A.runner,support=A.support,helper=A.shared;
for(const [name,key]of [["RUNNER","runner"],["SOURCE","source"],["SUPPORT","support"],["SHARED","shared"],["AI_IO","io"],["AI_SETTINGS","settings"],["OPERATOR","operator_source"],["ORIGINAL_OPERATOR","operator_original"]])need(eq(pyjson(binder,name),pin(A[key])),"complete bound module "+name);
need(!/^(OPERATOR|ORIGINAL_OPERATOR|RUNNER|SOURCE|SUPPORT|SHARED|COUNTS|AI_IO|AI_SETTINGS|AI_UNIT_CONTROLS|NATIVE)=parse\(/m.test(binder),"all eleven premature parse calls removed");
const counts={functions:4470,blocks:44361,instructions:211340,external_calls:26478,unit_count:64};need(eq(pyjson(binder,"COUNTS"),counts),"entire current physical counts");
const H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1",stage=H+"/r54-c8fd-source-controls-v5",proposal=H+"/r54-c8fd-source-proposal-v5",unit="heptatorch-r47-c188-r54-c8fd-source-v5-followupv2.service";
for(const s of [binder,runner,support])need(s.includes('"'+unit+'"'),"same actual v5 unit");
const settings=JSON.parse(A.settings),contract=JSON.parse(A.producer_contract),map=JSON.parse(A.member_map),R=JSON.parse(A.parent_report),O=JSON.parse(A.outer_report),OH=JSON.parse(A.outer_handoff),boundary=JSON.parse(A.boundary),CR=JSON.parse(A.core_result),QIO=JSON.parse(A.query_io_record);
need(settings.stage_root===stage&&settings.source_output===proposal&&settings.actual_output===H+"/r54-c8fd-source-actual-v5","exact current IO roots");
need(settings.input_count===1046&&settings.input_bytes===249582537&&settings.directory_count===169&&Object.keys(settings.closed_scope_counts).length===10,"complete historical aliases and directory domain");
need(settings.current_input_count===187&&settings.current_input_bytes===119878683&&settings.current_inputs.length===187&&settings.current_inputs.reduce((n,r)=>n+r.bytes,0)===119878683,"complete current exact read domain");
const rows=JSON.parse(A.producer_rows);const actualRows=Array.isArray(rows)?rows:rows.rows;
need(eq(actualRows,settings.current_inputs),"all current producer/IO input rows equal");
need(contract.current_query_asset_count===22&&contract.current_query_complete_asset_bytes===575611&&contract.current_query_complete_input_count===26&&contract.current_query_complete_input_bytes===963887,"full Query22/26 producer contract");
need(support.includes("len(query_rows)==26")&&support.includes("==963887")&&support.includes("len(asset_rows)==22")&&support.includes("==575611"),"all Query complete input checks retained");
one(support,'for name in("source_index","original_index","member_path_map","current_parent_index","current_composition"):\n  take(modules["query"].K[name])');
need(R.status==="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"&&R.schema==="r54.c8fd.complete-source.v1"&&eq(R.counts,counts),"entire actual parent current namespace");
need(O.status===OH.status&&O.status==="PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"&&O.schema==="r54.c8fd.actual-complete-source.v1"&&OH.schema==="r54.c8fd.actual-complete-source-handoff.v1","actual outer schemas");
const qual="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY";
for(const x of [R,O,OH])need(x.full_SOURCE_admission===qual,"actual complete source qualification");
for(const x of [R,O])need(x.HIA_interpreter_executed&&x.model_replayed&&x.full_original_semantic_core_reexecuted&&eq(x.pending_historical_semantic_groups,[])&&!x.compiler_executed&&!x.native_executed&&!x.Torch_executed&&!x.prior_qualification_transferred,"actual original populations and independent scope");
need(CR.current_function_count===4470&&CR.owner_function_rows===130&&CR.owner_helper_rows===14&&CR.original_Owner_baseline_function_count===4456&&CR.all_original_population_results_compared&&CR.all_original_populations_retained&&CR.all_verifier_callables_original===false,"complete Core population domain");
need(boundary.Core_collection.logical_reads===123&&boundary.Core_collection.original_logical_roles===77&&boundary.additional_current_inputs.complete_current_input_count===745&&boundary.additional_current_inputs.complete_static_input_count===676,"actual collection and input populations");
need(boundary.Query_collection.current_full_function_cases===67&&boundary.Query_collection.current_descriptors===65535&&boundary.Query_collection.current_page_tails===256&&boundary.Query_collection.current_target_closure===395&&boundary.Query_collection.current_namespace===4470&&boundary.Query_collection.factory_binding_negatives===12&&boundary.Query_collection.binding_negatives===6,"all current Query relation populations");
need(boundary.initial_and_final_reads.original_initial_roles===566&&boundary.initial_and_final_reads.original_final_roles===587&&boundary.initial_and_final_reads.complete_current_final_bytes===111614472,"original initial and final roles");
const phaseLines=A.source_stdout.trimEnd().split("\n").map(s=>JSON.parse(s));need(eq(phaseLines.slice(0,-1).map(v=>v.structure_phase),R.phases)&&phaseLines.at(-1).status===R.status,"all actual original phase records");
const receipt=JSON.parse(A.receipt),launch=JSON.parse(A.launch),observed=JSON.parse(A.observed);
need(receipt.timeout_seconds===180&&receipt.memory_max_bytes===2147483648&&receipt.exit_code===0&&receipt.output_complete===true&&receipt.supervisor_timeout===false&&receipt.observation_check===true&&receipt.error===null,"whole actual original resource and successful termination");
need(launch.argv.filter(s=>s==="--property=CPUWeight=100").length===1&&!launch.argv.some(s=>s.startsWith("--property=CPUQuota"))&&observed.systemd_properties.Nice==="0"&&observed.systemd_properties.CPUQuotaPerSecUSec==="infinity"&&observed.ancestor_cgroups[0]["cpu.max"].split(" ")[0]==="max"&&observed.ancestor_cgroups.every(r=>!("cpu.max"in r)||r["cpu.max"].split(" ")[0]==="max"),"actual exact SOURCE-only CPU weight and no leaf/ancestor quota");
const seven=QIO.original_seven_directory_binding;
need(QIO.schema==="r54.c8fd.ai-source-explicit-query-ssa-io.v1"&&QIO.status==="PASS_COMPLETE_CURRENT_QUERY_SSA_IO_AND_ORIGINAL_POPULATIONS_ONLY"&&seven.actual_request.path===proposal+"/query-models/original/SEVEN_MODEL_INPUTS.json"&&seven.actual_request.bytes===18877&&seven.actual_request.sha256==="c1e764d652899ffac1a27f35c526b78322f2f86ae798bb4f999bc93c1c2c4d5b"&&seven.actual_model.bytes===12345&&seven.actual_model.sha256==="ecdabf57f06005055475fad76184f2a68fe1b248695c1cc02f66fe380f4a15ca","current whole seven-model request and original body");
const registration=binder.slice(binder.indexOf(" def bind_seven_model_copy"),binder.indexOf(" def bind_ai_io"));
for(const token of ['bytes=18877','actual=self.complete(target)','need(actual==raw','query_row["path"]==str(output/"AI_QUERY_IO.json")'])need(registration.includes(token),"exact derived-copy registration before unpinned IO read");
need(binder.indexOf('E.bind_seven_model_copy(AIIO,R["explicit_ai_io_binding"]["query_binding"])')<binder.indexOf('ai_io_review=runner.verify_ai_io(S,R,I,current,AIIO)'),"register complete seven copy before original IO verifier");
const semantic=block(helper,"verify_semantic_construction"),oldSemantic=block(A.prior_shared,"verify_semantic_construction"),finalizer=block(helper,"finalize_static_endpoint"),verifyStatic=block(helper,"verify_static_endpoint");
one(semantic,'prior_result=Prior.verify_semantic_construction(previous,put,Path(out)/"prior47-reference")');
one(oldSemantic,'proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)');
one(semantic,'proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)');
for(const token of ['"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib"','"COMPLETE_STATIC_INPUTS.json"','"CURRENT_STATIC_VERIFICATION.json"'])need(finalizer.includes(token),"complete deterministic static output");
need(verifyStatic.includes('semantic=verify_semantic_construction(prepared,put,Path(out)/"construction")'),"same actual static construction root");
for(const token of ['current_construction=runner.packed(S,R["full_source_inverse"])','prior_output=current_construction["complete_prior47_static_construction"]["compressed"]','E.complete(prior_output)','need(len(outputs)==5,','set(puts)==set(outputs)and len(puts)==5','E.complete(expected)==raw'])need(binder.includes(token),"all five original/current existing byte comparisons");
need(!binder.includes('all_current64_plus1_e09_relations_recomputed=True')&&binder.includes('all_prior47_64_plus1_e09_relations_recomputed=True,complete_current_e09_to4470_delta_recomputed=True'),"honest current and prior relation scopes");
for(const name of ["current_endpoint","verify_read_roles","verify_core_collection","verify_query_collection","verify_lifetime_observations","verify_legacy_reference","verify_current_construction","verify_extra_reads","verify_current_corners","verify_ai_io","verify_default_cpu_controller"])need(binder.includes("runner."+name+"(")&&runner.includes("\ndef "+name+"("),"exact existing pure runner interface "+name);
const plan=JSON.parse(A.original_plan);need(plan.control_count===32&&plan.controls.length===32&&plan.controls.every((r,i)=>r.id===i+1)&&plan.positive_control_requires_genuine_full_SOURCE_and_existing_actual65===true&&plan.no_resource_limit_changes===true,"all original32 unchanged population and positive requirement");
need(eq(map.original_index_bytes,map.original_source_index),"actual same-host canonical copy row; old case14 mutation is no-op");
need(A.original_executor.includes('v.edit(sc,lambda x:set_value(x["current_endpoint"],"source_index",mapping["original_index_bytes"]))'),"entire old case14 selector found");
const cc=block(runner,"verify_current_construction");
const messages=[{id:16,old:"complete current static counts",current:"all complete current static populations"},{id:27,old:"entire current source-construction domain",current:"complete actual current4470 construction and130plus14 original-baseline relation"}];
for(const x of messages){need(A.original_executor.includes('"'+x.old+'"')&&cc.includes('"'+x.current+'"')&&!cc.includes('"'+x.old+'"'),"precise current rejection text "+x.id)}
const reader=block(A.original_caller,"stable_read");need(reader.includes("s.st_uid,s.st_gid")&&reader.includes('named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)')&&reader.includes("stamp(before)==stamp(after)==stamp(named)"),"whole nine-field stable reader");
need(A.original_caller.includes("cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648"),"unchanged original caller budget");
return {schema:"r54.c8fd.source-binder-independent-review.v1",status:"PASS_SOURCE_STATIC_INTERFACE_REVIEW_MACHINE_UNBOUND",whole_inverse:changes,source_operator_whole_inverse:operator,complete_input_count:manifest.file_count,complete_input_bytes:manifest.files.reduce((n,r)=>n+r.bytes,0),original_source_plan_inputs:1046,current_exact_inputs:187,current_exact_input_bytes:119878683,stage_control_files:23,original566_initial_roles_preserved:true,original77_in123_Core_collection:true,original587_final_roles_and111614472_bytes_preserved:true,current_query_assets:22,current_query_inputs:26,current_query_input_bytes:963887,current_seven_request:seven.actual_request,all_five_actual_static_put_roles_bound:true,source_authority_uses_exact_plus27_byte_operator:true,prior47_relation_scoped_separately:true,original32_plan_unchanged:true,original32_pending_adaptations:{case14:"current same-host mapped row is identical; require explicit same-byte different-path copy injection",exact_error_aliases:messages,machine_cases29and30:"pending current complete machine interface and genuine cold authority"},Python_AST_or_import_executed:false,binder_source_function_executed:false,machine_binding_ready:false,original32_current_executed:false,raw_actual_records_modified:false,H_process_started:false,full_SOURCE_to_current_cold_binding:null,full_PyTorch_qualification:null};
}