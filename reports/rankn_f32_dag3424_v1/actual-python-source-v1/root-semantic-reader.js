function review3424ActualSourceProofs(files,identity){
"use strict";let checks=0;
const need=(x,m)=>{checks++;if(!x)throw Error("3424 actual source proofs: "+m);},canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m),parse=p=>JSON.parse(files[p]);
const r=parse("result.json"),c=parse("literal-composition.json"),g=parse("original-source-gates.json"),p=parse("packed62/partition.json"),b=parse("independent-source-check/build.json"),m=parse("packed62/manifest.json"),o=parse("original65/manifest.json"),fixed=parse("complete-input-identities.json");
const source={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
same(r.source,source,"a0eb complete source");same(c.candidate,source,"composition source");
need(r.status==="PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"&&r.original_Python_executed===true,"actual Python execution");
for(const key of ["compiler_executed","linker_executed","native_executed","Torch_executed","native_or_numerical_qualification","full_pytorch_rewrite_complete"])need(r[key]===false,"source-only "+key);
need(r.public_qualification==="HOLD"&&r.all_complete_inputs_unchanged===true&&r.all3424_original_block_SSA_and_call_gates_executed===true,"exact original source qualification");
same(r.complete_actual_composition,c,"entire independently exported composition");
same(r.complete_original_source_gates,g,"entire independently exported original source gates");
need(r.complete_fixed_inputs===21&&Object.keys(fixed).length===21,"all21 independently exported input pins");
for(const [path,row]of Object.entries(fixed)){need(row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256),"complete fixed input identity "+path);need(row.physical.st_size===String(row.identity.bytes)&&row.physical.st_nlink==="1"&&(BigInt(row.physical.st_mode)&61440n)===32768n,"complete original regular input stat "+path);}
for(const [path,pin]of Object.entries(c.complete_fixed_input_identities)){if(path.endsWith("/parent3394.hepta"))same(pin,c.parent,"whole original parent input");else{const relative=path.split("/HeptaTorch/HeptaTorch/")[1];need(relative&&fixed[relative],"original composer fixed source exists");same(pin,fixed[relative].identity,"whole composer fixed input "+relative);}}
same(r.actual62_partition.complete_original_report,p,"entire partition report");same(r.independent_source_check.complete_original_report,b,"entire check-only build report");
const processResults=[];
for(const name of ["compose","original65","packed62","independent-source-check"]){
 const proc=parse("process-"+name+"/process.json"),out=files["process-"+name+"/stdout.bin"],err=files["process-"+name+"/stderr.bin"];
 same(identity(out),proc.complete_stdout,"whole stdout "+name);same(identity(err),proc.complete_stderr,"whole stderr "+name);
 need(proc.started===true&&proc.stdout_EOF===true&&proc.stderr_EOF===true&&proc.timed_out===false&&proc.timeout_seconds===600,"full completed process "+name);
 need(proc.exit_code===(name==="original65"?1:0),"exact process exit "+name);
 need(proc.argv[0]==="/usr/bin/python3.12"&&JSON.stringify(proc.argv.slice(1,4))===JSON.stringify(["-I","-S","-B"]),"original interpreter flags "+name);
 const nested=name==="compose"?r.production_composer_process:name==="original65"?r.original65_refusal.process:name==="packed62"?r.actual62_partition.process:r.independent_source_check.process;
 same(proc,nested,"complete process joined to result "+name);processResults.push({name,...proc});
}
need(files["process-original65/stderr.bin"].endsWith("ValueError: invalid unit count\n")&&r.original65_refusal.expected_error==="ValueError: invalid unit count","whole original65 expected refusal preserved");
need(o.units.length===65&&r.original65_refusal.complete_emitted_units.length===65&&r.original65_refusal.original_object_limit===64,"65 emitted units and original64 bound");
for(let i=0;i<65;i++){const a=o.units[i],v=r.original65_refusal.complete_emitted_units[i];need(a.name===v.name&&a.sha256===v.identity.sha256,"each original65 emitted identity");}
need(m.units.length===62&&r.actual62_partition.complete_units.length===62,"all62 accepted units");
same(identity(files["packed62/manifest.json"]),r.actual62_partition.manifest,"entire exact accepted manifest");
need(p.manifest_sha256===r.actual62_partition.manifest.sha256&&b.manifest_sha256===p.manifest_sha256,"three complete manifest hash bindings");
const names=new Set;let functions=0;
for(let i=0;i<62;i++){const a=m.units[i],u=r.actual62_partition.complete_units[i];need(a.name===u.name&&a.sha256===u.source.sha256&&!names.has(a.name),"each accepted source unit identity/order");names.add(a.name);functions+=u.functions;
 const match=Object.entries(b.inputs).filter(([path])=>path.endsWith("/packed62/"+a.path));need(match.length===1,"one independently checked source input "+a.name);same(match[0][1],u.source,"complete checked source identity "+a.name);
}
need(functions===3452&&r.total_native_defined_functions===3452&&r.global_exports===3435,"complete declaration/export census");
for(const x of [p,b])need(x.source_sha256===source.sha256&&x.functions===3424&&x.complete_core_bodies_matched===3424&&x.units_planned===62&&x.global_exports===3435&&x.blocks===37355&&x.instructions===158241&&x.status==="SOURCE_CHECKED_NATIVE_NOT_RUN","original complete source census");
same(p.module_dependencies,b.module_dependencies,"complete independently checked module dependency table");
same(b.limits,{blocks:2560,blocks_per_function:256,functions:256,instructions:8192,link_bytes:8388608,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096},"all original compiler/linker/resource budgets");
need(b.processes.length===0&&b.units.length===0&&b.result_executable_executed===false&&b.runtime_qualified===false&&b.torch_executed===false,"check-only result does not claim native compilation");
need(g.functions===3424&&g.maximum_highest_ssa_slot===1504&&g.ssa_slot_limit===2047&&Object.keys(g.strict_affected).length===35&&g.unchanged_original_bodies===3389,"all original SSA gates/census");
for(const k of ["all_original_ABIs_unchanged","all_original_block_and_SSA_checks","all_original_function_order_unchanged","complete_internal_call_arity_and_DAG"])need(g[k]===true,"whole original gate "+k);
same(c.complete_whole_body_transactions,g.exact_whole_body_transactions,"all six original full composition transactions");
let prior=c.parent;
for(const [i,t]of c.complete_whole_body_transactions.entries()){need(t.ordinal===i,"transaction order");same(t.original,prior,"every complete source transition");
 for(const k of ["whole_coordinate_forward","whole_coordinate_inverse","whole_global_forward","whole_global_inverse"])need(t[k]===true,"actual original inverse "+i+"/"+k);prior=t.derived;}
same(prior,source,"complete final composition transition");
return {schema:"heptatorch3424.actual-python-source-complete-data-review.v1",status:"PASS_COMPLETE_ACTUAL_PYTHON_SOURCE_PROOF_JOIN",checks,source,actual_Python_source_validation:true,source_functions:3424,accepted_units:62,original65_refusal_preserved:true,original_object_limit:64,all_original_limits:b.limits,all_complete_processes:processResults,complete_files:Object.keys(files).map(path=>({path,...identity(files[path])})),full_3424_source_not_reexecuted_by_reader:true,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD",full_PyTorch_rewrite_complete:false};
}