function createNLLReferenceArtifactHostedReadback(H) {
"use strict";
const SCHEMA="heptatorch.nll252.reference-artifact.hosted-readback.v1", PRODUCER_SCHEMA="heptatorch.nll252.fixed-reference-artifact-return.v1";
const SOURCES={"consumer":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/return_artifact.py","blob_sha":"1707e548196abc887608e093544e0f83500af7ef","bytes":84646,"sha256":"8ced2aa4ecf01729c5db2b637b1727180eba367b2167fef52ed73be43f832a1f"},"consumer_template":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/input-unbound-template.json","blob_sha":"f13a9d29ee42acec639d1e8a6f7da09502dbcd14","bytes":9131,"sha256":"ccbc75804f00f87c466e942429bf6699c3c9aa1dc93b2b3847db3d87fb737e29"},"packet_source":{"path":"continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py","blob_sha":"1475a28a52cc6cbd8163d615e75babe02cd52357","bytes":46845,"sha256":"038d1ced5325dfeeedba5e4fcf8a6ccfd4f91a84ddf6cf91f0958f3e318ad207"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"reference_input":{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},"plan":{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},"wheel_anchor":{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},"wheel_anchor_carrier":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/fixed-wheel-anchor-v1/SOURCE.json","blob_sha":"0e8a1efd7b59fe3019903935ace3709fb0eec1c2","bytes":4142,"sha256":"d69d4f03a8fd5cac57550ad4ba8f2df16472aedd1c037e92903c15eb21ff359e"}}, LIBRARIES={"strict_integer_codec":{"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"gzip_decoder":{"blob_sha":"004596938dc3331a1357e644cb56e78acadb3e8a","bytes":10717,"path":"continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js","sha256":"31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"},"console_decoder":{"blob_sha":"530240b2e16903718fa0d9f3b27ac82278c58690","bytes":6160,"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/decode_complete_console.js","sha256":"7494f9a8de06d4a5ad8a1c657ae858261901ba52acc7dda97c556e0f3da7f6a6"}};
const POLICY={"repository":"TrillionniumFoundation/HeptaTorch","reference_input":{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},"reference_program":{"path":"continuation/nll252_fixed_reference_only_v1/run.py","blob_sha":"b2d4e7dc83fe801a5f794a49e37562e17314d958","bytes":29993,"sha256":"f856febfe06666c283efd7fa3264583cdd4f2a3a400aa0cb7c67757ccff70bdd"},"reference_retention":{"path":"continuation/nll252_fixed_reference_only_v1/retain.py","blob_sha":"6624c6e35724663dccdbba900ace2d03a14c349e","bytes":14132,"sha256":"e4a8f82c7ca4e5ba6f0a92159b8dc6920c7b7ad93deccd358b3e40e76cf83982"},"reference_workflow":{"path":"continuation/nll252_fixed_reference_only_v1/reference-workflow-candidate.yml","blob_sha":"423fa0fbd1b1d4efd689e477d6c42b47a9209c81","bytes":12811,"sha256":"a6c59981d8623af61167f0d2b13ab07f6cc298ae0c921b6c2794a1766c597b1d"},"reference_workflow_path":".github/workflows/hia-nll252-fixed-reference-only.yml","reference_workflow_name":"Fixed original NLL252 reference-only originals and custody","reference_job_name":"fixed-reference-only","branch":"hia/continuation-20261215","source20":[{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},{"path":"compatibility/pytorch-oracle-lock.json","blob_sha":"e6518f36fb7065145d6b2746e458b9d389b662ca","bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},{"path":"compatibility/pytorch-reference-requirements.txt","blob_sha":"ca2a75b08583618df47b76febea18e00bf104e80","bytes":447,"sha256":"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"},{"path":"compatibility/upstream-lock.json","blob_sha":"8f4933f0e641d12eaaaefdfc72a2412d80296176","bytes":2743,"sha256":"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/comparator.py","blob_sha":"940be8fbbba9eb0cd87d248145a7f1d0d5b4f3d9","bytes":3279,"sha256":"5d1b0d0ee8ef12d32259c05d891f17409c853344dd7a96efb521032f6603f05c"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/CONTROL_SEMANTIC_LOCK.json","blob_sha":"cf6bd6885f2be850f3e8ba0b30e65f9075ed13c4","bytes":275874,"sha256":"cc95411fbaee935c1f00cfc3143a3239184fbb71c4ec65a9895234ff08496234"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/worker.py","blob_sha":"8684cb5d211d521802e6dad4088b57e7b5c7c726","bytes":10564,"sha256":"e0dfde0c2f167045fdcbd330e326f86f51cce6477b89b47e00c2c8aca395c4d8"},{"path":"continuation/nll252_current_runtime_control_layout_v1/reference-environment-location-v1/root-reference-only-resource-bounds.json","blob_sha":"5eb9fb74c3e73950bf436625184296b1d19f2b0d","bytes":3131,"sha256":"d72acaebc3d58763017764e31b0e543dcb82382b59ea748e4e192587138dfe76"},{"path":"continuation/nll252_fixed_reference_only_v1/contract.py","blob_sha":"1a4caa8b38b2f02cf2742941b90f096809d4529e","bytes":14780,"sha256":"5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"},{"path":"continuation/nll252_fixed_reference_only_v1/finite_tests.py","blob_sha":"2cf4d291065cb772bbd0421eca48a7d9ee3c539f","bytes":18550,"sha256":"884e0f7e29a09e763ca8db95853b1ea494a6908f87888534dd67f116332bacba"},{"path":"continuation/nll252_fixed_reference_only_v1/prepare.py","blob_sha":"e71b930a8d1c6172ade32c2f2c401254a40a58a5","bytes":4463,"sha256":"f76de885d5d302139926d9331a9126a64f779dac89ad7d333f9875d25456a501"},{"path":"continuation/nll252_fixed_reference_only_v1/reference_custody.py","blob_sha":"47afbbd01596a7fcacdac91344343828b306d4da","bytes":53061,"sha256":"bd70f8ecdbc0b51512e155a836bbaf1d2614b2671e348180f5690a5acb1733a8"},{"path":"continuation/nll252_fixed_reference_only_v1/reference.py","blob_sha":"b60c25d7bc442d8dec025d5e4c3d92928547d626","bytes":6790,"sha256":"7e1dde4b4ecad78082ff9cfee896143b64c2967c0f16c9bbb0786766062dbaf5"},{"path":"continuation/nll252_fixed_reference_only_v1/retain.py","blob_sha":"6624c6e35724663dccdbba900ace2d03a14c349e","bytes":14132,"sha256":"e4a8f82c7ca4e5ba6f0a92159b8dc6920c7b7ad93deccd358b3e40e76cf83982"},{"path":"continuation/nll252_fixed_reference_only_v1/run.py","blob_sha":"b2d4e7dc83fe801a5f794a49e37562e17314d958","bytes":29993,"sha256":"f856febfe06666c283efd7fa3264583cdd4f2a3a400aa0cb7c67757ccff70bdd"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},{"path":"tests/prepare_independent_reference_wheel.py","blob_sha":"d3947affc98b20e4767d14c2f84026d35c9636dd","bytes":4634,"sha256":"33622d27709d77e9beb983404acfda31c7c6665839090b501ef5fd284d8f5cd8"},{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"}],"plan":{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},"wheel_anchor":{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},"snapshot_members":12567,"snapshot_bytes":751277549,"wheel_bytes":209530490,"wheel_sha256":"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","native_qualification":false,"original_Control_target_reused":false}, LIMITS={"work_seconds":1200,"socket_seconds":30,"stream_block_bytes":65536,"api_response_bytes":2097152,"storage_redirects":4,"archive_bytes":2147483648,"inner_archive_bytes":2147483648,"tar_payload_bytes":2147483648,"tar_decoded_bytes":2164260864,"max_tar_members":14000,"member_bytes":1073741824,"index_bytes":16777216,"retention_bytes":2097152,"returned_member_bytes":67108864,"returned_total_bytes":134217728,"max_returned_files":600,"part_bytes":400000,"manifest_bytes":2097152,"receipt_bytes":65536,"console_bytes":2097152,"disk_bytes":5368709120,"max_tar_header_bytes":65536};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728, FLAT=550000, PART=400000;
const PHYSICAL_PART_MAX=LIMITS.max_returned_files+Math.ceil((4*Math.ceil(LIMITS.returned_total_bytes/3)+4*LIMITS.max_returned_files)/(PART-3));
class CustodyFailure extends Error {}
function need(x,m){if(!x)throw Error("reference-artifact-hosted: "+m);}
function object(x){return !!x&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(Object.is(a,b))return true;
 if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(v,k){return object(v)&&same(Object.keys(v).sort(),k.slice().sort());}
function id(v){need(object(v)&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"whole three identity");return Object.fromEntries(IDS.map(k=>[k,v[k]]));}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function rawBody(raw,kind,source,extra={}){need(typeof raw==="string","whole UTF8 raw");return {kind,availability:"COMPLETE_VERIFIED_UTF8",identity:H.identity(raw),raw,source,original_body_reencoded:false,...extra};}
async function whole(IO,p,reads,limit=JSON_LIMIT){
 id(p);need(typeof p.path==="string"&&p.bytes<=limit,"physical path and complete read bound; no clipping");
 let raw;try{raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),p),"physical whole UTF8 three identities");}catch(e){throw new CustodyFailure("whole immutable read stopped: "+String(e?.message||e));}
 reads.push({path:p.path,...id(p)});return raw;
}
async function carrier(IO,c,path,limit,reads,J){
 id(c.identity);need(c.identity.bytes<=limit,"whole carrier resource bound");
 if(c.storage==="whole-file"){
  need(keys(c,["identity","storage","pin"])&&c.pin.path===path&&eq(c.pin,c.identity),"original whole-file carrier");
  return await whole(IO,c.pin,reads,limit);
 }
 need(c.storage==="complete-UTF8-parts"&&keys(c,["identity","storage","manifest","parts"])&&Array.isArray(c.parts)&&c.parts.length>0&&c.parts.length<=Math.ceil(limit/400000)+1&&c.manifest.path===path+".complete-manifest.json","complete physical parts");
 const m=J.parseBody(await whole(IO,c.manifest,reads)).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&m.logical_path===path&&eq(m.whole_identity,c.identity)&&same(m.parts,c.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"exact complete manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<c.parts.length;n++){
  const p=c.parts[n];
  need(keys(p,["ordinal","byte_offset","pin"])&&p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000&&p.pin.path===path+".parts/"+String(n).padStart(4,"0")+".txt"&&!seen.has(p.pin.path),"ordered unique full parts");
  seen.add(p.pin.path);chunks.push(await whole(IO,p.pin,reads,400000));offset+=p.pin.bytes;
 }
 const raw=chunks.join("");need(offset===c.identity.bytes&&eq(H.identity(raw),c.identity),"whole forward join");return raw;
}
function json(value){
 return JSON.stringify(value,(_key,v)=>{
  if(typeof v==="bigint")return {__derived_exact_decimal_integer__:v.toString()};
  if(typeof v==="number"&&Object.is(v,-0))return {__derived_negative_zero__:true};
  need(v!==undefined&&typeof v!=="function"&&typeof v!=="symbol","complete derived JSON without discarded fields");
  need(typeof v!=="number"||Number.isFinite(v),"finite derived number");
  return v;
 },2)+"\n";
}
function negativeZeroPaths(value){
 const paths=[];
 function visit(v,path){
  if(typeof v==="number"&&Object.is(v,-0)){paths.push(path);return;}
  if(v&&typeof v==="object")for(const key of Object.keys(v))visit(v[key],path.concat(key));
 }
 visit(value,[]);return paths;
}
function* pieces(raw){
 let start=0,bytes=0;
 for(let n=0;n<raw.length;){
  const c=raw.codePointAt(n),width=c>65535?2:1;
  need(c<0xd800||c>0xdfff,"valid UTF8 code point, no lone surrogate substitution");
  const size=c<128?1:c<2048?2:c<65536?3:4;
  if(bytes+size>PART){yield raw.slice(start,n);start=n;bytes=0;}
  bytes+=size;n+=width;
 }
 if(start<raw.length||raw.length===0)yield raw.slice(start);
}
function fields(v,names,label){need(keys(v,names),label+": exact fields");}
function count(v,lo,hi,label){need(typeof v==="number"&&Number.isSafeInteger(v)&&!Object.is(v,-0)&&v>=lo&&v<=hi,label+": bounded safe integer");return v;}
function identity(v,max=Number.MAX_SAFE_INTEGER){id(v);count(v.bytes,0,max,"identity bytes");return id(v);}
function exactID(v,max=Number.MAX_SAFE_INTEGER){fields(v,IDS,"exact three identity");return identity(v,max);}
function pin(v,max=Number.MAX_SAFE_INTEGER){fields(v,["path",...IDS],"exact physical pin");relative(v.path);return{path:v.path,...identity(v,max)};}
function relative(v){need(typeof v==="string"&&v.length>0&&!v.startsWith("/")&&!v.includes("\\")&&!v.includes("\0")&&v.split("/").every(x=>x!==""&&x!=="."&&x!=="..")&&H.utf8(v).length<=4096,"canonical relative path");return v;}
function absolute(v){need(typeof v==="string"&&v.startsWith("/")&&!v.includes("\\")&&!v.includes("\0")&&v.slice(1).split("/").every(x=>x!==""&&x!=="."&&x!==".."),"canonical absolute path");return v;}
function bigint(v,label){
 if(typeof v==="number"){count(v,Number.MIN_SAFE_INTEGER,Number.MAX_SAFE_INTEGER,label);return BigInt(v);}
 fields(v,["__exact_decimal_integer__"],label);need(typeof v.__exact_decimal_integer__==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(v.__exact_decimal_integer__),label+": exact decimal");
 return BigInt(v.__exact_decimal_integer__);
}
const STAT=["st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"];
function recordedPhysical(v,expected,mode=null){
 fields(v,STAT,"original CI physical record");for(const k of STAT)bigint(v[k],k);
 const m=bigint(v.st_mode,"mode");need((m&61440n)===32768n&&bigint(v.st_nlink,"nlink")===1n&&bigint(v.st_size,"size")===BigInt(expected.bytes),"recorded regular single-link complete body");
 if(mode!==null)need((m&4095n)===BigInt(mode),"recorded mode");
 for(const k of ["st_dev","st_ino","st_uid","st_gid"])need(bigint(v[k],k)>=0n,"recorded nonnegative identifier");
}
function sourceFact(v,expected,path,mode=null){
 fields(v,["path",...IDS,"physical"],"complete recorded CI fact");need(v.path===path&&eq(identity(v),expected),"recorded path/three identities");recordedPhysical(v.physical,expected,mode);
}
function cleanLine(raw){return raw.replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"").replace(/\r$/,"");}
function requiredRuntime(caseIDs){
 const r=caseIDs.map(x=>"runtime/reference/worker/"+x+"/RESULT.json");
 r.push("runtime/reference/worker/REPORT.json","runtime/READBACK.json","runtime/SAVED.json","runtime/reference/REFERENCE.json","runtime/reference/worker-invocation.json","runtime/reference/worker-exit.json");
 for(const phase of ["setup","install-torch","install-support","prepare","reference"])
  for(const name of ["INTENT.json","runner.json","runner.stdout","runner.stderr"])r.push("runtime/stages/"+phase+"/"+name);
 for(const name of ["process.json","reference-intent.json","supervisor-python.bin","supervisor-script.py"])r.push("runtime/stages/reference/"+name);
 r.push("runtime/stages/setup/FINITE-RESULT.json","runtime/stages/prepare/PREPARATION.json");
 for(const name of ["context.json","reference-inputs.json","torch-import.stdout","torch-import.stderr","installed-before.json","installed-after.json","installed-before.maps","installed-after.maps"])r.push("runtime/reference/reference-custody/"+name);
 for(const name of ["support.py","oracle-lock.json","inventory-lock.json","reference-requirements.txt","python.bin","torch-init.py","torch-version.py","torch-extension.bin","torch-METADATA","torch-RECORD","torch-WHEEL","torch-INSTALLER","torch-direct_url.json","pip-install.json","numpy-pip-install.json"])r.push("runtime/reference/reference-custody/reference-inputs/"+name);
 r.push("installation/pytorch-install.json","installation/pytorch-reference-support-install.json");
 need(r.length===309&&new Set(r).size===r.length,"fixed252 and original309 required paths");return r;
}
function collectPackets(terminal,J){
 const groups=[],roles=new Set();let active=null,phase=0,partOrdinal=0,wireBytes=0,groupDepth=0,unmatched=0,echoLines=0,at=0,lineNumber=0,error=null,unterminatedPacketLines=0,truncatedTail=null;
 for(const piece of terminal.match(/[^\n]*\n|[^\n]+$/g)||[]){
  lineNumber++;const start=at;at+=piece.length;
  const line=cleanLine(piece.endsWith("\n")?piece.slice(0,-1):piece);
  if(line.startsWith("##[group]")){groupDepth++;echoLines++;continue;}
  if(line==="##[endgroup]"){if(groupDepth)groupDepth--;else unmatched++;echoLines++;continue;}
  if(groupDepth){echoLines++;continue;}
  if(!line.startsWith("OWNED_LEAF-"))continue;
  if(!piece.endsWith("\n"))unterminatedPacketLines++;
  let frameStarted=false,jsonParsed=false;
  try{
   const match=/^OWNED_LEAF-(COMPLETE|PART) (.+)$/.exec(line);need(match,"only complete/PART framing; no INDEX or MISSING substitution");frameStarted=true;
   const parsed=J.parseBody(match[2]),v=parsed.value,kind=match[1];jsonParsed=true;
   need(parsed.unsafe_integer_lexemes.length===0&&object(v),"exact safe packet JSON");
   for(let i=0;i<line.length;i++)need(line.charCodeAt(i)<128,"original packet ASCII");
   wireBytes+=H.utf8(line+"\n").length;need(wireBytes<=LIMITS.console_bytes,"entire original2MiB packet set");
   if(kind==="COMPLETE"){
    need(!active||active.complete,"no new group after incomplete prior group");
    need(typeof v.role==="string"&&!roles.has(v.role),"one complete header per role");
    const isPart=/^reference-return-part-[0-9]{6}$/.test(v.role);
    const max=isPart?PART:v.role==="reference-return-MANIFEST"?LIMITS.manifest_bytes:LIMITS.receipt_bytes;
    need(isPart||["reference-return-MANIFEST","reference-return-RECEIPT","reference-return-FAILURE"].includes(v.role),"fixed new role domain");
    if(v.encoding===undefined)fields(v,["role","identity","parts"],"raw COMPLETE");
    else{fields(v,["role","identity","parts","encoding","encoded_identity","compression_level","gzip_mtime"],"gzip COMPLETE");
     need(v.encoding==="gzip"&&v.compression_level===9&&v.gzip_mtime===0&&!Object.is(v.gzip_mtime,-0),"original gzip9/mtime0");
     exactID(v.encoded_identity,LIMITS.console_bytes);
    }
    exactID(v.identity,max);const encoded=v.encoding===undefined?v.identity:v.encoded_identity;
    count(v.parts,1,Math.max(1,Math.ceil(LIMITS.console_bytes/24576)),"wire part count");
    need(v.parts===Math.max(1,Math.ceil(encoded.bytes/24576)),"exact24576-byte partition");
    if(isPart){need(phase===0&&partOrdinal<PHYSICAL_PART_MAX&&v.role==="reference-return-part-"+String(partOrdinal).padStart(6,"0"),"first-seen physical part order, not logical-file cap");partOrdinal++;}
    else if(v.role==="reference-return-MANIFEST"){need(phase===0&&partOrdinal>0,"manifest follows complete physical parts");phase=1;}
    else if(v.role==="reference-return-RECEIPT"){need(phase===1,"receipt follows complete manifest");phase=2;}
    else{need(groups.length===0&&phase===0,"failure is sole alternate stream");phase=3;}
    active={role:v.role,header:v,lines:[line],parts_seen:0,encoded_bytes:0,complete:false,start,end:at,start_line:lineNumber,end_line:lineNumber};
    groups.push(active);roles.add(v.role);
   }else{
    fields(v,["role","index","bytes","sha256","base64"],"PART");
    need(active&&!active.complete&&v.role===active.role,"one current noninterleaved group");
    count(v.index,0,active.header.parts-1,"part index");need(v.index===active.parts_seen,"strict nonduplicate part ordinal");
    const e=active.header.encoding===undefined?active.header.identity:active.header.encoded_identity;
    const n=e.bytes===0?0:Math.min(24576,e.bytes-v.index*24576);
    count(v.bytes,0,24576,"wire bytes");need(v.bytes===n&&typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"exact wire size/hash");
    need(typeof v.base64==="string"&&v.base64.length===4*Math.ceil(n/3)&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(v.base64),"canonical base64 packet shape");
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    if(v.base64.endsWith("=="))need((alphabet.indexOf(v.base64[v.base64.length-3])&15)===0,"zero two-pad bits");
    else if(v.base64.endsWith("="))need((alphabet.indexOf(v.base64[v.base64.length-2])&3)===0,"zero one-pad bits");
    active.lines.push(line);active.parts_seen++;active.encoded_bytes+=n;active.end=at;active.end_line=lineNumber;
    if(active.parts_seen===active.header.parts){need(active.encoded_bytes===e.bytes,"complete encoded length");active.complete=true;}
   }
  }catch(e){if(frameStarted&&!jsonParsed&&!piece.endsWith("\n")&&at===terminal.length)truncatedTail={line:lineNumber,start,end:at,code:"TRUNCATED_FINAL_PACKET_JSON",message:String(e?.message||e)};else error={line:lineNumber,message:String(e?.message||e),code:"INVALID_PACKET_FRAMING"};break;}
 }
 return{groups,wireBytes,phase,part_count:partOrdinal,echo_lines:echoLines,open_echo_groups:groupDepth,unmatched_group_ends:unmatched,unterminated_packet_lines:unterminatedPacketLines,truncated_final_json:truncatedTail,error,
  all_groups_complete:groups.every(g=>g.complete),complete_packet_set:!error&&!truncatedTail&&groupDepth===0&&unmatched===0&&unterminatedPacketLines===0&&phase===2&&groups.every(g=>g.complete),
  sole_failure:!error&&!truncatedTail&&groupDepth===0&&unmatched===0&&unterminatedPacketLines===0&&phase===3&&groups.length===1&&groups[0].complete};
}
function validateOriginalTarget(T,A){
 fields(T,["run_id","job_id","run_attempt","head_sha","branch","workflow_path","workflow_name","job_name","event","run_conclusion","job_conclusion"],"original reference target");
 for(const k of ["run_id","job_id","run_attempt"])count(T[k],1,Number.MAX_SAFE_INTEGER,k);
 need(/^[0-9a-f]{40}$/.test(T.head_sha)&&T.branch===POLICY.branch&&T.workflow_path===POLICY.reference_workflow_path&&T.workflow_name===POLICY.reference_workflow_name&&T.job_name===POLICY.reference_job_name&&["push","workflow_dispatch"].includes(T.event),"fixed original reference source domain");
 for(const k of ["run_conclusion","job_conclusion"])need(typeof T[k]==="string"&&/^[a-z_]{1,40}$/.test(T[k]),"original conclusion retained");
 fields(A,["id","name","bytes","sha256","created_at","expires_at"],"original artifact binding");
 count(A.id,1,Number.MAX_SAFE_INTEGER,"artifact id");count(A.bytes,1,LIMITS.archive_bytes,"artifact bytes");
 need(A.name==="nll252-fixed-reference-only-"+T.run_id+"-"+T.run_attempt&&/^[0-9a-f]{64}$/.test(A.sha256),"original artifact name/digest");
 for(const k of ["created_at","expires_at"])utc(A[k]);
}
function utc(s){need(typeof s==="string"&&/Z$/.test(s)&&Number.isFinite(Date.parse(s)),"whole UTC time");return Date.parse(s);}
function validateOriginalAPIs(V,T,A){
 fields(V,["run","jobs","job","artifact"],"four original fresh API bodies");
 const {run,jobs,job,artifact}=V;
 need(run.id===T.run_id&&run.run_attempt===T.run_attempt&&run.head_sha===T.head_sha&&run.head_branch===T.branch&&run.name===T.workflow_name&&run.status==="completed"&&run.conclusion===T.run_conclusion&&run.event===T.event,"original run/attempt/conclusion");
 const paths=[T.workflow_path,T.workflow_path+"@"+T.branch,T.workflow_path+"@refs/heads/"+T.branch];
 need(paths.includes(run.path)&&run.repository?.full_name===POLICY.repository&&run.head_repository?.full_name===POLICY.repository,"original workflow/nonfork repository");
 count(run.repository.id,1,Number.MAX_SAFE_INTEGER,"repository id");need(run.head_repository.id===run.repository.id,"same original repository");
 need(object(jobs)&&jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1&&object(job),"whole original single-job list");
 for(const k of ["id","run_id","head_sha","head_branch","workflow_name","name","status","conclusion","started_at","completed_at","steps"])need(same(jobs.jobs[0][k],job[k]),"fresh job body equals complete jobs projection "+k);
 need(job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.head_branch===T.branch&&job.workflow_name===T.workflow_name&&job.name===T.job_name&&job.status==="completed"&&job.conclusion===T.job_conclusion,"original exact completed job");
 need(artifact.id===A.id&&artifact.name===A.name&&artifact.expired===false&&artifact.size_in_bytes===A.bytes&&artifact.digest==="sha256:"+A.sha256&&artifact.created_at===A.created_at&&artifact.expires_at===A.expires_at,"original artifact metadata/digest");
 const association=artifact.workflow_run;
 need(association?.id===T.run_id&&association.head_sha===T.head_sha&&association.head_branch===T.branch&&association.repository_id===run.repository.id&&association.head_repository_id===run.head_repository.id&&artifact.archive_download_url==="https://api.github.com/repos/"+POLICY.repository+"/actions/artifacts/"+A.id+"/zip","artifact original-run association");
 need(utc(run.run_started_at)<=utc(A.created_at)&&utc(A.created_at)<=utc(run.updated_at)&&utc(job.started_at)<=utc(A.created_at)&&utc(A.created_at)<=utc(job.completed_at),"artifact within original attempt");
}
function originalReceipt(R,T){
 fields(R,["schema","status","archive","complete_member_index","file_count","full_original_bytes","required_top_level_missing","saved_independent_reader_status","entire_archive_readback_verified","console_is_complete_payload","original_qualification_STATUS_reused","original_member_bytes_reencoded","native_qualification","numerical_comparison_performed","full_PyTorch_qualification"],"original RETENTION receipt");
 need(R.schema==="heptatorch.nll252.reference-only.retention-receipt.v1"&&["SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER","SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER"].includes(R.status)&&R.entire_archive_readback_verified===true&&R.console_is_complete_payload===false&&R.original_qualification_STATUS_reused===false&&R.original_member_bytes_reencoded===false&&R.native_qualification===false&&R.numerical_comparison_performed===false&&R.full_PyTorch_qualification===false,"original retention semantics unchanged");
 fields(R.archive,["path",...IDS,"mode","device","inode","uid","gid"],"original archive fact");
 fields(R.complete_member_index,["path",...IDS,"mode","device","inode"],"original INDEX fact");
 identity(R.archive,LIMITS.inner_archive_bytes);identity(R.complete_member_index,LIMITS.index_bytes);
 need(R.archive.bytes>0&&R.complete_member_index.bytes>0,"nonempty complete original carrier/index");
 const root=absolute(R.archive.path).slice(0,-"/reference-originals.tar.gz".length);
 need(R.archive.path===root+"/reference-originals.tar.gz"&&R.complete_member_index.path===root+"/INDEX.json"&&root.endsWith("/nll252-reference-retained-"+T.run_id+"-"+T.run_attempt),"original retained sibling paths");
 for(const f of [R.archive,R.complete_member_index]){absolute(f.path);for(const k of ["mode","device","inode"])need(bigint(f[k],k)>=0n,"original nonnegative fact");need(bigint(f.mode,"mode")<=4095n&&bigint(f.inode,"inode")>0n,"original fact mode/inode");}
 for(const k of ["uid","gid"])need(bigint(R.archive[k],k)>=0n,"original nonnegative owner");
 count(R.file_count,1,LIMITS.max_tar_members,"original retained file count");count(R.full_original_bytes,0,LIMITS.tar_payload_bytes,"original retained total");
 need(Array.isArray(R.required_top_level_missing)&&(typeof R.saved_independent_reader_status==="string"||R.saved_independent_reader_status===null),"original missing/status fields");
 return root;
}
function authorityDomain(original,plan,wheel){
 need(original.schema==="heptatorch.nll252.fixed-reference-only.input.v1"&&original.reference_only===true&&original.native_qualification===false&&same(original.files,POLICY.source20)&&same(original.program,POLICY.reference_program)&&same(original.retention,POLICY.reference_retention),"whole fixed original source input");
 need(Array.isArray(plan.cases)&&plan.cases.length===252,"fixed original252 PLAN");
 const caseIDs=plan.cases.map(x=>x.id);need(new Set(caseIDs).size===252,"unique252 case names");
 for(const x of caseIDs)need(relative(x).split("/").length===1,"one-component original case name");
 need(wheel.schema==="heptatorch.pinned-pytorch-wheel-members.v1"&&wheel.member_count===13337&&wheel.file_count===12568&&wheel.directory_count===769&&object(wheel.members),"fixed complete wheel-member source");
 const exclude=wheel.captured_core_members?.["original-wheel-RECORD"],immutable=new Map();let bytes=0;
 for(const [name,row] of Object.entries(wheel.members))if(row.kind==="file"&&name!==exclude){
  relative(name);count(row.bytes,0,LIMITS.member_bytes,"fixed snapshot bytes");count(row.mode,0,4095,"fixed snapshot mode");
  need(typeof row.sha256==="string"&&/^[0-9a-f]{64}$/.test(row.sha256),"fixed snapshot hash");
  immutable.set(name,row);bytes+=row.bytes;
 }
 need(immutable.size===POLICY.snapshot_members&&bytes===POLICY.snapshot_bytes,"complete original immutable snapshot domain");
 return{caseIDs,immutable,required:requiredRuntime(caseIDs)};
}
function comparePosixPathComponents(left,right){
 const a=left.split("/"),b=right.split("/");
 const shared=Math.min(a.length,b.length);
 for(let part=0;part<shared;part++){
  const x=a[part],y=b[part];let i=0,j=0;
  while(i<x.length&&j<y.length){
   const xc=x.codePointAt(i),yc=y.codePointAt(j);
   if(xc!==yc)return xc<yc?-1:1;
   i+=xc>65535?2:1;j+=yc>65535?2:1;
  }
  if(i<x.length||j<y.length)return i===x.length?-1:1;
 }
 return a.length===b.length?0:a.length<b.length?-1:1;
}
function indexContract(index,indexRaw,R,T,A){
 fields(index,["schema","status","input","files","file_count","full_file_bytes","required_top_level_missing","saved_independent_reader_status","original_bytes_reencoded","snapshot_modes_preserved","installed_environment_directory_duplicated","installed_environment_relation","console_is_complete_payload","native_qualification","numerical_comparison_performed","full_PyTorch_qualification"],"complete original INDEX");
 need(index.schema==="heptatorch.nll252.reference-only.complete-retention-index.v1"&&index.status==="RETAINED_ALL_PRESENT_ORIGINAL_BYTES"&&index.original_bytes_reencoded===false&&index.snapshot_modes_preserved===true&&index.installed_environment_directory_duplicated===false&&index.console_is_complete_payload===false&&index.native_qualification===false&&index.numerical_comparison_performed===false&&index.full_PyTorch_qualification===false,"original INDEX storage semantics");
 need(eq(identity(index.input),POLICY.reference_input),"fixed original INDEX input");
 const suffix="/"+POLICY.reference_input.path,inputPath=absolute(index.input.path);
 need(inputPath.endsWith(suffix),"original input path suffix");const repo=absolute(inputPath.slice(0,-suffix.length));
 const retained=absolute(R.archive.path).slice(0,-"/reference-originals.tar.gz".length);
 const output=retained.slice(0,retained.lastIndexOf("/"))+"/nll252-reference-"+T.run_id+"-"+T.run_attempt;
 const rows=index.files;need(Array.isArray(rows)&&rows.length>0&&rows.length<=LIMITS.max_tar_members,"bounded original INDEX rows");
 count(index.file_count,1,LIMITS.max_tar_members,"INDEX count");need(index.file_count===rows.length,"entire INDEX count");
 const fixed=new Map([["package/input.json",POLICY.reference_input],...POLICY.source20.map(p=>["source/"+p.path,p])]);
 const snapshotPrefix="installation/pytorch-reference-installed/",workerPrefix="runtime/reference/worker/";
 const workerNames=new Set([workerPrefix+"REPORT.json",...A.caseIDs.map(x=>workerPrefix+x+"/RESULT.json")]);
 const installs=["pytorch-install.json","pytorch-reference-support-install.json","pytorch-reference-wheel.whl"];
 const names=[],byName=new Map(),snapshots=[],selected=[],descriptors=[];let total=0,snapshotBytes=0,selectedBytes=0;
 for(const row of rows){
  fields(row,["member","path",...IDS,"mode","device","inode","uid","gid"],"whole original INDEX row");
  const name=relative(row.member);identity(row,LIMITS.member_bytes);absolute(row.path);
  need(!byName.has(name)&&name!=="INDEX.json","unique original member domain");
  for(const k of ["mode","device","inode","uid","gid"])need(bigint(row[k],k)>=0n,"original row nonnegative physical metadata");
  need(bigint(row.mode,"mode")<=4095n&&bigint(row.inode,"inode")>0n,"original row mode/inode");
  if(fixed.has(name)){
   const p=fixed.get(name);need(eq(row,p)&&row.path===repo+"/"+p.path,"whole fixed source descriptor");descriptors.push(name);
  }else if(name.startsWith("runtime/")){
   const leaf=relative(name.slice("runtime/".length));need(leaf.split("/")[0]!=="environment"&&row.path===output+"/"+leaf,"original runtime path excludes environment");
   if(name.startsWith(workerPrefix))need(workerNames.has(name),"no new worker case or protocol population");
   selected.push(name);selectedBytes+=row.bytes;
  }else if(name.startsWith(snapshotPrefix)){
   const leaf=relative(name.slice(snapshotPrefix.length)),anchor=A.immutable.get(leaf);need(anchor,"only fixed immutable snapshot member");
   need(row.bytes===anchor.bytes&&row.sha256===anchor.sha256&&bigint(row.mode,"snapshot mode")===BigInt(anchor.mode&~18)&&row.path===repo+"/build/pytorch-reference-installed/"+leaf,"fixed snapshot bytes/hash/read-only mode");
   snapshots.push(leaf);snapshotBytes+=row.bytes;descriptors.push(name);
  }else if(installs.some(x=>name==="installation/"+x)){
   const leaf=name.slice("installation/".length);need(row.path===repo+"/build/"+leaf,"original installation path");
   if(leaf==="pytorch-reference-wheel.whl"){need(row.bytes===POLICY.wheel_bytes&&row.sha256===POLICY.wheel_sha256,"fixed original wheel descriptor");descriptors.push(name);}
   else{selected.push(name);selectedBytes+=row.bytes;}
  }else throw Error("reference-artifact-hosted: member outside original retainer domains");
  names.push(name);byName.set(name,row);total+=row.bytes;need(total<=LIMITS.tar_payload_bytes-H.utf8(indexRaw).length,"full original tar payload count");
 }
 for(const name of fixed.keys())need(byName.has(name),"all original20 source descriptors and input");
 const ordered=["package/input.json",...POLICY.source20.map(p=>"source/"+p.path),...names.filter(n=>n.startsWith("runtime/")).sort(comparePosixPathComponents),
  ...installs.map(x=>"installation/"+x).filter(n=>byName.has(n)),...snapshots.slice().sort(comparePosixPathComponents).map(n=>snapshotPrefix+n)];
 need(same(names,ordered),"complete original retainer order");
 for(const name of names){const bits=name.split("/");for(let k=1;k<bits.length;k++)need(!byName.has(bits.slice(0,k).join("/")),"no regular member is an ancestor");}
 count(index.full_file_bytes,0,LIMITS.tar_payload_bytes,"INDEX total");
 need(index.full_file_bytes===total&&R.file_count===rows.length&&R.full_original_bytes===total,"INDEX/RETENTION whole count/byte equality");
 const top=["runtime/READBACK.json","runtime/reference/REFERENCE.json","runtime/reference/worker/REPORT.json","installation/pytorch-install.json","installation/pytorch-reference-support-install.json","installation/pytorch-reference-wheel.whl"];
 const missingTop=top.filter(n=>!byName.has(n));
 need(same(index.required_top_level_missing,missingTop)&&same(R.required_top_level_missing,missingTop)&&same(index.saved_independent_reader_status,R.saved_independent_reader_status),"exact original missing/status relation");
 const declaredComplete=missingTop.length===0&&index.saved_independent_reader_status==="COMPLETE_STOPPED_FIXED_REFERENCE_ORIGINALS_ONLY";
 need(R.status===(declaredComplete?"SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER":"SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER"),"original retention status unchanged");
 const missing=A.required.filter(n=>!byName.has(n)),snapshotComplete=snapshots.length===A.immutable.size&&snapshots.every(n=>A.immutable.has(n));
 need(selected.every(n=>byName.get(n).bytes<=LIMITS.returned_member_bytes)&&selected.length+6<=LIMITS.max_returned_files&&selectedBytes<=LIMITS.returned_total_bytes,"original selected return domain bounds");
 return{byName,names,rows,selected,descriptors,total,missingTop,missing,declaredComplete,snapshotComplete,snapshotBytes,snapshotCount:snapshots.length,selectedBytes};
}
function newContext(v,T){
 fields(v,["GITHUB_REPOSITORY","GITHUB_WORKSPACE","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_SHA","GITHUB_JOB"],"original consumer environment");
 need(v.GITHUB_REPOSITORY===POLICY.repository&&v.GITHUB_RUN_ID===String(T.run_id)&&v.GITHUB_RUN_ATTEMPT===String(T.run_attempt)&&v.GITHUB_SHA===T.head_sha&&v.GITHUB_JOB==="return-fixed-reference-artifact","new consumer distinct context");
 return absolute(v.GITHUB_WORKSPACE)+"/reference-artifact-return-"+T.run_id+"-"+T.run_attempt;
}
function manifestHead(M,CB,T,physical){
 fields(M,["schema","status","target","artifact","new_consumer_context","program","input","registration_source","retention_receipt_source","API_response_count","logical_bodies","logical_body_count","complete_returned_original_bytes","physical_parts","original_INDEX_identity","original_RETENTION_identity","archive","outer_ZIP","inner_tar_summary","missing_required_originals","original_retention_status","original_readback_status","descriptor_only","original_exact_integer_and_other_raw_lexemes_preserved","local_payloads_not_Git_blobs_or_published_refs","original_Control_FAIL_unchanged","old_Control_target_reused","original_reference_worker_not_executed","native_qualification","numerical_comparison_performed","full_PyTorch_qualification"],"complete original transport MANIFEST");
 need(M.schema===PRODUCER_SCHEMA+".manifest"&&["COMPLETE_STORAGE_ONLY_REFERENCE_ORIGINAL_BYTES","INCOMPLETE_REFERENCE_TASK_ALL_PRESENT_ORIGINAL_BYTES_PRESERVED"].includes(M.status)&&same(M.target,CB.value.target)&&same(M.artifact,CB.value.artifact),"manifest original target/artifact/status");
 need(eq(exactID(M.program),SOURCES.consumer)&&eq(exactID(M.input),CB.inputPin)&&same(M.registration_source,CB.value.registration_source)&&same(M.retention_receipt_source,CB.value.retention_receipt_source),"manifest full original program/input/authority binding");
 need(M.API_response_count===4&&M.original_exact_integer_and_other_raw_lexemes_preserved===true&&M.local_payloads_not_Git_blobs_or_published_refs===true&&M.original_Control_FAIL_unchanged===true&&M.old_Control_target_reused===false&&M.original_reference_worker_not_executed===true&&M.native_qualification===false&&M.numerical_comparison_performed===false&&M.full_PyTorch_qualification===false,"manifest storage-only statements");
 const root=newContext(M.new_consumer_context,T);need(T.run_id!==M.target.run_id,"consumer is not original reference run");
 need(Array.isArray(M.logical_bodies)&&M.logical_bodies.length>=6&&M.logical_bodies.length<=LIMITS.max_returned_files&&M.logical_body_count===M.logical_bodies.length,"logical file count bound600");
 count(M.complete_returned_original_bytes,0,LIMITS.returned_total_bytes,"returned original total");
 need(Array.isArray(M.physical_parts)&&physical.size<=M.physical_parts.length&&M.physical_parts.length>0&&M.physical_parts.length<=PHYSICAL_PART_MAX,"physical part count derived independently of logical600");
 const paths=new Set(),roles=new Set(),byPath=new Map(),missingPhysical=[];
 for(let i=0;i<M.physical_parts.length;i++){
  const p=M.physical_parts[i];fields(p,["path","identity","physical","role"],"complete physical row");exactID(p.identity,PART);
  need(p.path==="parts/"+p.identity.blob_sha+".utf8"&&p.role==="reference-return-part-"+String(i).padStart(6,"0")&&!paths.has(p.path)&&!roles.has(p.role),"physical content-name/first-seen ordinal");
  const observed=physical.get(p.role);if(observed)need(eq(observed.identity,p.identity),"available physical group identity");else missingPhysical.push(p.role);
  recordedPhysical(p.physical,p.identity,384);paths.add(p.path);roles.add(p.role);byPath.set(p.path,p);
 }
 exactID(M.original_INDEX_identity,LIMITS.index_bytes);exactID(M.original_RETENTION_identity,LIMITS.retention_bytes);
 for(const role of physical.keys())need(roles.has(role),"no physical group outside complete manifest");
 return{root,byPath,missingPhysical};
}
function transportReceipt(R,M,manifestIdentity){
 fields(R,["schema","status","complete_raw_return_packet_set","manifest","original_target","artifact","current_context","API_response_count","archive_GETs","archive_body_GETs","complete_ZIP_and_inner_gzip_tar_read","root_returned_logical_bodies","root_returned_original_bytes","all_packet_bytes_limit","descriptor_only_large_bodies_not_root_raw","original_task_qualifications_not_upgraded","storage_only","native_qualification","numerical_comparison_performed","original_Control_FAIL_unchanged","reference_budgets_unchanged"],"complete original transport RECEIPT");
 need(R.schema===PRODUCER_SCHEMA+".receipt"&&R.status===M.status&&R.complete_raw_return_packet_set===true&&eq(exactID(R.manifest,LIMITS.manifest_bytes),manifestIdentity)&&same(R.original_target,M.target)&&same(R.artifact,M.artifact)&&same(R.current_context,M.new_consumer_context),"receipt complete manifest binding");
 need(R.API_response_count===4&&R.archive_GETs===1&&R.archive_body_GETs===1&&R.complete_ZIP_and_inner_gzip_tar_read===true&&R.root_returned_logical_bodies===M.logical_body_count&&R.root_returned_original_bytes===M.complete_returned_original_bytes&&R.all_packet_bytes_limit===LIMITS.console_bytes,"receipt counts/exact original GET count");
 need(R.descriptor_only_large_bodies_not_root_raw===true&&R.original_task_qualifications_not_upgraded===true&&R.storage_only===true&&R.native_qualification===false&&R.numerical_comparison_performed===false&&R.original_Control_FAIL_unchanged===true&&R.reference_budgets_unchanged===true,"receipt no transferred qualification");
}
 function utf8(bytes){let result="";for(let i=0;i<bytes.length;){const a=bytes[i++];let cp,n,min;if(a<128){cp=a;n=0;min=0;}else if(a>=194&&a<=223){cp=a&31;n=1;min=128;}else if(a>=224&&a<=239){cp=a&15;n=2;min=2048;}else if(a>=240&&a<=244){cp=a&7;n=3;min=65536;}else throw Error("invalid UTF8 lead");for(let k=0;k<n;k++){need(i<bytes.length&&(bytes[i]&192)===128,"invalid UTF8 continuation");cp=(cp<<6)|(bytes[i++]&63);}need(cp>=min&&cp<=1114111&&!(cp>=55296&&cp<=57343),"noncanonical UTF8");result+=String.fromCodePoint(cp);}return result;}
async function reconstructLogical(IO,desc,byPath,physical,G,reads,used,firstSeen){
 fields(desc,["logical_path","original_identity","encoding","encoded_identity","parts","origin","original_bytes_not_reserialized"],"complete logical body");
 relative(desc.logical_path);exactID(desc.original_identity,LIMITS.returned_member_bytes);
 exactID(desc.encoded_identity,4*Math.ceil(LIMITS.returned_member_bytes/3));
 need(["utf-8","base64"].includes(desc.encoding)&&desc.original_bytes_not_reserialized===true&&Array.isArray(desc.parts)&&desc.parts.length>0&&desc.parts.length<=PHYSICAL_PART_MAX,"original logical encoding/partition");
 if(desc.encoding==="utf-8")need(eq(desc.original_identity,desc.encoded_identity),"UTF8 original and encoded whole identities");
 else need(desc.encoded_identity.bytes===4*Math.ceil(desc.original_identity.bytes/3),"exact canonical base64 body length");
 const texts=[],pins=[];let offset=0;
 for(let n=0;n<desc.parts.length;n++){
  const p=desc.parts[n];fields(p,["index","encoded_offset","encoded_bytes","physical"],"logical part");
  count(p.index,0,PHYSICAL_PART_MAX-1,"logical index");count(p.encoded_offset,0,desc.encoded_identity.bytes,"logical offset");count(p.encoded_bytes,0,PART,"logical part bytes");
  need(p.index===n&&p.encoded_offset===offset&&object(p.physical)&&same(byPath.get(p.physical.path),p.physical),"ordered exact physical part reference");
  const observed=physical.get(p.physical.role);need(observed&&eq(observed.identity,p.physical.identity)&&observed.pin.bytes===p.encoded_bytes,"persisted physical part identity");
  if(desc.encoded_identity.bytes===0)need(n===0&&desc.parts.length===1&&p.encoded_bytes===0,"one actual empty part");
  else need(p.encoded_bytes>0,"nonempty body has no empty parts");
  const raw=await whole(IO,observed.pin,reads,PART);need(H.utf8(raw).length===p.encoded_bytes,"exact encoded physical bytes");
  if(desc.encoding==="base64")need(/^[A-Za-z0-9+/=]*$/.test(raw),"base64 parts remain ASCII");
  texts.push(raw);pins.push({ordinal:n,encoded_byte_offset:offset,pin:observed.pin});offset+=p.encoded_bytes;
  if(!used.has(p.physical.path)){firstSeen.push(p.physical.path);used.add(p.physical.path);}
 }
 let encoded=texts.join("");texts.length=0;
 need(offset===desc.encoded_identity.bytes&&eq(H.identity(encoded),desc.encoded_identity),"whole encoded logical identity");
 const bytes=desc.encoding==="utf-8"?H.utf8(encoded):G.decodeBase64(encoded);
 need(eq(H.identity(bytes),desc.original_identity),"complete original logical binary identity");
 if(desc.encoding==="utf-8")need(!encoded.includes("\0"),"producer NUL text must be base64");
 else{
  let text=null;try{text=utf8(bytes);}catch(e){if(!["invalid UTF8 lead","reference-artifact-hosted: invalid UTF8 continuation","reference-artifact-hosted: noncanonical UTF8"].includes(String(e?.message||e)))throw e;}
  need(text===null||text.includes("\0"),"original base64 branch only binary or NUL text");text=null;
 }
 return{encoded,bytes,pins};
}
function logicalStorage(desc,pins){
 const one=pins.length===1?pins[0].pin:null;
 return{schema:SCHEMA+".original-logical-storage",logical_path:desc.logical_path,original_identity:desc.original_identity,
  encoding:desc.encoding,encoded_identity:desc.encoded_identity,
  storage:one?"whole-encoded-file":"complete-shared-encoded-parts",encoded_whole_pin:one,
  full_original_UTF8_pin:desc.encoding==="utf-8"&&one?one:null,
  encoded_parts:pins,all_original_bytes_verified:true,original_body_reencoded:false,
  original_binary_identity_is_not_base64_carrier_identity:desc.encoding==="base64",
  logical_whole_hash_is_not_an_uncreated_Git_blob:true,origin:desc.origin};
}
function validateStorageClaims(M,R,D,indexRaw,retentionRaw,consumerRoot){
 sourceFact(M.archive,{bytes:M.artifact.bytes,sha256:M.artifact.sha256,blob_sha:M.archive.blob_sha},consumerRoot+"/artifact.zip",256);
 fields(M.outer_ZIP,["files","all_three_members_read","all_CRC_complete","physical_EOF","no_extraction_paths_from_untrusted_names"],"original outer ZIP statement");
 need(M.outer_ZIP.all_three_members_read===true&&M.outer_ZIP.all_CRC_complete===true&&M.outer_ZIP.physical_EOF===true&&M.outer_ZIP.no_extraction_paths_from_untrusted_names===true&&Array.isArray(M.outer_ZIP.files)&&M.outer_ZIP.files.length===3,"complete original ZIP statement");
 const expected=new Map([["reference-originals.tar.gz",identity(R.archive)],["INDEX.json",H.identity(indexRaw)],["RETENTION.json",H.identity(retentionRaw)]]),seen=new Set();
 let previous=-1;
 for(const row of M.outer_ZIP.files){
  fields(row,["member","identity","path","mode","physical","CRC32","compression","compressed_bytes","header_offset","compressed_stream_check"],"outer member descriptor");
  need(expected.has(row.member)&&!seen.has(row.member)&&eq(exactID(row.identity,LIMITS.inner_archive_bytes),expected.get(row.member))&&row.path===consumerRoot+"/outer/"+row.member&&row.mode===384,"original ZIP three identities/path/mode");
  recordedPhysical(row.physical,row.identity,384);count(row.CRC32,0,4294967295,"ZIP CRC32");need([0,8].includes(row.compression),"original ZIP method");
  count(row.compressed_bytes,0,M.artifact.bytes,"ZIP compressed bytes");count(row.header_offset,0,M.artifact.bytes-1,"ZIP header offset");
  need(row.header_offset>previous&&(previous>=0||row.header_offset===0),"original ZIP physical order/no prefix");previous=row.header_offset;
  fields(row.compressed_stream_check,["compressed_bytes","bytes","CRC32","full_compressed_stream_EOF"],"independent CI ZIP stream check");
  need(row.compressed_stream_check.compressed_bytes===row.compressed_bytes&&row.compressed_stream_check.bytes===row.identity.bytes&&row.compressed_stream_check.CRC32===row.CRC32&&row.compressed_stream_check.full_compressed_stream_EOF===true,"same complete ZIP stream statement");
  seen.add(row.member);
 }
 fields(M.inner_tar_summary,["regular_members","payload_bytes","gzip_decoded_bytes","local_PAX_bytes","whole_gzip_CRC_and_EOF","exact_order_and_no_duplicates","zero_tar_padding_and_end","inner_INDEX_equal"],"whole original inner tar summary");
 const S=M.inner_tar_summary;count(S.regular_members,1,LIMITS.max_tar_members+1,"inner regular members");
 count(S.payload_bytes,0,LIMITS.tar_payload_bytes,"inner payload bytes");count(S.gzip_decoded_bytes,0,LIMITS.tar_decoded_bytes,"decoded tar bound");count(S.local_PAX_bytes,0,16777216,"original PAX budget");
 need(S.regular_members===D.rows.length+1&&S.payload_bytes===D.total+H.utf8(indexRaw).length&&S.gzip_decoded_bytes>=S.payload_bytes&&S.gzip_decoded_bytes%10240===0&&S.whole_gzip_CRC_and_EOF===true&&S.exact_order_and_no_duplicates===true&&S.zero_tar_padding_and_end===true&&S.inner_INDEX_equal===true,"consistent whole inner tar statements, not HOSTED archive bytes");
 fields(M.descriptor_only,["exact_member_list_source","fixed_source_twenty","fixed_package_input","wheel_member","snapshot_prefix","snapshot_present_members","snapshot_present_bytes","snapshot_complete","all_present_payloads_read_and_identity_verified_in_this_CI","root_obtains_large_carrier_or_source_member_raw_from_console","root_previous_Git_source_reads_do_not_recreate_original_live_entities"],"descriptor-only original population");
 const d=M.descriptor_only;
 need(d.exact_member_list_source==="outer/INDEX.json, all members except returned original/tar members"&&same(d.fixed_source_twenty,POLICY.source20)&&same(d.fixed_package_input,POLICY.reference_input)&&d.wheel_member==="installation/pytorch-reference-wheel.whl"&&d.snapshot_prefix==="installation/pytorch-reference-installed/"&&d.snapshot_present_members===D.snapshotCount&&d.snapshot_present_bytes===D.snapshotBytes&&d.snapshot_complete===D.snapshotComplete&&d.all_present_payloads_read_and_identity_verified_in_this_CI===true&&d.root_obtains_large_carrier_or_source_member_raw_from_console===false&&d.root_previous_Git_source_reads_do_not_recreate_original_live_entities===true,"source/wheel/snapshot are descriptors, not returned HOSTED raw");
 need(same(M.missing_required_originals,D.missing)&&M.original_retention_status===R.status&&M.original_readback_status===R.saved_independent_reader_status,"whole original missing/status facts");
 const complete=D.missing.length===0&&D.snapshotComplete&&D.declaredComplete&&M.target.run_conclusion==="success"&&M.target.job_conclusion==="success";
 need(M.status===(complete?"COMPLETE_STORAGE_ONLY_REFERENCE_ORIGINAL_BYTES":"INCOMPLETE_REFERENCE_TASK_ALL_PRESENT_ORIGINAL_BYTES_PRESERVED"),"original source-task outcome never upgraded");
 return complete;
}
function validateFailure(F,CB,T){
 const base=["schema","status","error","complete_raw_return_packet_set","whole_archive_already_verified","archive","tar_summary","partial_original_files_are_preserved_not_promoted","original_Control_FAIL_unchanged","reference_budgets_unchanged","old_Control_target_reused","native_qualification","numerical_comparison_performed","original_reference_worker_not_executed"];
 fields(F,Object.hasOwn(F,"network")?base.concat("network"):base,"original sole FAILURE");
 need(F.schema===PRODUCER_SCHEMA+".failure"&&F.status==="INCOMPLETE_FIXED_REFERENCE_ARTIFACT_RETURN"&&typeof F.error==="string"&&F.complete_raw_return_packet_set===false&&typeof F.whole_archive_already_verified==="boolean"&&F.partial_original_files_are_preserved_not_promoted===true&&F.original_Control_FAIL_unchanged===true&&F.reference_budgets_unchanged===true&&F.old_Control_target_reused===false&&F.native_qualification===false&&F.numerical_comparison_performed===false&&F.original_reference_worker_not_executed===true,"original failure unpromoted");
 if(F.archive!==null){const suffix="/reference-artifact-return-"+T.run_id+"-"+T.run_attempt+"/artifact.zip";need(absolute(F.archive.path).endsWith(suffix),"failure observed consumer output suffix");sourceFact(F.archive,{bytes:CB.value.artifact.bytes,sha256:CB.value.artifact.sha256,blob_sha:F.archive.blob_sha},F.archive.path,256);}

 if(F.whole_archive_already_verified)need(F.archive!==null&&object(F.tar_summary),"verified carrier statement has its full descriptors");
 if(Object.hasOwn(F,"network")){
  fields(F.network,["archive_GETs","archive_body_GETs","downloaded_bytes","safe_request_records"],"original failure network counters");
  count(F.network.archive_GETs,0,1,"original archive attempts");count(F.network.archive_body_GETs,0,1,"original archive body attempts");count(F.network.downloaded_bytes,0,CB.value.artifact.bytes+LIMITS.stream_block_bytes,"original bounded attempted download");
  need(Array.isArray(F.network.safe_request_records),"original safe request records");
 }
 return{status:F.status,error:F.error,whole_archive_reported_verified:F.whole_archive_already_verified,complete_raw_return_packet_set:false};
}
async function readAndSave(IO,inputPin,capturePin,onSeal){
 need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","immutable IO and awaited per-pin journal");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),untrusted=JSON.parse(inputRaw);
 need(untrusted.binding_status==="BOUND_REAL_CONSUMER_METADATA","UNBOUND hosted reader: no capture read or output permitted");
 need(same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}),"caller must provide reviewed evidence IO without a raw-body/global-store cache");
 const codecRaw=await whole(IO,LIBRARIES.strict_integer_codec,reads);
 const J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H),I=J.parseBody(inputRaw).value;
 fields(I,["schema","binding_status","program","sources","libraries","producer_policy","producer_limits","registered_target","consumer_target","capture_spec","consumer_bound_input","consumer_workflow","persistence_prefix","capture","actual_execution_claimed","max_terminal_bytes","max_wrapper_bytes","flat_UTF8_limit","physical_part_bytes","qualification_boundary","readback_contract"],"whole hosted input");
 need(I.schema===SCHEMA+".input"&&I.binding_status==="BOUND_REAL_CONSUMER_METADATA"&&same(I.sources,SOURCES)&&same(I.libraries,LIBRARIES)&&same(I.producer_policy,POLICY)&&same(I.producer_limits,LIMITS)&&I.capture===null&&I.actual_execution_claimed===false,"fixed source-only reader input");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.flat_UTF8_limit===FLAT&&I.physical_part_bytes===PART,"unchanged capture/storage caps");
 need(same(I.qualification_boundary,{storage_only:true,native_qualification:false,numerical_comparison:false,full_PyTorch_qualification:false,original_Control_target_reused:false,reference_budgets_changed:false}),"no borrowed qualifications");
 need(same(I.readback_contract,{whole_and_parts_capture:true,original_packet_bytes:2097152,logical_files:600,physical_parts_derived_max:PHYSICAL_PART_MAX,one_group_at_a_time:true,raw_originals_never_JSON_reserialized:true,per_pin_awaited_journal:true,zero_global_evidence_cache_required:true,external_durable_once_required:true}),"fixed complete storage contract");
 const TARGET=I.consumer_target,SPEC=I.capture_spec;
 fields(TARGET,["repository","ref","head_sha","run_id","job_id","run_attempt","workflow_path","workflow_name","job_name","capture_prefix"],"future real consumer target");
 for(const k of ["run_id","job_id","run_attempt"])count(TARGET[k],1,Number.MAX_SAFE_INTEGER,k);
 const base="continuation/nll252_reference_artifact_return_v1/",actual=base+"actual-return-run"+TARGET.run_id+"-job"+TARGET.job_id+"/";
 need(TARGET.repository===POLICY.repository&&TARGET.ref==="refs/heads/"+POLICY.branch&&/^[0-9a-f]{40}$/.test(TARGET.head_sha)&&typeof TARGET.workflow_name==="string"&&TARGET.workflow_name.length>0&&typeof TARGET.job_name==="string"&&TARGET.job_name.length>0&&TARGET.workflow_path.startsWith(".github/workflows/")&&TARGET.capture_prefix===actual+"capture/"+TARGET.head_sha+"/"+TARGET.job_id+"/","actual consumer target namespace");
 need(same(SPEC,{run:TARGET.run_id,job:TARGET.job_id,head:TARGET.head_sha,workflow_path:TARGET.workflow_path,job_name:TARGET.job_name,prefix:TARGET.capture_prefix})&&I.persistence_prefix===actual+"root-original-readback-v1/","exact actual capture spec/output");
 need(capturePin&&capturePin.path===TARGET.capture_prefix+"capture.json","sole real capture pin before capture read");
 pin(I.program);need(I.program.path===base+"hosted-readback-v1/read_and_save.js","fixed hosted program path");
 await whole(IO,I.program,reads);pin(I.registered_target);pin(I.consumer_bound_input);pin(I.consumer_workflow);
 need(I.registered_target.path===actual+"registered-target.json"&&I.consumer_workflow.path===TARGET.workflow_path,"actual registration/workflow paths");
 const registeredRaw=await whole(IO,I.registered_target,reads),R=J.parseBody(registeredRaw).value;
 fields(R,["schema","repository","target","spec","consumer_program","consumer_input","workflow","actual_run_metadata","actual_jobs_metadata","actual_job_metadata","original_log_GETs","actual_entry_calls","maximum_original_log_GETs","maximum_original_entry_calls","qualification_claimed","on_lost_return"],"future observed consumer registration");
 need(R.schema===SCHEMA+".registered-consumer"&&R.repository===POLICY.repository&&same(R.target,TARGET)&&same(R.spec,SPEC)&&same(R.consumer_program,SOURCES.consumer)&&same(R.consumer_input,I.consumer_bound_input)&&same(R.workflow,I.consumer_workflow)&&R.original_log_GETs===0&&R.actual_entry_calls===0&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.qualification_claimed===false&&R.on_lost_return==="CLOSED_NO_RETRY","immutable observed consumer registration, not fabricated old release");
 const rr=R.actual_run_metadata,rj=R.actual_job_metadata,rjs=R.actual_jobs_metadata;
 need(object(rr)&&object(rj)&&object(rjs)&&Array.isArray(rjs.jobs)&&same(rjs.jobs.filter(x=>x.id===TARGET.job_id),[rj])&&rjs.total_count===rjs.jobs.length,"whole observed jobs and explicit target projection");
 need(rr.id===TARGET.run_id&&rr.head_sha===TARGET.head_sha&&rr.run_attempt===TARGET.run_attempt&&rr.path===TARGET.workflow_path&&rr.name===TARGET.workflow_name&&rr.head_branch===POLICY.branch&&rj.id===TARGET.job_id&&rj.run_id===TARGET.run_id&&rj.head_sha===TARGET.head_sha&&rj.run_attempt===TARGET.run_attempt&&rj.name===TARGET.job_name&&rj.workflow_name===TARGET.workflow_name,"genuine registration identity, queued state is historical");
 need(["push","workflow_dispatch"].includes(rr.event)&&rr.repository?.full_name===POLICY.repository&&rr.head_repository?.full_name===POLICY.repository&&rj.head_branch===POLICY.branch,"genuine registration event/nonfork branch");
 await whole(IO,SOURCES.consumer,reads);await whole(IO,SOURCES.packet_source,reads);await whole(IO,SOURCES.capture_helper,reads);
 const templateRaw=await whole(IO,SOURCES.consumer_template,reads),producerTemplate=J.parseBody(templateRaw).value;
 need(producerTemplate.binding_status==="UNBOUND_NO_NETWORK"&&same(producerTemplate.policy,POLICY)&&same(producerTemplate.limits,LIMITS)&&same(producerTemplate.program,SOURCES.consumer),"unchanged original UNBOUND consumer source authority");
 const boundRaw=await whole(IO,I.consumer_bound_input,reads),bound=J.parseBody(boundRaw).value;
 fields(bound,["schema","binding_status","program","policy","limits","target","artifact","registration_source","retention_receipt_source","qualification_boundary"],"whole actual consumer input");
 need(bound.schema===PRODUCER_SCHEMA+".input"&&bound.binding_status==="BOUND_REAL_METADATA"&&same(bound.program,SOURCES.consumer)&&same(bound.policy,POLICY)&&same(bound.limits,LIMITS)&&same(bound.qualification_boundary,producerTemplate.qualification_boundary),"fixed actual consumer program/policy/limits");
 validateOriginalTarget(bound.target,bound.artifact);need(bound.target.run_id!==TARGET.run_id,"two separate real runs");
 pin(bound.registration_source);pin(bound.retention_receipt_source);await whole(IO,I.consumer_workflow,reads);
 const originalRegistryRaw=await whole(IO,bound.registration_source,reads),OR=J.parseBody(originalRegistryRaw).value;
 fields(OR,["schema","repository","target","artifact","reference_authorities","metadata_source_pins","qualification_claimed"],"original reference artifact binding");
 need(OR.schema===PRODUCER_SCHEMA+".actual-original-binding"&&OR.repository===POLICY.repository&&same(OR.target,bound.target)&&same(OR.artifact,bound.artifact)&&OR.qualification_claimed===false&&same(OR.reference_authorities,Object.fromEntries(["reference_program","reference_input","reference_workflow","reference_retention"].map(k=>[k,POLICY[k]]))),"whole original reference registration");
 fields(OR.metadata_source_pins,["run","jobs","artifact"],"three genuine original registration responses");
 const originalMetadata=[],OV={};
 for(const kind of ["run","jobs","artifact"]){const p=pin(OR.metadata_source_pins[kind]),raw=await whole(IO,p,reads,LIMITS.api_response_bytes);OV[kind]=J.parseBody(raw).value;originalMetadata.push({kind,pin:p,raw});}
 need(OV.jobs?.total_count===1&&Array.isArray(OV.jobs.jobs)&&OV.jobs.jobs.length===1&&OV.jobs.jobs[0].id===bound.target.job_id,"explicit original job projection");
 validateOriginalAPIs({...OV,job:OV.jobs.jobs[0]},bound.target,bound.artifact);
 const retentionSourceRaw=await whole(IO,bound.retention_receipt_source,reads,LIMITS.retention_bytes),retentionSource=J.parseBody(retentionSourceRaw).value;
 originalReceipt(retentionSource,bound.target);
 const CB={value:bound,inputPin:I.consumer_bound_input};
 const sourceInput=J.parseBody(await whole(IO,SOURCES.reference_input,reads,LIMITS.index_bytes)).value;
 const plan=J.parseBody(await whole(IO,SOURCES.plan,reads,LIMITS.index_bytes)).value;
 const wheelSource=J.parseBody(await whole(IO,SOURCES.wheel_anchor_carrier,reads)).value;
 need(wheelSource.schema==="heptatorch.fixed-original-wheel-manifest.source-carrier.v1"&&same(wheelSource.original_source,SOURCES.wheel_anchor)&&wheelSource.exact_whole_source_reconstruction===true&&wheelSource.original_source_bytes_reencoded===false&&wheelSource.source_use_only===true&&eq(wheelSource.carrier.identity,SOURCES.wheel_anchor),"fixed existing source carrier, not a new archive acquisition");
 const wheelPath=SOURCES.wheel_anchor_carrier.path.slice(0,-"SOURCE.json".length)+"complete-original-wheel-manifest.json";
 const wheelRaw=await carrier(IO,wheelSource.carrier,wheelPath,LIMITS.index_bytes,reads,J);
 const A=authorityDomain(sourceInput,plan,J.parseBody(wheelRaw).value);
 const gzipRaw=await whole(IO,LIBRARIES.gzip_decoder,reads),decoderRaw=await whole(IO,LIBRARIES.console_decoder,reads);
 const G=Function("return ("+gzipRaw+"\n)")()(H),decoder=Function(decoderRaw+";return decoderFactory;")()(H,G);
 const OUTPUT=I.persistence_prefix;
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&
  C.run===TARGET.run_id&&C.job===TARGET.job_id&&C.head===TARGET.head_sha&&C.run_attempt===TARGET.run_attempt&&
  C.workflow_path===TARGET.workflow_path&&C.job_name===TARGET.job_name&&C.prefix===TARGET.capture_prefix&&
  C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&
  ["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&
  C.intent.path===TARGET.capture_prefix+"capture-intent.json","one original exact target capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===TARGET.repository&&
  ["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],SPEC[k]))&&
  intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&
  intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"complete original capture intent");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(object(run)&&object(job)&&run.id===TARGET.run_id&&run.head_sha===TARGET.head_sha&&
  run.path===TARGET.workflow_path&&run.name===TARGET.workflow_name&&run.run_attempt===TARGET.run_attempt&&
  run.head_branch===TARGET.ref.slice("refs/heads/".length)&&run.status==="completed"&&typeof run.conclusion==="string"&&
  job.id===TARGET.job_id&&job.run_id===TARGET.run_id&&job.head_sha===TARGET.head_sha&&job.run_attempt===TARGET.run_attempt&&
  job.name===TARGET.job_name&&job.workflow_name===TARGET.workflow_name&&job.status==="completed"&&typeof job.conclusion==="string"&&
  Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&
  C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),
  "both actual run and job completed with original exact head/workflow/conclusions");
 need(run.event===rr.event&&run.repository?.full_name===POLICY.repository&&run.head_repository?.full_name===POLICY.repository&&job.head_branch===POLICY.branch,"actual event/nonfork branch equals immutable registration");
 const wrapperRaw=await carrier(IO,C.wrapper,TARGET.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),
  wp=J.parseBody(wrapperRaw),tool=wp.value;
 let terminalRaw=null;
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&object(tool)&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original terminal response");
  terminalRaw=await carrier(IO,C.terminal,TARGET.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"the whole original tool content equals the whole terminal");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||
  tool.structuredContent.content.length===0),"explicit transport stop, no fabricated terminal");
 let sealOrdinal=0;const sealed=[];
 async function put(path,raw,kind){
  relative(path);need(path.startsWith(OUTPUT)&&typeof raw==="string","new immutable output scope");
  const expected=H.identity(raw);let p;
  try{
   p=await IO.put(path,raw);need(p.path===path&&eq(p,expected),"new immutable physical three identity");
   const exactPin=pin(p);await onSeal({schema:SCHEMA+".sealed-pin",ordinal:sealOrdinal++,kind,pin:exactPin});
   const back=await IO.read(exactPin);need(back===raw&&eq(H.identity(back),expected),"whole readback after durable pin journal");
   sealed.push(exactPin);return exactPin;
  }catch(e){throw new CustodyFailure("immutable put/journal/readback stopped: "+String(e?.message||e));}
 }
 async function complete(path,raw,kind){
  need(typeof raw==="string","complete UTF8 raw or actual empty body");const full=H.identity(raw);
  if(full.bytes<=FLAT){
   let size=0;for(const p of pieces(raw))size+=H.utf8(p).length;need(size===full.bytes,"canonical whole UTF8 before flat save");
   return{identity:full,storage:"whole-file",pin:await put(path,raw,kind)};
  }
  const rows=[];let offset=0,chars=0;
  for(const part of pieces(raw)){
   const p=await put(path+".parts/"+String(rows.length).padStart(4,"0")+".txt",part,kind+"-part");
   need(p.bytes<=PART&&raw.slice(chars,chars+part.length)===part,"complete codepoint-safe physical piece");
   rows.push({ordinal:rows.length,byte_offset:offset,pin:p});offset+=p.bytes;chars+=part.length;
  }
  need(rows.length>0&&offset===full.bytes&&chars===raw.length,"whole original represented by real parts");
  const m={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:path,whole_identity:full,parts:rows,whole_forward_join_verified:true,partial_body_not_substituted:true};
  return{identity:full,storage:"complete-UTF8-parts",manifest:await put(path+".complete-manifest.json",json(m),kind+"-manifest"),parts:rows};
 }
 const originals={};
 originals.capture=await complete(OUTPUT+"capture-original.json",captureRaw,"original-capture");
 originals.intent=await complete(OUTPUT+"capture-intent-original.json",intentRaw,"original-intent");
 originals.registration=await complete(OUTPUT+"registered-consumer-original.json",registeredRaw,"original-consumer-registration");
 originals.consumer_input=await complete(OUTPUT+"consumer-input-original.json",boundRaw,"original-bound-consumer-input");
 originals.reference_registration=await complete(OUTPUT+"reference-artifact-registration-original.json",originalRegistryRaw,"original-reference-registration");
 originals.reference_retention_log_payload=await complete(OUTPUT+"reference-RETENTION-log-payload.json",retentionSourceRaw,"original-retention-source-payload");
 originals.reference_registration_metadata={};
 for(const x of originalMetadata){originals.reference_registration_metadata[x.kind]=await complete(OUTPUT+"registration-API/"+x.kind+".json",x.raw,"original-registration-API");x.raw=null;}
 originals.tool_response=await complete(OUTPUT+"tool-response-original.json",wrapperRaw,"original-tool-response");
 if(terminalRaw!==null)originals.terminal=await complete(OUTPUT+"complete-terminal-original.txt",terminalRaw,"original-terminal");
 const physical=new Map(),special=new Map(),groupsSaved=[],errors=[],logicalBodies=[];
 let framing=null,protocolValid=false,taskComplete=false,domainSummary=null,failureSummary=null;
 if(terminalRaw!==null){
  framing=collectPackets(terminalRaw,J);
  if(framing.error)errors.push(framing.error);
  if(framing.truncated_final_json){const t=framing.truncated_final_json;originals.truncated_final_packet_json=await complete(OUTPUT+"truncated-final-packet-json.txt",terminalRaw.slice(t.start,t.end),"original-incomplete-packet-fragment");}
  for(let ordinal=0;ordinal<framing.groups.length;ordinal++){
   const group=framing.groups[ordinal],label=String(ordinal).padStart(4,"0"),packetRaw=group.lines.join("\n")+"\n";
   const packet=await complete(OUTPUT+"packets/"+label+".normalized-packet.txt",packetRaw,"normalized-observed-packet");
   const span=await complete(OUTPUT+"packets/"+label+".timestamped-span.txt",terminalRaw.slice(group.start,group.end),"original-timestamped-packet-span");
   const record={ordinal,role:group.role,declared_identity:group.header.identity,declared_encoded_identity:group.header.encoded_identity??null,
    observed_parts:group.parts_seen,expected_parts:group.header.parts,whole_group_available:group.complete,
    normalized_packet:packet,original_timestamped_span:span,start_line:group.start_line,end_line:group.end_line,
    normalized_packet_is_log_derived_not_a_separate_original_file:true,payload:null,decode_error:null};
   groupsSaved.push(record);
   if(!group.complete)continue;
   let decoded;
   try{
    // collectPackets has already enforced this role's bound BEFORE decoder allocation.
    const result=decoder.decode(packetRaw,"OWNED_LEAF");
    need(result.indexes.length===0&&result.missing.length===0&&result.rows.length+result.binary.length===1,"one complete physical group only");
    decoded=result.rows[0]||result.binary[0];
    need(decoded.role===group.role&&eq(decoded.identity,group.header.identity),"complete physical decoded identity");
   }catch(e){if(e instanceof CustodyFailure)throw e;record.decode_error=String(e?.message||e);errors.push({code:"INVALID_COMPLETE_GROUP",role:group.role,message:record.decode_error});continue;}
   const isUTF8=typeof decoded.raw==="string",raw=isUTF8?decoded.raw:decoded.base64;
   const saved=await complete(OUTPUT+"transport/"+label+(isUTF8?".utf8":".base64"),raw,"complete-decoded-original-group");
   record.payload={original_identity:decoded.identity,encoding:isUTF8?"utf-8":"base64",storage:saved,
    original_body_reencoded:false,binary_identity_separate_from_carrier:!isUTF8};
   if(!isUTF8){errors.push({code:"NON_UTF8_PRODUCER_PHYSICAL_GROUP",role:group.role,message:"Verified original binary saved; producer physical parts and JSON metadata must be UTF8."});continue;}
   if(/^reference-return-part-/.test(group.role)){
    need(saved.storage==="whole-file"&&saved.pin.bytes<=PART,"one original physical part remains one saved whole blob");
    physical.set(group.role,{role:group.role,identity:decoded.identity,pin:saved.pin});
   }else special.set(group.role,{identity:decoded.identity,storage:saved,raw});
   decoded=null;
  }
  const manifestGroup=special.get("reference-return-MANIFEST"),receiptGroup=special.get("reference-return-RECEIPT"),failureGroup=special.get("reference-return-FAILURE");
  if(failureGroup&&framing.sole_failure){
   try{failureSummary=validateFailure(J.parseBody(failureGroup.raw).value,CB,TARGET);}
   catch(e){if(e instanceof CustodyFailure)throw e;errors.push({code:"INVALID_FAILURE_DOCUMENT",message:String(e?.message||e)});}
  }
  if(manifestGroup){
   try{
    const M=J.parseBody(manifestGroup.raw).value,head=manifestHead(M,CB,TARGET,physical);
    const bodyNames=M.logical_bodies.map(x=>x.logical_path),prefix=["API/run.json","API/jobs.json","API/job.json","API/artifact.json","outer/INDEX.json","outer/RETENTION.json"];
    need(same(bodyNames.slice(0,6),prefix)&&new Set(bodyNames).size===bodyNames.length,"four APIs and two outer raw files precede original selected bodies");
    const used=new Set(),firstSeen=[],API={},outerRaw={};let total=0,encodedTotal=0,allLogical=true;
    for(let n=0;n<M.logical_bodies.length;n++){
     const desc=M.logical_bodies[n],record={ordinal:n,logical_path:desc.logical_path,declared_original_identity:desc.original_identity,storage:null,raw_verified:false,origin_verified:false,error:null};
     logicalBodies.push(record);
     try{
      const rebuilt=await reconstructLogical(IO,desc,head.byPath,physical,G,reads,used,firstSeen);
      total+=desc.original_identity.bytes;encodedTotal+=desc.encoded_identity.bytes;
      need(total<=LIMITS.returned_total_bytes,"returned128MiB includes APIs4+INDEX+RETENTION+selected all");
      record.storage=logicalStorage(desc,rebuilt.pins);record.raw_verified=true;
      record.mapping_storage=await complete(OUTPUT+"logical/"+String(n).padStart(4,"0")+".json",json(record.storage),"complete-original-logical-mapping");
      if(n<4){
       const kind=["run","jobs","job","artifact"][n];fields(desc.origin,["kind","source_identity","original_run"],"API body origin");
       need(desc.origin.kind==="current_original_artifact_API_response"&&desc.origin.original_run===bound.target.run_id&&eq(exactID(desc.origin.source_identity),desc.original_identity)&&desc.encoding==="utf-8","complete original API body identity");
       API[kind]=J.parseBody(rebuilt.encoded).value;
      }else if(n<6){
       fields(desc.origin,["kind","source_identity"],"original outer body origin");
       need(desc.origin.kind==="original_outer_member"&&eq(exactID(desc.origin.source_identity),desc.original_identity)&&desc.encoding==="utf-8","complete original outer JSON identity");
       outerRaw[desc.logical_path]=rebuilt.encoded;
      }else{
       fields(desc.origin,["kind","tar_member","source_identity"],"original tar body origin");
       need(desc.origin.kind==="complete_original_tar_member"&&desc.logical_path==="original/"+relative(desc.origin.tar_member)&&eq(exactID(desc.origin.source_identity),desc.original_identity),"complete selected tar body provenance");
      }
      record.origin_verified=true;rebuilt.encoded=null;rebuilt.bytes=null;
     }catch(e){
      if(e instanceof CustodyFailure)throw e;allLogical=false;record.error=String(e?.message||e);
      errors.push({code:"INVALID_LOGICAL_BODY",logical_path:desc.logical_path,message:record.error});
     }
    }
    need(total===M.complete_returned_original_bytes&&encodedTotal<=4*Math.ceil(LIMITS.returned_total_bytes/3)+4*LIMITS.max_returned_files,"entire original returned set, including six metadata bodies");
    need(same(firstSeen,M.physical_parts.map(x=>x.path))&&used.size===M.physical_parts.length,"full first-seen deduplicated physical coverage");
    validateOriginalAPIs(API,bound.target,bound.artifact);
    need(typeof outerRaw["outer/INDEX.json"]==="string"&&typeof outerRaw["outer/RETENTION.json"]==="string"&&outerRaw["outer/RETENTION.json"]===retentionSourceRaw,"original returned RETENTION equals separately pinned observed raw bytes");
    const indexRaw=outerRaw["outer/INDEX.json"],retentionRaw=outerRaw["outer/RETENTION.json"],ORet=J.parseBody(retentionRaw).value;
    originalReceipt(ORet,bound.target);
    need(eq(H.identity(indexRaw),M.original_INDEX_identity)&&eq(H.identity(retentionRaw),M.original_RETENTION_identity)&&eq(H.identity(indexRaw),ORet.complete_member_index),"whole outer raw identities equal manifest and original receipt");
    const D=indexContract(J.parseBody(indexRaw).value,indexRaw,ORet,bound.target,A);
    need(same(bodyNames,prefix.concat(D.selected.map(x=>"original/"+x))),"exact full selected logical domain and original order");
    for(let n=0;n<D.selected.length;n++)need(eq(M.logical_bodies[n+6].original_identity,D.byName.get(D.selected[n])),"each returned original matches its complete INDEX row");
    taskComplete=validateStorageClaims(M,ORet,D,indexRaw,retentionRaw,head.root);
    let receiptChecked=false;
    if(receiptGroup){transportReceipt(J.parseBody(receiptGroup.raw).value,M,manifestGroup.identity);receiptChecked=true;}
    protocolValid=framing.complete_packet_set&&receiptChecked&&allLogical&&head.missingPhysical.length===0&&errors.length===0;
    const casePaths=A.caseIDs.map(x=>"original/runtime/reference/worker/"+x+"/RESULT.json"),available=new Set(logicalBodies.filter(x=>x.raw_verified&&x.origin_verified).map(x=>x.logical_path));
    domainSummary={manifest_status:M.status,reference_task_complete_statement_consistent:taskComplete,
     original_retention_status:ORet.status,original_readback_status:ORet.saved_independent_reader_status,
     expected_case_ids_in_original_PLAN_order:A.caseIDs,returned_case_paths:casePaths.filter(x=>available.has(x)),
     missing_case_paths:casePaths.filter(x=>!available.has(x)),required_original_paths:A.required,
     missing_required_originals:D.missing,logical_bodies:M.logical_body_count,whole_original_bytes:total,
     physical_part_count:M.physical_parts.length,physical_part_upper_bound:PHYSICAL_PART_MAX,
     descriptor_only_member_count:D.descriptors.length,descriptor_only_rows_preserved_in_original_INDEX:true,
     source20_and_package_input_descriptor_only:true,wheel_descriptor_only:true,snapshot_descriptor_only:true,
     original_ZIP_and_inner_tar_present_only_as_CI_descriptors:true,
     source_control_execution_or_numerical_acceptance_performed:false};
    outerRaw["outer/INDEX.json"]=null;outerRaw["outer/RETENTION.json"]=null;
   }catch(e){if(e instanceof CustodyFailure)throw e;errors.push({code:"INVALID_MANIFEST_LOGICAL_OR_RECEIPT_RELATION",message:String(e?.message||e)});}
  }
 }
 const originalConsumerFailure=run.conclusion!=="success"||job.conclusion!=="success";
 const coverage=terminalRaw===null?"TRANSPORT_STOP":errors.length?"INVALID_PROTOCOL_OR_BODY":protocolValid?"COMPLETE_VERIFIED_PACKET_SET":failureSummary?"COMPLETE_SOLE_FAILURE_DIAGNOSTIC":"INCOMPLETE_PACKET_SET";
 const status=terminalRaw===null?"SAVED_ORIGINAL_CAPTURE_TRANSPORT_STOP":errors.length?"SAVED_AVAILABLE_ORIGINALS_INTEGRITY_FAILURE":
  protocolValid?(originalConsumerFailure?"SAVED_COMPLETE_STORAGE_PACKET_ORIGINAL_CONSUMER_FAILURE":taskComplete?"SAVED_COMPLETE_STORAGE_PACKET_SOURCE_COMPLETE":"SAVED_COMPLETE_STORAGE_PACKET_REFERENCE_INCOMPLETE"):
  failureSummary?"SAVED_COMPLETE_ORIGINAL_CONSUMER_FAILURE_DIAGNOSTIC":"SAVED_AVAILABLE_ORIGINALS_INCOMPLETE_PACKET_SET";
 const finding={schema:SCHEMA+".finding",status,consumer_target:TARGET,original_reference_target:bound.target,original_artifact:bound.artifact,
  packet_coverage:coverage,complete_packet_set_verified:protocolValid,reference_task_complete_statement_consistent:taskComplete,
  actual_original_consumer_run_status:run.status,actual_original_consumer_run_conclusion:run.conclusion,
  actual_original_consumer_job_status:job.status,actual_original_consumer_job_conclusion:job.conclusion,
  actual_failure_steps:job.steps.filter(x=>x.conclusion==="failure").map(x=>({number:x.number,name:x.name,status:x.status,conclusion:x.conclusion})),
  original_consumer_failure_not_rewritten:originalConsumerFailure,
  packet_wire_bytes:framing?.wireBytes??0,packet_wire_limit:LIMITS.console_bytes,
  fully_decoded_original_groups:groupsSaved.filter(x=>x.payload!==null).length,
  incomplete_group_count:groupsSaved.filter(x=>!x.whole_group_available).length,
  verified_logical_bodies:logicalBodies.filter(x=>x.raw_verified).length,
  semantics_verified_logical_bodies:logicalBodies.filter(x=>x.raw_verified&&x.origin_verified).length,
  framing:framing?{open_echo_groups:framing.open_echo_groups,unmatched_group_ends:framing.unmatched_group_ends,
   unterminated_packet_lines:framing.unterminated_packet_lines,truncated_final_packet_json:framing.truncated_final_json,echo_lines_excluded_from_packet_selection:framing.echo_lines}:null,
  errors,failure_diagnostic:failureSummary,domain:domainSummary,
  physical_original_ZIP_obtained_by_HOSTED:false,physical_original_inner_archive_obtained_by_HOSTED:false,
  physical_original_wheel_obtained_by_HOSTED:false,physical_original_snapshot_obtained_by_HOSTED:false,
  original_source20_and_input_raw_returned_by_this_console:false,
  CI_archive_validation_statements_are_not_HOSTED_archive_reads:true,
  complete_merged_terminal_preserved:terminalRaw!==null,
  independent_consumer_streams_PID_EOF_or_runner_receipt_invented:false,
  actual_saved_runtime_streams_remain_separate_original_logical_files:true,
  log_GETs_in_this_program:0,archive_GETs_in_this_program:0,original_worker_or_reference_rerun:false,
  old_Control_target_reused:false,reference_budgets_changed:false,
  native_qualification:false,numerical_qualification:false,full_PyTorch_qualification:false,
  original_Control_FAIL_unchanged:true,source_admission_or_storage_is_not_numerical_PASS:true};
 const findingStorage=await complete(OUTPUT+"FINDING.json",json({finding,derived_negative_zero_paths:negativeZeroPaths({finding})}),"derived-finding");
 const metadata={schema:SCHEMA+".complete-metadata",input_pin:inputPin,reader_program:I.program,
  capture_pin:capturePin,originals,packet_groups:groupsSaved,logical_bodies:logicalBodies,finding_storage:findingStorage,
  complete_source_and_original_body_read_inventory:reads,original_parsed_JSON_values_not_reserialized:true,
  derived_marker_scope:"Derived metadata only. Negative zero is restored only at these exact root-relative paths; marker-shaped original objects remain objects.",
  every_returned_original_body_stays_raw_or_canonical_base64:true,
  program_uses_no_global_evidence_store:true,caller_IO_must_not_cache_evidence_bodies:true,
  logical_original_hashes_without_created_whole_pins_are_not_physical_Git_blobs:true};
 const metadataPaths=negativeZeroPaths(metadata),metadataStorage=await complete(OUTPUT+"COMPLETE-METADATA.json",json({...metadata,derived_negative_zero_paths:metadataPaths}),"derived-complete-metadata");
 const index={schema:SCHEMA+".body-index",status,originals,groups:groupsSaved,logical_bodies:logicalBodies,
  finding:findingStorage,complete_metadata:metadataStorage,physical_pins_before_index:sealed.slice(),
  own_index_and_later_receipt_pins_supplied_by_awaited_journal_and_return:true,
  original_body_identities_and_encoded_carriers_separate:true,
  no_DESCRIPTOR_row_promoted_to_an_obtained_original_body:true,
  native_qualification:false,numerical_qualification:false};
 const indexStorage=await complete(OUTPUT+"BODY-INDEX.json",json({...index,derived_negative_zero_paths:negativeZeroPaths(index)}),"body-index");
 const receipt={schema:SCHEMA+".save-receipt",status,body_index:indexStorage,finding:findingStorage,complete_metadata:metadataStorage,
  physical_pins_before_receipt:sealed.slice(),per_pin_journal_awaited:true,whole_readback_after_each_pin_journal:true,
  raw_terminal_and_available_originals_saved:true,complete_packet_set_verified:protocolValid,
  original_task_outcome_unchanged:true,original_blob_or_archive_refetches:0,actual_retry_performed:false,
  own_receipt_pin_is_in_final_return_and_awaited_journal:true,native_qualification:false,numerical_qualification:false};
 const receiptStorage=await complete(OUTPUT+"SAVE-RECEIPT.json",json({...receipt,derived_negative_zero_paths:negativeZeroPaths(receipt)}),"save-receipt");
 physical.clear();special.clear();
 return{finding,finding_storage:findingStorage,body_index:indexStorage,complete_metadata:metadataStorage,save_receipt:receiptStorage,physical_pins:sealed.slice(),
  external_durable_once_and_ref_publication_remain_root_responsibility:true};
}
return{readAndSave};
}
