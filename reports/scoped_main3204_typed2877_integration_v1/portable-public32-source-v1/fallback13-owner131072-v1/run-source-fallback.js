function runPortablePublic32Fallback(originalDefinitions,currentDefinitions,engineCode,sessionCode,case_,identity,delta,encodeSparse,historicalCase=null,reference=null) {
 const need=(x,m)=>{if(!x)throw Error(case_.name+": "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const fromHex=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16)),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const equalBytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 const VM=eval("("+engineCode+")"),makeSession=eval("("+sessionCode+")");
 const baseVm=VM(originalDefinitions,[]),pool=BigInt(historicalCase?131072:(case_.initial_pool??524288)),initial=new Uint8Array(Number(139264n+baseVm.run("so_state_size",[64n,pool])));
 need(baseVm.run("init_state",[initial,64n,pool])===1n,"complete original initialization");if(historicalCase)need(same(identity(initial),historicalCase.initial),"exact historical original initial bytes identity");
 const tracked=Object.keys(currentDefinitions).filter(n=>n.startsWith("scoped3204_rankn_public_v1_")||n.startsWith("scoped3204_rankn_forward_v1_")||["command_argument","matmul","softmin_protocol_previous_command","ua2019_entry"].includes(n));
 const groups={},sessions={};
 for(const [label,definitions]of [["original",originalDefinitions],["current",currentDefinitions]]){
  const attempts=[];groups[label]=attempts;
  const session=makeSession(definitions,engineCode,initial,identity,tracked.filter(n=>definitions[n])),run=session.vm.run.bind(session.vm);
  session.vm.run=function(name,args,cap){if(name!=="entry")return run(name,args,cap);const before=Uint8Array.from(args[2]),value=run(name,args,cap),steps=session.vm.steps;attempts.push({function:"entry",request:identity(args[0]),request_hex:hex(args[0]),cloned_state:delta(initial,before,identity),actual_trial_state:delta(initial,args[2],identity),returned:String(value),response:identity(args[1].slice(0,Number(value))),response_hex:hex(args[1].slice(0,Number(value))),source_instructions:steps});return value;};
  sessions[label]=session;
 }
 let handles=null;
 for(const label of ["original","current"]){
  const s=sessions[label];let a,b;
  if(historicalCase){
   for(const row of historicalCase.whole_creation_history){const raw=fromHex(row.request_hex),payload=raw.slice(32+64*row.request_words.length);const got=s.batch(row.request_words,payload,case_.name+":"+label+":setup:"+row.label,Number(row.status));need(got.response_hex===row.response_hex&&same(got.after,row.after)&&got.value===row.value,"all actual historical setup bytes/values");}
   need(hex(s.state)===historicalCase.complete_committed_state_hex,"entire historical setup state replayed");
   a=historicalCase.handle;b=historicalCase.setupHandles.seed;
  }else{
   const left=s.create(case_.a,case_.name+":"+label+":left"),right=case_.same_handle?left:s.create(case_.b,case_.name+":"+label+":right");a=left.value;b=right.value;
   if(case_.enable_left_grad)s.enter([202,1,1,a,0,0,0,0],new Uint8Array(0),case_.name+":"+label+":left-grad");
  }
  if(case_.mutate_left==="stale"){s.enter([147,1,5,a,0,0,0,0],new Uint8Array(0),case_.name+":"+label+":retire-left");}
  else if(case_.mutate_left==="wrong-generation")a=String(BigInt(a)+(1n<<32n));
  else if(case_.mutate_left==="wrong-kind"){const node=s.vm.run("rankn_previous_public_node",[s.state,BigInt(a)]),pointer=s.vm.run("dptr",[s.state,node]);a=String(s.vm.run("getw",[s.state,pointer+216n]));}
  else if(case_.mutate_left==="zero")a="0";
  else if(case_.mutate_left==="unknown-alias")a=String((254n<<24n)|1n);
  else if(case_.mutate_left)throw Error("unknown explicit input handle mutation");
  if(case_.swap_handles)[a,b]=[b,a];
  if(handles===null)handles=[a,b];else need(same(handles,[a,b]),"both full setup public handles match");
 }
 const old=sessions.original,now=sessions.current;
 need(equalBytes(old.state,now.state),"whole original/current setup states match");
 const setup=Uint8Array.from(now.state),selectionState=Uint8Array.from(setup),selected=now.vm.run("scoped3204_rankn_public_v1_pair_handles",[selectionState,BigInt(handles[0]),BigInt(handles[1])],1000000000),selectorSteps=now.vm.steps;
 need(selected===0n&&equalBytes(selectionState,setup),"entire selector rejects and leaves every state byte unchanged");
 const oldRow=old.enter([32,...handles,0,0,0,0,0],new Uint8Array(0),case_.name+":original-public32",null),newRow=now.enter([32,...handles,0,0,0,0,0],new Uint8Array(0),case_.name+":current-public32",null);
 need(oldRow.status===newRow.status&&oldRow.value===newRow.value&&oldRow.response_hex===newRow.response_hex,"all original public32 response bytes/status/handle preserved");
 need(equalBytes(old.state,now.state)&&equalBytes(old.last_trial,now.last_trial),"all committed and actual trial bytes preserved");
 const expectedStatusMatches=case_.expected_status===undefined||newRow.status===String(case_.expected_status);
 const computed=Uint8Array.from(now.state),trial=Uint8Array.from(now.last_trial);
 let expected=null;
 if(newRow.status==="0"){
  need(case_.a&&case_.b&&reference,"finite old success independent reference available");expected=reference(case_.a,case_.same_handle?case_.a:case_.b);need(expected.status===0,"independent finite old result shape");
  const reads=[];
  for(const label of ["original","current"]){const s=sessions[label],r=s.enter([147,1,3,newRow.value,0,0,0,0],new Uint8Array(0),case_.name+":"+label+":read-old-result");need(r.response_hex.slice(128)===expected.logical_hex,"every original result physical value byte");reads.push(r.response_hex);}
  need(reads[0]===reads[1]&&equalBytes(old.state,now.state),"entire old-result read and state preserved");
 }
 const result={schema:"heptatorch.scoped-main3204-typed2877.public32-fallback-case.v1",status:expectedStatusMatches?"PASS_WHOLE_ORIGINAL_AND_CURRENT_FINITE_SOURCE_EQUIVALENCE_ONLY":"FAIL_LEGACY_STATUS_EXPECTATION_WITH_RETAINED_WHOLE_EQUIVALENCE",case:case_,expected_status_matches:expectedStatusMatches,complete_initial:encodeSparse(initial,identity),setup_state:delta(initial,setup,identity),handles,selector:{function:"scoped3204_rankn_public_v1_pair_handles",arguments:handles,returned:String(selected),source_instructions:selectorSteps,before:identity(setup),after:identity(selectionState),every_state_byte_unchanged:true},original_public32:oldRow,current_public32:newRow,computed_state:delta(initial,computed,identity),computed_trial:delta(initial,trial,identity),complete_actual_entry_attempts:groups,complete_public_histories:{original:old.history,current:now.history},independent_JS_reference:expected,original_final:identity(old.state),current_final:identity(now.state),complete_final_state:delta(initial,now.state,identity),complete_current_coverage:Object.fromEntries(Object.entries(now.vm.coverage).map(([k,v])=>[k,[...v].sort()])),whole_committed_trial_response_bytes_equal:true,qualification:{source_model:true,native:false,current3204:false,Torch:false,production:"HOLD"}};
 if(historicalCase)result.historical_input={schema:historicalCase.schema,status:historicalCase.status,recipe:historicalCase.recipe,requires_grad:historicalCase.requires_grad,derived:historicalCase.derived,setupHandles:historicalCase.setupHandles,node:historicalCase.node,handle:historicalCase.handle,initial:historicalCase.initial,complete_committed_state:historicalCase.complete_committed_state,all_six_original_setup_frames_actually_replayed_in_both_definitions:true};
 return result;
}