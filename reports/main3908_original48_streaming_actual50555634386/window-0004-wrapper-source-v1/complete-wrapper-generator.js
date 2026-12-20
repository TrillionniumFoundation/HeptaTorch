function deriveFixed1071Window4ActualWrapper(input,U,gitBlobSha){
"use strict";
const checks=[],need=(value,label)=>{if(!value)throw Error("fixed1071 W4 wrapper source: "+label);checks.push(label);};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pinOf=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
need(input.schema==="heptatorch.main3908.fixed1071.window4-wrapper-complete-input.v1","fixed complete wrapper input schema");
for(const [name,row]of Object.entries(input.complete_inputs))need(equal(pinOf(row.complete_raw),row.pin),"entire immutable input "+name);
const s=input.complete_inputs,before=s.parent_wrapper.complete_raw;
need(s.parent_wrapper.pin.blob_sha==="49af9341f6ba8352a6c8840b18d29bb5622c1ad0","exact W3 wrapper before image");
const go=JSON.parse(s.parent_ROOT_GO.complete_raw),peer=JSON.parse(s.parent_peer_ready.complete_raw),rootReview=JSON.parse(s.parent_root_review.complete_raw);
need(go.status==="GO_ONE_ORIGINAL_WINDOW3_EXECUTION"&&go.complete_wrapper.blob_sha===s.parent_wrapper.pin.blob_sha,"W3 historical GO binds complete original wrapper");
need(peer.status==="PASS_COMPLETE_READONLY_PREPARATION_AND_WRAPPER_SOURCE_ACTUAL_HOLD"&&peer.complete_actual_wrapper.blob_sha===s.parent_wrapper.pin.blob_sha,"whole W3 peer wrapper binding");
need(rootReview.status==="PASS_COMPLETE_SOURCE_AND_REAL_PRIOR_INPUT_ONLY"&&rootReview.source_manually_reviewed.prior704_success_and_failure_preservation===true,"whole W3 Root source review retained");
need(go.create_durable_START_before_decode===true&&go.one_decoding_attempt_only===true&&go.on_unknown_mutation_stop_and_preserve_complete_original_tool_response===true,"unchanged Root GO single-attempt and unknown-outcome protocol");
const profile=JSON.parse(s.profile.complete_raw),host=JSON.parse(s.future_input.complete_raw),pending=JSON.parse(s.pending_input.complete_raw),plan=JSON.parse(s.execution_plan.complete_raw),projection=JSON.parse(s.plan_projection.complete_raw),prior=JSON.parse(s.prior853_index.complete_raw);
need(s.profile.pin.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4"&&Object.keys(profile.complete_sources).length===12,"exact unchanged twelve-source profile");
need(equal({blob_sha:profile.complete_sources.executor.blob_sha,bytes:profile.complete_sources.executor.bytes,sha256:profile.complete_sources.executor.sha256},s.executor.pin)&&profile.complete_sources.executor.complete_remote_readback_verified===true&&s.executor.pin.blob_sha==="692373aa4bd18d7c3156b38dd8482a4374181078","exact unchanged executor");
need(s.loader.pin.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909","exact unchanged loader");
need(profile.limits.raw_part_bytes===675000&&profile.limits.canonical_base64_characters===900000&&profile.limits.maximum_encoded_characters_per_window===4194304&&profile.limits.maximum_window_original_file_references_bytes===67108864&&profile.limits.maximum_window_files_including_metadata===256,"unchanged original byte and population limits");
need(host.schema==="heptatorch.main3908.fixed1071.host-loader-input.v1"&&host.window_input.window===4&&!Object.hasOwn(host.window_input,"execution_start"),"future W4 input has no START");
need(equal(host.complete_profile,s.profile.pin)&&equal(host.window_input.complete_host_profile,s.profile.pin),"complete future profile fields exact");
need(equal(host.window_input.prior_part_receipt_pins,{"853":s.prior853_index.pin}),"exact single incoming853 index");
need(s.prior853_index.pin.blob_sha==="2146b42244c2086a0ac8e19eec35125b08e6ab19"&&s.prior853_index.pin.bytes===1909&&s.prior853_index.pin.sha256==="ea1694596f01e6c4a0e704652b74b8d108328b75bbe8c3e8cc0ee54931a169df","exact incoming complete index identity");
need(prior.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&prior.original_run===50555634386&&prior.complete_part.ordinal===853&&prior.complete_part.file_ordinal===814&&prior.complete_part.part_index===0&&prior.complete_part.window===3,"actual earlier index is incoming814 part0");
need(prior.complete_part.start===0&&prior.complete_part.end_exclusive===675000&&prior.complete_part.raw_identity.bytes===675000&&prior.complete_part.raw_identity.sha256==="328bdc9b119249b9708f67d0cc153b4330ca7a1e7211d8d50e7657e271c87e96","complete prior interval and raw identity retained without raw read");
need(prior.complete_part.complete_canonical_base64_blob.blob_sha==="30777fb55533fd67cf2191e1edf09a81f50d4b4a"&&prior.complete_part.complete_canonical_base64_blob.bytes===900000&&prior.complete_part.complete_canonical_base64_blob.sha256==="c843697eeeeb2af9ed93ab549b775c181d2a8a7c207c154a57dd1bda09368f7f","complete original base64 locator retained only");
need(prior.complete_start.blob_sha==="f2d7054664fd9ec38a3b33c926a32d3759e7c736"&&prior.all_original_byte_hashes_and_roundtrip_verified===true&&prior.native_or_application_qualified===false,"prior W3 START and bytes-only scope unchanged");
const restoredInput=JSON.parse(s.future_input.complete_raw);restoredInput.window_input.prior_part_receipt_pins={};
need(JSON.stringify(restoredInput,null,2)+"\n"===s.pending_input.complete_raw&&pending.window_input.window===4,"complete future input reverses exactly to W4 pending input");
need(plan.original_run===50555634386&&plan.original_job===155998393560&&plan.previous_window_publication==="945ab586b2bca634e1797bc73a44e71f1b7cbd53","exact original W4 job and completed W3 publication");
need(equal(plan.complete_future_input_without_START,s.future_input.pin)&&equal(plan.complete_prior_part_receipt_pins,host.window_input.prior_part_receipt_pins),"future input and incoming pin are existing complete preparation outputs");
need(equal(plan.complete_original_official_pins,host.window_input.complete_official_pins),"all four original W4 official inputs unchanged");
need(projection.complete_plan_identity.blob_sha==="28a2e6593cf8b142515b2807308ed8d767c56275"&&projection.complete_plan_identity.sha256===prior.complete_data_plan.sha256,"exact whole original plan binding");
const window=projection.complete_window_plan,files=projection.complete_referenced_files;
need(window.window===4&&equal(window.complete_part_ordinals,Array.from({length:14},(_,i)=>854+i)),"exact fourteen original new parts854..867");
need(equal(files.map(f=>f.ordinal),[814,815,816,817])&&equal(window.file_ordinals,[814,815,816,817]),"all four referenced original files");
const finishing=files.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))===4).map(f=>f.ordinal);
const priorNeeded=[...new Set(files.filter(f=>finishing.includes(f.ordinal)).flatMap(f=>f.complete_parts.filter(p=>p.window<4).map(p=>p.ordinal)))].sort((a,b)=>a-b);
const deferred=files.filter(f=>!finishing.includes(f.ordinal)).map(f=>f.ordinal),next=files.filter(f=>deferred.includes(f.ordinal)).flatMap(f=>f.complete_parts.filter(p=>p.window===4).map(p=>p.ordinal));
need(equal(finishing,[814,815,816])&&equal(priorNeeded,[853]),"original executor last-part rule completes exactly three files with prior853");
need(equal(deferred,[817])&&equal(next,[862,863,864,865,866,867]),"deferred817 and all six saved parts remain for W5");
need(files[3].complete_parts.length===20&&files[3].complete_parts.slice(6).every(p=>p.window===5),"remaining fourteen deferred parts belong to W5");
need(files.filter(f=>finishing.includes(f.ordinal)).reduce((n,f)=>n+f.complete_identity.bytes,0)===4532732,"full three finished original files total4532732");
need(window.raw_part_bytes===7907732&&window.complete_file_bytes_referenced===17712395&&projection.complete_window_collection.complete_EOF.complete_encoded_characters===3045000,"exact prepared byte budgets; actual delivery proof remains unmeasured");
need(plan.actual_encoded_including_delivery_proof===null&&plan.actual_execution_authorized===false,"actual encoded and GO remain pending");
need(s.executor.complete_raw.includes('const expectedInput=U.identity(JSON.stringify(bare(input))+"\\n");')&&s.executor.complete_raw.includes('prior_part_receipt_pins:input.prior_part_receipt_pins||{}'),"original START identity includes incoming index");
need(s.executor.complete_raw.includes('finishing=pw.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n)')&&s.executor.complete_raw.includes('for(const ordinal of finishing){'),"original finalization rule retained verbatim");
need(s.executor.complete_raw.includes('for(const [ordinal,row]of prior)parts.set(ordinal,row);')&&s.executor.complete_raw.includes('rows.every(Boolean)'),"full previous-plus-new interval set required before whole finalization");
const bare={window:host.window_input.window,complete_official_pins:host.window_input.complete_official_pins,prior_part_receipt_pins:host.window_input.prior_part_receipt_pins,complete_host_profile:host.window_input.complete_host_profile},bareRaw=JSON.stringify(bare)+"\n";
need(equal(U.identity(bareRaw),plan.complete_future_bare_input_identity)&&U.identity(bareRaw).bytes===1004&&U.identity(bareRaw).sha256==="03b9516d1f6c90abfe439935565d1d91cce9d7da4e60ac83ab5f11f280644194","exact new future bare identity including prior853");
let current=before;const edits=[];
function edit(label,from,to,count=1){
 need(from.length>0&&current.split(from).length-1===count,"exact forward count "+label);
 for(let i=0;i<count;i++){const offset=current.indexOf(from);edits.push({ordinal:edits.length,label,offset,before:from,after:to});current=current.slice(0,offset)+to+current.slice(offset+from.length);}
}
edit("next-window boundary","window4_started:false","window5_started:false");
edit("entry","runMain3908Fixed1071Window3ActualOnce","runMain3908Fixed1071Window4ActualOnce");
edit("outer once guard","R1071:WINDOW3_OUTER_ONCE","R1071:WINDOW4_OUTER_ONCE");
edit("original executor guard","FIXED1071_ACTUAL_WINDOW:3","FIXED1071_ACTUAL_WINDOW:4",2);
edit("no restart error","window3 already entered or stopped","window4 already entered or stopped");
edit("profile message","Root-approved exact loader and window3 profile","Root-approved exact loader and window4 profile");
edit("window input","input.window_input.window!==3","input.window_input.window!==4");
edit("incoming capture variable and prose","prior704","prior853",5);
edit("incoming pin and receipt field","prior_part704","prior_part853",5);
edit("incoming map key",'"704"','"853"');
edit("incoming Git identity","f6505928d0f82aedc36d902785a7424a7fe3120a","2146b42244c2086a0ac8e19eec35125b08e6ab19");
edit("incoming byte identity","priorPin.bytes!==1869","priorPin.bytes!==1909");
edit("incoming SHA256","1374862962780dc793bd393ff6879de7880f2b043787fa84a0bd1637da080413","ea1694596f01e6c4a0e704652b74b8d108328b75bbe8c3e8cc0ee54931a169df");
edit("new future bare input bound before prior read",
 ' const priorPin=bundle.complete_prior_part853_index;',
 ' const bare={window:input.window_input.window,complete_official_pins:input.window_input.complete_official_pins,prior_part_receipt_pins:input.window_input.prior_part_receipt_pins||{},complete_host_profile:input.window_input.complete_host_profile};\n const bareIdentity=io.identity.identity(JSON.stringify(bare)+"\\n");\n if(bareIdentity.bytes!==1004||bareIdentity.sha256!=="03b9516d1f6c90abfe439935565d1d91cce9d7da4e60ac83ab5f11f280644194")throw Error("complete fixed W4 future bare input including incoming853");\n const priorPin=bundle.complete_prior_part853_index;');
edit("saved part failure range","for(let i=705;i<=853;i++)","for(let i=854;i<=867;i++)");
edit("finished file failure range","for(let i=688;i<=813;i++)","for(let i=814;i<=816;i++)");
edit("failure schema","fixed1071.window3.outer-failure.v1","fixed1071.window4.outer-failure.v1");
edit("failure status","FAIL_OUTER_WINDOW3_RECEPTION_STOPPED","FAIL_OUTER_WINDOW4_RECEPTION_STOPPED");
for(const key of ["WINDOW_RESULT_PENDING","WINDOW_FAILURE_PENDING","WINDOW_FAILURE_EXPORT_ERROR","WINDOW_IO_PENDING"])edit("window state "+key,"R1071:"+key+":3","R1071:"+key+":4");
edit("outer schema","fixed1071.window3.complete-actual-outer.v1","fixed1071.window4.complete-actual-outer.v1");
edit("completed prior windows","original_windows0_and1_and2_restarted:false","original_windows0_and1_and2_and3_restarted:false");
edit("outer publication path",'io.publish(raw,"window3/complete-outer-result.json")','io.publish(raw,"window4/complete-outer-result.json")');
let inverse=current;
for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"complete coordinate inverse "+i);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
need(inverse===before,"whole W3 wrapper byte-identical after reverse");
need(typeof new Function("return ("+current+");")()==="function","complete W4 wrapper parses without actual invocation");
need(current.split("result=await entry(").length-1===1&&current.includes("complete_prior_part853:prior853")&&current.includes("event.complete_tool_response=response"),"one original loader and complete prior/read-failure capture retained");
need(!current.includes("prior704")&&!current.includes("prior_part704")&&!current.includes("WINDOW3_OUTER_ONCE")&&!current.includes("FIXED1071_ACTUAL_WINDOW:3"),"no obsolete W3 runtime or incoming704 identities in derived wrapper");
return{schema:"heptatorch.main3908.fixed1071.window4-wrapper-complete-derivation.v1",status:"PASS_SOURCE_ONLY_WRAPPER_AND_FUTURE_INPUT_ACTUAL_HOLD",check_count:checks.length,complete_checks:checks,complete_before:before,complete_after:current,complete_edits:edits,complete_inverse:inverse,complete_before_identity:pinOf(before),complete_after_identity:pinOf(current),complete_future_input_raw:s.future_input.complete_raw,complete_future_input_identity:s.future_input.pin,complete_pending_input_raw:s.pending_input.complete_raw,complete_pending_input_inverse:JSON.stringify(restoredInput,null,2)+"\n",complete_future_bare_input_raw:bareRaw,complete_future_bare_input_identity:pinOf(bareRaw),complete_prior853_index_raw:s.prior853_index.complete_raw,complete_prior853_index:s.prior853_index.pin,expected_parts:window.complete_part_ordinals,expected_finished_files:finishing,required_prior_parts:priorNeeded,deferred_files:deferred,expected_next_window_prior_parts:next,complete_source_input_pins:Object.fromEntries(Object.entries(s).map(([name,row])=>[name,row.pin])),scope:{all12_production_sources_unchanged:true,actual_ROOT_GO_generated:false,actual_START_created:false,actual_wrapper_invoked:false,prior853_payload_read:false,prior_windows_or_next_window_executed:false,originalZIP_or_TAR_read:false,native_or_Torch_executed:false,numerical_semantics_executed:false,actual_encoded_including_delivery_proof:null,qualification:"HOLD"}};
}
