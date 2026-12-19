function createAutograd533RepairReplay(config){
 async function support(io){
  const raw=await io.readBlob(config.identity.blob_sha);if(typeof raw!=="string")throw Error("repair replay identity source must be whole text");
  const U=new Function(raw)();if(JSON.stringify(U.identity(raw))!==JSON.stringify({bytes:config.identity.bytes,sha256:config.identity.sha256}))throw Error("repair replay identity source pin");
  const reads=[];
  async function get(pin){
   const s=await io.readBlob(pin.blob_sha);if(typeof s!=="string")throw Error("repair replay missing whole blob "+pin.blob_sha);
   const id=U.identity(s);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("repair replay whole identity "+pin.blob_sha);
   reads.push({blob_sha:pin.blob_sha,bytes:id.bytes,sha256:id.sha256});return s;
  }
  async function parts(indexPin,kind){
   const raw=await get(indexPin),index=JSON.parse(raw),joined=[];
   let at=0;for(let i=0;i<index.parts.length;i++){
    const p=index.parts[i],s=await get(p),start=kind==="wire"?p.start:p.start_utf16,end=kind==="wire"?p.end:p.end_utf16;
    if(p.ordinal!==i||start!==at||end-start!==s.length)throw Error("repair replay complete part sequence");
    joined.push(s);at=end;
   }
   const whole=joined.join(""),expected=kind==="wire"?index.whole:index.complete_original_identity;
   if(JSON.stringify(U.identity(whole))!==JSON.stringify(expected))throw Error("repair replay complete part reconstruction");
   return whole;
  }
  return{U,get,parts,reads};
 }
 async function sourceReplay(io){
  const {U,get,parts,reads}=await support(io),stages=[],files={},produced={};
  for(const name of ["core","consumers","integration"]){
   const s=config.stages[name],program=await get(s.program),inputRaw=await get(s.input),input=JSON.parse(inputRaw);
   if(name==="consumers"&&JSON.stringify(input.core_result)!==JSON.stringify(config.stages.core.result))throw Error("consumer exact preceding stage");
   if(name==="integration"){
    const a=produced.core,b=produced.consumers;
    if(JSON.stringify(input.complete_core)!==JSON.stringify({complete_files:a.complete_files,complete_derivations:a.complete_derivations,complete_source_route:a.complete_source_route,actual_Python_executed:false}))throw Error("integration whole core output linkage");
    if(JSON.stringify(input.complete_consumers)!==JSON.stringify({complete_files:b.complete_files,complete_edits:b.complete_edits,actual_Python_executed:false}))throw Error("integration whole consumer output linkage");
   }
   const fn=new Function(program+"\n;return "+s.entry+";")(),result=fn(input,U),raw=JSON.stringify(result,null,2)+"\n";
   const expected=s.result?await get(s.result):await parts(s.result_index,"integration");
   if(raw!==expected)throw Error("entire "+name+" replay output not byte equal");
   if(result.checks!==s.checks||result.actual_Python_executed!==false)throw Error("source stage count or execution claim");
   produced[name]=result;Object.assign(files,result.complete_files);
   stages.push({name,status:result.status,checks:result.checks,complete_result:U.identity(raw),byte_equal:true});
  }
  if(Object.keys(files).length!==14||config.complete_production_roster.length!==14)throw Error("exact fourteen changed production paths");
  for(const row of config.complete_production_roster){
   const raw=await get(row);if(raw!==files[row.path])throw Error("entire final production blob not reproduced "+row.path);
  }
  return{schema:"heptatorch.autograd533.full-source-replay.v1",status:"PASS_ENTIRE_THREE_STAGE_REPLAY_AND_ALL_FOURTEEN_PRODUCTION_FILES",
   complete_stages:stages,source_checks:stages.reduce((n,s)=>n+s.checks,0),complete_production_roster:config.complete_production_roster,
   complete_whole_blob_reads:reads,whole_original_failed_native_run_preserved:true,
   Python_or_HIA_or_native_executed:false,original_archive_decoded:false,complete_222_file_intake_claimed:false,
   original_unknown_eleven_file_batch_retained:true,full_frontend_qualified:false};
 }
 async function wireReplay(io){
  const {U,get,parts,reads}=await support(io);
  const codec=new Function(await get(config.wire.codec))();
  const utf8=new Function((await get(config.wire.utf8))+"\n;return createStrictUtf8();")();
  const parse=new Function(await get(config.wire.lossless))();
  const values={};
  for(const [name,pin]of Object.entries(config.wire.original_receipts)){
   const completeRaw=await get(pin),receipt=parse(completeRaw).value.complete_file_receipt;
   const bytes=new Uint8Array(receipt.complete_original_identity.bytes);
   let at=0;for(let i=0;i<receipt.complete_parts.length;i++){
    const p=receipt.complete_parts[i],encoded=await get(p.base64),b=codec.decodeBase64(encoded);
    if(p.index!==i||p.start!==at||p.end-p.start!==b.length||JSON.stringify(U.identity(b))!==JSON.stringify(p.raw_identity))throw Error("wire stored raw part");
    bytes.set(b,at);at=p.end;
   }
   if(at!==bytes.length||JSON.stringify(U.identity(bytes))!==JSON.stringify(receipt.complete_original_identity))throw Error("wire whole original file");
   values[name]=name==="runtime"?parse(utf8.decode(bytes)).value:bytes;
  }
  values.partial_report=parse(await get(config.wire.partial_report)).value;
  values.fixtures=parse(await get(config.wire.original_fixture)).value;
  const program=await get(config.wire.program),result=new Function(program+"\n;return auditAutograd533WireAndRoute;")()(values,U);
  const raw=JSON.stringify(result,null,2)+"\n",expected=await parts(config.wire.result_index,"wire");
  if(raw!==expected||result.checks!==84983||result.complete_frames.length!==1861)throw Error("entire exact original wire audit result");
  return{schema:"heptatorch.autograd533.original-wire-replay.v1",status:"PASS_ORIGINAL_1861_FRAMES_AND_SNAPSHOT_REPLAY_FAILURE_RETAINED",
   original_wire_checks:result.checks,complete_result:U.identity(raw),complete_whole_blob_reads:reads,
   actual_first_mismatch:result.actual_first_mismatch,complete_222_file_intake_claimed:false,
   no_original_archive_decoding:true,no_new_native_execution:true,full_frontend_qualified:false};
 }
 return{sourceReplay,wireReplay};
}
return createAutograd533RepairReplay;
