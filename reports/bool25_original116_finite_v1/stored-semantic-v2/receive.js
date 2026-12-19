async function loadBool116StoredSemanticOnly(inputs,io,options) {
 "use strict";
 options=options||{};
 const need=(ok,label)=>{if(!ok)throw Error("Bool116 stored semantic: "+label);};
 const IDENTITY={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"};
 const LOADER={blob_sha:"b69d566cf7a946806f9670b9e49295fcd5d7f2bb",bytes:3330,sha256:"58ec1f84f6d5825274e6e4cb7338dbec19603e7c7d885380c23f22778ee28b9d"};
 const PRIOR={blob_sha:"62238d2ebeb16566dcc54cf41742e0f5ec7b60ce",bytes:890718,sha256:"f57008400d7e2ebfd4f70a284ef766d54fcaf6fc0445a55c872a627870fd1abf"};
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));}
 need(inputs&&inputs.schema==="heptatorch.bool25-original116.stored-semantic-inputs.v2"&&equal(inputs.identity,IDENTITY)&&equal(inputs.corrected_loader,LOADER)&&equal(inputs.original_failed_inner_result,PRIOR),"exact fixed source and prior attempt pins");
 need(io&&typeof io.fetchBlob==="function","whole immutable blob API");
 const identityRaw=await io.fetchBlob(IDENTITY.blob_sha),U=new Function(identityRaw)(),reads=[],raws=Object.create(null);
 function bind(raw,pin,label){need(typeof raw==="string","complete UTF8 "+label);const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole bytes and SHA "+label);return raw;}
 async function read(pin,label,kind,already){const raw=already===undefined?await io.fetchBlob(pin.blob_sha):already;bind(raw,pin,label);reads.push({kind,label,blob_sha:pin.blob_sha,identity:{bytes:pin.bytes,sha256:pin.sha256},complete_remote_readback_verified:true});return raw;}
 bind(identityRaw,IDENTITY,"original identity helper");
 const loaderRaw=await read(LOADER,"corrected-loader","source"),loader=JSON.parse(loaderRaw);
 need(loader.schema==="heptatorch.bool25-original116.loader-inputs.v1"&&loader.primitives.length===6&&loader.modules.length===7,"complete fixed original loader population");
 for(const row of loader.primitives)raws[row.key]=await read(row,row.key,"source",row.key==="identity"?identityRaw:undefined);
 for(const row of loader.modules)raws[row.name]=await read(row,row.name,"source");
 raws.profile=await read(loader.profile,"profile","source");
 raws.source_input=await read(loader.complete_source_input,"complete-source-input","source");
 const UTF8=new Function(raws.utf8+";return createStrictUtf8;")()(),parseJSON=new Function(raws.strict_json)();
 const codec=new Function(raws.codec+";return createReceiptZipCodec;")()(),Git=new Function(raws.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8);
 const sourceRawByLabel={"corrected-loader":loaderRaw,...raws,"complete-source-input":raws.source_input};
 for(const row of reads)need(Git.gitBlob(UTF8.encode(sourceRawByLabel[row.label]))===row.blob_sha,"whole immutable source Git identity "+row.label);
 function parse(raw,label){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.exact_nonfinite_number_tokens===0,"whole strict JSON "+label);return p.value;}
 const profile=parse(raws.profile,"profile"),sourceInput=parse(raws.source_input,"source-input");
 need(profile.member_count===116&&profile.member_bytes===3981850&&profile.complete_required_members.length===116&&profile.complete_original_raw_ZIP_parts.length===46,"exact original116 source population");
 const base={schema:"heptatorch.bool25-original116.stored-semantic-result.v2",source_readbacks:reads.slice(),corrected_reference:loader.modules.find(x=>x.name==="reference.js"),original_failed_inner_result:PRIOR,whole_original_ZIP:profile.whole_original_ZIP,original_failure_reclassified:false,original_ZIP_parts_fetched:0,ZIP_member_decodes:0,all209_member_bodies_reexpanded_this_pass:false,archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_FULL_ORIGINAL_QUALIFIER_BOUNDARIES"};
 if(options.execute_actual_semantic_review!==true)return{...base,status:"PENDING_NO_STORED_MEMBER_OR_SEMANTIC_READ",stored_member_blob_reads:0,whole_members_restored:0,semantic_reader_calls:0,complete_semantic_result:null};
 need(typeof io.saveResult==="function","mandatory complete terminal preservation API");
 const S=new Function(raws["support.js"]+";return createBool25FiniteSupport;")()(U,UTF8,parseJSON,codec);
 const Owner=new Function(raws["owner.js"]+";return createBool25OwnerDecoder;")()(S);
 const Wire=new Function(raws["wire-cas.js"]+";return createBool25WireAndCAS;")()(S,UTF8);
 const Trajectory=new Function(raws["trajectory.js"]+";return createBool25TrajectoryReader;")()(S,UTF8,Wire,Owner);
 const Reference=new Function(raws["reference.js"]+";return createBool25ReferenceComparison;")()(S,Owner);
 const Semantic=new Function(raws["semantic.js"]+";return createBool25FiniteSemanticReader;")()(S,UTF8,Wire,Owner,Trajectory,Reference);
 const files=new Map(),memberReads=[],partReads=[],progress=[];let first=null,total=0,calls=0,result=null;
 try {
  const firstRaw=await read(PRIOR,"complete-first-failed-inner-result","prior-receipt");
  need(Git.gitBlob(UTF8.encode(firstRaw))===PRIOR.blob_sha,"whole immutable prior receipt Git identity");
  first=parse(firstRaw,"first actual receipt");
  need(first.schema==="heptatorch.bool25-original116.receive.v1"&&first.status==="FAIL_ORIGINAL116_ACTUAL_RECEIPT_OR_FINITE_SEMANTICS"&&first.complete_failure.check_ordinal===37372&&first.complete_failure.message==="Bool25 finite reader: whole actual semantic F32 refusal and every observed field"&&first.original_failures_reclassified===false,"exact preserved first actual failure");
  need(equal(first.complete_profile,{bytes:loader.profile.bytes,sha256:loader.profile.sha256})&&equal(first.complete_source_input,{bytes:loader.complete_source_input.bytes,sha256:loader.complete_source_input.sha256}),"original source input identities unchanged");
  need(equal(first.whole_original_ZIP,profile.whole_original_ZIP)&&equal(first.complete_original_ZIP_structure,profile.complete_original_ZIP_structure)&&first.complete_original_part_readbacks.length===46&&first.complete_selected_member_readbacks.length===116,"entire prior original ZIP structure and member population retained");
  for(let i=0;i<46;i++){const a=first.complete_original_part_readbacks[i],b=profile.complete_original_raw_ZIP_parts[i];need(["index","start","end","blob_sha","base64_identity","raw_identity"].every(k=>equal(a[k],b[k]))&&a.complete_canonical_base64_Git_and_SHA_verified===true,"all prior complete original ZIP part receipt fields");}
  const zipPartShas=new Set(profile.complete_original_raw_ZIP_parts.map(x=>x.blob_sha)),priorMembers=new Map(profile.complete_original_member_receipts.map(x=>[x.name,x]));
  need(priorMembers.size===209,"all209 prior whole body identity records retained");
  for(let i=0;i<116;i++){
   const wanted=profile.complete_required_members[i],previous=first.complete_selected_member_readbacks[i],stored=previous.complete_durable_storage;
   need(wanted.name===previous.name&&!files.has(wanted.name)&&equal(previous.whole_original_identity,wanted.identity)&&equal(stored.identity,wanted.identity)&&stored.name===wanted.name&&stored.encoding==="canonical-base64-whole-original-bytes"&&stored.complete_remote_readback_verified===true,"whole selected member original identity and storage role");
   const original=priorMembers.get(wanted.name),receipt=previous.complete_ZIP_member_receipt;
   need(original&&equal(original.expanded,wanted.identity)&&receipt.name===wanted.name&&Object.keys(receipt).every(k=>Object.hasOwn(original,k)&&equal(receipt[k],original[k])),"every original member receipt field retained without new ZIP decoding");
   const n=wanted.identity.bytes;
   need(Number.isSafeInteger(n)&&n>=0&&n<=16777216&&total+n<=3981850&&Array.isArray(stored.complete_parts)&&stored.complete_parts.length===Math.max(1,Math.ceil(n/675000)),"unchanged whole member and part budgets");
   const bytes=new Uint8Array(n);let offset=0;
   for(let j=0;j<stored.complete_parts.length;j++){
    const row=stored.complete_parts[j];
    need(row.index===j&&row.start===offset&&row.end===Math.min(offset+675000,n)&&row.raw_identity.bytes===row.end-offset&&row.base64_identity.bytes===4*Math.ceil(row.raw_identity.bytes/3)&&row.base64_identity.bytes<=900000&&row.complete_remote_readback_verified===true&&!zipPartShas.has(row.blob_sha),"entire original consecutive stored member part excludes ZIP input");
    const encoded=await read({blob_sha:row.blob_sha,...row.base64_identity},wanted.name+".part-"+j,"stored-member");
    need(Git.gitBlob(UTF8.encode(encoded))===row.blob_sha,"whole canonical-base64 stored Git identity");
    const decoded=codec.decodeBase64(encoded);
    need(equal(U.identity(decoded),row.raw_identity)&&decoded.length===row.end-offset,"whole original stored member raw part");
    bytes.set(decoded,offset);offset=row.end;
    partReads.push({member:wanted.name,index:j,start:row.start,end:row.end,blob_sha:row.blob_sha,base64_identity:row.base64_identity,raw_identity:row.raw_identity,complete_canonical_base64_Git_and_SHA_verified:true});
   }
   need(offset===n&&equal(U.identity(bytes),wanted.identity),"whole original stored member restored and hashed");
   files.set(wanted.name,bytes);total+=n;
   memberReads.push({name:wanted.name,identity:U.identity(bytes),complete_original_ZIP_member_receipt:receipt,complete_original_durable_storage:stored});
   const event={stage:"stored-original-member",index:i+1,count:116,name:wanted.name,complete_bytes:total};progress.push(event);if(io.onProgress)await io.onProgress({...event});
  }
  need(files.size===116&&total===3981850&&partReads.length===120,"all116 complete preserved members and120 original storage parts");
  calls++;const semanticResult=Semantic.read(files,profile,sourceInput);
  result={...base,status:"PASS_STORED_ORIGINAL116_FINITE_SEMANTICS_ONLY",complete_all_reads:reads,complete_original_failure:first.complete_failure,complete_prior_ZIP_part_receipts:first.complete_original_part_readbacks,complete_stored_member_part_readbacks:partReads,complete_original_member_readbacks:memberReads,complete_progress:progress,stored_member_blob_reads:partReads.length,whole_members_restored:files.size,whole_member_bytes:total,semantic_reader_calls:calls,complete_semantic_result:semanticResult,retained_prior_whole_ZIP_proof_not_reexecuted:true};
 } catch(error) {
  result={...base,status:"FAIL_STORED_ORIGINAL116_RECONSTRUCTION_OR_FINITE_SEMANTICS",complete_all_reads:reads,complete_original_failure:first?first.complete_failure:null,complete_stored_member_part_readbacks:partReads,complete_original_member_readbacks:memberReads,complete_progress:progress,stored_member_blob_reads:partReads.length,whole_members_restored:files.size,whole_member_bytes:total,semantic_reader_calls:calls,complete_failure:{name:error.name,message:error.message,stack:error.stack||"",check_ordinal:error.check_ordinal??null},complete_semantic_check_counts:S.report(),retained_prior_whole_ZIP_proof_not_reexecuted:true};
 } finally {files.clear();}
 const raw=JSON.stringify(result,null,2)+"\n",expected=U.identity(raw);
 need(expected.bytes<=16777216,"bounded whole terminal result");
 const saved=await io.saveResult(raw);
 need(saved&&equal(saved.identity,expected)&&saved.complete_remote_readback_verified===true,"entire terminal result durably preserved and independently read back");
 return{result,complete_result_origin:saved};
}
