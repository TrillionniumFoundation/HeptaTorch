async function rootTensorV2ReplayPhase60(phase,D){
 const {U,C,CF,R,state,tools,G,replayer,fixed}=D,ns="TensorV2Root60:"+phase;
 const cap=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096}),reads=[],captures=[];
 let result,returned=false,throwPresent=false;
 try{
  result=await replayer(fixed,phase,async(p,label)=>{const ordinal=reads.length;reads.push({ordinal,label,pin:p,status:"STARTED"});const raw=await R(p,tools,state,U,G,ns+":Read:"+ordinal);reads[ordinal].status="COMPLETE_IDENTITY_VERIFIED";return raw;},async v=>{cap.required("complete-original-phase-capture-before-expected",v);captures.push(v);});
  returned=true;cap.required("complete-original-replayer-return",result);
 }catch(e){throwPresent=true;cap.required("complete-original-replayer-throw",e);}
 cap.required("complete-read-roster",reads);
 const raw=C.render(C.pack(cap.snapshot()));
 state.set(ns+":CompleteCaptureRaw",raw);state.set(ns+":OriginalCaptures",captures);state.set(ns+":ReadRoster",reads);state.set(ns+":OriginalOutcomePresence",{return_present:returned,throw_present:throwPresent});
 if(returned)state.set(ns+":CompleteReturn",result);
 const status={phase,returned,throw_present:throwPresent,status:returned?result.receipt.status:"FAILED_COMPLETE_ORIGINAL_CAPTURE_PRESERVED",checks:returned?result.receipt.checks:null,models:returned?result.receipt.models:null,source_reads:reads.length,capture_bytes:U.identity(raw).bytes};
 state.set(ns+":Status",status);return status;
}