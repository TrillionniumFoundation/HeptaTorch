"use strict";
function deriveArgReduceQualification(I,B,H){
 let checked=0;const checks=[],reads=[];
 function need(x,m){if(!x)throw Error(m);checked++;checks.push(m);}
 function stable(v){if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";return JSON.stringify(v);}
 function eq(a,b){return stable(a)===stable(b);}
 function whole(pin){const s=B[pin.blob_sha];need(typeof s==="string","whole source "+pin.path);const p=H.identity(s);need(["blob_sha","bytes","sha256"].every(k=>p[k]===pin[k]),"complete identities "+pin.path);reads.push(pin);return s;}
 const enc=v=>JSON.stringify(v,null,2)+"\n";
 need(I.schema==="heptatorch.public.arg-reduce.qualification-construction-input.v1","fixed schema");
 const beforeFixtureRaw=whole(I.donor_fixture),before=JSON.parse(beforeFixtureRaw),beforeWorkflow=whole(I.donor_workflow);
 need(enc(before)===beforeFixtureRaw,"original fixture serialization");
 const plan=JSON.parse(whole(I.plan)),suiteRaw=whole(I.suite),runnerRaw=whole(I.driver),runnerProof=JSON.parse(whole(I.runner_proof)),adapterRaw=whole(I.native_adapter),adapterProof=JSON.parse(whole(I.native_adapter_proof));
 whole(I.candidate);const component=JSON.parse(whole(I.component)),sourceRaw=whole(I.source_controls);
 need(plan.schema==="heptatorch.public-arg-reduce.actual-cases.v1"&&plan.paired_cases.length===164&&plan.native_only_controls.length===4&&plan.native_empty_owner_proofs_per_cold_execution===5,"final 164/4/5 plan");
 need(new Set(plan.paired_cases.map(r=>r.name)).size===164&&new Set(plan.native_only_controls).size===4,"unique actual plan names");
 need(runnerProof.complete_after===runnerRaw&&eq(runnerProof.output,I.driver)&&eq(runnerProof.population,{paired:164,native_controls:4,empty_per_cold:5,source_controls:46}),"actual runner and finite populations");
 need(runnerProof.complete_fixed_read_callbacks.some(p=>eq(p,I.plan)),"current plan in runner derivation");
 need(adapterProof.complete_after===adapterRaw&&eq(adapterProof.after,I.native_adapter)&&eq(adapterProof.plan,I.plan)&&adapterProof.native_empty_owner_proofs_per_cold_execution===5,"actual adapter and current plan");
 need(eq(component.before,before.runtime_base)&&eq(component.after,I.candidate)&&eq(component.source_contract,before.source_contract),"whole canonical parent and isolated component");
 need(/^def run_suite\(api,\s*plan\):/m.test(suiteRaw)&&suiteRaw.includes("heptatorch.public-arg-reduce.actual-suite.v1")&&suiteRaw.includes("PASS_ACTUAL_PUBLIC_ARG_REDUCTIONS_ONLY"),"actual suite entry and verdict");
 need(sourceRaw.includes("heptatorch.public.arg-reduce.source-controls.v1")&&sourceRaw.includes("actual_selected_source_methods_executed")&&sourceRaw.includes("original_runtime_helpers_preserved_verbatim"),"actual SOURCE46 interface");
 need(runnerRaw.includes('component["before"]'),"actual package-copy component before field");
 need(/^[0-9a-f]{40}$/.test(I.baseline_commit),"fixed actual baseline commit");
 need(I.fixture_output_path==="continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json"&&I.workflow_output_path===".github/workflows/hia-public-tensor-arg-reduce-native.yml","isolated outputs");
 const after=JSON.parse(beforeFixtureRaw),jsonEdits=[];
 function set(key,value){const existed=Object.hasOwn(after,key),old=after[key];if(existed&&eq(old,value))return;jsonEdits.push({key,before_exists:existed,before:existed?old:null,after_exists:true,after:value});after[key]=value;}
 function del(key){need(Object.hasOwn(after,key),"old fixture field "+key);jsonEdits.push({key,before_exists:true,before:after[key],after_exists:false,after:null});delete after[key];}
 set("schema","heptatorch.public-arg-reduce.actual-fixture.v1");set("baseline_commit",I.baseline_commit);
 set("programs",{driver:I.driver,native_adapter:I.native_adapter,suite:I.suite,source_controls:I.source_controls});
 set("candidate",I.candidate);set("component",I.component);set("plan",I.plan);
 set("paired_cases",164);set("native_only_controls",4);set("full_comparisons_planned",328);set("complete_empty_Owner_proofs_planned",10);set("empty_owner_proofs_per_cold_execution",5);
 set("candidate_Tensor_methods_changed",["argmin","argmax"]);set("candidate_Runtime_methods_changed",["_arg_reduce"]);
 del("dimensioned_sum_SOURCE_controls_planned");set("arg_reduce_SOURCE_controls_planned",46);
 const pairs=[[before.programs.driver,I.driver],[before.programs.native_adapter,I.native_adapter],[before.programs.suite,I.suite],[before.programs.source_controls,I.source_controls],[before.candidate,I.candidate],[before.component,I.component],[before.plan,I.plan]];
 const replacement=new Map(pairs.map(([a,b])=>[a.path,{before:a,after:b}]));
 const files=before.files.map(pin=>{const n=replacement.get(pin.path);if(!n)return pin;need(eq(n.before,pin),"original role pin "+pin.path);return n.after;}).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(files.length===before.files.length&&new Set(files.map(p=>p.path)).size===files.length,"complete unique file population preserved");
 for(const [,p]of pairs)need(files.some(x=>eq(x,p)),"actual new complete input "+p.path);
 set("files",files);
 need(after.per_child_timeout_seconds===600&&after.original_supervisor_unchanged&&after.original_private_helper_unchanged&&after.private_boundary_version===2,"original supervisor and private boundary preserved");
 for(const k of ["runtime_base","source_spec","public_contract","native_contract","source_contract","values_source","original_roles","private_boundary","original_journal","native_observer","fixed_reference"])need(eq(after[k],before[k]),"whole original dependency "+k);
 const fixtureRaw=enc(after),fixturePin={path:I.fixture_output_path,...H.identity(fixtureRaw)},undone=JSON.parse(fixtureRaw);
 for(const e of [...jsonEdits].reverse()){need(Object.hasOwn(undone,e.key)===e.after_exists&&(!e.after_exists||eq(undone[e.key],e.after)),"fixture inverse "+e.key);if(e.before_exists)undone[e.key]=e.before;else delete undone[e.key];}
 need(eq(Object.keys(undone).sort(),Object.keys(before).sort()),"original fixture key set");
 const ordered={};for(const k of Object.keys(before))ordered[k]=undone[k];
 need(enc(ordered)===beforeFixtureRaw,"whole original fixture inverse exact bytes/order");

 let w=beforeWorkflow;const literalEdits=[];
 function occurrences(raw,value){let n=0,at=0;while((at=raw.indexOf(value,at))>=0){n++;at+=value.length;}return n;}
 function byteIndex(raw,offset){if(offset<=raw.length&&H.utf8(raw.slice(0,offset)).length===offset)return offset;let at=0,n=0;for(const ch of raw){if(n===offset)return at;const size=H.utf8(ch).length;if(n+size>offset)throw Error("nonintegral UTF8 edit boundary");n+=size;at+=ch.length;}if(n!==offset)throw Error("incomplete UTF8 edit boundary");return at;}
 function change(at,old,next,label){need(old.length>0&&old!==next&&w.slice(at,at+old.length)===old,"exact workflow source "+label);literalEdits.push({label,offset_in_current_before_bytes:H.utf8(w.slice(0,at)).length,before:old,after:next});w=w.slice(0,at)+next+w.slice(at+old.length);}
 function one(old,next,label){need(occurrences(w,old)===1,"unique workflow source "+label);change(w.indexOf(old),old,next,label);}
 function all(old,next,label){const count=occurrences(w,old);need(count>0,"existing workflow source "+label);for(let i=0;i<count;i++)change(w.indexOf(old),old,next,label+" #"+(i+1));need(!w.includes(old),"no residual workflow source "+label);}
 const triggerPaths=[...new Set([I.workflow_output_path,fixturePin.path,...files.map(p=>p.path)])].sort();
 need(triggerPaths.length===files.length+2&&files.length===38,"38 actual runtime files and two workflow entries");
 const pathsStart=w.indexOf("    paths:\n"),pathsEnd=w.indexOf("  workflow_dispatch:",pathsStart);
 need(pathsStart>=0&&pathsEnd>pathsStart,"original workflow exact trigger block");
 change(pathsStart,w.slice(pathsStart,pathsEnd),"    paths:\n"+triggerPaths.map(p=>"      - "+p+"\n").join(""),"complete exact runtime trigger paths");
 all("public_tensor_f32_dim_sum_v1","public_tensor_arg_reduce_v1","isolated source prefix");
 all("run_dim_sum.py","run_arg_reduce.py","actual driver filename");
 all("hia-public-f32-dim-sum","hia-public-arg-reduce","unique execution/archive/concurrency scope");
 all("public-f32-dim-sum-actual","public-arg-reduce-actual","own complete artifact name");
 all("DIM_SUM_SCOPE","ARG_REDUCE_SCOPE","actual child scope environment");
 all("dim_sum_source","arg_reduce_source","SOURCE step identifier");
 all("dim_sum_actual","arg_reduce_actual","native step identifier");
 one("Compile the isolated sum candidate and run its23 SOURCE controls and original process caller before building","Compile the isolated argmin and argmax candidate and run its46 SOURCE controls and original process caller before building","early SOURCE46 step name");
 one("Execute all54 sum cases through two original native Owners and fixed Torch","Execute all164 argmin and argmax cases through two original native Owners and fixed Torch","actual 164 step name");
 one("Archive all sum inputs and actual outputs with original complete PAX readback","Archive all argmin and argmax inputs and actual outputs with original complete PAX readback","complete original PAX step name");
 all(I.donor_fixture.sha256,fixturePin.sha256,"whole actual fixture SHA256");
 all(before.programs.driver.sha256,I.driver.sha256,"whole actual driver SHA256");
 one("len(interface_fixture_raw) == "+I.donor_fixture.bytes,"len(interface_fixture_raw) == "+fixturePin.bytes,"archive whole fixture byte count");
 one("PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_54X2","PASS_ISOLATED_ARG_REDUCTIONS_NATIVE_AND_FIXED_TORCH_164X2","actual collector verdict");
 one('len(report["complete_comparisons"])==108','len(report["complete_comparisons"])==328',"complete paired comparison population");
 one('report["native_only_controls_passed"]==4 and report["complete_original_empty_Owner_proofs"]==6','report["native_only_controls_passed"]==8 and report["complete_original_empty_Owner_proofs"]==10',"actual native control and empty Owner populations");
 one("actual_finite_comparisons=108","actual_finite_comparisons=328","console actual comparison population");
 one("all447 original fixed sources and the complete isolated F32 dimensioned sum fixture, source copy and actual outputs","all447 original fixed sources and the complete isolated argmin/argmax fixture, source copy and actual outputs","complete archive source scope");
 for(const old of [I.donor_fixture.sha256,before.programs.driver.sha256,"public_tensor_f32_dim_sum_v1","DIM_SUM_SCOPE","dim_sum_source","dim_sum_actual"])need(!w.includes(old),"no stale workflow identity "+old);
 function steps(raw){const found=[...raw.matchAll(/^      - name: (.+)$/gm)];return found.map((m,i)=>({name:m[1],raw:raw.slice(m.index,i+1<found.length?found[i+1].index:raw.length)}));}
 const oldSteps=steps(beforeWorkflow),newSteps=steps(w),changedStepIndices=[6,46,47,49],unchangedStepIndices=[];
 need(oldSteps.length===50&&newSteps.length===50,"complete original 50 step population");
 for(let i=0;i<50;i++){if(changedStepIndices.includes(i)){need(oldSteps[i].raw!==newSteps[i].raw,"scoped changed workflow step "+i);}else{need(oldSteps[i].raw===newSteps[i].raw,"entire original workflow step preserved "+i);unchangedStepIndices.push(i);}}
 need(unchangedStepIndices.length===46,"46 complete original steps unchanged");
 need(w.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"original strict activation display name");
 need(w.includes("\n  native:\n")&&w.includes("timeout-minutes: 360")&&w.includes("cancel-in-progress: false"),"original job and execution limits");
 need(w.includes("if: always() && steps.public_installation.outcome == 'success' && steps.arg_reduce_source.outcome == 'success'"),"actual original package and source preconditions");
 need(newSteps[47].raw.includes("if: always()")&&newSteps[49].raw.includes("if: always()"),"whole original archive and upload on failure");
 let inverse=w;
 for(const e of [...literalEdits].reverse()){const at=byteIndex(inverse,e.offset_in_current_before_bytes);need(inverse.slice(at,at+e.after.length)===e.after,"exact reverse workflow "+e.label);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
 need(inverse===beforeWorkflow,"whole original workflow inverse exact bytes");
 const workflowPin={path:I.workflow_output_path,...H.identity(w)};
 return {schema:"heptatorch.public.arg-reduce.qualification-construction-return.v1",status:"PASS_FINITE_WHOLE_QUALIFICATION_DERIVATION",checked,checks,complete_fixed_read_callbacks:reads,input:I,fixture:{before:I.donor_fixture,after:fixturePin,key_edits:jsonEdits,original_key_order:Object.keys(before),complete_before:beforeFixtureRaw,complete_after:fixtureRaw,complete_inverse:enc(ordered)},workflow:{before:I.donor_workflow,after:workflowPin,literal_edits:literalEdits,complete_before:beforeWorkflow,complete_after:w,complete_inverse:inverse,changed_step_indices_zero_based:changedStepIndices,whole_unchanged_step_indices_zero_based:unchangedStepIndices,complete_trigger_paths:triggerPaths},population:{paired_per_cold:164,complete_paired_comparisons:328,native_controls_per_cold:4,native_controls_total:8,empty_proofs_per_cold:5,empty_proofs_total:10,source_controls:46,original_private_source_controls:32,actual_reference_processes:1,actual_native_Runtime_processes:2,fixture_files:files.length,workflow_steps:50},actual_CPython:false,actual_Torch:false,actual_native:false,full_PyTorch_qualification:false,canonical_installation_modified:false};
}
