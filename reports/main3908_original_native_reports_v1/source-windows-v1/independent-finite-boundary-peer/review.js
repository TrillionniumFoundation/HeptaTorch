function reviewNative3908WindowBoundarySource(input) {
"use strict";
const U=new Function(input.complete_utilities.identity.raw)();
const UTF8=new Function(input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()();
const Git=new Function("return ("+input.complete_utilities.git_identity.raw+");")()(UTF8);
const checks=[],sources=[];
function need(v,label,detail){if(!v){const e=Error("native3908 finite boundary peer: "+label);e.detail=detail;throw e;}checks.push({ordinal:checks.length+1,label,...(detail===undefined?{}:{detail})});}
function same(a,b){return P.valueEqual(a,b);}
function pin(raw,p,label){const got=U.identity(raw);need(typeof raw==="string"&&got.bytes===p.bytes&&got.sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"whole source identity: "+label);sources.push({label,...p});return raw;}
for(const[k,x]of Object.entries(input.complete_utilities))pin(x.raw,x.pin,k);
pin(input.complete_json_types.raw,input.complete_json_types.pin,"lossless JSON reader");
const P=new Function(input.complete_json_types.raw+"\nreturn createWide840JsonTypes;")()(U);
const ready=JSON.parse(pin(input.subject_ready.raw,input.subject_ready.pin,"complete subject Ready"));
const roster=JSON.parse(pin(input.subject_roster.raw,input.subject_roster.pin,"complete 34-file subject roster"));
const F=JSON.parse(pin(input.finite_input.raw,input.finite_input.pin,"complete source-only finite input"));
const manifest=P.parse(pin(input.original_archive_manifest.raw,input.original_archive_manifest.pin,"complete original 3480-file manifest"),"original complete manifest").value;
const deriv=JSON.parse(pin(input.archive_derivation.raw,input.archive_derivation.pin,"whole three-edit TAR derivation"));
const ns=ready.namespace+"/",files=F.complete_current_files;
function source(name){const path=name.startsWith(".github/")?name:ns+name;const raw=files[path];need(typeof raw==="string","complete source present: "+path);const p=ready.complete_files.find(x=>x.path===path);need(p&&roster.some(x=>x.path===path&&x.blob_sha===p.blob_sha),"Ready and complete roster agree: "+path);pin(raw,p,path);return raw;}
const receive=source("receive.py"),tar=source("archive_reader.py"),oldtar=source("original_archive_reader.py"),transport=source("transport.py"),producer=source("original-native-archive.py"),R=source("original_controller.py"),D=source("original_download.py"),Z=source("original_zip.py"),contractRaw=source("contract.json"),planRaw=source("original-complete-export-plan.json"),windowRaw=source("fixed-window-plan.json"),lockRaw=source("source-lock.json"),workflowRaw=source(ready.workflow_path);
const C=P.parse(contractRaw,"contract").value,plan=P.parse(planRaw,"whole original export plan").value,W=P.parse(windowRaw,"fixed three windows").value,lock=JSON.parse(lockRaw),wf=JSON.parse(workflowRaw);
function fn(raw,name){const all=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\):/gm)],i=all.findIndex(x=>x[1]===name);need(i>=0,"whole Python definition found: "+name);return raw.slice(all[i].index,i+1<all.length?all[i+1].index:raw.length);}
function contains(raw,text,label){need(raw.includes(text),label);return{character_offset:raw.indexOf(text),line:raw.slice(0,raw.indexOf(text)).split("\n").length,complete_expression:text};}
need(ready.production_file_count===18&&roster.length===34,"complete source roster retains18 production and16 evidence");
need(F.complete_original_TAR_reader===oldtar&&deriv.complete_original===oldtar&&deriv.complete_current===tar,"whole original and derived TAR bodies bound");
let forward=oldtar;
for(const[eIndex,e]of deriv.edits.entries()){
 need(U.identity(forward).bytes===e.before_source.bytes&&U.identity(forward).sha256===e.before_source.sha256,"TAR edit before whole identity "+eIndex);
 need(forward.slice(e.at,e.at+e.before.length)===e.before&&forward.split(e.before).length===2,"unique exact source-coordinate beforeimage "+eIndex);
 forward=forward.slice(0,e.at)+e.after+forward.slice(e.at+e.before.length);
 need(U.identity(forward).bytes===e.after_source.bytes&&U.identity(forward).sha256===e.after_source.sha256,"TAR edit after whole identity "+eIndex);
}
need(deriv.edits.length===3&&forward===tar,"only three complete schema substitutions");
for(const e of [...deriv.edits].reverse()){need(forward.slice(e.at,e.at+e.after.length)===e.after,"exact reverse schema image");forward=forward.slice(0,e.at)+e.before+forward.slice(e.at+e.after.length);}
need(forward===oldtar,"whole original TAR source reconstructed by reverse");
for(const name of ["pin","name","inflate_gzip","read_exact","materialize_and_receive"])
 need(fn(tar,name)===fn(oldtar,name),"entire unchanged gzip/TAR function: "+name);
for(const name of ["ranges","encode","chunks"])
 need(fn(transport,name).trimEnd()===fn(producer,name).trimEnd(),"entire original raw/range/stream function: "+name);
need(tar.includes("MAXIMUM_TAR_BYTES = 8589934592")&&C.limits.maximum_materialized_TAR_bytes===8589934592,"original8GiB TAR ceiling retained");
const inflate=fn(tar,"inflate_gzip"),consume=fn(tar,"consume_tar"),extent=fn(tar,"rows_and_extent"),materialize=fn(tar,"materialize_and_receive"),originalMain=fn(producer,"main");
const boundaries=[];
boundaries.push(contains(inflate,'zlib.decompressobj(31)',"gzip validates wrapper CRC/ISIZE"));
boundaries.push(contains(inflate,'min(1048576, expected - total + 1)',"output bounded per block by exact original TAR extent"));
boundaries.push(contains(inflate,'require(not decoder.unused_data, "one gzip stream only, with no trailing bytes")',"concatenated or trailing gzip rejected"));
boundaries.push(contains(inflate,'require(not piece and cursor == len(raw), "gzip end coincides with complete input EOF")',"complete compressed EOF required"));
boundaries.push(contains(inflate,'and total == expected, "complete gzip CRC/ISIZE and exact output EOF")',"whole exact inflated byte count required"));
boundaries.push(contains(inflate,'require(tail == b"", "no unaccounted gzip tail")',"no unaccounted gzip flush bytes"));
need(extent.includes('tarfile.TarInfo("evidence/" + row["path"])')&&originalMain.includes('tarfile.TarInfo("evidence/" + name)')&&originalMain.includes('roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))'),"original header name uses the same path recorded into each manifest row");
need(extent.includes('member.mode = mode')&&originalMain.includes('member.mode = fact["mode"]')&&extent.includes('stat.S_IMODE(physical["st_mode"]) == mode'),"same original mode bound through the complete manifest");
for(const text of ['member.uid = member.gid = member.mtime = 0','member.uname = member.gname = ""'])
 need(extent.includes(text)&&originalMain.includes(text),"original archive/header construction same expression",text);
need(extent.includes('header = member.tobuf(tarfile.PAX_FORMAT, "utf-8", "surrogateescape")'),"full original PAX header serialization required");
need(extent.includes('names == sorted(set(names))')&&consume.includes('actual_header == expected_header'),"every sorted original header including PAX compared in full");
need(consume.includes('observed == row["identity"]')&&consume.includes('every original payload, including unselected bytes:'),"all3480 payload identities checked, not only85selected");
need(consume.includes('read_exact(stream, padding) == bytes(padding)')&&consume.includes('end >= 1024 and read_exact(stream, end) == bytes(end)')&&consume.includes('stream.read(1) == b""'),"payload padding plus two zero records/full record padding/physical EOF");
need(materialize.includes('dict(bytes=length, sha256=digest.hexdigest()) == inflated')&&materialize.includes('P.read_stable(output.joinpath(*PurePosixPath(selected_name).parts), selected_pin)'),"independent complete TAR and every selected payload reread");
need(materialize.includes('proof["uncompressed_identity_previously_known"] = False')&&materialize.includes('proof["uncompressed_identity_bound_by_fixed_complete_gzip"] = True'),"new TAR hash is observed and bound to fixed gzip, not fabricated prior identity");
const limits={whole_ZIP_bytes:136846701,maximum_expanded_ZIP_total_bytes:536870912,maximum_manifest_bytes:16777216,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,maximum_stream_bytes:1048576,chunk_characters:16384,metadata_raw_part_bytes:675000,original_report_raw_part_bytes:900000,maximum_original_report_encoded_characters_per_window:3145728,maximum_receiver_metadata_encoded_characters_per_window:1048576,maximum_materialized_TAR_bytes:8589934592};
for(const[k,v]of Object.entries(limits))need(C.limits[k]===v,"fixed unchanged or stricter contract limit: "+k);
need(C.zip.bytes===136846701&&C.gzip.bytes===138008868&&C.exact_complete_TAR_bytes===590919680,"ZIP/gzip/TAR are separate exact physical extents");
need(same(C.original_archive_manifest,U.identity(input.original_archive_manifest.raw))&&same(C.original_export_plan,U.identity(planRaw))&&same(C.fixed_window_plan,U.identity(windowRaw)),"all original metadata whole pins bound");
need(manifest.complete_files.length===3480&&manifest.complete_files.reduce((n,x)=>n+x.identity.bytes,0)===586145026&&same(manifest.archive,C.gzip),"entire actual original manifest census and gzip identity");
need(C.original.run_id===50541854499&&C.original.job_id===155951286411&&C.original.head==="70104e04014a1e7523b84389d7058629495dc709"&&C.original.attempt===1&&C.artifact_id===17330789273,"fixed original failed run/job/head/attempt/artifact tuple");
need(plan.complete_files.length===85&&plan.complete_part_streams===114&&plan.whole_selected_bytes===33665062,"actual85complete files114parts33665062bytes");
const names=plan.complete_files.map(x=>x.path);
need(new Set(names).size===85&&same(names,[...names].sort()),"original85file census sorted and unique");
const manifestRows=new Map(manifest.complete_files.map(x=>[x.path,x]));
const fileFacts=[];let parts=0,rawTotal=0,encoded=0;
for(const[rowIndex,row]of plan.complete_files.entries()){
 const original=manifestRows.get(row.path);
 need(original&&same(row.complete_identity,original.identity)&&same(row.complete_original_physical,original.physical),"whole original selected manifest identity and exact physical fields: "+row.path);
 need(row.complete_identity.bytes<=16777216,"original16MiB per-file bound: "+row.path);
 let at=0;
 for(const[i,p]of row.complete_parts.entries()){
  need(p.part_index===i&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"ordered full raw part coverage: "+rowIndex+"/"+i);
  need(p.member==="reports/"+row.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3908-call-forwarders-complete-report-part","original member and role fixed: "+rowIndex+"/"+i);
  need(p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"whole original compressed byte/Base64 length: "+rowIndex+"/"+i);
  at=p.end_exclusive;parts++;encoded+=p.encoded_characters;
 }
 need(row.complete_parts.length>0&&at===row.complete_identity.bytes,"whole selected original EOF: "+row.path);
 rawTotal+=row.complete_identity.bytes;
 fileFacts.push({ordinal:rowIndex,path:row.path,identity:row.complete_identity,parts:row.complete_parts.length,original_physical_exact_equal:true});
}
need(parts===114&&rawTotal===33665062&&rawTotal<=67108864&&encoded===6714624,"all original selected/global raw bounds; original encoded total remains above4MiB");
let next=0;const windowFacts=[],union=[];
for(const[index,w]of W.complete_windows.entries()){
 const rows=plan.complete_files.slice(next,next+w.files),namesNow=rows.map(x=>x.path),p=rows.reduce((n,x)=>n+x.complete_parts.length,0),b=rows.reduce((n,x)=>n+x.complete_identity.bytes,0),enc=rows.reduce((n,x)=>n+x.complete_parts.reduce((m,y)=>m+y.encoded_characters,0),0);
 need(w.window===index&&w.first_ordinal===next&&w.last_ordinal===next+rows.length-1&&rows.length===w.files&&same(namesNow,w.complete_report_names),"exact contiguous original file window "+index);
 need(p===w.parts&&b===w.raw_bytes&&enc===w.original_encoded_characters&&enc<=3145728,"complete fixed raw/part/encoded census "+index);
 windowFacts.push({window:index,files:rows.length,parts:p,raw_bytes:b,original_encoded_characters:enc,original_allocation_margin:3145728-enc,maximum_new_metadata_and_inventory_encoded_characters:1048576,maximum_combined_encoded_characters:4194304,new_actual_encoded_total:null});next+=rows.length;union.push(...namesNow);
}
need(next===85&&same(union,names)&&W.window_count===3,"all85complete originals exactly once in20/48/17windows");
need(plan.missing_intended_reports.length===2&&plan.missing_intended_reports.every(n=>n.endsWith("source.failure.json")||n.endsWith("/failure.json")),"original two absent failure reports retained, not invented");
const exportFn=fn(transport,"export_window"),receiveFn=fn(receive,"receive"),main=fn(receive,"main");
const budgetOrder=[
'metadata_encoded += encoded_count',
'metadata_encoded += sum(len(row["encoded"]) for row in inventory_streams)',
'original_encoded + metadata_encoded <= limits["maximum_encoded_characters"]',
'for record in inventory_streams + streams:'
].map(text=>({text,at:exportFn.indexOf(text)}));
need(budgetOrder.every(x=>x.at>=0)&&budgetOrder.every((x,i)=>i===0||budgetOrder[i-1].at<x.at),"every metadata stream and inventory counted before full4MiB check and any chunk emission",budgetOrder);
need(exportFn.includes('metadata_encoded <= limits["maximum_receiver_metadata_encoded_characters_per_window"]')&&exportFn.includes('raw_total + len(inventory_raw) <= limits["maximum_export_raw_bytes"]'),"inventory included in both1MiB metadata allocation and384MiB raw budget");
need(exportFn.includes('len(inventory_raw) <= limits["maximum_stream_bytes"]')&&exportFn.includes('all(len(row) == 12 and len(row["encoded"]) <= CHUNK for row in inventory_streams)'),"inventory also retains1MiB stream and16KiB chunk bounds");
need(exportFn.includes('frozen["compressed_identity"] == C.identity(compressed)')&&exportFn.includes('frozen["encoded_characters"] == len(encoded)')&&exportFn.includes('original_encoded == window["original_encoded_characters"]'),"all original114compressed identities and original encoded totals must reproduce exactly");
need(exportFn.includes('(not complete or observed_selected == original_names)')&&exportFn.includes('not (complete and (output / "failure.json").exists())'),"cannot label incomplete/failing window as complete");
need(exportFn.includes('admitted = complete and original_name is not None')&&exportFn.includes('"COMPLETE_ATTEMPTED_NATIVE_REPORT_WINDOW_BYTES_EXPORTED"'),"failed partial originals exported as attempted bytes without qualification");
need(exportFn.includes('current_extracted_or_generated_physical=current')&&exportFn.includes('original_physical=expected[original_name]["complete_original_physical"]')&&receiveFn.includes('extracted_physical_records_are_new_not_historical=True'),"historical and newly extracted physical records remain distinct");
need(exportFn.includes('state == row["current_extracted_or_generated_physical"]'),"every actual emitted file physical/whole byte readback before emission");
need(receiveFn.includes('archive_raw == frozen_archive and plan_raw == frozen_plan')&&receiveFn.includes('Z.whole_zip(raw, contract["ZIP_members"], known,'),"all three original ZIP members fully checked and metadata equal pinned full source inputs");
need(receiveFn.includes('A.materialize_and_receive(Z, archived, gzip_path, contract["gzip"], 3480,')&&receiveFn.includes('window["complete_report_names"], cache, output / "selected")'),"exact gzip/TAR API and only fixed selected window");
need(receiveFn.includes('proof["whole_payloads_read"] == 3480')&&receiveFn.includes('proof["complete_selected_independent_readbacks"] is True'),"consumer requires full3480unselected/selected proof and complete selected readback");
need(receiveFn.includes('before == after')&&receiveFn.includes('R.stable_digest(path, contract["zip"], physical)'),"full original official provenance and complete final ZIP hash unchanged");
need(main.includes('A = load_module("archive_reader.py", raw["archive_reader.py"])')&&!main.includes('A.controls(')&&!main.includes('original-native-archive.py", raw['),"only fixed receiver code loaded; original archive producer not executed and controls not rerun");
need(main.includes('R.save(output / "failure.json"')&&main.includes('R.save(output / "export-failure.json"')&&main.includes('raise\n'),"complete receive/export failures persisted and errors re-raised");
for(const n of ["original_controller.py","original_download.py","original_zip.py"]){
 const row=F.complete_production_roster.find(x=>x.path===ns+n);
 need(row&&row.sha256===U.identity(files[ns+n]).sha256,"whole unchanged dependency pin: "+n);
}
need(fn(D,"binary_chunks").includes('range(0, len(encoded), 16384)')&&fn(D,"binary_chunks").includes('not decoder.eof or decoder.unused_data or decoder.unconsumed_tail'),"metadata codec original12-field/16KiB/whole-zlib-EOF interface");
const entries=Object.entries(lock.files);
need(entries.length===16&&same(entries.map(x=>x[0]).sort(),Object.keys(files).filter(p=>p.startsWith(ns)&&!p.endsWith("/source-lock.json")).map(p=>p.slice(ns.length)).concat("original-complete-archive.json").sort()),"source lock covers all16 nonlockinputs including whole original manifest");
for(const[name,p]of entries){const raw=name==="original-complete-archive.json"?input.original_archive_manifest.raw:files[ns+name];need(same(U.identity(raw),p),"every source-lock complete file pin: "+name);}
const job=wf.jobs.receive,steps=job.steps;
need(steps.length===5&&job["timeout-minutes"]===20&&job.strategy["max-parallel"]===1&&job.strategy["fail-fast"]===false&&same(job.strategy.matrix.window,[0,1,2]),"exact serial three-window five-step workflow");
need(wf.permissions.contents==="read"&&wf.permissions.actions==="read","read-only workflow permissions");
need(steps[2].run.includes("--phase receive")&&steps[3].run.includes("--phase export")&&steps[3].if==="always()"&&steps[4].if==="always()","original receive then always export and whole attempted-output artifact");
need(steps[2].env.GH_TOKEN===("$"+"{{ github.token }}")&&!job.env,"token only on authenticated receive step");
for(const s of steps.slice(2,4))need(s.run.includes(U.identity(lockRaw).sha256)&&s.run.includes('python3.12 -I -S -B '+ns+'receive.py'),"both real phase CLI and whole lock pin");
const pinLine=steps[1].run.split("\n").find(x=>x.startsWith("PINS="));need(pinLine,"whole workflow PINS map present");const wPins=JSON.parse(pinLine.slice(5));
need(Object.keys(wPins).length===17,"workflow admits17complete sources and metadata");
for(const[path,p]of Object.entries(wPins)){const raw=path===ns+"original-complete-archive.json"?input.original_archive_manifest.raw:files[path];need(same(U.identity(raw),p),"exact workflow complete source pin: "+path);}
need(C.original_failure_reclassified===false&&C.full_original_qualification===false&&C.runtime_qualification===false&&C.archived_code_executed===false&&C.native_or_Torch_reexecution_permitted===false,"all original qualification and failure boundaries retained");
return{schema:"heptatorch.main3908.original-native-report-window.independent-boundary-peer.v1",status:"PASS_FINITE_SOURCE_BOUNDARIES_ONLY",checks:checks.length,complete_checks:checks,complete_source_identities:sources,complete_original_selected_file_facts:fileFacts,complete_window_census:windowFacts,original_plan_missing_intended_reports:plan.missing_intended_reports,whole_original_global_encoded_failure_preserved:true,complete_schema_edits:3,complete_original_TAR_source_reverse_equal:true,complete_original_header_fields_and_mode_PAX_census_preserved:true,all3480payloads_required_by_code:true,new_metadata_and_inventory_in_combined4MiB_check_before_any_emission:true,exact_physical_JSON_integers_preserved:true,Python_executed:false,ZIP_gzip_TAR_decoded:false,generic_controls_reexecuted:false,author4092_reexecuted:false,native_or_Torch_executed:false,source_only_unobserved_actual_metadata_compression:true,confirmed_new_production_blockers:[]};
}
