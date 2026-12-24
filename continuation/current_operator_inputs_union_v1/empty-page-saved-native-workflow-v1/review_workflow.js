(async function reviewGcSavedOuter(readWholePinnedBlob, identityUTF8) {
  const DPin={path:"continuation/current_operator_inputs_union_v1/empty-page-saved-native-workflow-v1/complete-derivation.json",blob_sha:"2e9e37d5b10c1c20327fc51232a99eee0cbfb57a",bytes:308797,sha256:"e637e64b77d80665725c59299435fc3c9da089dfb0b6873f7a7893331f989822"};
  const wheelPin={path:"continuation/private_reference_cache_v1/original-wheel-members/parts.json",blob_sha:"b91f631c8f9736609e0eeb5d8f32e2f5988c05be",bytes:1561,sha256:"1730bd205a26b51a61cbcf75af2c5590cdc93b06f95c4500dc4dcb9b2f46ad41"};
  const checks=[],facts=[],bodyCache=new Map(),factKeys=new Set();
  const copy=x=>JSON.parse(JSON.stringify(x));
  function same(a,b){if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return Object.is(a,b);if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));const ka=Object.keys(a);return ka.length===Object.keys(b).length&&ka.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));}
  function need(value,message){if(!value)throw Error(message);checks.push(message);}
  function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  function record(pin,raw){
    const key=pin.path+"\0"+pin.blob_sha;
    need(typeof raw==="string"&&same(identityUTF8(raw),id(pin)),"whole three identities "+pin.path+" @"+pin.blob_sha);
    if(!factKeys.has(key)){facts.push({...pin});factKeys.add(key);}
    bodyCache.set(pin.blob_sha,raw);return raw;
  }
  async function many(pins){
    const results=await Promise.allSettled(pins.map(pin=>bodyCache.has(pin.blob_sha)?Promise.resolve(bodyCache.get(pin.blob_sha)):readWholePinnedBlob(pin)));
    return results.map((result,i)=>{if(result.status!=="fulfilled")throw Error("whole input failed "+pins[i].path+": "+String(result.reason));return record(pins[i],result.value);});
  }
  async function read(pin){return (await many([pin]))[0];}
  function funcs(raw){const all=[...raw.matchAll(/^(?:(def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]|if __name__|[A-Z][A-Z0-9_]* = )/gm)],out={};for(let i=0;i<all.length;i++){const m=all[i];if(m[1])out[m[2]]=raw.slice(m.index,i+1<all.length?all[i+1].index:raw.length);}return out;}
  function span(raw,start,end){const i=raw.indexOf(start);need(i>=0&&raw.indexOf(start,i+1)<0,"unique protected region start "+start.slice(0,55));const j=raw.indexOf(end,i+start.length);need(j>i,"protected region end "+end.slice(0,55));return raw.slice(i,j);}
  function literals(before,after,edits,role){
    let raw=before;
    for(let i=0;i<edits.length;i++){const e=edits[i];need(typeof e.old==="string"&&typeof e.new==="string"&&e.old&&e.new&&e.old!==e.new&&Number.isSafeInteger(e.count)&&e.count>0,"typed literal "+role+" "+i);need(raw.split(e.old).length-1===e.count,"forward count "+role+" "+i);raw=raw.split(e.old).join(e.new);}
    need(raw===after,"complete forward bytes "+role);
    for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(raw.split(e.new).length-1===e.count,"inverse count "+role+" "+i);raw=raw.split(e.new).join(e.old);}
    need(raw===before,"complete inverse bytes "+role);
  }
  function jsonReplay(before,after,operations){
    let work=copy(before);
    function locate(path,parent){let v=work;for(const key of path.slice(0,parent?-1:undefined)){need(v!==null&&typeof v==="object"&&Object.hasOwn(v,key),"JSON path "+path.join("."));v=v[key];}return v;}
    for(const e of operations){
      const path=e.path,head=locate(path,true),key=path[path.length-1],value=head[key];
      if(e.op==="add"){need(!Object.hasOwn(head,key),"JSON absent add "+path.join("."));head[key]=copy(e.after);}
      else if(e.op==="remove"){need(same(value,e.before),"JSON exact remove "+path.join("."));delete head[key];}
      else if(e.op==="replace"){need(same(value,e.before),"JSON exact before "+path.join("."));head[key]=copy(e.after);}
      else if(e.op==="insert"){need(Array.isArray(value)&&value.length===e.expected_length&&Number.isSafeInteger(e.index)&&e.index>=0&&e.index<=value.length,"JSON typed insertion "+path.join(".")+" "+e.index);value.splice(e.index,0,copy(e.value));}
      else if(e.op==="append"){need(Array.isArray(value)&&value.length===e.before_length,"JSON exact ordered append "+path.join("."));value.push(...copy(e.values));}
      else throw Error("unknown JSON operation");
    }
    need(same(work,after),"whole input complete forward JSON value");
    for(const e of operations.slice().reverse()){
      const head=locate(e.path,true),key=e.path[e.path.length-1],value=head[key];
      if(e.op==="add"){need(same(value,e.after),"JSON inverse added value "+e.path.join("."));delete head[key];}
      else if(e.op==="remove"){need(!Object.hasOwn(head,key),"JSON inverse absent value "+e.path.join("."));head[key]=copy(e.before);}
      else if(e.op==="replace"){need(same(value,e.after),"JSON inverse exact after "+e.path.join("."));head[key]=copy(e.before);}
      else if(e.op==="insert"){need(value.length===e.expected_length+1&&same(value[e.index],e.value),"JSON inverse insertion "+e.index);value.splice(e.index,1);}
      else if(e.op==="append"){need(value.length===e.before_length+e.values.length&&same(value.slice(e.before_length),e.values),"JSON inverse append");value.splice(e.before_length);}
    }
    need(same(work,before),"whole input complete inverse JSON value");
  }
  function pinFields(raw){
 const wrapped=/^FIXED = json\.loads\(r'''([\s\S]*?)'''\)/m.exec(raw);
 if(wrapped){need(true,"complete literal FIXED JSON object");return JSON.parse(wrapped[1]);}
 const start=/^FIXED = \{/m.exec(raw);need(!!start,"complete fixed mapping assignment");
 const a=start.index+start[0].length-1;let depth=0,quote=false,escape=false,end=-1;
 for(let i=a;i<raw.length;i++){const c=raw[i];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;}else if(c==='"')quote=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0){end=i+1;break;}}
 need(end>a&&!quote&&depth===0,"whole balanced fixed mapping literal");
 return JSON.parse(raw.slice(a,end));
}
  function steps(raw){const starts=[...raw.matchAll(/^      - name: (.+)$/gm)];return starts.map((m,i)=>({name:m[1],body:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)}));}
  const D=JSON.parse(await read(DPin)),original={},current={};
  for(const role of ["runner","input","syntax","emitter","workflow"]){original[role]=await read(D.before[role]);current[role]=await read(D.after[role]);}
  for(const route of D.program_routes){need(same(route.before,D.before[route.role])&&same(route.after,D.after[route.role]),"program role identity "+route.role);literals(original[route.role],current[route.role],route.edits,route.role);}
  literals(original.workflow,current.workflow,D.workflow_route.edits,"workflow");
  const oldW=JSON.parse(original.input),W=JSON.parse(current.input);
  jsonReplay(oldW,W,D.input_route.operations);
  const of=funcs(original.runner),nf=funcs(current.runner);
  need(same(Object.keys(of),Object.keys(nf)),"all27 complete original parent functions retained");
  need(D.protected_functions.length===23,"exact23 unchanged complete parent functions");
  for(const row of D.protected_functions){need(of[row.name]===nf[row.name]&&same(identityUTF8(of[row.name]),row.before)&&same(row.before,row.after),"entire unchanged parent function "+row.name);}
  need(D.protected_regions.length===6,"six complete original lifecycle regions");
  for(const row of D.protected_regions){const a=span(original.runner,row.start,row.end),b=span(current.runner,row.start,row.end);need(a===b&&same(identityUTF8(a),row.identity),"entire unchanged lifecycle region "+row.name);}
  const CW=JSON.parse(await read(D.experimental_source_cold.workflow_input));
  const J=JSON.parse(await read(D.experimental_source_cold.cold_input));
  const PI=JSON.parse(await read(D.experimental_source_cold.source_input));
  const gcWf=await read(D.experimental_source_cold.workflow);
  const closure=JSON.parse(await read(D.shared_minimum.closure));
  const ready=JSON.parse(await read(D.shared_minimum.ready));
  await read(D.shared_minimum.derivation);
  const MI=JSON.parse(await read(D.shared_minimum.input));
  const Mraw=await read(D.shared_minimum.admission),MF=pinFields(Mraw);
  const NI=JSON.parse(await read(D.shared_minimum.inputs_input));
  const DI=JSON.parse(await read(D.shared_minimum.dtype_input));
  const Nraw=await read(D.shared_minimum.inputs_worker),NFixed=pinFields(Nraw);
  const Traw=await read(D.shared_minimum.dtype_worker),TFixed=pinFields(Traw);
  const fixed=pinFields(current.runner);
  need(same(fixed,W.fixed),"complete new parent FIXED and entire W fixed object");
  need(same(MI.dependencies,MF)&&same(NI.dependencies,NFixed)&&same(DI.fixed,TFixed),"all three minimum execution dependency objects exact");
  need(same(MI.programs.admission,D.shared_minimum.admission)&&same(NI.programs.native,D.shared_minimum.inputs_worker)&&same(DI.programs.worker,D.shared_minimum.dtype_worker),"minimum actual program self-pins");
  need(same(fixed.admission,D.shared_minimum.admission)&&same(fixed.admission_input,D.shared_minimum.input),"parent exact new dual-domain admission");
  need(same(NFixed.shared_admission,fixed.admission)&&same(NFixed.shared_input,fixed.admission_input)&&same(TFixed.shared_admission,fixed.admission)&&same(TFixed.shared_input,fixed.admission_input),"both workers exact same current producer admission");
  need(same(fixed.inputs_worker,D.shared_minimum.inputs_worker)&&same(fixed.inputs_input,D.shared_minimum.inputs_input)&&same(fixed.dtype_worker,D.shared_minimum.dtype_worker)&&same(fixed.dtype_input,D.shared_minimum.dtype_input),"both complete worker and input pair bindings");
  need(same(NFixed.original_worker,D.saved_status_binding.program)&&same(NFixed.none_native_input,D.saved_status_binding.input)&&same(W.saved_status_binding,D.saved_status_binding),"only exact new ordinary None Saved provider and input");
  const savedInput=JSON.parse(await read(D.saved_status_binding.input));
  const savedRaw=await read(D.saved_status_binding.program);
  need(same(savedInput.programs.native,D.saved_status_binding.program),"Saved provider whole input self binding");
  need(savedRaw.includes("def validate_expected_error")&&Nraw.includes("producer_context=\"child\"")&&Traw.includes("producer_context=\"child\""),"fixed validator and explicit stopped-reader context APIs retained");
  for(const name of ["current_native","current_failed_native","read_public_worker"])need(nf[name].includes('producer_context="parent"'),"explicit real parent consumption "+name);
  need(nf.main.includes('M.run_admission(')&&nf.main.includes('M.read_admission(')&&nf.main.includes('threading.get_ident() == main_thread'),"whole same-job parent admission main-thread run/read");
  const registry=new Map(W.files.map(pin=>[pin.path,pin]));
  need(registry.size===W.files.length&&W.file_count===563&&W.python_count===284&&W.full_file_bytes===47663999,"exact563/284/47663999 runtime population");
  const expected=new Map();
  function add(pin){const old=expected.get(pin.path);need(!old||same(old,pin),"exact shared runtime identity "+pin.path);expected.set(pin.path,pin);}
  closure.files.forEach(add);oldW.files.forEach(add);
  [D.shared_minimum.closure,D.before.input,D.after.runner,D.after.syntax,D.after.emitter].forEach(add);
  need(same([...expected.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),W.files),"complete derived runtime union no omission or unlisted file");
  need(closure.file_count===554&&closure.python_count===278&&closure.bytes===46570364&&oldW.file_count===533,"complete both frozen source populations");
  for(const pin of oldW.files)need(same(registry.get(pin.path),pin),"all original533 runtime files retained "+pin.path);
  need(W.files.filter(p=>p.path.endsWith(".py")).length===284&&W.files.reduce((n,p)=>n+p.bytes,0)===47663999,"whole current file/Python/byte sums");
  const wheel=JSON.parse(await read(wheelPin));
  const parts=await many(wheel.parts),whole=parts.join("");
  need(wheel.parts.length===4&&same(identityUTF8(whole),id(wheel.logical_original))&&wheel.logical_original.bytes===2227036,"complete original wheel manifest from all four exact UTF8 parts");
  record(wheel.logical_original,whole);
  for(let i=0;i<W.files.length;i+=4)await many(W.files.slice(i,i+4));
  const IP0=JSON.parse(await read(fixed.inputs_workflow_input));
  const DP0=JSON.parse(await read(fixed.dtype_workflow_input));
  const IP={...IP0,files:W.files,file_count:W.file_count,python_count:W.python_count,full_file_bytes:W.full_file_bytes,native_program:fixed.inputs_worker,native_input:fixed.inputs_input};
  const DP={...DP0,files:W.files,file_count:W.file_count,python_count:W.python_count,full_file_bytes:W.full_file_bytes,public:{...DP0.public,native:{...DP0.public.native,program:fixed.dtype_worker,input:fixed.dtype_input}}};
  need(same(W.population.inputs,IP0.numeric_population)&&same(W.population.dtype,DP0.public.counts_per_image)&&same(W.population.dtype,DI.counts),"all original public workload counts exact");
  need(same(W.population.inputs,{inputs_attempts_each:48,inputs_cases_each:35,inputs_steps_each:57,original_None_attempts_each:46,original_None_cases_each:28,original_None_refusals_each:2}),"whole35/57/48 and None28/46 plus before2 unchanged");
  need(same(DI.counts,{cases:168,identity_calls:42,cross_dtype_calls:126,portable_numeric_domain_calls:166,unqualified_float_to_i64_calls:2,declared_calls:925,actual_frames:926,owner_observations:1851}),"dtype168/42/126/166/2/925/926/1851 exact existing input");
  need(same(W.reference_families,IP0.reference_families)&&same(W.dtype_reference,DP0.reference)&&same(W.private_cache,DP0.private_cache)&&same(W.reference_dependency_contract,DP0.base_workflow),"all three original fixed references/private-cache/preparation declarations");
  for(const [family,prefix,count,attempts] of [["none","none_",28,46],["inputs","",35,48]]){
    const item=W.reference_families[family],RI=JSON.parse(await read(item.input));
    need(same(item.program,NFixed[prefix+"reference"])&&same(item.input,NFixed[prefix+"reference_input"])&&same(item.cases,NFixed[prefix+"cases"]),"exact "+family+" reference triple");
    need(same(RI.programs.reference,item.program)&&RI.case_count===count&&RI.backward_attempts===attempts&&RI.reference_children===1&&RI.child_deadline_seconds===600,"complete original "+family+" reference private child limits/population");
  }
  const dtypeRI=JSON.parse(await read(W.dtype_reference.input));
  need(same(dtypeRI.programs.reference,W.dtype_reference.program)&&same(W.dtype_reference.input,TFixed.dtype_reference_input)&&same(W.dtype_reference.program,TFixed.dtype_reference),"entire actual dtype reference program and input");
  function nestedPins(value,rows=[]){if(Array.isArray(value)){for(const x of value)nestedPins(x,rows);}else if(value&&typeof value==="object"){if(same(Object.keys(value).sort(),["blob_sha","bytes","path","sha256"]))rows.push(value);else for(const x of Object.values(value))nestedPins(x,rows);}return rows;}
  for(const [label,value] of [["inputs",NI],["dtype",DI],["minimum",MI]])for(const p of nestedPins(value))need(same(registry.get(p.path),p),"complete explicit "+label+" input pin "+p.path);
  const fieldRows=[];
  const contexts={run_phase:"current",bind_numeric:"inputs",read_reference_source:"inputs",current_reference:"inputs",read_python:"current",current_native:"inputs",current_failed_native:"inputs",public_worker_module:"dtype",compare_public_candidates:"dtype",private_cache_modules:"dtype",read_private_cache_source:"dtype",read_public_worker:"dtype",read_dtype_reference:"dtype",native_protocols:"current",bootstrap:"current",read_dtype_reference_source:"dtype",read_reference_dependencies:"current",main:"current"};
  function fieldPaths(raw,variable,value,program,fn,context){
    const re=new RegExp("\\b"+variable+"((?:\\[(?:\"[^\"]*\"|'[^']*')\\])+)","g");
    for(const m of raw.matchAll(re)){
      const keys=[...m[1].matchAll(/\[(?:"([^"]*)"|'([^']*)')\]/g)].map(x=>x[1]===undefined?x[2]:x[1]);
      let selected=value;
      for(const key of keys){need(selected!==null&&typeof selected==="object"&&Object.hasOwn(selected,key),"literal input field "+program+"/"+fn+" "+m[0]);selected=selected[key];}
      fieldRows.push({program,function:fn,context,expression:m[0],keys});
    }
  }
  for(const [name,body] of Object.entries(nf)){
    const has=/\bW\[(?:"|')/.test(body);
    need(!has||Object.hasOwn(contexts,name),"every parent W literal consumer has an explicit exact argument domain "+name);
    if(has){const context=contexts[name];fieldPaths(body,"W",{current:W,inputs:IP,dtype:DP}[context],"runner",name,context);}
  }
  fieldPaths(current.emitter,"W",W,"emitter","main","current");
  const sf=funcs(current.syntax);
  for(const name of ["contract","observe_files","observe_retained","read_complete","main"])fieldPaths(sf[name],"value",W,"syntax",name,"current");
  need(!Object.hasOwn(oldW,"original_native_qualification_transferred")&&oldW.original_numeric_qualification_transferred===false,"whole original W missing native name and strict numeric=False evidence");
  need(nf.bootstrap.includes('W["original_numeric_qualification_transferred"] is False')&&!nf.bootstrap.includes('W["original_native_qualification_transferred"]')&&W.original_numeric_qualification_transferred===false,"new complete input and strictFalse consumer field match");
  need(of.bootstrap.includes('W["original_native_qualification_transferred"] is False'),"old complete inherited wrong field preserved as historical evidence");
  const draft=await read(D.inherited_field_mismatch.prior_draft_runner);
  need(draft.split('W["original_native_qualification_transferred"]').length===2&&draft.replace('W["original_native_qualification_transferred"]','W["original_numeric_qualification_transferred"]')===current.runner,"only one field-name correction from complete prior current draft");
  need(same(W.phase_limits,oldW.phase_limits)&&same(W.envelope,oldW.envelope)&&same(W.budgets,oldW.budgets)&&same(W.workflow_step_minutes,oldW.workflow_step_minutes),"all original phase deadlines workload envelopes builder limits and stream limits unchanged");
  need(same(W.original_cold_execution,CW.execution)&&same(W.original_cold_programs,CW.programs)&&same(W.original_cold_deadlines,CW.deadlines_seconds)&&same(W.original_cold_stage_deadlines,CW.stage_deadlines_seconds)&&same(W.original_cold_gate,CW.cold_gate),"entire new frozen cold producer contract");
  need(same(W.fixed.cold_input,CW.cold_input)&&same(W.fixed.cold_workflow_input,D.experimental_source_cold.workflow_input)&&same(W.fixed.cold_parent,D.experimental_source_cold.parent),"new complete cold parent/input/workflow roles");
  need(same(W.fixed_runtime,J.candidate_runtime)&&same(W.runtime_counts,J.runtime_counts)&&same(W.original_fixed_runtime,PI.before_runtime)&&same(W.original_runtime_counts,PI.before_counts),"exact separate original acb9 and current775 aggregate/counts");
  need(W.source_outputs===506&&W.experimental_source_outputs===86&&W.combined_source_outputs===592&&W.external_source_call_sites===22463&&J.unchanged_object_count===45&&J.units_each===53,"complete separate506/86 and53/45/22463");
  need(W.fixed_runtime.blob_sha==="775ed658a4e089c07c87319302018fee264f2f42"&&same(W.runtime_counts,{blocks:43453,functions:4230,instructions:199759}),"exact current candidate runtime identity/counts");
  need(J.production_run_seconds===600&&J.production_read_seconds===600&&J.builder_seconds===330&&J.cold_count===2&&J.tool_seconds===120&&J.maximum_nested_child_seconds===1860&&J.cold_outer_seconds===2040,"GC600+600+330+330 occurs inside unchanged2040; tools remain120");
  const e=W.experimental_cold_internal;
  need(e.production_run_seconds+e.production_read_seconds+e.builder_seconds*e.cold_count===e.maximum_nested_child_seconds&&e.maximum_nested_child_seconds<e.cold_outer_seconds&&e.counted_inside_original_cold_phase===true,"no repeated or omitted GC critical path");
  const budget=D.budget_accounting;
  need(4*2040===8160&&5*600+2040+2040+4*600===9480&&8160+9480===17640&&17640+840+1320+1800===360*60,"complete critical path294min plus14/22/30reserves equals360min");
  need(budget.experimental_nested_cold_remaining_io_seconds===2040-1860-4*31&&budget.cold_remaining_nonphase_after_explicit_cleanup_seconds===9000-8160-4*31&&budget.native_remaining_nonphase_after_explicit_cleanup_seconds===10800-9480-13*31&&budget.elapsed_IO_guaranteed===false,"separate nested and outer explicit cleanup reservations; no IO-time guarantee");
  need(W.console.one_shared_budget_bytes===2097152&&W.console.roles.length===920&&same(W.console.roles.slice(0,911),oldW.console.roles),"one unchanged2MiB budget and complete ordered911 original roles");
  const mapping=CW.console.roles.map(([role,path])=>({original_role:role,original_relative_path:path,role:"cold--"+role,path:"cold/"+path}));
  need(mapping.length===69&&same(W.console.experimental_cold_role_mapping.complete_role_mapping,mapping)&&same(W.console.roles.slice(911),mapping.slice(60).map(x=>[x.role,x.path])),"every69 GC cold role mapped; only9 appended");
  const byPath=new Map();for(const [role,path] of W.console.roles){if(!byPath.has(path))byPath.set(path,[]);byPath.get(path).push(role);}
  const aliases=[...byPath].filter(([,roles])=>roles.length>1).map(([path,roles])=>({path,roles}));
  need(new Set(W.console.roles.map(r=>r[0])).size===920&&same(aliases,W.console.explicit_shared_path_aliases)&&aliases.length===5,"all unique role names and five explicit original path aliases");
  for(const role of W.console.complete_payload_priority_roles)need(W.console.roles.some(row=>row[0]===role),"priority role exists "+role);
  need(same(JSON.parse(current.emitter.match(/PRIORITY = tuple\(json\.loads\(r'''([\s\S]*?)'''\)\)/)[1]),W.console.complete_payload_priority_roles),"whole emitter priority and W list exact");
  const emitterBefore=funcs(original.emitter),emitterAfter=funcs(current.emitter);
  need(emitterBefore.emit_priority===emitterAfter.emit_priority&&emitterBefore.priority_source_controls===emitterAfter.priority_source_controls,"whole original bounded emission function and six actual SOURCE controls unchanged");
  const oldSteps=steps(original.workflow),newSteps=steps(current.workflow),gcSteps=steps(gcWf);
  need(newSteps.length===8&&newSteps[1].body===oldSteps[1].body,"eight finite steps and complete old retained checkout unchanged");
  need(newSteps[4].body===gcSteps[4].body&&same(identityUTF8(newSteps[4].body),D.whole_inherited_gc_execution.identity),"entire existing experimental source/two-cold execution YAML step unchanged");
  const gcScript=gcSteps[3].body.slice(gcSteps[3].body.indexOf("        run: |\n")+16);
  need(newSteps[3].body.endsWith(D.whole_inherited_gc_preflight_script.body)&&same(identityUTF8(D.whole_inherited_gc_preflight_script.body),D.whole_inherited_gc_preflight_script.identity)&&gcSteps[3].body.endsWith(D.whole_inherited_gc_preflight_script.body),"entire original GC preflight script reused after complete new preflight");
  const currentPaths=[...newSteps[0].body.matchAll(/^            \/(.+)$/gm)].map(m=>m[1]),retainedPaths=[...newSteps[1].body.matchAll(/^            \/(.+)$/gm)].map(m=>m[1]);
  const expectedPaths=[...W.files.map(p=>p.path),D.after.input.path,D.after.workflow.path].sort();
  need(same(currentPaths,expectedPaths)&&same(currentPaths,D.complete_current_checkout)&&currentPaths.length===565,"complete current565 checkout path census");
  need(same(retainedPaths,W.retained_files.map(p=>p.path).sort())&&same(retainedPaths,D.complete_retained_checkout)&&retainedPaths.length===68,"all68 exact retained carrier checkout paths");
  need(same([...current.workflow.matchAll(/^\s*timeout-minutes: (\d+)$/gm)].map(m=>Number(m[1])),[360,5,5,1,5,150,180,5,9]),"complete finite job and individual step deadlines");
  need(newSteps[2].body.includes('test ! -e "${union_scope}-empty-page-source"')&&newSteps[2].body.includes('test ! -L "${union_scope}-empty-page-source"')&&newSteps[7].body.includes("${{ env.CURRENT_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE }}"),"fresh separate GC source root and entire original sibling artifact retained");
  need(current.workflow.includes("branches: [hia/continuation-20261215]")&&current.workflow.includes("operator-inputs-union-cold:")&&current.workflow.includes("runs-on: ubuntu-24.04")&&current.workflow.includes("contents: read"),"actual same job/root architecture and read-only workflow permission");
  need(current.workflow.split(D.after.input.sha256).length-1===3&&current.workflow.includes(D.after.syntax.sha256),"all three caller input hashes and original early syntax hash exact");
  need(current.workflow.includes(W.execution.native_scope_basename+"-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}")&&current.syntax.includes('"'+W.execution.native_scope_basename+'-"')&&current.emitter.includes('"'+W.execution.native_scope_basename+'-"')&&nf.bootstrap.includes('"'+W.execution.native_scope_basename+'-"'),"new evidence scope exact across workflow parent preflight and emitter");
  for(const key of ["actual_CPython_executed","actual_HIA_compilation","actual_HIA_execution","actual_Torch_execution","native_numeric_qualification","compatibility_qualification","full_PyTorch_qualification"])need(D[key]===false,"hosted review never transfers "+key);
  need(D.known_GC_release_blocker_pending===true&&W.known_GC_release_blocker_pending===true&&W.compatibility_qualification===false,"experimental GC and prior cleanup boundary retained");
  return {schema:"heptatorch.operator-inputs-empty-page-saved.complete-hosted-workflow-review.v1",status:"PASS_COMPLETE_STATIC_NATIVE_WORKFLOW_DERIVATION_ONLY",
    derivation:DPin,before:D.before,after:D.after,check_count:checks.length,complete_checks:checks,
    whole_file_count:facts.length,whole_file_bytes:facts.reduce((n,p)=>n+p.bytes,0),whole_files:facts,
    complete_literal_field_consumption:{rows:fieldRows,count:fieldRows.length,runner_domain_by_function:contexts,
      current_declared_top_level_keys:Object.keys(W).sort(),inputs_declared_top_level_keys:Object.keys(IP).sort(),dtype_declared_top_level_keys:Object.keys(DP).sort(),
      all_literal_paths_present:true,old_inherited_missing_field_kept_as_evidence:true,Python_execution_claimed:false},
    runtime_population:D.runtime_population,workloads:D.workloads,sources:D.sources,
    preserved_complete_parent_functions:D.protected_functions,preserved_complete_lifecycle_regions:D.protected_regions,
    envelope:D.envelope,budget_accounting:budget,console:D.console,
    actual_CPython_executed:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch_execution:false,
    native_numeric_qualification:false,experimental_GC_candidate:true,known_GC_release_blocker_pending:true,compatibility_qualification:false,full_PyTorch_qualification:false};
})
