async function replayMain3908SqrtComponent(inputRaw,inputPin,readRaw,U,G,options){
"use strict";
options=options||{};
const checks=[],reads=[],generated=[];function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
need(options.execute_native!==true&&options.execute_Python!==true&&options.execute_Torch!==true,"SOURCE replay has no execution mode");
need(same(id(inputRaw),{bytes:inputPin.bytes,sha256:inputPin.sha256})&&G(inputRaw,U)===inputPin.blob_sha,"whole fixed fresh input");
const F=JSON.parse(inputRaw);need(F.schema==="heptatorch.public.tensor-main3908.sqrt-component.fresh-source-input.v1","fixed SOURCE input schema");
need(F.repository==="TrillionniumFoundation/HeptaTorch"&&F.Square_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602","one real parent repository/commit");
const entries=Object.entries(F.complete_input_roles);need(entries.length===79&&new Set(entries.map(([,p])=>p.blob_sha)).size===79,"exact79 distinct complete source inputs");
const raw={};for(let start=0;start<entries.length;start+=4){
 const batch=entries.slice(start,start+4).map(([role,pin],j)=>({role,pin,index:start+j})),scheduled=options.reverse_batch_completion===true?batch.slice().reverse():batch;
 const settled=await Promise.allSettled(scheduled.map(async e=>({index:e.index,role:e.role,pin:e.pin,body:await readRaw(e.pin)})));
 const failures=settled.filter(x=>x.status!=="fulfilled");need(failures.length===0,"all settled SOURCE reads batch "+start);
 const ordered=settled.map(x=>x.value).sort((a,b)=>a.index-b.index);
 for(const e of ordered){need(typeof e.body==="string","complete source body "+e.role);const got=id(e.body);need(got.bytes===e.pin.bytes&&got.sha256===e.pin.sha256,"whole source bytes/SHA "+e.role);need(G(e.body,U)===e.pin.blob_sha,"whole source Git "+e.role);raw[e.role]=e.body;reads.push({ordinal:e.index,role:e.role,...e.pin,whole_read:true});}
}
const localU=new Function(raw.identity)(),localG=new Function("return ("+raw.git_identity+");")();need(same(localU.identity("sqrt-fixed-source"),id("sqrt-fixed-source"))&&localG("sqrt-fixed-source",localU)===G("sqrt-fixed-source",U),"fixed identity helpers have exact current behavior");
function assemble(role){
 const a=F.complete_assemblies[role],m=JSON.parse(raw[a.manifest]);need(m.whole_aggregate_created===false&&m.part_maximum_bytes===800000&&m.separator==="","explicit bounded source-parts layout "+role);need(a.parts.length===m.complete_parts.length,"whole ordered part population "+role);let at=0,whole="";
 for(let i=0;i<a.parts.length;i++){const p=m.complete_parts[i],r=F.complete_input_roles[a.parts[i]],body=raw[a.parts[i]];need(p.ordinal===i&&p.start===at&&p.end===at+r.bytes&&p.blob_sha===r.blob_sha&&p.bytes===r.bytes&&p.sha256===r.sha256&&r.bytes<=800000,"complete part/order/EOF "+role+"/"+i);need(/^[\x00-\x7f]*$/.test(body),"ASCII exact source offsets "+role+"/"+i);whole+=body;at=p.end;}
 need(same(id(whole),{bytes:m.whole.bytes,sha256:m.whole.sha256})&&G(whole,U)===m.whole.blob_sha,"complete reconstructed source "+role);return whole;
}
const parentCut=assemble("parent_cut"),expectedComposition=assemble("composition"),expectedCut=assemble("source_cut");
const parent=JSON.parse(raw.square_ready),parentInput=JSON.parse(raw.composition_input),binding=JSON.parse(raw.parent_binding);
need(parent.status.indexOf("PASS")>=0||parent.status.indexOf("READY")>=0,"complete parent Ready source status");
need(binding.status==="PASS_FOUR_COMPLETE_SQUARE_PRODUCTION_PATHS"&&binding.commit===F.Square_publication&&binding.whole_read_paths.length===4,"four actual parent path reads");
const parentRoles=["parent_API","parent_profile","parent_fixture","parent_fixture"];
for(let i=0;i<4;i++){const row=binding.whole_read_paths[i],p=F.complete_input_roles[parentRoles[i]],fromReady=parent.complete_production_afterimage_map[row.request.path];need(row.request.ref===F.Square_publication&&row.complete_body.blob_sha===p.blob_sha&&fromReady.blob_sha===p.blob_sha&&fromReady.bytes===p.bytes&&fromReady.sha256===p.sha256,"whole actual parent/Ready/byte input "+i);}
for(const [field,role]of [["API","parent_API"],["profile","parent_profile"],["fixture","parent_fixture"],["baseline","baseline"]])need(parentInput[field]===raw[role],"whole composer parent input "+field);
function result(role,value,expected){const body=JSON.stringify(value,null,2)+"\n";need(body===expected,"complete generated result byte equal "+role);generated.push({role,complete_identity:{blob_sha:G(body,U),...id(body)},complete_expected_identity:{blob_sha:G(expected,U),...id(expected)},entire_result_equal:true});return value;}
const M=new Function(raw.word_model+";return createMain3908SqrtWordModel;")()();
const wordFn=new Function("return ("+raw.word_controls_program+");")(),W=result("bounded_word_controls",wordFn(M,F.complete_input_roles.word_model),raw.word_controls);
need(W.checks===150&&W.native_or_Torch_invoked===false,"all150 bounded controls with native false");
const author=new Function(raw.fixture_author+";return createMain3908SqrtFixtureAdditions;")(),pretty=new Function(raw.pretty+";return squarePretty;")();
const A=author(M),additionsRaw=pretty(A);need(additionsRaw===raw.additions,"full eight fixtures source-generated with signed zeros");generated.push({role:"additions",complete_identity:{blob_sha:G(additionsRaw,U),...id(additionsRaw)},complete_expected_identity:F.complete_input_roles.additions,entire_result_equal:true});
const compose=new Function("return ("+raw.composer+");")(),C=result("composition",compose(parentInput,U),expectedComposition);
for(const [field,role]of [["API","candidate_API"],["profile","candidate_profile"],["fixture","candidate_fixture"]])need(C.complete_after[field]===raw[role],"complete candidate source "+field);
need(C.complete_source_checks.length===57&&C.complete_edits.length===8,"complete composition population");
const modules={};need(F.complete_module_roles.length===42,"all42 complete modules supplied");for(const m of F.complete_module_roles)modules[m.name]=raw[m.role];
const selection=JSON.parse(raw.selection),cutInput=JSON.parse(raw.source_cut_input);need(cutInput.selection.blob_sha===F.complete_input_roles.selection.blob_sha&&cutInput.plan.blob_sha===F.complete_input_roles.original_plan.blob_sha&&cutInput.parent_cut_manifest.blob_sha===F.complete_input_roles.parent_cut_manifest.blob_sha,"complete source-cut input pins");for(const p of cutInput.module_pins){const m=F.complete_module_roles.find(x=>x.name===p.name);need(!!m&&same(p,F.complete_input_roles[m.role]),"complete module route pin "+p.name);}
const cutFn=new Function("return ("+raw.source_cut_program+");")(),S=result("source_cut",cutFn({selection:raw.selection,plan:raw.original_plan,parent_cut:parentCut,modules},U,G),expectedCut);
need(S.complete_source_checks.length===5030&&S.complete_selected_functions.length===279&&S.complete_module_origins.length===42,"complete selected native source population");
const ri=JSON.parse(raw.review_input);for(const [field,role]of [["reviewer","reviewer"],["word_model","word_model"],["word_controls","word_controls"],["additions","additions"],["baseline","baseline"],["parent_binding","parent_binding"],["expected_result","expected_review"]])need(ri[field].blob_sha===F.complete_input_roles[role].blob_sha,"complete review source pin "+field);
const reviewFn=new Function("return ("+raw.reviewer+");")(),R=result("component_review",reviewFn({composition:expectedComposition,source_cut:expectedCut,word_controls:raw.word_controls,additions:raw.additions,baseline:raw.baseline},U,M),raw.expected_review);
need(R.complete_checks.length===1274&&same(R.complete_population,{cases:80,actions:1036,captures:558,grad_actions:191,same_grad_actions:83,backward_actions:91,native_refusals:8,host_refusals:38}),"complete final finite component census");
need(R.scope.native_executed===false&&R.scope.Torch_executed===false&&R.scope.consumer_integration===false&&R.scope.full_frontend_qualified===false,"all unsupported runtime qualification false");
return{schema:"heptatorch.public.tensor-main3908.sqrt-component.fresh-source-result.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",Square_publication:F.Square_publication,complete_read_roster:reads,unique_complete_source_count:reads.length,unique_complete_source_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_checks:checks,complete_generated_output_receipts:generated,source_construction_counts:{composition:57,selected_source:5030,bounded_word_controls:150,component_review:1274},complete_component_review:R,complete_bounded_word_controls:W,scope:{only_complete_frozen_SOURCE_inputs:true,Python_executed:false,native_executed:false,Torch_executed:false,original_payload_or_job_log_read:false,consumer_integration:false,full_frontend_qualified:false,refs_written:false}};
}