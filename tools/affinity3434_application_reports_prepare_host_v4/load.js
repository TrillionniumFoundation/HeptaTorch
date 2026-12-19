async function loadAffinity3434PreparationHost(fetchCompleteBlob) {
"use strict";
const repository="TrillionniumFoundation/HeptaTorch";
const FIXED={
  "identity": {
    "blob": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "factory": {
    "blob": "a9e3b8c2c04608b6c92e5ae060a391f9dd59c1b5",
    "bytes": 52424,
    "sha256": "3154a36536d6b2f26a1beec36ceebebade14fd68f6459fb2cc648c8b59b94d49"
  },
  "inputs": {
    "blob": "2ced3ae7ba07d16b8c1cba3c3d2d90ace02a2f31",
    "bytes": 12476,
    "sha256": "fbca9c336086b35e55c090e1de1afadda63931aae52f5cd651ae2e9b91d29576"
  }
};
if(typeof fetchCompleteBlob!=="function")throw Error("complete immutable blob reader required");
const identityRaw=await fetchCompleteBlob({repository_full_name:repository,blob_sha:FIXED.identity.blob});
if(typeof identityRaw!=="string")throw Error("whole identity source text required");
const U=(function(){

const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};
})();
function exact(raw,ref){if(typeof raw!=="string")throw Error("whole exact source text required");const got=U.identity(raw);if(got.bytes!==ref.bytes||got.sha256!==ref.sha256)throw Error("complete fixed blob identity mismatch");return raw;}
exact(identityRaw,FIXED.identity);
const indexRaw=exact(await fetchCompleteBlob({repository_full_name:repository,blob_sha:FIXED.inputs.blob}),FIXED.inputs);
const index=JSON.parse(indexRaw);
if(index.schema!=="heptatorch.affinity3434.application-report-preparation.host-inputs.v2"||index.file_count!==31||index.files.length!==31)throw Error("complete31 source index");
const inputs={};for(const row of index.files){
 if(Object.prototype.hasOwnProperty.call(inputs,row.path))throw Error("duplicate source path");
 inputs[row.path]=exact(await fetchCompleteBlob({repository_full_name:repository,blob_sha:row.blob}),row);
}
const factoryRaw=exact(await fetchCompleteBlob({repository_full_name:repository,blob_sha:FIXED.factory.blob}),FIXED.factory);
const factory=new Function("return ("+factoryRaw+");")(),host=factory(U.identity),admitted=host.admitSources(inputs);
return {host,admitted,identity:U.identity,complete_sources:inputs,complete_source_index_text:indexRaw,
 complete_read_receipt:{schema:"heptatorch.affinity3434.application-report-preparation.host-loader.v2",
 status:"PASS_ALL_COMPLETE_FIXED_HOST_INPUT_BLOBS",fixed:FIXED,original_source_count:31,total_complete_blob_reads:34,
 actual_receiving_run:50412297854,actual_receiving_head:"61e1452bc2cceec5e10424aed1174f133df48989",actual_receiving_attempt:2,actual_receiving_job:155576342134,
 diagnostic_receive_executed:false,original_report_intervals_received:false,qualification:"HOLD"}};
}
