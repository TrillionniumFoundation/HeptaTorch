async function controlOriginal597XZ(reader,U,Codec,Utf8) {
"use strict";
const checks=[],cases=[];function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw new Error(label);}
function le32(v){return[v&255,(v>>>8)&255,(v>>>16)&255,(v>>>24)&255];}
function vint(v){const out=[];do{let b=v%128;v=Math.floor(v/128);if(v)b|=128;out.push(b);}while(v);return out;}
function crc64(bytes){let c=0xffffffffffffffffn;const poly=0xc96c5795d7870f42n;for(const x of bytes){c^=BigInt(x);for(let i=0;i<8;i++)c=(c&1n)?((c>>1n)^poly):(c>>1n);}c^=0xffffffffffffffffn;return Array.from({length:8},(_,i)=>Number((c>>BigInt(8*i))&255n));}
const raw="NON_NATIVE fixture: 123456789\n",b=Utf8.encode(raw);
const header=[253,55,122,88,90,0,0,4,...le32(Codec.crc32(Uint8Array.from([0,4])))];
const bh=[2,0,33,1,0,0,0,0];bh.push(...le32(Codec.crc32(Uint8Array.from(bh))));
const compressed=[1,((b.length-1)>>>8)&255,(b.length-1)&255,...b,0],unpadded=bh.length+compressed.length+8;
const block=[...bh,...compressed];while(block.length%4)block.push(0);block.push(...crc64(b));
const index=[0,1,...vint(unpadded),...vint(b.length)];while(index.length%4)index.push(0);index.push(...le32(Codec.crc32(Uint8Array.from(index))));
const tail=[...le32(index.length/4-1),0,4],footer=[...le32(Codec.crc32(Uint8Array.from(tail))),...tail,89,90],fixture=Uint8Array.from([...header,...block,...index,...footer]);
need(crc64(Utf8.encode("123456789")).map(n=>n.toString(16).padStart(2,"0")).join("")==="fa3919dfbbc95d99","independent CRC64/XZ known vector");
const positive=await reader.decode(fixture,{compressed:U.identity(fixture),raw:U.identity(b)});
need(positive.raw===raw,"complete original fixture text");need(positive.receipt.complete_decoder_calls.at(-1).status===1,"real asm XZ STREAM_END");need(positive.receipt.structure.records.length===1&&positive.receipt.session_released,"complete CRC64 block and release");
cases.push({name:"NON_NATIVE complete synthetic XZ",status:"PASS",complete_result:positive});
const variants=[
 ["header CRC",v=>{v[8]^=1;},"inspect"],
 ["footer CRC",v=>{v[v.length-12]^=1;},"inspect"],
 ["index CRC",v=>{v[v.length-16]^=1;},"inspect"],
 ["bad block CRC64",v=>{v[12+block.length-1]^=1;},"decode"],
 ["changed literal input",v=>{v[12+bh.length+3]^=1;},"decode"],
 ["truncated footer",v=>v.slice(0,-1),"inspect"],
 ["trailing stream bytes",v=>Uint8Array.from([...v,0,0,0,0]),"inspect"],
 ["wrong uncompressed population",v=>v,"expected"],
 ["oversized dictionary",v=>{v[16]=39;v.set(le32(Codec.crc32(v.subarray(12,20))),20);},"inspect"]
];
for(const[name,mutate,mode]of variants){
 let v=fixture.slice();const changed=mutate(v);if(changed instanceof Uint8Array)v=changed;
 let error=null;try{if(mode==="decode")await reader.decode(v,{compressed:U.identity(v),raw:U.identity(b)});else reader.inspect(v,b.length+(mode==="expected"?1:0));}catch(e){error={name:e?.name,message:e?.message,stack:e?.stack};}
 need(error!==null,"reject "+name);if(mode==="decode")need(error.message==="original XZ decoder status 7","unchanged asm validates "+name);
 cases.push({name:"NON_NATIVE "+name,status:"EXPECTED_REJECTION",complete_error:error,input_identity:U.identity(v)});
}
return {schema:"heptatorch.original597.xz.non-native-controls.v1",status:"PASS",checks,cases,fixture_bytes:Array.from(fixture),fixture_identity:U.identity(fixture),original_report_inputs:0,native_calls:0,Torch_calls:0,tool_calls:0};
}
