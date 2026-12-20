async function checkMain3908Saved672MetadataBoundary(input,source,map,U,parseJSON,decodeBase64,git){
"use strict";
const calls=[],stop=new Error("EXPLICIT_NON_NATIVE_STOP_BEFORE_ANY_ORIGINAL_CASE_PAYLOAD_READ");let decodes=0;
const index=input.complete_original_part_index,whole=input.complete_original_whole_receipt,row=input.complete_file_row;
const originalIndex=parseJSON(index.raw).value,payload=originalIndex.complete_part.complete_canonical_base64_blob;
const io={read:async pin=>{calls.push(pin);if(pin.blob_sha===index.pin.blob_sha)return index.raw;if(pin.blob_sha===whole.pin.blob_sha)return whole.raw;if(pin.blob_sha===payload.blob_sha)throw stop;throw Error("unexpected mock-only pin");}};
const create=new Function(source+";return createMain3908Saved672CaseFiles;")(),reader=create(U,parseJSON,raw=>{decodes++;throw Error("this SOURCE control must never decode original case bytes");},git,map,io);let caught;
try{await reader.readCase(0);}catch(e){caught=e;}
if(caught!==stop||calls.length!==3||calls[0].blob_sha!==row.saved_part_index.blob_sha||calls[1].blob_sha!==row.saved_whole_receipt.blob_sha||calls[2].blob_sha!==payload.blob_sha||reader.restored_member_ordinals().length!==0||reader.read_roster().length!==2||decodes!==0)throw Error("actual saved metadata must reach only the explicit no-payload boundary");
return{schema:"heptatorch.main3908.original48.saved-metadata-boundary-control.v1",status:"PASS_NON_NATIVE_COMPLETE_METADATA_INTERFACE_ONLY",complete_mock_read_calls:calls,complete_bound_metadata:reader.read_roster(),required_next_original_payload:payload,expected_boundary_error:{name:stop.name,message:stop.message},actual_external_IO_calls:0,actual_original_payloads_read:0,actual_base64_or_zlib_decodes:0,complete_original_files_restored:0,native_or_Torch_executed:false,original_metadata_identity_predicates_executed:true};
}
