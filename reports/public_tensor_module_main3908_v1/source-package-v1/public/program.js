"use strict";
async function reviewModuleStatePackage(I, readWhole, capture, U, T, G) {
 const checks=[],reads=[],texts=new Map(),id=s=>({blob_sha:G.gitBlob(T.encode(s)),...U.identity(s)});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ident=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 async function read(pin,label){const raw=await readWhole(pin);need(typeof raw==="string"&&ident(id(raw),pin),"whole pinned "+label);reads.push({label,...id(raw)});return raw;}
 async function split(pin,manifestPin,label){
  const m=JSON.parse(await read(manifestPin,label+"/manifest"));let raw="",at=0,index=0;
  for(const p of m.parts??m.complete_parts){need(p.index===index++&&p.start===at,"contiguous complete piece "+label);const s=await read(p,label+"/part/"+p.index);need(p.end===at+T.encode(s).length,"exact piece extent "+label);raw+=s;at=p.end;}
  need(ident(id(raw),pin)&&ident(id(raw),m.whole),"full reconstructed "+label);return raw;
 }
 const roster=JSON.parse(await read(I.production_roster,"production-roster"));
 need(roster.files===64&&roster.rows.length===64&&new Set(roster.rows.map(x=>x.path)).size===64,"entire64 unique new production and basis paths");
 for(const row of roster.rows){
  need(row.before===null&&row.path!==".github/workflows/hia-main3908-exp-native.yml"&&!row.path.endsWith("/optim.py"),"reserved independent source namespace "+row.path);
  const raw=row.path.endsWith("/complete-plan.json")?await split(row,I.native_plan_manifest,row.path):await read(row,row.path);
  texts.set(row.path,raw);
 }
 need(roster.total_bytes===roster.rows.reduce((n,r)=>n+r.bytes,0),"complete production byte population");
 const N="tools/current_runtime/main3908_module_state_v1/",P="tools/public_tensor_module_main3908_v1/",Q="tests/public_tensor_module_main3908_v1/";
 function text(path){need(texts.has(path),"full source present "+path);return texts.get(path);}
 function j(path){return JSON.parse(text(path));}
 const native=j(N+"contract.json"),pub=j(P+"contract.json"),pending=j(P+"package/heptatorch/profiles/module-state-runtime.json"),spec=j(P+"package/heptatorch/profiles/module-state-source-spec.json"),plan=j(N+"complete-plan.json"),lock=j(N+"source-lock.json");
 need(native.native_execution_enabled===false&&native.actual_source_qualification===null&&native.actual_native_image===null&&native.native_qualification==="HOLD","disabled3919 image has no copied actual qualification");
 need(eq(native.candidate_source,pub.candidate_source)&&eq(spec.source,pub.candidate_source)&&spec.native_image===null&&pending.native===null&&pending.activation===null,"one source image and null runtime activation throughout");
 need(eq(native.candidate_source,{bytes:12856311,sha256:"e65d494e1adb2afb8fc9fe8e7a65eee98efa098572a296dfe96763510d4b1818"}),"full exact new composed-source identity");
 need(native.source_population.candidate_core_functions===3919&&native.source_population.external_calls===32540&&native.source_population.qualification_only_external_calls===32547&&native.source_population.objects===64,"exact composed/probe populations and strict limits");
 need(native.strict_external_call_limit===32768&&plan.complete_function_count===3919&&plan.predicted_external_call_sites===32540&&plan.units_planned===64,"complete plan and original strict external threshold");
 need(pub.actual_native_qualified===false&&pub.actual_Module_Torch_qualified===false&&pub.old_image_qualification_transferred===false&&pub.current_scope.full_Module===false&&pub.current_scope.full_copy_===false,"SOURCE preserves missing actual/global qualifications");
 need(Object.keys(native.local_inputs).length===29&&eq([...Object.keys(native.local_inputs)].sort(),[...native.required_local_inputs].sort()),"all29 native local inputs");
 for(const [path,pin] of Object.entries(native.local_inputs))need(ident(id(text(N+path)),pin),"native exact body "+path);
 for(const pin of Object.values(native.reference_inputs))need(ident(id(text(pin.path)),pin),"original complete reference body "+pin.path);
 for(const [path,pin] of Object.entries(pub.production_files))need(ident(id(text(path)),pin),"public exact body "+path);
 for(const [path,pin] of Object.entries(pub.basis_files))need(ident(id(text(path)),pin),"whole historical basis "+path);
 need(Object.keys(pub.installed_package).length===10&&Object.keys(pub.complete_original_dtype_files).length===15,"all10 installed and15 original dtype sources");
 for(const[path,pin]of Object.entries(pub.installed_package))need(ident(id(text(P+"package/"+path)),pin),"exact installed candidate "+path);
 need(text(P+"package/heptatorch/profiles/module-native-source-contract.json")===text(N+"contract.json"),"whole immutable low-level contract template");
 need(ident(id(text(P+"package/heptatorch/nn.py")),spec.module_source)&&ident(id(text(P+"basis/dtype-values.py")),spec.dtype_values),"complete Module and unchanged dtype identities");
 for(const [name,pin]of Object.entries(spec.helper_sources))need(ident(id(text(P+"package/heptatorch/"+pin.path)),pin.identity),"entire installed helper "+name);
 const rt=text(P+"package/heptatorch/tensors.py"),nn=text(P+"package/heptatorch/nn.py"),oldRT=text(P+"basis/continuation-tensors.py");
 function method(raw,name){const p=raw.indexOf("    def "+name+"(");need(p>=0,"whole method found "+name);let e=raw.indexOf("\n    def ",p+8),decor=raw.indexOf("\n    @",p+8),top=raw.indexOf("\ndef ",p+8);for(const x of[decor,top])if(x>=0&&(e<0||x<e))e=x;return raw.slice(p,e<0?raw.length:e).trimEnd();}
 function direct(raw){let klass=null,decor=[],rows=[];for(const line of raw.split("\n")){let m=/^class (\w+)\b/.exec(line);if(m){klass=m[1];decor=[];}else if(line&&!/^\s/.test(line)&&!line.startsWith("#")&&!line.startsWith('"""'))klass=null;if(klass==="Tensor"||klass==="Runtime"||klass==="NativeError"){if(/^    @/.test(line))decor.push(line.trim());m=/^    def (\w+)\(/.exec(line);if(m){rows.push([klass,m[1],decor.join("|")]);decor=[];}}}return rows;}
 const oldMethods=direct(oldRT),newMethods=direct(rt);
 need(oldMethods.length===83,"83 complete old direct methods, nested pairs excluded");
 for(const name of["_exchange_locked","_release_locked","_drain_locked","_require_tensor","_grad","_clear_grad","_close_tensor","_terminate_after_failure","__del__"])need(method(rt,name)===method(oldRT,name),"whole original Owner method "+name);
 need(method(rt,"_tensor_f32").replace("def _tensor_f32(","def tensor(")===method(oldRT,"tensor"),"whole original F32 constructor under private name");
 function inverse(before,after,edits,label){
  let x=before;
  for(let i=0;i<edits.length;i++){const e=edits[i],at=e.at??e.start;need(Number.isInteger(at)&&x.slice(at,at+e.before.length)===e.before,"forward anchor "+label+"/"+i);x=x.slice(0,at)+e.after+x.slice(at+e.before.length);}
  need(x===after,"complete forward "+label);
  for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e.at??e.start;need(x.slice(at,at+e.after.length)===e.after,"reverse anchor "+label+"/"+i);x=x.slice(0,at)+e.before+x.slice(at+e.after.length);}
  need(x===before,"complete reverse "+label);
 }
 const runtimeCapture=JSON.parse(await read(I.runtime_capture,"runtime-composition-capture"));
 need(runtimeCapture.kind==="return"&&runtimeCapture.value.candidate.complete_text===rt&&runtimeCapture.value.original.complete_text===oldRT,"full Runtime captured before/after");
 inverse(oldRT,rt,runtimeCapture.value.complete_edits,"Runtime");
 const nd=JSON.parse(await read(I.nn_inverse,"main-nn-complete-inverse"));
 need(nd.before===text(P+"basis/main-nn.py")&&nd.after===nn,"whole unchanged main Module beforeimage");
 inverse(nd.before,nd.after,nd.edits,"Module");
 const nativeInverse=JSON.parse(await read(I.native_scripts_inverse,"native-scripts-inverse")),later=JSON.parse(await read(I.native_builder_compose_inverse,"native-builder-compose-custody-delta"));
 for(const row of nativeInverse.complete_records){inverse(row.before,row.after,row.edits,"native/"+row.name);const path=row.name.startsWith("state_copy_")?"tests/module_state_main3908_reference_v1/"+row.name:N+row.name;need(text(path)===(row.name==="build.py"?later.build.after:row.after),"final original numeric/Owner source "+row.name);}
 inverse(later.build.before,later.build.after,later.build.edits,"later-build");inverse(later.compose.before,later.compose.after,later.compose.edits,"later-compose");need(text(N+"compose.py")===later.compose.after,"final complete source producer");
 const nci=JSON.parse(await read(I.native_contract_inverse,"native-contract-inverse"));
 need(nci.after===text(N+"contract.json")&&nci.original_false_null_native_admission_preserved===true,"whole original contract inverse and disabled qualification");
 const priorContract=JSON.parse(nci.before);
 for(const key of["semantics","refusal_statuses","original_source_object_stack_limits","native_address_limit","regression_population"])need(eq(native[key],priorContract[key]),"entire original numeric/lifetime/resource field "+key);

 const wf=text(".github/workflows/hia-main3908-module-state-source.yml");
 const wi=JSON.parse(await read(I.workflow_inverse,"original-source-workflow-inverse"));inverse(wi.complete_before,wi.complete_after,wi.ordered_edits,"source-WF");
 const wc=JSON.parse(await read(I.parent_locator_cascade,"exact-parent-source-cascade"));
 const cc=JSON.parse(await read(I.class_census_cascade,"complete class-census correction"));
 const byChanged=new Map(cc.files.map(x=>[x.path,x]));
 need(wc.files[2].before===wi.complete_after&&byChanged.get(".github/workflows/hia-main3908-module-state-source.yml").before===wc.files[2].after&&byChanged.get(N+"source-lock.json").before===wc.files[1].after&&byChanged.get(P+"contract.json").before===wc.files[0].after,"exact parent locator and subsequent census correction chain");
 for(const row of cc.files)need(row.after===(row.path==="production-roster.json"?JSON.stringify(roster,null,2)+"\n":text(row.path)),"whole final census correction "+row.path);
 need(pub.actual_gate.original_class_methods.total===83&&pub.actual_gate.original_class_methods.Tensor===37&&pub.actual_gate.original_class_methods.Runtime===45&&pub.actual_gate.original_class_methods.NativeError===1,"all83 old methods with explicit complete three-class scope");
 need(wf.includes(id(text(N+"source-lock.json")).sha256)&&wf.includes(id(text(N+"contract.json")).sha256)&&wf.includes(id(text(P+"contract.json")).sha256),"three final workflow fingerprints");
 need((wf.match(/^      - name:/gm)||[]).length===3&&wf.includes("timeout-minutes: 15")&&wf.includes("timeout=600")&&wf.includes("timeout=120")&&wf.includes("if: always()"),"complete original3-step SOURCE layout and bounded children");
 need(wf.includes('"--producer-root", str(root)')&&wf.includes('"-I", "-S", "-B"')&&wf.includes("d23441a48e516b6c34aea4fa41551a30e30af803")&&wf.includes("ea165f8d65b6e75b540449e92b4886f43607fa02"),"original producer argv and immutable Actions/interpreter");
 const byPath=new Map(lock.complete_inputs.map(x=>[x.path,x]));
 need(lock.files===387&&byPath.size===387&&lock.complete_inputs.length===387,"complete387 original/new SOURCE inputs");
 for(const row of roster.rows)if(!row.path.endsWith("/source-lock.json")&&!row.path.endsWith(".yml")&&!row.path.endsWith("README.md"))need(byPath.has(row.path)&&ident(row,byPath.get(row.path)),"SOURCE lock includes "+row.path);
 const expLock=JSON.parse(await read(I.exp_lock,"full original Exp99-lock")),parents=JSON.parse(await read(I.exp_parent_inputs,"full original207-parent-inputs"));
 for(const[path,p]of Object.entries(expLock.files))need(ident(byPath.get("tools/current_runtime/main3908_exp_source_v1/"+path)??{},p),"original Exp input "+path);
 for(const[path,p]of Object.entries(parents.files))need(ident(byPath.get(path)??{},p),"original207 input "+path);
 const copy=method(rt,"_copy_state"),other=method(rt,"_copy_other_owner_locked"),same=method(rt,"_copy_same_owner_locked"),load=method(rt,"_load"),installer=text(P+"install.py"),reader=text(Q+"readback.py"),worker=text(Q+"worker.py"),run=text(Q+"run.py"),controls=text(Q+"source_controls.py");
 need(copy.includes("no_grad is not True")&&copy.includes('before["shape"] != source_fact["shape"]')&&copy.includes('after["version"] == before["version"] + 1'),"explicit no-grad/equal-shape and self/empty Version postcondition");
 need(same.includes("(19, source._handle)")&&same.includes("(60018, 1, 1, ref(1), destination_fact")&&same.includes("(60200, 1, 1, destination._handle, ref(2), 1)")&&same.includes("(41, ref(2)), (41, ref(1))"),"detach/cast/copy/release in one complete Owner transaction");
 need((other.match(/origin\._postcondition/g)||[]).length===2&&other.includes('stage="cross-owner-source-read-reply"')&&other.includes('stage="cross-owner-source-stability"')&&other.includes("stage.close()"),"source faults attributed to origin; destination staging cleanup");
 need(copy.includes('stage="state-copy-readback-after-commit", committed=True')&&method(rt,"_record_postcondition_failure").includes("self._broken = True"),"actual committed destination failures poison Runtime");
 need(nn.includes("parameter.copy_(incoming, no_grad=True)")&&nn.includes("incoming.requires_grad_(parameter.requires_grad)")&&nn.includes("Parameter(incoming, requires_grad=parameter.requires_grad)")&&nn.includes("setattr(self, name, incoming)"),"ordered load modes and Parameter requires-grad");
 need(nn.includes("parameter_shape == () and incoming_shape == (1,)")&&nn.includes('if type(self).set_extra_state is not Module.set_extra_state')&&nn.includes("hook(module, incompatible)"),"pinned scalar/extra/post-hook semantics");
 need(installer.indexOf("dtype_before=old.finish(ctx)")<installer.indexOf("os.replace(temporary,target)")&&installer.includes("complete_original_dtype_files")&&installer.includes("all other original installed dtype files unchanged"),"whole original dtype custody before init extension");
 for(const number of["60372","658","2504","684","12"])need(installer.includes(number),"original dtype population "+number);
 need(load.includes(".admit("),"new Runtime reapplies its own complete image admission");
 need(reader.includes('b"HTOWNR01"')&&reader.includes('b"HTOWNS01"')&&reader.includes('b"HTORCH03"')&&reader.includes("W.parse(response)")&&reader.includes('event["response"]==C.identity(response)'),"whole original wire/body/event binding");
 need(reader.includes('body13=bytes.fromhex(metadata["native_query"])')&&reader.includes('body96=bytes.fromhex(metadata["native_dtype_query"])')&&reader.includes('b"".join(raw).hex()==row["logical_hex"]'),"every observation has complete raw public13/96/98 binding");
 need(worker.includes('spec["shared_scenarios"]')&&worker.includes('len(backend.runtimes)==2')&&run.includes('len(report["complete_comparisons"])==54')&&run.includes("left==right"),"all27x2 exact native/reference observations and second Owner");
 need(run.includes('raw==b""')&&worker.includes('provenance["checks"])==11')&&worker.includes("d0f2af8b66b20da4baa50644c0cd3f887a2eae2e")&&run.includes("H.read(ROOT,child,process_root"),"strict original fixed Torch provenance and process custody");
 for(const phrase of["successful-frame postcondition","ordinary NativeError refusal","copy committed readback failure","source-stability","later per-key refusal"])need(controls.includes(phrase),"future CPython NON_NATIVE branch "+phrase);
 need(pub.shared_scenarios.length===27&&new Set(pub.shared_scenarios).size===27&&pub.original_Module_function_names.length===16,"whole shared and retained original Module census");
 need(pub.current_scope.original_rank5_case==="HOLD_UNIMPLEMENTED_PUBLIC_RANK5_AND_CUMSUM"&&pub.current_scope.Linear_and_native_initialization==="PENDING_NEXT_NATIVE_UNIT","unimplemented rank5 and Linear remain explicit");
 const result={schema:"heptatorch.module-state.complete-package-source-review.v1",status:"PASS_SOURCE_PACKAGE_ONLY",production_roster:id(JSON.stringify(roster,null,2)+"\n"),production_files:64,production_bytes:roster.total_bytes,complete_read_roster:reads,complete_checks:checks,original_direct_methods:oldMethods.length,new_direct_methods:newMethods.length,all_old_and_new_method_headers:{old:oldMethods,current:newMethods},composed_source:native.candidate_source,counts:native.source_population,shared_cases:27,finite_future_comparisons:54,CPython_executed:false,native_executed:false,Torch_executed:false,actual_image_qualified:false,actual_Module_qualified:false,refs_written:false};
 const raw=JSON.stringify(result,null,2)+"\n";await capture("complete-source-review.json",raw);return result;
}
