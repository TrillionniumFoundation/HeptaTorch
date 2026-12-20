function reviewMain3908DivisionComponent(compositionRaw,cutRaw,fixtureReviewRaw,U){
"use strict";
const checks=[],methods=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
const c=JSON.parse(compositionRaw),cut=JSON.parse(cutRaw),fr=JSON.parse(fixtureReviewRaw),old=c.complete_before,now=c.complete_after;
need(c.status==="PASS_SOURCE_COMPOSITION_ONLY"&&c.complete_parent_source_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","published Sub source-only parent");
need(c.complete_edits.length===9&&same(c.complete_edits.map(e=>e.file),["profile","API","API","API","API","API","fixture","fixture","fixture"]),"only three candidate files with exact nine edits");
for(const name of ["API","profile","fixture","baseline"]){
 let raw=old[name];for(const e of c.complete_edits.filter(e=>e.file===name)){need(same(id(raw),e.before_whole),e.label+" independently checked whole before");need(raw.slice(e.offset,e.offset+e.before.length)===e.before,e.label+" exact original location");raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);need(same(id(raw),e.after_whole),e.label+" exact whole forward");}
 need(raw===now[name],name+" whole forward comparison");for(const e of c.complete_edits.filter(e=>e.file===name).reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" inverse after at original offset");raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
 need(raw===old[name],name+" entire inverse equals immutable parent");
}
const oldProfile=JSON.parse(old.profile),profile=JSON.parse(now.profile),reverted=JSON.parse(now.profile);
delete reverted.domain.div;delete reverted.division_extension;
need(reverted.autograd_contract.ordinary_operations.at(-1)==="div"&&reverted.autograd_contract.created_node_operations.at(-1)===4,"exact append to two original operation arrays");
reverted.autograd_contract.ordinary_operations.pop();reverted.autograd_contract.created_node_operations.pop();
reverted.autograd_contract.metadata_dtype_origin=reverted.autograd_contract.metadata_dtype_origin.replace("/sub/div/gradient","/sub/gradient");
need(same(reverted,oldProfile),"every original profile field identical after stripping only explicit new fields");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"complete profile preserves source-only status");
need(profile.division_extension.actual_native_executed===false&&profile.division_extension.actual_reference_executed===false&&profile.division_extension.actual_lifecycle_qualified===false,"no inferred actual execution status");
need(profile.division_extension.Python_gradient_math===false&&profile.division_extension.new_owner_or_session_implementation===false,"no arithmetic fallback or second Owner implementation");
need(profile.division_extension.div_results_not_matmul_operands===true&&profile.division_extension.div_results_not_new_retain_grad_targets===true,"closed existing matmul and retain domains");
need(now.API.includes("_SPEC = "+JSON.stringify(id(now.profile))+"\n"),"entire new profile identity bound in API");
function functions(raw){
 const cs=Array.from(raw.matchAll(/^class ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n[\s\S]*?(?=^class |$(?![\s\S]))/gm)),rows=[];
 for(const cls of cs){const ds=Array.from(cls[0].matchAll(/^    def ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n/gm)),counts={};for(let i=0;i<ds.length;i++){const name=ds[i][1],ordinal=counts[name]??0;counts[name]=ordinal+1;rows.push({key:cls[1]+"."+name+"#"+ordinal,body:cls[0].slice(ds[i].index,i+1<ds.length?ds[i+1].index:cls[0].length)});}}
 return rows;
}
const of=functions(old.API),nf=functions(now.API),by=new Map(nf.map(x=>[x.key,x]));
for(const row of of){const after=by.get(row.key);need(!!after&&after.body===row.body,"complete existing Python method unchanged "+row.key);methods.push({key:row.key,before:id(row.body),after:id(after.body),byte_equal:true});}
const additions=nf.filter(x=>!of.some(y=>x.key===y.key));need(same(additions.map(x=>x.key),["Tensor.div#0","Tensor.__truediv__#0","Runtime._div#0"]),"only the three explicit new methods");
need(of.length===75&&nf.length===78,"complete classes include NativeError methods and both grad definitions");
const sub=by.get("Runtime._div#0").body;
const order=["self._check_open()","self._drain_locked()","self._require_tensor(left)","self._require_tensor(right)","self._exchange_locked([(2, 4, left._handle, right._handle)])","self._adopt_locked(record)","self._metadata_locked(result)","return result","except BaseException as primary:","result.close()","except BaseException as cleanup:","primary.add_note("];
let at=-1;for(const marker of order){const next=sub.indexOf(marker);need(next>at,"sub guard/acquire/read/cleanup order "+marker);at=next;}
need(sub.includes("with self._lock:")&&sub.endsWith("                raise\n\n"),"same Runtime lock and original exception rethrow");
for(const forbidden of ["float(","sum(","math.","numpy","torch","_grad_acquires =","_matmul_operand =","retain_grad","public41","struct.unpack","struct.pack"])need(!sub.includes(forbidden),"new method excludes host arithmetic or ownership override "+forbidden);
need(by.get("Tensor.div#0").body.includes("return self._live()._div(self, other)")&&by.get("Tensor.__truediv__#0").body.includes("if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.div(other)"),"method and Python operator keep distinct standard type behavior");
const fixture=JSON.parse(now.fixture),oldFixture=JSON.parse(old.fixture),added=fixture.cases.slice(56),events=fixture.cases.flatMap(c=>c.actions);
need(fixture.cases.length===64&&added.length===8&&JSON.parse(old.baseline).cases.length===8,"all original56 plus new8 and independent baseline8 retained");
need(same(fixture.cases.slice(0,56),oldFixture.cases),"all original fixture structures retained");
for(const key of Object.keys(oldFixture).filter(k=>!["cases","host_rejections"].includes(k)))need(same(fixture[key],oldFixture[key]),"whole old fixture field unchanged "+key);
need(fixture.source_profile===oldFixture.source_profile,"historical original source label preserved, extension names current native route separately");
need(fixture.host_rejections.length===32&&same(fixture.host_rejections.slice(0,26),oldFixture.host_rejections),"all original twenty-six host refusal objects retained");
const pop={cases:fixture.cases.length,actions:events.length,captures:events.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,grad_actions:events.filter(a=>a.op==="grad").length,same_grad_actions:events.filter(a=>a.op==="same_grad").length,backward_actions:events.filter(a=>a.op==="backward").length,native_refusals:events.filter(a=>a.native_status!==undefined).length,host_refusals:fixture.host_rejections.length};
need(same(pop,c.complete_population)&&same(pop,{cases:64,actions:859,captures:468,grad_actions:163,same_grad_actions:67,backward_actions:74,native_refusals:8,host_refusals:32}),"independent entire candidate population census");
need(fixture.division_extension.consumer_integration_complete===false&&fixture.division_extension.native_executed===false&&fixture.division_extension.Torch_executed===false,"fixture states incomplete consumer and actual scope");
need(!added.flatMap(c=>c.actions).some(a=>a.op==="retain_grad"||a.op==="matmul"),"no new selected graph provenance from division fixtures");
need(fr.status==="PASS_FINITE_FIXTURE_SOURCE_REVIEW_ONLY"&&fr.population.cases===8&&fr.population.actions===125&&fr.population.captures===66&&fr.population.grad_actions===25,"complete independent finite fixture source result");
need(fr.scope.not_native_interpreter===true&&fr.scope.not_Torch_oracle===true&&fr.scope.actual_owner_lifecycle===false,"fixture algebra does not impersonate runtime evidence");
const selected=new Map(cut.complete_selected_functions.map(r=>[r.name,r]));
need(cut.status==="PASS_SOURCE_IDENTITIES_AND_DIVISION_ROUTE_REVIEW_ONLY"&&cut.parent_publication===c.complete_parent_source_publication,"complete Division source cut binds published parent");
need(cut.complete_selected_functions.length===211&&cut.complete_added_functions.length===31&&cut.complete_added_module_origins.length===13&&cut.scope.HIA_modified===false&&cut.scope.whole_transitive_closure_claimed===false,"whole selected functions and explicitly bounded source scope");
for(const n of["softmin_protocol_previous_command","command_argument","scalar_previous_command_argument","f64_previous_binary","scalar_binary","divf","packf","shrjam","mulf","negf","partial_apply_node_gradient","scalar_previous_back_binary","incoming_gadd_first","incoming_gadd_second","incoming_gadd","record_body","binary_saved_bind","binary_saved_retain_one","binary_saved_release","saved_create","saved_release","node_retain","node_release","gradient_get_public","main3722retain_selected","ranknmmad3128_selected","main3692dag_ranknf32dag_selected","gradient_binding","publish_tensor","release_backward_saved","dtype_original_backward_execute"]){
 const r=selected.get(n);need(!!r&&same(id(r.body),{bytes:r.bytes,sha256:r.sha256})&&r.body.startsWith("fn "+n+"(")&&r.body.includes(" entry(")&&r.body.endsWith("end\n"),"whole actual implementation, not external declaration: "+n);
}
const body=n=>selected.get(n).body;
need(body("scalar_binary").includes('block b6(v27:u64,v28:u64)\n  v30:u64 = call(v27,v28) {"function":"divf"}'),"operation4 concrete forward fallthrough");
need(body("scalar_previous_back_binary").includes('v137:u64 = const() {"value":4}\n  v138:bool = compare.eq(v130,v137)')&&body("scalar_previous_back_binary").includes('v167:u64 = call(v139,v143,v150) {"function":"binary_backward_read"}\n  v168:u64 = call(v151,v167) {"function":"divf"}'),"kind4 left derivative exact saved denominator division");
const right='v346:u64 = call(v318,v321,v328) {"function":"binary_backward_read"}\n  v347:u64 = call(v318,v322,v329) {"function":"binary_backward_read"}\n  v348:u64 = call(v346,v347) {"function":"divf"}\n  v349:u64 = call(v348,v347) {"function":"divf"}\n  v350:u64 = call(v330,v349) {"function":"mulf"}\n  v351:u64 = call(v350) {"function":"negf"}';
need(body("scalar_previous_back_binary").includes(right),"full right derivative exact divide/divide/multiply/negate order without reassociation");
need(body("scalar_previous_back_binary").includes('v183:u64 = call(v169,v172,v179,v182) {"function":"incoming_gadd_first"}')&&body("scalar_previous_back_binary").includes('v366:u64 = call(v352,v356,v363,v365) {"function":"incoming_gadd_second"}'),"both original broadcast gradient channels");
need(body("incoming_gadd").includes('v169:u64 = call(v144,v152,v148) {"function":"put4"}')&&body("incoming_gadd").includes('v181:u64 = call(v180,v174) {"function":"addf"}'),"first gradient word stored without positive-zero normalization");
need(body("record_body").includes('v280:u64 = bit.or(v264,v265)\n  jump b29(v258,v259,v260,v261,v262,v263,v264,v265,v265,v280,v268)'),"exact kind4 saved left/right requirements");
need(selected.get("binary_saved_bind").callees.includes("binary_saved_retain_one")&&selected.get("binary_saved_retain_one").callees.includes("node_retain"),"released public divisor remains retained by original private Saved binding");
need(selected.get("release_backward_saved").callees.includes("dtype_mask_release")&&selected.get("dtype_mask_release").callees.includes("binary_saved_release")&&selected.get("binary_saved_release").callees.includes("node_release"),"same original Saved node-release chain remains complete");
need(body("ranknmmad3128_selected").includes('{"value":25}')&&body("main3692dag_ranknf32dag_selected").includes('{"value":25}')&&body("gradient_get_public").includes('retained_extended:bool = compare.gt(v5,v6)'),"rank0..4 kind4 uses original canonical91 ownership without selected-kind25 acquisition");
need(profile.division_extension.nonfinite_runtime_or_Torch_equivalence_qualified===false,"nonfinite SOURCE knowledge cannot certify actual Torch compatibility");
const specialVectors=[
[0x7fc00001,0x3f800000,0x7fc00000,"NaN operand"],[0xffc12345,0x40000000,0x7fc00000,"NaN operand"],
[0x3f800000,0x7f800001,0x7fc00000,"NaN operand"],[0x7f800000,0xff800000,0x7fc00000,"infinity divided by infinity"],
[0,0,0x7fc00000,"zero divided by zero"],[0x80000000,0x80000000,0x7fc00000,"zero divided by zero"],
[0x3f800000,0,0x7f800000,"finite divided by zero"],[0xbf800000,0,0xff800000,"finite divided by zero"],
[0x3f800000,0x80000000,0xff800000,"finite divided by zero"],[0xbf800000,0x80000000,0x7f800000,"finite divided by zero"],
[0,0x3f800000,0,"zero divided by finite"],[0x80000000,0x3f800000,0x80000000,"zero divided by finite"],
[0,0xbf800000,0x80000000,"zero divided by finite"],[0x80000000,0xbf800000,0,"zero divided by finite"],
[0x3f800000,0x7f800000,0,"finite divided by infinity"],[0xbf800000,0x7f800000,0x80000000,"finite divided by infinity"],
[0x3f800000,0xff800000,0x80000000,"finite divided by infinity"],[0xbf800000,0xff800000,0,"finite divided by infinity"],
[0x7f800000,0xc0000000,0xff800000,"infinite numerator"],[0xff800000,0xc0000000,0x7f800000,"infinite numerator"],
[0x7f800000,0,0x7f800000,"infinite numerator"],[0xff800000,0x80000000,0x7f800000,"infinite numerator"]];
function special(a,b){const sign=((a^b)&0x80000000)>>>0,x=(a&0x7fffffff)>>>0,y=(b&0x7fffffff)>>>0,inf=0x7f800000,nan=0x7fc00000;
 if(x>inf||y>inf)return["NaN operand",nan];if(x===inf)return y===inf?["infinity divided by infinity",nan]:["infinite numerator",(sign|inf)>>>0];
 if(y===inf)return["finite divided by infinity",sign];if(y===0)return x===0?["zero divided by zero",nan]:["finite divided by zero",(sign|inf)>>>0];if(x===0)return["zero divided by finite",sign];throw Error("source-only terminal-special branch expected");}
need(body("divf").includes('branch v14 b1() b2(v3,v4,v7,v9,v10)')&&body("divf").includes('v42:u64 = select(v39,v40,v41)')&&body("divf").includes('v72:u64 = select(v68,v69,v71)'),"complete special branch precedence and terminal selection pinned");
const specialResults=specialVectors.map(([a,b,word,branch],i)=>{const result=special(a,b);need(result[0]===branch&&result[1]===word,"source terminal-word branch "+i);return{input_words:[a,b].map(x=>x.toString(16).padStart(8,"0")),expected_word:word.toString(16).padStart(8,"0"),branch,source_derived_only:true,actual_native_result:null,actual_Torch_result:null};});
need(cut.original_builder_limits.objects===64&&cut.original_builder_limits.object_bytes===1048576&&cut.source_population.external_calls===32732&&32732<32768,"all original source/object/call budgets retained");
const untouched=["_grad#0","_clear_grad#0","_matmul#0","_retain_grad#0","_balance_grad_acquire_locked#0","_adopt_locked#0","_release_locked#0","_load#0","_save#0","close#0","__del__#0"];
for(const m of untouched)need(methods.some(x=>x.key==="Runtime."+m&&x.byte_equal),"entire original Runtime lifetime method "+m);
return{schema:"heptatorch.public.tensor-main3908.division-component-source-review.v1",status:"PASS_SOURCE_COMPONENT_REVIEW_ONLY",whole_composition:id(compositionRaw),whole_native_source_cut:id(cutRaw),whole_fixture_source_review:id(fixtureReviewRaw),parent_publication:c.complete_parent_source_publication,
complete_candidate_identities:{API:id(now.API),profile:id(now.profile),fixture:id(now.fixture),baseline:id(now.baseline)},
complete_existing_method_identities:methods,complete_new_methods:additions.map(r=>({key:r.key,body:r.body,...id(r.body)})),complete_population:pop,
complete_nonfinite_terminal_source_vectors:specialResults,nonfinite_backward_reference_bit_equivalence:"NOT_CLAIMED",
complete_source_checks:checks,unmodified_warning_and_getw_guards:{files_changed_in_component:false,full_integration_required:true},
execution:{Python_compiled:false,native_executed:false,Torch_executed:false,actual_lifecycle_qualified:false,consumer_integration_complete:false,full_frontend_qualified:false}};
}