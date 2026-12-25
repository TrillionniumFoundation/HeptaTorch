async function reviewMetadataPowerSuccessor(readWholePinnedBlob, identityUTF8) {
  const DERIVATION = {"path":"continuation/i64_tensor_power_v1/portable-metadata-workflow-v1/complete-derivation.json","blob_sha":"1c9cf8ceb089b18d8d14711c6e833159d1cca343","bytes":290213,"sha256":"703518ffc5063a0299d11790ed78f6dd9b31f4b7cd7667230e5ebb188b3314d3"};
  const WHEEL_PARTS = {"path":"continuation/private_reference_cache_v1/original-wheel-members/parts.json","blob_sha":"b91f631c8f9736609e0eeb5d8f32e2f5988c05be","bytes":1561,"sha256":"1730bd205a26b51a61cbcf75af2c5590cdc93b06f95c4500dc4dcb9b2f46ad41"};
  const checks=[], bodies=new Map(), facts=new Map();
  function need(ok,label) { if(ok!==true)throw new Error(label); checks.push(label); }
  function ordered(v) { if(Array.isArray(v))return v.map(ordered); if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])])); return v; }
  function same(a,b) { return JSON.stringify(ordered(a))===JSON.stringify(ordered(b)); }
  function pin3(p) { return Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]])); }
  function pin4(p) { return Object.fromEntries(["path","blob_sha","bytes","sha256"].map(k=>[k,p[k]])); }
  async function stage(pins,label) {
    const result=[];
    for(let start=0;start<pins.length;start+=6) {
      const chunk=pins.slice(start,start+6);
      const pending=await Promise.allSettled(chunk.map(p=>bodies.has(p.blob_sha)?Promise.resolve(bodies.get(p.blob_sha).raw):readWholePinnedBlob(p)));
      for(let i=0;i<chunk.length;i++) {
        const p=chunk[i],name=label+" "+(start+i)+" "+p.path;
        need(p&&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),name+" complete four-key descriptor");
        need(typeof p.path==="string"&&p.path.length>0&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&!p.path.includes("\\")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,name+" relative path and exact identity types");
        need(pending[i].status==="fulfilled"&&typeof pending[i].value==="string",name+" whole UTF8 body returned");
        const raw=pending[i].value,id=identityUTF8(raw),old=bodies.get(p.blob_sha);
        need(same(id,pin3(p)),name+" all three complete identities");
        need(!old||old.raw===raw,name+" one immutable body");
        bodies.set(p.blob_sha,{raw,id});
        const key=p.path+"\0"+p.blob_sha;if(!facts.has(key))facts.set(key,pin4(p));result.push(raw);
      }
    }
    return result;
  }
  async function whole(p,label) { return (await stage([p],label))[0]; }
  function functions(raw) {
    const out={};
    for(const m of raw.matchAll(/^(?:async )?def ([A-Za-z_]\w*)\(/gm)) {
      const tail=raw.slice(m.index),rest=tail.slice(m[0].length);
      const end=rest.search(/^(?:(?:async )?def |class |@|if __name__|[A-Za-z_]\w*(?:\s*:[^=\n]+)?\s*=)/m);
      out[m[1]]=tail.slice(0,end<0?tail.length:m[0].length+end);
    }
    return out;
  }
  function literals(before,after,edits,label) {
    let forward=before;
    for(let i=0;i<edits.length;i++) {
      const e=edits[i];
      need(typeof e.before==="string"&&typeof e.after==="string"&&e.before.length>0&&e.after.length>0&&e.before!==e.after&&Number.isSafeInteger(e.count)&&e.count>0,label+" distinct complete literal "+i);
      need(forward.split(e.before).length-1===e.count,label+" exact forward count "+i);forward=forward.split(e.before).join(e.after);
    }
    need(forward===after,label+" entire forward source bytes");
    let reverse=after;
    for(let i=edits.length-1;i>=0;i--) {const e=edits[i];need(reverse.split(e.after).length-1===e.count,label+" exact reverse count "+i);reverse=reverse.split(e.after).join(e.before);}
    need(reverse===before,label+" entire reverse source bytes");
  }
  function formatLike(v,s) {
    if(Array.isArray(s)) {if(!Array.isArray(v)||v.length!==s.length)throw Error("complete JSON array shape");return v.map((x,i)=>formatLike(x,s[i]));}
    if(s&&typeof s==="object") {if(!v||Array.isArray(v)||!same(Object.keys(v).sort(),Object.keys(s).sort()))throw Error("complete JSON key set");return Object.fromEntries(Object.keys(s).map(k=>[k,formatLike(v[k],s[k])]));}
    return v;
  }
  function union(...lists) {
    const out=new Map();
    for(const p of lists.flat()){const old=out.get(p.path);need(!old||same(old,p),"no runtime identity conflict "+p.path);out.set(p.path,pin4(p));}
    return [...out.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  }
  function census(rows,count,py,bytes,label) {
    need(Array.isArray(rows)&&same(rows.map(p=>p.path),[...new Set(rows.map(p=>p.path))].sort()),label+" complete unique ordered paths");
    need(rows.length===count&&rows.filter(p=>p.path.endsWith(".py")).length===py&&rows.reduce((n,p)=>n+p.bytes,0)===bytes,label+" exact complete census");
  }
  const manifest=JSON.parse(await whole(WHEEL_PARTS,"original wheel parts manifest"));
  need(manifest.logical_original.blob_sha==="6f9073c409a3d7abcbe2475635a7c4f4254ef1f9"&&manifest.parts.length===4,"fixed original four-part wheel carrier");
  const wheel=(await stage(manifest.parts,"original whole wheel physical part")).join("");
  need(same(identityUTF8(wheel),pin3(manifest.logical_original)),"complete2227036B wheel recombination without separators");
  bodies.set(manifest.logical_original.blob_sha,{raw:wheel,id:identityUTF8(wheel)});
  facts.set(manifest.logical_original.path+"\0"+manifest.logical_original.blob_sha,pin4(manifest.logical_original));
  const D=JSON.parse(await whole(DERIVATION,"complete successor derivation"));
  need(D.schema==="heptatorch.portable-power.wheel-metadata-successor.derivation.v1"&&D.status==="COMPLETE_IMMUTABLE_SOURCE_DERIVATION_ONLY","source-only derivation");
  need(D.program_routes.length===7&&D.program_routes.reduce((n,r)=>n+r.edits.length,0)===9,"seven programs nine literal groups");
  const routeBodies={},preserved=[];
  for(const r of D.program_routes) {
    const [before,after]=await stage([r.before,r.after],"program "+r.role);literals(before,after,r.edits,r.role);
    const bf=functions(before),af=functions(after),names=Object.keys(bf),changed=names.filter(k=>bf[k]!==af[k]);
    need(same(names,Object.keys(af))&&same(names,r.complete_function_names),r.role+" complete function names and order");
    need(same(changed,r.changed_functions)&&same(changed,r.role==="functional_preflight"?["main"]:[]),r.role+" exact changed function population");
    for(const p of r.complete_unchanged_functions){need(bf[p.name]===af[p.name]&&same(identityUTF8(bf[p.name]),pin3(p)),r.role+" complete original function "+p.name);preserved.push({role:r.role,name:p.name,...identityUTF8(bf[p.name])});}
    need(r.complete_unchanged_functions.length===names.length-changed.length,r.role+" no omitted original function");
    routeBodies[r.role]={before,after,before_pin:r.before,after_pin:r.after};
  }
  const jsons={};need(D.json_routes.length===2,"both whole JSON derivations");
  for(const r of D.json_routes) {
    const [oldRaw,newRaw]=await stage([r.before,r.after],"JSON "+r.role),old=JSON.parse(oldRaw),current=JSON.parse(newRaw);
    const required=r.role==="functional_input"?["file_count","files","full_file_bytes","inputs","portable_consumer_ready","programs","python_count"]:["file_bytes","file_count","files","fixed","ownership","programs","python_count"];
    const changed=Object.keys(old).filter(k=>!same(old[k],current[k])).sort();
    need(same(Object.keys(old).sort(),Object.keys(current).sort())&&same(changed,required)&&same(changed,[...r.changed_top_level_fields].sort()),r.role+" exact seven changed fields and original complete schema");
    need(r.field_edits.length===required.length&&same(r.field_edits.map(e=>e.key).sort(),required),r.role+" complete edit enumeration");
    const forward=JSON.parse(oldRaw),reverse=JSON.parse(newRaw);
    for(const e of r.field_edits){need(same(old[e.key],e.before)&&same(current[e.key],e.after),r.role+" complete field values "+e.key);forward[e.key]=e.after;reverse[e.key]=e.before;}
    need(same(forward,current)&&same(reverse,old),r.role+" full parsed forward and reverse");
    need(JSON.stringify(formatLike(forward,current),null,2)+"\n"===newRaw,r.role+" complete forward serialized bytes");
    need(JSON.stringify(formatLike(reverse,old),null,2)+"\n"===oldRaw,r.role+" complete reverse serialized bytes");
    for(const k of Object.keys(old).filter(k=>!required.includes(k)))need(same(old[k],current[k]),r.role+" entire unchanged field "+k);
    jsons[r.role]={before:old,after:current,pin:r.after};
  }
  const F=jsons.functional_input.after,oldF=jsons.functional_input.before,W=jsons.W.after,oldW=jsons.W.before;
  census(F.files,174,83,26969356,"functional");census(W.files,181,88,27208036,"controller");
  need(F.file_count===174&&F.python_count===83&&F.full_file_bytes===26969356,"functional declared counts");
  need(W.file_count===181&&W.python_count===88&&W.file_bytes===27208036,"controller declared counts");
  need(oldF.files.length===159&&oldW.files.length===163,"complete original159 and163");
  const A=JSON.parse(await whole(D.authority_ready,"final authority READY")),CI=JSON.parse(await whole(F.inputs.portable_oracle,"exact new consumer input"));
  need(same(A.consumer.input,F.inputs.portable_oracle)&&same(A.consumer.programs.consumer,F.programs.portable_oracle),"new consumer exact authority program/input");
  need(same(CI.producer.program,F.programs.oracle)&&same(CI.producer.input,F.inputs.oracle),"both producer program and input explicitly cascaded");
  need(same(CI.programs.consumer,F.programs.portable_oracle)&&same(CI.programs.common,F.programs.portable_common),"actual bootstrap portable module bindings");
  need(CI.schema==="heptatorch.portable-frozen-pytorch-source.input.v1"&&CI.source_commit===F.source_commit&&CI.build_version===F.oracle_build_version,"exact original source schema/commit/build version");
  need(CI.consumer_job==="portable-pytorch-source-oracle"&&CI.consumer_scope==="heptatorch-portable-pytorch-source"&&CI.budgets.run===4200&&CI.budgets.read===2400,"real current job/scope and original4200/2400 caps");
  census(CI.files,29,11,2935066,"consumer");
  need(same(F.files,union(oldF.files,CI.files,[F.inputs.portable_oracle,D.authority_ready],Object.values(F.programs),Object.values(F.inputs))),"exact functional union retains entire original159");
  need(same(W.files,union(oldW.files,F.files,[jsons.functional_input.pin],Object.values(W.programs),Object.values(W.fixed))),"exact controller union retains entire original163");
  await stage(W.files,"whole current runtime");await stage(W.retained_files,"whole retained runtime");
  const fp=new Map(F.files.map(p=>[p.path,p])),wp=new Map(W.files.map(p=>[p.path,p]));
  for(const p of oldF.files)need(same(fp.get(p.path),p),"entire original functional pin retained "+p.path);
  for(const p of oldW.files)need(same(wp.get(p.path),p),"entire original controller pin retained "+p.path);
  for(const p of [...Object.values(F.programs),...Object.values(F.inputs),F.cases,F.portable_consumer_ready])need(same(fp.get(p.path),p),"complete functional role "+p.path);
  for(const p of [...Object.values(W.programs),...Object.values(W.fixed)])need(same(wp.get(p.path),p),"complete controller role "+p.path);
  const names={support:"support.py",reference:"reference_power.py",runner:"run_functional.py",native:"native_power.py",functional_preflight:"preflight.py",controller_preflight:"preflight.py",controller:"controller.py"};
  for(const [role,name]of Object.entries(names)){const prefix=role==="native"?D.namespaces.native:(role.startsWith("controller")?D.namespaces.controller:D.namespaces.functional);need(routeBodies[role].after_pin.path===prefix+name,role+" exact successor path");}
  need(routeBodies.support.after.includes('PREFIX = "'+D.namespaces.functional+'"')&&routeBodies.support.after.includes('NATIVE_PREFIX = "'+D.namespaces.native+'"'),"both explicit support namespace constants");
  for(const role of ["reference","native","runner"]){const m=routeBodies[role].after.match(/^SUPPORT = (\{\n[\s\S]*?^\})/m);need(m!==null&&same(JSON.parse(m[1]),routeBodies.support.after_pin),role+" entire exact SUPPORT constant");}
  for(const [role,key]of [["support","support"],["reference","reference"],["runner","runner"],["native","native"],["functional_preflight","preflight"]])need(same(F.programs[key],routeBodies[role].after_pin),role+" actual self-program binding");
  need(routeBodies.functional_preflight.after.includes(D.namespaces.functional+"functional-input.json"),"functional preflight complete input path");
  const c=routeBodies.controller.after,cm=c.match(/^FIXED = json\.loads\(r'''([\s\S]*?)'''\)/m);
  need(cm!==null&&same(JSON.parse(cm[1]),W.fixed),"entire controller FIXED constant equals W");
  need(same(W.fixed.functional_input,jsons.functional_input.pin)&&same(W.fixed.collector,F.programs.runner)&&same(W.fixed.consumer,F.programs.portable_oracle)&&same(W.fixed.consumer_input,F.inputs.portable_oracle),"all four changed controller roles");
  for(const m of c.matchAll(/\bW\["([^"]+)"\]/g))need(Object.prototype.hasOwnProperty.call(W,m[1]),"literal top-level W key exists "+m[1]);
  need(same(W.programs.controller,routeBodies.controller.after_pin)&&same(W.programs.preflight,routeBodies.controller_preflight.after_pin),"both controller actual self pins");
  need(same(W.budget,oldW.budget)&&same(W.phase_caps,oldW.phase_caps)&&same(W.branch_caps,oldW.branch_caps)&&W.controller_seconds===18900&&W.grace_seconds===30,"all original controller phase and outer caps retained");
  need(W.budget.step_minutes.supervised_controller===316&&W.budget.total_step_minutes===357&&W.budget.job_minutes===360&&Object.values(W.budget.step_minutes).reduce((a,b)=>a+b,0)===357,"complete316/357/360 budget arithmetic");
  need(F.outer_seconds===7800&&F.read_seconds===4200&&F.reference_seconds===600&&F.native_seconds===600&&F.profile_read_seconds===600&&F.oracle_read_seconds===2400,"original functional and child deadlines retained");
  need(F.budgets.required_prior_portable_run_seconds===4200&&F.budgets.required_prior_portable_initial_read_seconds===2400&&F.budgets.prior_preparation_included_in_parent_budget===false,"prepared4200 and real initialread2400 stay outside parent");
  const [ob,nb]=await stage([D.budget_before,D.budget_after],"complete budget document");need(ob===nb&&same(JSON.parse(nb).configuration,W.budget),"entire original budget body retained");
  need(same(W.environment,oldW.environment)&&W.environment.current_context_fields===10&&W.environment.forwarded_actual_public_fields===12&&W.environment.original_BASE3_unchanged===true&&W.environment.reference_and_native_invoke_portable_reader===false,"real parent ten fields and BASE3 child separation retained");
  need(W.environment.threads===false&&W.environment.independent_OS_preparation_processes===2,"original independent two-process preparation");
  need(W.retained_commit===oldW.retained_commit&&W.retained_tree===oldW.retained_tree&&same(W.retained_files,oldW.retained_files)&&W.retained_file_count===68&&W.retained_file_bytes===17070606,"original whole68 retained domain");
  const PI=JSON.parse(bodies.get(W.fixed.profile_input.blob_sha).raw);need(same(W.retained_files,PI.retained_files)&&W.retained_commit===PI.retained_commit,"retained original producer binding");
  need(F.case_count===37&&F.primary_calls===111&&same(F.forms,["method","function","operator"])&&F.dtype==="int64"&&F.requires_grad===false&&F.overload==="pow.Tensor_Tensor","original37x3 no-grad I64 Tensor/Tensor population");
  const cases=JSON.parse(bodies.get(F.cases.blob_sha).raw);need(cases.cases.length===37&&cases.primary_calls===111&&cases.scalar_grid_values===437&&cases.expected_refusals===0,"entire unchanged finite case plan");
  need(same(F.cases,oldF.cases)&&same(F.client14,oldF.client14)&&same(F.source_runtime,oldF.source_runtime)&&same(F.inputs.profile,oldF.inputs.profile),"complete final14/HIA/source/cases unchanged");
  const e=D.shared_authority_derivation,[oc,nc]=await stage([e.consumer_before,e.consumer_after],"consumer source");literals(oc,nc,e.consumer_complete_edits,"whole original consumer");
  const [op,np]=await stage([e.producer_before,e.producer_after],"producer helper source"),of=functions(op),nf=functions(np);
  for(const p of e.complete_shared_producer_helpers)need(of[p.name]===nf[p.name]&&same(identityUTF8(nf[p.name]),pin3(p)),"entire original producer helper "+p.name);
  need(e.complete_shared_producer_helpers.length===2,"both directly used producer helpers");
  need(D.qualification.actual_CPython===false&&D.qualification.actual_Torch===false&&D.qualification.actual_HIA===false&&D.qualification.actual_workflow_created===false&&D.qualification.native_numeric_qualification===false,"hosted source result gives no execution qualification");
  const oldReady=JSON.parse(await whole(D.original_controller_ready,"published original controller READY"));
  need(same(oldReady.execution.controller,routeBodies.controller.before_pin)&&same(oldReady.execution.input,D.json_routes.find(r=>r.role==="W").before),"whole original controller provenance");
  const rows=[...facts.values()];
  return {schema:"heptatorch.portable-power.wheel-metadata-successor.hosted-review.v1",status:"PASS_COMPLETE_STATIC_SOURCE_CASCADE_ONLY",derivation:DERIVATION,complete_checks:checks,check_count:checks.length,complete_whole_inputs:rows,whole_count:rows.length,whole_bytes:rows.reduce((n,p)=>n+p.bytes,0),complete_unchanged_functions:preserved,exact_functional_census:{files:F.file_count,python:F.python_count,bytes:F.full_file_bytes},exact_controller_census:{files:W.file_count,python:W.python_count,bytes:W.file_bytes},complete_retained_census:{files:W.retained_file_count,bytes:W.retained_file_bytes},original_workload:{cases:37,calls:111,forms:F.forms},complete_budget:W.budget,deterministic_recording:"Concurrent reads are registered after settled results in declaration order.",whole_wheel_parts_reassembled:true,actual_CPython:false,actual_Torch:false,actual_HIA:false,actual_workflow_created:false,new_tests:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
