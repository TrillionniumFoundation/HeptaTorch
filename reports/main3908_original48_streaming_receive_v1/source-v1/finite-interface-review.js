function reviewMain3908Fixed1071StreamingInterfaces(input,result,boundary,U){
 const checks=[],refusals=[];function need(ok,why){if(!ok)throw Error("fixed1071 finite source review: "+why);checks.push(why);}
 const NS="tools/main3908_original48_streaming_receive_v1/",WP=".github/workflows/hia-main3908-original48-streaming-receive.yml",files=result.complete_files;
 const source=name=>files[NS+name];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function includes(name,items){for(const item of items)need(source(name).includes(item),name+" exact interface: "+item);}
 function definition(raw,name){const at=raw.indexOf("def "+name+"("),end=raw.indexOf("\ndef ",at+1);need(at>=0,"whole definition exists "+name);return raw.slice(at,end<0?raw.length:end).trimEnd();}
 const contract=JSON.parse(source("contract.json")),lock=JSON.parse(source("source-lock.json")),selection=JSON.parse(source("fixed-selection.json")),wf=JSON.parse(files[WP]);
 need(Object.keys(files).length===28&&Object.keys(lock.files).length===26,"entire production and source-lock census");
 for(const [name,raw] of Object.entries(input.complete_original_sources))need(source(name)===raw,"entire unmodified original "+name);
 for(const [name,pin] of Object.entries(lock.files))need(same(U.identity(source(name)),pin),"whole locked byte identity "+name);
 for(const row of result.report.complete_production)need(same(U.identity(files[row.path]),{bytes:row.bytes,sha256:row.sha256}),"complete construction output "+row.path);
 const oldContract=JSON.parse(input.complete_parent_metadata_contract);
 for(const [key,value] of Object.entries(oldContract.limits))need(contract.limits[key]===value,"all original fixed limits unchanged "+key);
 need(contract.original16MiB_global_file_predicate_passed===false&&contract.original64MiB_global_selected_predicate_passed===false&&contract.original4MiB_global_inline_predicate_passed===false,"all previous global refusals retained");
 need(contract.actual_window_count===null&&contract.actual_new_encoded_bytes===null&&!contract.runtime_qualified&&!contract.actual_application_payload_received,"unknown actual window and payload qualification not fabricated");
 need(contract.limits.maximum_process_address_space_bytes===536870912&&contract.whole_selected_231MB_memory_aggregate_forbidden===true,"explicit address-space bound and no selected-body aggregate");
 need(contract.complete_required_originals.files===1071&&contract.complete_required_originals.parts===1301&&contract.complete_required_originals.priority_case_files===672,"complete source-owned fixed case and original census");
 need(selection.complete_ordered_originals.length===1071&&selection.complete_ordered_originals.slice(0,672).every(r=>r.kind==="original-case-file")&&selection.complete_ordered_originals.slice(672).every(r=>r.kind!=="original-case-file"),"whole case-first selection and no repeated priority body");
 const seen=new Set();let partCount=0,total=0,caseBytes=0;
 for(let i=0;i<selection.complete_ordered_originals.length;i++){
  const r=selection.complete_ordered_originals[i];need(r.ordinal===i&&!seen.has(r.path)&&r.path.length>0,"fixed original order and uniqueness "+i);seen.add(r.path);partCount+=r.complete_raw_part_count;total+=r.identity.bytes;if(i<672)caseBytes+=r.identity.bytes;
  need(r.complete_raw_part_count===Math.max(1,Math.ceil(r.identity.bytes/675000)),"complete empty or nonempty fixed part census "+i);
 }
 need(partCount===1301&&total===231463063&&caseBytes===58477200,"all complete raw original and case totals");
 const large=selection.complete_ordered_originals.filter(r=>r.identity.bytes>16777216);
 need(large.length===2&&same(large.map(r=>({path:r.path,identity:r.identity,mode:r.mode})).sort((a,b)=>a.path.localeCompare(b.path)),contract.complete_fixed_oversized_originals.slice().sort((a,b)=>a.path.localeCompare(b.path))),"only two exact manifest-bound oversized originals");
 function permitted(row,manifest){return same(manifest,contract.original_archive_manifest)&&(row.identity.bytes<=16777216||contract.complete_fixed_oversized_originals.some(e=>e.path===row.path&&same(e.identity,row.identity)&&e.mode===row.mode));}
 for(const original of contract.complete_fixed_oversized_originals){
  need(permitted(original,contract.original_archive_manifest),"original fixed exception accepted in finite metadata model "+original.path);
  for(const field of ["path","bytes","sha256","mode","manifest"]){
   const row=JSON.parse(JSON.stringify(original)),manifest=JSON.parse(JSON.stringify(contract.original_archive_manifest));
   if(field==="path")row.path+=".changed";if(field==="bytes")row.identity.bytes++;if(field==="sha256")row.identity.sha256="0".repeat(64);if(field==="mode")row.mode^=1;if(field==="manifest")manifest.sha256="0".repeat(64);
   need(!permitted(row,manifest),"specific oversized identity mutation refused "+original.path+"/"+field);refusals.push({path:original.path,changed_field:field,accepted:false,scope:"finite source-metadata model; CPython not executed"});
  }
 }
 need(contract.limits.data_raw_allocation_per_window===65758864&&contract.limits.complete_metadata_raw_reserve_per_window===1350000&&65758864+2*675000===67108864,"both full metadata streams count in unchanged64MiB raw allocation");
 need(contract.limits.data_encoded_allocation_per_window+contract.limits.index_encoded_allocation_per_window+contract.limits.delivery_encoded_allocation_per_window===4194304,"all encoded allocations total original4MiB");
 need(same(Object.keys(contract.complete_fixed_ZIP_members).sort(),contract.ZIP_members.slice().sort())&&contract.ZIP_members.length===11,"every original ZIP member has a whole independently known identity");
 need(Object.values(contract.complete_fixed_ZIP_members).reduce((n,p)=>n+p.bytes,0)<=contract.limits.maximum_expanded_ZIP_total_bytes,"whole original ZIP expansion fits unchanged configured cap");
 const archive=input.complete_original_sources["archive_reader.py"],D=input.complete_original_sources["original_download.py"],Z=input.complete_original_sources["original_zip.py"];
 for(const name of ["rows_and_extent","consume_tar"])need(archive.includes("def "+name+"("),"unchanged complete TAR API "+name);
 need(definition(source("receive.py"),"official")===definition(input.complete_parent_metadata_driver,"official"),"whole original official tuple and complete job/artifact predicates unchanged");
 need(D.includes("def download(contract, token, destination):")&&D.includes("def binary_chunks(member, raw, role):")&&D.includes("def api_json(contract, suffix, token, destination):"),"actual unchanged download, chunk and official signatures");
 const oldGuard='    need(type(raw) is bytes and len(raw) >= 22, "whole ordinary ZIP byte string")',newGuard='    need(isinstance(raw, mmap.mmap) and len(raw) >= 22, "whole fixed read-only memory-mapped ZIP extent")';
 need(source("zip_directory.py")==="import mmap\n"+Z.replace(oldGuard,newGuard)&&Z.split(oldGuard).length===2,"original ZIP full directory logic changed only input representation");
 includes("stream_archive.py",["rows, geometry = Z.zip_directory(mapped, names, maximum_expanded)","mmap.ACCESS_READ",'row["expanded"] == known[row["name"]]["bytes"]',"decoder.decompress(piece, min(IO, row[\"expanded\"] - count + 1))","zlib.decompressobj(31)","A.rows_and_extent(archive, count)","A.consume_tar(source, archive, count, selected, output)","os.chmod(target, rowmap[name][\"mode\"])","digest_file(target, expected, MAX_TAR)","whole_selected_bytes_in_memory=False"]);
 includes("transport.py",["DATA_RAW_ALLOCATION = MAX_SELECTED - 2 * RAW_PART",'current["raw_part_bytes"] + len(payload) > DATA_RAW_ALLOCATION','current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) > DATA_RAW_ALLOCATION',"MAX_FILES - 2","index_encoded + DELIVERY_ALLOCATION <= MAX_ENCODED",'window["raw_part_bytes"] + len(index_raw) + RAW_PART <= MAX_SELECTED','window["complete_file_bytes_referenced"] + len(index_raw) + RAW_PART <= MAX_SELECTED',"S.sync(output)","complete_whole_hashes_and_EOF_independently_verified=True","complete_file_records=file_records"]);
 includes("delivery.py",["manifest[\"complete_source_lock\"] == S.identity(lock_raw)","before_official[\"fixed_binding\"] == after_official[\"fixed_binding\"]","manifest[\"whole_data_plan\"] == collection[\"whole_data_plan\"]","complete_raw <= T.MAX_SELECTED and complete_references <= T.MAX_SELECTED","complete_files <= T.MAX_FILES","decoder.decompress(compressed, T.RAW_PART + 1)","decoder.eof and not decoder.unused_data","type(row[\"text_offset\"]) is int","complete_raw_bytes_including_index_and_proof=complete_raw","whole_original_file_completion_requires_all_parts=True","S.digest_file(log_path, window[\"complete_log\"], T.MAX_WINDOW_LOG, validated[\"physical\"])"]);
 includes("receive.py",["S.complete_zip(Z, zip_path, contract[\"zip\"], contract[\"ZIP_members\"]","S.complete_tar(A, manifest, 4467","len(tar[\"selected_complete_originals\"]) == 1071","source_after == source_before","T.prepare_windows(S, D, contract, selection","resource.setrlimit(resource.RLIMIT_AS, (memory, memory))","signal.signal(signal.SIGTERM, signal_stop)","error.add_note(\"Failure preservation also failed: ","total + handoff_pin[\"bytes\"] <= contract[\"limits\"][\"maximum_handoff_bytes\"]","--handoff-artifact-digest"]);
 includes("check.py",["C.inputs(args.source_lock_sha256)","C.original_selection(D, S, T","T.original_allowed(S, selection","assert len(rejected) == 8","original_ZIP_or_TAR_read=False","assert T.DATA_RAW_ALLOCATION + 2 * T.RAW_PART == T.MAX_SELECTED"]);
 for(const name of ["receive.py","stream_archive.py","transport.py","delivery.py","check.py"])need(!/\b(?:subprocess|ctypes|numpy|pickle)\b/.test(source(name)),"new code contains no application/native launcher "+name);
 const lockpin=U.identity(source("source-lock.json")),oldWF=JSON.parse(input.complete_parent_workflow);
 const jobs=[wf.jobs.prepare,wf.jobs.deliver],steps=jobs.flatMap(j=>j.steps);
 need(wf.on.push.branches[0]==="hia/continuation-20261215"&&same(wf.permissions,{contents:"read",actions:"read"}),"read-only fixed branch push trigger");
 need(jobs.length===2&&steps.length===14&&jobs.every(j=>!("env" in j)),"two jobs and14 steps with valid step-only runner environment");
 need(wf.jobs.deliver.needs[0]==="prepare"&&wf.jobs.deliver.strategy.matrix==="${{ fromJSON(needs.prepare.outputs.matrix) }}","only actual measured successful preparation chooses delivery population");
 need(wf.jobs.deliver.strategy["fail-fast"]===false&&wf.jobs.deliver.strategy["max-parallel"]===2,"independent window failure preservation and bounded concurrency");
 let tokenCount=0;
 for(const [ji,job] of jobs.entries()){
  const pre=job.steps[1].run,pinLine=pre.split("\n").find(s=>s.startsWith("PINS=")),pins=JSON.parse(pinLine.slice(5));
  need(Object.keys(pins).length===27,"whole source pin count job"+ji);
  for(const [path,pin] of Object.entries(pins))need(same(U.identity(files[path]),pin),"complete workflow input job"+ji+" "+path);
  const expected=oldWF.jobs.receive.steps[1].run.replace(/^PINS=.*$/m,"PINS="+JSON.stringify(pins)).replace("PASS_COMPLETE_FIXED_NATIVE3908_ORIGINAL48_METADATA_SOURCE_ONLY","PASS_COMPLETE_FIXED1071_STREAMING_SOURCE_ONLY");
  need(expected===pre,"original complete physical/CPython compile admission unchanged job"+ji);
  need(job.steps[0].with.ref==="${{ github.sha }}"&&job.steps[0].with["persist-credentials"]===false,"same exact commit without persisted credential job"+ji);
  for(const s of job.steps){
   if(s.env&&s.env.GH_TOKEN){tokenCount++;need(s.env.GH_TOKEN==="${{ github.token }}"&&s.run.includes("--phase "),"read-only token scoped to actual receiver step");}
   if(s.run&&s.run.includes(NS+"receive.py --"))need(s.run.includes("python3.12 -I -S -B")&&s.run.includes("--source-lock-sha256 "+lockpin.sha256),"exact Python flags and current lock on every receiver phase");
   if(s.run&&s.run.includes(NS+"check.py --"))need(s.run.includes("--source-lock-sha256 "+lockpin.sha256),"source check exact current lock");
  }
 }
 need(tokenCount===2,"only preparation and delivery have API token");
 const p=wf.jobs.prepare.steps,d=wf.jobs.deliver.steps;
 need(p[5].if==="always() && steps.source.outcome == 'success' && steps.prepare.outcome != 'skipped'"&&p[6].if==="always()","complete or partial handoff and failure evidence both attempted");
 need(d[3].with["artifact-ids"]==="${{ needs.prepare.outputs.artifact_id }}"&&d[3].with["merge-multiple"]===true&&d[3].uses==="actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093","verified exact-ID action API restores the flat handoff root");
 need(d[5].if==="always() && steps.deliver.outcome == 'failure'"&&d[6].if==="always()","failed delivery metadata and all attempted outputs retained");
 for(const key of ["matrix","plan_sha","collection_sha","handoff_sha","window_count"])need(wf.jobs.prepare.outputs[key]==="${{ steps.prepare.outputs."+key+" }}","actual prepare output "+key);
 need(wf.jobs.prepare.outputs.artifact_id==="${{ steps.handoff.outputs.artifact-id }}"&&wf.jobs.prepare.outputs.artifact_digest==="${{ steps.handoff.outputs.artifact-digest }}","actual same-run handoff ID and digest outputs");
 need(boundary.report.all_changes_inverted===true&&boundary.report.source_edits===21,"complete finite21-edit refinement ledger retained");
 for(const r of boundary.complete_changes){let back=r.complete_after;for(const e of r.complete_edits.slice().reverse()){need(back.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse coordinate "+r.ordinal);back=back.slice(0,e.offset)+e.before+back.slice(e.offset+e.after.length);}need(back===r.complete_before&&same(U.identity(back),r.before_identity),"whole boundary inverse "+r.ordinal);}
 return{schema:"heptatorch.main3908.original48.fixed1071-finite-source-interface-review.v1",status:"PASS_FINITE_FIXED1071_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_specific_metadata_refusals:refusals,complete_production:result.report.complete_production,production_files:28,workflow_jobs:2,workflow_steps:14,full_originals:1071,original_bytes:231463063,parts:1301,priority_case_files:672,exact_original_oversize_members:large.map(r=>({path:r.path,identity:r.identity,mode:r.mode})),actual_window_count:null,CPython_executed:false,original_ZIP_or_TAR_read:false,application_or_native_executed:false,all1071_original_payload_bytes_received:false,source_only:true};
}