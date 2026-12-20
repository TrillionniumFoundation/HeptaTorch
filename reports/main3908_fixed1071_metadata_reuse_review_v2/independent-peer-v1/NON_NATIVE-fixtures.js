function createNonNativeFixed1071ReuseFixture(U,git,variant){
"use strict";
const objects=new Map(),clone=x=>JSON.parse(JSON.stringify(x)),identity=x=>U.identity(x),pin=raw=>({blob_sha:git(raw),...identity(raw)});
function save(value){const raw=JSON.stringify(value,null,2)+"\n",p=pin(raw);objects.set(p.blob_sha,raw);return p;}
function verified(p){return{...p,complete_remote_readback_verified:true};}
const n=1,start={...pin("NON_NATIVE_SYNTHETIC_START_LOCATOR_NOT_CREATED"),path:"NON_NATIVE/START-locator-only.json"};
const run="NON_NATIVE_SYNTHETIC_METADATA_ONLY";
const official=Object.fromEntries(["run","jobs","artifacts","log"].map(k=>[k,{...pin("NON_NATIVE_OFFICIAL_LOCATOR_ONLY_"+k),path:"NON_NATIVE/official/"+k}]));
const rawIdentity=identity("A"),encoded=verified(pin("QQ=="));
const q=[
{ordinal:0,file_ordinal:0,part_index:0,window:0,start:0,end_exclusive:1},
{ordinal:1,file_ordinal:0,part_index:1,window:n,start:1,end_exclusive:2},
{ordinal:2,file_ordinal:1,part_index:0,window:n,start:0,end_exclusive:1}
].map(r=>({...r,member:"NON_NATIVE/member-"+r.ordinal,role:"NON_NATIVE-complete-byte-part",raw_identity:rawIdentity,compressed_identity:identity("NON_NATIVE-compressed-A"),chunk_count:1}));
const phys=size=>({st_dev:1,st_ino:100+size,st_mode:33188,st_nlink:1,st_size:size,st_mtime_ns:{exact_integer:"9007199254740993"},st_ctime_ns:{exact_integer:"9007199254740993"}});
const files=[
{ordinal:0,kind:"original",path:"NON_NATIVE/original-two-A",complete_identity:identity("AA"),original_mode:420,original_physical:phys(2),case_priority:false,complete_parts:[q[0],q[1]]},
{ordinal:1,kind:"original",path:"NON_NATIVE/original-one-A",complete_identity:rawIdentity,original_mode:420,original_physical:phys(1),case_priority:false,complete_parts:[q[2]]}
];
const window={window:n,complete_part_ordinals:[1,2],file_ordinals:[0,1],raw_part_bytes:2};
const plan={complete_windows:[{window:0,complete_part_ordinals:[0],file_ordinals:[0],raw_part_bytes:1},window],complete_parts:q,complete_files:files};
const planPin=save(plan),planIdentity={bytes:planPin.bytes,sha256:planPin.sha256};
const x=q.map(p=>({...p,complete_original_transport:{member:p.member,role:p.role,complete_identity:p.raw_identity,compressed_identity:p.compressed_identity,chunks:p.chunk_count,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true},complete_canonical_base64_identity:{bytes:encoded.bytes,sha256:encoded.sha256},complete_canonical_base64_blob:encoded}));
const indexPins=x.map(p=>save({complete_part:p,complete_start:start,complete_data_plan:planIdentity,original_run:run,all_original_byte_hashes_and_roundtrip_verified:true,native_or_application_qualified:false}));
const delivery={window:n,every_arbitrary_part_independently_decoded:true,actual_native_or_application_qualified:false,original_ZIP_or_TAR_redecoded:false,original16MiB_global_predicate_passed:false,original_failure_reclassified:false};
const prepared={window:n,complete_window:window,complete_parts:[q[1],q[2]],complete_files:files.map(f=>{const v={...f};delete v.complete_parts;return v;}),original16MiB_global_predicate_passed:false,original_failure_reclassified:false};
const deliveryPin=save(delivery),preparedPin=save(prepared);
const w={window:n,status:"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY",complete_original_delivery_EOF:{complete_data_plan:planIdentity},complete_parts:[x[1],x[2]],complete_delivery_proof:deliveryPin,complete_index:preparedPin};
const wPin=save(w);
const finished=files.map(f=>{
const value={status:"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY",ordinal:f.ordinal,path:f.path,kind:f.kind,complete_original_identity:f.complete_identity,original_physical:f.original_physical,original_mode:f.original_mode,case_priority:f.case_priority,complete_parts:f.complete_parts.map(p=>x[p.ordinal]),whole_file_SHA_and_EOF_verified:true,arbitrary_bytes_not_assumed_UTF8:true,all_unsafe_original_integer_lexemes_preserved_in_original_bytes:true,whole_file_buffer_allocated:false,numerical_semantics_checked:false,native_or_application_qualified:false};
return{ordinal:f.ordinal,path:f.path,kind:f.kind,complete_original_identity:f.complete_identity,complete_receipt:verified(save(value))};
});
const partIndexes=[1,2].map(k=>({ordinal:k,file_ordinal:q[k].file_ordinal,part_index:q[k].part_index,complete_index:verified(indexPins[k])}));
const roles=[
["window-1/complete-delivery.json",deliveryPin,false],
["window-1/complete-index.json",preparedPin,false],
["window-1/complete-original-window.json",wPin,false],
["raw-parts/0001.base64",encoded,true],
["window-1/part-index-0001.json",indexPins[1],false],
["raw-parts/0002.base64",encoded,true],
["window-1/part-index-0002.json",indexPins[2],false],
["whole-files/0000.json",finished[0].complete_receipt,false],
["whole-files/0001.json",finished[1].complete_receipt,false]
];
const events=[];
for(const[label,p,reuse]of roles){events.push({ordinal:events.length,operation:"complete_publish",label,status:reuse?"PASS_REUSED_AFTER_ENTIRE_READBACK":"PASS_ENTIRE_REMOTE_READBACK",identity:{bytes:p.bytes,sha256:p.sha256},expected_git_blob_sha:p.blob_sha,result:verified(p)});events.push({ordinal:events.length,operation:"complete_read",pin:verified(p),status:"PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"});}
const at=events.findIndex(e=>e.operation==="complete_publish"&&e.label==="raw-parts/0001.base64");
if(variant==="unknown-reuse-status")events[at].status="PASS_UNKNOWN_REUSE";
if(variant==="missing-adjacent-read")events.splice(at+1,1);
if(variant==="failed-adjacent-read")events[at+1].status="FAIL_ENTIRE_READ";
if(variant==="wrong-adjacent-read-pin")events[at+1].pin=verified(pin("NON_NATIVE_WRONG_READ_OBJECT"));
if(variant==="preceding-read-is-not-following"){const[e]=events.splice(at+1,1);events.splice(at,0,e);}
for(let k=0;k<events.length;k++)events[k].ordinal=k;
const io={window:n,complete_events:events,all_payload_reads_and_publications_included:true,closing_metadata_publications_follow_this_capture:true},ioPin=save(io);
const t={schema:"NON_NATIVE_SYNTHETIC_TERMINAL_METADATA",window:n,status:"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY",complete_window_result:wPin,complete_payload_IO:ioPin,complete_data_plan:planIdentity,complete_official_originals:official,complete_start:start,original_part_count:2,complete_part_indexes:partIndexes,complete_finished_files:finished,finished_whole_file_count:2,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
const terminalPin=save(t),outerPin=save({complete_result:{...t,complete_terminal:verified(terminalPin)},native_or_Torch_executed:false,numerical_semantics_executed:false});
const allRoles=[...roles,["window-1/complete-payload-IO.json",ioPin,false],["window-1/complete-terminal.json",terminalPin,false]],canonical=new Map();
for(const[label,p,reuse]of allRoles){const state={label,identity:{bytes:p.bytes,sha256:p.sha256},expected_git_blob_sha:p.blob_sha,status:"COMPLETE_LOCATOR_ONLY",result:verified(p),complete_raw_utf8:null};if(reuse)state.reused_after_full_readback=true;canonical.set(p.blob_sha,state);}
const states=[...canonical.values()],shared=states.find(s=>s.expected_git_blob_sha===encoded.blob_sha);
if(variant==="duplicate-canonical-state")states.push(clone(shared));
if(variant==="wrong-last-role")shared.label="raw-parts/0001.base64";
if(variant==="missing-reuse-marker")delete shared.reused_after_full_readback;
if(variant==="false-reuse-marker")shared.reused_after_full_readback=false;
if(variant==="truthy-string-reuse-marker")shared.reused_after_full_readback="NON_NATIVE_NOT_A_BOOLEAN";
if(variant==="wrong-canonical-identity")shared.identity.sha256="0".repeat(64);
if(variant==="present-false-fresh-marker")states.find(s=>s.label==="window-1/complete-delivery.json").reused_after_full_readback=false;
if(variant==="present-null-fresh-marker")states.find(s=>s.label==="window-1/complete-delivery.json").reused_after_full_readback=null;
const packet={schema:"heptatorch.main3908.fixed1071.metadata-publication-input.v1",window:n,original_run:run,publication_prefix:"NON_NATIVE/SYNTHETIC_FIXED1071_REUSE",complete_plan:planPin,complete_terminal:verified(terminalPin),complete_outer:outerPin,complete_official_originals:official,complete_start:start,complete_prior_part_indexes:[{ordinal:0,complete_index:verified(indexPins[0])}],complete_publication_states:states,previous_complete_publication:"NON_NATIVE_NO_PUBLICATION",previous_cumulative_original_files:0,previous_cumulative_original_bytes:0};
return{schema:"NON_NATIVE.synthetic-fixed1071-metadata-fixture.v1",variant,packet,complete_metadata_objects:[...objects].map(([blob_sha,raw])=>({blob_sha,raw})),forbidden_payload_locator:encoded,synthetic_expected:{new_parts:2,finished_files:2,publication_roles:11,payload_roles:9,reused_payload_roles:2,fresh_payload_roles:7,canonical_objects:10},actual_TOOL_calls:0,actual_START_created:false,actual_receiver_or_decoder_calls:0};
}
