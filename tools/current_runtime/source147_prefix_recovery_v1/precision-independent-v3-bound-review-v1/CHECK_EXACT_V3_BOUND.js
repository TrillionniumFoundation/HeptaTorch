function reviewPrefixV3(inputs,hashes){
"use strict";
const started=Date.now();const need=(v,m)=>{if(!v)throw Error(m);};
const expected={
 before:{bytes:7841,sha256:"e631834f746b6e6c9e2c93e25d7c9b4b463953687a02f44f1b848cc4ddd7910e",git_blob_sha:"f05d98540e57291f6b78bd8faf9d33a494daba66"},
 after:{bytes:7915,sha256:"d91cb80cb1d23ec1eb8261737cd36196f3b4c1cfab838f77ce3b6ec3a17c3ed4",git_blob_sha:"c5b67fb7eb5e7437bc6d9057d67c66102c1a3350"},
 inverse:{bytes:17840,sha256:"e49225d53554639a6c8465cdbe09c80e5c453f4af7cfde3fe4cd1187952030e7",git_blob_sha:"2a4e36a3f0df0929789d25a07a2950b3b9f92809"},
 fixtures:{bytes:5286,sha256:"19e7e956e6f5bc16c09221d9869acdca20636dd15d2a7d06b43297636da1e6b4",git_blob_sha:"3f3365e601982ebd77c4f9eb4a332e2c94ea4912"}
};
const pins={};for(const name of Object.keys(expected)){pins[name]=hashes(inputs[name]);for(const key of Object.keys(expected[name]))need(pins[name][key]===expected[name][key],"complete input "+name+" "+key);}
const inv=JSON.parse(inputs.inverse);need(inv.before.whole_utf8===inputs.before&&inv.after.whole_utf8===inputs.after,"full inverse endpoints");
const old=inv.exact_edit.before,neu=inv.exact_edit.after;
need(inputs.before.split(old).length===2&&inputs.after.split(neu).length===2,"unique exact edit");
need(inputs.before.replace(old,neu)===inputs.after&&inputs.after.replace(neu,old)===inputs.before,"complete forward and reverse");
const guard=' need(z.length<=134217728,"compressed input cap before every bit index");\n';
need(neu===old+"\n"+guard.slice(0,-1),"one compressed-length assertion only");
need(inputs.after.indexOf(guard)<inputs.after.indexOf("const out=new Uint8Array(cap)"),"bound before allocation");
need(inputs.after.indexOf(guard)<inputs.after.indexOf("let pos=0"),"bound before mutable position");
const fixture=JSON.parse(inputs.fixtures);
need(fixture.status==="PASS"&&fixture.positive_cases===10&&fixture.negative_cases===18&&fixture.gzip_byte_prefixes_checked===265&&fixture.tar_byte_prefixes_checked===3072,"original full fixture populations");
need(fixture.whole_native_capsule_CRC_qualified===false&&fixture.native_executed===false&&fixture.local_or_H_process_started===false,"fixture scope");
need(fixture.additional_compressed_input_boundary.actual_oversized_buffer_allocated===false,"no fictional giant input");
need(inv.v3_original_capsule_audit_reexecuted===false,"keep actual original v2 event distinct");
const api=eval("("+inputs.after+")")();
let guardError=null;class HugeLengthOnly extends Uint8Array{get length(){return 134217729;}}
try{api.gzipPrefix(new HugeLengthOnly(0),0);}catch(e){guardError=String(e);}
need(guardError==="Error: compressed input cap before every bit index","actual early guard refusal");
const empty=api.gzipPrefix(new Uint8Array(0),0);
need(empty.output.length===0&&empty.gzip_stream_complete===false&&empty.stop.kind==="incomplete-input","normal empty prefix preserved");
const cap=134217728,maxBits=cap*8,maxPosPlus7=maxBits+7;
need(maxBits===1073741824&&maxPosPlus7<2147483648,"all bounded positions avoid signed alignment overflow");
const endpoints=[0,1,7,8,31,2147483647>>>1,1073741817,1073741824];
const arithmetic=endpoints.map(pos=>({pos,aligned:(pos+7)&~7,mathematical_alignment:Math.ceil(pos/8)*8,index:pos>>>3,mathematical_index:Math.floor(pos/8)}));
for(const r of arithmetic)need(r.aligned===r.mathematical_alignment&&r.index===r.mathematical_index,"alignment and index endpoint");
need(inv.original_input_prefix_bytes===10616832&&inv.original_complete_capsule_bytes===16695296&&inv.decoded_cap_unchanged===92702720,"actual scope fields unchanged");
return {schema:"heptatorch.precision-independent.prefix-reader-v3-exact-bound-review.v1",status:"PASS_EXACT_SINGLE_EDIT_AND_BOUNDED_INDEX_RELATION",elapsed_milliseconds:Date.now()-started,input_pins:pins,full_forward_and_reverse_equal:true,only_change:guard.trim(),bound:{compressed_bytes_max:cap,bit_position_max:maxBits,alignment_temporary_max:maxPosPlus7,signed_int32_positive_limit:2147483647,argument:"Every successful bit read keeps pos in [0, z.length*8], and alignment is evaluated below 2^31. Byte indices from >>>3 agree with nonnegative integer division throughout this bound."},arithmetic_endpoints:arithmetic,actual_guard_refusal:{test:"Zero backing bytes; subclass length getter tests branch order only",error:guardError,oversized_backing_buffer_allocated:false},actual_empty_prefix:{decoded_bytes:empty.decoded_bytes,stop:empty.stop,gzip_stream_complete:empty.gzip_stream_complete},peer_fixture_report_reopened_not_reexecuted:{positive:10,negative:18,gzip_prefixes:265,tar_prefixes:3072},original_actual_v2_capsule_audit_reexecuted:false,original_actual_v2_report_pin:inv.actual_previous_v2_report,decoded_cap_unchanged:92702720,source_only_single_edit_preserves_normal_input_behavior:true,H_or_local_process_started:false,native_executed:false,whole_original_gzip_CRC_qualification:false};
}
