async function reviewGlobalDurableIONativePeer(input,U,G) {
 "use strict";
 const checks=[],check=(ok,label)=>{if(!ok)throw Error("global IO independent peer: "+label);checks.push(label);};
 const sources=input.complete_sources;
 for(const [role,row]of Object.entries(sources)){const id=U.identity(row.raw);check(id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&G(row.raw,U)===row.pin.blob_sha,"whole source "+role);}
 function derive(before,edits,expected,label){
  let text=before;const steps=[];
  for(const [i,e]of edits.entries()){
   check(text.slice(e.offset,e.offset+e.before.length)===e.before,label+" exact before "+i);
   const old=U.identity(text);text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);
   steps.push({ordinal:i,edit:e,complete_before_identity:old,complete_after_identity:U.identity(text)});
  }
  check(text===expected,label+" complete forward equality");
  for(let i=edits.length-1;i>=0;i--){const e=edits[i];check(text.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact inverse "+i);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
  check(text===before,label+" complete inverse equality");return steps;
 }
 const renames=JSON.parse(sources.rename_ledger.raw),states=JSON.parse(sources.state_ledger.raw);
 const renameProof=derive(sources.base.raw,renames.exact_edits,sources.renamed.raw,"four renames");
 const stateProof=derive(sources.renamed.raw,states.complete_edits,sources.current.raw,"state preservation");
 check(renames.exact_edits.length===4&&states.complete_edits.length===18,"exact four and eighteen edits");
 check(states.complete_edits.filter(e=>e.before==="state.set("&&e.after==="put(").length===15,"all fifteen original state writes routed");
 check((sources.current.raw.match(/state\.set\(/g)||[]).length===1,"only wrapper retains direct state.set");
 const factory=new Function(sources.current.raw+";return createMain3908CompleteGlobalGithubIO;")();
 const git=raw=>G(raw,U),engineStacks=[],cases=[];
 const caughtError=e=>({name:String(e?.name||"Error"),message:String(e?.message??e),complete_state_failure:e?.complete_state_failure??null});
 for(const label of ["Error","string","null","undefined"]){
  const thrown=label==="Error"?Object.assign(Error("NON_NATIVE_STATE_FAILURE"),{stack:"NON_NATIVE_STATE_FAILURE_FIXED_STACK"}):label==="string"?"NON_NATIVE_STATE_FAILURE":label==="null"?null:undefined;
  const operations=[],tools={mcp__codex_apps__github_fetch_blob:async()=>{operations.push("GET");throw Error("forbidden fake IO");},mcp__codex_apps__github_create_blob:async()=>{operations.push("CREATE");throw Error("forbidden fake IO");}};
  const value={full_text:"NON_NATIVE_COMPLETE_PENDING_VALUE",zero:0,flag:false,nested:[null,"all fields",{raw_integer:"1797685553986579978"}]};
  const io=factory(U,git,tools,{get:()=>undefined,set:()=>{throw thrown;}},"NON_NATIVE_GLOBAL_CAPTURE_"+label);
  let caught=null;try{io.capture("whole",value);}catch(e){caught=e;}
  const audit=io.audit(),normal=label==="Error"||label==="string";
  check(caught!==null,"capture "+label+" rejects");
  check(operations.length===0,"capture "+label+" zero fake Git operations");
  check(audit.complete_state_failures.length===(normal?1:0),"capture "+label+" exact observed failure retention");
  if(normal)check(JSON.stringify(audit.complete_state_failures[0].complete_value)===JSON.stringify(value),"capture "+label+" retains complete pending value");
  else check(caught.name==="TypeError"&&/null|undefined/.test(caught.message),"capture "+label+" confirmed secondary TypeError");
  engineStacks.push({scenario:label,complete_caught_engine_stack:typeof caught?.stack==="string"?caught.stack:null});
  cases.push({scenario:label,thrown_kind:label,complete_original_pending_value:value,complete_caught_error:caughtError(caught),complete_audit:audit,operations,observed_complete_value_retained:normal});
 }
 for(const mode of ["preexisting","unknown-create-found"]){
  const body="NON_NATIVE_COMPLETE_IMMUTABLE_START\n",expected={blob_sha:git(body),...U.identity(body)},ops=[],mem=new Map();let stored=mode==="preexisting";
  const tools={
   mcp__codex_apps__github_fetch_blob:async a=>{ops.push({operation:"GET",sha:a.blob_sha});return stored?{isError:false,structuredContent:{content:body}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};},
   mcp__codex_apps__github_create_blob:async a=>{ops.push({operation:"CREATE",sha:git(a.content)});stored=true;return {isError:true,structuredContent:{error_code:"NON_NATIVE_UNKNOWN",error_data:{status:502,complete_nested:{original:[false,0,null,"retained"]}}},content:[{type:"text",text:"entire ambiguous fake response"}]};}
  };
  const io=factory(U,git,tools,{get:k=>mem.get(k),set:(k,v)=>mem.set(k,v)},"NON_NATIVE_GLOBAL_PUBLICATION_"+mode);
  let result=null,error=null;try{result=await io.publish("START",body,expected);}catch(e){error=e;}
  if(mode==="preexisting"){
   check(result?.existed_before===true&&result.creation_status==="PREEXISTING_VERIFIED","existing START truthfully labeled preexisting");
   check(ops.length===1&&ops[0].operation==="GET","existing START no CREATE");
  }else{
   check(error!==null&&result===null&&io.audit().quarantined,"unknown create remains failure even found");
   check(ops.map(x=>x.operation).join(",")==="GET,CREATE,GET","unknown create only one read-only probe");
   check(io.audit().unknown_creates[0].complete_tool_response.structuredContent.error_data.complete_nested.original[3]==="retained","unknown create entire original response retained");
  }
  engineStacks.push({scenario:mode,complete_caught_engine_stack:typeof error?.stack==="string"?error.stack:null});
  cases.push({scenario:mode,result,error:error?caughtError(error):null,complete_audit:io.audit(),complete_operations:ops,complete_state:Array.from(mem,([key,value])=>({key,value}))});
 }
 const complete={stable_result:{schema:"heptatorch.main3908.global-io-independent-peer.v1",
  status:"SOURCE_REVIEW_CONFIRMS_NULLISH_STATE_THROW_RETENTION_DEFECT",
  source_identities:Object.fromEntries(Object.entries(sources).map(([k,v])=>[k,v.pin])),
  complete_checks:checks,check_count:checks.length,complete_rename_steps:renameProof,complete_state_steps:stateProof,
  complete_non_native_cases:cases,case_count:cases.length,
  confirmed_defect:{production_blob:sources.current.pin.blob_sha,operation:"state.set throws null or undefined",cause:"fullError directly dereferences e.name before stateFailures.push",observed_result:"secondary TypeError replaces thrown primitive and complete pending value is absent from audit",scope:"SOURCE and explicit non-native state fixture only; no actual IO failure observed",production_changed:false},
  original_eight_author_controls_not_reexecuted:true,real_tool_calls:0,actual_STARTs:0,actual_original_payload_reads:0,decoder_calls:0,native_or_Torch_execution:false,refs_changed:false},
  complete_engine_stacks:engineStacks};
 const stackFields=[];
 function split(v,path){
  if(Array.isArray(v))return v.map((x,i)=>split(x,path.concat(i)));
  if(v&&typeof v==="object"){const out={};for(const [key,value]of Object.entries(v)){
   if(key==="complete_stack"&&typeof value==="string"){const index=stackFields.length;stackFields.push({index,path:path.concat(key),complete_original_stack:value});out[key]={complete_engine_stack_index:index};}
   else out[key]=split(value,path.concat(key));
  }return out;}return v;
 }
 return {stable_result:split(complete.stable_result,[]),complete_engine_stacks:complete.complete_engine_stacks,complete_nested_stack_fields:stackFields,all_original_stack_values_preserved:true};
}