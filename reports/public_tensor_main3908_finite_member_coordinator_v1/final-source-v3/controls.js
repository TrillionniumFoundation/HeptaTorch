async function controlTensor188FiniteCoordinator(sources,selection,onCase){
"use strict";
const requiredCases=["PASS","THROW_NULL","THROW_FALSE","UNKNOWN_DURING_CAPTURE","MISSING_DURABLE_ACK","MISSING_POST_REF","WRONG_CONFIRMATION","MISSING_SNAPSHOT","EMPTY_LIST","DUPLICATE_LIST","GAP_LIST","REORDERED_LIST","OLD_SINGLE_AUTH","EXPANDED_GO","WRONG_START","WRONG_PARENT_ORDINAL","PARENT_NOT_PUBLISHED","BELOW_REMAINING_START","PENDING","WRITER_POSITIVE","WRITER_UNKNOWN_CREATE","WRITER_GETTER_REFUSAL"];
if(!selection||selection.scope!=="EXPLICIT_NON_NATIVE_FINITE_V3_NEW_CONTROL_INVOCATION"||!Array.isArray(selection.cases)||selection.cases.length<1||new Set(selection.cases).size!==selection.cases.length||selection.cases.some(x=>!requiredCases.includes(x)))throw Error("explicit exact selected NEW NON_NATIVE scope");
const selected=new Set(selection.cases);
const U=new Function(sources.identity)(),UTF8=new Function(sources.utf8+";return createStrictUtf8();")(),Git=new Function(sources.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(sources.lossless_json)(),C=new Function(sources.capture_codec+";return createDptrMetadataCaptureCodec;")()(U,J);
const S=new Function(sources.storage+";return createTensor3908IndependentMemberStorage;")()(U,UTF8,raw=>Git.gitBlob(UTF8.encode(raw)),J,C),Capture=new Function(sources.Root_capture+";return createFixed1071RootErrorAwareCapture;")(),Extractor=new Function(sources.extractor+";return createTensor188DriverDataExtractor;")(),Protocol=new Function(sources.protocol+";return createTensor188FiniteProtocol;")(),Coordinator=new Function(sources.coordinator+";return createTensor188FiniteCoordinator;")(),Writer=new Function(sources.completion_writer+";return createTensor188FiniteCompletionWriter;")(),IO=new Function(sources.durable_io+";return createMain3908CompleteGlobalGithubIO;")(),Publisher=new Function(sources.publisher+";return publishRootBounded26;")(),Boundary=new Function(sources.boundary+";return createTensor188SingleMemberBoundary;")();
const id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)}),render=v=>JSON.stringify(v)+"\n",checks=[],results=[];
function need(v,m){checks.push({ordinal:checks.length,condition:m,pass:!!v});if(!v)throw Error("NON_NATIVE finite coordinator control: "+m);}
const sha=label=>id("NON_NATIVE "+label).blob_sha;
const deps={U,UTF8,Git,J,C,S,Capture,Extractor,Protocol,Writer,IO,Publisher,Boundary,identityRaw:sources.identity};
function emptySnapshot(){return{complete_driver_local:{NON_NATIVE:true},complete_boundary_local:{complete_tool_events:[],complete_state_events:[],complete_state_values:[],complete_operation_locals:[],complete_capture_attempts:[]},retained_original_member:{NON_NATIVE_interface(){throw Error("must not call");}},complete_IO:{complete_IO:[],unknown_creates:[]}};}
async function save(name,value,projection){
 const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
 const e=cap.record("NON_NATIVE.finite.control",value);const portable=cap.snapshot();need(e.capture_failed!==true,name+" complete explicit synthetic capture");
 const raw=C.render(C.pack(portable));const row={name,complete_capture:id(raw),deterministic:projection};results.push(row);if(onCase)await onCase(name,raw,row);return row;
}
function fixture(fault){
 const events=[],bodies=new Map(),stateMap=new Map(),issued=[],writerInstances=[],driverInstances=[],initialRef={head:sha("head"),tree:sha("tree")},manifest=id("NON_NATIVE finite manifest");
 const profile={single_member_manifest:id("NON_NATIVE single manifest"),original_wrapper_profile:{scope_id:"NON_NATIVE scope",root_GO:id("NON_NATIVE original GO"),complete_original_plan:id("NON_NATIVE plan")}},plan={NON_NATIVE:true};
 const parentSpec=n=>({checkpoint:id(render({NON_NATIVE:true,cumulative_members:n,member_ordinal:n-1})),checkpoint_path:"NON_NATIVE parent "+n,publication:sha("cp pub "+n),tree:sha("cp tree "+n),member_index:id("NON_NATIVE index "+n),member_index_path:"NON_NATIVE index "+n,post_ref_proof:id("NON_NATIVE post "+n),proof_publication:sha("post pub "+n)});
 const parentRaw=n=>({checkpoint:render({NON_NATIVE:true,cumulative_members:n,member_ordinal:n-1}),member_index:"NON_NATIVE index "+n,post_ref_proof:"NON_NATIVE post "+n});
 const Bindings=()=>({bindParent:(n,p,r)=>{
  need(/^[0-9a-f]{40}$/.test(p.publication)&&/^[0-9a-f]{40}$/.test(p.proof_publication),"explicit synthetic committed parent and post-ref publication");
  need(p.checkpoint.blob_sha===id(r.checkpoint).blob_sha&&p.member_index.blob_sha===id(r.member_index).blob_sha&&p.post_ref_proof.blob_sha===id(r.post_ref_proof).blob_sha,"explicit synthetic complete parent identities");
  const cp=JSON.parse(r.checkpoint);return{complete_parent:cp,complete_parent_spec:p};
 }});
 const WriterFake=(d,env,ctx)=>{
  let ref=null;const local={context:ctx,started:false,finished:false};writerInstances.push(local);
  return{
   begin:async(r,previous)=>{need(!local.started,"synthetic writer single begin");local.started=true;ref={...r};events.push({stage:previous?"prior-frontier-durable":"writer-begin",n:ctx.member_ordinal});if(previous){need(previous.member_ordinal===ctx.member_ordinal-1&&id(previous.raw).blob_sha===previous.pin.blob_sha,"previous full control frontier before next driver");ref={head:sha("frontier "+ctx.member_ordinal),tree:sha("frontier tree "+ctx.member_ordinal)};}return ref;},
   read:async p=>{events.push({stage:"whole-new-GO-or-START",n:ctx.member_ordinal});need(bodies.has(p.blob_sha),"only explicit synthetic GO/START body");return bodies.get(p.blob_sha);},
   parentRaws:async p=>{const n=JSON.parse(bodies.get(p.checkpoint.blob_sha)||parentRaw(ctx.member_ordinal).checkpoint).cumulative_members;events.push({stage:"parent-whole-read",n:ctx.member_ordinal,parent:n});return parentRaw(n);},
   state:{get:k=>stateMap.get(k),set:(k,v)=>{stateMap.set(k,v);events.push({stage:"claim",n:ctx.member_ordinal});}},
   getHead:()=>ref,
   finish:async(primary,snapshot,result,joined,source)=>{
    local.primary=primary;local.snapshot=snapshot;events.push({stage:"complete-original-driver-captured",n:ctx.member_ordinal});
    need(primary.complete_original_return===result&&snapshot!==null,"original return and same snapshot reach storage together");
    need(source.remote_source_reads===0&&joined.next_member===ctx.member_ordinal+1,"cached source label and next complete parent");
    if(fault==="UNKNOWN_DURING_CAPTURE"&&ctx.member_ordinal===3)throw undefined;
    if(fault==="MISSING_DURABLE_ACK"&&ctx.member_ordinal===3)return{status:"PENDING"};
    events.push({stage:"driver-capture-commit",n:ctx.member_ordinal});local.finished=true;
    const raw=render({NON_NATIVE:true,member_ordinal:ctx.member_ordinal,complete_frontier:"all simulated returned tools"});
    return{status:"PASS_COMPLETE_MEMBER_AND_DRIVER_CAPTURE_COMMITTED",member_ordinal:ctx.member_ordinal,final_branch_head:sha("finished "+ctx.member_ordinal),final_branch_tree:sha("finished tree "+ctx.member_ordinal),complete_next_parent:result.complete_next_parent,completion:id("NON_NATIVE receipt "+ctx.member_ordinal),completion_publication:sha("completion pub "+ctx.member_ordinal),complete_saved_driver_data:{whole:id("NON_NATIVE full return "+ctx.member_ordinal)},complete_frontier:{member_ordinal:ctx.member_ordinal,raw,pin:id(raw)}};
   },
   snapshot:()=>({NON_NATIVE:true,local}),
   captureControl:()=>{const raw=render({NON_NATIVE:true,events});return{raw,pin:id(raw)};}
  };
 };
 const newSingle=async publication=>({fixed_cache_only:true,remote_reads:0,complete_cached_source_reads:[{NON_NATIVE:true,source:"VERIFIED_FIXED_SOURCE_CACHE",remote_read:false}],prepared:{source:{driver_publication:publication,actual_tools:0,actual_member_decodes:0,complete_source_manifest:profile.single_member_manifest},open:(input,raws,go,env,auth)=>{
  const n=input.member_ordinal,instance={n,calls:0};driverInstances.push(instance);
  need(auth.authorization==="ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_DRIVER_V1","unchanged inner driver authorization after explicit finite GO");
  return{run:async ref=>{
   need(instance.calls++===0,"one call to each distinct inner driver");issued.push(n);events.push({stage:"A-and-B-once",n,parent:input.complete_parent.checkpoint});
   if(fault==="THROW_NULL"&&n===3)throw null;
   if(fault==="THROW_FALSE"&&n===3)throw false;
   const p=parentSpec(n+1),pr=parentRaw(n+1);for(const key of ["checkpoint","member_index","post_ref_proof"])bodies.set(p[key].blob_sha,pr[key]);
   const raw=render({NON_NATIVE:true,member:n,tail:"complete synthetic driver tail"});
   const result={schema:"heptatorch.public.tensor3908.single-member-driver-result.v1",status:"PASS_ONE_MANUALLY_SELECTED_MEMBER_CHECKPOINT_AND_PROOF_COMMITTED",member_ordinal:n,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_member_loop:false,next_member_started:false,public_tensor_qualified:false,confirmation:{status:"PASS_THIS_MEMBER_CHECKPOINT_COMMITTED",member_ordinal:n,complete_checkpoint:p.checkpoint,publication:p.publication,next_member:n<187?n+1:null},release:{status:"RELEASED_LOCAL_MEMBER_AFTER_COMMITTED_CHECKPOINT",member_ordinal:n},final_branch_head:sha("driver "+n),final_branch_tree:sha("driver tree "+n),complete_next_parent:p,Root_must_preserve_returned_final_capture:true,final_capture_remote_persistence_claimed:false,final_capture_includes_tail_after_last_commit:true,complete_final_capture:{raw,pin:id(raw)},complete_publication_summaries:["read-start","phase-a-capture-and-intent","publication-start","checkpoint-and-index","post-publication-proof"].map(stage=>({stage})),complete_phase_A_capture:{complete_original_capture:id("NON_NATIVE A")},complete_phase_B_capture:{complete_original_capture:id("NON_NATIVE B")},complete_committed_driver_journal:id("NON_NATIVE journal")};
   if(fault==="MISSING_POST_REF"&&n===3)result.complete_publication_summaries.pop();
   if(fault==="WRONG_CONFIRMATION"&&n===3)result.confirmation.next_member=5;
   return result;
  },getLastInvocationCapture:()=>fault==="MISSING_SNAPSHOT"?null:emptySnapshot()};
 }}});
 const pubs={single_member:sha("single pub"),coordinator:sha("finite pub")},request={schema:"heptatorch.public.tensor3908.finite-ordered-request.v1",coordinator_scope:"NN_FINITE_NEW_V3_"+fault,ordered_members:[3,4],starting_parent:parentSpec(3),old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false},raws=parentRaw(3);
 for(const key of ["checkpoint","member_index","post_ref_proof"])bodies.set(request.starting_parent[key].blob_sha,raws[key]);
 const d={...deps,Bindings,Writer:WriterFake},P=Protocol(d,profile,plan),co=Coordinator(d,profile,plan,manifest,newSingle,"NON_NATIVE original GO"),template=co.template(request,raws,pubs),go=template.complete_GO,goPublication=sha("finite GO pub"),start=P.START(go.value,go.pin,goPublication);
 bodies.set(go.pin.blob_sha,go.raw);bodies.set(start.pin.blob_sha,start.raw);
 const actual={authorization:"ROOT_REVIEWED_TENSOR188_FINITE_ORDERED_COORDINATOR_V1",GO:go.pin,GO_publication:goPublication,START:start.pin,START_publication:sha("finite START pub"),expected_head:initialRef.head,expected_tree:initialRef.tree};
 return{events,bodies,stateMap,issued,writerInstances,driverInstances,co,P,request,raws,pubs,actual,template,parentSpec,parentRaw};
}
function fakeGit(fault){
 const files=new Map(),trees=new Map(),commits=new Map(),stateMap=new Map(),calls=[],flatTrees=new Map();let updates=0;
 function node(flat){
  const build=prefix=>{const children=new Map();for(const[p,body]of flat){if(!p.startsWith(prefix))continue;const pieces=p.slice(prefix.length).split("/");if(pieces.length===1)children.set(pieces[0],{path:pieces[0],mode:"100644",type:"blob",sha:body.sha,size:body.size});else children.set(pieces[0],{path:pieces[0],mode:"040000",type:"tree"});}
   const rows=[...children.values()].sort((a,b)=>a.path.localeCompare(b.path));for(const row of rows)if(row.type==="tree")row.sha=build(prefix+row.path+"/");const sha=id("NON_NATIVE_TREE\n"+JSON.stringify(rows)).blob_sha;trees.set(sha,{sha,tree:rows,truncated:false});return sha;
  };const top=build("");flatTrees.set(top,new Map(flat));return top;
 }
 const firstTree=node(new Map()),firstCommit=id("NON_NATIVE_INITIAL_COMMIT").blob_sha;let head=firstCommit;
 commits.set(firstCommit,{sha:firstCommit,tree:{sha:firstTree},parents:[],message:"NON_NATIVE initial"});stateMap.set("identityCode",sources.identity);
 const response=v=>{const raw=JSON.stringify(v);return{isError:false,content:[{type:"text",text:"NON_NATIVE"}],structuredContent:{content:raw,structuredContent:{content:raw}}};},missing=()=>({isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}});
 async function call(name,args,fn){const e={ordinal:calls.length,name,args,returned:false,thrown:false,return_value:undefined,throw_value:undefined};calls.push(e);try{const v=await fn(e);e.returned=true;e.return_value=v;return v;}catch(x){e.thrown=true;e.throw_value=x;throw x;}}
 const tools={
 mcp__codex_apps__github_fetch_blob:args=>call("GET_BLOB",args,()=>{if(fault==="GET_Error")throw ownError("NON_NATIVE GET Error");if(fault==="GET_Date")return new Date(0);return files.has(args.blob_sha)?{isError:false,structuredContent:{content:files.get(args.blob_sha)}}:missing();}),
 mcp__codex_apps__github_create_blob:args=>call("CREATE_BLOB",args,()=>{if(fault==="UNKNOWN_CREATE_RETURN")return{isError:true,structuredContent:{error_code:"NON_NATIVE_UNKNOWN",complete_diagnostic:"entire deliberate failure"}};if(fault==="UNKNOWN_CREATE_UNDEFINED")throw undefined;const p=id(args.content);files.set(p.blob_sha,args.content);return{isError:false,structuredContent:{sha:p.blob_sha}};}),
 mcp__codex_apps__github_fetch:args=>call("GET_OFFICIAL",args,()=>{const base="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/",url=args.url;if(url===base+"ref/heads/hia/continuation-20261215")return response({ref:"refs/heads/hia/continuation-20261215",object:{type:"commit",sha:fault==="POST_REF_MISMATCH"&&updates?firstCommit:head}});if(url.startsWith(base+"commits/"))return commits.has(url.slice((base+"commits/").length))?response(commits.get(url.slice((base+"commits/").length))):missing();if(url.startsWith(base+"trees/"))return trees.has(url.slice((base+"trees/").length))?response(trees.get(url.slice((base+"trees/").length))):missing();throw Error("NON_NATIVE unlisted URL");}),
 mcp__codex_apps__github_create_tree:args=>call("CREATE_TREE",args,()=>{const flat=new Map(flatTrees.get(args.base_tree_sha));for(const row of args.tree_elements){need(files.has(row.sha),"synthetic tree binds complete saved bodies");flat.set(row.path,{sha:row.sha,size:U.identity(files.get(row.sha)).bytes});}return{isError:false,structuredContent:{sha:node(flat)}};}),
 mcp__codex_apps__github_create_commit:args=>call("CREATE_COMMIT",args,()=>{const sha=id("NON_NATIVE_COMMIT\n"+JSON.stringify(args)).blob_sha;commits.set(sha,{sha,tree:{sha:args.tree_sha},parents:[{sha:args.parent_sha}],message:args.message});return{isError:false,structuredContent:{sha}};}),
 mcp__codex_apps__github_update_ref:args=>call("UPDATE_REF",args,()=>{need(args.force===false&&args.expected_sha===head,"synthetic expected-head CAS");if(fault==="UNKNOWN_REF")return{isError:true,structuredContent:{error_code:"NON_NATIVE_REF_UNKNOWN"}};head=args.sha;updates++;return{isError:false,structuredContent:{success:true}};})
 };
 let customCalls=0;
 const state={get:key=>stateMap.get(key),set:(key,value)=>{if(fault==="STATE_CUSTOM_STACK"){const e=new Error("NON_NATIVE custom stack");Object.defineProperty(e,"stack",{configurable:true,get(){customCalls++;return"must never read";}});throw e;}stateMap.set(key,value);}};
 return{tools,state,files,first:{head:firstCommit,tree:firstTree},calls,customCalls:()=>customCalls};
}

const outcomes=["PASS","THROW_NULL","THROW_FALSE","UNKNOWN_DURING_CAPTURE","MISSING_DURABLE_ACK","MISSING_POST_REF","WRONG_CONFIRMATION","MISSING_SNAPSHOT"];
for(const fault of outcomes){
 if(!selected.has(fault))continue;
 const f=fixture(fault),fn=f.co.open(f.request,f.raws,f.pubs,{NON_NATIVE:true});let returned=false,value,thrown=false,error;
 try{value=await fn.run(f.actual);returned=true;}catch(e){thrown=true;error=e;}
 const local=fn.getLastInvocationCapture(),status=fn.status();
 need(returned===(fault==="PASS")&&thrown===(fault!=="PASS"),fault+" exact expected return or throw");
 need(f.issued.join(",")===(fault==="PASS"?"3,4":"3"),fault+" no next member after incomplete prior member");
 need(f.driverInstances.every(x=>x.calls===1)&&f.driverInstances.length===(fault==="PASS"?2:1),fault+" distinct single-use drivers only");
 if(fault==="PASS"){
  const committed=f.events.findIndex(e=>e.stage==="driver-capture-commit"&&e.n===3),frontier=f.events.findIndex(e=>e.stage==="prior-frontier-durable"&&e.n===4),next=f.events.findIndex(e=>e.stage==="A-and-B-once"&&e.n===4);
  need(committed>=0&&frontier>committed&&next>frontier,"complete prior driver capture and control frontier committed before next original A/B");
  need(value.ordered_members.join(",")==="3,4"&&value.Root_must_persist_final_control_frontier===true&&value.final_control_frontier_remote_persistence_claimed===false,"final control frontier explicitly pending Root durability");
  need(value.complete_completed_members.every(x=>x.full_driver_return_durably_committed)&&value.old_execution_status==="UNKNOWN","per-member full return and old UNKNOWN retained");
 }else{
  need(status.stopped&&status.stage==="STOPPED_NO_RETRY_OR_RESUME"&&local.complete_local.complete_primary_throw.present,"failure preserves complete primary presence");
  if(fault==="THROW_NULL")need(error===null&&local.complete_current.complete_original_driver_primary.complete_original_throw===null,"null exact original driver throw retained");
  if(fault==="THROW_FALSE")need(error===false&&local.complete_current.complete_original_driver_primary.complete_original_throw===false,"false exact original driver throw retained");
  if(fault==="UNKNOWN_DURING_CAPTURE")need(error===undefined&&local.complete_local.complete_primary_throw.value===undefined&&local.complete_current.complete_original_driver_primary.return_present,"unknown storage preserves undefined throw and original returned driver result");
 }
 const before=f.issued.length;let rejected=false;try{await fn.run(f.actual);}catch{rejected=true;}need(rejected&&f.issued.length===before,fault+" no automatic or manual repeat of same invocation");
 let secondOpen=false;try{f.co.open(f.request,f.raws,f.pubs,{});}catch{secondOpen=true;}need(secondOpen,fault+" same prepared finite scope cannot reopen");
 const captured=fn.captureLastInvocation();need(id(captured.complete_raw).blob_sha===captured.complete_identity.blob_sha,fault+" full typed primary/local capture");
 await save(fault,{NON_NATIVE:true,complete_events:f.events,complete_current_status:status,complete_original_return_present:returned,complete_original_return:value,complete_original_throw_present:thrown,complete_original_throw:error,complete_coordinator_capture:captured}, {status:returned?"PASS":"EXPECTED_STOP",issued:f.issued,stage:status.stage,automatic_retry:false,actual_tools:0});
}
for(const name of ["EMPTY_LIST","DUPLICATE_LIST","GAP_LIST","REORDERED_LIST","OLD_SINGLE_AUTH","EXPANDED_GO","WRONG_START","WRONG_PARENT_ORDINAL","PARENT_NOT_PUBLISHED","BELOW_REMAINING_START"]){
 if(!selected.has(name))continue;
 const f=fixture(name);let caught=false,called=false,error;
 try{
  if(name==="BELOW_REMAINING_START"){f.request.ordered_members=[2];f.request.starting_parent=f.parentSpec(2);f.raws=f.parentRaw(2);}
  if(name==="EMPTY_LIST")f.request.ordered_members=[];
  if(name==="DUPLICATE_LIST")f.request.ordered_members=[3,3];
  if(name==="GAP_LIST")f.request.ordered_members=[3,5];
  if(name==="REORDERED_LIST")f.request.ordered_members=[4,3];
  if(name==="WRONG_PARENT_ORDINAL"){f.request.starting_parent=f.parentSpec(2);f.raws=f.parentRaw(2);}
  if(name==="PARENT_NOT_PUBLISHED")f.request.starting_parent.publication=null;
  const fn=f.co.open(f.request,f.raws,f.pubs,{NON_NATIVE:true});called=true;
  if(name==="OLD_SINGLE_AUTH")f.actual.authorization="ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_DRIVER_V1";
  if(name==="EXPANDED_GO"){const v=JSON.parse(f.template.complete_GO.raw);v.ordered_members=[3,4,5];const raw=render(v),p=id(raw);f.bodies.set(p.blob_sha,raw);f.actual.GO=p;}
  if(name==="WRONG_START"){const raw=render({NON_NATIVE:true,status:"wrong original START"}),p=id(raw);f.bodies.set(p.blob_sha,raw);f.actual.START=p;}
  await fn.run(f.actual);
 }catch(e){caught=true;error=e;}
 need(caught&&f.issued.length===0,name+" refuses before original A/B");
 await save(name,{NON_NATIVE:true,caught,complete_original_throw_present:caught,complete_original_throw:error,opened:called,complete_events:f.events,request:f.request,complete_actual_fake_input:f.actual},{status:"EXPECTED_REFUSAL",issued:[],actual_tools:0});
}
if(selected.has("PENDING")){
const pending=fixture("PENDING"),r={...pending.request,starting_parent:null};
const p=pending.co.template(r,null,{single_member:null,coordinator:null});need(p.complete_GO===null&&p.status==="HOLD_REAL_PARENT_AND_BOTH_SOURCE_PUBLICATIONS","real future checkpoint/publication remains explicit null/HOLD");
await save("PENDING",{NON_NATIVE:true,complete_pending:p},{status:"HOLD",issued:[],actual_tools:0});
}

for(const name of ["WRITER_POSITIVE","WRITER_UNKNOWN_CREATE"]){
 if(!selected.has(name))continue;
 const git=fakeGit(name==="WRITER_UNKNOWN_CREATE"?"UNKNOWN_CREATE_RETURN":""),context={coordinator_scope:"NN_WRITER_NEW_V3_"+name,member_ordinal:3,position:0,complete_GO:id("NON_NATIVE finite GO"),complete_START:id("NON_NATIVE finite START")};
 const writer=Writer(deps,{tools:git.tools,state:git.state},context),initial=await writer.begin(git.first);
 const shared={NON_NATIVE:true,complete_value:"shared exact synthetic SDK value"},result={NON_NATIVE:true,member_ordinal:3,final_branch_head:initial.head,final_branch_tree:initial.tree,complete_next_parent:{checkpoint:id("NON_NATIVE next checkpoint"),publication:sha("next parent publication")},complete_extra:{a:shared,b:shared,binary:new Uint8Array([0,255]),negative_zero:-0,big:9007199254740995n}},primary={return_present:true,throw_present:false,complete_original_return:result,complete_original_throw:undefined},snapshot=emptySnapshot();
 snapshot.complete_driver_local.complete_original_primary=primary;
 let returned=false,value,thrown=false,error;
 try{value=await writer.finish(primary,snapshot,result,{next_member:4,NON_NATIVE:true},{remote_source_reads:0,NON_NATIVE:true});returned=true;}catch(e){thrown=true;error=e;}
 const whole=writer.snapshot();
 need(returned===(name==="WRITER_POSITIVE")&&thrown===(name!=="WRITER_POSITIVE"),name+" actual writer factory expected outcome using only fake Git tools");
 if(returned){
  need(value.status==="PASS_COMPLETE_MEMBER_AND_DRIVER_CAPTURE_COMMITTED"&&whole.complete_writer_local.complete_publications.length===2,"actual writer commits full driver data then completion/control");
  need(whole.complete_writer_local.original_driver_data_released_only_after_complete_readback_and_commit&&whole.retained_original_driver_primary===null,"large original values released only after durable whole verification");
  need(typeof value.complete_frontier.raw==="string"&&id(value.complete_frontier.raw).blob_sha===value.complete_frontier.pin.blob_sha,"actual writer returns exact final tail without claiming its remote durability");
  const next=Writer(deps,{tools:git.tools,state:git.state},{...context,member_ordinal:4,position:1});
  const ref=await next.begin({head:value.final_branch_head,tree:value.final_branch_tree},value.complete_frontier),nextSnap=next.snapshot();
  need(nextSnap.complete_writer_local.complete_publications.length===1&&nextSnap.complete_writer_local.complete_previous_frontier.member_ordinal===3,"next writer first commits previous complete tail");
  need(ref.head!==value.final_branch_head,"prior frontier commit advances expected ref before any next original driver");
 }else{
  const creates=git.calls.filter(x=>x.name==="CREATE_BLOB"),reads=git.calls.filter(x=>x.name==="GET_BLOB");
  need(creates.length===1&&reads.length===2,"unknown create exactly once with one readonly probe; no retry");
  need(whole.complete_IO.quarantined===true&&whole.complete_IO.unknown_creates.length===1&&whole.complete_writer_local.stage==="STOPPED_NO_RETRY","unknown complete failure retained and quarantined");
  need(whole.retained_original_driver_primary===primary&&whole.retained_original_driver_snapshot===snapshot,"unknown storage leaves exact original primary and complete driver snapshot local");
 }
 const tail=writer.captureControl("NON_NATIVE final real-writer control");
 await save(name,{NON_NATIVE:true,returned,complete_original_return:value,thrown,complete_original_throw:error,complete_writer_control:tail,complete_fake_git_calls:git.calls},{status:returned?"PASS":"EXPECTED_UNKNOWN_STOP",tool_count:git.calls.length,creates:git.calls.filter(x=>x.name==="CREATE_BLOB").length,refs:git.calls.filter(x=>x.name==="UPDATE_REF").length,actual_tools:0});
}
if(selected.has("WRITER_GETTER_REFUSAL")){
 const git=fakeGit(""),context={coordinator_scope:"NN_WRITER_NEW_V3_GETTER",member_ordinal:3,position:0,complete_GO:id("NON_NATIVE new finite GO"),complete_START:id("NON_NATIVE new finite START")},writer=Writer(deps,{tools:git.tools,state:git.state},context),initial=await writer.begin(git.first);
 let getterCalls=0;const original={isError:false};const getter=function(){getterCalls++;return{content:"MUST_NOT_BE_READ"};};Object.defineProperty(original,"structuredContent",{enumerable:true,configurable:true,get:getter});
 const result={NON_NATIVE:true,final_branch_head:initial.head,final_branch_tree:initial.tree,complete_next_parent:{checkpoint:id("NN next"),publication:sha("NN nextpub")}},primary={return_present:true,throw_present:false,complete_original_return:result,complete_original_throw:undefined},snapshot=emptySnapshot();
 snapshot.complete_boundary_local.complete_tool_events.push({ordinal:0,kind:"mcp__codex_apps__github_fetch_blob",complete_original_arguments:{repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:sha("NN missing content")},called:true,return_present:true,throw_present:false,complete_original_return:original,complete_original_throw:undefined});
 let thrown=false,error;try{await writer.finish(primary,snapshot,result,{next_member:4,NON_NATIVE:true},{NON_NATIVE:true,remote_source_reads:0});}catch(e){thrown=true;error=e;}
 const local=writer.snapshot(),d=Object.getOwnPropertyDescriptor(original,"structuredContent");
 need(thrown&&getterCalls===0,"writer immutable-text observation rejects custom SDK accessor before any read");
 need(git.calls.length===0,"accessor refusal before any fake CREATE, read or ref");
 need(local.retained_original_driver_primary===primary&&local.retained_original_driver_snapshot===snapshot,"exact primary and unmodified original snapshot retained on descriptor refusal");
 need(local.complete_writer_local.complete_primary_throw.value===error&&local.complete_writer_local.stage==="STOPPED_NO_RETRY","complete original writer rejection Error retained");
 await save("WRITER_GETTER_REFUSAL",{NON_NATIVE:true,complete_original_throw:error,complete_original_primary:primary,original_snapshot_retained_by_identity:true,complete_original_accessor_descriptor:{own:true,key:"structuredContent",enumerable:d.enumerable,configurable:d.configurable,get_source:Function.prototype.toString.call(d.get),setter_present:d.set!==undefined},getter_calls:getterCalls,complete_fake_git_calls:git.calls},{status:"EXPECTED_DESCRIPTOR_REFUSAL",getter_calls:getterCalls,tool_count:git.calls.length,actual_tools:0});
}
need(results.length===selected.size&&results.every(x=>selected.has(x.name)),"every explicitly selected new control completed; all22 required for final qualification");

return{schema:"heptatorch.public.tensor3908.finite-coordinator-NON_NATIVE-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_ORDER_AND_STORAGE_CONTROLS",control_scope:selection.scope,required_cases:requiredCases,selected_cases:selection.cases,checks,cases:results,assertions:checks.length,original_interrupted_control_outcome:"UNKNOWN",original_single_member_202_controls_rerun:false,actual_tools:0,actual_payload_reads:0,actual_ZIP_or_member_decodes:0,actual_GO_or_START_created:false,ref_writes:0,old_execution_status:"UNKNOWN"};
}
