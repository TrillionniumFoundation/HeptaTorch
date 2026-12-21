async function reviewMseSharedParameterFinite(input,U,G,readWhole){
 const checks=[],raws={},reads=[],cuts=[];
 const need=(v,label)=>{if(!v)throw Error("shared finite SOURCE peer: "+label);checks.push(label);};
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 need(input.schema==="heptatorch.f64-mse.shared-parameter-finite-peer-input.v1"&&input.source_only===true,"fixed SOURCE input");
 for(const row of input.rows){const raw=await readWhole(row.pin),got=identity(raw);need(got.blob_sha===row.pin.blob_sha&&got.bytes===row.pin.bytes&&got.sha256===row.pin.sha256,"whole identity "+row.role);need(!Object.prototype.hasOwnProperty.call(raws,row.role),"unique role "+row.role);raws[row.role]=raw;reads.push({role:row.role,pin:row.pin,complete_identity:got});}
 need(reads.length===16,"sixteen finite complete dependencies");
 function py(role,owner,name){const raw=raws[role];let lo=0,hi=raw.length;const indent=owner?"    ":"";if(owner){const m=new RegExp("^class "+owner+"(?:\\(|:)","m").exec(raw);need(!!m,"class "+owner);lo=m.index;const next=/^(?:class |def )/gm;next.lastIndex=lo+1;const z=next.exec(raw);if(z)hi=z.index;}const m=new RegExp("^"+indent+"def "+name+"\\(","m").exec(raw.slice(lo,hi));need(!!m,"complete definition "+role+"/"+(owner||"module")+"."+name);const start=lo+m.index,lines=raw.slice(start,hi).split("\n");let end=start+lines[0].length+1;for(let i=1;i<lines.length;i++){const line=lines[i];if(line.trim()&&!line.startsWith("#")){const spaces=(line.match(/^ */)||[""])[0].length;if(spaces<indent.length||(spaces===indent.length&&(/^(?:def |class |@)/.test(line.slice(spaces)))))break;}end+=line.length+1;}end=Math.min(end,hi);const body=raw.slice(start,end);cuts.push({role,owner:owner||null,name,start,end,identity:identity(body),complete_body:body});return body;}
 function hia(name){const raw=raws.hia_component,ms=[...raw.matchAll(/^fn (\w+)\(/gm)],i=ms.findIndex(x=>x[1]===name);need(i>=0,"complete HIA "+name);const start=ms[i].index,end=i+1<ms.length?ms[i+1].index:raw.length,body=raw.slice(start,end);cuts.push({role:"hia_component",name,start,end,identity:identity(body),complete_body:body});return body;}
 const old=raws.program_original,now=raws.program_final,d=JSON.parse(raws.derivation);
 need(d.complete_before===old&&d.complete_after===now&&d.edits.length===2,"two complete replacement blocks");
 let value=old;for(const [i,e] of d.edits.entries()){need(value.split(e.before).length===2,"unique before "+i);value=value.replace(e.before,e.after);}need(value===now,"complete forward exact");
 for(const [i,e] of [...d.edits].reverse().entries()){need(value.split(e.after).length===2,"unique inverse "+i);value=value.replace(e.after,e.before);}need(value===old,"complete inverse exact");
 const oldRun=py("program_original",null,"_run"),run=py("program_final",null,"_run"),collect=py("program_final",null,"_collect");
 need(old.slice(0,old.indexOf("\ndef _run("))===now.slice(0,now.indexOf("\ndef _run(")),"Native/Torch classes and all prior helpers unchanged");
 need(old.slice(old.indexOf("\ndef collect_native_shared_linear"))===now.slice(now.indexOf("\ndef collect_native_shared_linear")),"native/reference entrypoints unchanged");
 const calls=b=>[...b.matchAll(/(?:backend\.(?:default|parameter|optimizer|tensor|observe|linear|mse|grad|state)|optimizer\.(?:zero_grad|step)|(?:left|right)\.retain_grad|loss\.backward)\([^()]*\)/g)].map(x=>x[0]);
 const beforeCalls=calls(oldRun),afterCalls=calls(run);need(JSON.stringify(beforeCalls)===JSON.stringify(afterCalls),"numerical and observation call order exact");
 need(run.includes('weight,bias=backend.parameter(case["weight"]),backend.parameter(case["bias"])')&&run.indexOf("weight,bias=")<run.indexOf("for ordinal,step"),"one weight and bias before both iterations");
 need(run.includes("left=backend.linear(left_input,weight,bias)")&&run.includes("right=backend.linear(right_input,weight,bias)"),"both Linear calls share exact Parameter variables");
 need(run.includes('_need(left is not right,')&&run.includes("left.retain_grad()")&&run.includes("right.retain_grad()"),"distinct nonleaf parents and both retained gradients");
 need(collect.indexOf("secondary=[],progress={}")<collect.indexOf('result=_run(backend,population,retained["progress"])'),"caller owns progress before _run");
 need(run.indexOf("completed_steps=steps,current_step=None")<run.indexOf("before_default=backend.default()"),"steps retained before fallible execution");
 need(run.indexOf('progress.update(phase="STEP_IN_PROGRESS",current_step=current)')<run.indexOf("optimizer.zero_grad("),"current row retained before each step");
 need(run.includes("complete_row_so_far=row")&&run.includes('row["shared_weight_gradient"]=backend.grad(weight)')&&run.includes('row["shared_bias_gradient"]=backend.grad(bias)'),"returned gradient observations immediately retained");
 need(run.indexOf('current["phase"]="BEFORE_OPTIMIZER_STEP"')<run.indexOf("optimizer.step()")&&run.indexOf("optimizer.step()")<run.indexOf('current.update(optimizer_step_returned=True'),"step return marker follows actual return");
 need(run.indexOf('row["optimizer_state_after"]["bias"]')<run.indexOf("steps.append(row)")&&run.indexOf("steps.append(row)")<run.indexOf('progress["current_step"]=None'),"complete state readback before completed-step append");
 need(collect.includes("primary=error")&&collect.includes("backend.close(primary)")&&collect.includes("raise primary.with_traceback(primary.__traceback__)"),"original primary retained through cleanup");
 need(collect.includes('retained["secondary"].append(_capture_error(cleanup))')&&collect.includes("if primary is None:"),"secondary cleanup separated from original primary");
 const parameter=py("nn","Parameter","__init__"),into=py("runtime","Runtime","_parameter_into"),linear=py("runtime","Runtime","linear");
 need(parameter.includes("data._live()._parameter_into(self, data, requires_grad)"),"actual Parameter delegates to native construction");
 need(into.includes("(19, data._handle)")&&into.includes("(90, self._wire.reference(1), int(requires_grad))"),"detach and requires_grad one Owner frame");
 for(const key of ["storage","version_handle","version","shape","strides"])need(into.includes('"'+key+'"'),"native Parameter preserves "+key);
 need(into.includes("all(after[key] == before[key] for key in unchanged)")&&into.includes('after["is_leaf"]'),"actual shared Storage/Version and leaf postconditions");
 need(linear.includes("(15, value._handle, weight._handle,")&&linear.includes("0 if bias is None else bias._handle"),"same original handles reach Linear command");
 const initialize=py("optimizer","_OwnedOptimizer","_initialize"),step=py("optimizer","_OwnedOptimizer","step"),zero=py("optimizer","_OwnedOptimizer","zero_grad");
 need(initialize.includes("self._runtime, self._backend = runtime, Backend(runtime)")&&initialize.includes("self.param_groups = groups"),"optimizer uses original Runtime/group references");
 need(step.includes("self._last_step = progress")&&step.includes('progress["status"] = "FAILED"'),"optimizer retains its own group progress");
 need(step.includes("(72, self._handles[index])")&&zero.includes("(73, handle, int(set_to_none))"),"original native step/zero-grad operations");
 const sharedReader=py("shared_reader",null,"compare_shared_linear"),projection=py("original_reader",null,"_projection");
 need(sharedReader.includes('for side,native in (("a",cold_a),("b",cold_b)):')&&sharedReader.includes("shared_reference_cases=1,native_per_cold=1,comparisons=2"),"separate one-case two-cold comparisons");
 need(sharedReader.includes("complete_actual=left,complete_expected=right")&&sharedReader.includes("passed=left==right"),"complete projected observations exact comparison");
 need(projection.includes('omitted={"complete_native_metadata","native_default_before","native_default_after"}'),"original projection drops only native-specific fields");
 need(sharedReader.includes('["step"]["dtype"]=="torch.float32"')&&sharedReader.includes('["step"]["shape"]==[]'),"both optimizer states use scalar F32 step");
 const population=JSON.parse(raws.fixture),c=population.cases[0];
 need(population.case_count===1&&population.cases.length===1&&c.steps.length===2,"one fixed separate two-step case");
 need(JSON.stringify(population.original_fixed21_population)===JSON.stringify(identity(raws.original21)),"original21 complete identity retained");
 need(c.same_weight_object_both_branches&&c.same_bias_object_both_branches&&c.old21_population_replaced===false,"explicit sharing and population separation");
 need(!run.includes("copy_")&&!run.includes("expected_status")&&!run.includes("detach()"),"shared case has no Saved-mutation refusal");
 const back=hia("mse_f64_v1_backward"),mark=hia("mse_f64_v1_mark"),check=hia("mse_f64_v1_check");
 need(back.indexOf('"function":"mse_f64_v1_mark"')<back.indexOf('"function":"f64ad_seed"')&&back.indexOf('"function":"f64ad_seed"')<back.indexOf('"function":"mse_f64_v1_deposit"'),"full mark/check before gradient seed/deposit");
 need(back.includes("branch v41 seed_make(")&&back.includes("zero()"),"failed mark cannot enter seed path");
 need(mark.includes('"function":"mse_f64_v1_check"')&&mark.includes("branch v17 edges(")&&mark.includes("zero()"),"reachable node checks before mark success");
 need(check.includes('"function":"graph_saved_check"')&&check.includes("branch v38 mse_right(")&&check.includes('"function":"linear_f64_bias_preflight"'),"two Saved entries and Linear ancestor preflight explicit");
 function f64(word){const a=new Uint8Array(8);for(let i=0;i<8;i++)a[i]=parseInt(word.slice(2*i,2*i+2),16);return new DataView(a.buffer).getFloat64(0,false);}
 const w=c.weight.words.map(f64),b=c.bias.words.map(f64),x=c.steps[0].left.words.map(f64),y=c.steps[0].right.words.map(f64);
 const lin=z=>[z[0]*w[0]+z[1]*w[1]+b[0],z[0]*w[2]+z[1]*w[3]+b[1],z[2]*w[0]+z[3]*w[1]+b[0],z[2]*w[2]+z[3]*w[3]+b[1]],l=lin(x),r=lin(y),gl=l.map((v,i)=>.5*(v-r[i])),gr=gl.map(v=>-v);
 const wg=(g,z)=>[g[0]*z[0]+g[2]*z[2],g[0]*z[1]+g[2]*z[3],g[1]*z[0]+g[3]*z[2],g[1]*z[1]+g[3]*z[3]],wl=wg(gl,x),wr=wg(gr,y),ws=wl.map((v,i)=>v+wr[i]);
 const bl=[gl[0]+gl[2],gl[1]+gl[3]],br=[gr[0]+gr[2],gr[1]+gr[3]],bs=bl.map((v,i)=>v+br[i]);
 need(JSON.stringify(ws)!==JSON.stringify(wl)&&JSON.stringify(ws)!==JSON.stringify(wr),"dyadic first step detects either omitted weight branch");
 need(bl.every(v=>v!==0)&&br.every(v=>v!==0)&&bs.every(v=>v===0),"dyadic bias contributions nonzero and cancel");
 const diagnostic={classification:"NON_NATIVE_JS_PRIMITIVE_DYADIC_FIRST_STEP_DISCRIMINATION_ONLY",actual_Torch:false,actual_native:false,left_prediction:l,right_prediction:r,left_upstream:gl,right_upstream:gr,weight_left:wl,weight_right:wr,weight_sum:ws,bias_left:bl,bias_right:br,bias_sum:bs};
 return JSON.stringify({schema:"heptatorch.f64-mse.shared-parameter-finite-peer-result.v1",status:"PASS_FINITE_SOURCE_REVIEW_WITH_ORIGINAL_CAPTURE_DEFECT_CORRECTED",source_only:true,complete_reads:reads,checks,counts:{SOURCE_checks:checks.length,whole_dependencies:reads.length,whole_bytes:reads.reduce((n,x)=>n+x.pin.bytes,0),new_shared_reference_cases:1,new_shared_two_cold_comparisons:2,original15_two_cold_comparisons:30,original_reference_only_cases:6},complete_functions:cuts,complete_numerical_call_sequence_before:beforeCalls,complete_numerical_call_sequence_after:afterCalls,complete_first_step_NON_NATIVE_diagnostic:diagnostic,original_finding:input.rows.find(x=>x.role==="original_retention_finding").pin,accepted_successor:input.explicit_overlay,conclusions:[
 "One weight and one bias Parameter are passed unchanged to two functional Linear calls. Actual Parameter construction binds shared Storage/Version and one Runtime/Owner.",
 "Both nonleaf/input gradients, shared leaf gradients, parameters and optimizer states are observed around both steps.",
 "The first-step dyadic diagnostic distinguishes loss of either contribution. It is not Torch/native, a reduction oracle or full AdamW execution.",
 "Repaired caller-owned progress preserves completed steps and already-returned current observations after later failure. The optimizer-return marker does not claim rollback for a raised call.",
 "Two exact addendum comparisons remain separate from original15/two-cold30 and original21/six-reference-only populations.",
 "SOURCE Saved checks precede seed/deposit. Temporary allocation/mark writes precede refusal; actual Owner rollback and absence of internal gradient writes are unqualified.",
 "The test uses functional Linear operations, not nn.Module registration/traversal deduplication.",
 "There is no additional shared-nonleaf Saved mutation/refusal case. Existing Saved cases, fixed reference profile and process/source/image admission remain separate."
 ],actual_CPython:false,actual_native:false,actual_Torch:false,actual_Owner:false,new_numeric_qualification:false,installed_image:false,old_author_suites_reexecuted:false,whole64_graph_or_SSA_reexecuted:false},null,2)+"\n";
}
