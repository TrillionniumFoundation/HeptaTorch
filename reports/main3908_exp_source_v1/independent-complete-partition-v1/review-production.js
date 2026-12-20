function createExp6ProductionReview(U,T,G){
"use strict";
const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
const canonical=x=>JSON.stringify(sort(x),null,2)+"\n";
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
const id=p=>({bytes:p.bytes,sha256:p.sha256});
function ctx(read,capture){
 const checks=[],reads=[];
 const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok){capture("failure",JSON.stringify({status:"FAIL_INDEPENDENT_SOURCE",label,complete_checks:checks,complete_reads:reads},null,2)+"\n");throw Error(label);}};
 const eq=(a,b,label)=>need(same(a,b),label);
 async function R(p,label){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete pin "+label);
  const raw=await read(p,label);
  need(typeof raw==="string"&&same(U.identity(raw),id(p))&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole bytes SHA256 and Git "+label);
  reads.push({label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;
 }
 async function parts(p,label){
  const m=JSON.parse(await R(p,label+" manifest"));let position=0;const list=[];
  for(const[i,r]of m.parts.entries()){need(r.index===i&&r.start===position&&r.end===position+r.bytes&&r.bytes>0&&r.bytes<=900000,"contiguous bounded "+label+" "+i);list.push(await R(r,label+" part "+i));position=r.end;}
  const raw=list.join("");need(position===m.whole.bytes&&same(U.identity(raw),id(m.whole))&&G.gitBlob(T.encode(raw))===m.whole.blob_sha,"whole ordered result "+label);return JSON.parse(raw);
 }
 function finish(phase,body){const out={schema:"heptatorch.main3908-exp.independent-production-interface-result.v1",phase,status:"PASS_COMPLETE_SOURCE_INTERFACE_ONLY",...body,checks:checks.length,complete_checks:checks,complete_read_roster:reads,execution:{CPython:false,compiler:false,linker:false,HIA:false,Torch:false,original_log_or_payload:false,GO:false,START:false,refs:false},qualification:"HOLD"};const raw=JSON.stringify(out,null,2)+"\n";capture(phase,raw);return raw;}
 return{need,eq,R,parts,finish};
}
function fact(f,i){const c=new Map();for(const n of f.calls)c.set(n,(c.get(n)||0)+1);return{name:f.name,ordinal:i,body:f.body,header:f.header,ABI:f.ABI,instructions:f.instructions,blocks:f.blocks,calls:[...c.keys()].sort().map(n=>[n,c.get(n)]),call_sites:f.calls.length};}
function phaseFacts(p){const m=new Map();for(const u of p.complete64_units.slice(1,-1))for(const f of u.complete_functions){if(m.has(f.name))throw Error("duplicate core");m.set(f.name,f);}return p.complete_aggregate_definition_order.map((n,i)=>fact(m.get(n),i));}
function pyFunctions(raw){const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],end=raw.indexOf('\nif __name__ == "__main__":');return Object.fromEntries(m.map((x,i)=>[x[1],raw.slice(x.index,i+1<m.length?m[i+1].index:end<0?raw.length:end)]));}
function rename(raw){return raw.replaceAll("dptr-inline","exp").replaceAll("DPTR_INLINE","EXP");}
function constant(raw,name){const m=raw.match(new RegExp("^"+name+" = (\\{[^\\n]*\\})$","m"));if(!m)throw Error("missing JSON constant "+name);return JSON.parse(m[1]);}
async function reviewFacts(I,read,capture){
 const{need,eq,R,parts,finish}=ctx(read,capture);
 const source=JSON.parse(await R(I.source_input,"complete independent source input"));
 const old=await parts(I.old_phase,"old64"),current=await parts(I.new_phase,"new64");
 const delta=JSON.parse(await R(I.delta_result,"complete six-unit delta"));
 need(old.phase==="old"&&current.phase==="new"&&old.checks===709&&current.checks===720&&delta.checks===621,"preceding complete bounded phases");
 need([old,current,delta].every(x=>x.qualification==="HOLD"),"all preceding qualification stays HOLD");
 const text={};for(const n of["model.json","parent-facts.json","facts.json","packing-order-correction.json","source-index.json","source-lock.json","parent-inputs.json","input-pins.json","expf.before.hepta","expf.after.hepta","manifest.json"])text[n]=await R(I.files[n],n);
 const model=JSON.parse(text["model.json"]),parent=JSON.parse(text["parent-facts.json"]),facts=JSON.parse(text["facts.json"]),packing=JSON.parse(text["packing-order-correction.json"]),index=JSON.parse(text["source-index.json"]),lock=JSON.parse(text["source-lock.json"]),parents=JSON.parse(text["parent-inputs.json"]),input=JSON.parse(text["input-pins.json"]);
 const roster=JSON.parse(await R(I.complete_production_roster,"103 production roster")),oldInput=JSON.parse(await R(I.original.input,"old preflight input"));
 const a=phaseFacts(old),b=phaseFacts(current);
 eq(parent.core,a,"entire3908 original facts recomputed from original64 whole sources");
 eq(facts.core,b,"entire3908 current facts recomputed from candidate64 whole sources");
 need(a.length===3908&&b.length===3908,"both full core populations");
 const rebuilt={...parent,source:current.aggregate,core:b,aggregate:{functions:3908,blocks:42390,instructions:178691},complete_body_bytes_preserved:false,source_transformation:{kind:"single_existing_expf_finite_block_repair_with_original_typed_helpers",parent:old.aggregate,original_functions:3908,original_ABIs_preserved:true,unchanged_original_bodies:3907,changed_original_bodies:1,complete_module_placement_is_separately_bound:true},native_executed:false,actual_ELF_relocation_rows_received:false};
 eq(rebuilt,facts,"whole current facts object rebuilt independently");need(canonical(rebuilt)===text["facts.json"],"whole canonical current facts bytes");
 eq(parent.source,old.aggregate,"parent aggregate");eq(facts.source,current.aggregate,"candidate aggregate");
 for(const p of[old,current])for(const s of(p.phase==="old"?parent:facts).support){
  const u=p.complete64_units.find(r=>r.pin.name===s.name);need(!!u,"support exists "+p.phase+" "+s.name);
  eq(s.source,id(u.pin),"whole support identity "+p.phase+" "+s.name);
  eq(s.definitions,u.complete_functions.map(fact),"all support complete facts "+p.phase+" "+s.name);
  eq(s.complete_defined_function_order,u.complete_functions.map(x=>x.name),"support whole order "+p.phase+" "+s.name);
  eq(s.imports,Object.fromEntries(u.imports.map(x=>[x.name,x.ABI])),"whole typed support imports "+p.phase+" "+s.name);
  eq(s.exports,u.exports,"support exports "+p.phase+" "+s.name);
  need(s.blocks===u.blocks&&s.instructions===u.instructions&&s.functions===u.complete_functions.length,"support cost "+p.phase+" "+s.name);
 }
 eq(parent.support,facts.support,"whole original support records unchanged");

 const rows=p=>p.complete64_units.map((u,i)=>({ordinal:i,name:u.pin.name,source:id(u.pin)})),oldUnits=new Map(old.complete64_units.map(u=>[u.pin.name,u]));
 eq(model.complete_parent_unit_bindings,rows(old),"whole model original64 unit bindings");
 const newRows=current.complete64_units.map((u,i)=>({ordinal:i,name:u.pin.name,source:id(u.pin),changed:!same(id(u.pin),id(oldUnits.get(u.pin.name).pin))}));
 eq(model.complete_candidate_unit_bindings,newRows,"whole model current64 unit bindings");
 need(newRows.filter(r=>r.changed).length===6&&newRows.filter(r=>!r.changed).length===58,"exact6 changed and58 unchanged");
 eq(model.complete_module_order,newRows.map(x=>x.name),"whole64 module order");
 eq(model.parent_source,old.aggregate,"model parent");eq(model.candidate_source,current.aggregate,"model candidate");
 need(model.complete_body_edits.length===1&&model.complete_body_edits[0].name==="expf","only existing expf body edit");
 const e=model.complete_body_edits[0];
 need(e.complete_before===text["expf.before.hepta"]&&e.complete_after===text["expf.after.hepta"],"whole exact expf before/after text");
 eq(e.before,U.identity(text["expf.before.hepta"]),"expf before identity");eq(e.after,U.identity(text["expf.after.hepta"]),"expf after identity");
 need(e.prefix_bytes_retained===870&&e.complete_before.slice(0,870)===e.complete_after.slice(0,870),"whole original870-byte guard");
 eq(packing.complete_group_order_corrections,model.complete_packing_order_adjustment,"all3 exact group-order corrections");
 eq(packing.complete_module_order,model.complete_module_order,"packing module order");
 need(packing.original_DFS_algorithm_preserved===true&&packing.old_image_transferred===false&&packing.all_body_bytes_preserved===true&&packing.all_ABIs_preserved===true,"original DFS and complete body/ABI boundaries");
 eq(model.unchanged_hard_limits,delta.all_original_builder_limits,"all original builder limits");
 eq(model.unchanged_packing_limits,delta.all_original_packing_limits,"all original packing limits");
 const cm=new Map(current.complete64_units.slice(1,-1).flatMap(u=>u.complete_functions.map(f=>[f.name,{unit:u.pin.name,f}]))),om=new Map(old.complete64_units.slice(1,-1).flatMap(u=>u.complete_functions.map(f=>[f.name,{unit:u.pin.name,f}])));
 const moves=[];for(const n of old.complete_aggregate_definition_order){const a=om.get(n),b=cm.get(n);if(a.unit!==b.unit)moves.push({name:n,before_module:a.unit,after_module:b.unit,complete_body_identity:b.f.body,body_changed:!same(a.f.body,b.f.body),ABI:b.f.ABI});}
 const moveNames=new Set(moves.map(x=>x.name)),relocationOrder=[...current.complete_DFS.filter(n=>moveNames.has(n)&&!om.get(n).unit.endsWith("_61")),...old.complete64_units.find(u=>u.pin.name.endsWith("_61")).complete_functions.map(f=>f.name).filter(n=>moveNames.has(n))];
 need(relocationOrder.length===19&&new Set(relocationOrder).size===19&&moves.every(r=>relocationOrder.includes(r.name)),"all19 exact moves with three helper DFS order then original16 tail order");
 eq(model.complete_body_relocations,relocationOrder.map(n=>moves.find(r=>r.name===n)),"all19 complete move records in explicit model relocation order");
 const callers=[];for(const n of current.complete_aggregate_definition_order){const a=om.get(n),b=cm.get(n),m=b.f.calls.filter(x=>x==="expf").length;if(m)callers.push({name:n,original_module:a.unit,current_module:b.unit,multiplicity:m,body:b.f.body,complete_body_unchanged:same(a.f.body,b.f.body)});}
 eq(model.complete_original_exp_callers,callers,"all16 callers17 original sites");eq(input.complete_existing_exp_caller_bindings,callers,"full preflight caller bindings");
 need(callers.length===16&&callers.reduce((n,r)=>n+r.multiplicity,0)===17&&callers.every(r=>r.complete_body_unchanged),"exact caller population and unchanged complete bodies");
 need(model.actual_native_image===null&&model.actual_source_CPython_receipt===null&&model.qualification==="HOLD"&&model.every_affected_caller_actual_regression_required===true,"no inherited actual image or caller qualification");
 const ns=roster.production_namespace,byPath=new Map();
 for(const r of roster.files){need(!byPath.has(r.path)&&r.before===null&&r.mode==="100644"&&r.type==="blob","new unique full production path "+r.path);byPath.set(r.path,r);}
 need(roster.complete_files===103&&roster.files.length===103&&roster.complete_file_bytes===roster.files.reduce((n,r)=>n+r.bytes,0)&&roster.all_paths_new===true&&roster.qualified===false,"entire103 production population and HOLD");
 need(Object.keys(lock.files).length===99&&lock.qualification==="HOLD"&&lock.actual_native_image===null,"exact99 source lock entries");
 const packageFiles={...lock.files,"source-lock.json":id(I.files["source-lock.json"])};
 need(Object.keys(packageFiles).length===100,"whole100 package including lock");
 const union={...parents.files};for(const[path,p]of Object.entries(packageFiles)){const r=byPath.get(ns+"/"+path);need(r&&same(id(r),p),"whole source package/roster identity "+path);need(!(ns+"/"+path in union),"no original input overwritten "+path);union[ns+"/"+path]=p;}
 eq(union,input.inputs,"complete307 input objects exact old207 plus new100");
 need(Object.keys(parents.files).length===207&&parents.fixed_ref===roster.parent_source_publication&&parents.namespace==="tools/current_runtime/main3884_call_forwarders_source_v1","exact original207 parent scope");
 for(const[path,p]of Object.entries(parents.files))eq(p,oldInput.inputs[path],"unchanged whole parent pin "+path);
 eq(parents.preparer,id(I.original.prepare),"exact original preparer");eq(parents.files[parents.preparer_path],parents.preparer,"original preparer full path binding");
 eq(parents.files[parents.namespace+"/facts.json"],id(I.files["parent-facts.json"]),"entire parent facts in original207");
 eq(parents.files[parents.namespace+"/complete-plan.json"],id(source.original_plan),"entire parent plan in original207");
 need(input.complete_inputs===307&&Object.keys(input.inputs).length===307&&input.input_bytes===135141144&&Object.values(input.inputs).reduce((n,r)=>n+r.bytes,0)===135141144&&input.Python_source_count===25&&Object.keys(input.inputs).filter(n=>n.endsWith(".py")).length===25,"whole input byte extent and25 Python sources");
 eq(input.limits,oldInput.limits,"all original source-preflight export limits");
 eq(input.current_facts_raw,U.identity(text["facts.json"]),"whole facts raw pin");eq(input.current_facts_canonical,U.identity(canonical(rebuilt)),"whole canonical facts pin");
 eq(input.source,current.aggregate,"input current aggregate");eq(input.parent,old.aggregate,"input parent aggregate");
 need(input.source_publication===null&&input.actual_native_image===null&&input.Python_executed===false&&input.native_executed===false&&input.actual_ELF_relocation_rows_received===false&&input.actual_stack_or_performance_checked===false&&input.native_image_inherited===false&&input.whole_binary32_domain_qualified===false&&input.affected_caller_native_regression_qualified===false&&input.qualification==="HOLD","all input null/false/HOLD boundaries");
 need(input.source_metrics.all_calls===current.counts.calls&&input.source_metrics.external_calls===current.counts.external_calls&&input.strict_global_call_limit===32768&&current.counts.external_calls<32768&&input.original_parent_external_calls===old.counts.external_calls,"whole source prediction and strict32768");
 for(const[key,name]of[["complete_facts","facts.json"],["complete_model","model.json"],["manifest","manifest.json"]])eq(index[key],{...id(I.files[name]),blob_sha:I.files[name].blob_sha,path:name},"index entire "+name);
 eq(index.complete_plan,{...id(source.candidate_plan_whole),blob_sha:source.candidate_plan_whole.blob_sha,path:"complete-plan.json"},"index entire complete plan");
 eq(index.source,current.aggregate,"index complete aggregate");
 let at=0;for(const[i,p]of index.source_parts.entries()){const r=byPath.get(ns+"/"+p.path);need(p.ordinal===i&&p.offset===at&&p.bytes>0&&p.bytes<=800000&&r&&r.blob_sha===p.blob_sha&&same(id(r),id(p))&&same(lock.files[p.path],id(p)),"source part complete identity and extent "+i);at+=p.bytes;}
 need(index.source_parts.length===17&&at===current.aggregate.bytes&&index.actual_native_image===null&&index.qualification==="HOLD"&&index.original_builder_changed===false,"all17 source parts complete extent and no image");
 return finish("facts-and-metadata",{production_roster:I.complete_production_roster,original_phase:I.old_phase,candidate_phase:I.new_phase,complete_prior_delta:I.delta_result,whole_recomputed_facts:{original:U.identity(canonical(parent)),current:U.identity(canonical(rebuilt)),core_rows:3908,support_rows:28},source_inputs:{old:207,new:100,total:307,bytes:135141144,Python:25},complete64_candidate_bindings:newRows,complete19_body_relocations:moves,complete16_callers17sites:callers,complete17_source_part_bindings:index.source_parts,counts:current.counts,original_limits:input.limits,source_part_payloads_read_in_this_phase:false,source_part_whole_verification_pending_separate_phase:true,no_actual_source_or_native_qualification:true});
}

async function reviewInterfaces(I,read,capture){
 const{need,eq,R,finish}=ctx(read,capture),raw={};
 for(const n of["compose.py","prepare.py","partition.py","source-lock.json","verify.py","input-pins.json","workflow.yml","build_portable.py","README.md"])raw[n]=await R(I.files[n],n);
 for(const n of["partition","prepare","builder","verify","workflow","input","owner"])raw["old-"+n]=await R(I.original[n],"original "+n);
 const input=JSON.parse(raw["input-pins.json"]),oldInput=JSON.parse(raw["old-input"]),source=JSON.parse(await R(I.source_input,"whole independent source input"));
 need(raw["old-builder"]===raw["build_portable.py"],"entire original builder unchanged");
 let a=raw["old-partition"];for(const[i,e]of I.complete_partition_edits.entries()){need(a.split(e.before).length===2,"unique partition before "+i);a=a.replace(e.before,e.after);}
 need(a===raw["partition.py"],"complete partition forward exact");
 let b=raw["partition.py"];for(const[i,e]of [...I.complete_partition_edits].reverse().entries()){need(b.split(e.after).length===2,"unique partition after "+i);b=b.replace(e.after,e.before);}
 need(b===raw["old-partition"]&&I.complete_partition_edits.length===8,"complete partition inverse exact");
 const fn=Object.fromEntries(["compose.py","prepare.py","partition.py","verify.py"].map(n=>[n,pyFunctions(raw[n])])),old=pyFunctions(raw["old-verify"]),v=fn["verify.py"];
 eq(Object.keys(v),Object.keys(old),"entire original preflight function order");
 const unchanged=["identity","unique","decode","physical","read","write","context"];
 for(const n of unchanged)need(old[n]===v[n],"whole unchanged original helper "+n);
 for(const n of["need","before","export","main"])need(rename(old[n])===v[n],"whole "+n+" only profile-label changes");
 need(old.verify_inputs.replace(" == 294 "," == 307 ").replace(" == 144788780,"," == 135141144,")===v.verify_inputs,"whole verify_inputs exact population changes only");
 eq(raw["verify.py"].match(/REPORT_NAMES = \([\s\S]*?\n\)/)?.[0],raw["old-verify"].match(/REPORT_NAMES = \([\s\S]*?\n\)/)?.[0],"complete18 original report names including optional failure");
 eq(input.limits,oldInput.limits,"every original source-preflight limit");
 eq(constant(raw["verify.py"],"MANIFEST_PIN"),id(I.files["input-pins.json"]),"whole preflight manifest pin");
 for(const[n,file]of[["MODEL","model.json"],["PARENT_FACTS","parent-facts.json"],["CURRENT_FACTS","facts.json"],["SOURCE_INDEX","source-index.json"],["BUILD","build_portable.py"]])eq(constant(raw["compose.py"],n),id(I.files[file]),"composer exact whole "+file);
 eq(constant(raw["compose.py"],"PARENT_PLAN"),id(source.original_plan),"composer whole original plan");
 eq(constant(raw["compose.py"],"CURRENT_PLAN"),id(source.candidate_plan_whole),"composer whole current plan");
 eq(constant(raw["compose.py"],"PARENT"),input.parent,"composer exact parent source");
 eq(constant(raw["compose.py"],"SOURCE"),input.source,"composer exact current source");
 const cp=raw["prepare.py"].match(/COMPOSER = dict\(bytes=(\d+), sha256="([0-9a-f]{64})"\)/);
 need(!!cp&&Number(cp[1])===I.files["compose.py"].bytes&&cp[2]===I.files["compose.py"].sha256,"complete composer before import");
 const required=[
 ["prepare.py","main","isolated CPython", "need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\n         and sys.version_info[:2] == (3, 12)"],
 ["prepare.py","main","fresh output outside producers","output != root and root not in output.parents and output not in root.parents\n         and output != HERE and HERE not in output.parents"],
 ["prepare.py","main","original parent same-process and argv restored","parent_status = parent_module.main()\n        finally:\n            sys.argv = original_argv"],
 ["prepare.py","main","whole parent report consumed","parent_report[\"status\"] == \"PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY\""],
 ["prepare.py","main","old parent external count preserved","parent_report[\"source_external_calls\"] == 32732"],
 ["prepare.py","main","whole source compose call","C.compose(parent_source, source_output, inputs)"],
 ["prepare.py","main","partition API argv restoration","P.main()\n        finally:\n            sys.argv = original_argv"],
 ["prepare.py","main","new partition exact external prediction","partition_report[\"predicted_external_source_call_sites\"] == 32729"],
 ["prepare.py","main","actual original builder API","build_status = P.build.main(build_argv)"],
 ["prepare.py","main","original check-only invocation","\"--check-only\", \"--output\", str(independent_output)"],
 ["prepare.py","main","zero native child lists","build_report[\"processes\"] == [] and build_report[\"units\"] == []"],
 ["prepare.py","main","whole64 three-way comparison","actual == read(independent_output / (row[\"name\"] + \".hepta\"))"],
 ["prepare.py","main","full parent final custody","check_parent_sources(parent_capture)"],
 ["prepare.py","main","whole failure traceback","complete_traceback=traceback.format_exc()"],
 ["compose.py","package","exact package population","actual == set(expected)"],
 ["compose.py","compose","all3908 original typed signatures","before[\"signatures\"][name] == after[\"signatures\"][name]"],
 ["compose.py","compose","all3907 other complete bodies","name == \"expf\" or after[\"definitions\"][name] == raw"],
 ["compose.py","compose","whole canonical facts equality","rebuilt == current_facts and encode(rebuilt) == inputs[\"facts.json\"]"],
 ["compose.py","compose","unchanged structure checker","S.check_function(name, raw)"],
 ["compose.py","compose","unchanged2047 SSA bound","highest <= 2047"],
 ["compose.py","scoped_calls","complete typed call/result predicate","tuple(types[arg] for arg in arguments) == signature[0] and\n                     results == signature[1]"],
 ["compose.py","scoped_calls","complete scoped acyclic predicate","node not in active and node in graph"],
 ["compose.py","compose","whole contiguous source parts exact","offset == len(current) and b\"\".join(pieces) == current"],
 ["compose.py","write_report_parts","whole ordered report part equality","bytes(assembled) == raw"],
 ["compose.py","compose","all affected caller native regression still required","every_affected_caller_actual_regression_required=True"],
 ["compose.py","compose","whole binary32 domain explicitly unproved","full_binary32_domain_proved=False"],
 ["compose.py","compose","no native image inherited","native_image=None, qualification=\"HOLD\""],
 ["verify.py","after","full nested reports equality","preparation[\"complete_original_partition_report\"] == partition\n         and preparation[\"complete_original_build_report\"] == build\n         and preparation[\"complete_original_parent_report\"] == parent"],
 ["verify.py","after","historical3884 refusal retained","historical[\"source_external_call_prediction\"] == 40265\n         and historical[\"original_global_prediction_accepted\"] is False"],
 ["verify.py","after","caller/numerical boundary","admission[\"every_affected_caller_actual_regression_required\"] is True\n         and admission[\"numerical_evidence_is_bounded_SOURCE_only\"] is True\n         and admission[\"full_binary32_domain_proved\"] is False"],
 ["verify.py","after","all original packing limits","admission[\"original_packing_limits\"] == plan[\"unchanged_original_packing_limits\"]"],
 ["verify.py","after","whole current model edit fields","admission[\"complete_body_edits\"] == model[\"complete_body_edits\"]"],
 ["verify.py","after","whole frozen/emitted/builder source","frozen == emitted == independent and identity(frozen) == wanted[\"source\"]"],
 ["verify.py","after","whole report ordered EOF","bytes(assembled) == raws[name]"],
 ["verify.py","after","no actual runtime qualification","runtime_qualified=False, qualification=\"HOLD\""]
 ];
 const clauses=[];for(const[file,name,label,text]of required){need(fn[file][name]?.includes(text),label);clauses.push({file:I.files[file],function:name,label,complete_required_text:text,complete_function_identity:U.identity(fn[file][name])});}
 const oldPrepare=pyFunctions(raw["old-prepare"]);
 need(oldPrepare.main.includes('status="PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"')&&oldPrepare.main.includes("source_all_calls=43583")&&oldPrepare.main.includes("source_external_calls=32732"),"original producer emits actual fields consumed by new prepare");
 for(const field of["st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"])need(raw["prepare.py"].includes('"'+field+'"')&&raw["verify.py"].includes('"'+field+'"'),"complete physical field "+field);
 need(fn["prepare.py"].physical.includes("str(getattr(value, key))")&&v.physical.includes("str(getattr(value, key))"),"physical integers use lossless decimal strings");
 const multi=raw["old-owner"].split("\n").filter(x=>x.includes(" = call(")&&x.slice(0,x.indexOf(" = call(")).includes(","));
 need(multi.length===8&&multi.every(x=>/^  [A-Za-z_][A-Za-z_0-9]*:(?:buffer|u32|u64)(?:,[A-Za-z_][A-Za-z_0-9]*:(?:buffer|u32|u64))+ = call\(/.test(x)),"eight actual Owner multi-result call syntax admitted by source parser");

 const W=JSON.parse(raw["workflow.yml"]),OW=JSON.parse(raw["old-workflow"]),J=W.jobs.source_preflight,OJ=OW.jobs.source_preflight;
 eq(Object.keys(W.jobs),["source_preflight"],"exact one source job");
 need(J.steps.length===7&&OJ.steps.length===7,"complete7 actual steps preserved");
 eq(W.permissions,{contents:"read"},"read-only repository permission");
 need(J["runs-on"]===OJ["runs-on"]&&J["timeout-minutes"]===OJ["timeout-minutes"]&&J["timeout-minutes"]===30,"original runner and30minute bound");
 const ch=J.steps[0],up=J.steps[5];
 need(ch.uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&up.uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","both exact original immutable Actions pins");
 need(ch.with.ref==="${{ github.sha }}"&&ch.with["persist-credentials"]===false&&ch.with["fetch-depth"]===1&&ch.with["sparse-checkout-cone-mode"]===false,"whole current commit without persisted credentials");
 const sparse=ch.with["sparse-checkout"].split("\n").filter(Boolean),expected=[...Object.keys(input.inputs),I.files["verify.py"].path,I.files["input-pins.json"].path,I.files["workflow.yml"].path].map(path=>"/"+path).sort();
 eq([...sparse].sort(),expected,"all310 exact source checkout paths");
 need(new Set(sparse).size===310,"unique exact310 paths");
 const pinMap=J.steps[1].run.match(/^expected = (\{[^\n]+\})$/m);need(!!pinMap,"actual controller pin map exists");
 eq(JSON.parse(pinMap[1]),{[I.files["verify.py"].path]:id(I.files["verify.py"]),[I.files["input-pins.json"].path]:id(I.files["input-pins.json"])},"whole actual controller pin map exact");
 for(const[i,phase]of[[1,"before"],[3,"after"],[4,"export"]])need(J.steps[i].run.includes("python3.12 -I -S -B "+I.files["verify.py"].path+" --phase "+phase+' --output "$RUNNER_TEMP/hia-main3908-exp-source-preflight"'),"actual verify API "+phase);
 need(J.steps[2].run==='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+I.files["prepare.py"].path+' --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-exp-source-preflight/prepared"\n',"entire source prepare command exact");
 for(const i of[1,2,3,4])need(J.steps[i].run.startsWith("set -euo pipefail\nulimit -s 8192\n"),"original shell and8192 stack "+i);
 need(J.steps[4].if==="${{ always() }}"&&J.steps[5].if==="${{ always() }}"&&J.steps[6].if==="always() && steps.evidence.outputs.artifact-id != ''","export upload artifact identity always paths");
 need(up.id==="evidence"&&up.with["include-hidden-files"]===true&&up.with["if-no-files-found"]==="error"&&up.with["retention-days"]===30&&up.with["compression-level"]===6,"full artifact original policy");
 eq(W.on.push.branches,["hia/continuation-20261215"],"fixed branch trigger");
 need(J.steps[6].run.includes('re.fullmatch(r"[0-9a-f]{64}",value["RECEIVED_ARTIFACT_DIGEST"])'),"complete actual artifact digest");
 const edits=[];
 function diff(a,b,path){if(same(a,b))return;if(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&same(Object.keys(a),Object.keys(b))){for(const k of Object.keys(a))diff(a[k],b[k],[...path,k]);return;}edits.push({path,complete_before:a,complete_after:b});}
 diff(OW,W,[]);
 function apply(base,list,reverse){const out=JSON.parse(JSON.stringify(base));for(const e of list){let p=out;for(const k of e.path.slice(0,-1))p=p[k];const k=e.path.at(-1),before=reverse?e.complete_after:e.complete_before,after=reverse?e.complete_before:e.complete_after;need(same(p[k],before),"exact workflow before "+e.path.join("."));p[k]=after;}return out;}
 const fwd=apply(OW,edits,false),rev=apply(W,[...edits].reverse(),true);
 need(JSON.stringify(fwd,null,2)+"\n"===raw["workflow.yml"]&&JSON.stringify(rev,null,2)+"\n"===raw["old-workflow"],"entire workflow exact forward/reverse bytes");
 const changed=Object.keys(v).filter(n=>old[n]!==v[n]).map(n=>({name:n,complete_before:old[n],complete_after:v[n]}));
 return finish("python-source-and-workflow-interface",{
  production_roster:I.complete_production_roster,
  complete_partition_transaction:{before:I.original.partition,after:I.files["partition.py"],edits:I.complete_partition_edits,whole_forward:true,whole_reverse:true},
  full_static_source_interfaces:clauses,complete_preflight_function_changes:changed,whole_unchanged_preflight_functions:unchanged,
  complete_workflow_transaction:{before:I.original.workflow,after:I.files["workflow.yml"],edits,whole_forward:true,whole_reverse:true,actual_steps:7,complete_checkout_paths:sparse},
  complete_original_Owner_multiple_result_call_lines:multi,
  source_review_boundary:"Complete source/data interfaces reviewed; these are static SOURCE checks. CPython parse/import/preparation and real emitted outputs must be produced by the7-step CI; none executed here.",
  no_confirmed_SOURCE_blocker:true,actual_source_execution:null,actual_native_image:null,affected_caller_regressions:"HOLD"
 });
}
return{reviewFacts,reviewInterfaces};
}
