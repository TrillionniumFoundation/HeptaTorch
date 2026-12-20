function reviewW10ProbeCallbacks(sources,U,G,capture){
"use strict";
const sourceChecks=[],check=(v,s)=>{if(!v)throw Error("W10 probe source peer: "+s);sourceChecks.push(s);};
check(U.identity(sources.candidate).bytes===9818&&U.identity(sources.candidate).sha256==="7b806c5b8e43a7a124c591046514d013a24b422f0ae4970bc2b5118897a18c9c"&&G(sources.candidate,U)==="9e19d5c5f8430dd0d5cfabb65bbc9825014d5fbe","entire fixed recovery source");
check(U.identity(sources.IO).bytes===8413&&U.identity(sources.IO).sha256==="60f00821820a3096ace858b6a13b0e9129edb4a353ab670d68baebab30b2020e"&&G(sources.IO,U)==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6","entire fixed corrected IO");
const code=sources.candidate,a=code.indexOf("async function probeExpected(raw,label){"),b=code.indexOf("\nconst outputBase=",a);
check(a>=0&&b>a,"whole exact real probe function extracted");
const exactProbe=code.slice(a,b);
check(U.identity(exactProbe).bytes===686&&U.identity(exactProbe).sha256==="da0981a9e3ba8986050d19fd2282617a83423c030b8a6e76cd3f1886e2a1277a","complete unmodified probe body");
check(JSON.stringify([...new Set([...code.matchAll(new RegExp("readOnly[.]([A-Za-z_][A-Za-z0-9_]*)[(]", "g"))].map(m=>m[1]))])===JSON.stringify(["capture","read","audit"]),"read-only public capability calls");
return (async()=>{
const createIO=new Function(sources.IO+";return createMain3908CompleteGlobalGithubIO;")();
const raw="SOURCE_ONLY:\u0000£\n",expected={blob_sha:G(raw,U),...U.identity(raw),complete_remote_readback_verified:true};
const out=[],checks=[],diagnostics=[];
const need=(v,s)=>{if(!v)throw Error("W10 independent finite callback: "+s);checks.push(s);};
for(const mode of ["found","explicit404","missing-body","throw-null","throw-undefined","capture-undefined"]){
 const rows=[],state=new Map();let gets=0,creates=0,thrown=false,error,result;
 const fakeTools={
  mcp__codex_apps__github_fetch_blob:async args=>{
   gets++;need(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.blob_sha===expected.blob_sha,mode+" exact immutable expected GET");
   if(mode==="throw-null")throw null;
   if(mode==="throw-undefined")throw undefined;
   if(mode==="explicit404")return{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404},message:"synthetic-only-not-found"}};
   if(mode==="missing-body")return{isError:false,structuredContent:{synthetic:"complete response without body"}};
   return{isError:false,structuredContent:{content:raw}};
  },
  mcp__codex_apps__github_create_blob:async()=>{creates++;throw Error("NO_CREATE_CONTROL");}
 };
 const io=createIO(U,s=>G(s,U),fakeTools,{get:key=>state.get(key),set:(key,value)=>{
  if(mode==="capture-undefined"&&key.endsWith(":capture:before-probe-0"))throw undefined;
  state.set(key,value);
 }},"W10RecoveryPeer:"+mode);
 const fn=new Function("rows","readOnly","U","git","need","return ("+exactProbe+");")(rows,io,U,s=>G(s,U),(v,m)=>{if(!v)throw Error("W10 read-only host recovery: "+m);});
 try{result=await fn(raw,"NON_NATIVE_OBJECT");}catch(e){thrown=true;error=e;}
 const audit=io.audit();
 need(creates===0,mode+" zero create");
 need(rows.length===1&&rows[0].ordinal===0&&JSON.stringify(rows[0].expected_original_object)===JSON.stringify(expected),mode+" exact ordered original pin candidate");
 if(mode==="found"){
  need(!thrown&&JSON.stringify(result)===JSON.stringify(expected),"found returns original exact ordered pin");
  need(rows[0].status==="FOUND_WHOLE_EXISTING_ORIGINAL_OBJECT"&&rows[0].current_readback_verified===true,"found qualified only after complete body");
  need(audit.complete_IO.length===1&&audit.complete_IO[0].status==="WHOLE_VERIFIED","found entire IO verified");
 }else{
  need(thrown&&rows[0].status==="READ_DISPATCHED"&&!Object.hasOwn(rows[0],"current_readback_verified"),mode+" no false found state");
  if(mode==="capture-undefined"){
   need(gets===0&&audit.complete_state_failures.length===1&&audit.complete_state_failures[0].complete_original_exception.complete_thrown_value.type==="undefined","capture failure preserves typed undefined before any GET");
  }else{
   need(gets===1&&audit.complete_IO.length===1,mode+" precisely one GET before stop");
   if(mode==="explicit404")need(audit.complete_IO[0].status==="EXPLICIT404"&&audit.complete_IO[0].complete_tool_response.structuredContent.error_data.status===404,"full explicit404 retained");
   if(mode==="missing-body")need(audit.complete_IO[0].status==="MISSING_COMPLETE_BODY"&&audit.complete_IO[0].complete_tool_response.structuredContent.synthetic==="complete response without body","full unknown response retained");
   if(mode.startsWith("throw-"))need(audit.complete_IO[0].status==="THROWN_READ"&&audit.complete_IO[0].complete_exception.complete_thrown_value.type===mode.slice(6),"typed original tool throw retained");
  }
 }
 out.push({mode,GETs:gets,CREATEs:creates,didThrow:thrown,row_status:rows[0].status,IO_status:audit.complete_IO.map(r=>r.status),state_failures:audit.complete_state_failures.length});
 diagnostics.push({mode,complete_probe_rows:rows,complete_audit:audit,complete_error:thrown?{name:error?.name??null,message:String(error),complete_stack:error?.stack??null,complete_tool_response:error?.complete_tool_response??null,complete_detail:error?.detail??null}:null,complete_state_entries:[...state]});
}
capture({complete_diagnostics:diagnostics});
return {schema:"native.fixed1071.W10.exact-probe-callback-peer.v1",status:"PASS_SOURCE_AND_SIX_NON_NATIVE_EXACT_PROBE_CONTROLS",complete_source_checks:sourceChecks,source_check_count:sourceChecks.length,controls:{status:"PASS_SIX_NON_NATIVE_EXACT_PROBE_CALLBACK_CONTROLS",checks,check_count:checks.length,cases:out,original_receiver_called:false,log_read:false,part_decoded:false,actual_Git_IO:false}};
})();}