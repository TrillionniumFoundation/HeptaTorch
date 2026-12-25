async function reviewFinalObservingColdDraft(IO, H) {
"use strict";
const INPUTS = {
  "original_program": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7",
    "bytes": 32152,
    "sha256": "af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"
  },
  "original_input": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "draft_program": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/qualify_two_cold.py",
    "blob_sha": "221c094dc0c0295e34ce6161b0dde14ae8c9ff24",
    "bytes": 48829,
    "sha256": "3e897a4d92f9758411decf64903257751d87b184fae67abf93ad73ac602f6988"
  },
  "input_plan": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/input-plan.json",
    "blob_sha": "0303ba6befca5dfe57f030ec94389a061fec03d0",
    "bytes": 5410,
    "sha256": "5ae16b66f5ffb658448ce5aff510fe7b5d3b843212af8fa052540e41fb504170"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/complete-program-derivation.json",
    "blob_sha": "6bb427f2c9ef5e517d86b09c4fbb8ab822d79352",
    "bytes": 186494,
    "sha256": "2fb0d49cdbb620a1d5ba7de7e0a3e1c4c35f796725191f0263e76b64125744be"
  },
  "materializer_draft": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/materialize_source.py",
    "blob_sha": "427f24429514830658f7ac61d314745525693c22",
    "bytes": 35220,
    "sha256": "0db3b0b19ae335403f683abca5a5ef69e5bfd10c73a0dc1a3332b15b7a69272e"
  },
  "materializer_ready": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/READY-unbound-interface.json",
    "blob_sha": "210ada5bb33d4062ad884284ed36da11ee8af08d",
    "bytes": 13159,
    "sha256": "ee8670784466a1eb3d2129c9aa775f00df669e380a0c392b1d45bbd4657465e4"
  },
  "batch_draft": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/draft-interface-v2/batch_source.py",
    "blob_sha": "dcfa9663f05bb52380ce1a7d08c511fd886d8c21",
    "bytes": 24503,
    "sha256": "39d2218e0dcd187bbdb5216ec1d3fc6d9e5c12fa469301f8880b453666f39625"
  },
  "object_helper": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py",
    "blob_sha": "c2b739923def92411b07c0c3d008218b975405e5",
    "bytes": 17652,
    "sha256": "99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"
  },
  "definition_parser_donor": {
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  }
};
const checks=[], facts=[], values={};
function need(ok,label){ if(!ok) throw Error(label); checks.push(label); }
function equal(a,b){ if(a===b)return true; if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;
 if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k])); }
function id3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function exact(raw,before,after,label){need(raw.split(before).length===2,label+": one complete preimage");return raw.replace(before,after);}
function has(raw,token,label){need(raw.includes(token),label);}
const roles=Object.keys(INPUTS);
const settled=await Promise.allSettled(roles.map(role=>IO.read(INPUTS[role])));
for(let i=0;i<roles.length;i++){const role=roles[i],r=settled[i];need(r.status==="fulfilled","whole fixed read: "+role);
 const raw=r.value;need(typeof raw==="string"&&equal(H.identity(raw),id3(INPUTS[role])),"whole three identities: "+role);
 values[role]=raw;facts.push({role,...INPUTS[role]});}
const Q0=values.original_program,Q=values.draft_program,I0=JSON.parse(values.original_input);
const plan=JSON.parse(values.input_plan),D=JSON.parse(values.derivation),M=values.materializer_draft,B=values.batch_draft,O=values.object_helper;
const MR=JSON.parse(values.materializer_ready);
need(equal(D.before_program,INPUTS.original_program)&&equal(D.after_program,INPUTS.draft_program)
 &&equal(D.original_input,INPUTS.original_input)&&equal(D.input_plan,INPUTS.input_plan),"exact complete program/input/plan derivation pins");
need(D.complete_before_program===Q0&&D.complete_after_program===Q,"complete before and after program bodies");
let forward=Q0;for(const [i,p]of D.ordered_exact_whole_source_replacements.entries())forward=exact(forward,p.before,p.after,"whole source forward "+i+" "+p.role);
need(forward===Q,"whole program exact forward");
let inverse=Q;for(const [i,p]of D.ordered_exact_whole_source_replacements.slice().reverse().entries())inverse=exact(inverse,p.after,p.before,"whole source inverse "+i+" "+p.role);
need(inverse===Q0,"whole program exact inverse");
const parse=Function(values.definition_parser_donor+";return completePythonDefinitions")();
const defs=raw=>Object.fromEntries(parse(raw).filter(r=>r.indent===0).map(r=>[r.name,r.body]));
const before=defs(Q0),after=defs(Q),md=defs(M),bd=defs(B),od=defs(O);
need(Object.keys(before).length===15&&Object.keys(after).length===17,"all fifteen original and two explicit new top-level functions");
need(equal(Object.keys(after).filter(n=>!Object.hasOwn(before,n)),["require_bound","final_source_authority"]),"only two added authority helpers");
const preserved=["require","identity","initial_read","module","elf_header","verify_cold","output_tree"];
need(equal(D.preserved_whole_functions,preserved),"explicit seven unchanged functions");
for(const row of D.top_level_original_function_map){
 need(Object.hasOwn(before,row.name)&&Object.hasOwn(after,row.name),"whole mapped definition: "+row.name);
 need(equal(H.identity(before[row.name]),row.before)&&equal(H.identity(after[row.name]),row.after),"definition three identities: "+row.name);
 need((before[row.name]===after[row.name])===row.whole_function_unchanged,"exact function preservation flag: "+row.name);
}
for(const name of preserved)need(before[name]===after[name],"entire original function remains: "+name);
need(equal(D.top_level_original_function_map.map(r=>r.name),Object.keys(before)),"every original definition in original order mapped");
let c=before.compare_builds;
need(D.compare_builds_exact_replacements.length===5,"compare exact signature, two predicates and two descriptions only");
for(const [i,e]of D.compare_builds_exact_replacements.entries())c=exact(c,e.before,e.after,"compare forward "+i);
need(c===after.compare_builds&&D.compare_builds_complete_before===before.compare_builds&&D.compare_builds_complete_after===c,"whole compare exact forward and complete bodies");
for(const [i,e]of D.compare_builds_exact_replacements.slice().reverse().entries())c=exact(c,e.after,e.before,"compare inverse "+i);
need(c===before.compare_builds,"whole compare exact inverse");
const comp=after.compare_builds;
has(comp,'left["unchanged_object_count"] == right["unchanged_object_count"] == expected_original_objects',"actual admitted original-object count, no fake25");
has(comp,'left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == expected_external_calls',"actual admitted final relocation count, no fake24247");
const equalityLoop=before.compare_builds.slice(before.compare_builds.indexOf('    for name in left["products"]:'),before.compare_builds.indexOf('    A.need(A.same(left["stack"]'));
has(comp,equalityLoop,"entire original68 product whole-byte equality loop");
has(comp,'len(left["products"]) == 68',"complete68 roster");
has(comp,'if name.endswith(".o")]) == 64',"all64 objects in equality roster");
const oldCmd=before.commands,newCmd=after.commands;
const oldStart=oldCmd.indexOf('    return [('),newStart=newCmd.indexOf('    batch = [');
need(newStart>0&&oldStart>0,"complete command source boundaries");
need(newCmd.slice(0,newStart).replace('    require_bound()\n','')===oldCmd.slice(0,oldStart),"entire original twelve-phase argv construction unchanged");
const oldRows=oldCmd.slice(oldStart).replace('    return [','    phases = [');
const insert='            ("conv-read", conv + ["--mode", "read"], 600),\n            ("source-batch", batch + ["--mode", "run"], 600),\n            ("source-batch-read", batch + ["--mode", "read"], 600)] + [';
const expectedRows=oldRows.replace('            ("conv-read", conv + ["--mode", "read"], 600)] + [',insert);
const actualRows=newCmd.slice(newCmd.indexOf('    phases = ['),newCmd.indexOf('    require(len(phases)'));
need(actualRows===expectedRows,"original twelve phase rows and both330 cold argv unchanged around exactly two600 additions");
has(newCmd,'str(repository / SOURCE_BATCH["path"])',"actual fixed batch program");
has(newCmd,'str(repository / SOURCE_BATCH_INPUT["path"])',"actual fixed batch input");
has(newCmd,'"--input-sha256", SOURCE_BATCH_INPUT["sha256"]',"actual batch complete input SHA");
has(newCmd,'"--scope", str(output), "--output", str(output / "source-cascade")',"real same-scope batch roots");
has(newCmd,'[interpreter, "-I", "-S", "-B"',"real batch -I-S-B subprocess");
for(const name of ["bootstrap","commands","source_state","calculate","run","read_complete","main"]){
 const signatureEnd=after[name].indexOf('):\n');
 need(signatureEnd>=0&&after[name].slice(signatureEnd+3).startsWith('    require_bound()\n'),"first public guard before file access: "+name);
}
for(const name of plan.unbound_constant_roles){
 need(new RegExp("^"+name+" = None$","m").test(Q),"literal None final binding: "+name);
}
need(plan.status==="UNBOUND_INTERFACE_PLAN_NOT_A_RUNTIME_INPUT","plan cannot be used as runtime input");
for(const k of ["final_runtime_input","final_input_sha256","final_profile","final_source_census","final_source82","final_client14","original_object_expectations","final_runtime_file_count","final_runtime_python_count","final_runtime_bytes"])
 need(plan[k]===null,"no fabricated final field: "+k);
need(equal(plan.draft_program,INPUTS.draft_program)&&equal(plan.before_input,INPUTS.original_input),"plan complete fixed program and original input");
const preservedFields=Object.keys(I0).filter(k=>!plan.exact_fields.changed.includes(k)).sort();
need(equal(plan.exact_fields.preserved_from_complete_original_input,preservedFields),"all unchanged original input fields enumerated");
need(plan.exact_fields.changed.length===12&&plan.exact_fields.added.length===8,"exact twelve changed and eight added input roles");
need(I0.retained_files.length===68&&Object.keys(I0.limits).length===14,"complete original68 retained and14 limits descriptor counts");
const uniqueOldPaths=new Set(I0.files.map(p=>p.path));
need(uniqueOldPaths.size===I0.files.length&&I0.file_count===I0.files.length,"whole original runtime descriptors unique and count exact");
need(I0.full_file_bytes===I0.files.reduce((n,p)=>n+p.bytes,0),"whole original runtime byte sum exact");
need(I0.python_count===I0.files.filter(p=>p.path.endsWith(".py")).length,"whole original Python descriptor count exact");
has(after.bootstrap,'for pin in donor["files"] + MI["files"] + batch_binding[2]["files"] + FI["files"]:',"all original and all final runtime input unions retained");
has(after.bootstrap,'set(I) == set(donor) | set(additions)',"complete input key-set equality");
has(after.bootstrap,'for key in set(donor) - changed:',"every untouched original input field retained");
has(after.bootstrap,'compile(raw, str(path), "exec", dont_inherit=True, optimize=0)',"all declared whole Python compiled during real bootstrap");
has(after.bootstrap,'and P.same(I["retained_files"], donor["retained_files"])',"all68 exact retained descriptor values");
need(equal(MR.program,INPUTS.materializer_draft),"actual final M draft READY names exact program");
has(md.bind,'return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]',"actual M bind8 return");
has(after.bootstrap,'old = binding[2][2]',"actual old fifteen-slot Q from nested M binding");
has(after.bootstrap,'batch, batch_binding, MI = binding[3], binding[4], binding[6]',"actual batch and final M input slots");
has(after.bootstrap,'chain = (*original_chain, M, binding)',"original six slots plus exact new M binding");
has(after.run,'M.run_source(*binding, output, output / "observing-source")',"actual M10 run before first cold");
has(after.run,'M.read_source(*binding, output, output / "observing-source")',"actual M10 independent read before first cold");
has(after.source_state,'M.read_source(*binding, output, output / "observing-source")',"full final M10 read again during final calculation");
has(md.run_source,'def run_source(repository, old_M, old_binding, batch, batch_binding, O, I,\n               input_fact, parent_output, output):',"M run ten-position API");
has(md.read_source,'def read_source(repository, old_M, old_binding, batch, batch_binding, O, I,\n                input_fact, parent_output, output):',"M read ten-position API");
has(md.parent_source,'batch.read_source(batch_binding, parent_output,',"M actual independent batch reader");
has(md.parent_source,'batch_read["independent_batch_report_recomputed"] is True',"M rejects saved-only batch result");
has(md.parent_source,'parent_output / "source-cascade", 7)',"M full original final SOURCE checked_read index7");
has(bd.run_source,'independent_batch_report_recomputed=False',"batch run truthfully returns saved-only status");
has(bd.read_source,'independent_batch_report_recomputed=True',"batch independent reader returns recomputed flag");
has(bd.main,'with deadline():',"batch permanent600 deadline remains");
has(after.final_source_authority,'M.source_contract(*binding[:7])',"whole M source contract seven actual arguments");
has(after.final_source_authority,'M.lookup_census(FD, MI["final_census_paths"])',"census read from explicit complete final derivation locations");
need(!Q.includes('FI["source_counts"]'),"no guessed final input census field");
has(after.final_source_authority,'and P.same(FR["derivation"], FINAL_SOURCE_DERIVATION)',"entire final READY/input/derivation agreement");
for(const key of ["source_root","source82","client_root","whole_client14","original_source_state","complete_final_SOURCE","final_candidate","original_object_names","original_object_domain","original_object_admission","object_domain_transfer"]){
 has(md.read_source,key+"=","M actual result field: "+key);
 has(after.source_state,'admission["'+key+'"]',"Q actual result consumer: "+key);
}
has(md.read_source,'status="PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"',"actual M final read status");
has(after.source_state,'admission["status"] == "PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"',"Q exact final M status");
has(md.calculate,'admission = O.admit_original_object_domain(','physical O helper actually invoked');
has(md.calculate,'custody, repository, original_root,','physical O receives original closed-round root');
has(md.parent_source,'source = parent_output / "closed-round/source82"',"actual final physical admission root");
has(after.source_state,'object_admission["candidate_root"] == str(output / "closed-round/source82")',"Q same actual final admission root");
has(after.source_state,'pure_authority_substituted=False',"Q excludes historical pure authority substitution");
has(after.source_state,'helper_invoked_on_observing_root=False',"Q uses explicit proven domain transfer");
has(after.source_state,'source82_before=FI["source82"], source82_after=source82',"complete before/after physical maps retained");
has(after.source_state,'derived = O.derive_domain(C, source82, manifest)',"Q independently derives observer unit domain");
has(after.source_state,'P.same(derived, domain)',"entire domain equality");
has(after.source_state,'P.same(I["unchanged_original_objects"], domain["unchanged_original_objects"])',"fixed final input map equals actual admitted original domain");
has(od.derive_domain,'len(unchanged) + len(changed_units) == 64',"original helper exhaustive64 partition");
has(od.derive_domain,'len(unchanged) + len(changed) == 52',"original helper preserves all52 original unit gates");
has(od.admit_original_object_domain,'physical_source82_whole_read": True',"object authority actual82 whole files");
has(od.admit_original_object_domain,'physical_unit64_whole_read": True',"object authority actual64 whole units");
has(after.calculate,'unit_names == domain["manifest_unit_order"]',"actual final manifest order retained");
has(after.calculate,'[name for name in unit_names if name in changed] == domain["changed_units"]',"actual final changed set exactly admitted complement");
has(after.calculate,'expected_original_objects=len(original_names)',"compare original count from admitted complete domain");
has(after.calculate,'expected_external_calls=counts["external_calls"]',"compare relocation count from admitted final census");
for(const oldGate of ['== 24247','== 25','== 39'])need(!Q.includes(oldGate),"no stale current comparison "+oldGate);
for(const token of ['complete_core_bodies_matched=4211, functions=4211, units_planned=52','C["counts"]["external_calls"] == 22154','len(B["limits"]) == 14','len(B["processes"]) == 65','len(products) == 68','p["stdout_EOF"] is True','p["stderr_EOF"] is True','0 < relocations == source_report["external_call_sites"] < 32768'])
 has(after.verify_cold,token,"whole original strict cold gate: "+token);
const simpleChanges={
 read_complete:[['    require_bound()\n',''],['"entire independently recomputed final main64 report bytes/value"','"entire independently recomputed main4396 report bytes/value"']],
 run:[['    require_bound()\n',''],['schema="heptatorch.main64-final-observing-two-cold.failure.v1"','schema="heptatorch.main4396-observing-two-cold.failure.v1"']],
 main:[['    require_bound()\n',''],['functions=result["value"]["functions"], units=result["value"]["units"],\n        products_per_build=68, numerical_qualification=False,','functions=4396, units=64, products_per_build=68, numerical_qualification=False,']]
};
for(const [name,edits]of Object.entries(simpleChanges)){let v=after[name];for(const [a,b]of edits)v=exact(v,a,b,"complete original "+name+" inverse");need(v===before[name],"whole "+name+" retains original lifecycle beyond explicit guard/schema/output changes");}
const budget=D.schedule;
need(budget.retained_original12.length===12&&budget.appended_before_original_two_cold.length===2&&budget.original_two_cold.length===2,"complete phase populations12+2+2");
const sum=a=>a.reduce((n,x)=>n+Number(x.split(":")[1]),0);
need(sum(budget.retained_original12)===8640&&sum(budget.appended_before_original_two_cold)===1200&&sum(budget.original_two_cold)===660,"actual phase cap sums");
need(8640+1200+660===budget.total_inner_phase_caps&&budget.total_inner_phase_caps===10500,"10500 phase cap total");
need(budget.explicit_wait_bound_sum===16*31&&budget.run_envelope===10500+16*31+528&&budget.run_envelope===11524,"explicit supervision and unchanged IO margin arithmetic");
need(budget.controller_envelope===11524+600+300&&budget.controller_envelope===12424,"complete run/read/controller sum");
need(budget.measured_runtime===false&&budget.remaining_IO_margin_proven_sufficient===false,"no observed IO or worst-case fit qualification");
for(const [name,value]of Object.entries({RUN_PHASE_SECONDS:10500,PHASE_COUNT:16,RUN_SECONDS:11524,READ_SECONDS:600,CONTROLLER_SECONDS:12424}))
 need(new RegExp("^"+name+" = "+value+"$","m").test(Q),"exact draft cap "+name);
need(D.qualification.CPython_executed===false&&D.qualification.large_SOURCE_read===false&&D.qualification.compiler_executed===false&&D.qualification.linker_executed===false&&D.qualification.native_executed===false&&D.qualification.qualification_transferred===false,"all execution boundaries remain unqualified");
const unique=new Map(facts.map(p=>[p.blob_sha,p]));
return {
 schema:"heptatorch.main64-final-observing-two-cold.unbound-interface-static-review.v1",
 status:"PASS_COMPLETE_SMALL_SOURCE_DERIVATION_ONLY_UNBOUND",
 assertions:checks.length,complete_small_logical_files:facts.length,complete_unique_small_files:unique.size,
 complete_small_bytes:facts.reduce((n,p)=>n+p.bytes,0),complete_unique_small_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),
 facts,checks,original_function_count:15,new_function_count:17,unchanged_original_functions:preserved,
 complete_forward_inverse:true,original_verify_cold_unchanged:true,
 actual_final_materializer_interface:{bind_slots:8,run_read_positions:10,old_original_Q_binding:"binding[2][2]"},
 budget,required_final_bindings:plan.unbound_constant_roles,
 final_input_present:false,final_census_present:false,
 qualification:{static_interface_only:true,CPython_executed:false,large_SOURCE_read:false,full_runtime_closure_read:false,compiler_executed:false,linker_executed:false,native_executed:false,numerical_qualification:false,qualification_transferred:false},
 scope:"Author-side complete small program/input-plan derivation and actual fixed M/batch/O source interfaces. Final SOURCE runtime and final input remain absent. This does not assert executable admission, elapsed budget fit, report capacity or native qualification."
};
}
