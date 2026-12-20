async function replayOriginal35PartialSourceClosure(input,readBlobRawString) {
 "use strict";
 if(input.schema!=="heptatorch.main3908.original35.partial-source-closure-fixed-inputs.v1")throw Error("exact partial closure input schema");
 const cache=new Map(),reads=[],seen=new Map();
 for(const name of ["identity","utf8","git_identity"]){
  const pin=input.utilities[name],raw=await readBlobRawString(pin.blob_sha);
  if(typeof raw!=="string")throw Error("whole utility "+name);cache.set(pin.blob_sha,raw);
 }
 const U=new Function(cache.get(input.utilities.identity.blob_sha))();
 const T=new Function(cache.get(input.utilities.utf8.blob_sha)+"\nreturn createStrictUtf8;")()();
 const G=new Function("return ("+cache.get(input.utilities.git_identity.blob_sha)+");")()(T);
 const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)});
 const samePin=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const clean=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const verify=(raw,pin,label)=>{if(typeof raw!=="string"||!samePin(id(raw),pin))throw Error("complete Git/raw identity "+label);return raw;};
 function note(pin,role){
  if(seen.has(pin.blob_sha)){const row=seen.get(pin.blob_sha);if(!row.roles.includes(role))row.roles.push(role);return;}
  const row={...clean(pin),roles:[role]};seen.set(pin.blob_sha,row);reads.push(row);
 }
 for(const name of ["identity","utf8","git_identity"]){const pin=input.utilities[name];verify(cache.get(pin.blob_sha),pin,name);note(pin,"utility/"+name);}
 async function read(pin,role,keep=true){
  if(cache.has(pin.blob_sha)){note(pin,role);return verify(cache.get(pin.blob_sha),pin,role);}
  const raw=verify(await readBlobRawString(pin.blob_sha),pin,role);note(pin,role);if(keep)cache.set(pin.blob_sha,raw);return raw;
 }
 async function row(pin,role){return {raw:await read(pin,role),pin:clean(pin)};}
 async function storage(pin,generated,role){
  const index=JSON.parse(await read(pin,role+"/storage-index"));
  if(index.schema!=="heptatorch.main3908.original35.partial-source-closure-complete-storage.v1"||
     index.whole_blob_created!==false||index.maximum_part_bytes!==675000||
     !samePin(id(generated),index.whole)||/[^\x00-\x7f]/.test(generated))throw Error("complete logical result identity "+role);
  let offset=0;
  for(let i=0;i<index.parts.length;i++){
   const part=index.parts[i];if(part.index!==i||part.byte_offset!==offset||part.character_offset!==offset||part.bytes<1||part.bytes>675000)throw Error("contiguous bounded result part "+role);
   const raw=await read(part,role+"/part/"+i,false);
   if(raw!==generated.slice(offset,offset+part.bytes))throw Error("entire source result part differs "+role+"/"+i);
   offset+=part.bytes;
  }
  if(offset!==index.whole.bytes||offset!==generated.length)throw Error("complete result EOF "+role);
  return {complete_storage:clean(pin),complete_whole:index.whole,parts:index.parts.length,entire_remote_result_byte_equal:true};
 }
 const programs={};for(const name of ["metadata","verifier","closure"])programs[name]=await read(input.programs[name],"program/"+name);
 const metadataInput={schema:"heptatorch.main3908.original35.partial-source-alignment-input.v1"};
 for(const [name,pin]of Object.entries(input.metadata))metadataInput[name]=await row(pin,"metadata-input/"+name);
 const makeMetadata=new Function(programs.metadata+"\nreturn deriveOriginal35PartialSourceAlignment;")();
 const metadata=makeMetadata(metadataInput,U,raw=>G.gitBlob(T.encode(raw)));
 if(metadata.check_count!==647)throw Error("metadata source check population");
 const metadataExpected=await storage(input.expected.metadata_storage,JSON.stringify(metadata,null,2)+"\n","metadata");
 const vInput={original:await row(input.verifier.original,"verifier/original"),helper:await row(input.verifier.helper,"verifier/helper")};
 const makeVerifier=new Function(programs.verifier+"\nreturn deriveOriginal35PartialActivationVerifier;")();
 const verifier=makeVerifier(vInput,U,raw=>G.gitBlob(T.encode(raw)));
 const verifierRaw=JSON.stringify(verifier,null,2)+"\n";
 if(verifier.check_count!==39||await read(input.expected.verifier_result,"verifier/complete-result")!==verifierRaw)throw Error("complete verifier replay");
 const rawPeer=await read(input.closure.parent17_peer,"unchanged original17 independent peer"),peer=JSON.parse(rawPeer);
 if(peer.check_count!==2818||peer.status!=="PASS_COMPLETE_ACTUAL_RECEIPT_ACTIVE_SOURCE_CASCADE_ONLY"||Object.keys(peer.complete_output_identities).length!==17)throw Error("complete prior17 identity mapping");
 const b=input.closure.base_contract,base={};
 for(const name of ["parent_coordinator","parent_Generator"])base[name]=await row(b[name],"contract-input/"+name);
 base.sources={};for(const [name,pin]of Object.entries(b.sources))base.sources[name]=await row(pin,"contract-input/source/"+name);
 for(const name of ["runtime_inputs","activation_generator","F64_boundary_repair","Generator64_template"])base[name]=await row(b[name],"contract-input/"+name);
 base.activation={path:b.activation.path,...await row(b.activation,"contract-input/unchanged-three-file-activation")};
 base.execution_enabled=b.execution_enabled;
 const closureInput={schema:"heptatorch.main3908.original35.partial-execution-closure-input.v1",base_contract_input:base,parent17_identities:peer.complete_output_identities};
 for(const name of ["parent_execution_contract","parent_workflow","parent_manifest","contract_generator","workflow_generator"])closureInput[name]=await row(input.closure[name],"closure-input/"+name);
 const makeClosure=new Function(programs.closure+"\nreturn deriveOriginal35PartialExecutionClosure;")();
 const closure=makeClosure(closureInput,metadata,verifier,U,raw=>G.gitBlob(T.encode(raw)));
 if(closure.check_count!==652||closure.measured_final_runtime_inputs!==509||closure.measured_whole_fixed_input_bytes!==85007907||closure.final_active402_bytes!==40005904)throw Error("complete closure source check population and measured inputs");
 const closureExpected=await storage(input.expected.closure_storage,JSON.stringify(closure,null,2)+"\n","closure");
 const proof=await read(input.expected.runtime_proof,"complete-runtime-proof");
 if(proof!==metadata.complete_runtime_proof_raw)throw Error("entire runtime proof exact");
 const final22=closure.complete_final22_identities;
 if(JSON.stringify(final22)!==JSON.stringify(input.expected.final22))throw Error("complete final22 immutable output map");
 for(const [path,pin]of Object.entries(final22)){
  const raw=await read(pin,"complete-afterimage/"+path,false);
  const expected=closure.complete_new_files[path]||
      (path==="tools/current_runtime/main3908_generator131_v1/contract.json"?
        JSON.parse(base.activation.raw).complete_active_files[path]:null)||
      (path==="tests/main3908_original35_candidate_v1/f64_view.py"?
        JSON.parse(base.activation.raw).complete_active_files[path]:null);
  if(expected!==null&&expected!==undefined&&raw!==expected)throw Error("entire output source differs "+path);
 }
 const before=JSON.parse(await read(input.expected.publication_beforeimages,"publication-beforeimages"));
 if(before.fixed_parent_commit!=="1b935caa23f3e2005099840e9dbdc8c2fe413e4d"||before.existing_complete_sources!==19||before.exact404_new_paths!==3||before.complete_source_paths_read.length!==22)throw Error("fixed publication beforeimage census");
 for(const item of before.complete_source_paths_read){
  if(!samePin(final22[item.path],item.after))throw Error("publication afterimage join");
  if(item.status==="COMPLETE_SOURCE_AT_FIXED_PARENT")await read(item.pin,"fixed-parent-source/"+item.path,false);
  else if(item.status!=="EXACT404_AT_FIXED_PARENT"||item.complete_response.structuredContent.error_code!=="NOT_FOUND"||String(item.complete_response.structuredContent.error_data.status)!=="404")throw Error("exact new-path404 evidence");
 }
 return {
  schema:"heptatorch.main3908.original35.partial-source-closure-fresh-replay.v1",
  status:"PASS_COMPLETE_PARTIAL_AND_ACTIVE_SOURCE_CLOSURE_REPLAY_ONLY",
  metadata_result:metadataExpected,verifier_result:input.expected.verifier_result,closure_result:closureExpected,
  check_counts:{metadata:647,verifier:39,closure:652,total:1338},
  complete_remote_reads:reads,unique_complete_blobs:reads.length,
  unique_complete_bytes:reads.reduce((n,r)=>n+r.bytes,0),
  complete_final22_output_identities:final22,
  final_runtime_input_count:509,declared_final_runtime_input_bytes:85007907,
  all509_runtime_payloads_read_here:false,
  active402_source_bytes:40005904,
  active402_input_paths_unchanged:true,unchanged_partial_and_complete_checkers:true,
  original17_peer_reexecuted:false,original17_result_used_as_immutable_source_mapping:true,
  metadata_and_verifier_and_closure_results_entirely_equal:true,
  exact_final_metadata_runtime_proof_equal:true,
  all22_source_outputs_whole_read:true,
  current_fixed_parent_beforeimages_recovered:true,
  fixed_parent_path_join_reexecuted_here:false,
  actual402_success_or_native_result_created:false,
  Python_executed:false,native_executed:false,Torch_executed:false,
  logs_read:false,archive_decoded:false,refs_changed:false,workflow_dispatched:false,
  fresh_active402_qualified:false,native_qualified:false,numeric_qualified:false,
  whole_project_status:"HOLD"
 };
}