async function reviewOriginalPopulationLoanDeclarations(input,readWhole,H){
 const checks=[],reads=[],cache=new Map();
 function eq(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));if(typeof a==="object"){const k=Object.keys(a).sort(),l=Object.keys(b).sort();return eq(k,l)&&k.every(x=>eq(a[x],b[x]));}return false;}
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 async function read(p){if(cache.has(p.blob_sha))return cache.get(p.blob_sha);const raw=await readWhole(p),id=H.identity(raw);need(id.blob_sha===p.blob_sha&&id.bytes===p.bytes&&id.sha256===p.sha256,"complete physical "+p.path);reads.push({pin:p,complete_identity:id});cache.set(p.blob_sha,raw);return raw;}
 const json=async p=>JSON.parse(await read(p));
 const D=await json(input.complete_return),G=await json(input.fixed_input),E=await json(D.execution_contract),T=await json(D.typed_contract),B=await json(D.image_binding),U=await json(D.pending_image_binding),I=await json(G.public_installation_contract),P=await json(G.original_public_contract),T0=await json(G.original_typed_contract),S=await json(I.source_contract),N=await json(I.native_template);
 for(const x of D.outputs)need(await read(x.pin)===x.complete_utf8,"whole physical generation output "+x.role);
 need(D.actual_native===false&&D.actual_CPython===false&&D.actual_Torch===false,"no execution in SOURCE generation");
 for(const k of ["candidate_source","source_population","packing_strategy","runtime_source_profile","source_contract","native_contract","native_template","runtime_source","installed_package","optimizer_sources","f64_mse_mean","f64_mse_reductions","complete_lowlevel_interface"])need(eq(E[k],I[k]),"exact installation/execution "+k);
 for(const k of ["population_order","populations","actual_gate","MSE_actual_gate","typed_policy","clone_contract","new_training_default_policy","population_modules","reference_dependencies","pinned_Torch_source_tag","pinned_Torch_source_files","pinned_Torch_complete_source_bundle"])need(eq(E[k],P[k]),"whole original numerical/custody field "+k);
 need(eq(E.historical_original_cumsum126_gate,P.cumsum126_gate)&&E.original_gate_populations_replaced===false,"old126 history and no replaced population");
 for(const k of ["population","combined_population","families","original_limits","timeouts","comparison"])need(eq(T[k],T0[k]),"whole original typed126 "+k);
 for(const [role,pin] of Object.entries(P.mse_modules))if(!["worker","supervisor","original_reader"].includes(role))need(eq(pin,E.mse_modules[role]),"whole unchanged MSE producer "+role);
 need(eq(S.source,N.candidate_source)&&eq(S.source,E.candidate_source)&&eq(N.source_contract,E.source_contract),"one exact loan source/native image");
 need(eq(E.public_installation_contract,G.public_installation_contract)&&eq(B.public_contract,E.public_installation_contract),"separate public installation identity");
 for(const k of ["source_contract","native_contract"])need(eq(B[k],E[k])&&eq(T.required_current_image[k],E[k]),"typed exact current "+k);
 need(B.source_publication_commit===input.source_publication_commit&&B.source_publication_commit===G.source_publication_commit,"actual published loan source commit");
 need(U.source_publication_commit===null&&U.source_contract===null&&U.native_contract===null&&U.public_contract===null&&U.installed_roles===null,"pending declaration independently remains unqualified");
 const names=Object.keys(T0.required_HIA_bodies).sort();need(names.length===9&&eq(names,Object.keys(T.required_HIA_bodies).sort())&&eq(B.required_HIA_bodies,T.required_HIA_bodies)&&eq(U.required_HIA_bodies,T.required_HIA_bodies),"all nine exact current bodies");
 for(const name of names){const x=D.complete_required_HIA_body_bindings[name];need(eq(x.body_identity,T.required_HIA_bodies[name])&&x.end-x.start===x.body_identity.bytes&&S.complete_units.some(p=>p.path===x.unit.path&&["blob_sha","bytes","sha256"].every(k=>p[k]===x.unit[k])),"exact actual unit/range "+name);}
 need(E.native_template.path!==E.native_contract.path&&["blob_sha","bytes","sha256"].every(k=>E.native_template[k]===E.native_contract[k]),"entire immutable template and active path are distinct roles");
 need(!(E.native_contract.path in E.basis_files)&&!(E.native_contract.path in E.production_files)&&!(E.native_contract.path in T.basis_files),"no fixed canonical active-native input");
 need(E.python_compile_population.length===22&&eq(E.python_compile_population,Object.keys(E.production_files).filter(p=>p.endsWith(".py")).sort()),"all22 actual Python entries");
 const expected={original135:[135,270,12],typed126:[126,252,10]},counts=E.original_population_execution;
 for(const[k,v]of Object.entries(expected))need(eq([counts[k].cases,counts[k].comparisons,counts[k].processes],v),"complete required count "+k);
 need(eq([counts.MSE_shared.fixed_reference_cases,counts.MSE_shared.native_MSE_cases,counts.MSE_shared.shared_cases,counts.MSE_shared.comparisons,counts.MSE_shared.processes],[21,15,1,32,6]),"fixed21/native15/shared1/32/6");
 const checker=await read(E.execution_modules.source_checker),control=await read(G.typed_code.find(p=>p.path.endsWith("/source_controls.py"))),run=await read(E.mse_modules.supervisor);
 need(checker.includes('native=C.decode(read_pin(inputs,spec["native_template"]))')&&!checker.includes('native=C.decode(read_pin(inputs,spec["native_contract"]))'),"actual SOURCE checker uses complete immutable template");
 need(control.includes('profile="'+E.runtime_source_profile+'"'),"explicit typed NON_NATIVE fixture current profile");
 need(run.includes("def prior_populations(C,inputs,spec,original135,typed126,proof):"),"unchanged six-argument actual prior helper");
 for(const k of ["original135","typed126","MSE_shared"])need(run.includes(counts[k].status),"actual strict terminal "+k);
 need(E.native_execution_enabled===false&&E.actual_native_qualification===null&&E.actual_Torch_qualification===null&&!E.old_image_qualification_transferred,"no actual qualification declared");
 return {schema:"heptatorch.original-populations-loan.finite-source-review.v1",status:"PASS_FINITE_FINAL_SOURCE_DECLARATIONS",checks,assertions:checks.length,complete_input_reads:reads,execution_contract:D.execution_contract,typed_contract:D.typed_contract,image_binding:D.image_binding,counts,actual_CPython:false,actual_native:false,actual_Torch:false,original_populations_executed:false,whole64_graph_repeated:false};
}