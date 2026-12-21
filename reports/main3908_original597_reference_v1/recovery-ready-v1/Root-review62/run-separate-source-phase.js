async function runRootOriginal597Phase62(phase,D){
"use strict";
const {U,T,G,C,CF,R,IO,freeze,tools,state,input,program,ready}=D;
if(!["upstream","source47","tar","suite","reference"].includes(phase))throw Error("fixed separate SOURCE phase only");
const ns="AD597Root62:"+phase;
if(state.get(ns+":Entered")||state.get(ns+":OriginalRaw")||state.get(ns+":Frozen"))throw Error("phase already entered; no automatic replay");
state.set(ns+":Entered",{phase,current_native_qualified:false,old_cases_scope_restarted:false});
const cap=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
let count=0;
const callback=async p=>{const raw=await R(p,tools,state,U,G,ns+":Read");cap.required("complete-source-input-"+count++,{pin:p,raw});return raw;};
try{
const run=new Function(program+";return replayOriginal597Recovery;")(),result=await run(input,callback,phase);
cap.required("complete-original-independent-return",result);
const raw=JSON.stringify(result,null,2)+"\n",capture=C.render(C.pack(cap.snapshot()));
state.set(ns+":OriginalRaw",raw);state.set(ns+":OriginalCapture",capture);
const author=ready.completed_author_phases.find(x=>x.phase===phase);
if(!author)throw Error("fixed complete author phase required");
const expected=await R(author.pin,tools,state,U,G,ns+":ExpectedAfterOriginal");
if(raw!==expected)throw Error("Root phase bytes differ from author");
const io=IO(U,G,tools,state,ns+":Freeze"),prefix="reports/main3908_original597_reference_v1/recovery-ready-v1/Root-review62/"+phase;
const fr=await freeze(raw,prefix+"/result.json",io,U,G,T),fc=await freeze(capture,prefix+"/complete-original.capture.json",io,U,G,T);
const frozen={files:[...fr.files,...fc.files],result:fr.whole,capture:fc.whole,phase,root_checks:result.checks.length,whole_author_result_equal:true,source_reads:count};
state.set(ns+":Frozen",frozen);
return{phase,status:result.status,checks:result.checks.length,readCallbacks:count,result:fr.whole,capture:fc.whole};
}catch(e){
cap.required("complete-original-independent-throw",e);state.set(ns+":CompleteFailureCapture",C.render(C.pack(cap.snapshot())));
return{phase,status:"SOURCE_REPLAY_STOPPED",message:String(e?.message??e)};
}
}
