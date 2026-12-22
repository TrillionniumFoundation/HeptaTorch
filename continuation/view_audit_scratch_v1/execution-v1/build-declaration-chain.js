async function buildActualFailureRepairDeclarations(I,H,readWhole,capture){
 const clone=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const eq=(a,b)=>{const s=x=>Array.isArray(x)?x.map(s):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,s(x[k])])):x;return JSON.stringify(s(a))===JSON.stringify(s(b));};
 const checks=[],reads=[],outputs=[],local=new Map(),programs={};
 function need(v,s){if(!v)throw Error(s);checks.push(s);}
 async function take(p){const raw=local.has(p.blob_sha)?local.get(p.blob_sha):await readWhole(p);need(typeof raw==="string","whole input text");const got=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]),"whole input identity "+(p.path||p.blob_sha));reads.push(clone(p));return raw;}
 async function json(p){return JSON.parse(await take(p));}
 function out(role,path,raw){const p={path,...H.identity(raw)};need(!outputs.some(x=>x.pin.path===path),"unique complete output path");local.set(p.blob_sha,raw);outputs.push({role,pin:p});capture({role,pin:p,raw});return p;}
 function jout(role,path,x){return out(role,path,enc(x));}
 async function old(name){return json(I.baseline_inputs[name]);}
 const names={original:"buildOriginalPopulationDeclarations4005",root19:"buildRoot19ExecutionDeclaration",scalar:"buildScalar61ExecutionDeclaration",saved:"buildRetainedRootDiagnosticDeclaration",view:"buildF64ViewNumericsExecution"};
 need(I.schema==="heptatorch.actual-failure-repair.declaration-chain-input.v1","exact input schema");
 need(/^[0-9a-f]{40}$/.test(I.source_commit)&&/^[0-9a-f]{40}$/.test(I.source_tree),"real source publication identifiers required");
 need(typeof I.prefix==="string"&&I.prefix.startsWith("continuation/")&&I.prefix.endsWith("/")&&!I.prefix.split("/").includes(".."),"bounded evidence prefix");
 for(const [key,name]of Object.entries(names))programs[key]=Function(await take(I.builders[key])+";return "+name)();
 const P=await json(I.public_contract),S=await json(I.source_contract),N=await json(I.native_contract),handoff=await json(I.proof_handoff);
 need(eq(P.source_contract,pin(I.source_contract))&&eq(P.native_contract,pin(I.native_contract))&&eq(N.source_contract,pin(I.source_contract))&&eq(P.candidate_source,S.source)&&eq(N.candidate_source,S.source),"complete same-image source/native/public chain");
 need(handoff.schema==="heptatorch.complete-proof-parts-chain.production-handoff.v1"&&handoff.production.length===6&&handoff.execution_complete_source_derivations.length===3,"six exact source successors and three complete inverse bodies");
 const original=await old("original");
 original.public_installation_contract=pin(I.public_contract);original.source_publication_commit=I.source_commit;
 original.source_publication_provenance={commit:I.source_commit,tree:I.source_tree,source:I.source_provenance};
 original.current_required_units=[19,49,51,53].map(n=>{const p=S.complete_units.find(x=>x.name.endsWith("_"+n));need(!!p,"whole required current unit "+n);return pin(p);});
 for(const row of handoff.production){
   await take(row.after);
   if(row.role.startsWith("typed/")){const i=original.typed_code.findIndex(p=>p.path===row.path);if(i<0){need(row.role==="typed/check_source","only the new typed checker role");original.typed_code.push(pin(row.after));}else{need(eq(pin(original.typed_code[i]),pin({...row.before,path:row.path})),"exact typed beforeimage");original.typed_code[i]=pin(row.after);}}
   else {const roles=Object.keys(original.execution_modules).filter(k=>original.execution_modules[k].path===row.path);need(roles.length===1&&eq(pin(original.execution_modules[roles[0]]),pin({...row.before,path:row.path})),"exact original execution beforeimage");original.execution_modules[roles[0]]=pin(row.after);}
 }
 original.complete_source_derivations=handoff.execution_complete_source_derivations.map(p=>({...pin(p),rows_field:p.rows_field}));
 jout("original_input",I.prefix+"complete-original-populations-input.json",original);
 const O=await programs.original(original,take,H);for(const x of O.outputs)out(x.role,x.pin.path,x.complete_utf8);
 const receipts={original:jout("original_return",I.prefix+"complete-original-populations-return.json",O)},roles={E:O.execution_contract,T:O.typed_contract,B:O.image_binding,pending:O.pending_image_binding};
 const E=JSON.parse(local.get(roles.E.blob_sha)),T=JSON.parse(local.get(roles.T.blob_sha));
 need(E.complete_derived_source_paths.length===13&&new Set(E.complete_derived_source_paths).size===13&&eq(T.module_roles,handoff.preserved.typed_module_roles),"thirteen complete derived paths and seventeen unchanged typed module roles");
 const parent=handoff.production.find(x=>x.role==="original/mse_run").after;
 const root19=await old("root19");root19.source_publication_commit=I.source_commit;
 Object.assign(root19.roles,{publicC:pin(I.public_contract),parent_execution:pin(roles.E),parent_gate:pin(parent)});
 jout("root19_input",I.prefix+"complete-reductions19-input.json",root19);
 const R=await programs.root19(root19,take,H);roles.R19=out("root19",R.output.path,R.output.complete_utf8);receipts.root19=jout("root19_return",I.prefix+"complete-reductions19-return.json",R);
 const scalar=await old("scalar");scalar.source_publication_commit=I.source_commit;
 Object.assign(scalar.roles,{publicC:pin(I.public_contract),sourceC:pin(I.source_contract),native_template:pin(P.native_template),installed_spec:pin(P.installed_package["heptatorch/profiles/training-source-spec.json"]),parent_execution:pin(roles.E),parent_mse_gate:pin(parent),parent_reductions19_execution:pin(roles.R19)});
 jout("scalar_input",I.prefix+"complete-scalar61-input.json",scalar);
 const L=await programs.scalar(scalar,take,H);roles.scalar=out("scalar",L.output.path,L.output.complete_utf8);receipts.scalar=jout("scalar_return",I.prefix+"complete-scalar61-return.json",L);
 const saved=await old("saved");saved.source_publication_commit=I.source_commit;
 need(saved.roles.worker.blob_sha==="99d95f7d1b225fa4c69f15ea54752fb465d7bb79"&&I.saved_worker.blob_sha==="cac9157fc47599b5890867d27b9f8cc89f4cda0c","exact Saved worker before and after");
 Object.assign(saved.roles,{publicC:pin(I.public_contract),scalar_execution:pin(roles.scalar),installation_common:scalar.roles.installation_common,worker:pin(I.saved_worker)});
 jout("saved_input",I.prefix+"complete-saved-input.json",saved);
 const A=await programs.saved(saved,take,H);roles.saved=out("saved",A.output.path,A.output.complete_utf8);receipts.saved=jout("saved_return",I.prefix+"complete-saved-return.json",A);
 const view=await old("view");view.source_publication_commit=I.source_commit;
 Object.assign(view.roles,{public_contract:pin(I.public_contract),scalar_execution:pin(roles.scalar),native_template:pin(P.native_template),source_contract:pin(I.source_contract),actual_view_unit:pin(S.complete_units.find(x=>x.name.endsWith("_50")))});
 jout("view_input",I.prefix+"complete-view5-input.json",view);
 const bodies={};for(const [key,p]of Object.entries(view.roles))bodies[key]=await take(p);
 const V=programs.view(view,bodies,H);roles.view=out("view",V.diagnostic.pin.path,V.diagnostic.complete_raw);receipts.view=jout("view_return",I.prefix+"complete-view5-return.json",V);receipts.view_interface=out("view_interface",I.prefix+"view5-integration-interface.json",V.integration_interface.complete_raw);
 need(R.checks===120&&L.checks===148&&A.checks===65&&V.checks===49,"unchanged complete downstream SOURCE check counts");
 return {schema:"heptatorch.actual-failure-repair.declaration-chain-return.v1",status:"SOURCE_ONLY_COMPLETE_DECLARATIONS",roles,receipts,outputs,builders:I.builders,complete_input_reads:reads,complete_checks:checks,source_publication:{commit:I.source_commit,tree:I.source_tree},counts:{original135:135,typed126:126,fixed_reference21:21,nativeMSE15:15,shared1:1,original_comparisons:554,root19:R.checks,scalar:L.checks,saved:A.checks,view:V.checks},actual_CPython:false,actual_native:false,actual_Torch:false};
}
