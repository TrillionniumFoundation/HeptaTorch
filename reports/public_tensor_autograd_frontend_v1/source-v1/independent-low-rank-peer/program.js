return function reviewTensorPublic91Lifecycle(P,U){
"use strict";
const checks=[];function need(ok,name){if(!ok)throw Error(name);checks.push({name,pass:true});}
const parse={};for(const [name,raw]of Object.entries(P.complete_inputs)){const pin=P.pins[name],id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole input "+name);parse[name]=JSON.parse(raw);}
const C=parse.cut,S=parse.supplement,B=parse.bridge,A=parse.draft,R=A.complete_result,F={};
for(const obj of [C,S,B]){need(obj.source.bytes===12194906&&obj.source.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42","exact current source");
for(const row of obj.complete_selected_functions||obj.complete_functions){const id=U.identity(row.body);need(id.bytes===row.bytes&&id.sha256===row.sha256,"complete body "+row.name);need(row.body.startsWith("fn "+row.name+"(")&&/^[^\n]* entry\([^)]+\)\nblock /.test(row.body)&&row.body.endsWith("\nend\n"),"body not external declaration "+row.name);if(F[row.name])need(F[row.name]===row.body,"same duplicate "+row.name);F[row.name]=row.body;}}
let work=R.complete_parent_tensor_source;need(U.identity(work).sha256==="dc5fe09264c142b0a4cb64888be986fcc846a8e111b4bbf2134a8ff96ca2ad0f","exact first API");
for(const e of R.complete_edits){need(work.slice(e.offset,e.offset+e.before.length)===e.before,"forward "+e.label);work=work.slice(0,e.offset)+e.after+work.slice(e.offset+e.before.length);}
need(R.complete_edits.length===14&&work===R.complete_tensor_source,"whole14 edits");
for(const e of [...R.complete_edits].reverse()){need(work.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+e.label);work=work.slice(0,e.offset)+e.before+work.slice(e.offset+e.after.length);}
need(work===R.complete_parent_tensor_source,"whole inverse");
const pub=F.retained_publish_original,marks=[...pub.matchAll(/^block (\w+)\(/gm)],blocks={};for(let i=0;i<marks.length;i++)blocks[marks[i][1]]=pub.slice(marks[i].index,i+1<marks.length?marks[i+1].index:pub.lastIndexOf("\nend\n"));
const todo=["protocol_nonzero"],seen=new Set();while(todo.length){const n=todo.pop();if(seen.has(n))continue;need(typeof blocks[n]==="string","CFG "+n);seen.add(n);const t=blocks[n].trimEnd().split("\n").at(-1).trim();let m;if((m=/^branch \w+ (\w+)\([^)]*\) (\w+)\([^)]*\)$/.exec(t)))todo.push(...m.slice(1));else need(/^ret\(/.test(t),"normal CFG return "+n);}
const reached=[...seen].sort();need(JSON.stringify(reached)===JSON.stringify(["b15","protocol_existing","protocol_invalid","protocol_nonzero"]),"complete already-public suffix");
const calls=[...new Set(reached.flatMap(n=>[...blocks[n].matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1])))].sort();need(JSON.stringify(calls)===JSON.stringify(["getw","native_softmin_protocol_public_count","putw","terror"]),"no acquire/slot mutation in suffix");
need(blocks.b15.includes("public_word:u64 = select(already_public,previous_public_word,v163)")&&blocks.b15.includes('v165:u64 = const() {"value":192}')&&blocks.b15.includes("ret(v167)"),"preserve publicword and return original handle");
need(F.main3722retain_grad_get.includes('{"function":"native_softmin_protocol_public_acquire"}'),"separate selected getter acquires");
for(const n of ["ranknmmad3128_selected","main3692dag_ranknf32dag_selected"])need(F[n].includes('v8:u64 = const() {"value":25}')&&F[n].includes("v9:bool = compare.eq(v7,v8)"),"selected matmul kind "+n);
const py=R.complete_tensor_source,profile=JSON.parse(R.complete_profile),prior=JSON.parse(R.complete_parent_profile);
for(const k of ["source","native","Owner","helper_sources","dtype_values"])need(JSON.stringify(profile[k])===JSON.stringify(prior[k]),"unchanged binding "+k);
need(profile.domain.creation==="public1 with boolean requires_grad"&&profile.domain.add==="public2 operation1"&&profile.domain.sum==="public4 operation7"&&profile.autograd_contract.ordinary_add_and_sum_only===true,"finite closed operation domain");
const gs=py.indexOf("    def _grad(self, value):"),ge=py.indexOf("    def _clear_grad",gs),grad=py.slice(gs,ge),cs=ge,ce=py.indexOf("    def _close_tensor",cs),clear=py.slice(cs,ce);
need(gs>=0&&ge>gs&&ce>cs,"complete grad/clear methods");
need(grad.indexOf("self._drain_locked()")<grad.indexOf("self._exchange_locked([(91, value._handle)])"),"drain before91");
need(grad.includes("reference = self._handles.get(handle)")&&grad.includes("existing = reference()")&&grad.indexOf("return existing")<grad.indexOf("self._adopt_locked(record)"),"reuse one live wrapper");
need(grad.includes('fact["requires_grad"] == 0'),"first-order gradient guard");
need(clear.includes("self._exchange_locked([(92, value._handle, 0)])")&&!clear.includes("_release_locked")&&!clear.includes("_handles.pop"),"clear leaves held wrapper tracked");
need(py.includes("self._runtime, self._handle, self._closed = runtime, handle, False")&&py.includes("weakref.finalize(self, _queue_release, weakref.ref(runtime), handle)")&&py.includes("self._handles[handle] = weakref.ref(value)"),"strong Runtime and weak reverse links");
const queue=py.slice(py.indexOf("def _queue_release("),py.indexOf("\n\nclass Tensor:"));need(queue.includes("runtime._pending.append(handle)")&&!queue.includes("_exchange")&&!queue.includes(".close("),"GC callback no I/O");
for(const marker of ["    def _release_locked(","    def _drain_locked(","    def _terminate_after_failure(","    def close(self):","    def __del__(self):"]){const a=R.complete_parent_tensor_source.slice(R.complete_parent_tensor_source.indexOf("class Runtime:")),b=py.slice(py.indexOf("class Runtime:"));function cut(x){const p=x.indexOf(marker);need(p>=0,"lifecycle method "+marker);const q=x.indexOf("\n    def ",p+marker.length),e=x.indexOf("\ndef ",p+marker.length);return x.slice(p,q>=0?q:e>=0?e:x.length).trimEnd();}need(cut(a)===cut(b),"whole unchanged lifecycle "+marker);}
for(const n of ["gradient_unbind","ua2019_gradient_reference_release","node_release"])need(!F[n].includes('{"value":200}'),"direct private release does not address200 "+n);
need(F.gradient_unbind.includes('{"value":384}')&&F.gradient_unbind.includes('{"value":392}')&&F.gradient_unbind.includes('{"value":360}'),"clear384/392/360");
need(F.ua2019_gradient_reference_release.includes('{"value":400}')&&F.node_release.includes('{"value":208}'),"private counts400/208");
need(F.unifiedhalf2876_previous_gradient_assign.includes('v5:u64 = const() {"value":4}')&&F.unifiedhalf2876_previous_gradient_assign.includes('{"function":"f64ad_previous_gradient_assign"}'),"F64 dispatch retains F32 legacy path");
need(F.f64ad_previous_gradient_assign.includes('v24:u64 = call(v16,v17) {"function":"gradient_unbind"}'),"zero gradient directly unbinds");
need((F.graph_collect_since.match(/\{"value":200\}/g)||[]).length===3,"all three GC scans check public200");
need(profile.source_only===true&&profile.public_Tensor_API_executed===false&&profile.full_frontend_qualified===false,"no runtime claim");
return{schema:"heptatorch.tensor-public91-lifecycle-peer.v1",status:"PASS_LIMITED_SOURCE",checks:checks.length,complete_checks:checks,input_pins:P.pins,whole_current_API:U.identity(py),whole_current_profile:U.identity(R.complete_profile),publication_reachable_blocks:reached,publication_direct_calls:calls,complete_findings:P.complete_findings,scope:P.scope,actual_Python_native_Torch_VM_executed:false,production_modified:false};
};