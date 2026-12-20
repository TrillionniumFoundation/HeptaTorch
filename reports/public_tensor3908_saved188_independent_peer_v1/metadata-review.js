function reviewTensor3908Saved188Metadata(input,raws,U,T,G,P){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("saved188 independent metadata: "+s);checks.push(s);};
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
const id=p=>({bytes:p.bytes,sha256:p.sha256}),pin=p=>({blob_sha:p.blob_sha,...id(p)}),stats={};
need(input.schema==="heptatorch.public.tensor3908.saved188-independent-metadata-input.v1"&&input.SOURCE_only===true,"SOURCE only");
need(eq(Object.keys(raws).sort(),Object.keys(input.sources).sort()),"entire exact declared inputs");
for(const[k,p]of Object.entries(input.sources))need(typeof raws[k]==="string"&&eq(U.identity(raws[k]),id(p))&&G(raws[k])===p.blob_sha,"whole immutable source "+k);
function data(k){const r=P(raws[k]);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"lossless entire metadata "+k);stats[k]=r.stats;return r.value;}
const author=data("author_input"),p=data("profile"),plan=data("complete_plan"),c=data("producer/contract.json"),parent=data("producer/original-contract.json"),lock=data("producer/source-lock.json"),z=data("saved/directory"),j=data("saved/join_result"),jr=data("saved/join_ready");
const ws=[0,1].map(w=>({b:data("saved/window"+w+"_binding"),r:data("saved/window"+w+"_receipt"),t:data("saved/window"+w+"_terminal")}));
need(eq(author.original_required_order,p.required_input_order)&&eq(author.original_required_inputs,p.required_inputs)&&p.required_input_order.length===30,"full thirty original dependency roles");
for(const k of p.required_input_order)need(eq(pin(input.sources[k]),p.required_inputs[k]),"original dependency pin "+k);
for(const k of ["profile","bindings","receive","loader"])need(eq(input.sources[k],author.current_modules[k]),"original four-source candidate "+k);
need(eq(plan.fixed_profile,pin(input.sources.profile))&&eq(plan.complete_input_order,p.required_input_order)&&eq(plan.complete_input_pins,p.required_inputs),"full plan source closure");
need(p.status==="SOURCE_ONLY_SAVED_BYTES_AWAIT_ROOT_GO"&&p.Root_GO===null&&p.Root_START===null&&plan.status==="SOURCE_ONLY_NO_MEMBERS_DECODED","explicit pending source scope");
need(eq(p.fixed_publications,plan.fixed_publications)&&p.fixed_publications.eight_part_join==="7dd4ade3634bd265e437dacc4d7ccd58bd0d3839"&&p.fixed_publications.two_windows==="180ea0bd7fdbeead31a3bc9c7365d4726710c7bc","actual saved metadata publications");
need(eq(p.fixed_original_receiver,c.original)&&eq(p.fixed_original_ZIP,c.zip)&&eq(plan.whole_ZIP,c.zip)&&c.original.run_id===50570877795&&c.original.run_conclusion==="failure"&&c.artifact_id===17347049206,"original failed receiver remains failed");
need(eq(c.zip,{bytes:4757234,sha256:"4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"}),"whole original ZIP identity");
need(eq(p.original_producer_limits,c.limits)&&eq(c.limits,parent.limits)&&c.limits.maximum_encoded_characters===4194304&&c.limits.maximum_selected_member_bytes===16777216&&c.limits.maximum_selected_total_bytes===67108864,"entire unchanged original limits");
need(eq(p.bounds,{maximum_entries:188,maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,raw_storage_part_bytes:675000,maximum_base64_text_bytes:900000,maximum_member_index_bytes:1048576,maximum_metadata_text_bytes:16777216}),"exact new storage caps");
need(eq(plan.ZIP_profile,{whole:c.zip,expected_entry_count:188,limits:{maximum_entries:188,maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,allowed_opaque_extra_ids:[],allow_directory_entries:false}}),"original ZIP reader profile");
need(jr.status==="PASS_COMPLETE_ORIGINAL_ZIP_BYTES_FROM_TWO_WINDOWS_ONLY"&&j.status===jr.status&&eq(pin(jr.complete_result),p.required_inputs["saved/join_result"])&&eq(j.whole_ZIP,c.zip)&&eq(jr.whole_ZIP,c.zip)&&j.complete_parts.length===8&&jr.complete_parts===8,"entire published original eight-part join");
need(j.producer_run===50582945112&&j.producer_head==="82683624aa7a56ddc1a3e6b73cb0437d64e15f7c"&&eq(j.terminals,jr.complete_terminals)&&eq(j.complete_window_receipts,jr.complete_window_receipts),"actual window provenance");
for(const v of [j,jr])for(const k of ["original_failure_reclassified","public_tensor_qualified","ZIP_members_decoded","actual_native_or_Torch_executed","original_streams_reinflated"])need(v[k]===false,"saved join false "+k);
need(z.member_count===188&&eq(z.ZIP,c.zip)&&eq(plan.original_geometry,z.geometry)&&Object.keys(z.complete_members).length===188,"whole saved directory");
const old=ws[0].b.complete_original_inventory,sel=ws[0].b.complete_original_bindings.complete_original_selected_rows;
for(let w=0;w<2;w++){const {b,r,t}=ws[w];
need(eq(pin(j.terminals[w]),p.required_inputs["saved/window"+w+"_terminal"])&&eq(pin(j.complete_window_receipts[w]),p.required_inputs["saved/window"+w+"_receipt"])&&eq(pin(t.complete_window_receipt),p.required_inputs["saved/window"+w+"_receipt"])&&eq(pin(r.complete_original_bindings),p.required_inputs["saved/window"+w+"_binding"]),"full window metadata pins "+w);
need(t.status==="PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY"&&r.status===t.status&&t.window===w&&r.window===w&&t.producer_run===j.producer_run&&r.producer_run===j.producer_run&&t.producer_head===j.producer_head&&r.producer_head===j.producer_head,"full window lineage "+w);
need(r.complete_file_count===19&&r.complete_whole_files.length===19&&r.complete_ZIP_binary_parts.length===4&&r.complete_encoded_characters_including_inventory<=4194304&&r.complete_raw_bytes_including_inventory<=67108864,"prior nineteen files and original window caps "+w);
need(eq(b.complete_ZIP_readback,z)&&eq(b.complete_original_inventory,old)&&eq(b.complete_original_bindings.complete_original_selected_rows,sel),"entire directory/inventory/selected rows "+w);
need(eq(b.complete_source_custody.complete_source_lock,id(p.required_inputs["producer/source-lock.json"]))&&eq(Object.keys(b.complete_source_custody.complete_sources).sort(),Object.keys(lock.files).sort()),"whole historical custody keyset "+w);
for(const[k,f]of Object.entries(lock.files))need(eq(b.complete_source_custody.complete_sources[k].identity,f),"entire historical source "+w+"/"+k);
for(const k of ["original_failure_reclassified","public_tensor_qualified","host_ZIP_members_decoded"])need(t[k]===false&&r[k]===false,"prior false scope "+w+"/"+k);
need(r.actual_native_or_Torch_executed===false&&t.native_or_Torch_executed===false&&r.original_global_export_passed===false,"window is byte-only "+w);
}

need(old.files.length===175&&old.file_count===175&&sel.length===158&&parent.original_public_cli_copy.complete_selected_identities.length===158,"complete original populations");
const invMap=new Map(old.files.map(r=>[c.receipt_prefix+r.path,r])),selMap=new Map(sel.map((r,i)=>[c.receipt_prefix+r.stored_path,{r,i}])),names=new Set();
let total=0,parts=0,b64=0,empty=0,max=0,selectedBytes=0,inventoryCount=0,selectedCount=0,metadataCount=0,opaqueCount=0,exactPhysical=0;
const memberRows=[],physicalKeys=["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"].sort();
function phys(v,bytes,label){function integer(x){if(Number.isSafeInteger(x))return true;const yes=x&&typeof x==="object"&&eq(Object.keys(x),["exact_integer"])&&typeof x.exact_integer==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(x.exact_integer);if(yes)exactPhysical++;return !!yes;}need(eq(Object.keys(v).sort(),physicalKeys)&&Object.values(v).every(integer)&&v.st_size===bytes&&v.st_nlink===1&&(v.st_mode&61440)===32768,"seven exact physical fields "+label);}
for(let n=0;n<plan.complete_original_members.length;n++){
 const m=plan.complete_original_members[n],o=z.complete_members[m.name],inv=invMap.get(m.name)||null,s=selMap.get(m.name)||null,q=m.complete_producer_ZIP_metadata;
 need(m.ordinal===n&&!names.has(m.name)&&m.name.split("/").every(x=>x&&x!=="."&&x!=="..")&&!m.name.startsWith("/")&&!m.name.includes("\\")&&o&&eq(m.expected_identity,o.identity)&&eq(q,o.original_ZIP_metadata),"complete original name/identity/ZIP row "+n);names.add(m.name);
 need(eq(m.complete_original_inventory_row,inv)&&eq(m.complete_selected_original_row,s?s.r:null),"entire original inventory and selected row "+n);
 const role=s?"selected-original":m.name.startsWith(c.receipt_prefix)?"receipt-metadata":"opaque-control-file";
 need(m.role===role&&m.storage_parts.length===Math.max(1,Math.ceil(m.expected_identity.bytes/675000)),"role and part census "+n);
 const hex=Array.from(T.encode(m.name),v=>v.toString(16).padStart(2,"0")).join("");
 need(m.name_hex===hex&&q.name===m.name&&q.central_index===n&&q.method===8&&q.flags===8&&q.made===813&&q.needed===20&&q.expanded===m.expected_identity.bytes&&q.mode===33188&&q.descriptor_bytes===16&&q.local_extra===""&&q.central_extra===""&&q.central_comment==="","actual supported full ZIP format "+n);
 need(q.data_start===q.local+30+T.encode(m.name).length&&q.data_end===q.data_start+q.compressed&&q.complete_local_extent===q.data_end+16-q.local&&q.central_bytes===46+T.encode(m.name).length,"all source directory coordinates "+n);
 let end=0;for(let k=0;k<m.storage_parts.length;k++){const v=m.storage_parts[k],e=Math.min((k+1)*675000,m.expected_identity.bytes),raw=inv?inv.complete_parts[k].raw_identity:m.storage_parts.length===1?m.expected_identity:null;
  need(v.index===k&&v.start===end&&v.start===k*675000&&v.end===e&&e-v.start<=675000&&v.canonical_base64_bytes===4*Math.ceil((e-v.start)/3)&&v.canonical_base64_bytes<=900000&&eq(v.raw_identity,raw),"bounded entire storage interval "+n+"/"+k);end=e;parts++;b64+=v.canonical_base64_bytes;
 }
 need(end===m.expected_identity.bytes&&end<=16777216,"complete member EOF and limit "+n);
 if(inv){inventoryCount++;phys(inv.current_physical,end,"inventory"+inv.ordinal);}
 if(s){selectedCount++;selectedBytes+=s.r.identity.bytes;phys(s.r.new_extracted_physical,s.r.identity.bytes,"selected"+s.i);const original=parent.original_public_cli_copy.complete_selected_identities[s.i];need(s.r.original_path===original.path&&eq(s.r.identity,id(original))&&s.r.complete_original_manifest_row.path===original.path&&s.r.complete_original_manifest_row.size===original.bytes&&s.r.complete_original_manifest_row.sha256===original.sha256,"complete selected source/manifest association "+s.i);}
 if(role==="receipt-metadata")metadataCount++;if(role==="opaque-control-file")opaqueCount++;
 if(end===0){empty++;need(m.storage_parts.length===1&&m.storage_parts[0].start===0&&m.storage_parts[0].end===0&&m.storage_parts[0].canonical_base64_bytes===0&&eq(m.expected_identity,U.identity(new Uint8Array(0))),"entire empty original represented "+n);}
 total+=end;max=Math.max(max,end);memberRows.push({ordinal:n,name:m.name,role,bytes:end,parts:m.storage_parts.length});
}
need(eq([...names].sort(),c.complete_expected_ZIP_names.slice().sort())&&names.size===188,"all original names, no omission");
const census={member_count:names.size,total_bytes:total,storage_part_references:parts,empty_members:empty,original_inventory:inventoryCount,selected_files:selectedCount,selected_bytes:selectedBytes,canonical_base64_bytes:b64,largest_member_bytes:max};
need(eq(census,p.expected_census)&&eq(census,plan.census)&&eq(census,{member_count:188,total_bytes:51917423,storage_part_references:242,empty_members:25,original_inventory:175,selected_files:158,selected_bytes:33880354,canonical_base64_bytes:69223472,largest_member_bytes:16446169}),"independent exact full188/175/158/242 totals");
need(total<=67108864&&metadataCount===18&&opaqueCount===12,"all populations remain within total cap");
let localEnd=0;for(const m of plan.complete_original_members.slice().sort((a,b)=>a.complete_producer_ZIP_metadata.local-b.complete_producer_ZIP_metadata.local)){const q=m.complete_producer_ZIP_metadata;need(q.local===localEnd,"original contiguous local range "+m.ordinal);localEnd+=q.complete_local_extent;}
let central=localEnd;for(const m of plan.complete_original_members){const q=m.complete_producer_ZIP_metadata;need(q.central_offset===central,"original contiguous central range "+m.ordinal);central+=q.central_bytes;}
need(localEnd===z.geometry.central_offset&&central===z.geometry.final_end_record&&central+22===c.zip.bytes&&z.geometry.final_comment_bytes===0,"entire original ZIP geometry EOF");
const all=ws.flatMap(x=>x.r.complete_ZIP_binary_parts),forbidden=[];
need(eq(plan.complete_saved_ZIP_parts,j.complete_parts)&&all.length===8,"complete eight saved ZIP reference rows");
for(let n=0;n<8;n++){const a=all[n],b=j.complete_parts[n],start=n*675000,end=Math.min((n+1)*675000,c.zip.bytes);need(a.index===n&&b.index===n&&a.start===start&&b.start===start&&a.end===end&&b.end===end&&eq(a.raw_identity,b.raw_identity)&&a.raw_identity.bytes===end-start&&eq(pin(a.canonical_base64),pin(b.canonical_base64))&&eq(pin(a.whole_receipt),pin(b.whole_receipt))&&b.canonical_base64.bytes===4*Math.ceil((end-start)/3),"full saved ZIP interval identity "+n);forbidden.push(pin(b.canonical_base64));}
need(forbidden.every(p=>!Object.values(input.sources).some(x=>x.blob_sha===p.blob_sha)),"actual ZIP body pins excluded from all reads");
const fail=plan.original_global_failure;
need(fail.encoded_characters===6276384&&fail.maximum_encoded_characters===4194304&&fail.predicates.encoded===false&&fail.predicates.raw===true&&fail.original_failure_reclassified===false&&6276384>4194304,"original global exporter refusal retained");

const ld=data("loader_derivation"),fix=data("source_correction");
function inverse(x,after,label){let f=x.complete_before;for(let i=0;i<x.edits.length;i++){const e=x.edits[i];need(e.before.length>0&&f.split(e.before).length===2,"unique whole before "+label+"/"+i);f=f.replace(e.before,e.after);}need(f===x.complete_after&&f===after,"entire forward "+label);for(let i=x.edits.length-1;i>=0;i--){const e=x.edits[i];need(f.split(e.after).length===2,"unique whole inverse "+label+"/"+i);f=f.replace(e.after,e.before);}need(f===x.complete_before,"entire reverse "+label);return x.edits.length;}
need(inverse(ld,raws.loader,"loader")===6&&inverse(fix,raws.bindings,"initial binding correction")===1,"all exact original source edits reversed");
const literal=JSON.parse(raws.loader.split("const inputs=")[1].split(";\nconst U=")[0]),expected={profile:input.sources.profile,...p.required_inputs,saved188_bindings:input.sources.bindings,saved188_receive:input.sources.receive,expected_plan:input.sources.complete_plan};
need(eq(literal,expected),"complete loader source input literal");
need(JSON.parse(raws.loader.split("const embeddedIdentity=")[1].split(";\nconst inputs=")[0])===raws.identity,"complete original embedded identity");
const invariants=[
["loader","const received=await Promise.allSettled(names.map(name=>readRaw({...inputs[name]})))","all fixed reads before prepare"],
["loader","if(prepared.planRaw!==raws.expected_plan)","entire generated plan comparison"],
["loader",'if(!request||request.mode==="pending")',"explicit pending path"],
["loader","environment.tools,environment.load,environment.store","explicit actual IO dependency"],
["loader",'zipReader=new Function(raws.zip_reader+";return createFixedReceiptZipReader;")()(codec,UTF8,U)',"actual ZIP factory API"],
["loader","return await Receive({...base,codec,zipReader,streamingSHA256,IO},environment.load,environment.store).execute(request)","single actual call site"],
["receive",'const key="T3908SAVED188:ONCE:"+p.fixed_original_ZIP.sha256',"fixed ZIP guard"],
["receive","need(load(key)===undefined","previous guard blocks"],
["receive",'request.mode==="receive-fixed188-original-members-once"&&!used',"single instance"],
["receive","const structure=zipReader.inspect(zip,plan.ZIP_profile);B.structure(token,structure)","full structure binding"],
["receive","decoded=zipReader.member(zip,structure,ordinal)","same ZIP/structure objects"],
["receive","B.member(token,ordinal,decoded.receipt,bytes)","original expanded identity"],
["receive","Object.freeze({bytes:bytes.length,sha256:U.digest(bytes)})","saved immutable byte identity"],
["receive","eq(U.identity(bytes),before)","whole member hash after awaited IO"],
["receive","whole_member_not_forced_to_UTF8:true,nested_archive_decoded:false,archived_code_executed:false","binary and opaque boundaries"],
["receive",'status:"TERMINAL_CAPTURED_BEFORE_PUBLICATION",complete_terminal_raw:raw',"full terminal capture attempt before remote"],
["zip_reader","admitted=new WeakMap()","exact structure admission ownership"],
["zip_reader","admitted.get(structure)===zip","same original ZIP object"],
["zip_reader","U.digest(compressed)===row.data.identity.sha256","full compressed rehash"],
["zip_reader","result.consumed_bytes===compressed.length","full raw DEFLATE EOF"],
["zip_reader","codec.crc32(bytes)===row.crc32","whole expanded CRC"],
["raw_codec","if(pos!==expected||Math.ceil(bit/8)!==input.length)","no trailing compressed bytes"],
["immutable_io",'status:"CAPTURED_BEFORE_CREATE",label,pin,complete_raw:raw',"complete pending raw capture"],
["immutable_io",'status:"UNKNOWN_CREATE_STOP"',"unknown creation stops"],
["immutable_io",'throw Error("unknown create outcome; exact expected identity requires a read-only probe")',"unknown response not retried"],
["immutable_io","const returned=await read(pin);need(returned===raw","whole create/reuse readback"]
];
for(const[role,needle,label]of invariants)need(raws[role].includes(needle),"actual source API "+label);
need(raws.receive.indexOf("eq(go,expectedGo)&&eq(start,expectedStart)")<raws.receive.indexOf("const zip=new Uint8Array")&&raws.receive.indexOf('store(key,{...base,status:"STARTED"')<raws.receive.indexOf("const zip=new Uint8Array"),"full source-bound authorization and guard before payload");
need((raws.immutable_io.match(/await tools\.mcp__codex_apps__github_create_blob\(/g)||[]).length===1&&(raws.immutable_io.match(/await tools\.mcp__codex_apps__github_fetch_blob\(/g)||[]).length===1&&!raws.immutable_io.includes("github_get_job_logs"),"only fixed immutable blob tool sites");
for(const k of ["nested_archives_opaque","original_physical_records_historical"])need(plan[k]===true,"explicit plan scope "+k);
for(const k of ["actual_member_payloads_read","actual_members_decoded"])need(plan[k]===0,"original actual count remains zero "+k);
need(plan.public_tensor_qualified===false&&plan.actual_native_or_Torch_executed===false&&p.public_tensor_qualified===false,"no runtime qualification");
return {schema:"heptatorch.public.tensor3908.saved188-independent-metadata-review.v1",status:"PASS_FIXED_METADATA_AND_REUSED_ARCHIVE_INTERFACES_ONLY",scope:"Complete SOURCE and saved metadata joins. Initial receive capture blocker is separately preserved and is not approved here.",source_checks:checks.length,complete_checks:checks,complete_input_identities:Object.entries(input.sources).map(([role,p])=>({role,...pin(p)})),complete_census:census,complete_original_member_index:memberRows,historical_physical_exact_integer_fields_seen:exactPhysical,complete_lossless_parse_stats:stats,complete_forbidden_ZIP_payload_pins:forbidden,original_failed_export_preserved:true,author_suite_reexecuted:false,production_prepare_or_loader_called:false,original_job_log_API_calls:0,actual_ZIP_part_reads:0,actual_member_decodes:0,actual_GO_or_START_created:false,production_sources_changed:false,refs_written:false};
}
