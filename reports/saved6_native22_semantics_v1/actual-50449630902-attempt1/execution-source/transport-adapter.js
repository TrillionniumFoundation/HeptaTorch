async function prepareSaved6ActualThreeZIPTransport(spec, readGitRawString, sources, U, onProgress){
"use strict";
const need=(v,l)=>{if(!v)throw Error(l);};
const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const fields=(x,keys,l)=>need(x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),[...keys].sort()),l);
const frozen=v=>{if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))frozen(x);Object.freeze(v);}return v;};
const copy=v=>JSON.parse(JSON.stringify(v));
const id=b=>({bytes:b.length,sha256:U.digest(b)});
const FIXED={
 repository:"TrillionniumFoundation/HeptaTorch",
 application:{run:50449630902,head:"7dfa15c1b3d11448c3221cfacfe5c265e054f6a1",attempt:1},
 original_receipt:{run:50466134902,head:"db4ea7d0f3695ec7448681a309d3b50885901c42",attempt:1,conclusion:"failure"},
 selection:{blob:"4198317d0c4cd267dfa960b312b4dce60ac652ad",bytes:1279365,sha256:"51022b459d68f032f00e31102262b17e326a20bca3f825eef262a966e2a1833c"},
 fixed01_profiles:{blob:"85d9ecbfa39250b7aaed40a222619386a5bfba4a",bytes:1488020,sha256:"799d2474e0443af0d7a91313cd9fbe0afddccde8e84ad9e8185a6f9c9b3941c0"},
 window2_profile:{blob:"b71c7fdd08d13ccc2b3c058b78550c11ce481cec",bytes:427613,sha256:"9cc8509f2d26d5e9262e25f42de94be841b29f1d51f7639fbd788149f186bf26"},
 fixed01_index:{blob:"7a049a316307f3b17677cac5fc7f3ec693398b16",bytes:35542,sha256:"e5459843c04b772572c5b0078b58b0891996bde3bbbcfaf362b546760a06f9d0"},
 window2_collection:{blob:"bd3ac3900896483aae488372b56338b1f4bb4964",bytes:3287,sha256:"38e0d39a8f579b08cd1273517f59e12ed35e8ba1e3b2ad2b2a2032dc69a2e7dc"},
 window2_partitions:[
  {blob:"f4fe608a521a37ee580a459b49c9a67eb49cba2d",bytes:42770,sha256:"8fad9cbe690830c1f597f8c844bca6cf0da4467a32635637cc5b17191ac66968"},
  {blob:"5748f640053635697631d5077aa2957f35276b02",bytes:36279,sha256:"d3ad84365fa76efd8c1a1167489d172650686db605ebdfe6bfa284a9a541fefb"}
 ],
 archives:[
  {window:0,artifact:17301292183,bytes:9209235,sha256:"e334c8daab0c1ca3e920225d0da01c3bf966ae02ec128f4a98bdb3ff1cb01c9c",members:2072,selected:2048,part_count:14},
  {window:1,artifact:17301208625,bytes:7706927,sha256:"027ea34b42f648ac387721b7e0662927a7cafc1fcc702460fd049a71d9f6027b",members:2072,selected:2048,part_count:12},
  {window:2,artifact:17302203729,bytes:34458970,sha256:"94f62cc521b081a9abbb326984053912a0955cd2b9b43bfd57278c3167958d0b",members:789,selected:765,part_count:52}
 ],
 selected_count:4861,selected_bytes:247561021,raw_ZIP_bytes:51375132
};
const SOURCE_PINS={
 utf8:{blob:"0818d7a67e16fccc0c25aef21639e698082bfe11",bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"},
 json:{blob:"851945886d191bd33ef28657c50041462abdf29b",bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"},
 array_sink:{blob:"8f33726081d7f89d2d460f1bdd27c78b0bfe8ee4",bytes:6037,sha256:"9417faee6623bbeef30447eeba26d773987442102ee4768232248bb8e5521e91"},
 codec:{blob:"800a2b7e03c55c2b82a0bf9d1a9fb285af084fdc",bytes:9401,sha256:"a6af879dfd7b1c5ffd27bbc6c3c421d28980f0ebbefb47363adb60f3f38b82b9"},
 zip_reader:{blob:"fc2e124c6722026f6f0bf868fd6c9d0d50b707a3",bytes:15283,sha256:"1d2f67d3913f4212a057e3c31c3f606d321ebe5cacc3899c269ab5c84e67218c"},
 git_identity:{blob:"b571c825e9933f2685f82dd4f7dc8ef97f3e4c90",bytes:1648,sha256:"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"}
};
need(typeof readGitRawString==="function"&&(onProgress===undefined||typeof onProgress==="function"),"whole immutable byte input and optional progress callback");
need(spec&&spec.schema==="heptatorch.saved622.actual-three-ZIP-transport-inputs.v1"&&spec.status==="ALL_THREE_COMPLETE_ACTUAL_HOST_ADMISSIONS_FIXED","complete three prior actual admissions required");
need(same(spec.fixed,FIXED),"all fixed original application/receipt/ZIP/selection identities");
const FIXED_ACTUAL_ADMISSIONS={"fixed01":{"manifest":{"blob":"c9481fa481ef8b3a154c49599d5f5658825eb3e1","bytes":3770,"sha256":"2e2a46dac4a9501b761d920a4f51003622f40d4a1f61692f88676149ba718637"},"identity":{"bytes":18481396,"sha256":"62d01d494f2951a6b3756fad90618e53b7d1ff8223ea680d8cb09cc40c1d2ced"}},"window2":{"manifest":{"blob":"3dc96adb437b2033a1b1b28e5b30034aa55782e3","bytes":1668,"sha256":"1c3ec7ee75c764295f26eb8f6d50fc0dcca66d952716dd4286e9dfec6e5158cf"},"identity":{"bytes":3670454,"sha256":"bbb2237b8088df24ee23eeb1c5f845f1da39dd8950f0470c8939240fe72c8ed4"}}};
need(same(spec.actual_admissions,FIXED_ACTUAL_ADMISSIONS),"both entire exact completed actual admission documents");
fields(sources,Object.keys(SOURCE_PINS),"all exact unchanged transport source helpers");
for(const [k,p]of Object.entries(SOURCE_PINS))need(typeof sources[k]==="string"&&same(U.identity(sources[k]),{bytes:p.bytes,sha256:p.sha256}),"whole unchanged transport helper "+k);
const UTF8=new Function(sources.utf8+"\nreturn createStrictUtf8;")()(),parseJSON=new Function(sources.json)(),sink=new Function(sources.array_sink)();
const factory=raw=>new Function("return ("+raw+");")(),codec=factory(sources.codec)(),Git=factory(sources.git_identity)(UTF8),reader=factory(sources.zip_reader)(codec,UTF8,U);
for(const [k,p]of Object.entries(SOURCE_PINS))need(Git.gitBlob(UTF8.encode(sources[k]))===p.blob,"complete helper Git identity "+k);
const reads=[],buffers=[],structures=[],members=[],selected=new Map(),memberReadCounts=new Map(),logicalReads=[];
async function progress(v){if(onProgress)await onProgress(copy(v));}
function pin(p,l){need(p&&/^[0-9a-f]{40}$/.test(p.blob)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),l);}
async function text(p,l){
 pin(p,l);const raw=await readGitRawString(p.blob);need(typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole immutable text "+l);
 need(Git.gitBlob(UTF8.encode(raw))===p.blob,"whole immutable Git SHA1 "+l);reads.push({role:l,blob:p.blob,bytes:p.bytes,sha256:p.sha256});return raw;
}
async function document(s,l){
 fields(s,["manifest","identity"],l+" complete report locator");pin(s.manifest,l+" manifest");need(Number.isSafeInteger(s.identity.bytes)&&s.identity.bytes>0&&s.identity.bytes<=33554432&&/^[0-9a-f]{64}$/.test(s.identity.sha256),l+" exact complete report identity");
 const manifestRaw=await text(s.manifest,l+" manifest"),m=parseJSON(manifestRaw).value;
 const fixed01=l==="fixed01-actual-complete-host";need(fixed01||l==="window2-actual-complete-host",l+" one exact original report role");
 if(fixed01){
  need(m.schema==="heptatorch.complete-UTF8-result-parts.v1"&&same(m.identity,s.identity)&&m.encoding==="UTF-8"&&m.complete_report_reconstructs_by_ordered_concatenation===true&&m.complete_ASCII_serialization===true&&m.part_bytes_maximum===2500000&&m.parts.length===8,l+" exact original fixed01 report manifest");
 }else{
  need(m.schema==="heptatorch.complete-UTF8-result-parts.v1"&&same(m.whole,s.identity)&&m.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY"&&m.part_count===3&&m.parts.length===3&&m.concatenation==="ordered exact UTF-8 bytes, no inserted separators"&&m.complete_original_members===789&&same(m.original_raw_ZIP,{bytes:34458970,sha256:"94f62cc521b081a9abbb326984053912a0955cd2b9b43bfd57278c3167958d0b"})&&m.actual_Python_executed_here===false&&m.actual_native_executed_here===false&&m.application_semantics_recomputed===false,l+" exact original window2 report manifest");
 }
 const parts=[];let offset=0;
 for(let n=0;n<m.parts.length;n++){
  const r=m.parts[n],maximum=fixed01?2500000:1800000,sourceOffset=fixed01?r.offset:r.byte_offset;
  need(r.index===n&&sourceOffset===offset&&r.bytes>0&&r.bytes<=maximum&&typeof r.path==="string",l+" complete original report part coordinates");
  const raw=await text(r,l+" part"+n);
  if(fixed01)need(raw.length===r.bytes&&/^[\x00-\x7f]*$/.test(raw),l+" original declared ASCII report part");
  else need(UTF8.decode(UTF8.encode(raw))===raw,l+" complete original UTF8 report part");
  parts.push(raw);offset+=r.bytes;
 }
 need(offset===s.identity.bytes,l+" complete concatenated extent");const raw=parts.join("");need(same(U.identity(raw),s.identity),l+" entire original report SHA256");return raw;
}
const selectionRaw=await text(FIXED.selection,"original-selection"),selection=parseJSON(selectionRaw).value;
need(Array.isArray(selection.chosen_files)&&selection.chosen_files.length===4861&&selection.chosen_total_bytes===FIXED.selected_bytes&&new Set(selection.chosen_files.map(r=>r.path)).size===4861,"complete exact original4861 selection");
const profilesRaw=await text(FIXED.fixed01_profiles,"fixed01-profiles"),P01=parseJSON(profilesRaw).value;
const profile2Raw=await text(FIXED.window2_profile,"window2-profile"),P2=parseJSON(profile2Raw).value;
need(P01.profiles.length===2&&P2.profile_id==="window2","same fixed source profiles");
let report01Raw=await document(spec.actual_admissions.fixed01,"fixed01-actual-complete-host"),prior01=[];
let parsed01=sink(report01Raw,{arrayPaths:[["complete_ZIP_member_receipt","complete_windows"]],maximumInputCharacters:spec.actual_admissions.fixed01.identity.bytes,maximumElementCharacters:spec.actual_admissions.fixed01.identity.bytes},(v,c)=>{
 need(same(c.array_path,["complete_ZIP_member_receipt","complete_windows"])&&c.index===prior01.length&&v.window===c.index,"both whole actual fixed01 windows in original order");prior01.push(v);
});
let R01=parsed01.value;report01Raw=null;
need(R01.status==="PASS_COMPLETE_FIXED_RECEIPT_ZIP_BYTES_AND_ORIGINAL_INVENTORIES_ONLY"&&R01.original_members_fully_decoded===4144&&R01.original_ZIP_window_count===2&&R01.original_window2_received===false&&R01.original_failure_reclassified===false&&R01.archived_code_executed===false&&R01.native_executed===false&&prior01.length===2,"fixed01 actual status and preserved missing-window boundary");
need(R01.complete_ZIP_member_receipt.status==="PASS_FIXED_TWO_RECEIPT_ZIPS_COMPLETE_BYTES_ONLY"&&R01.complete_ZIP_member_receipt.decoded_members===4144&&R01.complete_ZIP_member_receipt.decoded_bytes===107722221&&R01.complete_original_inventory_binding_receipt.status==="PASS_COMPLETE_ORIGINAL_RECEIPT_BYTES_AND_INVENTORY_BINDINGS_ONLY","entire actual fixed01 ZIP/inventory acceptance");
let report2Raw=await document(spec.actual_admissions.window2,"window2-actual-complete-host"),prior2members=[];
let parsed2=sink(report2Raw,{arrayPaths:[["complete_ZIP_member_receipt","complete_member_receipts"]],maximumInputCharacters:spec.actual_admissions.window2.identity.bytes,maximumElementCharacters:spec.actual_admissions.window2.identity.bytes},(v,c)=>{
 need(same(c.array_path,["complete_ZIP_member_receipt","complete_member_receipts"])&&c.index===prior2members.length&&v.ordinal===c.index,"every whole actual window2 member in central order");prior2members.push(v);
});
let R2=parsed2.value;report2Raw=null;
need(R2.schema==="heptatorch.fixed-receipt-collection.complete-host-execution.v1"&&R2.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY"&&R2.profile_id==="window2"&&R2.complete_original_member_files===789&&R2.complete_original_raw_ZIP_parts===52&&R2.original_failure_reclassified===false&&R2.archived_code_executed===false&&R2.native_executed===false,"complete original window2 actual admission and retained failure");
need(R2.complete_ZIP_member_receipt.status==="PASS_ALL_FIXED_ORIGINAL_ZIP_AND_MEMBER_BYTES_ONLY"&&R2.complete_ZIP_member_receipt.complete_member_count===789&&R2.complete_ZIP_member_receipt.complete_expanded_bytes===254932806&&prior2members.length===789&&R2.complete_original_inventory_binding_receipt,"actual window2 whole ZIP body and inventory population");
const indexRaw=await text(FIXED.fixed01_index,"fixed01-actual-index"),I01=parseJSON(indexRaw).value;
need(same(I01,R01.complete_actual_index)&&same(R01.complete_Git_transport_receipt.complete_original_index_origin,{blob_sha:FIXED.fixed01_index.blob,bytes:FIXED.fixed01_index.bytes,sha256:FIXED.fixed01_index.sha256}),"complete original fixed01 index agrees with actual admission");
const collectionRaw=await text(FIXED.window2_collection,"window2-actual-collection"),I2=parseJSON(collectionRaw).value;
need(same(I2,R2.complete_actual_collection)&&same(R2.complete_Git_transport_receipt.complete_collection_origin,{blob_sha:FIXED.window2_collection.blob,bytes:FIXED.window2_collection.bytes,sha256:FIXED.window2_collection.sha256}),"complete original window2 collection agrees with actual admission");
const partitions=[];
for(let n=0;n<2;n++){const raw=await text(FIXED.window2_partitions[n],"window2-actual-partition"+n),o=parseJSON(raw).value;need(same(o,R2.complete_original_partition_indexes[n]),"entire window2 partition equals admitted original");const ref=I2.complete_transport_indexes[n];need(ref.blob_sha===FIXED.window2_partitions[n].blob&&same(ref.identity,{bytes:FIXED.window2_partitions[n].bytes,sha256:FIXED.window2_partitions[n].sha256}),"whole collection-to-partition identity");partitions.push(o);}
need(same(partitions[0].complete_receipt,partitions[1].complete_receipt),"both window2 partitions bind one entire original receipt");
const contexts=[I01.current_context,I2.current_context];
need(same(contexts[0],{GITHUB_SHA:"154484f1e51101768edfdd58130bad5062f9cb2b",GITHUB_RUN_ID:"50476093812",GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"relay"}),"fixed actual01 relay context");
need(contexts[1].GITHUB_SHA==="dedd45f2571586f2ad0a0ad367318a161febe1fc"&&contexts[1].GITHUB_RUN_ID==="50480432756"&&contexts[1].GITHUB_RUN_ATTEMPT==="1","fixed actual window2 relay context");
let prior=[...prior01,{window:2,artifact_id:17302203729,whole_ZIP:R2.complete_ZIP_member_receipt.whole_original_ZIP,complete_structure:R2.complete_ZIP_member_receipt.complete_structure,complete_member_receipts:prior2members}];
const partLists=[I01.complete_windows[0].complete_parts,I01.complete_windows[1].complete_parts,partitions[0].complete_receipt.complete_parts];
const payloadLists=[I01.complete_payloads,I01.complete_payloads,partitions.flatMap(r=>r.complete_payloads)];
const profileList=[P01.profiles[0],P01.profiles[1],P2.ZIP_profile],pathLists=[P01.profiles[0].complete_expected_paths,P01.profiles[1].complete_expected_paths,P2.complete_expected_paths];
const knownLists=[P01.profiles[0].complete_fixed_uncompressed_identities,P01.profiles[1].complete_fixed_uncompressed_identities,P2.complete_known_original_member_identities];
let totalZIP=0,totalMember=0;
for(let w=0;w<3;w++){
 const f=FIXED.archives[w],p=profileList[w],h=prior[w],whole={bytes:f.bytes,sha256:f.sha256};
 need(same(p.whole,whole)&&h.window===w&&h.artifact_id===f.artifact&&same(h.whole_ZIP,whole)&&partLists[w].length===f.part_count,"same entire fixed original ZIP "+w);
 const zip=new Uint8Array(f.bytes),payloads=new Map(payloadLists[w].map(r=>[r.name,r]));let offset=0;
 for(let n=0;n<partLists[w].length;n++){
  const r=partLists[w][n],expectedEnd=Math.min(f.bytes,offset+675000),payload=payloads.get(r.payload);
  fields(r,["index","start","end","raw_identity","payload","blob_sha","base64_identity"],"complete raw ZIP part fields");
  need(r.index===n&&r.start===offset&&r.end===expectedEnd&&r.payload==="window-"+w+"/zip-part-"+String(n).padStart(4,"0")+".b64"&&r.raw_identity.bytes===expectedEnd-offset,"all consecutive original binary part coordinates");
  need(payload&&payload.blob_sha===r.blob_sha&&same(payload.identity,r.base64_identity)&&r.base64_identity.bytes===4*Math.ceil(r.raw_identity.bytes/3)&&r.base64_identity.bytes<=900000,"whole canonical base64 part binds exact original payload");
  const raw=await text({blob:r.blob_sha,...r.base64_identity},"window"+w+"/ZIP-part"+n);
  need(raw.length===r.base64_identity.bytes,"ASCII canonical base64 length");const decoded=codec.decodeBase64(raw);need(same(id(decoded),r.raw_identity),"entire original raw ZIP part bytes");
  zip.set(decoded,offset);offset=expectedEnd;
 }
 need(offset===f.bytes&&same(id(zip),whole),"whole fixed original ZIP reconstructed without omission");
 const structure=reader.inspect(zip,p);need(same(structure,h.complete_structure),"fresh entire ZIP directory/headers/EOF equals completed actual admission");
 need(structure.entries.length===f.members&&structure.directories===0&&h.complete_member_receipts.length===f.members&&same(structure.entries.map(e=>e.name).sort(),[...pathLists[w]].sort()),"all and only original member paths "+w);
 const memberMap=new Map();
 for(let n=0;n<f.members;n++){const e=structure.entries[n],r=h.complete_member_receipts[n];need(r.ordinal===n&&r.name===e.name&&!memberMap.has(r.name)&&r.directory===false&&r.expanded.bytes===e.uncompressed_bytes&&/^[0-9a-f]{64}$/.test(r.expanded.sha256),"complete original admitted member receipt "+w+"/"+n);const known=knownLists[w][r.name];if(known)need(same(known,r.expanded),"prebound entire original file "+w+"/"+r.name);memberMap.set(r.name,frozen(copy(r)));}
 buffers.push(zip);structures.push(structure);members.push(memberMap);totalZIP+=zip.length;totalMember+=f.members;
 for(let i=w*2048;i<Math.min((w+1)*2048,selection.chosen_files.length);i++){
  const row=selection.chosen_files[i],name="selected/"+row.path,r=memberMap.get(name);
  need(r&&same(r.expanded,row.identity)&&!selected.has(row.path),"actual selected full-byte receipt and fixed original identity "+row.path);
  selected.set(row.path,frozen({path:row.path,identity:copy(row.identity),window:w,original_ordinal:i,ZIP_ordinal:r.ordinal,member_name:name}));
 }
 await progress({phase:"complete-original-ZIP-reconstructed-and-reinspected",window:w,whole,member_count:f.members,selected_count:f.selected,whole_previous_actual_admission_equal:true,actual_semantics_not_yet_executed:true});
}
need(totalZIP===FIXED.raw_ZIP_bytes&&totalMember===4933&&selected.size===4861,"entire three original ZIP and selected-file populations");
prior01=null;prior2members=null;R01=null;R2=null;prior=null;parsed01=null;parsed2=null;
const available=frozen([...selected.values()].map(r=>({path:r.path,identity:copy(r.identity)})));
const provenance=frozen({schema:"heptatorch.saved622.actual-three-ZIP-random-member-custody.v1",status:"COMPLETE_THREE_ACTUAL_ARCHIVES_RECONSTRUCTED_FOR_PURE_DATA_SEMANTIC_READS",application:FIXED.application,original_receipt:FIXED.original_receipt,complete_prior_actual_admissions:copy(spec.actual_admissions),complete_actual_relay_indexes:{fixed01:FIXED.fixed01_index,window2:FIXED.window2_collection,window2_partitions:FIXED.window2_partitions},complete_original_archives:FIXED.archives,complete_immutable_raw_input_readbacks:reads,complete_original_selected_count:4861,complete_original_selected_bytes:FIXED.selected_bytes,complete_source_helpers:SOURCE_PINS,each_selected_file_still_requires_complete_independent_member_read:true,original_global_count_and_combined_bound_failures_preserved:true,original_single32MiB_transport_passed:false,original_window2_failure_not_reclassified:true,historical_physical_records_not_claimed_current:true,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_semantic_qualification:"PENDING"});
async function readOriginal(path,expected){
 need(typeof path==="string"&&selected.has(path),"only the exact original4861 selected paths are readable");
 const r=selected.get(path);need(same(expected,r.identity),"caller must request exact complete original identity");
 const value=reader.member(buffers[r.window],structures[r.window],r.ZIP_ordinal),receipt=value.receipt,priorMember=members[r.window].get(r.member_name);
 for(const [key,v]of Object.entries(receipt))need(same(v,priorMember[key]),"entire newly read member receipt agrees with completed actual archive "+path+"/"+key);
 need(receipt.name===r.member_name&&same(id(value.bytes),r.identity)&&same(receipt.expanded,r.identity),"complete selected file bytes independently rehashed before semantic reader");
 memberReadCounts.set(path,(memberReadCounts.get(path)||0)+1);
 logicalReads.push({path,identity:copy(r.identity),window:r.window,ZIP_ordinal:r.ZIP_ordinal,read_number:memberReadCounts.get(path)});
 return value.bytes;
}
function finish(){
 for(let w=0;w<3;w++)need(same(id(buffers[w]),{bytes:FIXED.archives[w].bytes,sha256:FIXED.archives[w].sha256}),"entire original ZIP immutable across all semantic reads "+w);
 return{schema:"heptatorch.saved622.actual-three-ZIP-member-read-result.v1",complete_original_files_read:memberReadCounts.size,complete_logical_member_reads:logicalReads,all4861_original_files_read:memberReadCounts.size===4861,all_three_original_ZIP_hashes_unchanged:true,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_semantic_qualification_not_inferred:true};
}
return Object.freeze({available,readOriginal,finish,transportProvenance:provenance});
}
return prepareSaved6ActualThreeZIPTransport;
