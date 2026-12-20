async function replayMain3908SavedWindow0FinishV2(input,io){
"use strict";
const U=io.identity,ownReads=[];
function need(v,n){if(!v)throw Error("saved-window0 metadata replay: "+n);}
async function read(pin,label){
 const raw=await io.read(pin),h=U.identity(raw);
 need(h.bytes===pin.bytes&&h.sha256===pin.sha256,"complete immutable source "+label);
 ownReads.push({label,pin});return raw;
}
const code=await read(input.program,"saved-only continuation"),
 fixedRaw=await read(input.fixed_input,"fixed pending input"),
 expectedRaw=await read(input.expected_pending,"complete prior pending result"),
 reviewCode=await read(input.reviewer,"finite source reviewer"),
 expectedReview=await read(input.expected_review,"complete prior source review");
const fixed=JSON.parse(fixedRaw);
need(fixed.complete_continuation_START===null,"fixed source package has no continuation START");
const entry=new Function(code+";return finishMain3908Fixed1071Window0SavedParts;")();
const state=new Map();let metadataFetches=0,mutations=0;
const readOnlyTools={
 async mcp__codex_apps__github_fetch_blob(args){metadataFetches++;return await io.tools.mcp__codex_apps__github_fetch_blob(args);},
 async mcp__codex_apps__github_create_blob(){mutations++;throw Error("metadata replay must not publish");}
};
const actual=await entry(fixed,{tools:readOnlyTools,load:k=>state.get(k),store:(k,v)=>state.set(k,v)},{finish_existing_saved_parts:false});
const raw=JSON.stringify(actual,null,2)+"\n";
need(raw===expectedRaw,"entire64-read pending output reproduced byte for byte");
need(metadataFetches===64&&mutations===0&&!state.has("FIXED1071_SAVED_WINDOW0_FINISH:GUARD"),"no original saved parts, mutation or continuation START");
const review=new Function(reviewCode+";return reviewMain3908SavedFinishOnly;")()(code,actual,U);
need(JSON.stringify(review,null,2)+"\n"===expectedReview,"entire34-check source review reproduced byte for byte");
const missingResponses=[
 {isError:true,content:[{type:"text",text:"EXPLICIT_NONNATIVE_TOOL_ERROR_CONTROL"}],structuredContent:{control:"transport"}},
 {isError:false,content:[{type:"text",text:"EXPLICIT_NONNATIVE_MISSING_BODY_CONTROL"}],structuredContent:{content:null,control:"missing-content"}}
],controls=[];
for(const response of missingResponses){
 const isolated=new Map();let calls=0,creates=0,observed;
 const fakeTools={
  async mcp__codex_apps__github_fetch_blob(){calls++;return response;},
  async mcp__codex_apps__github_create_blob(){creates++;throw Error("nonnative control must not publish");}
 };
 try{await entry(fixed,{tools:fakeTools,load:k=>isolated.get(k),store:(k,v)=>isolated.set(k,v)},{finish_existing_saved_parts:false});}
 catch(error){observed=String(error);}
 const retained=isolated.get("FIXED1071_SAVED_WINDOW0_FINISH:LAST_UNVALIDATED_READ");
 need(observed==="Error: entire fixed immutable readback unavailable","exact missing complete body refusal");
 need(calls===1&&creates===0&&!isolated.has("FIXED1071_SAVED_WINDOW0_FINISH:GUARD"),"control stops before source execution, publication or START");
 need(retained&&JSON.stringify(retained.complete_tool_response)===JSON.stringify(response)&&retained.pin.blob_sha===fixed.identity.blob_sha&&retained.label==="identity source","entire missing-body response captured before refusal");
 controls.push({explicit_non_native:true,complete_response:response,observed_exception:observed,fetch_calls:calls,create_calls:creates,complete_retained_response:retained,actual_original_part_reads:0,actual_original_decode_calls:0,continuation_START:false});
}
return{
 schema:"heptatorch.main3908.fixed1071.saved-window0.finish-replay.v2",
 status:"PASS_EXACT_METADATA_SOURCE_REPLAY_AND_TWO_NONNATIVE_FAILURE_CONTROLS_ONLY",
 complete_source_input_roster:ownReads,
 complete_pending_result:actual,
 complete_finite_source_review:review,
 complete_missing_body_controls:controls,
 complete_pending_identity:U.identity(raw),
 complete_review_identity:U.identity(expectedReview),
 actual_complete_metadata_reads:metadataFetches,
 actual_original_part_reads:0,
 actual_original_inflate_calls:0,
 actual_whole_file_finalization_calls:0,
 actual_mutations:mutations,
 actual_continuation_STARTED:false,
 original_failure_reclassified:false,
 all1071_originals_received:false
};
}
