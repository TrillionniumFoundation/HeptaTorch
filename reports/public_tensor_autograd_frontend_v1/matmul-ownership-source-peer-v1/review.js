function reviewCurrent3777MatmulGradientOwnership(input,planRaw,U){
 const checks=[],cuts={};function need(ok,name,detail){if(!ok)throw Error(name);checks.push({name,...(detail===undefined?{}:{detail})});}
 function id(raw,pin,name){const x=U.identity(raw);need(x.bytes===pin.bytes&&x.sha256===pin.sha256,name,x);}
 id(planRaw,{bytes:1093944,sha256:"abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888"},"whole fixed plan");
 id(input.complete_ABI,{bytes:538778,sha256:"f1ef869151b355b42788920f4254ce3b80668f01f62f4a4d0b322a727a1c9811"},"whole fixed ABI92");
 id(input.complete_runtime,{bytes:37951,sha256:"75f826d30f9d7279cdb99c5b5fd9215d9ae3d0f4a5644c700d43eba67252e64c"},"whole fixed Runtime");
 need(input.source_commit==="150acb9d2f3009f8a2fb87c437849f3e9c785f96","published current Runtime");
 const plan=JSON.parse(planRaw),abi=JSON.parse(input.complete_ABI),units={};
 need(input.complete_units.length===5,"five complete modules");
 for(const row of input.complete_units){const p=plan.unit_storage_receipts.find(x=>x.name===row.origin.name);need(p&&JSON.stringify(p)===JSON.stringify(row.origin),"immutable module roster "+row.origin.name);id(row.raw,p,"whole module "+p.name);need(!units[p.name],"unique module");units[p.name]=row.raw;}
 need(abi.complete_selected_functions.length===92,"all ABI92 functions present");
 for(const row of abi.complete_selected_functions){id(row.body,row,"ABI complete body "+row.name);const mod=row.module.split("/").at(-1).replace(/\.hepta$/,"");if(units[mod]!==undefined)need(units[mod].slice(row.offset,row.offset+row.body.length)===row.body,"exact body coordinates "+row.name);}
 function select(name){if(cuts[name])return cuts[name];const old=abi.complete_selected_functions.find(x=>x.name===name);if(old){cuts[name]={name,module:old.module,offset:old.offset,body:old.body,bytes:old.bytes,sha256:old.sha256};return cuts[name];}
 const u=plan.unit_roster.find(x=>x.complete_defined_function_order.includes(name));need(u&&units[u.name]!==undefined,"complete origin module "+name);const raw=units[u.name],marker="\nfn "+name+"(",a=raw.indexOf(marker),start=a>=0?a+1:raw.startsWith("fn "+name+"(")?0:-1;need(start>=0&&raw.indexOf(marker,start)===-1,"unique definition not external "+name);const end=raw.indexOf("\nend\n",start);need(end>=0,"complete definition end "+name);const body=raw.slice(start,end+5);return cuts[name]={name,module:u.name,offset:start,body,...U.identity(body)};}
 function block(name,label){const raw=select(name).body,a=raw.indexOf("\nblock "+label+"(");need(a>=0,"exact block "+name+"."+label);const b=raw.indexOf("\nblock ",a+1);return raw.slice(a,b<0?raw.lastIndexOf("\nend\n"):b);}
 need(input.names.length===25&&new Set(input.names).size===25,"exact complete25 sources");input.names.forEach(select);
 need(input.clauses.length===30,"all30 evidence clauses");
 for(const [name,clause,meaning]of input.clauses)need(select(name).body.includes(clause),meaning,{name,clause});
 const d=block("softmin_protocol_previous_command","b101"),q=block("softmin_protocol_previous_command","b102");
 need(d.includes('v1595:u64 = const() {"value":32}')&&d.includes("compare.eq(v1588,v1595)")&&d.includes("branch v1596 b102("),"exact public32 branch");
 need(q.includes('call(v1599,v1604,v1605) {"function":"ranknf32dag_public_matmul"}'),"resolved pair dispatch");
 const low=block("main3692dag_ranknf32dag_selected","ranks");
 need(low==='\nblock ranks(ranks_s:mutbuf,ranks_a:u64,ranks_b:u64)\n  v47:u64 = const() {"value":1}\n  ret(v47)',"lowrank DAG selector rank block has no rank exclusion");
 const selected=select("main3692dag_ranknf32dag_selected").body;
 for(const c of ['v8:u64 = const() {"value":25}','v10:u64 = const() {"value":32}','v15:u64 = const() {"value":576}','v20:bool = compare.eq(v18,v19)','v30:bool = compare.gt(v25,v29)','v31:bool = compare.lt(v25,parents_node)','v34:bool = compare.lt(v28,parents_node)'])need(selected.includes(c),"current kind/grad/dtype/parent condition",{clause:c});
 const empty=block("main3722retain_grad_get","empty"),retain=block("main3722retain_grad_get","retain");
 need(empty.includes('a9:u64 = const() {"value":0}')&&empty.includes("ret(a9)"),"empty selected binding gives no reference");
 need(retain.includes('a18:u64 = const() {"value":1}')&&retain.includes('call(s_retain,g_retain,a18) {"function":"native_softmin_protocol_public_acquire"}'),"existing selected binding acquires exactly one");
 const raw=input.complete_runtime,a=raw.indexOf("    def _grad(self, value):"),b=raw.indexOf("\n    def ",a+1);need(a>=0&&b>a,"complete Runtime gradient method");const method=raw.slice(a,b);
 need(method.includes('self._exchange_locked([(91, value._handle)])'),"Runtime native91");
 need(method.indexOf("self._drain_locked()")<method.indexOf("self._exchange_locked"),"drain before publication");
 const start=method.indexOf("            if reference is not None:"),end=method.indexOf("            result = self._adopt_locked(record)");need(start>=0&&end>start,"complete cached branch");const seen=method.slice(start,end);
 need(seen.includes("return existing")&&!seen.includes("_exchange_locked")&&!seen.includes("_release_locked"),"cached wrapper has no extra reference balancing");
 need(raw.includes('def _clear_grad(self, value):')&&!raw.includes('def retain_grad('),"current clear-only API no retain_grad");
 need(abi.scope.selected_matmul_or_DAG_getter_not_admitted===true,"old ABI explicitly excludes selected matmul getters");
 return {schema:"heptatorch.public-tensor.matmul-gradient-ownership-source-peer.v1",status:"PASS_FINITE_SOURCE_REVIEW_WITH_CONDITIONAL_OWNERSHIP_REQUIREMENT",source:abi.source,Owner:abi.Owner,source_commit:input.source_commit,complete_inputs:{plan:U.identity(planRaw),ABI:U.identity(input.complete_ABI),Runtime:U.identity(raw),modules:input.complete_units.map(x=>x.origin)},checks_passed:checks.length,checks,complete_functions:Object.values(cuts),complete_runtime_grad_method:method,conclusions:{lowrank_alone_does_not_prove_canonical91:true,public32_creates_native_kind25:true,selected_nonempty_existing_gradient_getter_acquires_one:true,selected_empty_binding_returns_zero:true,ordinary_canonical_path_must_not_be_unconditionally_dropped:true,existing_cached_wrapper_does_not_balance_selected_acquire:true,full_new_matmul_binding_population_reachability_proved:false,actual_reference_leak_observed:false,implementation_requirement:"When the admitted domain exposes a nonempty selected matmul gradient, account for each acquired native reference. Reusing the same Python wrapper needs a source-proven extra-reference release without evicting its registry entry, or another explicitly owned wrapper policy. A closed no-retain API may keep this binding empty only after that invariant is independently proved; rank<=4 is insufficient.",frozen_current_Runtime_unchanged:true},execution:{Python:false,HIA:false,native:false,Torch:false,Owner_simulation:false,full_transitive_graph_or_math_reproof:false,actual_qualification_transferred:false}};
}