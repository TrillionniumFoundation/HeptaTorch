async function receiveMain3908Original48MetadataFiles(D,P,load,store){
 const U=new Function(D.identity)(),utf8=new Function(D.utf8+";return createStrictUtf8();")(),parseJSON=new Function(D.lossless)(),codec=new Function(D.codec)(),SHA=new Function(D.sha+";return createStreamingSHA256();")(),TF=new Function(D.transport+";return createShort32FailureReceiver;")();
 const intake=new Function(D.intake+";return createMain3908Original48MetadataLogIntake;")()(U,utf8,parseJSON,codec,TF,SHA);
 const reader=new Function(D.file_receiver+";return createMain3908Original48MetadataFileReceiver;")()(U,utf8,codec,intake);
 const admission=load("N3908NEW:metadata-intake-admission"),records=load("N3908NEW:metadata-records"),guard=load("N3908NEW:METADATA22_GUARD");
 if(!guard||guard.status!=="STARTED")throw Error("single exact metadata receipt guard");
 const results=[];
 const io={
  startFile(file){const k="N3908NEW:metadata-file-state:"+file.path;if(load(k)!==undefined)throw Error("file already attempted; immutable recovery required "+file.path);store(k,{status:"STARTED",complete_original_file:file});},
  capture(row){store("N3908NEW:metadata-part:"+row.file+":"+row.index,row);},
  async publish_part(raw,path,index,expected){const pin=await P.publish(raw,"metadata-original48-base64/"+path+"/"+index);if(pin.bytes!==expected.bytes||pin.sha256!==expected.sha256)throw Error("part publication identity");return pin;},
  checkpoint(row){store("N3908NEW:metadata-file-state:"+row.file,{status:"IN_PROGRESS",...row});},
  readCapturedPart(path,index){return load("N3908NEW:metadata-part:"+path+":"+index).canonical_base64;},
  publish(raw,label){return P.publish(raw,label);},
  captureWhole(path,raw,result){store("N3908NEW:metadata-whole:"+path,raw);store("N3908NEW:metadata-file-result:"+path,result);}
 };
 try{
  for(const file of admission.inventory.files){
   const result=await reader.receiveOne(file,records,io);
   const receipt=await P.publish(JSON.stringify(result,null,2)+"\n","metadata-original48-file-receipt/"+file.path);
   results.push({...result,complete_file_receipt:receipt});
   store("N3908NEW:metadata-file-state:"+file.path,{status:"COMPLETE",receipt,whole:result.whole_original_UTF8_blob});
   store("N3908NEW:metadata-file-receipts",results.slice());
  }
  const result={schema:"heptatorch.main3908.original48.complete-metadata-file-reception.v1",status:"PASS_ALL_TWENTYTWO_COMPLETE_ORIGINAL_METADATA_FILES_ONLY",complete_files:results,inventory:load("N3908NEW:metadata-inventory-pin"),whole_log:load("N3908NEW:metadata-joblog-pin"),complete_inventory_admission:admission.proof,whole_ZIP_received_in_this_host:false,TAR_decoded:false,application_payload_received:false,native_executed:false};
  store("N3908NEW:metadata-file-reception-result",result);
  const pin=await P.publish(JSON.stringify(result,null,2)+"\n","metadata-original48-complete-file-reception");
  store("N3908NEW:metadata-file-reception-result-pin",pin);
  store("N3908NEW:METADATA22_GUARD",{...guard,status:"COMPLETE_BYTES",complete_files:results.map(r=>r.path),result:pin});
  return{status:result.status,files:results.length,raw_bytes:results.reduce((n,r)=>n+r.complete_original_identity.bytes,0),result:pin};
 }catch(error){
  const failure={schema:"heptatorch.main3908.original48.metadata-host-failure.v1",status:"ACTUAL_METADATA_HOST_FAILURE",error:String(error),stack:error.stack,complete_files:results,inventory:load("N3908NEW:metadata-inventory-pin"),whole_log:load("N3908NEW:metadata-joblog-pin"),no_automatic_retry:true};
  store("N3908NEW:metadata-file-reception-failure",failure);store("N3908NEW:METADATA22_GUARD",{...guard,status:"FAILED",error:String(error)});
  const pin=await P.publish(JSON.stringify(failure,null,2)+"\n","metadata-original48-actual-host-failure");return{status:failure.status,error:String(error),failure:pin};
 }
}
