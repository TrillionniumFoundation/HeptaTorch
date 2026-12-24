async function review(H, IO, proofPin) {
  const checks = [], whole = [], cache = new Map();
  const same = (a,b) => {
    if (typeof a !== typeof b || a === null || b === null) return a === b;
    if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) &&
      a.length === b.length && a.every((v,i)=>same(v,b[i]));
    if (typeof a === "object") { const ak=Object.keys(a).sort(), bk=Object.keys(b).sort();
      return same(ak,bk) && ak.every(k=>same(a[k],b[k])); }
    return a === b;
  };
  const need = (ok,id,detail=null) => { if (!ok) throw Error(id);
    checks.push(detail === null ? {id,passed:true} : {id,passed:true,detail}); };
  const ident = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(pin) {
    const key=pin.path+"\0"+pin.blob_sha;
    if(cache.has(key))return cache.get(key);
    const raw=await IO.read(pin);
    need(same(H.identity(raw),ident(pin)),"whole:"+pin.path);
    whole.push(pin);cache.set(key,raw);return raw;
  }
  const p=JSON.parse(await read(proofPin));
  need(p.schema==="heptatorch.client14-canonical-import.complete-derivation.v1","proof-schema");
  need(Object.values(p.authority).every(x=>x===false),"hosted-only-authority");
  function spanForward(raw,stage,label) {
    need(same(H.identity(raw),stage.before),label+":whole-before");
    need(raw.length===H.identity(raw).bytes,label+":ASCII-byte-offsets");
    let at=0,shift=0,out="";
    for(let i=0;i<stage.edits.length;i++) {
      const e=stage.edits[i],tag=label+":edit:"+i;
      need(Number.isSafeInteger(e.start)&&Number.isSafeInteger(e.end)&&
        e.start>=at&&e.end>=e.start&&e.end<=raw.length,tag+":ordered-exact-offset");
      need(typeof e.before==="string"&&typeof e.after==="string"&&
        e.before!==e.after&&raw.slice(e.start,e.end)===e.before,tag+":complete-before");
      need(e.after_start===e.start+shift,tag+":actual-after-offset");
      out+=raw.slice(at,e.start)+e.after;at=e.end;
      shift+=e.after.length-e.before.length;
    }
    out+=raw.slice(at);
    need(same(H.identity(out),stage.after),label+":whole-after");
    let inv=out;
    for(let i=stage.edits.length-1;i>=0;i--){
      const e=stage.edits[i],start=e.after_start;
      need(inv.slice(start,start+e.after.length)===e.after,label+":inverse-complete:"+i);
      inv=inv.slice(0,start)+e.before+inv.slice(start+e.after.length);
    }
    need(inv===raw,label+":whole-inverse");
    return out;
  }
  function literal(raw,before,after,label) {
    need(before!==after&&before.length>0&&raw.split(before).length===2,label+":one-entire-literal");
    const out=raw.replace(before,after);
    need(out.split(after).length===2&&out.replace(after,before)===raw,label+":entire-inverse");
    return out;
  }
  const oldLoader=await read(p.loader.before), newLoader=await read(p.loader.after);
  let loader=oldLoader;
  need(p.loader.literal_groups.length===2,"exact-two-loader-edits");
  for(let i=0;i<p.loader.literal_groups.length;i++){
    const e=p.loader.literal_groups[i];need(e.count===1,"loader-count:"+i);
    loader=literal(loader,e.old,e.new,"loader:"+i);
  }
  need(loader===newLoader,"whole-fixed-loader-forward-inverse");
  const oldPins=[p.loader.before,...p.dependencies.map(r=>r.before)];
  const replacements=new Map([[p.loader.before.path,p.loader.after]]);
  need(p.dependencies.length===28,"exact28-closed-dependency-successors");
  for(const row of p.dependencies){
    const before=await read(row.before), after=await read(row.after);
    need(row.before.path.split("/").length===row.after.path.split("/").length,
         "preserved-original-root-depth:"+row.after.path);
    let raw=before;
    for(let j=0;j<row.stages.length;j++)raw=spanForward(raw,row.stages[j],row.after.path+":stage:"+j);
    need(raw===after,"entire-derived-file:"+row.after.path);
    for(const old of oldPins) need(!after.includes(old.blob_sha)&&!after.includes(old.sha256),
      "no-stale-current-pin:"+row.after.path+"=>"+old.path);
    replacements.set(row.before.path,row.after);
  }
  need(p.wrappers.length===4,"four-wrapper-programs");
  for(const row of p.wrappers){
    const before=await read(row.before), after=await read(row.after);let raw=before;
    for(let j=0;j<row.stages.length;j++){
      const s=row.stages[j];need(same(H.identity(raw),s.before),row.role+":stage-before:"+j);
      raw=literal(raw,s.literal.before,s.literal.after,row.role+":stage:"+j);
      need(same(H.identity(raw),s.after),row.role+":stage-after:"+j);
    }
    need(raw===after,"entire-wrapper:"+row.role);replacements.set(row.before.path,row.after);
  }
  const wi=p.workflow_input, oldRaw=await read(wi.before), finalRaw=await read(wi.after);
  const midRaw=spanForward(oldRaw,wi.pin_rebinding,"workflow-input-pin-rebinding");
  const oldW=JSON.parse(oldRaw), mid=JSON.parse(midRaw), result=JSON.parse(midRaw);
  for(const c of wi.complete_top_level_changes){
    need(Object.hasOwn(result,c.key)===c.present_before &&
      (!c.present_before||same(result[c.key],c.before)),"input-complete-before-field:"+c.key);
    result[c.key]=c.after;
  }
  need(JSON.stringify(result,null,2)+"\n"===finalRaw,"entire-current-workflow-input");
  const inverse=JSON.parse(finalRaw);
  for(const c of [...wi.complete_top_level_changes].reverse()){
    need(same(inverse[c.key],c.after),"input-complete-inverse-field:"+c.key);
    if(c.present_before)inverse[c.key]=c.before;else delete inverse[c.key];
  }
  need(JSON.stringify(inverse,null,2)+"\n"===midRaw,"entire-input-structural-inverse");
  const W=JSON.parse(finalRaw);
  need(W.files.length===170&&W.file_count===170&&W.python_count===106&&W.full_file_bytes===8718170,
       "exact-current-170-files106-python8718170bytes");
  need(new Set(W.files.map(x=>x.path)).size===170,"unique-current-source-paths");
  need(W.files.filter(x=>x.path.endsWith(".py")).length===106 &&
       W.files.reduce((n,x)=>n+x.bytes,0)===8718170,"actual-complete-source-totals");
  const registry=new Map(W.files.map(x=>[x.path,x]));
  for(const pin of W.files)await read(pin);
  function walkPins(value,label){
    if(!value||typeof value!=="object")return;
    if(!Array.isArray(value)&&typeof value.path==="string"&&typeof value.blob_sha==="string"&&
       Number.isSafeInteger(value.bytes)&&typeof value.sha256==="string"){
      const found=registry.get(value.path);
      if(found)need(same(ident(found),ident(value))&&found.path===value.path,label+":registry-pin:"+value.path);
    }
    for(const[k,v]of Object.entries(value))walkPins(v,label+"/"+k);
  }
  walkPins(W,"workflow");
  for(const row of p.dependencies){
    need(same(registry.get(row.after.path),row.after),"derived-executable-in-W:"+row.after.path);
    if(row.after.path.endsWith(".json")){
      const value=JSON.parse(await read(row.after));walkPins(value,row.after.path);
      for(const key of ["files","fixed_checkout_files"]){
        if(Array.isArray(value[key])&&value[key].every(x=>x&&typeof x.path==="string"&&Number.isSafeInteger(x.bytes))){
          const entries=value[key],n=entries.length,py=entries.filter(x=>x.path.endsWith(".py")).length,
                bytes=entries.reduce((v,x)=>v+x.bytes,0);
          need(new Set(entries.map(x=>x.path)).size===n,row.after.path+":"+key+":unique");
          if(key==="files"){
            if(Object.hasOwn(value,"file_count"))need(value.file_count===n,row.after.path+":file-count");
            for(const k of ["python_count","python_files"])if(Object.hasOwn(value,k))need(value[k]===py,row.after.path+":"+k);
            for(const k of ["full_file_bytes","whole_file_bytes"])if(Object.hasOwn(value,k))need(value[k]===bytes,row.after.path+":"+k);
          }else{
            for(const [k,v]of Object.entries({fixed_checkout_file_count:n,fixed_checkout_Python_count:py,fixed_checkout_bytes:bytes}))
              if(Object.hasOwn(value,k))need(value[k]===v,row.after.path+":"+k);
          }
        }
      }
    }
  }
  for(const old of oldW.files){
    const expected=replacements.get(old.path)||old;
    need(same(registry.get(expected.path),expected),"complete-original-roster-preserved-or-rebound:"+old.path);
  }
  for(const key of ["recovery_input","recovery_programs",
    "recovery_program_files","retained_commit","retained_tree","retained_files","public_context_fields",
    "source_semantics_commit","actual_oracle_build_commit","reference_fixed_dependencies",
    "family_order","execution_modes","execution_scope"])
    need(same(W[key],oldW[key]),"unchanged-full-runtime-contract:"+key);
  for(const role of ["apply","regression","supervisor"])
    need(same(W.repair_programs[role],oldW.repair_programs[role]),"original-HIA-and-supervision-program:"+role);
  for(const key of ["repair_programs","repair_fixed_dependencies"])
    need(same(W[key],mid[key]),"only-complete-pin-rebindings:"+key);
  for(const role of ["prepare_reference","outer","original_emitter"])
    need(same(W.programs[role],oldW.programs[role]),"original-program-byte-identity:"+role);
  for(const family of W.family_order){
    need(same(W.families[family].reference,oldW.families[family].reference),"whole-reference-unchanged:"+family);
    const before={...oldW.families[family].native},after={...W.families[family].native};
    delete before.worker;delete after.worker;
    need(same(before,after),"all-original-native-gate-fields:"+family);
  }
  for(const name of Object.keys(oldW.deadlines_seconds))
    need(W.deadlines_seconds[name]===oldW.deadlines_seconds[name],"original-deadline:"+name);
  need(W.deadlines_seconds.canonical_import_source===600,"bounded-import-source600");
  need(W.console.one_shared_budget_bytes===2097152&&
       W.console.one_shared_budget_bytes===oldW.console.one_shared_budget_bytes,"original2MiBsharedemitter");
  const i=JSON.parse(await read(p.new_SOURCE.input)), src=await read(p.new_SOURCE.program);
  need(i.files.length===21&&new Set(i.files.map(x=>x.path)).size===21,"exact21-import-source-inputs");
  for(const pin of i.files){need(same(registry.get(pin.path),pin),"import-source-registry:"+pin.path);await read(pin);}
  need(same(i.original,p.loader.before)&&same(i.candidate,p.loader.after),"explicit-old-and-final-validator");
  need(Object.keys(i.original_client14).length===14&&Object.keys(i.candidate_client14).length===14,"both-whole14-source-sets");
  const nn=await read(p.causal_original_nn);
  need(nn.includes('from . import _functional as functional\nsys.modules[__name__ + ".functional"] = functional'),
       "actual-original-one-alias-source");
  for(const token of ['loaded - {alias} == expected','len({id(module) for module in modules.values()}) == 14',
      'type(module) is types.ModuleType and module.__name__ == name',
      'sys.modules[alias] is modules[package_name + "._functional"]',
      'package.nn.functional is modules[package_name + "._functional"]',
      'loaded == expected | {alias}'])
    need(newLoader.includes(token),"final-validator:"+token);
  need(src.includes('len(records) == 18')&&src.includes('routes["all_controls"] == 396')&&
       src.includes('len(routes["targeted_mutations"]) == 7')&&src.includes('new.verify_imported_client_modules'),
       "actual-original-imports-and-final-validator-control-route");
  const expanded=JSON.parse(await read(registry.get("continuation/i64_expanded_public_import_v1/input.json")));
  for(const [name,pin]of Object.entries(expanded.families)){
    const child=JSON.parse(await read(pin));
    need(same(child.parent_controls,p.loader.after)&&same(child.parent_controls,expanded.parent_controls),
         "exact-current-loader-standalone-and-composition:"+name);
    need(same(child.source_files,expanded.source_files),"same-complete-client14-inputs:"+name);
  }
  need(same(expanded.parent_controls,p.loader.after),"final-expanded-loader");
  const meta=JSON.parse(await read(W.client_source.input));
  need(same(meta.parent_input,registry.get("continuation/i64_expanded_public_import_v1/input.json")),
       "metadata-whole-expanded-input");
  const oldMetaPin=oldW.client_source.input,oldMeta=JSON.parse(await read(oldMetaPin));
  for(const key of ["source_files","candidate_sources","original_hia","before","after"])
    if(Object.hasOwn(meta,key)||Object.hasOwn(oldMeta,key))
      need(same(meta[key],oldMeta[key]),"all-original-client-and-geometry-bytes:"+key);
  const oldWF=await read(p.workflow.before),newWF=await read(p.workflow.after);
  const build=Function(p.workflow.generator+";return buildWorkflow")();
  const built=build(oldWF,oldW,wi.before,W,wi.after);
  need(built.raw===newWF&&built.path===p.workflow.after.path,"entire-WF-forward");
  need(same(built.current,p.workflow.current_checkout)&&same(built.retained,p.workflow.retained_checkout),
       "entire-generated-checkout-lists");
  const blocks=[...newWF.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(13)));
  need(blocks.length===4,"exact4-checkouts");
  for(let j=0;j<4;j++){
    const expected=j%2?built.retained:built.current;
    need(same(blocks[j],expected)&&new Set(blocks[j]).size===expected.length,"exact-checkout:"+j);
    need(expected.length===(j%2?68:172),"complete-checkout-count:"+j);
  }
  need(newWF.includes("runs-on: ubuntu-24.04-arm")&&newWF.includes("runs-on: ubuntu-24.04"),"originalARM-and-x86-jobs");
  need(!newWF.includes("schedule:")&&!newWF.includes("permissions: write-all"),"no-added-schedule-or-global-write");
  const oldRunBlocks=[...oldWF.matchAll(/        run: \|\n((?:(?:          .*)?\n)+)/g)].map(m=>m[1]);
  const newRunBlocks=[...newWF.matchAll(/        run: \|\n((?:(?:          .*)?\n)+)/g)].map(m=>m[1]);
  need(oldRunBlocks.length===newRunBlocks.length&&newRunBlocks.length===6,"original-six-run-blocks");
  for(let j=0;j<6;j++){
    const expected=oldRunBlocks[j].replaceAll("continuation/i64_expanded_native_v1/","continuation/i64_expanded_native_import_v1/")
      .replaceAll(wi.before.sha256,wi.after.sha256);
    need(expected===newRunBlocks[j],"complete-original-run-block:"+j);
    need(newRunBlocks[j].length<21000,"run-block-below-original-service-limit:"+j);
  }
  for(const pin of p.observed_failure_evidence) await read(pin);
  const trace=await read(p.observed_failure_evidence.find(x=>x.path.endsWith(".txt")));
  need(trace.includes('ValueError: exactly all14 client modules imported')&&
       trace.includes('derive_truth_client')&&trace.includes('derive_metadata_client')&&
       trace.includes('derive_expanded_client')&&trace.includes('derive_scalar_client'),
       "actual-preserved-truth-metadata-expanded-scalar-import-failure");
  await read(p.peer);
  return {schema:"heptatorch.client14-canonical-import.complete-hosted-review.v1",
    status:"PASS_COMPLETE_CANONICAL_IMPORT_SUCCESSOR_HOSTED_REVIEW_ONLY",
    proof:proofPin,checks,check_count:checks.length,whole_files:whole,
    whole_file_count:whole.length,whole_file_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    runtime_source_files:170,runtime_Python_files:106,runtime_source_bytes:8718170,
    complete_source_module_count:14,only_original_alias:"nn.functional",
    fixed_import_SOURCE:{total:18,positive:2,original_refusals:2,negative:14,legacy_routes:396,legacy_mutants:7},
    new_current_checkout:172,retained_checkout:68,original_four_family_gate_preserved:true,
    actual_CPython:false,actual_Torch:false,actual_HIA:false,native_qualification:false,
    full_PyTorch_qualification:false};
}
