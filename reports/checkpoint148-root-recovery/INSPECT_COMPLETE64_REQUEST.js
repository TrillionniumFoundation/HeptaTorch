function inspectOriginal64(request,units,limits,pin,gitsha) {
const need=(v,m)=>{if(!v)throw Error(m);};
need(request instanceof Uint8Array&&request.length<=limits.link_bytes,"bounded request");
need(units.length===64&&String.fromCharCode(...request.subarray(0,8))==="HIACGS01","original header");
const d=new DataView(request.buffer,request.byteOffset,request.byteLength);
const word=p=>{need(p+8<=request.length,"whole length");const n=d.getBigUint64(p,true);need(n<=BigInt(Number.MAX_SAFE_INTEGER),"exact integer");return Number(n);};
need(word(8)===64&&word(16)===4&&word(24)===0&&String.fromCharCode(...request.subarray(32,36))==="step","original64 step");
let cursor=36;const rows=[],names=new Set();
for(let i=0;i<64;i++){const e=units[i],off=cursor,n=word(cursor);cursor+=8;
need(!names.has(e.name),"unique unit");names.add(e.name);
need(n===e.object_bytes&&n>=64&&n<=limits.object_bytes&&cursor+n<=request.length,"whole bounded object");
const body=request.subarray(cursor,cursor+n),p=pin(body),v=new DataView(body.buffer,body.byteOffset,body.byteLength);
need(p.bytes===n&&p.sha256===e.object_sha256,"exact original object");
need(body[0]===127&&body[1]===69&&body[2]===76&&body[3]===70&&body[4]===2&&body[5]===1&&v.getUint16(16,true)===1&&v.getUint16(18,true)===62,"ELF64 relocatable x86");
rows.push({index:i,name:e.name,length_word_offset:off,request_body_offset:cursor,...p,computed_git_blob_sha:gitsha(body),original_parent_build_equal:true});cursor+=n;}
need(cursor===request.length,"entire64 request EOF");
return{schema:"heptatorch.original65.all64-objects-from-exact-request.v1",status:"PASS_ALL64_COMPLETE_ORIGINAL_OBJECT_BYTES",objects:rows,object_count:64,object_bytes:rows.reduce((s,r)=>s+r.bytes,0),request_bytes:request.length,native_or_compiler_executed:false,historical_physical_versions_assigned:false};
}