function createBool25SelectedMemberReceiver(U,UTF8,parseJSON,codec,Git,ZIP,semantic) {
 "use strict";
 const need=(ok,label)=>{if(!ok)throw Error("Bool116 intake: "+label);};
 const identity=raw=>U.identity(raw),canonical=x=>JSON.stringify(x,Object.keys(x||{}).sort());
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));}
 function parse(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.exact_unsafe_integer_tokens===0&&p.stats.exact_nonfinite_number_tokens===0,"whole safe input metadata JSON");return p.value;}
 function textBind(raw,pin){need(typeof raw==="string"&&equal(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"entire frozen source input");return raw;}
 const PROFILE={bytes:827471,sha256:"1f41226c20605c9be2e78b4a46803dac27e71b23ce6066ad3a63749c210d1d0f"};
 const SOURCES={bytes:1025781,sha256:"1117a368d92ec2e65f3ebdacc625d81b3892bd11b78bd12e80372af0725df90e"};
 async function receive(input,io){
  const profile=parse(textBind(input.complete_profile_raw,PROFILE)),sources=parse(textBind(input.complete_source_input_raw,SOURCES));
  need(profile.schema==="heptatorch.bool25-original116-finite-reader.profile.v1"&&profile.member_count===116&&profile.member_bytes===3981850&&profile.complete_required_members.length===116&&profile.complete_original_raw_ZIP_parts.length===46,"fixed original116 complete input population");
  if(input.execute_actual_member_decoding!==true)return{schema:"heptatorch.bool25-original116.receive.v1",status:"PENDING_NO_ACTUAL_ZIP_OR_MEMBER_READ",complete_profile:PROFILE,complete_source_input:SOURCES,Git_blob_reads:0,ZIP_bytes_received:0,selected_members_decoded:0,semantic_result:null,native_executed:false,Torch_executed:false,archived_code_executed:false,qualification:"HOLD"};
  need(io&&typeof io.fetchBlob==="function"&&typeof io.saveOriginal==="function"&&typeof io.saveResult==="function","explicit complete immutable read and durable output interfaces");
  const partReads=[],memberReads=[],progress=[],files=new Map();let zip=null,structure=null,result=null;
  async function checkpoint(event){progress.push(event);if(io.onProgress)await io.onProgress({...event});}
  try{
   const p=profile.whole_original_ZIP;
   need(p.bytes===30660103&&p.sha256==="f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e","exact original receipt whole ZIP");
   zip=new Uint8Array(p.bytes);let at=0;
   for(let i=0;i<46;i++){
    const row=profile.complete_original_raw_ZIP_parts[i];
    need(row.index===i&&row.start===at&&row.end===Math.min(at+675000,p.bytes)&&row.raw_identity.bytes===row.end-row.start&&row.base64_identity.bytes===4*Math.ceil(row.raw_identity.bytes/3)&&row.base64_identity.bytes<=900000,"entire consecutive original ZIP part");
    const raw=await io.fetchBlob(row.blob_sha);
    textBind(raw,row.base64_identity);need(Git.gitBlob(UTF8.encode(raw))===row.blob_sha,"whole immutable original canonical-base64 Git identity");
    const bytes=codec.decodeBase64(raw);need(equal(identity(bytes),row.raw_identity),"whole original raw ZIP part SHA and extent");
    zip.set(bytes,at);at=row.end;partReads.push({index:i,start:row.start,end:row.end,blob_sha:row.blob_sha,base64_identity:row.base64_identity,raw_identity:row.raw_identity,complete_canonical_base64_Git_and_SHA_verified:true});
    await checkpoint({stage:"whole-ZIP-part",index:i+1,count:46,complete_bytes:at});
   }
   need(at===p.bytes&&equal(identity(zip),p),"whole original ZIP complete SHA256");
   structure=ZIP.inspect(zip,{whole:p,limits:profile.complete_original_ZIP_structure.limits});
   need(equal(structure,profile.complete_original_ZIP_structure)&&structure.entry_count===209&&structure.total_uncompressed_bytes===225830476,"all original ZIP209 central local names extras ranges descriptors EOF equal previous complete V3");
   const entries=new Map(structure.entries.map(x=>[x.name,x])),prior=new Map(profile.complete_original_member_receipts.map(x=>[x.name,x]));
   need(entries.size===209&&prior.size===209,"all original unique209 members");
   let selectedBytes=0;
   for(let i=0;i<profile.complete_required_members.length;i++){
    const wanted=profile.complete_required_members[i],entry=entries.get(wanted.name),old=prior.get(wanted.name);
    need(entry&&!entry.directory&&old&&equal(old.expanded,wanted.identity)&&entry.uncompressed_bytes===wanted.identity.bytes,"exact original selected member path whole identity");
    const decoded=ZIP.member(zip,structure,entry.ordinal),r=decoded.receipt;
    for(const key of Object.keys(r))need(Object.hasOwn(old,key)&&equal(r[key],old[key]),"entire original member receipt field "+key);
    need(equal(identity(decoded.bytes),wanted.identity),"whole selected original member SHA");
    const storage=await io.saveOriginal(wanted.name,new Uint8Array(decoded.bytes),wanted.identity);
    need(storage&&equal(storage.identity,wanted.identity)&&storage.complete_remote_readback_verified===true,"complete selected original bytes durably saved and read back");
    files.set(wanted.name,decoded.bytes);selectedBytes+=decoded.bytes.length;
    memberReads.push({name:wanted.name,whole_original_identity:wanted.identity,complete_ZIP_member_receipt:r,complete_durable_storage:storage});
    await checkpoint({stage:"selected-original-member",index:i+1,count:116,complete_selected_bytes:selectedBytes,name:wanted.name,identity:wanted.identity});
   }
   need(files.size===116&&selectedBytes===3981850&&equal(identity(zip),p),"whole selected extent and unchanged complete original ZIP after reads");
   const semanticResult=semantic.read(files,profile,sources);
   result={schema:"heptatorch.bool25-original116.receive.v1",status:"PASS_FIXED_ORIGINAL116_FINITE_BYTES_AND_SEMANTICS_ONLY",complete_profile:PROFILE,complete_source_input:SOURCES,whole_original_ZIP:p,complete_original_ZIP_structure:structure,complete_original_part_readbacks:partReads,complete_selected_member_readbacks:memberReads,complete_progress:progress,whole_selected_member_count:116,whole_selected_member_bytes:selectedBytes,complete_semantic_result:semanticResult,all209_member_bodies_reexpanded_this_pass:false,original209_body_hashes_retained_from_V3:true,original_failures_reclassified:false,archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_FULL_ORIGINAL_QUALIFIER_BOUNDARIES"};
  }catch(error){
   result={schema:"heptatorch.bool25-original116.receive.v1",status:"FAIL_ORIGINAL116_ACTUAL_RECEIPT_OR_FINITE_SEMANTICS",complete_profile:PROFILE,complete_source_input:SOURCES,whole_original_ZIP:profile.whole_original_ZIP,complete_original_ZIP_structure:structure,complete_original_part_readbacks:partReads,complete_selected_member_readbacks:memberReads,complete_progress:progress,complete_failure:{name:error.name,message:error.message,stack:error.stack||"",check_ordinal:error.check_ordinal??null},original_failures_reclassified:false,archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
  }finally{files.clear();zip=null;}
  const raw=JSON.stringify(result,null,2)+"\n",saved=await io.saveResult(raw);
  need(saved&&equal(saved.identity,identity(raw))&&saved.complete_remote_readback_verified===true,"whole terminal PASS or FAIL saved with full original inputs and read back");
  return{result,complete_result_origin:saved};
 }
 return Object.freeze({receive,PROFILE,SOURCES});
}
