async function replayFixed1071DurableBatchSource(input,readWhole,capture){
"use strict";
const reads=[],checks=[],raws={},cache=new Map();
function need(v,s){if(!v)throw Error("fixed1071 durable-batch source replay: "+s);checks.push(s);}
need(input&&input.schema==="heptatorch.Root.fixed1071.durable-batch-full-replay-input.v1"&&input.actual_execution===false&&typeof readWhole==="function"&&typeof capture==="function","fixed SOURCE-only input and capture-before-comparison callbacks");
const rows=input.complete_sources;
need(Array.isArray(rows)&&rows.length===26&&new Set(rows.map(r=>r.name)).size===26,"all26 ordered whole-source roles");
need(JSON.stringify(input.forbidden_reads)==='["c9524ed3a622ea546ef6f0f1388fa8bdac17e171","0d044999e7f51c22956458eb6a19ec57311d45eb"]',"no old unknown receipt or static next target fetch");
for(const name of ["identity","utf8","git"]){const p=rows.find(r=>r.name===name)?.pin;need(p&&!input.forbidden_reads.includes(p.blob_sha),"declared utility "+name);const raw=await readWhole(p,"utility/"+name);need(typeof raw==="string"&&raw.length===p.bytes,"complete bootstrap utility "+name);raws[name]=raw;}
const U=new Function(raws.identity)(),T=new Function(raws.utf8+";return createStrictUtf8();")(),G=new Function(raws.git+";return createReceiptGitBlobIdentity;")()(T);
const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function verify(raw,p,label){need(typeof raw==="string"&&!input.forbidden_reads.includes(p.blob_sha),"whole allowed source "+label);need(same(id(raw),p),"whole source bytes SHA Git "+label);reads.push({label,pin:p});cache.set(p.blob_sha,raw);return raw;}
for(const name of ["identity","utf8","git"])verify(raws[name],rows.find(r=>r.name===name).pin,"utility/"+name);
for(const row of rows){if(Object.hasOwn(raws,row.name))continue;raws[row.name]=verify(await readWhole(row.pin,row.name),row.pin,row.name);}
const expected={};for(const [name,pin]of Object.entries(input.expected))expected[name]=verify(await readWhole(pin,"expected/"+name),pin,"expected/"+name);
for(const name of ["prior_complete_control_observation","prior_complete_control_failure"])verify(await readWhole(input[name],name),input[name],name);
function saved(label,raw){const out=capture(label,raw);need(out===undefined,"synchronous complete capture "+label);}
const J=new Function(raws.json)(),C=new Function(raws.base+";return createDptrMetadataCaptureCodec;")()(U,J),Capture=new Function(raws.rootCapture+";return createFixed1071RootErrorAwareCapture;")();
const staticValue=new Function(raws.staticReviewer+";return reviewFixed1071Root02NextMetadata;")()(U,T,G,raws),staticRaw=JSON.stringify(staticValue,null,2)+"\n";saved("static-complete-result",staticRaw);need(staticRaw===expected.static,"complete static request result byte equal");
const Prepare=new Function(raws.newPrepare+";return prepareFixed1071DurableBatchSource;")(),sourceReads=[];
const prepared=await Prepare(JSON.parse(raws.newInput),async(p,label)=>{need(cache.has(p.blob_sha),"prepare only cached SOURCE "+label);const raw=cache.get(p.blob_sha);need(same(id(raw),p),"exact cached prepare pin "+label);sourceReads.push({label,pin:p});return raw;});
const preparedValue={schema:"heptatorch.Root.fixed1071.durable-batch-SOURCE-preparation-review.v1",status:"PASS_SOURCE_PREPARE_ONLY",complete_source_reads:sourceReads,complete_original_source_result:prepared.source_receipt,complete_requirements:prepared.requirements(),actual_Plan_Join_Window_calls:0,actual_tools:0,actual_STARTs:0,actual_payload_or_log_reads:0};
const preparedRaw=JSON.stringify(preparedValue,null,2)+"\n";saved("complete-SOURCE-prepare-result",preparedRaw);need(preparedRaw===expected.prepared,"whole15-source prepare result byte equal");
let pendingRefused=false,pendingMessage=null;try{await prepared.runActual(null,null,null,null);}catch(e){pendingRefused=true;pendingMessage=e?.message;}
need(pendingRefused&&pendingMessage==="fixed1071 durable-batch SOURCE: actual published new SOURCE required","pending actual entry refuses before any original call");
const Make=new Function(raws.invoker+";return createFixed1071DurableBatchInvoker;")(),Controls=new Function(raws.controls+";return runFixed1071DurableBatchNonNativeControls;")();
const actual=await Controls(U,T,G,C,Capture,Make,rows.find(r=>r.name==="invoker").pin);
const observed=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});observed.record("complete_original_NON_NATIVE_control_outcome",{returned:true,result:actual,thrown:false,error:undefined});
const observationRaw=C.render(C.pack(observed.snapshot()));saved("complete-fresh-NON_NATIVE-observations",observationRaw);
const controlRaw=JSON.stringify(actual.summary,null,2)+"\n";saved("complete-deterministic-NON_NATIVE-assertions",controlRaw);need(controlRaw===expected.controls,"whole396-assertion projection byte equal; raw stacks retained separately");
const reviewValue=new Function(raws.sourceReviewer+";return reviewFixed1071DurableBatchSource;")()(U,T,G,raws,staticValue,preparedValue,actual.summary);
const reviewRaw=JSON.stringify(reviewValue,null,2)+"\n";saved("complete-SOURCE-interface-result",reviewRaw);need(reviewRaw===expected.review,"entire independent SOURCE interface result byte equal");
const result={schema:"heptatorch.Root.fixed1071.durable-batch-full-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_NON_NATIVE_REPLAY_ONLY",complete_read_roster:reads,whole_source_and_expected_reads:reads.length,whole_bytes_read:reads.reduce((n,r)=>n+r.pin.bytes,0),checks:checks.length,complete_checks:checks,complete_static_result:staticValue,complete_preparation_result:preparedValue,complete_NON_NATIVE_assertions:actual.summary,complete_SOURCE_interface_result:reviewValue,full_fresh_stack_bearing_observation_returned_and_captured_before_comparison:true,stack_bearing_mock_outputs_claimed_byte_equal:false,actual_collection_reader_calls:0,original_payload_reads:0,saved_metadata_read_for_SOURCE_only:true,actual_logs:0,actual_Plan_Join_Window_calls:0,actual_STARTs:0,refs_written:false,native_or_numerical_qualification:false,whole_project_status:"HOLD"};
const raw=JSON.stringify(result,null,2)+"\n";saved("complete-fresh-result",raw);
return{complete_result_raw:raw,complete_fresh_NON_NATIVE_observations_raw:observationRaw};
}
