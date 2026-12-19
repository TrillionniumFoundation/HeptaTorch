function reviewPublicTensorSource(input,U){
 const checks=[];
 function need(ok,label,detail){const row={ordinal:checks.length,label,pass:!!ok};if(detail!==undefined)row.detail=detail;checks.push(row);if(!ok)throw Error("public Tensor source review: "+label);}
 function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
 function pin(raw,want,label){need(typeof raw==="string",label+" complete text");same(U.identity(raw),{bytes:want.bytes,sha256:want.sha256},label+" whole identity");}
 function has(raw,text,label){need(raw.includes(text),label);}
 function signature(raw,name){const m=raw.match(new RegExp("^fn "+name+"\\([^\\n]+","m"));need(!!m,"whole HIA header "+name);return m[0];}
 const f=input.complete_files,base="tools/public_tensor_frontend_v1/",test="tests/public_tensor_frontend_v1/",pack=base+"package/",wfPath=".github/workflows/hia-public-tensor-frontend.yml";
 need(Object.keys(f).length===17,"exact seventeen independent new production files");
 for(const p of Object.keys(f))need(p.startsWith(base)||p.startsWith(test)||p===wfPath,"only independent new namespace "+p);
 const contract=JSON.parse(f[base+"contract.json"]),spec=JSON.parse(f[pack+"heptatorch/profiles/tensor_f32_main3777_v1.json"]),fixture=JSON.parse(f[test+"fixtures.json"]),abi=JSON.parse(f[base+"current-ABI.json"]);
 need(contract.schema==="heptatorch.public.tensor-front-end-contract.v1"&&contract.runtime_profile==="main3777-f32-v1","finite source-owned contract");
 same(contract.source,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},"exact current source");
 same(contract.native,{bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"},"exact historical native image expected for fresh builds");
 same(contract.Owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"exact current twenty-one-import Owner");
 need(Object.keys(contract.production_files).length===15,"complete fifteen contract base identities");
 for(const [p,id] of Object.entries(contract.production_files))pin(f[p],id,p);
 need(Object.keys(contract.installed_package).length===6,"exact six installed additions");
 for(const [p,id]of Object.entries(contract.installed_package)){pin(f[pack+p],id,"new installed "+p);need(!(p in input.complete_original_dtype_files),"no pre-existing dtype source overwritten "+p);}
 const old=input.complete_original_dtype_files;
 need(Object.keys(old).length===15&&Object.keys(contract.complete_original_dtype_files).length===15,"all fifteen complete original dtype files included");
 for(const [p,id]of Object.entries(contract.complete_original_dtype_files))pin(old[p],id,"original dtype "+p);
 same(contract.original_dtype_publication,"51534c0901e48121d7b66133e168fcae704d5f80","immutable dtype publication");
 same(contract.original_native_publication,"060b3dfc11da2e080508d7a435a65191207e0097","immutable native producer publication");
 for(const [name,raw]of Object.entries(input.complete_wip1.complete_files))need(f[pack+name]===raw,"all complete WIP1 installed sources preserved "+name);
 need(old["heptatorch/values.py"]===input.complete_wip1.complete_parent_dtype_values,"original dtype value object module preserved");
 const api=f[pack+"heptatorch/tensors.py"],client=f[pack+"heptatorch/_tensor_sources/owned_sessions/client.py"],protocol=f[pack+"heptatorch/_tensor_sources/tensor_objects/protocol.py"],current=f[pack+"heptatorch/_tensor_sources/runtime_cli/current.py"],catalog=JSON.parse(f[pack+"heptatorch/_tensor_sources/runtime_cli/current-profiles.json"]);
 same(spec.source,contract.source,"installed source identity");same(spec.native,contract.native,"installed image identity");same(spec.Owner,contract.Owner,"installed Owner identity");
 pin(f[pack+"heptatorch/profiles/tensor_f32_main3777_v1.json"],{bytes:3810,sha256:"a39353ee7048e929e5aa1123f70f4ee839f4f65b6126b2fe9bc0b318b7ed8552"},"profile code-owned identity");
 same(catalog.profiles.main3777.source,contract.source,"source-owned catalogue source");same(catalog.profiles.main3777.native,contract.native,"source-owned catalogue image");
 need(catalog.profiles.main3777.functions===3777&&catalog.profiles.main3777.units===63&&catalog.profiles.main3777.native_evidence_run===50461919395,"exact catalogue finite native population");
 need(Object.keys(spec.helper_sources).length===4,"four whole original helpers");
 for(const [k,row]of Object.entries(spec.helper_sources))pin(f[pack+"heptatorch/"+row.path],row.identity,"original helper "+k);
 pin(old["heptatorch/values.py"],spec.dtype_values,"shared native dtype values source");
 const apiRequirements=[
 ["def __init__(self, build, *, dtype_runtime, side=\"a\", journal=None):","no caller-selected image hash"],
 ["current.catalog()[\"profiles\"][\"main3777\"]","fixed original runtime catalogue"],
 ["current.verify_completed(SimpleNamespace(profile=selected, output=build))","complete original build admission invoked"],
 ["self._proof[\"whole_cold_products_compared\"] == 130","all original cold products"],
 ["self._proof[\"fresh_runtime_children\"] == 128","runtime child count kept separate"],
 ["self._proof[\"fresh_linker_children\"] == 8","fresh linker child count"],
 ["_values.load_dtype(dtype_runtime, receipts=self._journal / \"dtype\")","same original native dtype loader"],
 ["self._wire.Session(self._executable, directory=self._journal / \"session\")","original native session actually instantiated"],
 ["self._exchange_locked([])","actual empty public initialization"],
 ["self._wire.tensor(shape, flat, 0)","original native public1 creator"],
 ["(2, 1, left._handle, right._handle)","native public2 add"],
 ["(202, 1, 2, value._handle)","actual v1 public202 metadata"],
 ["(39, value._handle, start, amount)","actual public39 logical reads"],
 ["(41, handle)","actual public41 release"],
 ["range(0, count, 131072) if count else (0,)","full logical read chunk boundary and explicit empty read"],
 ["len(words) == 14 + 2 * rank","entire metadata payload extent"],
 ["words[0] == 1 and words[1] == 0 and rank <= 4","exact F32 descriptor domain"],
 ["words[9] == 0","first public scope has no autograd"],
 ["record[\"value\"] == amount and len(record[\"payload\"]) == 4 * amount","every logical element byte consumed"],
 ["class NativeError(RuntimeError):","original integer refusal exposed"],
 ["raise NativeError(status, opcodes)","native refusal is not synthesized"],
 ["_need(not records, \"refused frames publish no trial result\")","refusal discards records"],
 ["runtime._pending.append(handle)","GC queues releases without native I/O"],
 ["weakref.finalize(self, _queue_release, weakref.ref(runtime), handle)","weak finalizer target"],
 ["self._runtime, self._handle, self._closed = runtime, handle, False","Tensor strongly retains Runtime"],
 ["self._handles[handle] = weakref.ref(value)","Runtime handles avoid Tensor retention cycle"],
 ["if value._runtime is not self:","cross-Owner operands rejected"],
 ["_ACTIVE = ContextVar(\"heptatorch_f32_runtime\", default=None)","scoped Owner"],
 ["_ACTIVE.reset(self._context_token)","nested scope restores prior Runtime"],
 ["threading.current_thread() is threading.main_thread()","native session construction on main thread"],
 ["self._lock, self._context_token = threading.RLock(), None","serialized public frames"],
 ["os.getpid() == self._pid","fork ownership checked"],
 ["tempfile.mkdtemp(prefix=\"heptatorch-tensor-\")","default internal retained journal"],
 ["self._session.finish()","original actual native EOF close"],
 ["for handle in reversed(tuple(self._handles)):","remaining handles explicitly released before EOF"],
 ["self._terminate_after_failure()","failure cleanup remains explicit"],
 ["deadline = time.monotonic() + 5","unchanged native closure deadline"],
 ["os.kill(session.pid, signal.SIGKILL)","failed own child bounded cleanup"],
 ["complete_EOF=len(raw) <= 65536","truncated failure tail not called complete EOF"],
 ["explicit_Owner_close_probe_executed=False","unexecuted close probe not inferred"],
 ["Python_numerical_kernels=False","public API no substitute arithmetic"],
 ["global_coverage_counts_changed=False","global coverage not advanced"]
 ];
 for(const [s,label]of apiRequirements)has(api,s,label);
 need(!/^import (torch|numpy)\b/m.test(api)&&!/^from (torch|numpy)\b/m.test(api),"no production numerical-library imports");
 const queue=api.slice(api.indexOf("def _queue_release("),api.indexOf("\n\nclass Tensor"));
 need(!queue.includes("exchange")&&!queue.includes("_release_locked")&&!queue.includes("os.write"),"finalizer body only enqueues");
 need(protocol.includes("class Session(transport.OwnerSession)")&&protocol.includes("def read_exact(self, fd, count, timeout=120)")&&protocol.includes("MIB = 1 << 20"),"original Session and numerical protocol complete");
 for(const s of ["REQUEST_MAGIC=b'HTOWNR01'","RESPONSE_MAGIC=b'HTOWNS01'","os.execve(str(self.executable),[str(self.executable)],{'PATH':''})","self.pid=os.fork()","until=time.monotonic()+5","assert self.exit_code==expected and not error and not extra","pointer,length=struct.unpack('<QQ',self.memory(base+32,16))","assert length<=64*MIB"])has(client,s,"unchanged original transport "+s);
 for(const s of ["list(PHASES)","len(builds[side][\"processes\"]) == units + 1","\"whole_cold_products_compared\": len(products)","af[\"physical\"][:2] != bf[\"physical\"][:2]","\"runtime_qualified\": False","2 * (units + 1)"])has(current,s,"complete original CLI "+s);
 same(abi.source,contract.source,"selected ABI source");same(abi.Owner,contract.Owner,"selected ABI Owner");
 need(abi.complete_support_module===input.complete_wip1.complete_support_module,"whole current Owner unchanged");
 pin(abi.complete_support_module,contract.Owner,"whole Owner");
 same(abi.complete_module_origins,input.complete_wip1.complete_HIA_module_origins,"all exact existing module origins");
 same(abi.complete_selected_functions,input.complete_wip1.complete_current_HIA_selected_functions,"all sixteen complete selected functions unchanged");
 need(abi.complete_selected_functions.length===16,"selected-interface census is not transitive-closure claim");
 for(const row of abi.complete_selected_functions){
  pin(row.body,{bytes:row.bytes,sha256:row.sha256},"HIA "+row.name);
  need(row.body.startsWith("fn "+row.name+"(")&&row.body.endsWith("end\n"),"whole HIA body boundary "+row.name);
  same([...new Set([...row.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(m=>m[1]))],row.callees,"all selected direct calls "+row.name);
  need(abi.complete_module_origins.some(x=>x.path===row.module),"selected body pinned module "+row.name);
 }
 const owner=abi.complete_support_module;
 need((owner.match(/^fn [^\n]+ external\(\)\n/gm)||[]).length===21,"exact21 Owner imports");
 has(signature(owner,"step"),"step(s0:readbuf,o0:mutbuf,st0:buffer,e0:readbuf) -> (buffer,u32)","four-argument entropy-aware Owner interface");
 has(signature(owner,"close"),"close(state:buffer) -> ()","original close signature");
 has(owner,"owner.drop(state)","original ownership release source");
 const installed=f[base+"install.py"],common=f[test+"common.py"],observer=f[test+"observe.py"],reader=f[test+"readback.py"],run=f[test+"run.py"],source=f[test+"check.py"];
 for(const s of ['ctx = old.context(legacy, args.dtype_installation)','ctx["inputs"].read(path, pin)','original_input_readback = old.finish(ctx)','len(before) == 4','len(installed) == 6 and not set(installed) & set(before)','destination.open("xb")','native_executed=False, public_Tensor_API_executed=False'])has(installed,s,"original dtype installation "+s);
 for(const [k,n]of Object.entries({actual_public_argument_rows:60372,actual_property_observations:658,actual_object_controls:2504,actual_surviving_owner_modes:8,actual_pickle_value_protocol_pairs:684,actual_pickle_type_protocol_pairs:12}))has(installed,'pure["complete_two_cold_join"]["'+k+'"] == '+n,"complete original dtype population "+k);
 for(const s of ['"heptatorch.public.dtype-complete-readback.v1"','"PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"','pure["all_original_semantic_assertions_retained"] is True','pure["all_complete_inputs_unchanged"] is True'])has(installed,s,"exact whole dtype qualification "+s);
 for(const p of ["legacy-root","dtype-frontend","dtype-installation","dtype-qualification","output"])has(installed,'"'+p+'"',"installer complete CLI "+p);
 has(common,'result["source_root"] == str(ROOT)',"same installed source root");
 has(common,'result["source_contract"] == observed[str(ROOT / "tools/public_tensor_frontend_v1/contract.json")]',"whole source-contract physical binding");
 has(common,'for fact in result["complete_admission_inputs"]:','all installation inputs reread');
 has(common,'for name, fact in result["installed_files"].items():','all installed new files reread');
 has(common,'for fact in result["unchanged_dtype_files"].values():','all unchanged dtype physical files reread');
 has(common,'getattr(before, key) == getattr(after, key) == getattr(final, key)','stable complete file physical custody');
 pin(input.complete_original_process_owner,contract.process_owner,"whole original process owner");
 need(contract.qualification_seconds===180&&contract.cleanup_seconds===3,"same process deadlines");
 same(contract.environment,{PATH:"/usr/bin:/bin",LANG:"C.UTF-8",LC_ALL:"C.UTF-8",TZ:"UTC"},"fixed observer environment");
 for(const s of ['owner.run_owned(argv, cwd=installed["package_root"], env=contract["environment"]','receipt_path=process / "owner.json", qualification_seconds=180, cleanup_seconds=3','for side in ("a", "b"):','pure.process_receipt(record, c, contract)','pure.review_observation(contract, installed, selected, side)','result["actual_owned_processes_started"] += 1','result["traceback"] = traceback.format_exc()'])has(run,s,"real two-process controller "+s);
 for(const s of ['native["status"] == "OWNED_PROCESS_COMPLETED"','native["cleanup"]["observed_echild"] is True','native["cleanup"]["leader_reaped"] is True','native["cleanup"]["errors"] == []','native["cleanup"]["remaining_direct_children"] == []','native["qualification_seconds"] == 180','native["cleanup_seconds"] == 3','record["actual"] == expected','request["env"] == contract["environment"]','stderr == b""'])has(reader,s,"original complete process receipt "+s);
 for(const s of ['frames(request_raw, b"HTOWNR01", c)','frames(response_raw, b"HTOWNS01", c)','count in (0, 1)','opcode in (1, 2, 39, 41, 202)','len(requests) == len(responses) == runtime["native_frames"]','handle not in history','set(released) == set(history)','before == after and before_fact == rollback["before_file"]','rollback["before"]["length"] == len(before)','rollback["before"]["live"] == 1','status == 2 and words[1] == 1','active[words[2]]["shape"] == [2]','active[words[3]]["shape"] == [3]','record["payload"] == value["data"][4 * start:4 * (start + amount)]','len(payload) == 112 + 16 * rank','len(released) == len(history)','whole ordinary Python observation equals the actual native frames'])has(reader,s,"full finite independent readback "+s);
 for(const s of ['with heptatorch.values.pickle_context(runtime.dtypes):','pickle.loads(encoded) is runtime.dtypes.float32','"torch" not in sys.modules','runtime._session.owner()','before == after and runtime._session.frames == frame + 1','weak_value() is None and runtime._session.frames == frame','runtime_ref() is returned._runtime','runtime_ref() is doubled._runtime','runtime_ref() is None','native_dtype.is_floating_point is True and dtype_native_ref() is not None','dtype_native_ref() is None','data["actual_dlopen_calls"] == data["actual_dlclose_calls"] == 1'])has(observer,s,"actual public lifetime/regression assertion "+s);
 const bridge=input.complete_original_dtype_bridge;
 pin(bridge,{bytes:16699,sha256:"3697d53b0e36a8ef8a6d54afbe0ddd09f07f369e1ac0d8a2d87f7f767d3b9d2e"},"whole original native dtype bridge");
 for(const s of ['domain not in (0, 1)','struct.pack("<7Q", self._case, self._object_index,','object_by_export=dict(zip(OBJECT_SYMBOLS, self._object_counts))'])has(bridge,s,"actual dtype callback ABI "+s);
 has(reader,"heptatorch_dtype_property=counts[0], heptatorch_dtype_object=counts[1]","dtype counters by explicit export name");
 for(const s of ['raw[item["offset"]:item["offset"] + len(body)] == body','len(re.findall(rb"^fn [^\\n]+ external\\(\\)\\n", owner, re.M)) == 21','complete_current_native_closure_reproved_here=False','Python_source_compiled_only=True','compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)'])has(source,s,"future actual source-admission guard "+s);
 need(fixture.cases.length===8&&fixture.host_rejections.length===11,"finite fixture populations");
 const buffer=new ArrayBuffer(4),view=new DataView(buffer);
 function f32(n){view.setFloat32(0,n,true);return view.getFloat32(0,true);}
 function word(n){view.setFloat32(0,n,true);return view.getUint32(0,true);}
 function count(shape){return shape.reduce((a,b)=>a*b,1);}
 const numerical=[];
 for(const row of fixture.cases){
  need(Array.isArray(row.shape)&&row.shape.length<=4&&row.shape.every(n=>Number.isInteger(n)&&n>=0),"finite fixture shape "+row.name);
  const n=count(row.shape),resolve=k=>row.repeat?Array(n).fill(row.repeat[k]):row[k],a=resolve("left"),b=resolve("right"),want=resolve("expected");
  need(a.length===n&&b.length===n&&want.length===n,"all fixture values "+row.name);
  let matches=0;for(let i=0;i<n;i++)if(word(f32(a[i])+f32(b[i]))===word(want[i]))matches++;
  need(matches===n,"independent finite binary32 fixture oracle "+row.name,{complete_values:n,compared:n});
  if(row.strides!==null){let stride=1;const expected=Array(row.shape.length);for(let i=row.shape.length-1;i>=0;i--){expected[i]=stride;stride*=row.shape[i];}same(row.strides,expected,"contiguous-stride fixture oracle "+row.name);}
  numerical.push({name:row.name,shape:row.shape,complete_result_values:n,all_binary32_expected_values_verified:true});
 }
 same(fixture.cases.map(x=>x.shape.length),[0,1,2,3,4,1,2,1],"ranks plus explicit empty and chunk cases");
 same(fixture.cases[7].shape,[131073],"real public-read chunk boundary");
 need(fixture.refusal.expected_status===2&&fixture.refusal.public_opcode===2,"original status2 public2 oracle");
 same(fixture.refusal.left.shape,[2],"native refusal left");same(fixture.refusal.right.shape,[3],"native refusal right");
 same(contract.planned_finite_application,{math_fixtures_per_side:8,full_public_observations_per_side:29,native_sessions_per_side:3,actual_refusals_required_per_side:1,host_rejections_per_side:11,supervised_observer_processes:2,complete_Owner_byte_rollback_required:true,source_scope:"CPU F32 rank0..4 requires_grad false",production_numerical_kernels:"unchanged HIA only"},"complete finite regression scope");
 for(const k of ["historical_native_success_is_new_Tensor_success","original_dtype15_changed","original_HIA_or_Owner_changed","original_helpers_changed","full_frontend_qualified","public_Tensor_API_executed","canonical_default_changed","global_coverage_counts_changed"])need(contract[k]===false,"source-only boundary "+k);
 const native=input.complete_original_native_files;
 pin(native.workflow,contract.original_native_workflow,"whole immutable native workflow");
 pin(native.contract,contract.original_native_contract,"whole immutable native contract");
 const originalContract=JSON.parse(native.contract);
 same(contract.unchanged_native_limits,originalContract.limits,"all original compiler/linker/stack hard limits");
 has(native.run,'values.get("GITHUB_REPOSITORY", "TrillionniumFoundation/HeptaTorch")',"actual native run context repository binding");
 const win={schema:"heptatorch.public.tensor-workflow.complete-input.v1",original_dtype_workflow:old[".github/workflows/hia-public-dtype-frontend.yml"],original_native_workflow:native.workflow,complete_production_files:Object.fromEntries(Object.keys(contract.production_files).map(p=>[p,f[p]])),complete_contract:f[base+"contract.json"]};
 const compose=new Function("return ("+input.complete_workflow_generator+");")(),generated=compose(win,U);
 need(generated.complete_workflow===f[wfPath],"whole workflow reproduced from full original steps");
 same(generated,input.complete_expected_workflow_result,"whole workflow composition report reproduced");
 need(generated.planned_steps===52&&generated.original_dtype_steps_unchanged===30&&generated.actual_Python_or_native_executed===false,"52 complete source-only workflow steps");
 need(generated.complete_checks.every(x=>x.pass),"all209 workflow composition checks passed");
 const wf=f[wfPath];
 for(const role of contract.dependency_checkouts)has(wf,role.commit,"fixed complete checkout "+role.role);
 need(!wf.includes("      - heptatorch/**")&&!wf.includes("      - tools/public_dtype_frontend_v1/**"),"new workflow does not alter original dtype trigger namespace");
 need(wf.includes("contents: read")&&!wf.includes("contents: write"),"CI source workflow read-only repository permissions");
 for(const raw of Object.values(generated.complete_new_steps))need(!raw.includes("if: always()"),"new success prerequisites not bypassed");
 for(const s of ["--dtype-frontend \"$GITHUB_WORKSPACE/.frontend\"","--native-producer \"$GITHUB_WORKSPACE/.tensor-native\"","--legacy-root \"$GITHUB_WORKSPACE\"","--dtype-qualification \"$RUNNER_TEMP/hia-public-dtype-frontend/qualification.json\"","--build \"$RUNNER_TEMP/hia-main3777-qualified-streamed\"","--upstream \"$GITHUB_WORKSPACE/.toolchain/hepta\""])has(wf,s,"actual new CLI binding "+s);
 for(const s of ['"runner-temp/hia-public-tensor-frontend"','"runner-temp/hia-main3777-qualified-streamed-artifact"','failed_computation_reclassified=False'])has(generated.complete_archive_addition,s,"complete success/failure archive custody "+s);
 need(wf.indexOf(generated.complete_new_steps.install)>wf.indexOf(generated.complete_derived_dtype_steps[27])&&wf.indexOf(generated.complete_new_steps.install)>wf.indexOf(generated.complete_derived_native_steps[10]),"installation follows entire dtype gate and all eight native phases");
 need(wf.indexOf(generated.complete_new_steps.readback)>wf.indexOf(generated.complete_new_steps.run),"pure follows actual two-sided execution");
 need(wf.indexOf(generated.complete_derived_native_steps[11])>wf.indexOf(generated.complete_new_steps.readback),"whole native archive preserves application failures");
 return{schema:"heptatorch.public.tensor-complete-finite-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACE_AND_WHOLE_WORKFLOW_REPLAY_ONLY",complete_checks:checks,checks:checks.length,whole_workflow_checks:generated.complete_checks.length,whole_production:Object.fromEntries(Object.entries(f).map(([p,s])=>[p,U.identity(s)])),complete_original_dtype_files:contract.complete_original_dtype_files,complete_selected_current_native_interfaces:abi.complete_selected_functions.map(x=>({name:x.name,module:x.module,offset:x.offset,bytes:x.bytes,sha256:x.sha256,callees:x.callees})),complete_independent_fixture_oracles:numerical,complete_workflow_derivation:generated,scope:{whole_seventeen_new_production_files_received:true,all_fifteen_original_dtype_files_unchanged:true,full_selected_body_and_Owner_bytes_bound:true,original_thirtytwo_dtype_steps_preserved:true,original_fifteen_native_steps_reversible:true,CPython_compilation_executed:false,native_or_HIA_VM_executed:false,complete_current_native_closure_reproved_here:false,actual_new_Tensor_behavior_received:false,canonical_default_or_acceptance_registry_changed:false,global_coverage_counts_changed:false},preparatory_history:input.preparatory_history};
}
