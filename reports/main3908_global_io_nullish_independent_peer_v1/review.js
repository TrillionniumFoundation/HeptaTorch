async function reviewCompleteGlobalNullishFixIndependent(input,U,G){
 "use strict";
 const checks=[],cases=[];
 function check(value,label){checks.push({ordinal:checks.length,label,pass:!!value});if(!value)throw Error("global nullish independent peer: "+label);}
 const wanted=["ready","source","derivation","checker","result","prior-native-ready","prior-native-input","prior-native-result","prior-source","prior-author-result","component-ready","prior-author-checker","prior-native-checker"];
 check(input.complete_sources.map(r=>r.role).join("|")===wanted.join("|"),"exact thirteen complete immutable inputs");
 const sources={};
 for(const row of input.complete_sources){const id=U.identity(row.raw);check(id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&G(row.raw,U)===row.pin.blob_sha,"whole immutable "+row.role);sources[row.role]=row;}
 const text=role=>sources[role].raw,object=role=>JSON.parse(text(role)),pin=role=>sources[role].pin;
 const ready=object("ready"),d=object("derivation"),current=text("source"),prior=text("prior-source");
 function sameIdentity(p,raw){const id=U.identity(raw);return p.bytes===id.bytes&&p.sha256===id.sha256&&(p.blob_sha===undefined||p.blob_sha===G(raw,U));}
 function fullDerivation(before,after,edits,count,label){
  check(edits.length===count,label+" exact edit population");let raw=before;const rows=[];
  for(let i=0;i<edits.length;i++){const e=edits[i];
   check(e.ordinal===i&&Number.isSafeInteger(e.character_offset),label+" exact ordinal and coordinate "+i);
   check(sameIdentity(e.before_whole,raw),label+" entire intermediate before "+i);
   check(raw.slice(e.character_offset,e.character_offset+e.complete_before.length)===e.complete_before,label+" complete before text "+i);
   raw=raw.slice(0,e.character_offset)+e.complete_after+raw.slice(e.character_offset+e.complete_before.length);
   check(sameIdentity(e.after_whole,raw),label+" entire intermediate after "+i);
   rows.push({ordinal:i,complete_edit:e,complete_after_identity:U.identity(raw)});
  }
  check(raw===after,label+" complete forward equality");
  for(let i=edits.length-1;i>=0;i--){const e=edits[i];
   check(raw.slice(e.character_offset,e.character_offset+e.complete_after.length)===e.complete_after,label+" complete inverse text "+i);
   raw=raw.slice(0,e.character_offset)+e.complete_before+raw.slice(e.character_offset+e.complete_after.length);
   check(sameIdentity(e.before_whole,raw),label+" entire inverse before "+i);
  }
  check(raw===before,label+" entire original restored");return rows;
 }
 check(sameIdentity(d.source_before,prior)&&sameIdentity(d.source_after,current),"complete source endpoints match actual two blobs");
 check(sameIdentity(d.reviewer_before,text("prior-author-checker"))&&sameIdentity(d.reviewer_after,text("checker")),"complete author reviewer endpoints");
 const sourceProof=fullDerivation(prior,current,d.source_edits,5,"five production edits");
 const reviewerProof=fullDerivation(text("prior-author-checker"),text("checker"),d.reviewer_edits,6,"six author reviewer edits");
 check(current.includes('if(e===null||e===undefined)return{name:"NonErrorThrow"'),"typed nullish guard precedes Error property access");
 check(current.includes('complete_thrown_value:e===null?{type:"null",value:null}:{type:"undefined"}'),"null and undefined have distinct JSON-safe descriptors");
 check(current.includes('let response,thrown,didThrow=false;')&&current.includes('catch(e){didThrow=true;thrown=e;response=null;}'),"create catch records explicit didThrow independently of primitive truthiness");
 check(current.includes('const known=!didThrow&&!response?.isError&&response?.structuredContent?.sha===expected.blob_sha;'),"known create cannot accept a thrown primitive");
 check(current.includes('complete_original_exception:originalException')&&!current.includes('thrown?fullError(thrown):null'),"normalized original exception passed without falsey-value filtering");
 check(current.includes('row.complete_exception=fullError(e);put(namespace+":IO",records);fail("complete read threw",null,row,row.complete_exception);'),"read original descriptor enters local IO before state write and failure capture");
 check((current.match(/state\.set\(/g)||[]).length===1,"only complete-state wrapper writes external state directly");
 check((current.match(/\bput\(/g)||[]).length===16,"all fifteen original state writes remain wrapped");
 check(current.includes('const record={ordinal:stateFailures.length,key,complete_value:value,complete_original_exception:fullError(original)};stateFailures.push(record);'),"failed state complete value and typed original exception retained locally");
 check(current.includes('bytes<=16777216')&&current.includes('U.identity(raw).bytes<=16777216'),"original full immutable read and publication bounds retained");
 check(current.includes('global_guard_is_runtime_local:true')&&current.includes('preexisting_START_is_rejected_by_executor:true'),"guard and separate executor START boundary remain explicit");
 const old=object("prior-author-result"),now=object("result");
 check(old.complete_cases.length===8&&now.complete_cases.length===14,"complete old eight and new fourteen populations");
 check(old.checks===34&&now.checks===62&&now.complete_checks.length===62,"original thirty-four and current sixty-two checks");
 check(JSON.stringify(now.complete_cases.slice(0,8))===JSON.stringify(old.complete_cases),"every field of all original eight complete cases byte-equal");
 check(JSON.stringify(now.complete_checks.slice(0,old.complete_checks.length-1))===JSON.stringify(old.complete_checks.slice(0,-1)),"all original nonterminal check rows byte-equal");
 check(now.complete_checks.every((r,i)=>r.ordinal===i&&r.pass===true),"all current check records exact ordinal and PASS");
 const expectedLabels=["read-throws-null","create-throws-null","state-throws-null","read-throws-undefined","create-throws-undefined","state-throws-undefined"];
 check(now.complete_cases.slice(8).map(r=>r.label).join("|")===expectedLabels.join("|"),"six new exact read/create/state typed scenarios");
 for(const c of now.complete_cases.slice(8)){
  const kind=c.label.endsWith("-null")?"null":"undefined",expected={name:"NonErrorThrow",message:kind,complete_stack:null,complete_thrown_value:kind==="null"?{type:"null",value:null}:{type:"undefined"}};
  check(JSON.stringify(c.complete_expected_original_exception)===JSON.stringify(expected),"complete author descriptor "+c.label);
  check(c.complete_refusal!==null&&typeof c.complete_refusal.message==="string","author preserved failure "+c.label);
 }
 const historical=object("prior-native-result"),historicalInput=object("prior-native-input");
 check(historical.check_count===77&&historical.case_count===6,"all original independent seventy-seven checks and six cases retained");
 check(historical.status==="SOURCE_REVIEW_CONFIRMS_NULLISH_STATE_THROW_RETENTION_DEFECT","original independent failure remains failure");
 check(historical.confirmed_defect.production_blob===pin("prior-source").blob_sha,"old defect remains bound only to old production");
 check(historicalInput.complete_sources.current.raw===prior&&historicalInput.complete_sources.current.pin.blob_sha===pin("prior-source").blob_sha,"whole old independent source input matches original beforeimage");
 check(ready.source.blob_sha===pin("source").blob_sha&&ready.complete_result.blob_sha===pin("result").blob_sha&&ready.complete_forward_inverse.blob_sha===pin("derivation").blob_sha,"published Ready joins complete corrected source, result and inverse");
 check(ready.original_defect_peer.blob_sha===pin("prior-native-ready").blob_sha&&ready.prior_eight_result.blob_sha===pin("prior-author-result").blob_sha,"Ready preserves original complete failure and eight-case result");
 check(ready.scope.actual_global_execution===false&&ready.scope.actual_STARTs===0&&ready.scope.actual_original_payload_reads===0&&ready.scope.original1071_qualification==="HOLD","source Ready grants no actual or full qualification");
 function ControlError(message){const e=new Error(message);e.stack="INDEPENDENT_NON_NATIVE_GLOBAL_NULLISH: "+String(message);return e;}
 const make=new Function("Error",current+";return createMain3908CompleteGlobalGithubIO;")(ControlError);
 const raw="INDEPENDENT_NON_NATIVE_COMPLETE_VALUE\n\u03b2\n",p={blob_sha:G(raw,U),...U.identity(raw)};
 const clone=v=>JSON.parse(JSON.stringify(v)),desc=k=>({name:"NonErrorThrow",message:k,complete_stack:null,complete_thrown_value:k==="null"?{type:"null",value:null}:{type:"undefined"}});
 const specs=[
  {label:"state-null",operation:"state",kind:"null"},
  {label:"state-undefined",operation:"state",kind:"undefined"},
  {label:"read-null",operation:"read",kind:"null"},
  {label:"read-undefined",operation:"read",kind:"undefined"},
  {label:"create-null-absent",operation:"create",kind:"null",created:false},
  {label:"create-undefined-found",operation:"create",kind:"undefined",created:true},
  {label:"read-null-secondary-state-undefined",operation:"read",kind:"null",secondary:"undefined"},
  {label:"create-undefined-secondary-state-null",operation:"create",kind:"undefined",secondary:"null"}
 ];
 for(const spec of specs){
  const calls=[],writes=[],state=new Map();let exists=false,secondaryUsed=false,returned=false,caught;
  const kindValue=k=>k==="null"?null:undefined,original=kindValue(spec.kind);
  const tools={
   mcp__codex_apps__github_fetch_blob:async args=>{
    calls.push({ordinal:calls.length,operation:"GET",complete_arguments:clone(args)});
    if(spec.operation==="read"){calls[calls.length-1].complete_thrown_value=desc(spec.kind);throw original;}
    const response=exists?{isError:false,structuredContent:{content:raw}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};
    calls[calls.length-1].complete_response=clone(response);return response;
   },
   mcp__codex_apps__github_create_blob:async args=>{
    calls.push({ordinal:calls.length,operation:"CREATE",complete_arguments:clone(args),complete_thrown_value:desc(spec.kind)});
    if(spec.created)exists=true;throw original;
   }
  };
  const storage={get:k=>state.get(k),set:(key,value)=>{
   const originalState=spec.operation==="state";
   const secondaryState=!secondaryUsed&&spec.secondary!==undefined&&
    (spec.operation==="read"&&key.endsWith(":IO")&&Array.isArray(value)&&value.some(r=>r.status==="THROWN_READ")||
     spec.operation==="create"&&key.includes(":publication:")&&value.phase==="UNKNOWN_CREATE_OUTCOME");
   if(originalState||secondaryState){secondaryUsed=secondaryState;throw kindValue(originalState?spec.kind:spec.secondary);}
   const complete=clone(value);state.set(key,complete);writes.push({key,complete_value:complete});
  }};
  const io=make(U,raw=>G(raw,U),tools,storage,"NON_NATIVE_GLOBAL_NULLISH/"+spec.label);
  const pending={complete_raw:raw,expected:p,all_fields:[null,false,0,"1797685553986579978",{original:"pending"}]};
  try{if(spec.operation==="state")io.capture("whole",pending);else if(spec.operation==="read")await io.read(p,"whole");else await io.publish("whole",raw,p);returned=true;}catch(e){caught=e;}
  const audit=io.audit();
  check(returned===false&&caught instanceof Error,spec.label+" remains explicit failure");
  const caughtView={name:caught.name,message:caught.message,complete_stack:caught.stack,
   complete_tool_response:caught.complete_tool_response===undefined?null:caught.complete_tool_response,
   complete_detail:caught.detail===undefined?null:caught.detail,
   complete_state_failure:caught.complete_state_failure===undefined?null:caught.complete_state_failure};
  if(spec.operation==="state"){
   check(calls.length===0&&writes.length===0,spec.label+" zero tool calls and false durable writes");
   check(audit.complete_state_failures.length===1&&JSON.stringify(audit.complete_state_failures[0].complete_value)===JSON.stringify(pending),spec.label+" complete pending value locally retained");
   check(JSON.stringify(audit.complete_state_failures[0].complete_original_exception)===JSON.stringify(desc(spec.kind)),spec.label+" exact typed original state exception");
  }else{
   const row=audit.complete_IO.find(r=>r.operation===(spec.operation==="read"?"GET_GIT_BLOB":"CREATE_GIT_BLOB"));
   check(row&&JSON.stringify(row.complete_exception)===JSON.stringify(desc(spec.kind)),spec.label+" original typed tool throw retained in IO");
   if(spec.secondary===undefined){
    check(JSON.stringify(caught.detail.complete_original_exception)===JSON.stringify(desc(spec.kind)),spec.label+" thrown detail preserves exact original");
    if(spec.operation==="read")check(calls.map(r=>r.operation).join(",")==="GET",spec.label+" one GET and no mutation");
    else{
     check(calls.map(r=>r.operation).join(",")==="GET,CREATE,GET",spec.label+" one readonly recovery and no create retry");
     check(audit.quarantined&&audit.unknown_creates.length===1&&row.readonly_recovery.whole_found===!!spec.created,spec.label+" unknown remains stopped for found or absent");
    }
   }else{
    check(secondaryUsed&&audit.complete_state_failures.length===1,spec.label+" one explicit secondary state failure");
    check(JSON.stringify(audit.complete_state_failures[0].complete_original_exception)===JSON.stringify(desc(spec.secondary)),spec.label+" secondary typed exception distinct from original");
    check(calls.map(r=>r.operation).join(",")===(spec.operation==="read"?"GET":"GET,CREATE"),spec.label+" secondary persistence refusal stops before additional IO");
    if(spec.operation==="create")check(audit.quarantined&&JSON.stringify(audit.unknown_creates[0].complete_exception)===JSON.stringify(desc(spec.kind)),spec.label+" complete original also retained in quarantine");
   }
  }
  cases.push({spec,complete_pending_value:pending,complete_caught_exception:caughtView,complete_IO_audit:audit,complete_tool_calls:calls,complete_state_writes:writes,complete_final_state:Array.from(state,([key,value])=>({key,value})),all_tools_explicit_NON_NATIVE:true});
 }
 return {schema:"heptatorch.main3908.global-nullish-independent-fix-peer.v1",status:"PASS_FINITE_SOURCE_AND_EIGHT_NON_NATIVE_CORRECTION_SCENARIOS_ONLY",
  complete_source_roster:input.complete_sources.map(r=>r.pin),complete_checks:checks,check_count:checks.length,
  complete_source_inverse:sourceProof,complete_author_reviewer_inverse:reviewerProof,
  original_eight_cases_unchanged:true,original_seventy_seven_failure_history_preserved:true,
  complete_independent_cases:cases,independent_case_count:cases.length,
  original_author_fourteen_controls_reexecuted:false,
  boundary:"Two explicit secondary state failures stop before any optional recovery probe; they preserve original tool exception and secondary state exception as separate complete records. No claim of completed one-probe handling in those two scenarios.",
  unsupported_accessor_cyclic_or_nonserializable_throw_objects_qualified:false,
  full_global_wrapper_reviewed:false,guard_is_runtime_local:true,full_original243_receipts_read:false,
  actual_STARTs:0,actual_original_reads:0,actual_GitHub_tools_invoked_by_controls:0,actual_codec_calls:0,
  native_Python_Torch_execution:false,production_mutations:0,refs_changed:false,global_qualification:"HOLD"};
}
