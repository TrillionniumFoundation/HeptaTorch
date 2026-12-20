async function replayGlobalNullIndexIndependentPeer(fixed,readWhole,onDiagnostic){
"use strict";
const roles=Object.keys(fixed.complete_sources),raws=Object.create(null),readRows=new Array(roles.length),settled=await Promise.allSettled(roles.map(async(role,i)=>{const p=fixed.complete_sources[role],raw=await readWhole(p);if(typeof raw!=="string")throw Error("whole SOURCE body missing "+role);raws[role]=raw;readRows[i]={role,pin:p};}));
for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")throw settled[i].reason;
const U=new Function(raws.identity)(),G=new Function("return ("+raws.git_identity+");")(),checks=[];
function need(x,m){if(!x)throw Error("independent null-index peer: "+m);checks.push(m);}
function id(raw){return{blob_sha:G(raw,U),...U.identity(raw)};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
for(const row of readRows){need(same(id(raws[row.role]),{blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256}),"entire fixed SOURCE identity "+row.role);}
const before=raws.controller_before,after=raws.controller,d=JSON.parse(raws.derivation),oldp=JSON.parse(raws.profile_before),newp=JSON.parse(raws.profile),reader=raws.reader,ri=JSON.parse(raws.repair_input),rr=JSON.parse(raws.root_result);
need(d.edits.length===2,"only the two declared complete controller edits");
need(same(d.before,id(before))&&same(d.after,id(after)),"complete controller derivation endpoints");
let f=before;for(let i=0;i<d.edits.length;i++){const e=d.edits[i];need(f.split(e.before).length===2,"unique forward span "+i);f=f.replace(e.before,e.after);}need(f===after,"entire controller forward byte equality");
let b=after;for(let i=d.edits.length-1;i>=0;i--){const e=d.edits[i];need(b.split(e.after).length===2,"unique inverse span "+i);b=b.replace(e.after,e.before);}need(b===before,"entire controller inverse byte equality");
need(d.edits[0].after==="bindSavedPartIndexes(entry,indexPins);","only per-entry index-map call replacement");
need(d.edits[0].before==='for(let i=0;i<entry.saved_part_indexes.length;i++)indexPins.set(entry.complete_original.complete_parts[i].ordinal,entry.saved_part_indexes[i]);',"complete original nullable failure expression retained");
const prefix="const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});\n";
need(d.edits[1].before===prefix&&d.edits[1].after.startsWith(prefix),"new helper inserted without changing adjacent identity function");
const helper=d.edits[1].after.slice(prefix.length).trim();
need(helper.startsWith("function bindSavedPartIndexes(entry,indexPins){")&&after.split(helper).length===2,"exact single production helper body extracted");
const pairBefore=oldp.complete_local_sources.controller,pairAfter=newp.complete_local_sources.controller;
need(same(pairBefore,d.old_controller)&&same(pairAfter,d.new_controller),"profile binds the exact old and new whole controllers");
const restored=JSON.parse(raws.profile);restored.complete_local_sources.controller=pairBefore;
need(JSON.stringify(restored,null,2)+"\n"===raws.profile_before,"entire profile inverse, no other field changed");
const moved=JSON.parse(raws.profile_before);moved.complete_local_sources.controller=pairAfter;
need(JSON.stringify(moved,null,2)+"\n"===raws.profile,"entire profile forward equality");
need(pairAfter.path==="tools/main3908_original48_saved672_semantics_v1/global-root01-staged-null-index-v2/controller.js","explicit new controller namespace");
for(const role of Object.keys(oldp.complete_local_sources).filter(x=>x!=="controller"))need(same(oldp.complete_local_sources[role],newp.complete_local_sources[role]),"unchanged local dependency "+role);
need(same(oldp.complete_transport_dependencies,newp.complete_transport_dependencies),"all original transport dependencies unchanged");
need(same(oldp.original_limits,newp.original_limits)&&same(oldp.new_storage_limits,newp.new_storage_limits),"all original and staged storage limits unchanged");
need(same(oldp.execution_scope,newp.execution_scope)&&newp.execution_enabled===false&&newp.execution_scope.global_qualification==="HOLD","execution and global qualification remain disabled/HOLD");
need(same(d.original_reader_unchanged,id(reader)),"unchanged whole saved-original reader");
need(reader.includes("if(entry.saved_part_indexes!==null){need(entry.saved_part_indexes.length===w.complete_parts.length"),"original reader explicitly accepts null optional indexes");
for(const token of [
'const wholeRaw=await text(entry.saved_whole_receipt,"whole-receipt/"+n,1048576)',
'need(Array.isArray(w.complete_parts)&&w.complete_parts.length===r.complete_parts.length,"all original saved parts")',
'let encoded=await text(b,"original-byte-part/"+p.ordinal,900000)',
'need(at===r.complete_identity.bytes&&eq(whole.finish(),r.complete_identity),"entire original streaming SHA256 and exact EOF")',
'original_compressed_streams_redecoded:false,numerical_or_application_qualified:false'
])need(reader.includes(token),"unchanged whole receipt/byte/EOF predicate: "+token);
for(const token of [
'wholePins.set(n,entry.saved_whole_receipt);bindSavedPartIndexes(entry,indexPins);',
'if(kind==="whole"){const value=P.parse(raw,"complete whole receipt before granting stage byte pins").value',
'need(!bytePins.has(fixed.ordinal),"one exact original part mapping");bytePins.set(fixed.ordinal,pin);',
'permit_new_scope_read_of_old_timeout819:input.permit_new_scope_read_of_old_timeout819',
'old_executor_restart_allowed:false',
'need(!dataIOStopped&&!io.audit().quarantined,"no further original read after failed or unknown IO")',
'old_scope_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE"',
'next_stage_requires_new_Root_GO:true,global_qualification:"HOLD"'
])need(after.includes(token),"complete unchanged stage boundary: "+token);
need(same(ri.controller_before,id(before))&&same(ri.controller_after,id(after)),"Root repair input exact controller identities");
need(same(ri.profile_before,id(raws.profile_before))&&same(ri.profile_after,id(raws.profile)),"Root repair input exact profile identities");
const diagnostics=[],models=[],bind=new Function("need","return ("+helper+");")((x,m)=>{if(!x)throw Error(m);});
function failure(label,fn){let caught=false,result;try{fn();}catch(e){caught=true;const full={label,name:e?.name,message:e?.message,stack:e?.stack};diagnostics.push(full);onDiagnostic(full);result={name:full.name,message:full.message};}need(caught,"explicit NON_NATIVE rejection "+label);models.push({label,expected:"REFUSE",result});}
function entry(pins,ordinals){return{saved_part_indexes:pins,complete_original:{complete_parts:ordinals.map(ordinal=>({ordinal}))}};}
const p={blob_sha:"a".repeat(40),bytes:0,sha256:"b".repeat(64)},q={blob_sha:"c".repeat(40),bytes:1048576,sha256:"d".repeat(64)};
const originalMap=new Map([[99,p]]);bind({saved_part_indexes:null},originalMap);need(originalMap.size===1&&originalMap.get(99)===p,"null format skips only index map and preserves prior bindings");models.push({label:"explicit-null",expected:"ACCEPT_WITHOUT_INDEXES",entries:[...originalMap]});
const m=new Map();bind(entry([p,q],[3,8]),m);need(m.size===2&&m.get(3)===p&&m.get(8)===q&&same([...m.keys()],[3,8]),"nonnull format preserves original pin identity and original array order");models.push({label:"complete-bounded-array",expected:"ACCEPT",entries:[...m]});
const empty=new Map();bind(entry([],[]),empty);need(empty.size===0,"empty matching index roster accepted");models.push({label:"empty-array",expected:"ACCEPT",entries:[]});
failure("old-null-length-reproducer",()=>{const entry={saved_part_indexes:null},indexPins=new Map();new Function("entry","indexPins",d.edits[0].before)(entry,indexPins);});
failure("undefined-index-format",()=>bind(entry(undefined,[]),new Map()));
failure("missing-index-format",()=>bind({complete_original:{complete_parts:[]}},new Map()));
failure("wrong-index-format",()=>bind(entry({},[]),new Map()));
failure("count-mismatch",()=>bind(entry([p],[]),new Map()));
failure("missing-parts-array",()=>bind({saved_part_indexes:[],complete_original:{}},new Map()));
for(const ordinal of [-1,0.5,Number.MAX_SAFE_INTEGER+1])failure("invalid-ordinal-"+String(ordinal),()=>bind(entry([p],[ordinal]),new Map()));
failure("duplicate-within-roster",()=>bind(entry([p,q],[3,3]),new Map()));
failure("duplicate-prior-roster",()=>bind(entry([q],[99]),new Map([[99,p]])));
for(const [label,change] of [["missing-pin",null],["bad-git",{...p,blob_sha:"A".repeat(40)}],["bad-sha",{...p,sha256:"b".repeat(63)}],["negative-size",{...p,bytes:-1}],["oversize-index",{...p,bytes:1048577}],["fraction-size",{...p,bytes:0.5}]])failure(label,()=>bind(entry([change],[3]),new Map()));
need(d.failure_scope==="global-root01-stage000-root53"&&d.actual_data_reads_before_failure===0&&d.old_failed_scope_restarted===false,"original failed execution is historical and not resumed");
return{schema:"heptatorch.global-null-index-independent-source-peer.v1",status:"PASS_NARROW_SOURCE_AND_EXPLICIT_NON_NATIVE_FORMAT_MODELS",complete_checks:checks,checks:checks.length,complete_read_roster:readRows,complete_controller_helper:helper,complete_models:models,model_count:models.length,source_only:true,original_reader_changed:false,controller_instantiated:false,actual_execute_calls:0,original_data_or_log_reads:0,START_or_GO_created:0,root_report_read_not_reexecuted:{pin:fixed.complete_sources.root_result,top_level_fields:Object.keys(rr)},no_independent_claim_to_repeat_1071_or_301_population_suite:true,old_scope_status:"FAILED_RETAINED",new_actual_requires_distinct_Root_GO_START:true,global_qualification:"HOLD"};
}
