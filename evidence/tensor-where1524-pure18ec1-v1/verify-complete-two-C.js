function verifyPureActivationC(input,helpers){
 const {h,bh,verifyH}=helpers;
 const need=(v,m)=>{if(!v)throw Error(m);},enc=bh.utf8;
 function canonical(x){return x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 const same=(a,b)=>canonical(a)===canonical(b),text=s=>s.content.filter(v=>v.type==="text").map(v=>v.text).join("\n"),parse=s=>h.losslessJson(text(s));
 function pin(t){const b=enc(t);return{git:bh.gitBlob(b),bytes:b.length,sha256:h.sha256(b)};}
 need(same(pin(input.reviewText),{git:"cc4cac32092bbd29b0877847de3f9c378e43ad82",bytes:618265,sha256:"2659a1bde0f01306792f849b50e35398379ef925dea191aa6c194dfc567b970f"}),"exact whole reviewed C and pure packet");
 need(same(pin(input.approvalText),{git:"2db1fe4f3d7d63f0782e4dabeb09121615bb8563",bytes:247897,sha256:"9ab49158e4a6d01ae03ba1dfdaba3d0e53a4cd56956dc546c7646ed6408f277f"}),"exact original two-C ROOT approval");
 const review=JSON.parse(input.reviewText),approval=JSON.parse(input.approvalText),plans=review.exact_materialization,byName=Object.fromEntries(plans.map(p=>[p.name,p]));
 need(plans.length===2&&same(approval.exact_materialization,plans)&&approval.H_dispatch_authorized===false,"two C approved, pure H separately pending");
 need(h.sha256(enc(canonical(review.exact_request)))===review.exact_request_canonical_sha256
      &&review.exact_request_canonical_sha256==="a8feb0a0c6fb2ad0ae063da11ebc4c580450bcb3ce6f6c5effe330b6ba82cd87","exact frozen pure request");
 const bodies={"actual-SOURCE-authority":review.complete_source_authority.text,"pure-exact-intent":review.complete_intent.text};
 const freshPins=Object.fromEntries(review.fresh_preconditions.files.map(p=>[p.name,p])),absencePaths=new Set(review.fresh_preconditions.explicit_absence_paths);
 const writes={},infos={},pages={},fresh={},absences={},errors=[],operations={};let failedParentWrite=0;
 function missing(r,ordinal,source){
  if(!r.sdk)return false;
  const t=text(r.sdk),match=t.match(/FileNotFoundError: \[Errno 2\] No such file or directory: '([^']+)'/);
  if(r.sdk.isError===true&&match&&(r.request.path.split("/").includes(match[1])||match[1]===r.request.path)){
   (absences[r.request.path]??=[]).push({ordinal,path:r.request.path,missing_component:match[1],source});return true;
  }
  return false;
 }
 function error(r,ordinal){errors.push({ordinal,kind:r.kind,name:r.name,original_error:r.sdk?text(r.sdk):r.rpc_error});}
 for(let i=0;i<input.records.length;i++){
  const r=input.records[i];need(r.ordinal===i,"all original SDK order");
  need(["h_file_info","h_binary_write","h_binary_read","h_operation_start","h_operation_status","h_operation_result"].includes(r.tool),"file APIs only inside C evidence");
  if(r.kind==="absence"){
   need(r.tool==="h_file_info"&&r.request.host==="ai395"&&absencePaths.has(r.request.path),"exact absence path");
   if(missing(r,i,"direct original file_info"))continue;
   need(r.rpc_error||r.sdk?.isError,"unexpected existing input/output");error(r,i);continue;
  }
  if(r.kind==="absence_operation_start"){
   need(r.tool==="h_operation_start"&&r.name==="actual-SOURCE-authority"
      &&r.request.idempotency_key==="runtime-validation-fixed60-pure-activation-authority-absence-v1"
      &&same(r.request.operation,{tool:"file_info",arguments:{host:"ai395",path:plans[0].path}}),"only exact durable read operation");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk);need(!operations.start&&a.reused===false&&a.tool_name==="file_info","one original read admission");
   operations.start={ordinal:i,request:r.request,value:a};continue;
  }
  if(r.kind==="absence_operation_status"){
   need(r.tool==="h_operation_status"&&r.request.operation_id===operations.start?.value.operation_id,"original read status");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk);need(a.operation_id===r.request.operation_id&&a.tool_name==="file_info","same operation status");operations.status={ordinal:i,value:a};continue;
  }
  if(r.kind==="absence_operation_result"){
   need(r.tool==="h_operation_result"&&r.request.operation_id===operations.start?.value.operation_id&&r.request.offset===0&&r.request.limit===16384,"original read payload");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk),raw=h.b64(a.data_base64);
   need(a.operation_id===r.request.operation_id&&a.offset===0&&a.next_offset===raw.length&&a.total_bytes===raw.length&&a.eof===true&&h.sha256(raw)===a.result_sha256,"complete immutable original read SDK bytes");
   need(operations.status?.value.payload_available===true&&operations.status.value.owned_future_active===false,"completed observed read result");
   const original=h.losslessJson(h.boundedUtf8Decode(raw));
   const logical={request:operations.start.request.operation.arguments,sdk:original};
   need(missing(logical,i,"original immutable file_info operation payload"),"durable operation proves exact path absent");
   operations.result={ordinal:i,operation_id:a.operation_id,bytes:raw.length,sha256:a.result_sha256,original_payload_text:h.boundedUtf8Decode(raw)};continue;
  }
  if(r.kind==="fresh"){
   const p=freshPins[r.name];need(p&&r.tool==="h_file_info"&&same(r.request,{host:"ai395",path:p.path}),"exact fresh input");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk);need(!fresh[r.name]&&a.path===p.path&&a.size===p.bytes&&a.sha256===p.sha256&&a.mode===p.mode&&a.metadata?.mode===p.mode&&a.metadata?.link_count===1&&typeof a.version==="string","whole fresh input pin");
   if(p.version!==undefined)need(a.version===p.version,"prior SOURCE version unchanged");fresh[r.name]={ordinal:i,...a};continue;
  }
  if(r.kind==="atomic_write"){
   const p=byName[r.name];need(p&&r.tool==="h_binary_write"&&same(r.request,p.request)&&r.request.expected_version==="absent","exact two-C bytes and absent write");
   need(same(pin(h.boundedUtf8Decode(h.b64(r.request.data_base64))),p.pin)&&h.boundedUtf8Decode(h.b64(r.request.data_base64))===bodies[r.name],"whole approved write bytes");
   need(absences[p.path]?.some(a=>a.ordinal<i),"actual absence precedes every attempted write");
   if(r.rpc_error||r.sdk?.isError){
    if(r.name==="actual-SOURCE-authority"&&r.sdk&&text(r.sdk).includes("FileNotFoundError: [Errno 2] No such file or directory: 'where1524-fixed60-pure-SOURCE-authority-after17813-v1'"))failedParentWrite++;
    error(r,i);continue;
   }
   const a=parse(r.sdk);need(!writes[r.name]&&a.written===p.pin.bytes&&a.size===p.pin.bytes&&a.sha256===p.pin.sha256&&a.mode===384&&typeof a.version==="string","one positive exact atomic write per input");
   writes[r.name]={ordinal:i,...a};continue;
  }
  if(r.kind==="positive_info"){
   const p=byName[r.name];need(p&&r.tool==="h_file_info"&&same(r.request,{host:"ai395",path:p.path}),"independent C file_info");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk);need(!infos[r.name]&&a.path===p.path&&a.size===p.pin.bytes&&a.sha256===p.pin.sha256&&a.mode===384&&a.metadata?.mode===384&&a.metadata?.link_count===1&&a.version===writes[r.name]?.version&&i>writes[r.name].ordinal,"same published whole C identity");
   infos[r.name]={ordinal:i,...a};continue;
  }
  if(r.kind==="binary_readback"){
   const p=byName[r.name],inf=infos[r.name];need(p&&inf&&r.tool==="h_binary_read"&&Number.isInteger(r.page_index)&&r.page_index>=0&&r.page_index<Math.ceil(p.pin.bytes/65536),"exact page population");
   need(same(r.request,{host:"ai395",path:p.path,offset:r.page_index*65536,limit:65536,expected_version:inf.version}),"same exact independent version page");
   if(r.rpc_error||r.sdk?.isError){error(r,i);continue;}
   const a=parse(r.sdk),raw=h.b64(a.data_base64),want=enc(bodies[r.name]).slice(r.request.offset,r.request.offset+65536);
   need(a.path===p.path&&a.size===p.pin.bytes&&a.offset===r.request.offset&&a.next_offset===a.offset+raw.length&&a.version===inf.version&&a.eof===(a.next_offset===p.pin.bytes)
       &&raw.length===want.length&&h.sha256(raw)===a.chunk_sha256&&h.sha256(want)===a.chunk_sha256,"complete page bounds/hash");
   for(let j=0;j<raw.length;j++)need(raw[j]===want[j],"complete readback byte equality");
   pages[r.name]??={};need(!pages[r.name][r.page_index],"one successful original page");pages[r.name][r.page_index]={ordinal:i,offset:a.offset,bytes:raw.length,sha256:a.chunk_sha256,raw};continue;
  }
  throw Error("unexpected C record kind "+r.kind);
 }
 need(Object.keys(fresh).length===6&&Object.keys(absences).length===3&&Object.keys(writes).length===2&&Object.keys(infos).length===2&&failedParentWrite===1,"all preconditions, both C, original parent failure preserved");
 need(h.sha256(enc(canonical(input.parentRequest)))==="0f521cac2d3fbdfc70a81ab15eb1e14446f9feae67b0230f69b9464e654ddb1e","only exact separate empty-parent creation request");
 const parent=verifyH(h.losslessJson(input.parentAuthorityText),input.parentRequest,{h,bh}),pr=parent.report;
 need(pr.status==="PASS_ONE_NEW_EMPTY_DIRECTORY_ONLY"&&pr.path===plans[0].path.slice(0,plans[0].path.lastIndexOf("/"))
      &&pr.directory.mode===448&&same(pr.entries,[])&&pr.files_created===0&&pr.existing_parent_identity_permissions_and_ownership_unchanged===true
      &&pr.parent_directory_entry_insertion_explicit===true&&pr.no_SOURCE_native_Torch_or_replay_executed===true,"actual creation of only new empty0700 parent");
 for(const k of ["dev","ino","mode","uid","gid"])need(same(pr.parent_before[k],pr.parent_after[k]),"existing parent identity/permissions unchanged");
 let total=0,pageCount=0;const files=[];
 for(const p of plans){
  const n=Math.ceil(p.pin.bytes/65536);need(pages[p.name]&&Object.keys(pages[p.name]).length===n,"all pages");
  const b=new Uint8Array(p.pin.bytes),rows=[];let at=0;
  for(let j=0;j<n;j++){const x=pages[p.name][j];need(x.offset===at&&x.ordinal>infos[p.name].ordinal,"complete contiguous body after independent info");b.set(x.raw,at);at+=x.bytes;rows.push({ordinal:x.ordinal,offset:x.offset,bytes:x.bytes,sha256:x.sha256});}
  need(at===p.pin.bytes&&h.sha256(b)===p.pin.sha256&&bh.gitBlob(b)===p.pin.git&&h.boundedUtf8Decode(b)===bodies[p.name],"complete C whole text");
  total+=at;pageCount+=n;files.push({name:p.name,path:p.path,...p.pin,mode:384,link_count:1,version:infos[p.name].version,write_ordinal:writes[p.name].ordinal,info_ordinal:infos[p.name].ordinal,pages:rows});
 }
 need(total===180529&&pageCount===4,"two files180529bytes/fourpages");
 return{schema:"heptatorch.fixed60.pure-activation-C-complete-verification.v1",status:"PASS_TWO_CREATE_ONLY_C_FILES_AND_EXACT_FRESH_PREREQUISITES_ONLY",
 original_record_count:input.records.length,original_errors_preserved:errors,complete_files:files,whole_bytes:total,complete_read_pages:pageCount,independent_infos:2,
 explicit_absences:absences,fresh,read_operation:operations.result,parent_creation_job_id:parent.job_id,parent_creation_report:pr,
 exact_pure_request_canonical_sha256:review.exact_request_canonical_sha256,original_parent_FileNotFound_preserved:true,
 source43_unchanged:true,producer267_unchanged:true,native17813_not_rerun:true,pure_replay_not_dispatched:true};
}