async function reviewOriginalPopulationCode3997(input,readComplete,H,capture){
 const checks=[],reads=[],cache=new Map(),bodies={};
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 function clean(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 async function whole(pin){if(cache.has(pin.blob_sha)){need(equal(H.identity(cache.get(pin.blob_sha)),clean(pin)),"repeated whole declaration "+pin.path);return cache.get(pin.blob_sha);}const raw=await readComplete(pin);need(typeof raw==="string"&&equal(H.identity(raw),clean(pin)),"complete immutable SOURCE "+pin.path);cache.set(pin.blob_sha,raw);bodies[pin.blob_sha]=raw;reads.push({pin,complete_identity:H.identity(raw)});return raw;}
 need(input.source_only===true&&input.final_execution_contract===null&&input.loan_source_binding_pending===true,"execution metadata remains unsealed");
 const P=JSON.parse(await whole(input.original_public_contract)),T=JSON.parse(await whole(input.original_typed_contract)),declared=new Map(input.production.map(p=>[p.path,p]));
 need(input.production.length===24&&declared.size===24&&input.production.filter(p=>p.path.endsWith(".py")).length===22,"exact24 source paths and22 Python files");
 const derivations=[];
 for(const pin of input.complete_source_derivations){
  const proof=JSON.parse(await whole(pin));
  for(const r of proof[pin.rows_field]){
   for(const side of ["before","after"])need(equal(H.identity(r[side].complete_utf8),clean(r[side])),"whole "+side+" identity "+r.after.path);
   let forward=r.before.complete_utf8;
   for(const e of r.literal_edits){need(forward.split(e.before).length-1===e.occurrences,"forward cardinality "+r.after.path+" "+e.label);forward=forward.split(e.before).join(e.after);}
   need(forward===r.after.complete_utf8,"whole forward "+r.after.path);
   let reverse=forward;
   for(const e of [...r.literal_edits].reverse()){need(reverse.split(e.after).length-1===e.occurrences,"inverse cardinality "+r.after.path+" "+e.label);reverse=reverse.split(e.after).join(e.before);}
   need(reverse===r.before.complete_utf8&&r.whole_forward===true&&r.whole_inverse===true,"whole original recovered "+r.after.path);
   need(declared.has(r.after.path)&&equal(clean(declared.get(r.after.path)),clean(r.after)),"declared afterimage "+r.after.path);
   need(await whole(declared.get(r.after.path))===r.after.complete_utf8,"physical whole afterimage "+r.after.path);
   bodies[r.before.blob_sha]=r.before.complete_utf8;
   derivations.push({path:r.after.path,before:clean(r.before),after:clean(r.after),literal_edits:r.literal_edits.length,whole_forward:true,whole_inverse:true});
  }
 }
 need(derivations.length===10&&new Set(derivations.map(r=>r.path)).size===10,"ten whole original-source derivations");
 const aliases=[];
 for(const r of input.execution_aliases){need(equal(clean(r.after),clean(P.production_files[r.original_path])),"original execution alias "+r.role);await whole(r.after);aliases.push(r);}
 for(const r of input.typed_aliases){need(equal(clean(r.original),clean(T.production_files[r.original.path]))&&equal(clean(r.after),clean(r.original)),"original typed alias "+r.after.path);need(r.after.path===r.original.path.replace("public_tensor_cumsum_typed_training3991_v1","public_tensor_cumsum_typed_training3997_v1"),"exact typed alias path "+r.after.path);await whole(r.after);aliases.push(r);}
 need(aliases.length===12,"twelve same-byte source aliases");
 for(const p of input.production)await whole(p);
 const typedGenerator=await whole(input.typed_generator),actualTyped=(0,eval)("("+typedGenerator+")")(T,bodies,H);
 capture("typed-generator-complete-original-return",actualTyped);
 const expectedTyped=await whole(input.complete_source_derivations[1]),completeTypedReturnRaw=JSON.stringify(actualTyped,null,2)+"\n";
 need(completeTypedReturnRaw===expectedTyped,"whole deterministic typed generation equals saved original return");
 const metadata=await whole(input.metadata_generator);
 need(metadata.includes("async function buildOriginalPopulationDeclarations3997(input,readComplete,H)"),"whole frozen metadata factory; not invoked");
 const own=tail=>input.production.find(p=>p.path==="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/"+tail),raw=tail=>bodies[own(tail).blob_sha];
 need(["common.py","training_worker.py","training_run.py","mse_worker.py","mse_run.py","check_source.py"].every(n=>raw(n).includes("ROOT=HERE.parents[2]")||raw(n).includes("ROOT = HERE.parents[2]")),"nested entrypoints resolve repository outside tests");
 need(raw("mse_run.py").includes("def prior_populations(C,inputs,spec,original135,typed126,proof):"),"exact6argument prior_populations interface");
 for(const [name,status]of[["training_run.py","PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE"],["mse_run.py","PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE"]])need(raw(name).includes(status),"complete gate status "+name);
 need(raw("common.py").includes('decode(raw)\n    need(encode(value) == raw,')&&raw("common.py").includes('whole(fact["path"], fact["identity"])[1] == fact'),"full serialized bytes with strict JSON and every physical field");
 for(const name of ["mse_worker.py","training_run.py","mse_run.py"])need(raw(name).includes("C.verify_complete_saved_value("),"whole original return comparison "+name);
 need(raw("common.py").includes('source_root.resolve(strict=True) == source_root == ROOT')&&raw("common.py").includes('native_root.resolve(strict=True) == native_root == requested'),"immutable and active roots independently bound");
 need(raw("source_controls.py").includes('require(len(cases)==9')&&raw("source_controls.py").includes('original135_or126_or21_orShared_executed=False'),"nine future NON_NATIVE controls exclude original populations");
 need(raw("check_source.py").includes('typed["combined_population"]==original_typed["combined_population"]')&&raw("check_source.py").includes('typed["combined_population"]["total_comparisons"]==252'),"whole structured126 obligation preserved");
 need(raw("check_source.py").includes('result["assertions"]==9')&&raw("check_source.py").includes('original_populations_executed=False'),"SOURCE entry has declared finite controls only");
 const image=input.production.find(p=>p.path==="tests/public_tensor_cumsum_typed_training3997_v1/image.py");
 need(bodies[image.blob_sha].includes('C.relative(native_repo,binding["native_contract"]["path"])')&&bodies[image.blob_sha].includes('source_repo,native_repo=installation_roots(C,repo,I)'),"typed SOURCE and active native contract roles remain separate");
 return {schema:"heptatorch.public3997.original-populations.unsealed-source-review.v1",status:"PASS_BOUNDED_SOURCE_ONLY_EXECUTION_METADATA_PENDING",checks,assertions:checks.length,complete_inputs:reads,complete_derivations:derivations,complete_aliases:aliases,typed_original_return_identity:H.identity(completeTypedReturnRaw),source_path_count:24,Python_file_count:22,actual_CPython:false,actual_native:false,actual_Torch:false,actual_original_populations:false,metadata_builder_invoked:false,pending_final_parameters:input.pending_final_parameters,limitation:"Whole source identity, literal inverse and finite interface verification only. Python controls and native/Torch populations have not run; exact final loan identities are required before execution metadata exists."};
}
