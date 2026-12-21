"use strict";
function reviewMsePublicAdapterPeer(input,raw,U,G){
 const checks=[],cuts=[],need=(v,label)=>{checks.push({label,passed:!!v});if(!v)throw Error(label);};
 const id=s=>({blob_sha:G(s,U),...U.identity(s)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 for(const [role,p]of Object.entries(input.sources)){need(typeof raw[role]==="string","full source "+role);const f=id(raw[role]);need(["blob_sha","bytes","sha256"].every(k=>f[k]===p[k]),"whole identity "+role);}
 function methods(s){const l=s.split("\n"),out=[];let cls="";for(let i=0;i<l.length;i++){const c=/^class (\w+)/.exec(l[i]);if(c)cls=c[1];const m=/^    def (\w+)\(/.exec(l[i]);if(!m)continue;let e=i+1;while(e<l.length&&!/^    (?:def |@|class )|^class /.test(l[e]))e++;out.push({class:cls,name:m[1],start:i+1,end:e,body:l.slice(i,e).join("\n")+"\n"});}return out;}
 function method(role,cls,name){const x=methods(raw[role]).filter(x=>x.class===cls&&x.name===name);need(x.length===1,"unique whole "+role+"/"+cls+"."+name);cuts.push({role,pin:input.sources[role],...x[0]});return x[0].body;}
 function top(role,name){const s=[...raw[role].matchAll(/^def (\w+)\(/gm)],i=s.findIndex(x=>x[1]===name);need(i>=0&&s.filter(x=>x[1]===name).length===1,"unique whole "+role+"/"+name);const body=raw[role].slice(s[i].index,i+1<s.length?s[i+1].index:raw[role].length);cuts.push({role,pin:input.sources[role],name,body});return body;}
 function has(body,list,label){for(const token of list)need(body.includes(token),label+": "+token);}
 function inverse(d,before,after,label){need(d.complete_before===before&&d.complete_after===after,label+" complete images");let a=before;for(const[e,x]of d.edits.entries()){need(a.split(x.before).length===2,label+" unique forward "+e);a=a.replace(x.before,x.after);}need(a===after,label+" whole forward");for(const[e,x]of [...d.edits].reverse().entries()){need(a.split(x.after).length===2,label+" unique inverse "+e);a=a.replace(x.after,x.before);}need(a===before,label+" whole inverse");}
 const d=JSON.parse(raw.derivation);need(same(id(d.complete_before),input.parent_runtime),"full physical Runtime parent");inverse(d,d.complete_before,raw.runtime,"Runtime");
 need(d.edits.length===3,"exact original three runtime edits");
 const a=methods(d.complete_before),b=methods(raw.runtime);need(a.length===b.length,"all class methods retained");const changed=a.map((x,i)=>({before:x,after:b[i]})).filter(x=>x.before.class!==x.after.class||x.before.name!==x.after.name||x.before.body!==x.after.body);need(changed.length===1&&changed[0].before.class==="Runtime"&&changed[0].before.name==="mse_loss","only mse_loss class body changed");
 need([...raw.runtime.matchAll(/^(?:    )?def (\w+)\(/gm)].length===174,"174 total definitions includes module functions");
 const mse=method("runtime","Runtime","mse_loss"),pre=mse.slice(0,mse.indexOf("            record, = self._exchange_locked([(16,"));
 has(pre,["with self._lock:","self._check_open()","self._drain_locked()","self._require_tensor(value)","self._require_tensor(target)",'f64 = left["dtype_code"] == 4','if f64:\n                right = self._metadata_locked(target)','self._spec.get("f64_mse_mean") != expected_profile',"raise NotImplementedError"],"pre-request");
 need(pre.indexOf("self._require_tensor(target)")<pre.indexOf("left = self._metadata_locked"),"same Owner checks before additional read");
 has(pre,['source=self._proof["source"]','function_component=_MSE_FUNCTION_COMPONENT','profile_id="x86-avx2-f64-sum-ilp4-serial-v1"','effective_sum_lanes=4, reference_threads=1','opcode=16, node_kind=63292','public_wire_lane_argument=False'],"exact profile");
 need((mse.match(/\[\(16, value\._handle, target\._handle\)\]/g)||[]).length===1,"one exact public16");
 has(mse,['left_after == left and right_after == right','expected_grad = bool(left["requires_grad"] or right["requires_grad"])','left["dtype_code"] == right["dtype_code"] == 4','left["dtype_width"] == right["dtype_width"] == 8','left["shape"] == right["shape"]','left["numel"] == right["numel"]','fact["shape"] == ()','fact["dtype_code"] == 4 and fact["dtype_width"] == 8','fact["strides"] == () and fact["numel"] == 1','bool(fact["requires_grad"]) == expected_grad','fact["is_leaf"] == (not expected_grad)','fact["storage_offset"] == 0','fact["storage_numel"] == 1 and fact["version"] == 0','fact["storage"] not in (left["storage"], right["storage"])','(left["version_handle"], right["version_handle"])'],"F64 invariants");
 need(mse.indexOf("result._training_f64_graph = expected_grad")>mse.indexOf('fact["version_handle"] not in'),"training marker after all checks");
 const tail="            except BaseException as primary:";need(mse.slice(mse.indexOf(tail))===changed[0].before.body.slice(changed[0].before.body.indexOf(tail)),"complete original primary/cleanup tail preserved");
 const metadata=method("runtime","Runtime","_metadata_locked");has(metadata,["[(13, value._handle, 0), (96, value._handle, 0)]","rank <= 4","words[2] in (0, 1)","code in widths and width == widths[code]","(words[11] >> 24) & 255 == 2","(words[12] >> 24) & 255 == 3"],"actual metadata");
 has(method("runtime","Runtime","_require_tensor"),["value._runtime is not self","value._live()","value._handle in self._handles"],"actual Owner validation");
 has(method("runtime","Runtime","_tensor_f32"),["len(shape) > 4","fact = self._metadata_locked(result)"],"existing F32 constructor metadata domain");
 has(method("runtime","Runtime","_exchange_locked"),["except NativeError:\n            raise",'if status:\n                _need(not records'],"native refusal boundary");
 has(method("runtime","Runtime","_adopt_locked"),["handle not in self._handles","self._release_locked(handle)"],"original result ownership");
 has(method("runtime","Runtime","_record_postcondition_failure"),["self._broken = True","rollback_claimed=False"],"postcondition failure boundary");
 has(method("runtime","Runtime","_check_open"),["not self._closed and not self._broken"],"broken Owner blocks new requests");
 const ct=method("runtime","Runtime","_close_tensor");need(ct.indexOf("self._check_open()")<ct.indexOf("self._release_locked"),"close attempt after postcondition may refuse before release");
 has(method("runtime","Runtime","close"),["self._terminate_after_failure()","self._handles.clear()"],"final Owner failure closure");
 has(method("runtime","Runtime","_terminate_after_failure"),["session.close_input()","explicit_Owner_close_observed=False"],"termination is not fabricated successful Owner close");
 has(method("runtime","Runtime","_retain_grad"),["and not value._training_f64_graph","[(93, value._handle)]"],"marker enables original retain");
 has(method("runtime","Runtime","_backward"),["[(57, value._handle, seed, int(retain_graph))]"],"original backward");
 has(method("runtime","Runtime","_grad"),["[(91, value._handle)]"],"original gradient getter");
 has(method("runtime","Runtime","_parameter_into"),["(19, data._handle)","(90, self._wire.reference(1), int(requires_grad))"],"same Owner Parameter");
 has(raw.nn,["data._live()._parameter_into(self, data, requires_grad)"],"Parameter call");
 has(method("runtime","Runtime","_detach"),['"storage", "version_handle", "version"'],"shared Version alias");
 has(method("runtime","Runtime","_copy_state"),['after["version"] == before["version"] + 1'],"mutation increments original Version");
 has(method("runtime","Runtime","_copy_same_owner_locked"),["(60200, 1, 1, destination._handle, source._handle, 1)"],"original mutation");

 const p=JSON.parse(raw.population),ord=Array.from({length:14},(_,i)=>i+5).concat(20);
 need(p.case_count===21&&p.cases.length===21&&p.cases.every((x,i)=>x.ordinal===i),"complete21 order");
 const native=p.cases.filter(x=>x.native_scope==="CURRENT_CONTIGUOUS_F64_MSE_CANDIDATE");
 need(same(native.map(x=>x.ordinal),ord),"exact15 native population");
 need(same(p.cases.filter(x=>!ord.includes(x.ordinal)).map(x=>x.ordinal),[0,1,2,3,4,19]),"six reference-only cases");
 need(native.every(x=>["mse_mean","linear_mse_adamw_two_steps"].includes(x.operation)),"no standalone mean/noncontiguous admission");
 need(p.cases[14].input.requires_grad===false&&p.cases[14].target.requires_grad===true&&p.cases[15].target_alias==="same_tensor"&&p.cases[16].target_alias==="detached_shared_version_leaf","target-only and both aliases");
 need(p.cases[20].steps.length===2,"two complete training steps");
 const observer=top("native_observer","collect_native_mse_cases"),single=top("native_observer","_single"),training=top("native_observer","_training"),state=top("native_observer","_state");
 has(observer,['len(observations) == 15','all(row["status"] in expected_statuses for row in observations)',"numeric_qualified_by_observer=False","original_135_or_126_populations_replaced=False"],"observer scope");
 has(single,["runtime.mse_loss(source, target)","target = source","source.detach()","target.requires_grad_(True)","destination.copy_(replacement, no_grad=True)","isinstance(error, api.NativeError) and error.status == 6",'"UNEXPECTED_PARTIAL_GRADIENT_BEFORE_SAVED_ERROR"'],"real MSE/alias/Saved");
 has(training,["api.nn.Parameter","api.optim.AdamW","optimizer.zero_grad(set_to_none=True)","runtime.linear(source, weight, bias)","prediction.retain_grad()","runtime.mse_loss(prediction, target)","loss.backward()","optimizer.step()"],"real training");
 need(training.indexOf("optimizer.zero_grad")<training.indexOf("runtime.linear")&&training.indexOf("loss.backward()")<training.indexOf("optimizer.step()"),"training order");
 has(state,['set(state) == {"step", "exp_avg", "exp_avg_sq"}','"torch.float32"','result["step"]["shape"] == []'],"AdamW complete state/F32 step");
 has(raw.backend,["self.runtime = runtime",'_SOURCE = {"bytes":13100707'],"same Owner; old Backend pending");
 has(raw.owned,["Backend(runtime)","[(72, self._handles[index])]"],"original optimizer step");
 has(raw.adamw,["_algorithm = 2"],"actual AdamW");
 const nativeObserve=top("native_observer","_observe"),refObserve=top("reference_observer","_observe");
 for(const field of ["dtype","shape","stride","storage_offset_decimal","version_decimal","numel","element_size","requires_grad","is_leaf","logical_contiguous_raw_hex","words"])need(nativeObserve.includes(field)&&refObserve.includes('"'+field+'"'),"shared complete observation "+field);
 has(nativeObserve,['int.from_bytes(raw[i:i+8], "little")'],"native word lexemes");
 has(refObserve,['int.from_bytes(raw[i:i + 8], "little")'],"reference word lexemes");
 const reader=top("reader","compare_mse_observations"),project=top("reader","_projection");
 has(project,['omitted={"complete_native_metadata","native_default_before","native_default_after"}'],"exact projection exceptions");
 has(reader,['native["native_source"]==exact_binding["source"]','native["native_image"]==exact_binding["native"]','population==exact_binding["complete_population"]','tuple(x["ordinal"] for x in rows)==NATIVE_ORDINALS','all(not x["secondary"] for x in native["cleanup"])','row["backward_error"]["native_status"]==6','actual_projection==expected_projection','counts=dict(reference=21,native_per_cold=15,comparisons=30)','numeric_tolerance_added=False','row["native_default_before"]==row["native_default_after"]','"modified by an inplace operation" in expected["backward_error"]["message"]'],"strict reader");

 const oldProfile=top("old_profile","collect_profiled_reference"),profile=top("profile","collect_profiled_reference"),custody=top("custody","begin");
 has(custody,["os.environ['ATEN_CPU_CAPABILITY']='avx2'"],"actual environment producer");
 has(raw.worker,['state=helper.begin(ROOT,out,Path(__file__),False)','len(provenance["checks"])==11','torch.backends.cpu.get_cpu_capability()==torch._C._get_cpu_capability()=="AVX2"'],"actual parent custody/provenance");
 has(oldProfile,['"ATEN_CPU_CAPABILITY" in os.environ','raise ValueError("the fixed sum profile requires automatic hardware dispatch")'],"old confirmed blocker");
 const pd=JSON.parse(raw.profile_derivation);inverse(pd,raw.old_profile,raw.profile,"profile");
 need(pd.edits.length===3,"three precise profile edits");
 has(profile,['provenance.get("status") != "PASS"','len(checks) != 11','type(value) is bool and value for value in checks.values()','os.environ.get("ATEN_CPU_CAPABILITY") != "avx2"','capability != torch._C._get_cpu_capability() or capability != "AVX2"','torch.set_num_threads(1)','torch.set_default_dtype(torch.float32)','retained["complete_observer_return"] = result','raise primary.with_traceback(primary.__traceback__)','stage="verify-restoration"'],"strict parent-compatible successor");
 need(profile.slice(profile.indexOf('        retained["profile"] = profile'))===oldProfile.slice(oldProfile.indexOf('        retained["profile"] = profile')),"observer/capture/restoration tail wholly unchanged");
 const history={classification:"NON_NATIVE_SOURCE_PREDICATE_ONLY",environment_after_parent_begin:{ATEN_CPU_CAPABILITY:"avx2"},old_guard_condition:true,old_result:"ValueError before observer",new_environment_guard_condition:false,new_public_private_AVX2_guard_condition:false,CPython_executed:false,actual_observer_called:false};
 const scope=p.cases.map(c=>({ordinal:c.ordinal,id:c.id,operation:c.operation,native_scope:c.native_scope,expected:c.expected_outcome,native_selected:ord.includes(c.ordinal)}));
 return JSON.stringify({schema:"heptatorch.f64-mse.public-adapter-finite-peer.v1",status:"PASS_FINITE_SOURCE_RUNTIME_OBSERVER_AND_PROFILE_SUCCESSOR_NOT_INSTALLABLE",
 checks,counts:{SOURCE_checks:checks.length,class_methods:b.length,unchanged_class_methods:b.length-1,changed_class_methods:1,total_definitions:174,reference:21,native_per_cold:15,reference_only:6,comparison_rows:30},
 complete_source_inventory:input.sources,complete_runtime_edits:d.edits,complete_profile_edits:pd.edits,whole_Runtime_forward_and_inverse:true,whole_profile_forward_and_inverse:true,complete_changed_method:changed[0],complete_function_cuts:cuts,complete_population_scope:scope,original_profile_counterexample:history,
 findings:[
 {id:"F32-additional-read",detail:"Exactly one new pre-request frame, public13/public96. Original opcode16, scalar result check and cleanup tail remain. Metadata may refuse before opcode16; transport sequence is intentionally changed."},
 {id:"failure-owner-boundary",detail:"Postcondition sets _broken. result.close is attempted and may refuse before opcode41. Primary and cleanup note remain. Parent Runtime.close terminates the failed process. Fake Owner controls do not prove immediate release or actual transactional atomicity."},
 {id:"profile-blocker-fixed",detail:"Old3ec rejects original avx2 custody. New4b0 accepts only avx2 with public/private AVX2 and eleven bool PASS checks. Exact check names/raw installation/wheel validation remain the unchanged parent's responsibility."},
 {id:"admission-still-pending",detail:"Runtime._load and optimizer Backend bind old3963 source. New source/spec/admit/installer/process custody must follow. This component is not installable or image-qualified."}],
 qualification:{SOURCE_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,actual_Owner_atomicity:false,installed:false,whole64_or_SSA_replayed:false,author382_replayed:false,generated27_22_14_CPython_controls_executed:false,refs_written:false}
 },null,2)+"\n";
}
