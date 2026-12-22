async function buildCombined60R4(params,H,IO,load,store){
 const clone=x=>JSON.parse(JSON.stringify(x)),norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const outputs=[],prefix=params.prefix;
 async function save(path,raw){const p=await IO.put(path,raw);outputs.push(p);return p;}
 async function json(path,value){return save(path,JSON.stringify(value,null,2)+"\n");}
 if(!/^[0-9a-f]{40}$/.test(params.sourceCommit))throw Error("real source publication required");
 const dynamic=["public_contract","execution_contract","typed_contract","image_binding","reductions19","scalar61","saved_diagnostic","view5_diagnostic","source_native_map","source_contract","native_contract","workspace_config","workspace_activation","workspace_controls","toolchain_controller","unit49_diagnostic","native_prepare","native_gate","installer","installation_source_checker","original_source_checker"];
 if(JSON.stringify(Object.keys(params.roles).sort())!==JSON.stringify([...dynamic].sort()))throw Error("all twenty-one current roles required");
 const input=clone(load("R3:Counter57Input"));input.source_publication_commit=params.sourceCommit;
 for(const role of dynamic)input.roles[role]=norm(params.roles[role]);
 const inputPin=await json(prefix+"workflow-base57/fixed-input.json",input),bodies={};
 const reads=await Promise.allSettled(Object.entries(input.roles).map(async([role,pin])=>{bodies[role]=await IO.read(pin);}));
 for(const r of reads)if(r.status!=="fulfilled")throw r.reason;
 const builder=load("R4:CombinedBase57Builder");
 const result=Function(builder.raw+";return buildView44CombinedWorkflow")()(input,bodies,H);
 store("R4:Base57Result",result);
 const originalReturn=await json(prefix+"workflow-base57/complete-original-return.json",result);
 if(result.status!=="PASS_SOURCE_DERIVATION_ONLY_ACTUAL_WORKFLOW_PENDING"||result.workflow_derivation.whole_inverse_equals_before!==true||result.workflow_derivation.current_steps!==57)throw Error("original complete base57 derivation");
 const wfPhysical=await save(prefix+"workflow-base57/complete-base-workflow.yml",result.workflow.complete_raw);
 const mapPhysical=await save(prefix+"workflow-base57/complete-base-downstream-inputs.json",result.downstream_inputs.complete_raw);
 if(!IO.eq(wfPhysical,{blob_sha:result.workflow.pin.blob_sha,bytes:result.workflow.pin.bytes,sha256:result.workflow.pin.sha256})||!IO.eq(mapPhysical,{blob_sha:result.downstream_inputs.pin.blob_sha,bytes:result.downstream_inputs.pin.bytes,sha256:result.downstream_inputs.pin.sha256}))throw Error("whole base57 output identities");
 const oldRaw=load("R3:CombinedWrapperCode"),before=load("R3:subInterface").pin,after=norm(params.subInterfacePin);
 const oldGuard='same(pins.integration,{path:'+JSON.stringify(before.path)+',\n    blob_sha:'+JSON.stringify(before.blob_sha)+',bytes:'+before.bytes+',\n    sha256:'+JSON.stringify(before.sha256)+'},';
 const newGuard='same(pins.integration,{path:'+JSON.stringify(after.path)+',\n    blob_sha:'+JSON.stringify(after.blob_sha)+',bytes:'+after.bytes+',\n    sha256:'+JSON.stringify(after.sha256)+'},';
 if(oldRaw.split(oldGuard).length!==2)throw Error("unique old strict interface guard");
 const wrapper=oldRaw.replace(oldGuard,newGuard);
 if(wrapper.split(newGuard).length!==2||wrapper.replace(newGuard,oldGuard)!==oldRaw)throw Error("complete interface guard inverse");
 const wrapperPin=await save(prefix+"combined60/extend-combined57.js",wrapper);
 const guardReview=await json(prefix+"combined60/complete-wrapper-guard-inverse.json",{schema:"heptatorch.combined57-sub12.exact-interface-refresh.v1",before_program:H.identity(oldRaw),after_program:wrapperPin,before_guard:oldGuard,after_guard:newGuard,whole_inverse_equal:true,interface:after,identity_helper_replay:load("R4:CombinedIdentityAdapterReview")});
 const current=clone(load("R3:CombinedInput")),replacement={base_workflow:result.workflow.pin,base_map:result.downstream_inputs.pin,integration:after,diagnostic:params.subDiagnosticPin,typed_contract:params.roles.typed_contract};
 current.roles=current.roles.map(row=>({role:row.role,...norm(replacement[row.role]||row)}));
 const currentPin=await json(prefix+"combined60/actual-input.json",current),whole={};
 const more=await Promise.allSettled(current.roles.map(async row=>{whole[row.role]=await IO.read(row);}));
 for(const r of more)if(r.status!=="fulfilled")throw r.reason;
 const U={identity(raw){const v=H.identity(raw);return{bytes:v.bytes,sha256:v.sha256};}},git=(raw)=>H.identity(raw).blob_sha;
 const final=Function(wrapper+";return extendCombined57Sub12")()(current,row=>whole[row.role],U,git);
 store("R4:Combined60Result",final);
 const completeFinal=await json(prefix+"combined60/complete-original-return.json",final);
 if(final.summary.before_steps!==57||final.summary.after_steps!==60||!final.inverse.all_original_57_steps_recovered||!final.inverse.all_original_source_rows_preserved||final.summary.max_run_bytes>21000)throw Error("complete original60 inverse and limits");
 for(const out of final.outputs){const p=await save(out.pin.path,out.complete_utf8);if(!IO.eq(p,out.pin))throw Error("whole final60 output identity");}
 const workflow=final.outputs.find(o=>o.pin.path.endsWith(".yml")),map=final.outputs.find(o=>o.pin.path.endsWith("downstream-inputs.json"));
 if(!workflow||!map)throw Error("complete final60 pair");
 const inverse=await json(prefix+"combined60/complete-workflow-inverse.json",final.inverse);
 store("R4:Base57Input",input);store("R4:Combined60Input",current);
 store("R4:Combined60Workflow",{pin:workflow.pin,raw:workflow.complete_utf8});
 store("R4:Combined60Map",{pin:map.pin,raw:map.complete_utf8,value:JSON.parse(map.complete_utf8)});
 store("R4:Combined60Pins",outputs);
 return{workflow:workflow.pin,downstream:map.pin,base57_input:inputPin,base57_return:originalReturn,wrapper:wrapperPin,guard_inverse:guardReview,input:currentPin,complete_return:completeFinal,inverse,checks:[result.checks,final.check_count],summary:final.summary,outputs};
}
