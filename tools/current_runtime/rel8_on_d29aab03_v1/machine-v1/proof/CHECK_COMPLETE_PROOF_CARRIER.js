(function checkCompleteProofCarrier(C,T){
"use strict";
function need(x,m){if(!x)throw Error(m);}
const z=C.b64(T.data_base64),p=C.pin(z);
need(JSON.stringify(p)===JSON.stringify(T.compressed),"entire original compressed identity");
need(z.length>=6&&(z[0]&15)===8&&(z[0]>>>4)<=7&&((z[0]<<8)|z[1])%31===0&&(z[1]&32)===0,"ordinary single zlib header");
const d=C.inflate(z.slice(2,-4),T.decoded.bytes).bytes,dp=C.pin(d);
need(dp.bytes===T.decoded.bytes&&dp.sha256===T.decoded.sha256,"entire original decoded proof");
let a=1,b=0;for(let i=0;i<d.length;i++){a=(a+d[i])%65521;b=(b+a)%65521;}
const got=((b<<16)|a)>>>0,expected=((z[z.length-4]*16777216)+(z[z.length-3]<<16)+(z[z.length-2]<<8)+z[z.length-1])>>>0;
need(got===expected,"whole zlib Adler32");
const o=JSON.parse(C.string(d));
need(Array.isArray(o.units)&&o.units.length===64&&Array.isArray(o.original_processes)&&o.original_processes.length===65,"all original machine and process populations");
need(o.native.bytes===T.image.bytes&&o.native.sha256===T.image.sha256,"actual fresh image identity");
need(o.original_build.bytes===T.build.bytes&&o.original_build.sha256===T.build.sha256,"actual original build identity");
need(o.actual_local65_report.bytes===T.native_report.bytes&&o.actual_local65_report.sha256===T.native_report.sha256,"actual original native report identity");
need(o.all64_call_matrices_recomputed===true&&o.all64_machine_frames_decoded===true&&o.native_executed===false&&o.hard_resource_qualification===false&&o.full_SOURCE_admission===null,"original proof scope");
return{status:"PASS_WHOLE_ORIGINAL_MACHINE_PROOF_CARRIER_AND_ZLIB_INVERSE",compressed:p,decoded:dp,strict_raw_DEFLATE_EOF:true,zlib_Adler32:got.toString(16).padStart(8,"0"),complete_units:o.units.length,complete_original_processes:o.original_processes.length,native_or_machine_rerun:false,original_JSON_reencoded:false};
})