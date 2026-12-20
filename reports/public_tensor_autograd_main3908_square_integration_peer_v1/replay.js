async function replaySquare28IntegrationIndependent(packet,readBlobRaw){
"use strict";
const checks=[],reads=[],bank={},declared=[];
function need(v,m){if(!v)throw Error("Square28 independent fresh: "+m);checks.push(m);}
const boot=packet.identity,bootRaw=await readBlobRaw(boot);
need(typeof bootRaw==="string","complete immutable identity source");
const U=new Function(bootRaw)();
need(U.identity(bootRaw).bytes===boot.bytes&&U.identity(bootRaw).sha256===boot.sha256,"whole fixed identity bootstrap");
bank[boot.blob_sha]=bootRaw;reads.push({ordinal:reads.length,role:"bootstrap_identity",pin:boot});
let git=null;
async function getOne(p,role){
 need(p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2000000&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256),"bounded explicit source pin "+role);
 if(Object.prototype.hasOwnProperty.call(bank,p.blob_sha)){const raw=bank[p.blob_sha],d=U.identity(raw);need(d.bytes===p.bytes&&d.sha256===p.sha256,"cached complete source "+role);return raw;}
 const raw=await readBlobRaw(p),d=U.identity(raw);
 need(typeof raw==="string"&&d.bytes===p.bytes&&d.sha256===p.sha256&&(!git||git(raw)===p.blob_sha),"whole immutable source "+role);
 bank[p.blob_sha]=raw;reads.push({ordinal:reads.length,role,pin:p});return raw;
}
const utf=await getOne(packet.utf8,"utf8"),T=new Function(utf+";return createStrictUtf8();")();
const gs=await getOne(packet.git,"git"),G=new Function("return ("+gs+");")()(T);git=s=>G.gitBlob(T.encode(s));
for(const [sha,raw]of Object.entries(bank))need(git(raw)===sha,"early bootstrap complete Git "+sha);
const inputRaw=await getOne(packet.input,"complete_independent_input"),input=JSON.parse(inputRaw);
need(input.schema==="heptatorch.public.tensor-main3908.square-independent-input.v1"&&input.scope.source_only===true&&!input.scope.original_logs_or_payloads_allowed&&!input.scope.START_or_refs_allowed,"exact SOURCE-only independent input");
const rows=[...input.complete_sources,{role:"independent_reviewer",...packet.reviewer},{role:"independent_expected_result",...packet.expected_result}];
const todo=[...new Map(rows.map(p=>[p.blob_sha,p])).values()].filter(p=>!Object.prototype.hasOwnProperty.call(bank,p.blob_sha));
for(let offset=0;offset<todo.length;offset+=8){
 const batch=todo.slice(offset,offset+8);
 for(const p of batch)need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2000000&&/^[a-f0-9]{40}$/.test(p.blob_sha),"no large whole GET or undeclared actual "+p.role);
 const settled=await Promise.allSettled(batch.map(p=>readBlobRaw(p)));
 for(let i=0;i<settled.length;i++){
  const p=batch[i],r=settled[i];
  need(r.status==="fulfilled","complete read settled in fixed ordinal "+p.role);
  const raw=r.value,d=U.identity(raw);
  need(typeof raw==="string"&&d.bytes===p.bytes&&d.sha256===p.sha256&&git(raw)===p.blob_sha,"full bytes and both hashes "+p.role);
  bank[p.blob_sha]=raw;reads.push({ordinal:reads.length,role:p.role,pin:p});
 }
}
const assembled=[];
for(const a of input.assembly_instructions){
 const manifest=JSON.parse(bank[a.manifest.blob_sha]),parts=manifest.parts??manifest.complete_parts;
 need(parts.length===a.parts&&manifest.whole.blob_sha===a.whole.blob_sha&&manifest.whole.bytes===a.whole.bytes&&manifest.whole.sha256===a.whole.sha256,"fixed whole source assembly "+a.role);
 let char=0,bytes=0;
 const raw=parts.map((p,i)=>{
  need(p.ordinal===i&&typeof bank[p.blob_sha]==="string","complete ordered stored source part "+a.role+" "+i);
  const s=bank[p.blob_sha],d=U.identity(s);
  need(d.bytes===p.bytes&&d.sha256===p.sha256&&git(s)===p.blob_sha,"exact whole source part "+a.role+" "+i);
  if("byte_offset"in p)need(p.byte_offset===bytes,"contiguous source bytes "+a.role+" "+i);
  if("character_offset"in p)need(p.character_offset===char,"contiguous source characters "+a.role+" "+i);
  if("start"in p)need(p.start===bytes,"component source start "+a.role+" "+i);
  bytes+=p.bytes;char+=s.length;
  if("character_end"in p)need(p.character_end===char,"complete source character end "+a.role+" "+i);
  if("end"in p)need(p.end===bytes,"component source end "+a.role+" "+i);
  return s;
 }).join("");
 const d=U.identity(raw);
 need(d.bytes===a.whole.bytes&&d.sha256===a.whole.sha256&&git(raw)===a.whole.blob_sha,"complete assembled source bytes SHA Git "+a.role);
 if("whole_characters"in manifest)need(raw.length===manifest.whole_characters,"whole source character population "+a.role);
 bank[a.whole.blob_sha]=raw;assembled.push({role:a.role,whole:a.whole,parts:parts.length,direct_whole_GET:false});
}
const reviewer=new Function(bank[packet.reviewer.blob_sha]+";return reviewSquare28IntegrationIndependent;")();
const result=await reviewer(input,bank),raw=JSON.stringify(result,null,2)+"\n";
need(raw===bank[packet.expected_result.blob_sha],"entire independent SOURCE result byte equal");
return {schema:"heptatorch.public.tensor-main3908.square-integration-independent-fresh.v1",status:"PASS_FRESH_COMPLETE_INDEPENDENT_SOURCE_ONLY",checks:checks.length,complete_checks:checks,independent_source_checks:result.checks,complete_result_identity:{blob_sha:git(raw),...U.identity(raw)},entire_result_byte_equal:true,whole_source_reads:reads.length,whole_source_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_read_roster:reads,complete_assemblies:assembled,author_suites_reexecuted:false,component_math_reexecuted:false,Python_native_Torch_executed:false,actual_log_or_payload_reads:0,START_or_refs:false};
}
