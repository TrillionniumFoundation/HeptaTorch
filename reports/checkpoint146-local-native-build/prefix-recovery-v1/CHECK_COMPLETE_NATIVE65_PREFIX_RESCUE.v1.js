function(C,U,H,S,input){
"use strict";
const start=Date.now();function need(v,m){if(!v)throw Error(m);}
function git(b){const p=U.bytes("blob "+b.length+"\0"),a=new Uint8Array(p.length+b.length);a.set(p);a.set(b,p.length);return S(a);}
function pin(raw,want,what){const b=U.bytes(raw),p=H(b);need(p.bytes===want.bytes&&p.sha256===want.sha256,what+" bytes/SHA256");if(want.git_blob_sha)need(git(b)===want.git_blob_sha,what+" Git identity");return p;}
const lp={bytes:73715,sha256:"6a4f8796914822485b42e688969f9ccc0a1696d7c648bb1ca50366a5fc4ad7af",git_blob_sha:"7edd3525e8a8a883d1807d70d0abb5f71e339dfc"};
pin(input.ledger_raw,lp,"complete original transport ledger");const L=JSON.parse(input.ledger_raw);
need(L.schema==="heptatorch.local-original65.partial-transport-custody.v1"&&L.status==="PARTIAL108_OF170_EXECUTOR_TRANSPORT_DISCONNECTED","ledger identity");
need(L.completed_parts===108&&L.required_parts===170&&L.fully_Git_read_back_parts.length===108&&L.expected_parts.length===170,"exact transported population");
need(L.expected_complete_capsule.bytes===16695296&&L.expected_complete_capsule.sha256==="2fa457db8283fa49625305c0c9f0537f4b9cd8aea44d41eb8761e6fb3c17f47d","complete capsule identity");
need(L.expected_complete_tar.bytes===92702720&&L.expected_complete_tar.sha256==="d8e0bccc5c5ce35527fa180c0c1e6d8f42ff6953f7182660f6cd945c1a8747e9","complete tar identity");
need(L.expected_manifest.bytes===116250&&L.expected_manifest.sha256==="341d28ba0a6b91af2ff18d164704c2140230866cedc96717bebc08bb108c0d32","manifest identity");
need(L.complete_capsule_Git_custody===false&&L.complete_manifest_Git_custody===false&&L.aggregate_cgroup_admission===false&&L.runtime_qualified===false&&L.native_build_reexecuted_to_replace_missing_evidence===false,"historical qualification boundary");
const seenExpected=new Set();for(let i=0;i<170;i++){const e=L.expected_parts[i];need(e.index===i&&e.offset===i*98304&&Number.isSafeInteger(e.bytes)&&e.bytes>0&&/^[a-f0-9]{64}$/.test(e.sha256)&&!seenExpected.has(e.path),"expected part order/metadata");seenExpected.add(e.path);}
const compressed=new Uint8Array(108*98304),parts=[],seen=new Set();let pos=0;
for(let i=0;i<108;i++){
 const p=L.fully_Git_read_back_parts[i],e=L.expected_parts[i];need(p.bytes===e.bytes&&p.sha256===e.sha256&&p.path.endsWith("/"+String(i).padStart(3,"0")+".json")&&/^[a-f0-9]{40}$/.test(p.sha)&&!seen.has(p.sha),"transport part mapping");seen.add(p.sha);
 const raw=input.read_part(p.sha),rawPin=pin(raw,{bytes:p.bytes,sha256:p.sha256,git_blob_sha:p.sha},"complete transport part "+i),x=JSON.parse(raw);
 need(x.schema==="heptatorch.complete-capsule.transport-part.v1"&&x.index===i&&x.offset===pos&&x.offset===e.offset&&x.eof===false,"transport offset/index/EOF");
 need(x.compressed_capsule.bytes===L.expected_complete_capsule.bytes&&x.compressed_capsule.sha256===L.expected_complete_capsule.sha256,"transport full capsule pin");
 const b=U.b64(x.data_base64),bp=H(b);need(bp.bytes===98304&&bp.bytes===x.chunk.bytes&&bp.sha256===x.chunk.sha256&&x.next_offset===pos+bp.bytes,"complete decoded part");
 compressed.set(b,pos);parts.push({index:i,offset:pos,next_offset:x.next_offset,chunk:bp,raw:{...rawPin,git_blob_sha:p.sha}});pos=x.next_offset;
}
need(pos===compressed.length&&pos<L.expected_complete_capsule.bytes,"strict compressed prefix");
const decoded=C.gzipPrefix(compressed,L.expected_complete_tar.bytes);need(!decoded.gzip_stream_complete&&!decoded.gzip_CRC32_ISIZE_single_stream_EOF_verified&&decoded.stop?.kind==="incomplete-input","prefix must not claim whole gzip qualification");
const tar=C.tarPrefix(decoded.output);need(tar.members.length>0&&tar.members[0].name==="MANIFEST.json"&&tar.members[0].bytes===116250,"first complete original manifest");
const mm=tar.members[0],manifestRaw=U.utf8(decoded.output.subarray(mm.body_offset,mm.body_offset+mm.bytes));pin(manifestRaw,L.expected_manifest,"complete recovered original manifest");
const M=JSON.parse(manifestRaw);need(M.logical_file_count===334&&M.unique_contents===188&&M.logical_bytes===125670508&&M.unique_bytes===92438923,"original manifest population");
for(const k of ["aggregate_cgroup_admission","machine64_gate_admission","runtime_qualified","supervised65_gate_admission"])need(M[k]===false,"manifest preserves unqualified "+k);
need(M.original_versions_are_historical===true&&M.reconstruction_creates_new_physical_entities===true,"historical/new entity distinction");
const byHash=new Map(),paths=new Set();let logicalBytes=0;
for(const f of M.logical_files){
 need(typeof f.path==="string"&&f.path.length>0&&!f.path.startsWith("/")&&!f.path.includes("\\")&&!f.path.split("/").some(x=>x===""||x==="."||x==="..")&&!paths.has(f.path),"manifest logical path");
 need(Number.isSafeInteger(f.bytes)&&f.bytes>=0&&/^[a-f0-9]{64}$/.test(f.sha256),"manifest logical pin");paths.add(f.path);logicalBytes+=f.bytes;
 if(!byHash.has(f.sha256))byHash.set(f.sha256,{bytes:f.bytes,sha256:f.sha256,logical_paths:[]});const r=byHash.get(f.sha256);need(r.bytes===f.bytes,"same hash different size");r.logical_paths.push(f.path);
}
need(paths.size===334&&logicalBytes===125670508&&byHash.size===188&&Array.from(byHash.values()).reduce((s,x)=>s+x.bytes,0)===92438923,"entire manifest census");
const recovered=[],objects=new Map();let recoveredBytes=0,recoveredLogicalBytes=0,recoveredLogicalCount=0;
for(const m of tar.members.slice(1)){
 need(/^objects\/[a-f0-9]{64}$/.test(m.name),"unexpected tar member");const sha=m.name.slice(8),expected=byHash.get(sha);need(expected&&expected.bytes===m.bytes&&!objects.has(sha),"complete member manifest mapping");
 const body=decoded.output.subarray(m.body_offset,m.body_offset+m.bytes),p=H(body);need(p.bytes===expected.bytes&&p.sha256===sha,"complete member SHA256");
 const r={...m,sha256:sha,logical_paths:expected.logical_paths.slice()};recovered.push(r);objects.set(sha,r);recoveredBytes+=r.bytes;recoveredLogicalCount+=r.logical_paths.length;recoveredLogicalBytes+=r.bytes*r.logical_paths.length;
}
const unrecovered=Array.from(byHash.values()).filter(x=>!objects.has(x.sha256));
const priorities=["actual-v2/REPORT.json","actual-v2/build/build.json","actual-v2/build/CURRENT110_ENTRY.json","INPUT_SNAPSHOTS.json","actual-v2/LAUNCH.json","actual-v2/REQUEST.json","actual-v1/REPORT.json","actual-v1/LAUNCH.json","actual-v1/REQUEST.json"];
const priority=priorities.map(path=>{const f=M.logical_files.find(x=>x.path===path);need(f,"priority absent from manifest");const r=objects.get(f.sha256);return{path,bytes:f.bytes,sha256:f.sha256,complete_original_body_recovered:!!r,tar_member:r?{name:r.name,header_offset:r.header_offset,body_offset:r.body_offset,padded_end:r.padded_end}:null};});
const report={schema:"heptatorch.original65.strict-gzip-prefix-rescue.v1",status:"PASS_COMPLETE_MEMBER_RECOVERY_FROM_VERIFIED_COMPRESSED_PREFIX",input_ledger:lp,original_complete_capsule:L.expected_complete_capsule,original_complete_tar:L.expected_complete_tar,compressed_prefix:H(compressed),decompressed_prefix:H(decoded.output),decoded_cap:decoded.decoded_cap,decoder:{input_bytes:decoded.input_bytes,header_bytes:decoded.header_bytes,deflate_blocks_started:decoded.deflate_blocks_started,deflate_eof:decoded.deflate_eof,gzip_stream_complete:false,gzip_CRC32_ISIZE_single_stream_EOF_verified:false,complete_decoded_length_verified:false,stop:decoded.stop},tar:{complete_members:tar.complete_members,complete_record_prefix_bytes:tar.complete_record_prefix_bytes,tar_end_observed:tar.tar_end_observed,stop:tar.stop},original_manifest:{...L.expected_manifest,complete_recovered_bytes_verified:true},population:{original_logical:334,original_unique:188,original_unique_bytes:92438923,recovered_unique:recovered.length,recovered_unique_bytes:recoveredBytes,recovered_logical:recoveredLogicalCount,recovered_logical_bytes:recoveredLogicalBytes,unrecovered_unique:unrecovered.length,unrecovered_unique_bytes:unrecovered.reduce((s,x)=>s+x.bytes,0)},priority,complete_parts:parts,recovered_objects:recovered,unrecovered_objects:unrecovered,elapsed_milliseconds:Date.now()-start,execution_environment:"functions V8 only; no local/H process",observed_V8_resource_limits_claimed:false,native_build_reexecuted:false,local_or_H_process_started:false,partial_member_bytes_published:false,whole_gzip_CRC32_qualified:false,complete_archive_custody:false,original_versions_are_historical:true,reconstruction_creates_new_physical_entities:true,aggregate_cgroup_admission:false,supervised65_gate_admission:false,machine64_gate_admission:false,runtime_qualified:false};
return{report,manifestRaw,decoded:decoded.output,objects};
}
