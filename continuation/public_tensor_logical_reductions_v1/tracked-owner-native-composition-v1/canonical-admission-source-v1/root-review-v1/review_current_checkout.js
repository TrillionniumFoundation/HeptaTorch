async function reviewCanonicalAdmissionCheckout(H,IO,G,coreReady,wrapperReady,C,W,head,tree){
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(name,v)=>{if(!v)throw Error(name);checks.push({name,pass:true})};
 const F=C.fixture.object,I=W.input.object,P=C.source_profile.object,E=C.execution_contract.object,L=W.closure.object;
 const rows=[...coreReady.object.publication.files,...wrapperReady.object.publication.files],planned=new Map(rows.map(r=>[r.path,r.after]));
 need("31 unique complete candidate publication paths",planned.size===29&&new Set([...planned.keys(),coreReady.pin.path,wrapperReady.pin.path]).size===31);
 for(const r of rows){const f=C[r.role]?.pin.path===r.path?C[r.role]:W[r.role];need("whole candidate payload "+r.path,!!f&&same(H.identity(f.raw),{blob_sha:r.after.blob_sha,bytes:r.after.bytes,sha256:r.after.sha256})&&r.before===null);}
 const parent=JSON.parse(await IO.read(coreReady.object.provenance.original_canonical_fixture));
 need("all854 exact original ordered inputs",F.files.length===862&&same(F.files.slice(0,854),parent.files));
 need("all862 exact core inputs prefix in wrapper",I.files.length===866&&same(I.files.slice(0,862),F.files));
 need("all326 core and328 wrapper complete Python declarations",F.files.filter(p=>p.path.endsWith(".py")).length===326&&I.files.filter(p=>p.path.endsWith(".py")).length===328);
 need("core source exact executable role",same(F.programs.source_controls,coreReady.object.core.source_controls));
 need("wrapper core fixture and execution contract fixed",same(I.fixture,C.fixture.pin)&&same(I.execution_contract,C.execution_contract.pin)&&same(E.fixture,C.fixture.pin)&&same(E.source_program,C.source_controls.pin));
 need("no premature source activation",F.native_execution_enabled===false&&F.admitted_composition===null&&F.native_constructor_enabled===false&&P.native_admission===null&&P.native_constructor_enabled===false);
 need("original854 binary declaration population",F.files.filter(p=>p.path.endsWith(".bin")).length===23&&F.files.filter(p=>p.path.endsWith(".bin")).reduce((n,p)=>n+p.bytes,0)===131192);
 need("one original exact zero binary",F.files.filter(p=>p.bytes===0).length===1&&F.files.find(p=>p.bytes===0).blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391");
 need("two original native cold limits unchanged",same(E.native_boundary.original_two_cold_build_requirement,{objects_per_cold:64,cold_builds:2,build_processes:130,probe_preparations:2,main_relocations:31889,all_calls:45478,probe_relocations:31896,strict_relocation_upper_bound:32768,maximum_stack_path_bytes:8384512,required_stack_upper_bound:8388608,reserved_stack_bytes:4096}));
 need("original8 finite comparison counts unchanged",same(E.native_boundary.finite_original_counts,{collectors:8,calls_per_cold:840,retained_calls_per_cold:768,parser_calls_per_cold:72,reference_comparisons:1680,cold_comparisons:840,native_children:16,reference_children:8,child_seconds:600}));
 need("whole SOURCE control contract",same(F.source_control_contract,C.source_contract.object));
 need("complete distinct native16 and source18 route tables",same(F.source_control_contract.whole_parent_routes,coreReady.object.provenance.complete16_native_public_routes)&&same(F.complete_source_ancestry_routes,coreReady.object.provenance.complete18_SOURCE_ancestry_routes));
 const lines=W.workflow.raw.split("\n"),mark=lines.findIndex(x=>x.trim()==="sparse-checkout: |");need("one exact sparse checkout block",mark>=0&&lines.filter(x=>x.trim()==="sparse-checkout: |").length===1);
 let paths=[];for(let i=mark+1;i<lines.length;i++){if(!lines[i].startsWith("            /"))break;paths.push(lines[i].trim().slice(1));}
 need("all868 exact checkout paths without folder expansion",paths.length===868&&new Set(paths).size===868&&same(paths,L.exact_checkout_paths)&&new Set(L.complete_checkout_rows.map(r=>r.pin.path)).size===868&&same([...paths].sort(),L.complete_checkout_rows.map(r=>r.pin.path).sort()));
 const union=new Map(I.files.map(p=>[p.path,p]));union.set(W.workflow.pin.path,W.workflow.pin);union.set(W.input.pin.path,W.input.pin);
 need("closed868 physical checkout population",union.size===868&&paths.every(p=>union.has(p)));
 const resolution=[];let retained=0,fresh=0;
 for(let i=0;i<paths.length;i+=4){
  const results=await Promise.allSettled(paths.slice(i,i+4).map(async path=>{
   const pin=union.get(path),entry=await G.readPath(tree,path),candidate=planned.get(path);
   if(candidate){need("new executable path absent "+path,entry===null&&same(candidate,pin));fresh++;return{pin,entry:null,state:"EXACT_NEW_CANDIDATE"};}
   need("retained regular blob "+path,!!entry&&entry.type==="blob"&&entry.mode==="100644"&&entry.sha===pin.blob_sha);retained++;return{pin,entry,state:"EXACT_RETAINED_REGULAR_BLOB"};
  }));for(const r of results){if(r.status!=="fulfilled")throw r.reason;resolution.push(r.value);}
 }
 need("855 retained and13 new checkout inputs",retained===855&&fresh===13);
 const candidateClosure=[];for(const pin of [...planned.values(),coreReady.pin,wrapperReady.pin]){const entry=await G.readPath(tree,pin.path);need("new publication path "+pin.path,entry===null);candidateClosure.push({pin,entry});}
 const wf=W.workflow.raw,sg=W.source_gate.raw,src=C.source_controls.raw;
 for(const value of ["timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -B -S","timeout --signal=TERM --kill-after=30s 120s /usr/bin/python3.12 -I -B -S","post_bytes","2097152","include-hidden-files: true","compression-level: 0","ref: \u0024{{ github.sha }}","contents: read"]){need("actual workflow execution binding "+value,wf.includes(value));}
 need("single original upload and no SOURCE publisher",wf.split("uses: actions/upload-artifact@").length-1===1&&!wf.includes("contents: write")&&!wf.includes("GH_TOKEN")&&!wf.includes("GITHUB_TOKEN"));
 need("fresh outputs remain sibling streams until SOURCE stops",wf.indexOf('task_stdout="\u0024task_scope.source.stdout"')>=0&&wf.indexOf('mv -- "\u0024task_stdout"')>wf.indexOf("source_code=\u0024?"));
 need("postgate validates exact stopped protocol and original no native boundary",sg.includes("def validate_protocol(")&&sg.includes("original_finite_ADMITTED_COMPOSITION_unchanged=None")&&sg.includes('need(len(rows) == 13,'));
 need("actual complete original consumer body is isolated SOURCE protocol",src.includes('namespace["verify_admission_source"](BaseBridge(), CustodyBridge(),')&&src.includes('binding.ADMITTED_COMPOSITION is None')&&src.includes('result["whole_parent_routes"] == NATIVE_PUBLIC_ROUTES'));
 need("unchanged canonical verifier really called",src.includes("proof, loading_base, candidate_runtime = canonical.verify(I, read)"));
 return{schema:"heptatorch.canonical-admission.root-checkout-and-execution-review.v1",status:"PASS_COMPLETE_CURRENT_CHECKOUT_AND_SOURCE_EXECUTION_BINDINGS",head,tree,core_READY:coreReady.pin,wrapper_READY:wrapperReady.pin,checks,check_count:checks.length,checkout:resolution,new_candidate_paths:candidateClosure,retained_paths:retained,new_checkout_paths:fresh,declared_source_inputs:862,declared_source_Python:326,actual_CPython:false,actual_native:false,native_activation:false,full_PyTorch_qualification:false};
}