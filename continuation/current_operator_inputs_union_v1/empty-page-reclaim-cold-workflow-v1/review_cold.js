"use strict";
const COMBINED_COLD_DERIVATION = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/complete-derivation.json","blob_sha":"04c99e5d68c21c727aa391b3d6823e48f1ab02f7","bytes":329636,"sha256":"4814afc9ae74732ee4e806961df64172fac7434861e6bdbcc1bfd2b2fab2684c"};

async function runCombinedEmptyPageColdReview(IO,H){
  const seen={},body={},checks=[];
  function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object"){const o={};for(const k of Object.keys(v).sort())o[k]=canonical(v[k]);return o;}return v;}
  function enc(v){return JSON.stringify(canonical(v),null,2)+"\n";}
  function same(a,b){return enc(a)===enc(b);}
  function need(v,label){checks.push({id:label,passed:!!v});if(!v)throw Error(label);}
  function idOnly(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(p){
    const key=p.path+"::"+p.blob_sha;
    if(!(key in body)){const raw=await IO.read(p);need(same(H.identity(raw),idOnly(p)),"whole:"+p.path);body[key]=raw;seen[key]=p;}
    return body[key];
  }
  function topFunction(raw,name){
    const start=raw.indexOf("def "+name+"(");need(start>=0,"function:"+name);
    const re=/\n(?:def [A-Za-z_][A-Za-z_0-9]*\(|if __name__)/g;re.lastIndex=start+1;
    const next=re.exec(raw);return raw.slice(start,next?next.index+1:raw.length);
  }
  function get(v,path){for(const k of path)v=v[k];return v;}
  function change(value,operation,inverse){
    const root=JSON.parse(JSON.stringify(value)),path=operation.path;
    const parent=get(root,path.slice(0,-1)),key=path[path.length-1];
    if(operation.kind==="insert_sorted_file_pins"){
      const rows=parent[key],map=Object.fromEntries(rows.map(p=>[p.path,p]));
      need(rows.length===(inverse?operation.after_count:operation.before_count),"JSON:file-population");
      for(const p of operation.additions){
        if(inverse){need(same(map[p.path],p),"JSON:remove-exact-added-pin");delete map[p.path];}
        else {need(!(p.path in map),"JSON:add-new-pin");map[p.path]=p;}
      }
      parent[key]=Object.keys(map).sort().map(n=>map[n]);
    }else if(operation.kind==="replace"){
      need(same(parent[key],inverse?operation.after:operation.before),"JSON:exact-replace-before");
      parent[key]=inverse?operation.before:operation.after;
    }else if((operation.kind==="add")!==inverse){
      need(!(key in parent),"JSON:exact-absent-field");parent[key]=operation.value;
    }else{
      need(key in parent&&same(parent[key],operation.value),"JSON:exact-present-field");delete parent[key];
    }
    return root;
  }
  const D=JSON.parse(await read(COMBINED_COLD_DERIVATION));
  need(D.schema==="heptatorch.operator-inputs-empty-page-reclaim.cold-complete-derivation.v1"
       &&D.program_routes.length===5&&D.json_routes.length===2,"exact5program2JSON");
  const routes={};let literalGroups=0,unchangedFunctions=0;
  for(const r of D.program_routes){
    const old=await read(r.before),after=await read(r.after);routes[r.role]={old,after,pin:r.after};
    let current=old;
    for(const e of r.edits){
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"
           &&e.before!==e.after&&Number.isSafeInteger(e.count)&&e.count>0,"literal:typed-distinct");
      need(current.split(e.before).length-1===e.count,"literal:exact-forward-count");
      current=current.split(e.before).join(e.after);literalGroups++;
    }
    need(current===after,"program:complete-forward:"+r.role);
    for(const e of r.edits.slice().reverse()){
      need(current.split(e.after).length-1===e.count,"literal:exact-inverse-count");
      current=current.split(e.after).join(e.before);
    }
    need(current===old,"program:complete-inverse:"+r.role);
    for(const f of r.unchanged_complete_functions){
      const a=topFunction(old,f.name),b=topFunction(after,f.name);
      need(a===b&&same(H.identity(a),f.identity),"unchanged-whole:"+r.role+":"+f.name);unchangedFunctions++;
    }
  }
  const json={};let jsonOperations=0;
  for(const r of D.json_routes){
    const before=await read(r.before),after=await read(r.after),a=JSON.parse(before),b=JSON.parse(after);
    let value=a;for(const op of r.operations){value=change(value,op,false);jsonOperations++;}
    need(same(value,b)&&enc(value)===after,"JSON:complete-forward:"+r.role);
    for(const op of r.operations.slice().reverse())value=change(value,op,true);
    need(same(value,a)&&enc(value)===before,"JSON:complete-inverse:"+r.role);
    json[r.role]={before:a,after:b,pin:r.after};
  }
  const W=json.WorkflowInput.after,J=json.Input.after,oldW=json.WorkflowInput.before,oldJ=json.Input.before;
  const PI=JSON.parse(await read(D.production_SOURCE.input));
  const P=await read(D.production_SOURCE.program);
  await read(D.production_SOURCE.ready);
  need(W.schema==="heptatorch.operator-inputs-empty-page-reclaim.cold-workflow-input.v1"
       &&J.schema==="heptatorch.operator-inputs-empty-page-reclaim.cold-input.v1","new-contract-domains");
  const fixed={};
  for(let start=0;start<W.files.length;start+=16){
    const pins=W.files.slice(start,start+16);
    const results=await Promise.allSettled(pins.map(async p=>{
      const key=p.path+"::"+p.blob_sha;
      return {pin:p,key,raw:key in body?body[key]:await IO.read(p)};
    }));
    for(let i=0;i<results.length;i++){
      if(results[i].status!=="fulfilled")throw results[i].reason;
      const r=results[i].value;
      if(!(r.key in body)){need(same(H.identity(r.raw),idOnly(r.pin)),"whole:"+r.pin.path);body[r.key]=r.raw;seen[r.key]=r.pin;}
    }
  }
  for(const pin of W.files){
    need(Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256"&&Number.isSafeInteger(pin.bytes)
         &&pin.bytes>0&&!(pin.path in fixed),"unique-whole-runtime-pin");
    fixed[pin.path]=pin;await read(pin);
  }
  need(W.file_count===351&&W.python_count===181&&W.full_file_bytes===21710139
       &&W.files.length===351&&W.files.filter(p=>p.path.endsWith(".py")).length===181
       &&W.files.reduce((n,p)=>n+p.bytes,0)===21710139
       &&same(Object.keys(fixed),Object.keys(fixed).sort()),"entire351-181-21710139");
  for(const [label,pins] of [["old334",oldW.files],["old326",oldJ.files],["production334",PI.files],["new340",J.files]]){
    for(const pin of pins)need(same(fixed[pin.path],pin),"retained:"+label+":"+pin.path);
  }
  need(J.file_count===340&&J.python_count===172&&J.full_file_bytes===21191581
       &&J.files.length===340&&J.files.filter(p=>p.path.endsWith(".py")).length===172
       &&J.files.reduce((n,p)=>n+p.bytes,0)===21191581,"cold340-172-21191581");
  function union(rows){
    const map={};for(const p of rows){need(!(p.path in map)||same(map[p.path],p),"registry:no-conflict");map[p.path]=p;}
    return Object.keys(map).sort().map(n=>map[n]);
  }
  need(same(J.files,union([...oldJ.files,D.json_routes.find(r=>r.role==="Input").before,
       ...PI.files,D.production_SOURCE.input,...Object.values(J.programs)])),"exact-cold-registry");
  need(same(W.files,union([...oldW.files,D.json_routes.find(r=>r.role==="WorkflowInput").before,
       ...PI.files,D.production_SOURCE.input,...J.files,json.Input.pin,...Object.values(W.programs)])),"exact-workflow-registry");
  need(same(W.production_input,D.production_SOURCE.input)&&same(J.production_input,W.production_input)
       &&same(W.programs.production,D.production_SOURCE.program)
       &&same(J.programs.production,W.programs.production)
       &&same(W.programs.cold,routes.Q.pin)&&same(W.programs.runner,routes.Runner.pin)
       &&same(W.programs.emit,routes.emit.pin)&&same(W.programs.syntax_preflight,routes.syntax_preflight.pin),"all-new-program-bindings");
  const constants={};
  for(const name of ["PRODUCTION_APPLY","PRODUCTION_INPUT","PREDECESSOR_INPUT"]){
    const match=routes.Q.after.match(new RegExp("^"+name+" = (\\{[^\\n]+\\})$","m"));
    need(!!match,"Q:constant:"+name);constants[name]=JSON.parse(match[1]);
  }
  need(same(constants.PRODUCTION_APPLY,W.programs.production)&&same(constants.PRODUCTION_INPUT,W.production_input)
       &&same(constants.PREDECESSOR_INPUT,D.json_routes.find(r=>r.role==="Input").before),"Q:exact-fixed-constants");
  const beforeCounts={functions:4230,blocks:43415,instructions:199420};
  const afterCounts={functions:4230,blocks:43453,instructions:199759};
  need(same(PI.before_counts,beforeCounts)&&same(PI.after_counts,afterCounts)
       &&same(W.source_gate.runtime_counts,beforeCounts)&&same(W.production_gate.runtime_counts,afterCounts)
       &&same(J.runtime_counts,afterCounts)&&same(J.candidate_runtime,PI.after_runtime)
       &&PI.after_runtime.blob_sha==="775ed658a4e089c07c87319302018fee264f2f42"
       &&PI.after_runtime.bytes===14696970
       &&PI.after_runtime.sha256==="7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c","exact-parent-and-new-aggregate-domains");
  need(Object.keys(PI.future_unchanged_original_objects).length===45&&J.unchanged_object_count===45
       &&W.cold_gate.unchanged_objects_each===45&&J.external_source_call_sites===22463
       &&W.cold_gate.external_source_call_sites===22463
       &&PI.external_source_call_sites.before===22398&&PI.external_source_call_sites.after===22463,
       "45-originals-and22463-source-calls");
  need(J.units_each===53&&J.processes_each===54&&J.products_each===57&&J.cold_count===2
       &&J.builder_seconds===330&&J.tool_seconds===120&&J.production_run_seconds===600
       &&J.production_read_seconds===600&&J.cold_outer_seconds===2040
       &&J.maximum_nested_child_seconds===1860&&2*600+2*330===1860&&1860<2040,
       "exact-nested-source-and-cold-budgets");
  for(const key of ["core_input","core_program","source_gate","source_workflow_input","deadlines_seconds",
       "stage_deadlines_seconds","stage_supervision","standalone_read_contract","budgets","scope","execution"]){
    need(same(W[key],oldW[key]),"entire-old-parent-contract:"+key);
  }
  for(const key of Object.keys(oldW.cold_supervision))need(same(W.cold_supervision[key],oldW.cold_supervision[key]),"old-cold-budget:"+key);
  need(W.cold_supervision.total_supervised_envelope_seconds===8160&&W.execution.execution_step_minutes===150
       &&W.execution.job_minutes===165,"unchanged-top-level-envelopes");
  const sourceFns=["run_phase","recovered_source","read_operator_source","read_stage","read_source"];
  for(const name of sourceFns)need(topFunction(routes.Runner.old,name)===topFunction(routes.Runner.after,name),"frozen-full-source-reader:"+name);
  const productionBinding=[
    'P.bind_input(root, root / PRODUCTION_INPUT["path"]',
    'P.read_source_report(root, PI, input_pin, parent_scope, output, pcustody)',
    'returned = S.supervise_parent(argv, directory, 600, cwd=str(root))',
    'phase = R.stopped(A, custody, S, directory, argv, 600, frozen, {0}, True)',
    'and proof["unchanged_functions"] == 4229',
    'and proof["source_external_calls_after"] == 22463',
    'scope.name + "-empty-page-source"',
    'A.need(len(source_files) == 86'];
  for(const fragment of productionBinding)need(routes.Q.after.includes(fragment),"new-Q-interface:"+fragment);
  need(P.includes('def bind_input(repository, input_path, input_sha256, custody, caller_file):')
       &&P.includes('def read_source_report(repository, I, input_pin, parent_scope, output, custody):')
       &&P.includes('complete_source71=')&&P.includes('complete_client14='),"whole-new-P-return-interface");
  const main=topFunction(routes.Q.after,"main");
  need(main.indexOf("run_production(")<main.indexOf("source_state(")
       &&main.indexOf("source_state(")<main.indexOf("for label in STAGES:")
       &&main.indexOf("for label in STAGES:")<main.indexOf("final = source_state("),"actual-production-before-build-and-after-readback");
  need(routes.Q.after.includes('and "production_retention_error" not in report')
       &&routes.Q.after.includes('report["original_production_failure"] = dict(')
       &&routes.Runner.after.includes('report["failed_cold_original_error"] = partial["value"].get("error")')
       &&routes.Runner.after.includes('copied = A.put_complete_report(target, raw)')
       &&routes.Runner.after.includes('custody.read(path, original, 64 << 20) == raw'),"complete-original-failure-preservation");
  const oldRoles=oldW.console.roles,roles=W.console.roles;
  need(oldRoles.length===60&&roles.length===69&&same(roles.slice(0,60),oldRoles)
       &&new Set(roles.map(r=>r[0])).size===69&&new Set(roles.map(r=>r[1])).size===69
       &&W.console.one_shared_budget_bytes===2097152,"original60-and-new9-one-budget");
  const priority=W.console.complete_payload_priority_roles;
  need(same(priority.slice(4),oldW.console.complete_payload_priority_roles)&&priority.length===18
       &&priority.every(p=>roles.some(r=>r[0]===p)),"all-old-priorities-plus-new-whole-source-failure");
  need(routes.emit.after.includes("len(roles) == 69")
       &&routes.emit.after.includes("priority = tuple("+JSON.stringify(priority)+")"),"emitter-exact-role-and-priority-ledger");
  const wf=routes.Workflow.after;
  const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/.*\n)+)/g)].map(m=>m[1].trim().split("\n").map(x=>x.trim().slice(1)));
  need(sparse.length===2&&same(sparse[0],[D.new_cold.workflow.path,D.new_cold.workflow_input.path,...W.files.map(p=>p.path)].sort())
       &&sparse[0].length===353&&new Set(sparse[0]).size===353,"all353-exact-current-checkout-paths");
  const oldSparse=[...routes.Workflow.old.matchAll(/          sparse-checkout: \|\n((?:            \/.*\n)+)/g)].map(m=>m[1].trim().split("\n").map(x=>x.trim().slice(1)));
  need(oldSparse.length===2&&same(sparse[1],oldSparse[1])&&sparse[1].length===68
       &&new Set(sparse[1]).size===68&&same(sparse[1].slice().sort(),W.retained_files.map(p=>p.path).sort()),
       "all68-original-order-and-exact-retained-set");
  need(wf.split(D.new_cold.workflow_input.sha256).length-1===3
       &&wf.split(W.programs.syntax_preflight.sha256).length-1===1,"all-three-W-hashes-and-preflight-pin");
  need(wf.includes("  operator-inputs-union-cold:\n")&&wf.includes("    timeout-minutes: 165\n")
       &&wf.includes("        timeout-minutes: 150\n")
       &&wf.includes("            $"+"{{ env.CURRENT_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE }}\n")
       &&wf.includes('test ! -L "'+"$"+'{union_scope}-empty-page-source"')
       &&wf.includes("          compression-level: 0\n")
       &&wf.includes("          retention-days: 30\n"),"actual-job-layout-limits-and-full-sibling-retention");
  need(W.experimental_GC_candidate===true&&W.compatibility_qualification===false
       &&W.new_protocol_or_memory_tests_added===false&&J.new_protocol_or_memory_tests_added===false
       &&same(W.experimental_behavior_changes,PI.experimental_behavior_changes)
       &&same(J.experimental_behavior_changes,PI.experimental_behavior_changes)
       &&D.authority.actual_CPython===false&&D.authority.actual_HIA_compilation===false
       &&D.authority.actual_HIA_execution===false&&D.authority.native_numeric_qualification===false,
       "explicit-experimental-scope-without-execution-or-compatibility-transfer");
  return {
    schema:"heptatorch.operator-inputs-empty-page-reclaim.complete-cold-caller-review.v1",
    status:"PASS_COMPLETE_HOSTED_ORDINARY_SOURCE_AND_COLD_CALLER_REPLAY_ONLY",
    check_count:checks.length,checks,whole_inputs:Object.values(seen).sort((a,b)=>a.path.localeCompare(b.path)),
    whole_input_count:Object.keys(seen).length,whole_input_bytes:Object.values(seen).reduce((n,p)=>n+p.bytes,0),
    program_routes:5,literal_groups:literalGroups,unchanged_complete_functions:unchangedFunctions,
    JSON_routes:2,JSON_operations:jsonOperations,
    runtime_files:351,runtime_Python:181,runtime_bytes:21710139,
    current_checkout:353,retained_checkout:68,console_roles:69,
    complete_new_production_source86_required:true,complete_original_source506_preserved:true,
    candidate_runtime:PI.after_runtime,source_counts:PI.after_counts,
    future_physical_relocation_count:22463,future_original_object_count:45,
    original14_limits_unchanged:true,source_and_compile_only:true,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,
    native_numeric_qualification:false,compatibility_qualification:false,
    new_protocol_or_memory_tests_added:false,experimental_behavior_changes:PI.experimental_behavior_changes
  };
}
