async function runRealBoundaryStreamControls(make,hashAPI,codec,parseJSON,sha,contractRaw,originalManifestRaw,fixed,progress){
 const {identity,utf8}=hashAPI,reader=make(identity,codec,parseJSON,sha),MiB=1048576,clone=x=>JSON.parse(JSON.stringify(x));
 const c=JSON.parse(contractRaw),m=JSON.parse(originalManifestRaw),files=[];
 let total=0;
 for(let i=0;i<m.complete_payload.files.length;i++){
  const original=m.complete_payload.files[i],row={path:original.path,role:original.role,bundle_offset:total};
  let bytes;
  if(Object.hasOwn(fixed,original.path))bytes=utf8(fixed[original.path]);
  else if(i===0)bytes={padding:64*MiB-5};
  else if(i===1)bytes=Uint8Array.from({length:27},(_,j)=>(j*197+255)&255);
  else bytes=i%4===0?new Uint8Array(0):utf8("fixture-"+i+"\n");
  const size=bytes instanceof Uint8Array?bytes.length:bytes.padding;
  files.push({...row,bytes,extent:size});total+=size;
 }
 let raw=new Uint8Array(total);
 for(const f of files){if(f.bytes instanceof Uint8Array)raw.set(f.bytes,f.bundle_offset);else raw.fill(90,f.bundle_offset,f.bundle_offset+f.extent);}
 const described=files.map(f=>({path:f.path,role:f.role,bundle_offset:f.bundle_offset,identity:identity(raw.subarray(f.bundle_offset,f.bundle_offset+f.extent))}));
 const parts=[],bundles=[];
 for(let at=0,index=0;at<raw.length;at+=64*MiB,index++){
  const bytes=raw.subarray(at,Math.min(raw.length,at+64*MiB)),local=[];
  for(let p=0;p<bytes.length;p+=MiB){const fact=identity(bytes.subarray(p,Math.min(bytes.length,p+MiB)));
   const item={index:parts.length,offset:at+p,bundle_index:index,bundle_part_index:local.length,bundle_offset:p,...fact};
   parts.push(item);local.push(item);
  }
  bundles.push({member:c.bundle_members[index],offset:at,identity:identity(bytes),parts:local,part_count:local.length});
 }
 const whole=identity(raw),roles={},inventory={};
 for(const f of described){roles[f.role]=(roles[f.role]||0)+1;inventory[f.path]=f.identity;}
 for(const b of bundles)inventory[b.member]=b.identity;
 m.complete_payload={layout:"ordered-complete-file-stream-in-bounded-bundles.v2",identity:whole,files:described,bundles,parts,part_count:parts.length,part_bytes:MiB};
 m.complete_artifact_payloads=inventory;
 m.expected_complete_population={...m.expected_complete_population,bytes:whole.bytes,files:described.length,roles,complete_paths:described.map(f=>f.path)};
 const byName=new Map(described.map(f=>[f.path,f]));
 for(const [path,key]of [["recovered/complete-child-diagnostics.json","complete_child_diagnostics"],["recovered/complete-archive-readback.json","complete_original_archive_readback"],["recovered/recovery-result.json","complete_recovery_report"]])
  m.whole_original_failure_scope[key]=byName.get(path).identity;
 for(const row of m.whole_original_failure_scope.complete_inner_process_records)for(const key of ["input","stdout","stderr"]){
  const f=byName.get("recovered/complete-members/"+row.complete_paths[key]);
  row.actual_saved_presence[key]=Boolean(f);
  if(f){row.complete_original_record[key+"_bytes"]=f.identity.bytes;row.complete_original_record[key+"_sha256"]=f.identity.sha256;}
 }
 const manifestRaw=JSON.stringify(m),manifestIdentity=identity(manifestRaw),profile="short32v2";
 reader.validateManifest({profile,contractRaw,manifestRaw});
 raw=null;
 const binding={run:1,attempt:1,head:"0".repeat(40)};
 function payloadPart(index){
  const p=parts[index],bytes=new Uint8Array(p.bytes);
  for(const f of files){const left=Math.max(p.offset,f.bundle_offset),right=Math.min(p.offset+p.bytes,f.bundle_offset+f.extent);
   if(right<=left)continue;
   if(f.bytes instanceof Uint8Array)bytes.set(f.bytes.subarray(left-f.bundle_offset,right-f.bundle_offset),left-p.offset);
   else bytes.fill(90,left-p.offset,right-p.offset);
  }
  const fact=identity(bytes);
  if(fact.bytes!==p.bytes||fact.sha256!==p.sha256)throw Error("fixture provider differs from whole independent reference");
  return{index,hex:reader.toHex(bytes),proof:{index,offset:p.offset,bundle_index:p.bundle_index,bundle_part_index:p.bundle_part_index,
   bundle_offset:p.bundle_offset,bundle:bundles[p.bundle_index].identity,part:fact,whole,manifest:manifestIdentity,
   contract:reader.profiles[profile].contractIdentity,
   official:{run:binding.run,attempt:binding.attempt,head:binding.head,workflow:reader.profiles[profile].workflow,
    name:reader.profiles[profile].partPrefix+index,conclusion:"success",actual_job_head_field_present:true,actual_job_attempt_field_present:true},
   original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false,
   synthetic_fixture_not_an_actual_official_receipt:true}};
 }
 const base={profile,contractRaw,manifestRaw,binding},extracted=[],cross=described[1],zero=described.find(f=>f.identity.bytes===0);
 const proof=await reader.assembleStream({...base,extractPaths:[cross.path,zero.path],onFile:async row=>extracted.push({path:row.proof.path,hex:row.hex,identity:row.proof.identity}),
  getPart:async index=>{if(progress&&index%16===0)progress({phase:"synthetic-complete-stream",part:index,total:parts.length});return payloadPart(index);}});
 if(!proof.all_raw_binary_bytes_streamed||proof.complete_files.length!==described.length||proof.bundles.length!==2)throw Error("complete stream proof");
 const independentCross=await reader.readCompleteFile({...base,path:cross.path,getPart:async index=>payloadPart(index)});
 const independentZero=await reader.readCompleteFile({...base,path:zero.path,getPart:async()=>{throw Error("zero file must require no part");}});
 if(independentCross.hex!==extracted.find(f=>f.path===cross.path).hex||independentZero.hex!==""||independentZero.proof.complete_covering_parts.length!==0)throw Error("complete-file extraction");
 if(independentCross.proof.complete_covering_parts.length!==2||independentCross.proof.whole_payload_received!==false)throw Error("cross-boundary scoped proof");
 const cases=[];
 async function reject(name,edit){let message=null;try{await edit();}catch(e){message=String(e.message||e);}if(message===null)throw Error("negative accepted "+name);cases.push({name,rejected:true,message});}
 await reject("missing-covering-part",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>index===63?payloadPart(index):undefined}));
 await reject("mixed-receiving-run",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>{const r=payloadPart(index);r.proof.official.run++;return r;}}));
 await reject("mixed-attempt",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>{const r=payloadPart(index);r.proof.official.attempt++;return r;}}));
 await reject("mixed-head",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>{const r=payloadPart(index);r.proof.official.head="1".repeat(40);return r;}}));
 await reject("wrong-covering-part-hex",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>{const r=payloadPart(index);r.hex=(r.hex[0]==="0"?"1":"0")+r.hex.slice(1);return r;}}));
 await reject("truncated-covering-part",()=>reader.readCompleteFile({...base,path:cross.path,getPart:async index=>{const r=payloadPart(index);r.hex=r.hex.slice(0,-2);return r;}}));
 await reject("duplicate-first-assembly-part",()=>reader.assembleStream({...base,getPart:async index=>payloadPart(0)}));
 await reject("missing-first-assembly-part",()=>reader.assembleStream({...base,getPart:async()=>undefined}));
 await reject("duplicate-selected-complete-file",()=>reader.assembleStream({...base,extractPaths:[cross.path,cross.path],onFile:async()=>{},getPart:async index=>payloadPart(index)}));
 return{schema:"heptatorch.bounded-bundle-host.real64MiB-boundary-controls.v1",synthetic_transport_bytes_not_original_runtime_payload:true,
  independent_reference:"existing whole-byte SHA256 and one complete original byte allocation; stream consumer reconstructs bounded parts independently",
  fixture:{manifest:manifestIdentity,whole,files:described.length,parts:parts.length,bundles:bundles.map(({parts,...b})=>b),crossing_file:cross,empty_file:zero},
  complete_assembly_proof:proof,complete_crossing_file_proof:independentCross.proof,complete_empty_file_proof:independentZero.proof,
  extracted_complete_files:extracted,complete_rejection_controls:cases,all_controls_passed:true,
  native_or_Torch_executed:false,actual_original_artifact_replayed:false,application_qualified:false,full_PyTorch_rewrite_complete:false};
}