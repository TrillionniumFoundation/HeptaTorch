async function buildPureMathRelocationDeclarationsR5(params,H,IO,load,store){
 const clone=x=>JSON.parse(JSON.stringify(x)),norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const outputs=[],receipts={},prefix=params.prefix;
 async function save(path,raw){const pin=await IO.put(path,raw);outputs.push(pin);return pin;}
 async function json(path,value){return save(path,JSON.stringify(value,null,2)+"\n");}
 const oldBatch=load("R3:DeclarationBatch");
 async function priorInput(name){const p=oldBatch.outputs.find(x=>x.path.endsWith("/"+name));if(!p)throw Error("current R3 input missing "+name);return JSON.parse(await IO.read(p));}
 function builder(key,name){return Function(load(key).raw+";return "+name)();}
 const {publicPin,sourcePin,nativePin,sourceCommit,sourceTree}=params;
 const P=JSON.parse(await IO.read(publicPin)),S=JSON.parse(await IO.read(sourcePin));
 if(P.source_contract.blob_sha!==sourcePin.blob_sha||P.native_contract.blob_sha!==nativePin.blob_sha)throw Error("counter public/source/native mismatch");
 const original=await priorInput("complete-original-populations-input.json");
 original.public_installation_contract=norm(publicPin);original.source_publication_commit=sourceCommit;
 original.source_publication_provenance={commit:sourceCommit,tree:sourceTree,source:"Actual complete SOURCE snapshot of the six intact pure-math body relocations over the jointly composed one-sided Sub and MSE binary queue. All publication commit and tree fields are the independently created and whole-GET verified Git objects supplied for this exact successor."};
 original.current_required_units=[19,49,51,53].map(n=>{const p=S.complete_units.find(x=>x.name.endsWith("_"+n));if(!p)throw Error("unit missing");return norm(p);});
 const originalInput=await json(prefix+"complete-original-populations-input.json",original);
 const O=await builder("R2:original-builder.js","buildOriginalPopulationDeclarations4005")(original,p=>IO.read(p),H);
 store("R4:OriginalResult",O);for(const out of O.outputs)await save(out.pin.path,out.complete_utf8);
 receipts.original=await json(prefix+"complete-original-populations-return.json",O);
 const roles={E:O.execution_contract,T:O.typed_contract,B:O.image_binding,pending:O.pending_image_binding};
 const root19BuilderPin=params.root19BuilderPin;if(!root19BuilderPin)throw Error("exact R4 Root19 builder required");const root19Code=await IO.read(root19BuilderPin);
 const root19Input=await priorInput("complete-reductions19-input.json");
 root19Input.source_publication_commit=sourceCommit;root19Input.roles.publicC=norm(publicPin);root19Input.roles.parent_execution=norm(roles.E);
 await json(prefix+"complete-reductions19-input.json",root19Input);
 const R=await Function(root19Code+";return buildRoot19ExecutionDeclaration")()(root19Input,p=>IO.read(p),H);store("R4:Root19Result",R);
 roles.R19=await save(R.output.path,R.output.complete_utf8);receipts.root19=await json(prefix+"complete-reductions19-return.json",R);
 const scalarInput=await priorInput("complete-scalar61-input.json");scalarInput.source_publication_commit=sourceCommit;
 Object.assign(scalarInput.roles,{publicC:norm(publicPin),sourceC:norm(sourcePin),native_template:norm(P.native_template),installed_spec:norm(P.installed_package["heptatorch/profiles/training-source-spec.json"]),parent_execution:norm(roles.E),parent_reductions19_execution:norm(roles.R19)});
 await json(prefix+"complete-scalar61-input.json",scalarInput);
 const L=await builder("R2:scalar-builder.js","buildScalar61ExecutionDeclaration")(scalarInput,p=>IO.read(p),H);store("R4:ScalarResult",L);
 roles.scalar=await save(L.output.path,L.output.complete_utf8);receipts.scalar=await json(prefix+"complete-scalar61-return.json",L);
 const savedInput=await priorInput("complete-saved-input.json");savedInput.source_publication_commit=sourceCommit;
 Object.assign(savedInput.roles,{publicC:norm(publicPin),scalar_execution:norm(roles.scalar),installation_common:scalarInput.roles.installation_common});
 await json(prefix+"complete-saved-input.json",savedInput);
 const A=await builder("R2:saved-builder.js","buildRetainedRootDiagnosticDeclaration")(savedInput,p=>IO.read(p),H);store("R4:SavedResult",A);
 roles.saved=await save(A.output.path,A.output.complete_utf8);receipts.saved=await json(prefix+"complete-saved-return.json",A);
 const viewInput=await priorInput("complete-view5-input.json");viewInput.source_publication_commit=sourceCommit;
 Object.assign(viewInput.roles,{public_contract:norm(publicPin),scalar_execution:norm(roles.scalar),native_template:norm(P.native_template),source_contract:norm(sourcePin),actual_view_unit:norm(S.complete_units.find(x=>x.name.endsWith("_50")))});
 await json(prefix+"complete-view5-input.json",viewInput);
 const viewBodies={},reads=await Promise.allSettled(Object.entries(viewInput.roles).map(async([k,p])=>{viewBodies[k]=await IO.read(p);}));for(const r of reads)if(r.status!=="fulfilled")throw r.reason;
 const V=builder("R2:view-builder.js","buildF64ViewNumericsExecution")(viewInput,viewBodies,H);store("R4:ViewResult",V);
 roles.view=await save(V.diagnostic.pin.path,V.diagnostic.complete_raw);receipts.view=await json(prefix+"complete-view5-return.json",V);receipts.viewInterface=await save(prefix+"view5-integration-interface.json",V.integration_interface.complete_raw);
 const result={roles,outputs,receipts,root19BuilderPin,originalInput,sourceCommit,sourceTree,checks:{original_required_bodies:Object.keys(O.complete_required_HIA_body_bindings).length,original_complete_inputs:O.complete_input_reads.length,root19:R.checks,scalar:L.checks,saved:A.checks,view:V.checks}};
 store("R4:DeclarationBatch",result);return result;
}