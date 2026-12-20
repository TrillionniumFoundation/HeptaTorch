function reviewMain3908Incremental287(input, material, U) {
"use strict";
const checks=[], need=(yes,name,detail)=>{if(!yes)throw Error(name);checks.push({name,pass:true,...(detail===undefined?{}:{detail})});};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ident=(raw,pin,label)=>{need(typeof raw==="string",label+" complete raw");need(same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),label+" whole identity");};
need(input.schema==="heptatorch.main3908.original35.incremental287.source-replay-inputs.v1","exact input schema");
need(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed canonical parent");
need(same(input.groups,{f64_48:48,half47:47,public_f64_logical192:192})&&input.comparison_total===287,"three complete original groups");
ident(material.generator,input.generator,"complete unchanged derivation generator");
const generate=new Function(material.generator+"\nreturn deriveMain3908ExplicitAdapters;")();
const all={}, derivations=[], summaries=[];
let edits=0,unchanged=0;
for(const c of input.components){
 const m=material.components[c.name];need(m&&c.result_serialization==="indent2-newline","complete component "+c.name);
 ident(m.input,c.input,c.name+" full input");ident(m.result,c.result,c.name+" full author result");
 const original=JSON.parse(m.input),expected=JSON.parse(m.result);
 for(const [key,row]of Object.entries(original.originals)){
  ident(row.raw,row.identity,c.name+" original "+key);
  need(typeof m.originals[key]==="string"&&m.originals[key]===row.raw,c.name+" fresh whole original "+key);
 }
 const observed=generate(original,U),serialized=JSON.stringify(observed,null,2)+"\n";
 need(serialized===m.result,c.name+" complete generator result byte equal");
 need(same(Object.keys(observed.files),c.files.map(x=>x.path)),c.name+" complete production order");
 for(const row of c.files){
  ident(m.files[row.path],row,row.path);
  need(observed.files[row.path]===m.files[row.path]&&!Object.hasOwn(all,row.path),"unique actual generated production "+row.path);
  all[row.path]=m.files[row.path];
 }
 for(const row of observed.complete_derivations){
  need(row.whole_original_inverse===true,"whole inverse "+row.path);
  for(const e of row.complete_edits)need(e.global_inverse===true&&e.coordinate_inverse===true,"both exact inverses "+row.path+" "+e.kind);
  edits+=row.complete_edits.length;unchanged+=row.complete_unchanged_blocks.length;derivations.push(row);
 }
 summaries.push({name:c.name,input:U.identity(m.input),result:U.identity(m.result),files:c.files.length,edits:observed.complete_derivations.reduce((n,r)=>n+r.complete_edits.length,0)});
}
ident(material.ledger,input.ledger,"complete public source ledger");
const ledger=JSON.parse(material.ledger);
const publicRows=derivations.filter(r=>r.path.endsWith("/public_f64_logical/run736.py")||r.path.endsWith("/public_f64_logical/qualify736.py"));
need(same(ledger.rows,publicRows.sort((a,b)=>a.path.endsWith("/run736.py")?-1:b.path.endsWith("/run736.py")?1:0).map(r=>({original_name:r.original_path.split("/").pop(),path:r.path,before:r.original,after:r.current,edits:r.complete_edits,whole_original_inverse:r.whole_original_inverse}))),"complete runtime source ledger matches all actual edits");
need(ledger.original_numeric_comparisons===192&&ledger.actual_native_children_required===196&&ledger.original_reference_observations===200,"numeric/native/reference denominators remain distinct");
all["tests/main3908_original35_candidate_v1/public_f64_logical/source-edits.json"]=material.ledger;
need(Object.keys(all).length===14&&input.production_files.length===14,"all fourteen current production files");
const prior=new Set(input.complete_prior_68_production_paths);
need(prior.size===68&&input.production_files.every(x=>!prior.has(x.path)),"no prior68 production path overwritten");
for(const row of input.original_dependencies){ident(material.dependencies[row.path],row,"complete unchanged dependency "+row.path);}
for(const row of input.prior_scope_dependencies){ident(material.dependencies[row.path],row,"prior provider/context "+row.path);}
const get=name=>{const path="tests/main3908_original35_candidate_v1/"+name;need(Object.hasOwn(all,path),"complete current dependency "+name);return all[path];};
const includes=(raw,token,label)=>need(raw.includes(token),label);
const fn=(raw,name,indent=0)=>{const prefix=" ".repeat(indent),start=raw.indexOf(prefix+"def "+name+"(");need(start>=0&&(start===0||raw[start-1]==="\n"),"full definition "+name);const tail=raw.slice(start),re=indent===0?/^(?:def|class) /gm:/^(?:def |class |    def )/gm;let end=tail.length;for(const m of tail.matchAll(re)){if(m.index>0){end=m.index;break;}}return tail.slice(0,end);};
const bySuffix=s=>derivations.find(r=>r.path.endsWith(s));
for(const suffix of ["/current_runtime_f64_arithmetic_fe_owner.py","/current_runtime_half_fe_owner.py"]){
 const row=bySuffix(suffix);need(row.complete_edits.length===2,"only two FE profile literals "+suffix);
 for(const e of row.complete_edits)need(e.before.startsWith("SOURCE")||e.before.startsWith("IMAGE"),"FE edit is identity only "+suffix);
 need(!row.complete_edits.some(e=>/(\d+)\s*(==|<=|>=|<|>)/.test(e.after)),"no FE numeric predicate edit "+suffix);
}
const successorRows=["/current_runtime_f64_arithmetic_successor.py","/current_runtime_half_addsub_successor.py","/current_runtime_half_div_successor.py"].map(bySuffix);
const methodRows=[];
for(const row of successorRows){
 const names=[...row.complete_before.matchAll(/^    def (\w+)\(/gm)].map(m=>m[1]).filter(n=>n!=="__init__");
 for(const name of names){const a=fn(row.complete_before,name,4),b=fn(row.complete_after,name,4);need(a===b,"entire original arithmetic/FE method "+row.path+" "+name);methodRows.push({path:row.path,name,...U.identity(a)});}
}
need(methodRows.length===14,"fourteen complete non-constructor arithmetic/FE methods");
const f64=get("current_runtime_f64_fixtures.py"),half=get("current_runtime_half_fixtures.py"),fread=get("current_runtime_f64_readback.py"),hread=get("current_runtime_half_readback.py");
for(const raw of [f64,half])includes(raw,"*, candidate_context)","required explicit original wrapper context");
includes(f64,"context=self.candidate_context, proof_sink=proofs.append","F64/Half actual provider cold readback");
includes(f64,"proofs[0] == self.current_build_proof","same complete provider proof for source and cold");
includes(f64,"original_compile_link_processes'] == 65","64 actual compiler children plus one linker");
includes(f64,"len(built['units']) == 64 and len(built['processes']) == 65","complete actual cold original population");
includes(f64,"current3908_to800_inverse_or_semantic_equivalence_claimed=False","historical inverse not claimed for current source");
includes(f64,"source_inverses_apply_only_to_historical_canonical800=True","complete original inverses retain their actual scope");
includes(f64,"functions == 3908","explicit whole original Owner function-count admission");
includes(f64,"restored_owner == original_owner","entire old Owner inverse");
includes(half,"candidate_context=candidate_context","Half bridge context to unchanged shared adapter");
includes(half,"candidate_context=args.candidate_context","Half actual wrapper context");
includes(fread,"candidate_context=inputs.candidate_context","F64 physical qualifier context");
includes(hread,"candidate_context=bound.inputs.candidate_context","Half physical qualifier context");
for(const raw of [fread,hread]){includes(raw,"str(bound.inputs.candidate_context)","exact complete outer context argv");includes(raw,"_candidate.with_context(Inputs()","standalone physical qualifier custody");}
const binding=get("f64_legacy_view_binding.py");
includes(binding,"strict_reference_qualified') is True","complete strict original188 reference still required");
includes(binding,"complete_candidate_build_admission=proofs[0]","separate actual candidate proof in view successor");
includes(binding,"tests/f64_view/legacy_successors.py","unchanged original view implementation origin");
const run=get("public_f64_logical/run736.py"),qual=get("public_f64_logical/qualify736.py"),wrapper=get("current_runtime_public_f64_logical192.py");
for(const name of ["admit_reference","scope_controls"]){const row=bySuffix("/public_f64_logical/run736.py");need(fn(row.complete_before,name)===fn(run,name),"whole original public192 "+name);}
for(const name of ["run_native","split_frames","request_commands","read_child"]){const row=bySuffix("/public_f64_logical/qualify736.py");need(fn(row.complete_before,name)===fn(qual,name),"whole original public192 "+name);}
for(const token of ["for index, row in enumerate(reference['rows']):","native.controls(args, wire","for op, row in zip((118, 119), reference['allocation_rows'])","len(report['rows']) == 192"])includes(run,token,"complete original public192 numeric/control loop "+token);
for(const token of ["control['controls'] == 18","len(allocations) == 2","row['full_owner_rollback'] is True","row['same_request_after_restore'] is True","row['attempts'][-1]['status'] == 3","native_children=196","full_owner_archives_rechecked=True"])includes(qual,token,"full public192 original physical predicate "+token);
includes(run,"proofs[0]['whole_cold_products_compared'] == 132","complete actual132 cold products");
includes(run,"proofs[0]['actual_external_call_sites'] == 32732","exact original3908 relocations not dptr");
includes(run,"_candidate.with_context(common.Inputs(), args.candidate_context)","native original custody receives explicit context");
includes(qual,"run._candidate.with_context(common.Inputs(), args.candidate_context)","outer original custody receives explicit context");
includes(qual,"'--candidate-context', str(args.candidate_context)","inner original192 receives same context");
includes(wrapper,"complete historical public F64 source derivation differs","complete original6/3 wrappers still derived");
includes(wrapper,"whole candidate source equals the exact derivation","complete candidate2 runtime source reconstruction");
includes(wrapper,"complete historical wrapper inverse","candidate2 entire inverse");
includes(wrapper,"CANDIDATE_LEDGER = '"+input.ledger.sha256+"'","whole runtime ledger pin");
for(const row of input.production_files.filter(x=>/public_f64_logical\/(?:run|qualify)736.py/.test(x.path)))includes(wrapper,row.sha256,"complete current public wrapper pin "+row.path);
includes(wrapper,"len(cold_inputs) == len(report['cold_admission_inputs'])","real provider custody full count retained");
need(input.coverage.source_groups_after===33&&input.coverage.source_comparisons_after===16227&&same(input.coverage.remaining,{resource7:7,generator131:131}),"precise incomplete original35 source population");
return {schema:"heptatorch.main3908.original35.incremental287.source-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACE_ONLY",complete_checks:checks,checks:checks.length,components:summaries,production_files:input.production_files,complete_nonconstructor_methods:methodRows,exact_edits:edits,unchanged_complete_top_level_blocks:unchanged,groups:input.groups,comparisons:287,source_coverage:input.coverage,old_all_original35_actual_PASS_transferred:false,canonical800_modified:false,old_profile_globals_monkeypatched:false,numeric_or_resource_predicates_modified:false,native_executed:false,Torch_executed:false,CPython_executed:false,runtime_qualified:false,whole_current_F64_Half_resource_semantics_inferred_from_historical_source:false,full_project_status:"HOLD"};
}