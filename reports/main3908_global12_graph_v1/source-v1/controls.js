async function checkGlobalStage12GraphCaller(F){
"use strict";
const instantiate=s=>new Function("return ("+s+");")(),U=new Function(F.identity)(),git=instantiate(F.git),UTF8=instantiate(F.utf8)(),P=instantiate(F.json_types)(U),J=new Function(F.lossless_json)(),C=instantiate(F.capture_codec)(U,J),createCapture=instantiate(F.capture),createGraph0=instantiate(F.graph),createIO=instantiate(F.original_io),createState=instantiate(F.state),caller=instantiate(F.caller),publishRoot=new Function(F.publisher+";return publishRootBounded26;")();
const G={gitBlob:b=>git(b,U)},SP=createState(U,P,UTF8,r=>G.gitBlob(U.utf8(r))),id=r=>({blob_sha:G.gitBlob(U.utf8(r)),...U.identity(r)}),checks=[],cases=[],captures=[];
function yes(v,label,details=null){checks.push({index:checks.length,label,pass:!!v,details});if(!v)throw Error("NON_NATIVE Global12: "+label);}
function eq(a,b){return SP.stringify(a)===SP.stringify(b);}
function response(value){return{isError:false,structuredContent:{content:JSON.stringify(value)}};}
function sourceBinding(scope,options={}){
 const q=JSON.parse(F.profile),cfg={...F.pending,execution_id:"global12-graph-nonnative-"+scope,caller_source_publication:git("EXPLICIT_NON_NATIVE_SOURCE_PUBLICATION",U),execute_actual_saved_original_bytes:true,permit_new_scope_read_of_old_timeout819:true};
 if(options.config)Object.assign(cfg,options.config);
 return{schema:"heptatorch.main3908.global1071.stage12-graph-binding.v1",profile:q,caller_profile_pin:id(F.profile),original_profile_pin:q.complete_original_recovery_profile,complete_stage_plan:JSON.parse(F.stage_plan),stage:JSON.parse(F.stage_plan).complete_stages[12],previous_terminal:P.parse(F.previous_terminal).value,previous_terminal_pin:q.complete_previous_stage11_terminal,configuration:cfg};
}
function backend(options={}){
 const blobs=new Map(),trees=new Map(),flats=new Map(),commits=new Map(),values=new Map(),events=[];
 const counters={fetch:0,create:0,trees:0,commits:0,refs:0,source_reads:0,prepare:0,execute:0,snapshot:0};
 const canonical=v=>JSON.stringify(v),hash=(kind,v)=>git("EXPLICIT_NON_NATIVE_"+kind+"\n"+canonical(v),U);
 function tree(flat){
  const nested={};for(const[path,p]of flat){let n=nested;const parts=path.split("/");for(let i=0;i<parts.length-1;i++)n=n[parts[i]]??=(Object.create(null));n[parts[parts.length-1]]={file:p};}
  function emit(n){const rows=Object.keys(n).sort().map(path=>n[path].file?{path,mode:"100644",type:"blob",sha:n[path].file.blob_sha,size:n[path].file.bytes}:{path,mode:"040000",type:"tree",sha:emit(n[path])});const sha=hash("TREE",rows);trees.set(sha,{sha,truncated:false,tree:rows});return sha;}
  const sha=emit(nested);flats.set(sha,new Map(flat));return sha;
 }
 const empty=tree(new Map()),first=hash("COMMIT",{tree:empty});let head=first;
 commits.set(first,{sha:first,tree:{sha:empty},parents:[],message:"EXPLICIT_NON_NATIVE_INITIAL"});
 const failed={isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};
 async function dispatch(name,args){
  const event={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false,complete_response:undefined,complete_throw:undefined};events.push(event);
  try{
   let out;
   if(name==="mcp__codex_apps__github_fetch_blob"){
    counters.fetch++;if(options.throwRead&&options.throwRead(args)){throw options.throwReadValue;}
    if(options.corruptRead&&options.corruptRead(args))out={isError:false,structuredContent:{content:"WRONG_NON_NATIVE_BYTES"}};
    else out=blobs.has(args.blob_sha)?{isError:false,structuredContent:{content:blobs.get(args.blob_sha)}}:failed;
   }else if(name==="mcp__codex_apps__github_create_blob"){
    counters.create++;if(options.unknownCreate){if(options.unknownCreateStore)blobs.set(id(args.content).blob_sha,args.content);out={isError:true,structuredContent:{error_code:"EXPLICIT_NON_NATIVE_UNKNOWN"}};}
    else {const p=id(args.content);blobs.set(p.blob_sha,args.content);out={isError:false,structuredContent:{sha:p.blob_sha}};}
   }else if(name==="mcp__codex_apps__github_fetch"){
    const m=args.url.match(/\/git\/(trees|commits)\/([0-9a-f]{40})$/);
    if(m){const row=(m[1]==="trees"?trees:commits).get(m[2]);if(!row)throw Error("unknown NON_NATIVE Git node");out=response(row);}
    else {yes(args.url.endsWith("/git/ref/heads/hia/continuation-20261215"),"fake endpoint is exact intended branch");out=response({ref:"refs/heads/hia/continuation-20261215",object:{type:"commit",sha:options.wrongHead?first:head}});}
   }else if(name==="mcp__codex_apps__github_create_tree"){
    counters.trees++;const flat=new Map(flats.get(args.base_tree_sha));for(const r of args.tree_elements){const raw=blobs.get(r.sha);if(typeof raw!=="string")throw Error("NON_NATIVE tree points to uncreated whole blob");flat.set(r.path,{blob_sha:r.sha,...U.identity(raw)});}out={isError:false,structuredContent:{sha:tree(flat)}};
   }else if(name==="mcp__codex_apps__github_create_commit"){
    counters.commits++;const sha=hash("COMMIT",args);commits.set(sha,{sha,tree:{sha:args.tree_sha},parents:[{sha:args.parent_sha}],message:args.message});out={isError:false,structuredContent:{sha}};
   }else{
    counters.refs++;yes(name==="mcp__codex_apps__github_update_ref"&&args.force===false&&args.expected_sha===head,"fake CAS keeps exact expected head and nonforce");
    if(options.unknownRef)out={isError:true,structuredContent:{error_code:"EXPLICIT_NON_NATIVE_UNKNOWN_REF"}};
    else {head=args.sha;out={isError:false,structuredContent:{success:true}};}
   }
   event.return_present=true;event.complete_response=out;return out;
  }catch(e){event.throw_present=true;event.complete_throw=e;throw e;}
 }
 const names=["fetch_blob","create_blob","fetch","create_tree","create_commit","update_ref"],tools=Object.fromEntries(names.map(n=>["mcp__codex_apps__github_"+n,a=>dispatch("mcp__codex_apps__github_"+n,a)]));
 return{blobs,events,counters,tools,state:{get:k=>values.get(k),set(k,v){if(options.throwState&&options.throwState(k,v))throw options.throwStateValue;values.set(k,v);}},values,initial:{parent:first,parent_tree:empty},current:()=>({parent:head,parent_tree:commits.get(head).tree.sha})};
}
async function open(scope,options={}){
 const b=backend(options),binding=sourceBinding(scope,options),returned={present:false,value:undefined},thrown={present:false,value:undefined};
 const mockedSnapshot=options.snapshot??{phase:"DONE",complete_private:{original_rows:[],exact_integer:{exact_integer:"9007199254740993"}},old_root01:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_scopes:"UNKNOWN"};
 const prepareOriginal=async(p,input,read,tools,state)=>{
  b.counters.prepare++;yes(input.stage_index===12&&input.execute_actual_saved_original_bytes===false,"actual original-loader interface enters pending construction only");
  return{SOURCE:{status:"PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY",new_actual_data_reads:0,new_STARTs:0,explicit_NON_NATIVE_mock_original_loader:true},
   expectedGO(v){return{schema:"EXPLICIT_NON_NATIVE_ORIGINAL_GO",complete_input:v,stage_index:12};},
   async execute(input,go){
    b.counters.execute++;if(options.onExecute)await options.onExecute({b,input,go,tools,state});
    if(own(options,"throwValue")){thrown.present=true;thrown.value=options.throwValue;throw options.throwValue;}
    returned.present=true;returned.value=own(options,"returnValue")?options.returnValue:{status:"EXPLICIT_NON_NATIVE_RETURN",data:[-0,NaN,1.25,9007199254740993n,new Uint8Array([0,1,2,255])]};
    return returned.value;
   },
   originalReturned:()=>returned,originalThrown:()=>thrown,
   snapshot(){b.counters.snapshot++;if(own(options,"throwSnapshot"))throw options.throwSnapshot;return mockedSnapshot;}
  };
 };
 let createdGraph;
 const createGraph=()=>{const original=createGraph0(U,UTF8,G,J,C);createdGraph=original;if(!options.failGraph)return original;return Object.freeze({...original,capture(v,label){if(options.failGraph(label))throw new Error("EXPLICIT_NON_NATIVE_RENDERER_FAILURE");return original.capture(v,label);}});};
 const fn=await caller(binding,{U,UTF8,Git:G,P,C,identitySource:F.identity,createCapture,createState,createGraph,createIO,prepareOriginal,publishRoot,readSourceRaw:async()=>{b.counters.source_reads++;throw Error("SOURCE controls must not read originals");},tools:b.tools,state:b.state});
 yes(b.events.length===0&&b.counters.execute===0&&b.values.size===0,"SOURCE constructor never invokes actual tools or writes START");
 return{fn,b,binding,graph:createdGraph};
}
function own(v,k){return Object.prototype.hasOwnProperty.call(v,k);}
async function authorize(env){
 const go=env.fn.expectedGO(),raw=SP.stringify(go),p=id(raw);env.b.blobs.set(p.blob_sha,raw);return p;
}
async function restore(env,root){return (await env.graph.restore(root,async p=>env.graph.localRead(p))).value;}
function recordCase(name,env,result,extra={}){
 const local=env.fn.getLastInvocationCapture();
 cases.push({name,scope:"EXPLICIT_NON_NATIVE",result,complete_counters:{...env.b.counters},primary_return_present:local.complete_original_primary.return_present,primary_throw_present:local.complete_original_primary.throw_present,phase:local.phase,...extra});
 if(local.complete_capture)captures.push({name,complete_root:local.complete_capture.pin,complete_readback_object_count:env.graph.closure(local.complete_capture).length,original_data_read:false});
 return local;
}
const shared={number:1.5};const primary={kind:"EXPLICIT_NON_NATIVE_SHARED",first:shared,second:shared,values:[null,undefined,false,0,-0,NaN,Infinity,-Infinity,9007199254740993n,new Uint8Array([0,1,2,255])]};primary.self=primary;
{
 const env=await open("complete",{returnValue:primary}),go=await authorize(env),out=await env.fn.runStageOnce(go),local=recordCase("all-original-typed-values",env,out);
 yes(out.status==="ORIGINAL_RETURN_COMPLETELY_CAPTURED_PENDING_PUBLICATION"&&local.complete_original_primary.complete_original_return===primary,"same raw return retained before any persistence");
 const restored=await restore(env,local.complete_capture),v=restored.complete_original_primary.complete_original_return;
 yes(v.self===v&&v.first===v.second&&Object.is(v.values[4],-0)&&Number.isNaN(v.values[5])&&v.values[8]===9007199254740993n&&v.values[9][3]===255,"real bounded Graph restores shared/cyclic/float/bigint/binary data");
 yes(env.b.counters.execute===1&&env.b.counters.snapshot===1,"one mock original invocation and one complete snapshot");
 let repeat=false;try{await env.fn.runStageOnce(go);}catch{repeat=true;}yes(repeat&&env.b.counters.execute===1,"same-scope repeat refused before any second invocation");
 const a=await env.fn.publishCaptureOnce({...env.b.current(),message:"EXPLICIT_NON_NATIVE_FIRST_CAPTURE"});
 yes(a.status==="PASS_COMPLETE_STAGE_CAPTURE_COMMITTED_POSTPROOF_PENDING"&&env.b.counters.refs===1,"real bounded publisher made one exact fake CAS");
 yes(env.fn.getLastInvocationCapture().complete_original_primary.complete_original_return===primary,"raw primary retained while postproof uncommitted");
 let early=false;try{env.fn.confirmCommittedCapture();}catch{early=true;}yes(early,"release refused before full postproof publication");
 const z=await env.fn.publishPostProofOnce({...env.b.current(),message:"EXPLICIT_NON_NATIVE_POSTPROOF"});
 yes(z.status==="PASS_STAGE_AND_FIRST_POSTPROOF_COMMITTED"&&env.b.counters.refs===2,"second exact fake CAS joins full postproof closure");
 const released=env.fn.confirmCommittedCapture(),after=env.fn.getLastInvocationCapture();
 yes(after.original_values_released&&after.retained_original_controller===null&&released.external_state_or_original_guards_deleted===false,"release only after both complete readbacks and CAS, guards unchanged");
 yes(z.final_tail_remote_publication_claimed===false&&after.complete_final_capture!==null,"last publisher tail remains explicit and completely recoverable, not falsely committed");
 const last=await restore(env,after.complete_final_capture);
 yes(last.complete_extra.complete_second_publication_commit===env.b.current().parent,"final typed tail carries actual fake second publication identity");
 recordCase("complete-two-publication-path",env,{a,z,released},{final_graph_objects:env.graph.closure(after.complete_final_capture).length});
}
for(const [name,value]of [["null",null],["undefined",undefined],["false",false],["zero",0],["string","EXPLICIT_NON_NATIVE_THROW"]]){
 const env=await open("throw-"+name,{throwValue:value}),go=await authorize(env),out=await env.fn.runStageOnce(go),local=recordCase("primitive-"+name,env,out);
 yes(out.throw_present===true&&local.complete_original_primary.complete_original_throw===value&&local.complete_original_controller_throw.present,"primitive throw presence and exact original value "+name);
 const v=(await restore(env,local.complete_capture)).complete_original_primary;yes(v.throw_present===true&&Object.is(v.complete_original_throw,value),"complete graph restores primitive throw "+name);
}
{
 const cause=new TypeError("EXPLICIT_NON_NATIVE_CAUSE"),e=new Error("EXPLICIT_NON_NATIVE_PRIMARY",{cause});Object.defineProperty(e,"private_field",{value:{owner:7},enumerable:false});
 const env=await open("real-error",{throwValue:e}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("real-Error-TypeError-cause",env,out);
 const v=(await restore(env,local.complete_capture)).complete_original_primary.complete_original_throw;
 yes(v instanceof Error&&v.cause instanceof TypeError&&v.private_field.owner===7&&Object.getOwnPropertyDescriptor(v,"private_field").enumerable===false,"real Error cause and nonenumerable descriptor fully restored");
 yes(typeof v.stack==="string"&&v.stack.includes("EXPLICIT_NON_NATIVE_PRIMARY"),"real stack retained; no fakeError substitution");
 captures.push({name:"real-stack",complete_original_stack:v.stack,complete_cause_stack:v.cause.stack});
}
{
 let gets=0;const e=new Error("EXPLICIT_NON_NATIVE_CUSTOM_STACK");Object.defineProperty(e,"stack",{get(){gets++;return"UNACCEPTABLE";},configurable:true});
 const env=await open("custom-accessor",{throwValue:e}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("custom-accessor-zero-reads",env,out);
 yes(gets===0&&out.status==="HOLD_LOCAL_CAPTURE_FAILURE"&&local.complete_original_primary.complete_original_throw===e,"custom stack getter never read and original Error kept");
 let refused=false;try{await env.fn.publishCaptureOnce({...env.b.current(),message:"must refuse"});}catch{refused=true;}yes(refused&&env.b.counters.refs===0,"partial accessor capture cannot be published as complete");
}
{
 const env=await open("renderer",{returnValue:primary,failGraph:label=>label.includes("stage-return-throw-and-tools")}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("renderer-failure-retains-primary",env,out);
 yes(out.status==="HOLD_LOCAL_CAPTURE_FAILURE"&&local.complete_original_primary.return_present&&local.complete_original_primary.complete_original_return===primary&&local.complete_original_controller_snapshot.return_present,"renderer failure does not overwrite return or complete original snapshot");
}
{
 const env=await open("unknown-create",{unknownCreate:true}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("unknown-create-one-readonly-probe",env,out);
 yes(env.b.counters.create===1&&env.b.counters.execute===0&&out.throw_present,"unknown START create stops before original execute");
 yes(env.b.events.filter(e=>e.tool==="mcp__codex_apps__github_fetch_blob").length===3,"GO read, missing probe and exactly one unknown-create read-only probe");
 yes(local.complete_original_tool_journal.some(r=>r.return_present&&r.complete_original_return?.isError),"full error return retained");
}
{
 const e=new TypeError("EXPLICIT_NON_NATIVE_TOOL_THROW");
 const env=await open("tool-throw",{throwRead:()=>true,throwReadValue:e}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("tool-throw-preserved",env,out);
 yes(env.b.events.length===1&&local.complete_original_tool_journal[0].throw_present&&local.complete_original_tool_journal[0].complete_original_throw===e,"same original SDK throw retained before old IO consumes it");
 yes(env.b.counters.execute===0&&out.throw_present,"failed GO tool prevents original stage");
}
{
 const failure=new Error("EXPLICIT_NON_NATIVE_STATE_THROW");
 const env=await open("state-failure",{throwState:key=>key.includes("complete-primary-before-encoding"),throwStateValue:failure,returnValue:primary}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("state-callback-secondary-failure",env,out);
 yes(local.complete_original_primary.return_present&&local.complete_original_primary.complete_original_return===primary&&local.complete_state_callback_failures.length===1,"state callback failure preserves exact earlier successful primary");
 yes(local.complete_state_callback_failures[0].complete_original_throw===failure,"full actual state exception retained separately");
}
{
 const env=await open("wrong-parent",{returnValue:primary}),out=await env.fn.runStageOnce(await authorize(env));
 let rejected=false;try{await env.fn.publishCaptureOnce({parent:git("WRONG_NON_NATIVE_PARENT",U),parent_tree:env.b.current().parent_tree,message:"wrong"});}catch{rejected=true;}
 const local=recordCase("wrong-root-parent-refused",env,out);
 yes(rejected&&env.b.counters.refs===0&&local.complete_original_primary.complete_original_return===primary,"wrong expected publication parent leaves primary and no CAS");
 let retry=false;try{await env.fn.publishCaptureOnce({...env.b.current(),message:"no retry"});}catch{retry=true;}yes(retry,"failed publication cannot be retried automatically");
}
{
 const env=await open("pending",{config:{execute_actual_saved_original_bytes:false,permit_new_scope_read_of_old_timeout819:false,caller_source_publication:null}});
 let refused=false;try{env.fn.expectedGO();}catch{refused=true;}yes(refused&&env.b.events.length===0,"SOURCE pending cannot form an actual GO");
 const out=await env.fn.runStageOnce({blob_sha:"0".repeat(40),bytes:0,sha256:"0".repeat(64)});recordCase("pending-no-actual",env,out);
 yes(env.b.events.length===0&&env.b.counters.execute===0,"pending actual call refuses before any tool or original reader");
}
{
 const unit="EXPLICIT_NON_NATIVE_LARGE_ASCII_",length=4194304,text=(unit.repeat(Math.ceil(length/unit.length))).slice(0,length),large={complete_private_snapshots:Array(9).fill(text),label:"EXPLICIT_NON_NATIVE_OVER_32M"};
 const env=await open("large-paged",{returnValue:large}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("large-logical-capture-without-whole-Git-hash",env,out);
 const restored=await restore(env,local.complete_capture),value=restored.complete_original_primary.complete_original_return,objects=env.graph.closure(local.complete_capture);
 yes(9*length>33554432&&value.complete_private_snapshots.length===9&&value.complete_private_snapshots.every(x=>x.length===length&&x===text),"complete logical value exceeding old32MiB is restored without one whole capture object");
 yes(objects.every(x=>x.pin.bytes<=675000)&&local.complete_capture.complete_capture_representation.old_whole_identity_generated===false,"every real generated graph object remains675000 and old aggregate identity is absent");
 cases[cases.length-1].explicit_synthetic_generator={unit,length,repetitions:9,logical_payload_characters:9*length,actual_original_bytes:0};cases[cases.length-1].complete_graph_object_identities=objects.map(x=>x.pin);
}
{
 const value=new Date(0),env=await open("date-refusal",{returnValue:value}),out=await env.fn.runStageOnce(await authorize(env)),local=recordCase("nonplain-Date-refused",env,out);
 yes(out.status==="HOLD_LOCAL_CAPTURE_FAILURE"&&local.complete_original_primary.complete_original_return===value,"Date remains an explicit unsupported type with original value retained");
}
return{schema:"heptatorch.main3908.global1071.stage12-graph-NON_NATIVE-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_ONLY",checks:checks.length,complete_checks:checks,cases:cases.length,complete_cases:cases,complete_captures:captures,actual_original_reads:0,original819_GETs:0,original_loader_or_Plan_or_engine_calls:0,actual_Git_tool_calls:0,actual_ref_writes:0,actual_STARTs:0,actual_native_or_Torch_calls:0,old_unknown_scopes_restarted:false,global_qualification:"HOLD"};
}
