async function replayUnified3963Consumers(F,readRaw,capture) {
 if(F.schema!=="heptatorch.unified3963.complete-consumer-replay-input.v1"||typeof readRaw!=="function"||typeof capture!=="function")throw Error("explicit fixed SOURCE replay and full-return capture callbacks");
 const uRaw=await readRaw(F.UTF8),gRaw=await readRaw(F.Git),U=new Function(uRaw)(),G=new Function(gRaw+";return gitBlobSha;")(),id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),checks=[],reads=[],cache=new Map(),captures=[];
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,passed:true});};
 const encode=v=>JSON.stringify(v,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const forbidden=new Set(["ee383a01ad5f69d47df090f5bc39b551de6aefba","6e8e933cd48c8355a26d8bc92a2d501148deccd8","2154679673ac6544e3f83129a3b7a49d5645b408","0f71788d1e8ff08830607ff7501a30311708c803"]);
 function verify(raw,p,label){need(typeof raw==="string",label+" complete text");const q=id(raw);for(const key of ["blob_sha","bytes","sha256"])need(q[key]===p[key],label+"/"+key);return q;}
 for(const[p,r]of[[F.UTF8,uRaw],[F.Git,gRaw]]){verify(r,p,"bootstrap");cache.set(p.blob_sha,r);reads.push({pin:p,identity:id(r),callback_complete:true});}
 async function get(p){need(p&&typeof p.blob_sha==="string"&&!forbidden.has(p.blob_sha),"physical immutable input only");if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);verify(raw,p,"exact cached alias");return raw;}const raw=await readRaw(p);verify(raw,p,p.path||p.blob_sha);cache.set(p.blob_sha,raw);reads.push({pin:p,identity:id(raw),callback_complete:true});return raw;}
 async function json(p){return JSON.parse(await get(p));}
 async function record(label,value,expected){const raw=encode(value);await capture(label,raw);captures.push({label,identity:id(raw),captured_complete_before_comparison:true});const old=await get(expected);need(raw===old,"complete original return byte equality "+label);return value;}
 const dRaw=await get(F.derivation),D=new Function(dRaw+";return createUnified3963Derivation;")()(U,G);
 async function generator(p,name){return new Function(await get(p)+";return "+name+";")();}
 const X=await json(F.source_contract.fixed),pm=await json(X.complete_plan_manifest);
 need(pm.schema==="heptatorch.Root72.complete-evidence-parts.v1"&&pm.logical_aggregate_GET_permitted===false&&pm.complete_ordered_parts.length===7&&X.physical_plan_parts===7&&X.logical_plan_GET===false,"only all seven current physical plan parts");
 let planRaw="",offset=0;for(const[i,p]of pm.complete_ordered_parts.entries()){const raw=await get(p),n=U.identity(raw).bytes;need(p.ordinal===i&&p.start===offset&&p.end_exclusive===offset+n&&n<=675000,"whole continuous plan part "+i);planRaw+=raw;offset+=n;}
 verify(planRaw,X.complete_plan_identity,"entire reconstructed plan, never logical GET");need(same(id(planRaw),pm.whole),"complete plan manifest whole identity");
 const sourceInput={parent_raw:await get(X.parent),parent_pin:X.parent,interface_raw:await get(X.source_interface),interface_pin:X.source_interface,roster_raw:await get(X.source_roster),roster_pin:X.source_roster,plan_raw:planRaw,plan_pin:X.complete_plan_identity,parent_checker_pin:X.parent_checker,component_pin:X.component,reconstruction_raw:await get(X.reconstruction),typed_calls_raw:await get(X.typed_calls),typed_calls_pin:X.typed_calls};
 await get(X.component);await get(X.parent_checker);
 const sourceContract=await record("source-contract", (await generator(F.source_contract.generator,"deriveUnified3963SourceContract"))(sourceInput,U,G,D),F.source_contract.expected);
 const SI=await json(F.source_checker.input);
 for(const[raw,p]of[[SI.base_generator,SI.base_generator_pin],[SI.unit_helper,SI.unit_helper_pin],[SI.aggregate_insertion,SI.aggregate_insertion_pin],[SI.base_input.before,SI.base_input.before_pin],[SI.base_input.contract_raw,SI.base_input.contract_pin],[SI.base_input.helpers,SI.base_input.helpers_pin],[SI.base_input.snippets_raw,SI.base_input.snippets_pin]])need(raw===await get(p),"entire original SOURCE checker generator input "+p.blob_sha);
 need(SI.base_input.contract_raw===sourceContract.complete_after,"complete current contract enters SOURCE checker");
 const sourceChecker=await record("source-checker",(await generator(F.source_checker.generator,"deriveUnitReconstructionSourceChecker"))(SI,U,G,D),F.source_checker.expected);
 const NI=await json(F.native_programs.input),oldN=JSON.parse(NI.parent_contract_raw);
 need(NI.parent_contract_raw===await get(NI.parent_contract_pin)&&NI.snippets_raw===await get(NI.snippets_pin),"complete original native parent and insertions");
 for(const[name,p]of Object.entries(oldN.local_inputs))need(NI.bodies[name]===await get(p),"entire original native body "+name);
 const nativePrograms=await record("native14",(await generator(F.native_programs.generator,"deriveUnified3963NativePrograms"))(NI,U,G,D),F.native_programs.expected);
 const DI={prior_raw:encode(nativePrograms),prior_pin:F.native_programs.expected,insertions_raw:await get(F.native_delta.insertions),insertions_pin:F.native_delta.insertions};
 const nativeDelta=await record("native-unit-delta",(await generator(F.native_delta.generator,"deriveUnitReconstructionNativeDelta"))(DI,U,G,D),F.native_delta.expected);
 const nativeByPath=new Map(nativePrograms.programs.map(r=>[r.path,r]));for(const row of nativeDelta.programs)nativeByPath.set(row.path,row);
 const NC=await json(F.native_contract.input);
 need(NC.source_contract_raw===sourceContract.complete_after&&NC.source_checker_raw===sourceChecker.unit_derivation.complete_after&&NC.parent_raw===NI.parent_contract_raw,"all native contract before/after production joins");
 for(const p of NC.programs){const row=nativeByPath.get(p.path);need(row&&same(id(row.complete_after),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"native contract exact final local pin "+p.path);}
 const nativeContract=await record("native-contract",(await generator(F.native_contract.generator,"deriveUnified3963NativeContract"))(NC,U,G,D),F.native_contract.expected);
 const CC=await json(F.consumer_checker.input);
 need(CC.native_contract_raw===nativeContract.complete_after&&CC.source_contract_raw===sourceContract.complete_after&&CC.source_checker_raw===sourceChecker.unit_derivation.complete_after,"entire native/source/consumer cascade");
 need(CC.before===await get(CC.before_pin),"complete repaired original consumer checker");
 const consumerChecker=await record("consumer-checker",(await generator(F.consumer_checker.generator,"deriveUnified3963ConsumerChecker"))(CC,U,G,D),F.consumer_checker.expected);
 const BI=await json(F.input_sets.input);
 need(BI.source_contract_raw===sourceContract.complete_after&&BI.native_contract_raw===nativeContract.complete_after&&BI.parent_contract_raw===sourceInput.parent_raw,"complete input-set producer contracts");
 need(BI.source_interface_raw===sourceInput.interface_raw&&BI.current_plan_manifest_raw===await get(BI.current_plan_manifest_pin)&&BI.parent_plan_manifest_raw===await get(BI.parent_plan_manifest_pin),"complete current/ancestor descriptor sources");
 const inputSets=await record("complete-input-sets",(await generator(F.input_sets.generator,"deriveUnified3963CompleteInputSets"))(BI,U,G,D),F.input_sets.expected);
 const compact=await json(F.production.complete_inputs),api=await json(F.production.interface),typed=await json(F.typed_calls.derivation);
 need(typed.complete_before===await get(typed.origin)&&typed.complete_after===sourceInput.typed_calls_raw,"whole original and successor typed-call bodies");
 const wholePrograms={};for(const p of NC.programs)wholePrograms[p.path]=await get(p);
 for(const[label,p,raw]of [["source contract",F.production.source_contract,sourceContract.complete_after],["source checker",F.production.source_checker,sourceChecker.unit_derivation.complete_after],["native contract",F.production.native_contract,nativeContract.complete_after],["consumer checker",F.production.consumer_checker,consumerChecker.complete_after]])need(await get(p)===raw,"complete final published "+label);
 for(const key of ["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"])need(same(compact[key],{files:inputSets[key].files,count:inputSets[key].count,bytes:inputSets[key].bytes}),"complete compact input-set equality "+key);
 const RI={source_contract:sourceContract,source_checker:sourceChecker,native_programs:nativePrograms,native_delta:nativeDelta,native_contract:nativeContract,consumer_checker:consumerChecker,reconstruction:JSON.parse(sourceInput.reconstruction_raw),input_sets:compact,interface:api,original_parent_checker:await get(X.parent_checker),whole_published_programs:wholePrograms,typed_calls:typed,original_typed_calls:await get(typed.origin)};
 const review=await record("finite-source-review",(await generator(F.reviewer.source,"reviewUnified3963ConsumerSources"))(RI,U,G),F.reviewer.expected);
 const result={schema:"heptatorch.unified3963.complete-consumer-fresh-replay.v1",status:"PASS_COMPLETE_DETERMINISTIC_CONSUMER_SOURCE_REPLAY_ONLY",checks,check_count:checks.length,complete_input_callbacks:reads,unique_complete_inputs:reads.length,complete_input_bytes:reads.reduce((sum,r)=>sum+r.identity.bytes,0),complete_original_return_captures:captures,complete_author_source_checks:review.check_count,NON_NATIVE_typed_population_models:review.typed_call_population_models,complete_input_set_checks:inputSets.checks.length,complete_original_regression_population:review.complete_original_regression_population,final_source_contract:sourceContract.after,final_source_checker:sourceChecker.unit_derivation.after,final_native_contract:nativeContract.after,final_consumer_checker:consumerChecker.after,source_interface:api.strict_current_storage.Root_interface,actual_CPython:false,actual_native:false,actual_Torch:false,whole64_graph_replayed:false,logical_aggregate_reads:0,logical_plan_reads:0,old_UNKNOWN_retried:false,native_qualification:"HOLD"};
 await capture("complete-replay-return",encode(result));return result;
}