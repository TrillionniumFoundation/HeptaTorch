function reviewAffinity3434GateHostInterfaces(packet, identity) {
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw Error("independent application host interface review: "+label);checks.push(label);}
function canonical(x){if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";return JSON.stringify(x);}
function same(a,b){return canonical(a)===canonical(b);}
function has(raw,fragment,label){need(raw.includes(fragment),label);}
function py(raw,name){const marker="def "+name+"(";const at=raw.indexOf(marker);need(at>=0&&(at===0||raw[at-1]==="\n"),"whole original Python definition "+name);let end=raw.indexOf("\ndef ",at+1);const cls=raw.indexOf("\nclass ",at+1),main=raw.indexOf("\nif __name__",at+1);for(const p of [cls,main])if(p>=0&&(end<0||p<end))end=p;return raw.slice(at,end<0?raw.length:end).trimEnd()+"\n";}
function js(raw,name){const marker="function "+name+"(";const at=raw.indexOf(marker);need(at>=0,"whole host definition "+name);let end=raw.indexOf("\nfunction ",at+1);if(end<0)end=raw.indexOf("\nreturn Object.freeze",at+1);need(end>at,"host definition bounded "+name);return raw.slice(at,end);}
const sub=packet.complete_subject,F=sub.complete_files,S=sub.complete_sources,NS="tools/affinity3434_application_reports_gate_host_v1/",PNS="tools/affinity3434_application_reports_gate_v1/";
const host=F[NS+"receive.js"],loader=F[NS+"load.js"],prov=JSON.parse(F[NS+"source-provenance.json"]);
const originalJoin=prov.complete_original_join_documents["join.py"],producer=S[PNS+"receive.py"],interfaces=prov.complete_original_join_source_interfaces;
need(host===prov.complete_final_factory,"complete final factory byte equality");
need(same(identity(host),{bytes:62392,sha256:"b4769716d2907354f88b2212381d517a4964da84b98db9bb4ff8cd972f1d2e4a"}),"fixed final factory identity");
need(same(identity(prov.complete_initial_draft),prov.initial_draft_identity),"complete old58046 draft retained");
need(Object.keys(F).length===6&&Object.keys(S).length===22,"exact6 production files and22 fixed inputs");
for(const row of packet.files){const raw=F[row.path]??(row.path.endsWith("/source-review.js")?packet.complete_review_program:row.path.endsWith("/source-review.json")?packet.complete_source_review_raw:row.path.endsWith("/actual-loader-readback.json")?packet.complete_actual_loader_readback_raw:undefined);need(typeof raw==="string"&&same(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole packet file identity "+row.path);}
const match=host.match(/const PINS=(\{[\s\S]*?\n\});\nfor \(const v/);need(Boolean(match),"complete immutable PINS literal");const pins=JSON.parse(match[1]);
need(same(Object.keys(pins).sort(),Object.keys(S).sort()),"all22 declared fixed sources");
for(const [path,pin]of Object.entries(pins))need(same(identity(S[path]),pin),"whole original source "+path);
need(S[PNS+"original_join.py"]===originalJoin,"whole join document equals producer source pin");
need(S[PNS+"original_gate_contract.json"]===interfaces["tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1/contract.json"],"whole original gate contract equals interface document");
const assembled=prov.complete_factory_segments.map(x=>x.complete_source).join("");
need(assembled===host,"all33 source construction segments produce entire final factory");
let donorCount=0;
for(const segment of prov.complete_factory_segments)if(segment.kind==="unchanged_complete_donor_function"){
 donorCount++;need(prov.complete_original_host.slice(segment.original_offset,segment.original_offset+segment.complete_source.length)===segment.complete_source,"entire original donor extent "+segment.name);
 need(host.includes(segment.complete_source),"entire final donor unchanged "+segment.name);
}
need(donorCount===16&&prov.unchanged_complete_donor_function_count===16,"all16 entire donor helpers preserved");
let current=prov.complete_initial_draft;const transitions=[];
for(const [i,e]of prov.complete_revision_ledger.entries()){
 need(same(identity(current),e.whole_before),"revision"+i+" whole before");
 need(Number.isSafeInteger(e.offset)&&e.offset>=0&&current.slice(e.offset,e.offset+e.before.length)===e.before,"revision"+i+" coordinate source");
 need(current.indexOf(e.before)===e.offset&&current.indexOf(e.before,e.offset+1)<0,"revision"+i+" unique global source");
 const next=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
 need(next===current.replace(e.before,e.after)&&same(identity(next),e.whole_after),"revision"+i+" coordinate/global forward and whole identity");
 need(next.indexOf(e.after)===e.offset&&next.indexOf(e.after,e.offset+1)<0,"revision"+i+" unique inverse source");
 need(next.replace(e.after,e.before)===current&&next.slice(0,e.offset)+e.before+next.slice(e.offset+e.after.length)===current,"revision"+i+" complete global and coordinate inverse");
 transitions.push({ordinal:i,before:e.whole_before,after:e.whole_after,offset:e.offset,whole_global_and_coordinate_inverse:true});current=next;
}
need(transitions.length===6&&current===host,"all6 revisions yield exact final62392 source");
const contract=JSON.parse(S[PNS+"source-contract.json"]);
const header=originalJoin.slice(originalJoin.indexOf("PROFILES = ")+11,originalJoin.indexOf("\n\n\ndef need"));
need(same(JSON.parse(header),contract.profile_spec),"all three profile contracts/schemas/counts from whole original join literal");
need(py(producer,"compact_summary")===py(originalJoin,"compact_summary"),"whole original Python compact_summary copied unchanged");
const summary=js(host,"summaryProjection"),copies=js(host,"joinCopies"),continuity=js(host,"originalSnapshotContinuity"),qualified=js(host,"verifyOriginalQualifiedRecords"),receive=js(host,"receive");
for(const key of ["status","qualification","profiles","actual_count_contributors","actual_verified_subset_counts","actual_all_three_counts","all_three_bounded_qualified","errors"]){has(summary,key,"host summary preserves original "+key);has(py(originalJoin,"compact_summary"),'"'+key+'"',"original summary exposes "+key);}
for(const [a,b,label]of [
 ['{join_status:"NOT_OBSERVED",attempt_state:"UNKNOWN",actual_counts:null,reports:null}','"join_status": "NOT_OBSERVED", "attempt_state": "UNKNOWN"',"missing profile remains unknown"],
 ['row.inputs[name].state','row["inputs"][name]["state"]',"full input state projection"],
 ['row.inputs[name].identity','row["inputs"][name]["identity"]',"full input identity projection"],
 ['row.inputs[name].path','row["inputs"][name]["path"]',"full input path projection"],
 ['r.actual_verified_subset_counts??null','result.get("actual_verified_subset_counts")',"subset null preserved"],
 ['r.actual_all_three_counts??null','result.get("actual_all_three_counts")',"whole-population null preserved"],
 ['r.all_three_bounded_qualified??false','result.get("all_three_bounded_qualified", False)',"bounded flag preserved"],
 ['missing_is_unknown_not_unattempted:true','"missing_is_unknown_not_unattempted": True',"missing does not mean unattempted"]
]){has(summary,a,label+" host");has(py(originalJoin,"compact_summary"),b,label+" original");}
for(const phrase of ['eq(summary,summaryProjection(s,report,identity(bytes[pre+"report.json"])))','pin(payload,row.identity','row.state==="READ"||row.state==="READ_ERROR"','expectedCopies.sort(),archive.selected.filter','app.actual_qualification,q','q.binding_identity,bindings[bName].complete_identity','r.actual_counts===null||r.actual_counts===undefined','eq(received,expected)'])has(copies,phrase,"whole original snapshot projection "+phrase);
for(const field of ["source","application_schema","qualification_schema","binding_schema","actual_status","bounded_status","bounded_flag","expected_counts"]){need(field==="source"||Object.values(contract.profile_spec).every(p=>Object.hasOwn(p,field)),"all profile spec values for "+field);}
for(const phrase of [
 '["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"]',
 'eq(r.complete_input_custody,wholeCustody)',
 'eq(g.contract_fact,observations["gate-contract"])',
 'eq(g.registry_fact,observations["gate-run"])',
 'eq(f,observations["gate-phase-"+phase])',
 'eq(g.images[side][kind],observations["gate-"+side+"-"+kind])',
 '["producer_contract","staged_contract","application","qualification","binding"]',
 'eq(f,o)&&row.paths[name]===f.path',
 'eq(row.complete_qualification_report,qualification)',
 'eq(row.observed,observed)',
 'row.missing_report_does_not_establish_no_attempt===true'
])has(continuity,phrase,"complete snapshot continuity "+phrase);
for(const phrase of ['row.actual_counts===null','g.valid===true&&r.complete_inputs_unchanged===true','eq(g.contract,s.originalGate)','eq(g.registry,values[pre+"gate-run.json"])','phaseRow.complete_producer_report,f.identity','phaseRow.timeout_seconds===1800','phaseNames.filter(x=>x!=="custody")','eq(values[name],g.reports[phase])','cold.functions===3434','cold.units_per_cold===62','cold.independently_produced_objects===124','cold.application_compiler_linker_children===126','app.native_executed===true&&app.Torch_executed===true','eq(app.actual_qualification,q)','eq(q.binding_identity,identity(bytes[pre+role+"-binding.json"]))','eq(b.complete_original_registry,g.registry)','eq(b.complete_source_admission,g.reports.source)','eq(b.complete_cold_admission,g.reports.cold)','eq(q.actual_images,b.images)','eq(tarRow.physical,fact.physical)','eq(row.shared_images,g.images)','sameCustody(app.source_custody,facts.binding)','sameCustody(app.source_custody,facts.qualification)','actual===expected','comparison.complete_cases.length===counts.declared_case_count','comparison.complete_paired_Owner_identities.length===counts.paired_complete_Owner_bytes_comparisons','eq(accepted,r.actual_count_contributors)','eq(subset,r.actual_verified_subset_counts)','r.all_three_bounded_qualified===false&&r.actual_all_three_counts===null&&r.qualification==="HOLD"'])has(qualified,phrase,"complete original accepted record condition "+phrase);
const profileRecords=[];
for(const [role,spec]of Object.entries(contract.profile_spec)){
 const namespace=spec.namespace;
 const run=interfaces[namespace+"/run.py"],q=interfaces[namespace+"/qualify.py"],b=interfaces[namespace+"/cold_binding.py"];
 need([run,q,b].every(x=>typeof x==="string"),"whole current three interfaces "+role);
 for(const [raw,fragment,label]of [[run,'actual_qualification=qualification',"app whole qualification"],[run,'source_custody=reads.unchanged()',"app input custody"],[run,'native_launch_attempted=False, reference_launch_attempted=False',"explicit initial attempted flags"],[run,'except BaseException as error:',"failure preserved"],[run,'finally:',"always complete report"],[run,'result[field] = G.parse(G.C.read(path)[0])[field]',"actual child status retained on failure"],[q,'complete_comparison=comparison',"whole numerical comparator result"],[q,'actual_images=binding["images"], binding_identity=G.identity(binding_raw)',"entire image and binding"],[q,'complete_input_reads=reads.unchanged()',"same physical inputs"],[b,'complete_original_registry=registry, complete_phase_reports=phase_reports',"whole phase snapshots"],[b,'complete_source_admission=admitted, complete_cold_admission=original',"whole source/cold admission"],[b,'application_source_custody=reads.unchanged()',"original application custody"]])has(raw,fragment,role+" "+label);
 for(const key of Object.keys(spec.expected_counts))has(py(q,"compare"),key,role+" original count-bearing comparison "+key);
 for(const status of [spec.actual_status,spec.bounded_status]){has(run,status,role+" actual app status");has(q,status,role+" actual qualifier status");}
 profileRecords.push({role,namespace,complete_run:identity(run),complete_qualifier:identity(q),complete_binding:identity(b),expected_counts:spec.expected_counts});
}
const source=js(host,"sourceReceipt"),archive=js(host,"archiveProof"),sourceRows=js(host,"completeSourceRecords");
has(source,'["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort()',"exact seven source physical keys");
has(py(producer,"source_proof"),'physical={k: str(v) for k, v in physical.items()}',"actual source physical integers serialized as decimal strings");
has(source,'BigInt(f.st_nlink)===1n',"original stable single-link source preserved");
has(sourceRows,'for(const [k,v]of Object.entries(got.stat))sourceInteger(v,k)',"all source physical integers losslessly retained");
for(const fragment of ['rows.length<=c.limits.maximum_original_file_count','all_headers_and_PAX_bytes_equal','all_payload_SHA256_equal','complete_TAR_EOF','all_physical_ZIP_bytes_accounted_for','every_compressed_member_through_deflate_EOF','every_retained_member_rehashed_in_full','got.archive_header_offset===cursor','got.payload_offset===cursor+length','got.next_offset===next','selected_complete_originals','rawTotal<=c.limits.maximum_selected_original_bytes'])has(archive,fragment,"original whole archive gate "+fragment);
has(S[PNS+"original_archive.py"],'complete_fixed_inputs=inputs.finish()', "source manifest is whole original bind_inputs.finish");
has(S[PNS+"original_archive.py"],'roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))',"all physical archive values originate actual files");
has(js(host,"receivingMetadata"),'run.event==="push"&&run.head_branch==="hia/continuation-20261215"&&run.workflow_id===459778601',"fixed actual receiving event/branch/workflow");
has(js(host,"receivingMetadata"),'step.number>previous',"post-step numbers strictly increasing rather than contiguous");
for(const fragment of ['population=binaryPopulation(rows,expected,c.limits.maximum_encoded_characters)','rows.length-population.rows.length===4','non[1].line<population.rows[0].line','population.rows.at(-1).line<non[2].line','maximumEncodedCharacters:c.limits.maximum_encoded_characters','declared<=c.limits.maximum_total_export_bytes','inv.files.map(x=>x.path),expectedPaths','eq(actualSource,source)','continuity=originalSnapshotContinuity','joined.bindings[label]?.original_state==="READ_ERROR"','original_failures_preserved:true','all_unselected_archive_payloads_received_by_host:false','whole_original_ZIP_received_by_host:false','final_all_application_certification:"UNKNOWN"','qualification:"HOLD"'])has(receive,fragment,"complete actual-only receive binding "+fragment);
need(contract.limits.maximum_encoded_characters===16777216&&contract.limits.chunk_characters===16384&&contract.limits.maximum_member_bytes===16777216&&contract.limits.maximum_selected_original_bytes===67108864&&contract.limits.maximum_tar_bytes===8589934592,"unchanged all original archive/transport caps");
has(loader,'first[row.path]!==second[row.path]',"loader compares two complete immutable reads");
has(loader,'const admitted=host.admitSources(sources)',"loader admits all actual fixed sources");
has(loader,'receive:args=>host.receive(admitted,args)',"actual receive uses same-instance closed source admission");
need(!/host\.receive\s*\(/.test(packet.complete_review_program),"author source review does not invoke actual receive");
new Function("return ("+host+");");
new Function("return ("+loader+");");
const ranges=[["summaryProjection",summary],["joinCopies",copies],["originalSnapshotContinuity",continuity],["verifyOriginalQualifiedRecords",qualified],["receive",receive]].map(([name,raw])=>({name,identity:identity(raw),complete_source:raw}));
return {schema:"heptatorch.affinity3434.gate-host.independent-interface-peer.v1",status:"PASS_SOURCE_INTERFACE_REVIEW_ONLY",subject:{blob:"c05042c1efa815ff58b2fb39c6c7dfa587c61a5e",bytes:1277219,sha256:"d853b26ea37832908284ae2b3c72667855ebcaa3ed94f45d6b6e2198faf7d725"},checks:checks.length,complete_checks:checks,complete_final_host:identity(host),complete_revisions:transitions,entire_unchanged_donor_helpers:donorCount,complete_current_profile_interfaces:profileRecords,complete_reviewed_new_flow_ranges:ranges,findings:{confirmed_source_blockers:[],summary_matches_original_projection:true,all_input_physical_facts_preserved:true,qualified_records_require_whole_original_success_receipts:true,failed_or_missing_actual_counts_remain_null:true,original_pre_custody_registry_not_equated_to_later_registry:true,five_unchanged_gate_phase_reports_also_bound_to_later_archive_payload:true,all_original_profiles_and_failed_inputs_retained:true,original_global_encoded_cap_unchanged:true},scope:{received_full_subject:true,reviewed_full_new_flow:true,first_draft_not_previously_reviewed:true,original_source_admission_not_reexecuted:true,generic_controls_reexecuted:false,actual_receive_invoked:false,actual_archive_received:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}