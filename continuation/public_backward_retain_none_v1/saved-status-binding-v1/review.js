"use strict";
async function runSavedStatusBindingReview(IO, H, D) {
  function canonical(x) { if (Array.isArray(x)) return x.map(canonical); if (x && typeof x === "object") { const y = {}; for (const k of Object.keys(x).sort()) y[k] = canonical(x[k]); return y; } return x; }
  const encode = x => JSON.stringify(canonical(x), null, 2) + "\n";
  const equal = (a,b) => encode(a) === encode(b);
  let checks = 0;
  function need(ok, message) { checks++; if (!ok) throw Error(message); }
  const bodies = new Map(), facts = new Map(), logical = [];
  function identity(raw, pin, label) { const got=H.identity(raw); for (const k of ["blob_sha","bytes","sha256"]) need(got[k]===pin[k], label+" complete "+k); return got; }
  async function read(pin) {
    need(pin && typeof pin.path==="string" && /^[0-9a-f]{40}$/.test(pin.blob_sha)
      && Number.isSafeInteger(pin.bytes) && pin.bytes>=0 && /^[0-9a-f]{64}$/.test(pin.sha256), "strict whole input descriptor");
    if (bodies.has(pin.path)) { need(equal(facts.get(pin.path),pin), "same path retains all four descriptor fields"); return bodies.get(pin.path); }
    const raw=await IO.read(pin); identity(raw,pin,pin.path); bodies.set(pin.path,raw); facts.set(pin.path,pin); return raw;
  }
  function registerLogical(pin,raw,parts) {
    identity(raw,pin,"complete reassembled logical file");
    need(!bodies.has(pin.path),"unique logical registration");
    bodies.set(pin.path,raw); facts.set(pin.path,pin);
    logical.push({pin,physical_parts:parts,complete_original_bytes:true});
  }
  function applyLedger(value, ops, reverse) {
    const result=JSON.parse(JSON.stringify(value));
    for (const op of reverse ? ops.slice().reverse() : ops) {
      const keys=op.path, parent=keys.slice(0,-1).reduce((v,k)=>v[k],result), key=keys[keys.length-1];
      need(keys.length>0,"nonempty JSON ledger path");
      if(op.op==="insert_sorted_files") {
        if(reverse) {
          for(const pin of op.added) {
            const ix=parent[key].findIndex(x=>x.path===pin.path);
            need(ix>=0 && equal(parent[key][ix],pin),"inverse exact added descriptor");
            parent[key].splice(ix,1);
          }
          need(parent[key].length===op.before_count,"inverse original file population");
        } else {
          for(const pin of op.added) need(!parent[key].some(x=>x.path===pin.path),"new runtime path absent from old roster");
          parent[key]=[...parent[key],...op.added].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
          need(parent[key].length===op.after_count,"forward complete file population");
        }
        continue;
      }
      need(["add","remove","replace"].includes(op.op),"explicit JSON ledger operation");
      const from=reverse?op.after:op.before, to=reverse?op.before:op.after;
      const add=(op.op==="add"&&!reverse)||(op.op==="remove"&&reverse);
      const remove=(op.op==="remove"&&!reverse)||(op.op==="add"&&reverse);
      if(add) { need(!(key in parent),"JSON added field absent"); parent[key]=to; }
      else { need(key in parent && equal(parent[key],from),"JSON exact field preimage"); if(remove) delete parent[key]; else parent[key]=to; }
    }
    return result;
  }
  function targetOrder(value, template) {
    if(Array.isArray(template)) { need(Array.isArray(value)&&value.length===template.length,"original JSON array order"); return value.map((x,i)=>targetOrder(x,template[i])); }
    if(template&&typeof template==="object") {
      need(value && equal(Object.keys(value).sort(),Object.keys(template).sort()),"original JSON object field set");
      const result={}; for(const k of Object.keys(template)) result[k]=targetOrder(value[k],template[k]); return result;
    }
    return value;
  }
  function extractMethod(raw,name) {
    const start=raw.indexOf("    def "+name+"("); need(start>=0,"complete named method");
    const re=/^    def [A-Za-z_]\w*\(/gm; re.lastIndex=start+1;
    const next=re.exec(raw); return raw.slice(start,next?next.index:raw.length);
  }
  function literalTuple(raw,name) {
    const match=new RegExp("^"+name+" = ","m").exec(raw); need(!!match,"fixed tuple assignment "+name);
    let pos=match.index+match[0].length;
    function ws(){while(/\s/.test(raw[pos]||"") && pos<raw.length)pos++;}
    function value(){ws();const c=raw[pos];
      if(c==="("){pos++;const rows=[];ws();while(raw[pos]!==")"){rows.push(value());ws();if(raw[pos]===","){pos++;ws();}else need(raw[pos]===")","literal tuple separator");}pos++;return rows;}
      if(c==='"'){const m=/^"(?:\\.|[^"\\])*"/.exec(raw.slice(pos));need(!!m,"literal tuple string");pos+=m[0].length;return JSON.parse(m[0]);}
      const m=/^-?\d+/.exec(raw.slice(pos));need(!!m,"only strings, integers and tuples in fixed plan");pos+=m[0].length;return Number(m[0]);
    }
    const rows=value();need(Array.isArray(rows),"tuple assignment remains tuple");return rows;
  }
  need(D.schema==="heptatorch.backward-saved-status.complete-derivation.v1","fixed derivation schema");
  need(D.text_routes.length===5 && D.text_routes.reduce((n,r)=>n+r.edits.length,0)===12,"five complete text routes and twelve literal groups");
  const textResults=[];
  for(const route of D.text_routes) {
    const before=await read(route.before),after=await read(route.after);let forward=before;
    for(const e of route.edits) {need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.before!==e.after,"nonempty distinct complete literal");need(Number.isSafeInteger(e.count)&&e.count>0,"positive exact literal multiplicity");need(forward.split(e.before).length-1===e.count,"forward full literal count");forward=forward.split(e.before).join(e.after);}
    need(forward===after,"whole text forward "+route.label);
    let reverse=after;for(const e of route.edits.slice().reverse()){need(reverse.split(e.after).length-1===e.count,"inverse full literal count");reverse=reverse.split(e.after).join(e.before);}
    need(reverse===before,"whole text inverse "+route.label);
    textResults.push({label:route.label,before:route.before,after:route.after,literal_groups:route.edits.length,whole_forward_inverse:true});
  }
  need(D.json_routes.length===2,"two complete JSON routes");
  const jsonResults=[];
  for(const route of D.json_routes) {
    const beforeRaw=await read(route.before),afterRaw=await read(route.after),before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw);
    const forward=applyLedger(before,route.operations,false),reverse=applyLedger(after,route.operations,true);
    need(equal(forward,after)&&equal(reverse,before),"complete JSON values forward and inverse");
    need(JSON.stringify(targetOrder(forward,after),null,2)+"\n"===afterRaw,"complete forward JSON bytes including target key order");
    need(JSON.stringify(targetOrder(reverse,before),null,2)+"\n"===beforeRaw,"complete inverse original JSON bytes including original key order");
    jsonResults.push({label:route.label,before:route.before,after:route.after,operations:route.operations.length,whole_forward_inverse:true});
  }
  const wr=D.json_routes.find(x=>x.label==="complete workflow input"),nr=D.json_routes.find(x=>x.label==="native input");
  const oldW=JSON.parse(await read(wr.before)),W=JSON.parse(await read(wr.after)),oldNI=JSON.parse(await read(nr.before)),NI=JSON.parse(await read(nr.after));
  need(equal(oldW.files,D.unchanged_runtime_inputs),"complete old195 fixed descriptors");
  need(oldW.files.length===195&&W.files.length===200&&W.file_count===200,"complete195 plus five runtime closure");
  const oldMap=new Map(oldW.files.map(x=>[x.path,x]));
  need(new Set(W.files.map(x=>x.path)).size===200,"unique current runtime paths");
  need(equal(W.files.filter(x=>oldMap.has(x.path)),oldW.files),"all195 old descriptors and relative order preserved");
  need(equal(W.files.filter(x=>!oldMap.has(x.path)),D.runtime.added_files),"exact five added runtime descriptors");
  const wi=JSON.parse(await read(D.wheel_reassembly.index));need(equal(wi.parts,D.wheel_reassembly.parts),"unchanged physical wheel anchor parts");
  let wheelRaw="",wheelOffset=0;
  for(const part of wi.parts){need(part.byte_offset===wheelOffset,"wheel contiguous complete parts");const raw=await read(part.pin);wheelRaw+=raw;wheelOffset+=part.pin.bytes;}
  registerLogical(D.wheel_reassembly.logical,wheelRaw,wi.parts.map(x=>x.pin));
  for(const pin of W.files) await read(pin);
  need(W.python_count===117 && W.files.filter(x=>x.path.endsWith(".py")).length===117,"117 complete Python files");
  need(W.full_file_bytes===10945499 && W.files.reduce((n,x)=>n+x.bytes,0)===10945499,"complete runtime byte census");
  need(equal(W.native_program,NI.programs.native)&&equal(W.native_input,nr.after),"exact fixed worker and native input");
  need(equal(W.reference_program,oldW.reference_program)&&equal(W.reference_input,oldW.reference_input)&&equal(NI.cases,oldNI.cases),"same whole reference and all original cases");
  for(const key of ["console","budgets","deadlines_seconds","phase_deadlines_seconds","retained_files","retained_commit","retained_tree","production_program","production_input","cold_input","core_program","core_input","client_program","client_input","public_context_fields"])need(equal(W[key],oldW[key]),"unchanged runtime contract "+key);
  need(W.console.roles.length===187 && W.console.one_shared_budget_bytes===2097152,"original187 roles and one2MiB console");
  need(W.preflight.complete_input_files===200&&W.preflight.compiled_Python_files===117,"actual preflight dynamic census");
  const roster=new Map(W.files.map(p=>[p.path,p]));
  let descriptorCount=0;
  function descriptors(v,key){if(!v||typeof v!=="object")return;if(!Array.isArray(v)&&typeof v.path==="string"&&typeof v.blob_sha==="string"&&Number.isSafeInteger(v.bytes)&&typeof v.sha256==="string"){descriptorCount++;need(equal(roster.get(v.path),v),"whole workflow descriptor in fixed runtime "+key);return;}if(Array.isArray(v)){v.forEach((x,i)=>descriptors(x,key+"/"+i));return;}for(const[k,x]of Object.entries(v)){if(key===""&&["files","retained_files","scope"].includes(k))continue;descriptors(x,key+"/"+k);}}
  descriptors(W,"");
  const nativeRoute=D.text_routes.find(x=>x.label==="Native"),oldNative=await read(nativeRoute.before),native=await read(nativeRoute.after);
  need(nativeRoute.edits.length===2 && nativeRoute.edits[0].before.startsWith("PREFIX = "),"only worker prefix and complete validator");
  need(nativeRoute.edits[1].before===extractMethod(oldNative,"validate_expected_error")&&nativeRoute.edits[1].after===extractMethod(native,"validate_expected_error"),"one complete validation method changed");
  need((oldNative.match(/^\s*def /gm)||[]).length===49&&(native.match(/^\s*def /gm)||[]).length===49,"all49 original def declarations retained");
  for(const name of ["Runner","Preflight","Emitter"]){const r=D.text_routes.find(x=>x.label===name);need(r.edits.length===1&&r.edits[0].before.startsWith("PREFIX = ")&&r.edits[0].after.startsWith("PREFIX = "),"all "+name+" functions byte-identical");}
  const C=JSON.parse(await read(D.parents.source_binding));
  need(C.complete_function_count===24 && C.complete_functions.length===24,"24 complete source functions");
  const parts=JSON.parse(await read(C.original_source_parts));let runtime="",offset=0;
  for(const part of parts.parts){need(part.byte_offset===offset,"runtime contiguous complete parts");runtime+=await read(part.pin);offset+=part.pin.bytes;}
  registerLogical(C.original_source,runtime,parts.parts.map(x=>x.pin));
  const PI=JSON.parse(await read(C.experimental_production_input)),beforeEntry=await read(PI.fixed.before_function),afterEntry=await read(PI.fixed.after_function);
  need(runtime.split(beforeEntry).length-1===1,"one complete original entry");
  const experimental=runtime.replace(beforeEntry,afterEntry);
  identity(experimental,C.experimental_source,"complete actual experimental aggregate");
  need(experimental.split(afterEntry).length-1===1 && experimental.replace(afterEntry,beforeEntry)===runtime,"whole aggregate inverse to original6fa");
  need((runtime.match(/^fn /gm)||[]).length===4211&&(experimental.match(/^fn /gm)||[]).length===4211,"same complete4211 function declarations");
  const sourceProof=JSON.parse(await read(C.original_source_proof)),functions={};
  for(const row of C.complete_functions){const body=row.complete_body;identity(body,row.identity,row.name);need(runtime.slice(row.original_offset,row.original_offset+row.identity.bytes)===body,"complete source offset projection");need(runtime.split(body).length-1===1&&experimental.split(body).length-1===1&&experimental.indexOf(body)===row.actual_source_offset,"complete unchanged experimental function");need(sourceProof.ownership[row.name]===row.owner,"original exact function ownership");need(equal([...body.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]),row.direct_calls),"all direct source callees retained");functions[row.name]=row;}
  need(C.complete_functions.reduce((n,x)=>n+x.identity.bytes,0)===111285,"complete24 body byte census");
  const edges=[["backward_command","scanad3845_previous_backward_command"],["scanad3845_previous_backward_command","ranknf64suffix_previous_backward_command"],["ranknf64suffix_previous_backward_command","ranknmmad3128_previous_backward_command"],["ranknmmad3128_previous_backward_command","view_previous_backward_command"],["view_previous_backward_command","backward_execute"],["backward_execute","halfmmad2962_previous_backward_execute"],["halfmmad2962_previous_backward_execute","unifiedhalf2876_previous_backward_execute"],["unifiedhalf2876_previous_backward_execute","f64ad_previous_backward_execute"],["f64ad_previous_backward_execute","dtype_original_backward_execute"],["dtype_original_backward_execute","mark_graph"],["mark_graph","history_preflight_saved"],["history_preflight_saved","history_original_partial_check_node"],["history_original_partial_check_node","graph_saved_check"],["graph_saved_check","so_saved_check"],["partial_command","f64partial_dag_command_r46_v1"],["f64partial_dag_command_r46_v1","f64partial_dag_command_execute_r46_v1"],["f64partial_dag_command_execute_r46_v1","f64partial_dag_backward_r46_v1"],["f64partial_dag_backward_r46_v1","f64partial_dag_execute_r46_v1"],["f64partial_dag_execute_r46_v1","f64partial_dag_step_r46_v1"],["f64partial_dag_step_r46_v1","f64dag_local_saved_check_v1"]];
  for(const [from,to]of edges)need(functions[from].direct_calls.includes(to),"complete source edge "+from+" -> "+to);
  need(functions.history_original_partial_check_node.complete_body.includes('v26:u64 = const() {"value":10}\n  v27:u64 = call(v20,v26) {"function":"terror"}'),"fixed ordinary freed-Saved10 source");
  need(functions.graph_saved_check.complete_body.includes('v10:u64 = const() {"value":5}')&&functions.graph_saved_check.complete_body.includes('v18:u64 = const() {"value":6}'),"internal version5 maps to public6");
  need(functions.f64dag_local_saved_check_v1.complete_body.includes('block freed(sel_freed_freed_s:mutbuf)\n  sel_freed_v29:u64 = const() {"value":5}'),"fixed F64 partial freed5 source");
  const cases=await read(C.fixed_python_sources.case_file),tensor=await read(C.fixed_python_sources.tensor_client),codec=await read(C.fixed_python_sources.native_codec);
  need(codec.includes('5: "gradient or optimizer-state mismatch"')&&codec.includes('10: "Saved data for this backward graph has already been released"')&&codec.includes("raise NativeError(status)"),"unchanged exact NativeError mapping");
  need(tensor.includes("self.dtype is float64 and self.ndim <= 4")&&tensor.includes("row = self._session.native.command(58 if partial else 57, handle, seed, retain)"),"unchanged concrete F64 partial client selection");
  need(oldNative.includes("with self.package.no_grad():\n                return value.fill_(scalar)")&&tensor.includes("grad_fill = dtype is float32 and not no_grad and self.requires_grad"),"original no-grad mutation keeps F32 ordinary path");
  const dtypes=literalTuple(cases,"DTYPES"),specs=literalTuple(cases,"SPECS"),bindings=[];
  need(equal(dtypes,[["float32",0,4,"f"],["float64",4,8,"d"]])&&specs.length===14,"all fixed two dtypes and14 specs");
  let attempts=0,success=0,released=0,version=0,none=0;
  for(const [dtype,code,width]of dtypes)for(const [label,graph,steps]of specs)for(let step=0;step<steps.length;step++){
    const[kind,argument,expected]=steps[step];if(kind!=="backward")continue;attempts++;if(argument==="None")none++;
    if(expected==="success"){success++;continue;}need(graph==="scalar-square"&&["released-graph-error","saved-version-error"].includes(expected),"only original scalar-square errors");
    if(expected==="released-graph-error")released++;else version++;
    bindings.push({case:dtype+"/"+label,step,argument,kind:expected,dtype_code:code,width,opcode:code===0?57:58,response_channel:code===0?"atomic-error-status":"complete32-byte-partial-payload",semantic_value:expected==="saved-version-error"?6:code===0?10:5});
  }
  const population={cases:dtypes.length*specs.length,backward_attempts:attempts,success,released_errors:released,version_errors:version,None_attempts:none,original_before_refusals_per_image:NI.before_None_refusals,images:W.native_images};
  need(equal(population,D.expected_population)&&bindings.length===12,"entire original28/46/34/8/4/22 and12 error bindings");
  const validator=extractMethod(native,"validate_expected_error");
  for(const fragment of ['dtype in (0, 4)','self.case["graph"] == "scalar-square"','expected_opcode = 57 if dtype == 0 else 58','expected = (10 if dtype == 0 else 5) if kind == "released-graph-error" else 6','row["status"] != 0 and row["rows"] == []','row["status"] == 0 and len(row["rows"]) == 1','len(raw) == 32 and struct.unpack("<4Q", raw)[0] == response["value"]','type(actual) is int and actual == expected'])need(validator.includes(fragment),"exact bounded validator binding "+fragment);
  const failure=JSON.parse(await read(D.parents.original_actual_failure));
  need(equal(failure,C.original_actual_failure.value)&&failure.traceback.includes("NativeError: HIA request rejected with status 10")&&failure.message.includes("freed-Saved5"),"whole original actual exception retained");
  need(C.unavailable_actual_bodies.after_complete_report.whole_read===false&&C.unavailable_actual_bodies.after_frames.reconstructed===false,"missing actual bodies remain unavailable");
  const wf=await read(D.workflow.after),oldWF=await read(D.workflow.before);
  const checkouts=[...wf.matchAll(/          sparse-checkout: \|\n((?: {12}[^\n]*\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(12)));
  need(checkouts.length===2,"two exact checkout blocks");
  need(equal(checkouts[0],[...W.files.map(x=>x.path),wr.after.path,D.workflow.after.path].sort()),"202 complete current checkout paths");
  need(equal(checkouts[1],oldWF.match(/          sparse-checkout: \|\n((?: {12}[^\n]*\n)+)/g)[1].replace(/^          sparse-checkout: \|\n/,"").trimEnd().split("\n").map(x=>x.slice(12))),"68 unchanged retained checkout paths");
  need(checkouts[0].length===202&&checkouts[1].length===68,"current and retained checkout census");
  const preflight=await read(W.programs.preflight),inline=preflight.trimEnd().split("\n").map(x=>"          "+x).join("\n")+"\n";
  need(wf.split(inline).length-1===1,"complete inline preflight byte-equal to fixed program");
  need(wf.split(wr.after.sha256).length-1===3,"three exact final workflow input identities");
  for(const fragment of ["  empty-page-backward:","path: .empty-page-backward-current","path: .empty-page-backward-retained","timeout-minutes: 360","timeout-minutes: 350","timeout-minutes: 2","timeout-minutes: 5","compression-level: 0","retention-days: 30"])need(wf.includes(fragment),"preserved workflow contract "+fragment);
  return {
    schema:"heptatorch.backward-saved-status.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_BINDING_AND_CALLER_DERIVATION_ONLY",
    checks,whole_input_count:facts.size,whole_input_bytes:[...facts.values()].reduce((n,x)=>n+x.bytes,0),
    complete_inputs:[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),logical_complete_reassemblies:logical,
    text_routes:textResults,json_routes:jsonResults,runtime:{files:200,python:117,bytes:10945499,old195_preserved:true,non_roster_descriptors_checked:descriptorCount},
    original_population:population,all_original_error_bindings:bindings,original_actual_failure:D.parents.original_actual_failure,
    complete_HIA_source_evidence:{source:C.original_source,experimental_source:C.experimental_source,complete_functions:24,body_bytes:111285,unchanged_other_functions:4210,source_call_edges:edges},
    original187_roles_retained:true,console_bytes:2097152,checkout:{current:202,retained:68},
    fixed_timing_contract:{job_minutes:360,execution_step_minutes:350,preflight_minutes:2,emitter_minutes:5,deadlines_seconds:W.deadlines_seconds,phase_deadlines_seconds:W.phase_deadlines_seconds},
    authority:{actual_CPython:false,actual_HIA:false,actual_Torch:false,new_native_qualification:false,exact_error_text_qualified:false,protocol_or_memory_tests_added:false,Actions_logs_or_artifacts_read:false,Git_refs_written:false}
  };
}
