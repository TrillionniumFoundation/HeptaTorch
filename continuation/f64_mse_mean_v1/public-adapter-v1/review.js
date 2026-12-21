"use strict";
function reviewMsePublicAdapter(U,input){
 const checks=[];const need=(v,label)=>{checks.push({label,pass:!!v});if(!v)throw Error(label);};
 const id=raw=>U.identity(raw),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const d=input.derivation;
 need(d.source_only===true&&d.actual_CPython===false&&d.actual_native===false,"SOURCE-only functional candidate");
 need(eq(id(d.complete_before),input.parent_identity),"entire original Runtime identity");
 let current=d.complete_before;
 for(const e of d.edits){need(current.split(e.before).length===2,"unique forward edit");current=current.replace(e.before,e.after);}
 need(current===d.complete_after,"complete afterimage from original");
 for(const e of [...d.edits].reverse()){need(current.split(e.after).length===2,"unique inverse edit");current=current.replace(e.after,e.before);}
 need(current===d.complete_before,"complete original Runtime restored");
 function sections(raw){const starts=[...raw.matchAll(/^(?:    )?def (\w+)\(/gm)];return starts.map((m,i)=>({ordinal:i,name:m[1],body:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)}));}
 const a=sections(d.complete_before),b=sections(d.complete_after);need(a.length===174&&b.length===174,"all original174 definitions retained");
 let changed=0;for(let i=0;i<a.length;i++){need(a[i].name===b[i].name,"same ordinal method "+i);if(a[i].name==="mse_loss"){changed++;continue;}need(a[i].body===b[i].body,"whole unchanged method "+i+"/"+a[i].name);}
 need(changed===1,"only Runtime.mse_loss body changes");
 const body=b.find(x=>x.name==="mse_loss").body;
 need((body.match(/\[\(16, value\._handle, target\._handle\)\]/g)||[]).length===1,"one exact public16 command");
 need(body.includes('f64 = left["dtype_code"] == 4')&&body.indexOf('f64 = left')<body.indexOf('self._exchange_locked'),"source dtype chooses invariant path before request");
 need(body.includes('fact["dtype_code"] == 4 and fact["dtype_width"] == 8'),"wrong output dtype cannot evade F64 checks");
 need(body.includes('left_after == left and right_after == right'),"both complete source snapshots");
 need(body.includes('fact["storage"] not in (left["storage"], right["storage"])')&&body.includes('fact["version"] == 0'),"independent Storage and fresh Version");
 need(body.includes('self._spec.get("f64_mse_mean") != expected_profile')&&body.indexOf('raise NotImplementedError')<body.indexOf('self._exchange_locked'),"unbound image profile refused before native16");
 need(body.includes('result._training_f64_graph = expected_grad'),"existing retain-grad path marked only after complete native checks");
 need(body.slice(body.indexOf("            except BaseException as primary:"))===a.find(x=>x.name==="mse_loss").body.slice(a.find(x=>x.name==="mse_loss").body.indexOf("            except BaseException as primary:")),"entire original primary/cleanup tail");
 need(input.controls.includes('exec(compile(ast.Module(body=[method]')&&input.controls.includes('scope, scope)'),"future CPython controls execute exact extracted method with shared global/local scope");
 need(input.controls.includes("NON_NATIVE_EXECUTED_METHOD_WITH_DECLARED_FAKE_OWNER"),"control qualification explicit");
 const p=JSON.parse(input.population);
 need(p.case_count===21&&p.cases.length===21&&p.cases.every((x,i)=>x.ordinal===i),"whole original21 order");
 const native=p.cases.filter(x=>x.native_scope==="CURRENT_CONTIGUOUS_F64_MSE_CANDIDATE");
 need(eq(native.map(x=>x.ordinal),Array.from({length:14},(_,i)=>i+5).concat(20)),"exact original15 native cases");
 need(p.cases.filter(x=>x.native_scope==="MEAN_REDUCTION_COMPONENT_REFERENCE").length===5&&p.cases[19].native_scope==="REFERENCE_ONLY_NONCONTIGUOUS_NATIVE_PENDING","six explicit reference-only cases preserved");
 need(input.native_observer.includes("runtime.from_bytes(")&&input.native_observer.includes("runtime.mse_loss(")&&input.native_observer.includes("runtime.linear(")&&input.native_observer.includes("optimizer.step()"),"actual same-Owner native tensor/loss/linear/optimizer interfaces");
 need(input.native_observer.includes('api.nn.Parameter')&&input.native_observer.includes('api.optim.AdamW'),"real public Parameter and optimizer");
 need(input.native_observer.includes("[(60081,)]")&&input.native_observer.includes('row["value"] == 0'),"existing native default getter exact F32 per case");
 need(input.native_observer.includes('error.status == 6'),"actual original Saved mismatch status");
 need(input.native_observer.includes('and all(row["status"] in expected_statuses for row in observations)'),"last-case unexpected status cannot count as complete");
 need(input.reference_profile.includes('"ATEN_CPU_CAPABILITY" in os.environ')&&input.reference_profile.includes('capability not in ("AVX2", "AVX512")'),"automatic hardware selection required");
 need(input.reference_profile.includes("torch.set_num_threads(1)")&&input.reference_profile.includes("torch.set_default_dtype(torch.float32)"),"fixed serial sum and lazy scalar-step policy");
 need(input.reference_profile.includes("result = observer(torch,population,provenance)")&&input.reference_profile.includes('len(result.get("complete_observations",())) != 21'),"unchanged entire21 observer supervised");
 need(input.reference_profile.includes('retained["complete_observer_return"] = result')&&input.reference_profile.includes('complete_primary=_error(error)'),"complete result and primary before restoration");
 need(input.reference_profile.includes('stage="verify-restoration"')&&input.reference_profile.includes('raise primary.with_traceback(primary.__traceback__)'),"restoration verification cannot replace primary");
 return JSON.stringify({schema:"heptatorch.f64-mse.public-adapter-source-review.v1",source_only:true,checks,counts:{checks:checks.length,complete_methods:174,unchanged_methods:173,changed_methods:1,generated_CPython_model_cases:27,reference_population:21,native_observation_cases:15,reference_only_cases:6},identities:{parent:id(d.complete_before),candidate:id(d.complete_after),controls:id(input.controls),native_observer:id(input.native_observer),reference_profile:id(input.reference_profile),original_population:id(input.population),original_reference:id(input.original_reference)},qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,installed:false,image_binding:"PENDING_ROOT_FINAL_SOURCE_NATIVE_INTERFACE",old_LOAD_spec:"PRESERVED_AS_BEFOREIMAGE_NOT_NEW_ADMISSION"}},null,2)+"\n";
}
