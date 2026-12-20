function reviewMain3908SubtractionComponent(compositionRaw,cutRaw,fixtureReviewRaw,U){
"use strict";
const checks=[],methods=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
const c=JSON.parse(compositionRaw),cut=JSON.parse(cutRaw),fr=JSON.parse(fixtureReviewRaw),old=c.complete_before,now=c.complete_after;
need(c.status==="PASS_SOURCE_COMPOSITION_ONLY"&&c.complete_parent_source_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","published Abs source-only parent");
need(c.complete_edits.length===9&&same(c.complete_edits.map(e=>e.file),["profile","API","API","API","API","API","fixture","fixture","fixture"]),"only three candidate files with exact nine edits");
for(const name of ["API","profile","fixture","baseline"]){
 let raw=old[name];for(const e of c.complete_edits.filter(e=>e.file===name)){need(same(id(raw),e.before_whole),e.label+" independently checked whole before");need(raw.slice(e.offset,e.offset+e.before.length)===e.before,e.label+" exact original location");raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);need(same(id(raw),e.after_whole),e.label+" exact whole forward");}
 need(raw===now[name],name+" whole forward comparison");for(const e of c.complete_edits.filter(e=>e.file===name).reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" inverse after at original offset");raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
 need(raw===old[name],name+" entire inverse equals immutable parent");
}
const oldProfile=JSON.parse(old.profile),profile=JSON.parse(now.profile),reverted=JSON.parse(now.profile);
delete reverted.domain.sub;delete reverted.subtraction_extension;
need(reverted.autograd_contract.ordinary_operations.at(-1)==="sub"&&reverted.autograd_contract.created_node_operations.at(-1)===2,"exact append to two original operation arrays");
reverted.autograd_contract.ordinary_operations.pop();reverted.autograd_contract.created_node_operations.pop();
reverted.autograd_contract.metadata_dtype_origin=reverted.autograd_contract.metadata_dtype_origin.replace("/abs/sub/gradient","/abs/gradient");
need(same(reverted,oldProfile),"every original profile field identical after stripping only explicit new fields");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"complete profile preserves source-only status");
need(profile.subtraction_extension.actual_native_executed===false&&profile.subtraction_extension.actual_reference_executed===false&&profile.subtraction_extension.actual_lifecycle_qualified===false,"no inferred actual execution status");
need(profile.subtraction_extension.Python_gradient_math===false&&profile.subtraction_extension.new_owner_or_session_implementation===false,"no arithmetic fallback or second Owner implementation");
need(profile.subtraction_extension.sub_results_not_matmul_operands===true&&profile.subtraction_extension.sub_results_not_new_retain_grad_targets===true,"closed existing matmul and retain domains");
need(now.API.includes("_SPEC = "+JSON.stringify(id(now.profile))+"\n"),"entire new profile identity bound in API");
function functions(raw){
 const cs=Array.from(raw.matchAll(/^class ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n[\s\S]*?(?=^class |$(?![\s\S]))/gm)),rows=[];
 for(const cls of cs){const ds=Array.from(cls[0].matchAll(/^    def ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n/gm)),counts={};for(let i=0;i<ds.length;i++){const name=ds[i][1],ordinal=counts[name]??0;counts[name]=ordinal+1;rows.push({key:cls[1]+"."+name+"#"+ordinal,body:cls[0].slice(ds[i].index,i+1<ds.length?ds[i+1].index:cls[0].length)});}}
 return rows;
}
const of=functions(old.API),nf=functions(now.API),by=new Map(nf.map(x=>[x.key,x]));
for(const row of of){const after=by.get(row.key);need(!!after&&after.body===row.body,"complete existing Python method unchanged "+row.key);methods.push({key:row.key,before:id(row.body),after:id(after.body),byte_equal:true});}
const additions=nf.filter(x=>!of.some(y=>x.key===y.key));need(same(additions.map(x=>x.key),["Tensor.sub#0","Tensor.__sub__#0","Runtime._sub#0"]),"only the three explicit new methods");
need(of.length===72&&nf.length===75,"complete classes include NativeError methods and both grad definitions");
const sub=by.get("Runtime._sub#0").body;
const order=["self._check_open()","self._drain_locked()","self._require_tensor(left)","self._require_tensor(right)","self._exchange_locked([(2, 2, left._handle, right._handle)])","self._adopt_locked(record)","self._metadata_locked(result)","return result","except BaseException as primary:","result.close()","except BaseException as cleanup:","primary.add_note("];
let at=-1;for(const marker of order){const next=sub.indexOf(marker);need(next>at,"sub guard/acquire/read/cleanup order "+marker);at=next;}
need(sub.includes("with self._lock:")&&sub.endsWith("                raise\n\n"),"same Runtime lock and original exception rethrow");
for(const forbidden of ["float(","sum(","math.","numpy","torch","_grad_acquires =","_matmul_operand =","retain_grad","public41","struct.unpack","struct.pack"])need(!sub.includes(forbidden),"new method excludes host arithmetic or ownership override "+forbidden);
need(by.get("Tensor.sub#0").body.includes("return self._live()._sub(self, other)")&&by.get("Tensor.__sub__#0").body.includes("if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.sub(other)"),"method and Python operator keep distinct standard type behavior");
const fixture=JSON.parse(now.fixture),oldFixture=JSON.parse(old.fixture),added=fixture.cases.slice(48),events=fixture.cases.flatMap(c=>c.actions);
need(fixture.cases.length===56&&added.length===8&&JSON.parse(old.baseline).cases.length===8,"all original48 plus new8 and independent baseline8 retained");
need(same(fixture.cases.slice(0,48),oldFixture.cases),"all original fixture structures retained");
for(const key of Object.keys(oldFixture).filter(k=>!["cases","host_rejections"].includes(k)))need(same(fixture[key],oldFixture[key]),"whole old fixture field unchanged "+key);
need(fixture.source_profile===oldFixture.source_profile,"historical original source label preserved, extension names current native route separately");
need(fixture.host_rejections.length===26&&same(fixture.host_rejections.slice(0,20),oldFixture.host_rejections),"all original twenty host refusal objects retained");
const pop={cases:fixture.cases.length,actions:events.length,captures:events.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,grad_actions:events.filter(a=>a.op==="grad").length,same_grad_actions:events.filter(a=>a.op==="same_grad").length,backward_actions:events.filter(a=>a.op==="backward").length,native_refusals:events.filter(a=>a.native_status!==undefined).length,host_refusals:fixture.host_rejections.length};
need(same(pop,c.complete_population)&&same(pop,{cases:56,actions:734,captures:402,grad_actions:138,same_grad_actions:54,backward_actions:65,native_refusals:7,host_refusals:26}),"independent entire candidate population census");
need(fixture.subtraction_extension.consumer_integration_complete===false&&fixture.subtraction_extension.native_executed===false&&fixture.subtraction_extension.Torch_executed===false,"fixture states incomplete consumer and actual scope");
need(!added.flatMap(c=>c.actions).some(a=>a.op==="retain_grad"||a.op==="matmul"),"no new selected graph provenance from subtraction fixtures");
need(fr.status==="PASS_FINITE_FIXTURE_SOURCE_REVIEW_ONLY"&&fr.population.cases===8&&fr.population.actions===126&&fr.population.captures===68&&fr.population.grad_actions===25,"complete independent finite fixture source result");
need(fr.scope.not_native_interpreter===true&&fr.scope.not_Torch_oracle===true&&fr.scope.actual_owner_lifecycle===false,"fixture algebra does not impersonate runtime evidence");
const selected=new Map(cut.complete_selected_functions.map(r=>[r.name,r]));
need(cut.status==="PASS_SOURCE_IDENTITIES_AND_CALL_EDGES_ONLY"&&cut.parent_publication===c.complete_parent_source_publication,"source cut binds real parent");
need(cut.complete_selected_functions.length===180&&cut.complete_module_origins.length===34&&cut.scope.HIA_modified===false&&cut.scope.whole_transitive_closure_claimed===false,"complete selected native source and explicit remaining boundary");
for(const n of ["softmin_protocol_previous_command","command_argument","scalar_previous_command_argument","f64_previous_binary","scalar_binary","subf","addf","partial_apply_node_gradient","scalar_previous_back_binary","incoming_gadd_first","incoming_gadd_second","incoming_gadd","record_body","history_original_record","node_retain","node_release","gradient_get_public","main3722retain_selected","ranknmmad3128_selected","main3692dag_ranknf32dag_selected","gradient_binding","publish_tensor"]){const r=selected.get(n);need(!!r&&same(id(r.body),{bytes:r.bytes,sha256:r.sha256}),"whole actual route body "+n);}
const body=n=>selected.get(n).body;
need(body("scalar_binary").includes('v12:u64 = const() {"value":2}\n  v13:bool = compare.eq(v8,v12)\n  branch v13 b3(v9,v10)')&&body("scalar_binary").includes('v20:u64 = call(v15,v16) {"function":"subf"}'),"operation2 concrete forward branch");
need(body("subf").includes('v3:u64 = bit.xor(v1,v2)\n  v4:u64 = call(v0,v3) {"function":"addf"}'),"subf right operand sign inversion precedes native addf");
need(body("scalar_previous_back_binary").includes('v225:u64 = const() {"value":2}\n  v226:bool = compare.eq(v206,v225)')&&body("scalar_previous_back_binary").includes('v255:u64 = call(v239) {"function":"negf"}')&&body("scalar_previous_back_binary").includes('v366:u64 = call(v352,v356,v363,v365) {"function":"incoming_gadd_second"}'),"graphkind2 right derivative negation goes to second broadcast channel");
need(body("scalar_previous_back_binary").includes('v183:u64 = call(v169,v172,v179,v182) {"function":"incoming_gadd_first"}'),"first native broadcast gradient channel remains complete");
need(body("incoming_gadd").includes('branch v143 b13(v117,v121,v125,v138) b15(v117,v121,v125)')&&body("incoming_gadd").includes('v169:u64 = call(v144,v152,v148) {"function":"put4"}')&&body("incoming_gadd").includes('v181:u64 = call(v180,v174) {"function":"addf"}'),"first gradient presence stores the signed input word and later contributions accumulate");
need(body("ranknmmad3128_selected").includes('v8:u64 = const() {"value":25}')&&body("main3692dag_ranknf32dag_selected").includes('{"value":25}')&&body("gradient_get_public").includes('retained_extended:bool = compare.gt(v5,v6)'),"low-rank kind2 has no selected kind25 getter qualification");
need(cut.original_builder_limits.objects===64&&cut.original_builder_limits.object_bytes===1048576&&cut.source_population.external_calls===32732,"unchanged source budgets and native call count");
const untouched=["_grad#0","_clear_grad#0","_matmul#0","_retain_grad#0","_balance_grad_acquire_locked#0","_adopt_locked#0","_release_locked#0","_load#0","_save#0","close#0","__del__#0"];
for(const m of untouched)need(methods.some(x=>x.key==="Runtime."+m&&x.byte_equal),"existing complete Runtime ownership function "+m);
return{schema:"heptatorch.public.tensor-main3908.subtraction-component-source-review.v1",status:"PASS_SOURCE_COMPONENT_REVIEW_ONLY",whole_composition:id(compositionRaw),whole_native_source_cut:id(cutRaw),whole_fixture_source_review:id(fixtureReviewRaw),parent_publication:c.complete_parent_source_publication,complete_candidate_identities:{API:id(now.API),profile:id(now.profile),fixture:id(now.fixture),baseline:id(now.baseline)},complete_existing_method_identities:methods,complete_new_methods:additions.map(r=>({key:r.key,body:r.body,...id(r.body)})),complete_population:pop,complete_source_checks:checks,unmodified_warning_and_getw_guards:{files_changed_in_component:false,full_integration_required:true},execution:{Python_compiled:false,native_executed:false,Torch_executed:false,actual_lifecycle_qualified:false,consumer_integration_complete:false,full_frontend_qualified:false}};
}
