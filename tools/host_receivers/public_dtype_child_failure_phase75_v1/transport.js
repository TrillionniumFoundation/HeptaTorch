function createDtypePhase75TransportHost(U,codec,parseJSON,UTF8,transportFactory,streamSHA){
 "use strict";
 const MiB=1048576,contractPin={"bytes":84212,"sha256":"6d6d94265801213a8d66f0475066863292343bea82bc8dd68eade8be03d8398f"};
 const identity=v=>typeof v==="string"?U.identity(v):{bytes:v.length,sha256:U.digest(v)};
 const T=transportFactory(identity,codec,parseJSON,streamSHA);
 function need(v,m){if(!v)throw Error("dtype child host: "+m);}
 function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return eqKeys(ak,bk)&&ak.every(k=>eq(a[k],b[k]));}
 function eqKeys(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
 function keys(x,list,m){need(x&&typeof x==="object"&&!Array.isArray(x)&&eqKeys(Object.keys(x).sort(),list.slice().sort()),m);}
 function integer(x,min,max,m){need(Number.isSafeInteger(x)&&x>=min&&x<=max,m);}
 function fact(x,max,m){keys(x,["bytes","sha256"],m);integer(x.bytes,0,max,m+" byte extent");need(/^[0-9a-f]{64}$/.test(x.sha256),m+" SHA256");}
 function same(a,b,m){need(a.bytes===b.bytes&&a.sha256===b.sha256,m);}
 function json(raw,m){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,m);return p.value;}
 function relative(s){need(typeof s==="string"&&s.length>0&&s.length<=4096&&!s.startsWith("/")&&!s.includes("\\")&&!s.includes("\0")&&s.split("/").every(x=>x&&x!=="."&&x!==".."),"safe exact relative path");return s;}
 function order(a,b){const x=a.split("/"),y=b.split("/");for(let part=0;part<Math.min(x.length,y.length);part++){const u=Array.from(x[part]),v=Array.from(y[part]);for(let i=0;i<Math.min(u.length,v.length);i++){const d=u[i].codePointAt(0)-v[i].codePointAt(0);if(d)return d;}if(u.length!==v.length)return u.length-v.length;}return x.length-y.length;}
 function base64(bytes){const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let result="",part="";for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);part+=alphabet[n>>>18]+alphabet[(n>>>12)&63]+(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"=");if(part.length>=16384){result+=part;part="";}}return result+part;}
 function loadContract(raw){same(identity(raw),contractPin,"whole fixed receiver contract");const c=json(raw,"whole strict source-owned contract");need(c.schema==="heptatorch.public.dtype-child-failure-phase75-receive.v1"&&c.repository==="TrillionniumFoundation/HeptaTorch","source profile");
 const l=c.limits;need(l.raw_part_bytes===675000&&l.maximum_stream_bytes===MiB&&l.chunk_characters===16384&&l.maximum_encoded_characters===4*MiB&&l.maximum_export_raw_bytes===384*MiB&&l.maximum_export_files===256&&l.maximum_selected_total_bytes===64*MiB&&l.maximum_manifest_bytes===256*MiB,"all unchanged original export limits");return c;}
 function phaseScope(c){const p=c.phase;return {phase_id:p.id,original_selected_count:p.original_selected_count,original_selected_bytes:p.original_selected_bytes,phase_selected_count:p.phase_selected_count,phase_selected_bytes:p.phase_selected_bytes,complete_deferred_original_scope:p.complete_deferred_original_scope,deferred_original_members_received:false,all_original_77_members_received:false,original_selection_limit_failure_preserved:true,prior_receiver:p.prior_receiver,original_manifest:p.manifest_identity,manifest_bytes_reemitted:false,public_dtype_qualified:false};}
 async function decodeCompleteExport(args){
 const c=loadContract(args.contractRaw),l=c.limits;need(typeof args.logRaw==="string"&&typeof args.persistPart==="function","complete log and complete byte sink");
 const records=T.records(args.logRaw),binary=[];
 for(const row of records)if(Object.hasOwn(row.value,"encoded")||Object.hasOwn(row.value,"original_member")||row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"){need(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","malformed binary row cannot disappear");binary.push(row);}
 const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:MiB,maximumEncodedCharacters:4*MiB},groups=new Map(),encountered=[];
 let encodedTotal=0;
 for(const row of binary){const v=row.value;need(typeof v.original_member==="string"&&typeof v.encoded==="string","binary fields");encodedTotal+=v.encoded.length;need(encodedTotal<=l.maximum_encoded_characters,"whole encoded bound");if(!groups.has(v.original_member)){groups.set(v.original_member,[]);encountered.push(v.original_member);}groups.get(v.original_member).push(row);}
 const invMember="dtype-child/complete-inventory.json",invRows=groups.get(invMember);need(invRows&&encountered[0]===invMember,"complete inventory is first binary stream");fact(invRows[0].value.complete_identity,MiB,"whole inventory identity");
 const invDecoded=T.decodeChunks(invRows,invMember,"complete-public-dtype-child-inventory",invRows[0].value.complete_identity,format),invRaw=UTF8.decode(invDecoded.bytes);
 same(identity(invRaw),identity(invDecoded.bytes),"strict whole inventory UTF8 roundtrip");
 const inv=json(invRaw,"whole lossless inventory");keys(inv,["schema","phase_scope","original_run","original_artifact","files","file_count","complete_raw_file_bytes","raw_part_bytes","original_failure_reclassified","all_selected_and_metadata_files_complete","actual_archive_code_executed","actual_native_reexecuted","actual_Torch_reexecuted","public_qualification"],"complete exact original inventory fields");
 need(eq(inv.phase_scope,phaseScope(c)),"entire phase75 inventory scope and deferred identities");
 need(inv.schema==="heptatorch.public.dtype-child-failure-export.v1"&&eq(inv.original_run,c.original)&&eq(inv.original_artifact,{id:c.artifact_id,name:c.artifact_name,...c.zip}),"exact failed origin and artifact in inventory");
 need(inv.original_failure_reclassified===false&&inv.all_selected_and_metadata_files_complete===true&&inv.actual_archive_code_executed===false&&inv.actual_native_reexecuted===false&&inv.actual_Torch_reexecuted===false&&inv.public_qualification==="HOLD","unaltered original failure and receiving scope");
 integer(inv.file_count,1,256,"whole finite file census");need(Array.isArray(inv.files)&&inv.files.length===inv.file_count&&inv.raw_part_bytes===675000,"whole files population");
 const members=[invMember],paths=new Set(),files=[];let rawTotal=0,partCount=0,chunkCount=invRows.length,fileEncoded=0,lastPath=null;
 for(let ordinal=0;ordinal<inv.files.length;ordinal++){
 const f=inv.files[ordinal];keys(f,["ordinal","path","complete_identity","current_physical","complete_parts"],"whole file fields");relative(f.path);need(f.ordinal===ordinal&&!paths.has(f.path)&&(lastPath===null||order(lastPath,f.path)<0),"exact sorted unique whole file order");paths.add(f.path);lastPath=f.path;
 need(f.path!=="original-manifest.json","manifest is referenced with whole prior bytes and must not be emitted again");fact(f.complete_identity,l.maximum_selected_total_bytes,"complete file identity");
 keys(f.current_physical,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],"whole physical record");need(f.current_physical.st_size===f.complete_identity.bytes,"physical whole file extent");
 need(Array.isArray(f.complete_parts)&&f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"whole covering file part census");
 const hash=streamSHA.create(),partProofs=[];let fileBytes=0;
 for(let i=0;i<f.complete_parts.length;i++){
 const p=f.complete_parts[i];keys(p,["index","start","end","member","role","raw_identity","encoded_characters","chunk_count"],"whole part fields");
 const end=Math.min((i+1)*675000,f.complete_identity.bytes),member="dtype-child/"+f.path+".part-"+i;
 need(p.index===i&&p.start===i*675000&&p.start===fileBytes&&p.end===end&&p.member===member&&p.role==="complete-public-dtype-original-and-receiver-bytes","complete exact original intervals including empty file");fact(p.raw_identity,675000,"raw part identity");need(p.raw_identity.bytes===p.end-p.start,"part covers every original byte");
 const rows=groups.get(member);need(rows&&rows.length===p.chunk_count,"all exact original part chunks");need(rows.reduce((n,r)=>n+r.value.encoded.length,0)===p.encoded_characters,"whole part encoded census");
 const decoded=T.decodeChunks(rows,member,p.role,p.raw_identity,format);hash.update(decoded.bytes);fileBytes+=decoded.bytes.length;chunkCount+=rows.length;partCount++;fileEncoded+=p.encoded_characters;members.push(member);
 const encoded=base64(decoded.bytes);need(encoded.length===4*Math.ceil(decoded.bytes.length/3)&&encoded.length<=900000,"bounded canonical binary storage");same(identity(codec.decodeBase64(encoded)),p.raw_identity,"storage full raw byte roundtrip");
 const stored=await args.persistPart(encoded,{path:f.path,index:i,start:p.start,end:p.end,raw_identity:p.raw_identity,encoding:"canonical-base64",stored_identity:identity(encoded)});
 need(stored&&/^[0-9a-f]{40}$/.test(stored.blob_sha)&&stored.complete_remote_UTF8_readback_verified===true,"complete immutable storage readback receipt");same(stored,identity(encoded),"whole stored base64 identity");
 partProofs.push({index:i,start:p.start,end:p.end,raw_identity:p.raw_identity,storage:stored,encoding:"canonical-base64",complete_transport:decoded.proof});
 }
 same(hash.finish(),f.complete_identity,"entire original file SHA256 and EOF");need(fileBytes===f.complete_identity.bytes,"whole original file byte count");rawTotal+=fileBytes;need(rawTotal<=384*MiB,"whole raw files bound");
 files.push({ordinal,path:f.path,complete_identity:f.complete_identity,original_received_physical:f.current_physical,complete_parts:partProofs});
 }
 need(eqKeys(encountered,members)&&groups.size===members.length,"no extra duplicate or unlisted original stream");
 let groupAt=0;for(const row of binary){while(groupAt<members.length&&row.value.original_member!==members[groupAt])groupAt++;need(groupAt<members.length&&row.value.original_member===members[groupAt],"global original binary emission order");}
 need(rawTotal===inv.complete_raw_file_bytes&&rawTotal+invDecoded.bytes.length<=384*MiB,"complete raw census includes whole inventory");need(fileEncoded+invRows.reduce((n,r)=>n+r.value.encoded.length,0)===encodedTotal,"entire encoded census includes inventory");
 const exports=records.filter(r=>r.value.schema==="heptatorch.public.dtype-child-failure-export-complete.v1");need(exports.length===1,"one original complete export receipt");const ex=exports[0].value;
 keys(ex,["schema","status","phase_scope","inventory","complete_file_count","complete_part_count","complete_chunk_count","complete_raw_bytes_including_inventory","complete_encoded_characters_including_inventory","original_failure_reclassified","native_reexecuted","public_dtype_qualified"],"entire exporter receipt fields");
 need(eq(ex.phase_scope,phaseScope(c)),"entire phase75 export receipt scope");need(ex.status==="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE"&&ex.complete_file_count===files.length&&ex.complete_part_count===partCount&&ex.complete_chunk_count===chunkCount&&ex.complete_raw_bytes_including_inventory===rawTotal+invDecoded.bytes.length&&ex.complete_encoded_characters_including_inventory===encodedTotal,"exact complete exporter census");same(ex.inventory,identity(invRaw),"exporter original whole inventory identity");need(ex.original_failure_reclassified===false&&ex.native_reexecuted===false&&ex.public_dtype_qualified===false,"exporter cannot upgrade original failure");
 return {schema:"heptatorch.public.dtype-child-host.complete-byte-transport.v1",status:"COMPLETE_EXPORTED_ORIGINAL_BYTES_RECEIVED",complete_log:identity(args.logRaw),complete_inventory_raw:invRaw,complete_inventory:inv,inventory_transport:invDecoded.proof,complete_export_receipt:ex,complete_files:files,file_count:files.length,complete_part_count:partCount,complete_chunk_count:chunkCount,complete_raw_bytes_including_inventory:rawTotal+invDecoded.bytes.length,complete_encoded_characters_including_inventory:encodedTotal,official_receiver_bound:false,original_ZIP_bytes_received_by_this_host:false,archived_code_executed:false,Python_executed:false,native_reexecuted:false,Torch_reexecuted:false,public_dtype_qualified:false,original_failure_reclassified:false};
 }
 async function readWholeFile(result,path,readStored,maximum){
 relative(path);const file=result.complete_files.find(x=>x.path===path);need(file&&typeof readStored==="function","exact received whole file");integer(maximum,0,384*MiB,"explicit whole file reread cap");need(file.complete_identity.bytes<=maximum,"whole file caller cap");const out=new Uint8Array(file.complete_identity.bytes),hash=streamSHA.create();let at=0;
 for(const p of file.complete_parts){const raw=await readStored(p.storage.blob_sha);same(identity(raw),p.storage,"full stored base64 blob");const bytes=codec.decodeBase64(raw);need(base64(bytes)===raw,"canonical complete stored base64");same(identity(bytes),p.raw_identity,"complete raw stored part");need(p.start===at&&p.end===at+bytes.length,"stored complete interval");out.set(bytes,at);hash.update(bytes);at+=bytes.length;}
 same(hash.finish(),file.complete_identity,"complete reread whole file");need(at===out.length,"reread EOF");return out;
 }
 return Object.freeze({decodeCompleteExport,readWholeFile,loadContract,phaseScope});
}