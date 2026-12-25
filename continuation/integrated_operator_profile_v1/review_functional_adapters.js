(async function reviewIntegratedFunctionalAdapters(readWholePinnedBlob, identityUTF8) {
  const DERIVATION = {"path":"continuation/integrated_operator_profile_v1/complete-functional-adapter-derivation.json","blob_sha":"36a21a72276cef823a9665c783691b5c12ac15ad","bytes":336356,"sha256":"7b04d94ebe765f6f4d767a7846d80c75e818e2e8c4e7e7da33763a2267ebc6c0"};
  const checks = [], whole = [], cache = new Map();
  function need(ok, message) { if (!ok) throw Error(message); checks.push(message); }
  function same(a,b) {
    if (typeof a !== typeof b || a === null || b === null) return a === b;
    if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b)
      && a.length === b.length && a.every((v,i) => same(v,b[i]));
    if (typeof a === "object") return Object.keys(a).length === Object.keys(b).length
      && Object.keys(a).every(k => Object.hasOwn(b,k) && same(a[k],b[k]));
    return a === b;
  }
  function defs(raw){const starts=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)];const out={};for(let i=0;i<starts.length;i++){if(starts[i][1])out[starts[i][1]]=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n";}return out;}
  function key(pin) { return pin.path+"@"+pin.blob_sha; }
  async function read(pin) {
    const k=key(pin);
    if(cache.has(k)) return cache.get(k);
    const raw=await readWholePinnedBlob(pin), actual=identityUTF8(raw);
    for(const f of ["blob_sha","bytes","sha256"]) need(actual[f]===pin[f], "whole "+f+": "+k);
    cache.set(k,raw); whole.push({...pin}); return raw;
  }
  async function readOrdered(pins) {
    for(let offset=0;offset<pins.length;offset+=8) {
      const rows=pins.slice(offset,offset+8);
      const pending=await Promise.allSettled(rows.map(async pin=>({pin,raw:cache.has(key(pin))?cache.get(key(pin)):await readWholePinnedBlob(pin)})));
      for(let i=0;i<rows.length;i++) {
        if(pending[i].status!=="fulfilled") throw Error("whole input read failed "+key(rows[i])+": "+pending[i].reason);
        const {pin,raw}=pending[i].value,k=key(pin);if(cache.has(k))continue;
        const got=identityUTF8(raw);
        for(const f of ["blob_sha","bytes","sha256"])need(got[f]===pin[f],"whole "+f+": "+k);
        cache.set(k,raw);whole.push({...pin});
      }
    }
  }
  const draw=await read(DERIVATION),D=JSON.parse(draw);
  need(D.schema==="heptatorch.integrated-operator-profile.original-functional-adapters.derivation.v1","exact whole adapter derivation schema");
  need(D.complete_program_routes.length===10 && D.complete_json_routes.length===3,"complete10 programs and3JSON routes");
  need(D.complete_program_routes.reduce((n,r)=>n+r.edits.length,0)===45,"all45 complete literal groups");
  need(D.complete_json_routes.reduce((n,r)=>n+r.fields.length,0)===32,"all32 complete JSON fields");
  const names=D.complete_current_files.map(p=>p.path);
  need(same(names,[...new Set(names)].sort()),"all current runtime files in exact unique ordinal order");
  need(names.length===D.current_file_count && names.length===209,"complete209 runtime files");
  need(D.complete_current_files.filter(p=>p.path.endsWith(".py")).length===D.current_python_count && D.current_python_count===114,"complete114 Python input files");
  need(D.complete_current_files.reduce((n,p)=>n+p.bytes,0)===D.current_full_file_bytes && D.current_full_file_bytes===28904765,"complete28904765 declared bytes");
  await readOrdered(D.complete_current_files);
  const programResults=[];
  for(const route of D.complete_program_routes) {
    const before=await read(route.before),after=await read(route.after);let current=before;
    for(const [index,e] of route.edits.entries()) {
      need(typeof e.before==="string" && typeof e.after==="string" && e.before && e.after && e.before!==e.after
        && Number.isInteger(e.count) && e.count>0,"nonempty complete literal "+route.role+"/"+index);
      need(current.split(e.before).length-1===e.count,"all declared preimage occurrences "+route.role+"/"+index);
      current=current.split(e.before).join(e.after);
    }
    need(current===after,"whole forward program "+route.role);
    for(const [index,e] of [...route.edits].reverse().entries()) {
      need(current.split(e.after).length-1===e.count,"all declared inverse occurrences "+route.role+"/"+index);
      current=current.split(e.after).join(e.before);
    }
    need(current===before,"whole original program restored "+route.role);
    const old=defs(before),next=defs(after);
    for(const name of route.unchanged_complete_definitions)
      need(Object.hasOwn(old,name)&&old[name]===next[name],"whole protected function "+route.role+"/"+name);
    programResults.push({role:route.role,before:route.before,after:route.after,literal_groups:route.edits.length,
      unchanged_complete_definitions:route.unchanged_complete_definitions,whole_forward_and_inverse:true});
  }
  const jsonResults=[];
  for(const route of D.complete_json_routes) {
    const before=JSON.parse(await read(route.before)),after=JSON.parse(await read(route.after)),value=JSON.parse(JSON.stringify(before));
    need(new Set(route.fields.map(x=>x.field)).size===route.fields.length,"unique entire JSON fields "+route.role);
    for(const item of route.fields) {
      need(Object.hasOwn(value,item.field)===item.before_present && (!item.before_present||same(value[item.field],item.before)),
        "complete old JSON field "+route.role+"/"+item.field);
      if(item.after_present)value[item.field]=item.after;else delete value[item.field];
    }
    need(same(value,after),"entire new JSON object "+route.role);
    for(const item of [...route.fields].reverse()) {
      need(Object.hasOwn(value,item.field)===item.after_present && (!item.after_present||same(value[item.field],item.after)),
        "complete new JSON field "+route.role+"/"+item.field);
      if(item.before_present)value[item.field]=item.before;else delete value[item.field];
    }
    need(same(value,before),"entire original JSON object restored "+route.role);
    jsonResults.push({role:route.role,before:route.before,after:route.after,changed_complete_fields:route.fields.map(x=>x.field),whole_value_forward_and_inverse:true});
  }
  const find=role=>D.complete_program_routes.find(r=>r.role===role);
  const f64=defs(await read(find("F64_native").after)),oldF64=defs(await read(find("F64_native").before));
  for(const name of ["exercise","comparison_observation","Live","Replay","NativeAPI","released","owner_reader","verify_transport","complete_reference","run_phase","read_phase","bind_reference","bind_profile_image","run_native","read_native","main"])
    need(f64[name]===oldF64[name],"complete original F64 finite workload/lifecycle "+name);
  need(f64.load_inputs.includes("after, integrated_client = integrated_client_projection(A, custody, root, actual_after)")
    && f64.load_inputs.indexOf("after = actual_after")>f64.load_inputs.indexOf("entire final Tensor inverse restores original None exercise body"),
    "actual final14 restored only after complete original None-to-ordered projection");
  const hi=defs(await read(find("Heaviside_native").after)),oldHi=defs(await read(find("Heaviside_native").before));
  for(const name of ["make_public_run","read_native","selected_routes","complete_plan","verify_transport","save_admissions","main"])
    need(hi[name]===oldHi[name],"complete original Heaviside finite workload/lifecycle "+name);
  need(hi.admission.includes('source_profile["all44_original_objects_exact_each"] is True')
    && hi.admission.includes('source_profile["external_calls"] == 22463')
    && hi.admission.includes('A.same(integrated_controls["complete_original_heaviside"],\n                      source["value"]["source_controls"])'),
    "new full44-object/22463 profile with whole original and final19 SOURCE equality");
  need(hi.run_native.includes("with V.open_profile(installation, profile=PROFILE) as bound:")
    && !hi.run_native.includes("bound.client_variant"),"actual original bound profile factory API");
  const fnative=JSON.parse(await read(D.complete_json_routes.find(x=>x.role==="F64_native_input").after));
  need(fnative.case_count===28 && fnative.backward_attempts===46 && fnative.before_None_refusals===2,"all original F64 28/46/before2");
  need(same(fnative.profile_program,D.complete_producer.program)&&same(fnative.profile_input,D.complete_producer.input)
    && same(fnative.client_composition,D.complete_producer.composition),"exact full F64 producer/composition binding");
  const H=JSON.parse(await read(D.Heaviside_functional_runtime)),F=JSON.parse(await read(D.shared_installation_runtime)),
    R=JSON.parse(await read(D.F64_application_runtime)),I=JSON.parse(await read(D.complete_producer.input)),
    oldW=JSON.parse(await read(D.original_F64_nine_stage_input));
  for(const [label,value] of [["Heaviside",H],["installed",F],["F64",R]]) {
    need(same(value.files.map(p=>p.path),value.files.map(p=>p.path).sort()) && new Set(value.files.map(p=>p.path)).size===value.files.length,
      "unique complete ordered "+label+" runtime roster");
    need(value.files.length===value.file_count && value.files.filter(p=>p.path.endsWith(".py")).length===value.python_count
      && value.files.reduce((n,p)=>n+p.bytes,0)===value.full_file_bytes,"exact full "+label+" runtime census");
    const union=new Map(D.complete_current_files.map(p=>[p.path,p]));
    for(const pin of value.files)need(same(union.get(pin.path),pin),"exact current runtime union member "+label+"/"+pin.path);
  }
  need(same(H.phase_seconds,{source:600,"source-read":600,reference:2040,native:600})&&H.serial_phase_seconds===3840,
    "all original Heaviside four phase deadlines");
  need(H.cases===52&&H.primary_calls===104&&H.reference_successes===100&&H.shape_refusals===4
    &&H.continuations===4&&H.native_operations===108&&H.source_controls===19,"all original Heaviside populations");
  need(same(H.client14,I.client14)&&same(F.complete_client14,I.client14),"one complete shared final14 package");
  need(H.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
    &&H.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
    "original reference source and actual wheel identities remain distinct");
  need(same(R.original_nine_phase_seconds,oldW.phase_seconds)&&same(R.original_population,oldW.original_population),
    "all original F64 nine phase deadlines and workloads");
  need(same(F.producer.program,D.complete_producer.program)&&same(F.producer.input,D.complete_producer.input)
    &&same(F.producer.source_runtime,I.after_runtime)&&same(F.producer.source_counts,I.after_counts),
    "installed factory binds entire current source identity and counts");
  need(F.entry_contracts.source_controls===21&&F.entry_contracts.original_functional_examples===3
    &&F.entry_contracts.session_binary_override_allowed===false&&F.entry_contracts.session_expected_sha256_override_allowed===false,
    "original21 SOURCE and3 installed cases with compulsory binary/hash binding");
  const loader=find("client"),L=defs(await read(loader.after)),oldL=defs(await read(loader.before));
  for(const name of ["verify_imported_client_modules","import_client","_BoundProfile","open_checked_client","checked_client_sources"])
    need(L[name]===oldL[name],"complete original import/session factory "+name);
  const rawSmoke=await read(find("functional").after),oldSmoke=await read(find("functional").before),
    smoke=defs(rawSmoke),oldsmoke=defs(oldSmoke);
  for(const name of ["run_case","read_transport","error_record","write_json"])need(smoke[name]===oldsmoke[name],"complete installed functional body "+name);
  const getCases=raw=>raw.slice(raw.indexOf("CASES = ("),raw.indexOf("TRACE_FILES = ("));
  need(getCases(rawSmoke)===getCases(oldSmoke),"complete original three mathematical smoke cases");
  const srcRaw=await read(find("source_controls").after),oldSrc=await read(find("source_controls").before);
  need(defs(srcRaw).run_source.replace("heptatorch.integrated-operator-profile.python-loader-source.v1","heptatorch.f64-leaf-profile.python-loader-source.v1")
       ===defs(oldSrc).run_source,"complete original21 SOURCE body only schema label differs");
  const ctl=find("F64_runtime_controls"),C=defs(await read(ctl.after)),oldC=defs(await read(ctl.before));
  for(const name of ["run_source","read_source","main"])need(C[name]===oldC[name],"complete original34 runtime controls "+name);
  need(C.bootstrap.includes('W["schema"] == "heptatorch.integrated-f64-native-workflow.input.v1"'),"root-owned exact F64 workflow schema");
  need(I.integrated_scope.units===53&&I.integrated_scope.unchanged_original_objects===44&&I.external_calls===22463,
    "unchanged strict53/44/22463 producer contract");
  need(same(F.producer.all_original_limits,I.limits)&&Object.keys(I.limits).length===14&&same(F.producer.all_original_budgets,I.budgets),
    "all original fourteen limits and producer budgets");
  need(D.new_workflow_included===false&&D.original_independent_workflows_frozen===true,"root-owned two independent workflows only");
  return {schema:"heptatorch.integrated-operator-profile.adapters.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_FUNCTIONAL_ADAPTER_SOURCE_REPLAY_ONLY",profile:D.profile,
    derivation:DERIVATION,complete_checks:checks,check_count:checks.length,
    whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    complete_program_routes:programResults,complete_JSON_routes:jsonResults,
    F64_runtime:D.F64_application_runtime,Heaviside_runtime:D.Heaviside_functional_runtime,installed_runtime:D.shared_installation_runtime,
    original_populations:D.workload_preservation,complete_profile_contract:D.complete_profile_contract,
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
    full_PyTorch_qualification:false,bounds:"Whole pinned ordinary SOURCE/interface replay only; no native, protocol or memory test is executed. Original numerical and Owner gates require separate actual jobs."};
})
