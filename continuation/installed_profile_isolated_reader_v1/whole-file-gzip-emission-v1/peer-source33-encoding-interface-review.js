const PINS = {
  "workflow": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/workflow.py",
    "blob_sha": "8680e4ae3b5c21edbb7731f0a7b97b04583e26d6",
    "bytes": 33289,
    "sha256": "be76c465c7b6598a8ad6689954d0b0e866fbd68990ca15d8ef1fdf87b6ecf1dd"
  },
  "decoder": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/decode_complete_console.js",
    "blob_sha": "530240b2e16903718fa0d9f3b27ac82278c58690",
    "bytes": 6160,
    "sha256": "7494f9a8de06d4a5ad8a1c657ae858261901ba52acc7dda97c556e0f3da7f6a6"
  },
  "workflow_input": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/workflow-input.json",
    "blob_sha": "5d3f81895bb99ebab3158122d1eaf31ff6fa8fcb",
    "bytes": 108808,
    "sha256": "1388f9467b1dd33331f6f845e5b053f96fe4dd0da5cc34e14b4e351b74d9bc3c"
  },
  "derivation": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/complete-derivation.json",
    "blob_sha": "9d7a4a666db6d6466b38087aba36680b81c022af",
    "bytes": 224810,
    "sha256": "b1cd4a23ec1fdcf42e31bd90be6115ffe28e51803ffe265302dbf5c3fe8742f2"
  },
  "ready": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/READY.json",
    "blob_sha": "5db8b1782a77f0eeeb045d8671a75b54b15cb621",
    "bytes": 16636,
    "sha256": "db92b330e88c61981d35e3ce5c6b86c7952cbb3165197e9d00d6552ec7e9b564"
  },
  "old_workflow": {
    "blob_sha": "6e77ed705296502075b985b290d2e35ee95a78c3",
    "bytes": 31885,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/workflow.py",
    "sha256": "aea26815e2dd047c85714e14a598c884d6bbc2a3ffb8b681406102aefb2239d2"
  },
  "old_input": {
    "blob_sha": "0dae132ad952269baef8472ed125e4b2bc1cf27e",
    "bytes": 106989,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/workflow-input.json",
    "sha256": "a69f9a3020a2f41be17b66a7a2c60d777e53b8654c53f4b59b036f673e629aa5"
  },
  "old_decoder": {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  "gzip_reader": {
    "blob_sha": "004596938dc3331a1357e644cb56e78acadb3e8a",
    "bytes": 10717,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js",
    "sha256": "31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"
  },
  "emitter": {
    "blob_sha": "d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433",
    "bytes": 16093,
    "path": "continuation/retained_r46_hardsigmoid_source_v1/helpers/emit_complete_outputs.py",
    "sha256": "337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"
  },
  "old_preflight": {
    "blob_sha": "64d79c2891aa0edf94f9e089f999345ac85cd192",
    "bytes": 7588,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/preflight.py",
    "sha256": "ba6cf8ddedb578223383856ae458cefc19e7ff1aa4a2431c0dd6ad364fa2664d"
  },
  "new_preflight": {
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/preflight.py",
    "blob_sha": "3a7c5bf907fded669dbd766343277c394d7a8c65",
    "bytes": 7597,
    "sha256": "c2d4ff6675b03085ff8f0da6b847958dc6b161665282fea032b258c8f52cd953"
  }
};

async function reviewWholeFileGzipInterface(IO,H){
 const checks=[],facts=[],raw={},need=(ok,msg)=>{if(!ok)throw Error(msg);checks.push(msg);};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 for(const[role,pin]of Object.entries(PINS)){
  const value=await IO.read(pin);raw[role]=typeof value==="string"?value:value.raw;
  need(typeof raw[role]==="string"&&same(H.identity(raw[role]),identity(pin)),"whole three identities "+role);facts.push({role,pin});
 }
 const D=JSON.parse(raw.derivation),W=JSON.parse(raw.workflow_input),O=JSON.parse(raw.old_input),READY=JSON.parse(raw.ready);
 const routeNames={workflow:["old_workflow","workflow"],preflight:["old_preflight","new_preflight"],"console-decoder":["old_decoder","decoder"]};
 const count=(s,t)=>s.split(t).length-1,programs=[];
 for(const route of D.program_routes){
  const keys=routeNames[route.name];need(!!keys,"only exact known program route "+route.name);
  need(same(identity(route.before),identity(PINS[keys[0]]))&&same(identity(route.after),identity(PINS[keys[1]])),"complete route endpoints "+route.name);
  let value=raw[keys[0]];
  for(const edit of route.literals){need(typeof edit.before==="string"&&edit.before&&typeof edit.after==="string"&&edit.after&&edit.before!==edit.after,"nonempty complete literal "+edit.label);need(count(value,edit.before)===1,"unique forward literal "+edit.label);value=value.replace(edit.before,edit.after);}
  need(value===raw[keys[1]],"entire forward program "+route.name);
  for(const edit of route.literals.slice().reverse()){need(count(value,edit.after)===1,"unique inverse literal "+edit.label);value=value.replace(edit.after,edit.before);}
  need(value===raw[keys[0]],"entire inverse program "+route.name);
  programs.push({name:route.name,literals:route.literals.length,before:route.before,after:route.after,complete_forward_and_inverse:true});
 }
 need(programs.length===3&&programs.reduce((s,r)=>s+r.literals,0)===10,"exact 4+1+5 literal scope");
 const forward=JSON.parse(raw.old_input),inverse=JSON.parse(raw.workflow_input);
 for(const row of D.input_fields){need(same(O[row.key],row.before)&&same(W[row.key],row.after),"entire input field endpoints "+row.key);forward[row.key]=row.after;inverse[row.key]=row.before;}
 need(D.input_fields.length===8&&same(forward,W)&&same(inverse,O),"complete eight-field JSON forward and inverse");
 const parseFunctions=s=>{
  const starts=[...s.matchAll(/^def (\w+)\(/gm)];
  return Object.fromEntries(starts.map((m,i)=>{
   let end=starts[i+1]?.index??s.length;
   const tail=s.slice(m.index,end),lines=tail.split("\n");
   let stop=lines.length;
   for(let j=1;j<lines.length;j++)if(lines[j]&&/^\S/.test(lines[j])&&!lines[j].startsWith("#")){stop=j;break;}
   return[m[1],lines.slice(0,stop).join("\n").trimEnd()+"\n"];
  }));
 };
 const B=parseFunctions(raw.old_workflow),A=parseFunctions(raw.workflow);
 need(Object.keys(B).length===16&&Object.keys(A).length===17&&A.whole_file_packets!==undefined,"one exact added top-level encoding helper");
 const preserved=Object.keys(B).filter(n=>B[n]===A[n]);
 need(preserved.length===15&&Object.keys(B).filter(n=>B[n]!==A[n]).join(",")==="emit_priority","only existing emit_priority function changes");
 for(const n of preserved)need(A[n]===B[n],"complete original function retained "+n);
 need(A.emit_workflow===B.emit_workflow,"entire original required-whole acceptance gate retained");
 for(const field of["emission_role_count","emission_roles","priority_roles","required_complete_reader_roles","console_bytes","phase_seconds","workflow_seconds","workflow_step_minutes","job_minutes","deadline_scope","workloads","source_runtime","qualification","component","retained_commit","retained_tree","retained_files"]){
  need(same(W[field],O[field]),"complete original workflow field retained "+field);
 }
 need(W.emission_role_count===188&&W.emission_roles.length===188&&W.priority_roles.length===86&&W.required_complete_reader_roles.length===49,"exact original 188 roles,86 priorities,49 mandatory whole roles");
 need(W.console_bytes===2097152&&W.workflow_seconds===6600&&W.workflow_step_minutes===112&&W.job_minutes===150,"original console and outer caps remain exact");
 const oldFiles=new Map(O.files.map(p=>[p.path,p])),newFiles=new Map(W.files.map(p=>[p.path,p]));
 need(oldFiles.size===161&&newFiles.size===164&&W.file_count===164&&W.python_count===89,"exact descriptor population");
 for(const[path,p]of oldFiles)need(same(newFiles.get(path),p),"all original complete descriptor values "+path);
 const added=W.files.filter(p=>!oldFiles.has(p.path));
 need(added.length===3&&added.every(p=>[PINS.workflow,PINS.new_preflight,PINS.old_input].some(q=>same(p,q))),"only two current Python programs and complete predecessor input added");
 need(W.files.reduce((s,p)=>s+p.bytes,0)===W.full_file_bytes&&W.full_file_bytes===25629863,"declared complete runtime byte sum");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===89,"declared original Python population plus two");
 for(const[key,p]of Object.entries(O.programs))if(!["workflow","preflight"].includes(key))need(same(W.programs[key],p),"all other original runtime program bindings "+key);
 need(same(W.programs.workflow,PINS.workflow)&&same(W.programs.preflight,PINS.new_preflight),"current Python role bindings");
 need(same(W.post_capture_consumers.console_decoder,PINS.decoder)&&same(W.post_capture_consumers.gzip_reader,PINS.gzip_reader),"independent complete decoder and gzip implementation fixed identities");
 const helper=A.whole_file_packets,priority=A.emit_priority,emit=A.emit_workflow,decoder=raw.decoder,G=raw.gzip_reader;
 const markers=[
 ["actual bytes required","type(raw) is bytes and len(raw) <= E.LIMIT"],
 ["complete original three identities","need(observed == identity"],
 ["only complete ordinary byte chunks","parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b\"\"]"],
 ["original identity stays in header","header = dict(role=role, identity=identity, parts=len(parts))"],
 ["encoded identity separate","header.update(encoding=\"gzip\", encoded_identity=compressed_identity,"],
 ["original deterministic parameters","compressed = gzip.compress(raw, compresslevel=9, mtime=0)"],
 ["whole actual compression inverse","need(gzip.decompress(compressed) == raw,"],
 ["bounded compressed payload","if len(compressed) <= E.LIMIT:"],
 ["only smaller complete packet chosen","if len(candidate) < len(original):"],
 ["uncompressed fallback retained","return original"]
 ];
 for(const[label,token]of markers)need(helper.includes(token),"producer interface "+label);
 need(helper.includes('b"blob " + str(len(raw)).encode() + b"\\0" + raw')&&helper.includes('b"blob " + str(len(compressed)).encode() + b"\\0" + compressed'),"Git identities use original and encoded complete bytes separately");
 need(priority.includes('raw,fact=E.read_complete(path)')&&priority.includes('whole_file_packets(E,role,raw,fact["identity"])'),"original complete stable file read feeds new helper");
 for(const token of['used=sum(len(row["index"]) for row in entries)','assert used<=E.LIMIT','if used+extra<=E.LIMIT:','actual+=len(row["selected"])','assert actual<=E.LIMIT','assert actual==used'])need(priority.includes(token),"actual framed-byte shared console gate "+token);
 need(priority.includes('row["role"] == "common-profile-readback-gzip"')&&priority.includes('row["role"] in priorities'),"common body first then original priority list");
 need(emit.includes('modes.get(role) != "complete"')&&emit.includes('need(missing == []'),'INDEX_ONLY never satisfies any original required role');
 need(raw.emitter.includes('blocks=[] if before.st_size<=LIMIT else None')&&raw.emitter.includes('with path.open("rb") as stream:'),"whole file reader retains original buffering policy");
 const headerTokens=[
 'head.encoding==="gzip"','"compression_level,encoded_identity,encoding,gzip_mtime,identity,parts,role"',
 'Object.keys(pin).sort().join(",")==="blob_sha,bytes,sha256"',
 'Number.isSafeInteger(pin.bytes)','pin.bytes<=(2<<20)',
 'head.compression_level===9&&head.gzip_mtime===0',
 'size===head.encoded_identity.bytes','head.parts===Math.max(1,Math.ceil(size/24576))'
 ];
 for(const t of headerTokens)need(decoder.includes(t),"complete explicit gzip header predicate "+t);
 need(decoder.includes('encoded.blob_sha===head.encoded_identity.blob_sha&&encoded.bytes===head.encoded_identity.bytes&&encoded.sha256===head.encoded_identity.sha256'),"all encoded bytes/sha/Git fields checked before decompression");
 need(decoder.includes('const restored=G.decodeGzip(wire,head.identity);')&&decoder.includes('restored instanceof Uint8Array'),"real independent gzip API receives encoded bytes and complete original identity");
 need(decoder.includes('original.blob_sha===head.identity.blob_sha&&original.bytes===head.identity.bytes&&original.sha256===head.identity.sha256'),"all original restored bytes/sha/Git fields checked");
 need(decoder.includes('if(head.encoding===undefined)return wire;'),"original raw payload remains a separate unchanged branch");
 need(decoder.includes('got.bytes===value.bytes&&got.sha256===value.sha256')&&decoder.includes('list.size===head.parts')&&decoder.includes('list.has(i)'),"original per-part hashes and contiguous complete reconstruction retained");
 need(decoder.indexOf("compressedHeader(head,size);")<decoder.indexOf("const wire=new Uint8Array(size)"),"new encoded whole allocation follows exact declared size bound");
 for(const token of['expected.bytes<=(64<<20)','little32(input,4)===0&&input[8]===2','Math.ceil(bit/8)===end','used===expected.bytes','little32(input,end)===crc32(output)','equalIdentity(H.identity(output),expected)'])need(G.includes(token),"whole existing gzip reader exact gate "+token);
 need(!G.includes("DecompressionStream")&&!G.includes("ReadableStream")&&!G.includes("TextDecoder")&&!G.includes("require("),"fixed independent gzip implementation uses no host browser/Node decompressor");
 const gzip=Function("return "+G)()(H),factory=Function(decoder+";return decoderFactory;")()(H,gzip);
 need(typeof gzip.decodeGzip==="function"&&typeof factory.decode==="function","actual fixed JavaScript API construction matches declared consumer invocation");
 need(READY.encoding.gzip_level===9&&READY.encoding.gzip_mtime===0&&READY.encoding.encoding_selected_only_if_complete_packet_smaller===true,"sealed component description agrees with production selection");
 return{
  schema:"heptatorch.whole-file-gzip-emission.independent-interface-peer.v1",
  status:"NO_DEFINITE_INTERFACE_BLOCKER_WITHIN_READ_SCOPE",
  complete_inputs:facts,
  exact_program_derivations:programs,
  exact_json_fields:D.input_fields.map(x=>x.key),
  complete_unchanged_functions:preserved.map(name=>({name,identity:H.identity(A[name])})),
  findings:[
   "The producer preserves the original raw-file identity in COMPLETE and places the distinct encoded three identities in encoded_identity.",
   "Only exact full-file gzip level9/mtime0 encodings with a smaller complete framed packet are selected. Every original byte is compared after producer-side gzip.decompress; fallback is the original raw framing.",
   "The original stable whole-file reader and its <=2MiB buffering policy are unchanged. Every original index is reserved, and complete framed packet lengths use one shared original2MiB console cap.",
   "All original49 required reader roles remain mandatory complete payloads. INDEX_ONLY and MISSING cannot satisfy a successful workflow.",
   "The new consumer verifies complete PART identities and contiguous ordinals, encoded length/Git/SHA, then invokes the fixed independent decodeGzip(Uint8Array, originalIdentity), and verifies original length/Git/SHA.",
   "The existing gzip decoder checks one complete fixed-header member, exact expanded length, CRC32, ISIZE and original three identities. The new caller restricts each expanded file to2MiB although the generic common-reader API supports a larger explicit bound.",
   "A compressed file that itself contains the common-profile gzip remains an original binary file after this outer decoding. This peer does not expand the inner15MB readback or substitute it for missing original reports.",
   "The separate original verifyCommonReadback five-alias contract is preserved and is not used as a generic per-file decoder.",
   "All161 original runtime descriptors remain identical; only currentworkflow/currentpreflight/complete predecessor input are added. The independent decoder is a fixed post-capture payload, outside the runtime list. This verifies descriptor equality, not a new full read of all164 runtime bodies.",
   "The original15 unchanged functions include execution, supervision, failure preservation, stopped retention and the entire emitter success gate. Original phases and all outer deadlines are unchanged."
  ],
  runtime_descriptors:{original:161,current:164,python:89,bytes:W.full_file_bytes,all_original_values_preserved:true,all164_bodies_independently_read:false},
  original_population:{emission_roles:188,priority_roles:86,required_whole_roles:49,console_bytes:2097152,phase_seconds:W.phase_seconds,workflow_seconds:6600,step_minutes:112,job_minutes:150},
  boundaries:{
   reviewer_previously_authored_original_isolated_workflow_and_common_gzip_reader:true,
   independence_limited_to_new_peer_authored_whole_file_gzip_emission_changes:true,
   CPython_executed:false,new_compression_payload_executed:false,new_protocol_or_memory_or_numeric_tests:false,
   actual_terminal_regression_not_repeated_here:true,all49_future_payload_fit_measured:false,
   previous7_index_only_original_bodies_reconstructed:false,inner15MB_common_body_decompressed:false,
   new_workflow_yaml_reviewed:false,refs_written:false,logs_or_artifacts_retrieved:false,
   installed_or_native_or_emission_qualification_granted:false,
   per_child600_not_a_proof_of_fit_for_multiple_reads_within_outer600:true
  },
  replay:{checks:checks.length,whole_files:facts.length,whole_bytes:facts.reduce((s,x)=>s+x.pin.bytes,0)},
  complete_checks:checks
 };
}
return reviewWholeFileGzipInterface;
