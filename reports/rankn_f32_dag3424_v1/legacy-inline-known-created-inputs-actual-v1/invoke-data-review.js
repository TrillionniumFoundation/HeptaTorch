async function executeFrozenKnownCreatedLeafDataReview(input){
 const ev=s=>new Function("return ("+s+"\n);")(),p=input.packet,U=new Function(p.complete_identity_utility)(),id=U.identity;
 const need=(v,m)=>{if(!v)throw Error("frozen known-created data review execution: "+m);};
 const readerPin={bytes:21713,sha256:"70cf5f7ea855c9e1ca375fd27e5381256d83f51fe66d4995f364df9cdd0325ee"};
 need(JSON.stringify(id(input.complete_reader))===JSON.stringify(readerPin),"entire fixed corrected reader");
 const started=Date.now();let report;
 try{report=ev(input.complete_reader)({packet:p,complete_packet_raw:input.complete_packet_raw,raw:input.complete_actual_raw,complete_decoder:input.complete_decoder});}
 catch(error){report={schema:"heptatorch.current3424.known-created-rank2-corrected-data-reader-execution-failure.v1",status:"FAIL_NEW_PURE_DATA_REVIEWER",error:String(error&&error.message||error),stack:String(error&&error.stack||""),elapsed_ms:Date.now()-started,complete_reader:readerPin,source_report:id(input.complete_actual_raw),HIA_VM_reexecuted:false};}
 const raw=JSON.stringify(report,null,2),receipt=await input.persist(raw);
 return{report,raw,receipt};
}