function createMseSingleMutbufAdmissionReview(U) {
  "use strict";
  const canonical = v => Array.isArray(v)?v.map(canonical):(v!==null&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v);
  const same = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
  const triple = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const encode = value => JSON.stringify(value,null,2)+"\n";
  async function run(input,read) {
    const checks=[],reads=[];
    function need(ok,name) { if(!ok) throw new Error(name); checks.push({name,passed:true}); }
    function bound(raw,pin,name) { need(typeof raw==="string" && same(triple(U.identity(raw)),triple(pin)),"whole identity "+name); }
    async function get(role) {
      const pin=input.sources[role],raw=await read(pin,role);
      bound(raw,pin,role);reads.push({ordinal:reads.length,role,...pin});
      return JSON.parse(raw);
    }
    need(input.schema==="heptatorch.mse3997.single-mutbuf-interface-review-input.v1","fixed finite interface input");
    const source=await get("source_derivations"),native=await get("native_derivations"),
      ci=await get("CI_derivations"),contracts=await get("contract_derivations"),roster=await get("production_roster");
    function literal(row,name) {
      const before=row.complete_before===undefined?row.before:row.complete_before;
      const after=row.complete_after===undefined?row.after:row.complete_after;
      let value=before; const applied=[];
      for(const original of row.edits) {
        if(Number.isInteger(original.offset)) {
          need(value.slice(original.offset,original.offset+original.before.length)===original.before,name+" forward literal "+applied.length);
          value=value.slice(0,original.offset)+original.after+value.slice(original.offset+original.before.length);
          applied.push(original);
        } else {
          const count=value.split(original.before).length-1;
          need(original.occurrences===undefined ? count>0 : count===original.occurrences,name+" complete occurrence count "+applied.length);
          let start=0;
          for(let n=0;n<count;n++) {
            const at=value.indexOf(original.before,start);
            applied.push({offset:at,before:original.before,after:original.after});
            value=value.slice(0,at)+original.after+value.slice(at+original.before.length);
            start=at+original.after.length;
          }
        }
      }
      need(value===after,name+" complete forward");
      for(const e of applied.slice().reverse()) {
        need(value.slice(e.offset,e.offset+e.after.length)===e.after,name+" reverse literal "+e.offset);
        value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);
      }
      need(value===before,name+" complete inverse");
      if(row.before_identity)bound(before,row.before_identity,name+" before");
      if(row.after_identity)bound(after,row.after_identity,name+" after");
      return {name,before,after,edits:applied.length};
    }
    const texts=[];
    texts.push(literal(source.lineage,"lineage"),literal(source.checker,"source_checker"));
    texts.push(literal({before:source.controls_count_correction.before,
      after:source.controls_count_correction.after,edits:[source.controls_count_correction.edit]},"lineage_controls"));
    for(const row of native.rows)texts.push(literal(row,row.role));
    for(const row of ci.rows)texts.push(literal(row,row.role));
    const jsons={};
    for(const row of contracts.rows) {
      bound(row.complete_before,row.before_identity,row.role+" before");
      bound(row.complete_after,row.after_identity,row.role+" after");
      const before=JSON.parse(row.complete_before),after=JSON.parse(row.complete_after);
      function apply(original,field,order) {
        const value=JSON.parse(JSON.stringify(original));
        for(const change of row.changed_fields) {
          if(change[field+"_present"])value[change.key]=change[field]; else delete value[change.key];
        }
        need(Object.keys(value).length===order.length,row.role+" complete JSON key set "+field);
        return Object.fromEntries(order.map(key=>[key,value[key]]));
      }
      need(encode(apply(before,"after",row.after_key_order))===row.complete_after,row.role+" whole fieldwise forward");
      need(encode(apply(after,"before",row.before_key_order))===row.complete_before,row.role+" whole fieldwise inverse");
      jsons[row.role]={before,after,raw:row.complete_after};
    }
    const S=jsons.source_contract.after,N=jsons.native_contract.after,M=jsons.consumer_map.after,
      F=jsons.toolchain_contract.after,PN=jsons.native_contract.before,PF=jsons.toolchain_contract.before;
    const byName=Object.fromEntries(texts.map(r=>[r.name,r]));
    const production=new Map(roster.rows.map(r=>[r.path,r]));
    need(production.size===roster.rows.length && production.size===44,"exact44 unique new production paths");
    for(const row of roster.rows)need(row.before===null && row.physical===true && row.mode==="100644","explicit new physical path "+row.path);
    function productionBody(pin,raw,label) {
      bound(raw,pin,label);const row=production.get(pin.path);
      need(!!row && same(triple(row.after),triple(pin)),"published afterimage "+label);
    }
    productionBody(M.source_contract,jsons.source_contract.raw,"source contract");
    productionBody(M.native_contract,jsons.native_contract.raw,"native contract");
    productionBody(M.source_checker,byName.source_checker.after,"source checker");
    productionBody(M.lineage,byName.lineage.after,"lineage");
    productionBody(M.lineage_controls,byName.lineage_controls.after,"lineage controls");
    productionBody(M.consumer_checker,byName["check_consumers.py"].after,"consumer checker");
    for(const row of native.rows.filter(r=>r.role!=="check_consumers.py")) {
      productionBody(M.native_files[row.role],row.complete_after,row.role);
      need(same(triple(N.local_inputs[row.role]),triple(M.native_files[row.role])),"native local source binding "+row.role);
    }
    for(const [key,name] of [["controller","toolchain.py"],["activation_controller","activate_source.py"],["activation_controls","activation_controls.py"]])
      productionBody(F[key],byName[name].after,name);
    productionBody(input.workflow,byName["native-workflow"].after,"native workflow");
    need(same(N.source_contract,M.source_contract)&&same(N.source_checker,M.source_checker),"native exact SOURCE producer bindings");
    need(same(N.candidate_source,M.source)&&same(F.candidate_source,M.source),"one full new source identity");
    need(same(triple(N.single_mutbuf_component),triple(S.authored_component)),"private repair distinct from unchanged MSE math ancestry");
    need(same(N.MSE_component,PN.MSE_component)&&same(N.MSE_reductions_profile,PN.MSE_reductions_profile),"mean none sum mathematical ancestry unchanged");
    for(const name of ["tools","regression_population","original_source_object_stack_limits","strict_external_call_limit","owners_probe","reference_inputs"])
      need(same(N[name],PN[name]),"unchanged original native predicate "+name);
    need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.native_qualification===null&&N.actual_native_image===null,"new source template grants no qualification");
    need(same(S.complete_inverse_layers.current_to3997,{replacements:2,additions:0,exact_edits:22,unchanged_body_moves:0}),"complete narrow current inverse");
    need(M.complete_counts.core_functions===3997&&M.complete_counts.native_definitions===4025&&M.complete_counts.objects===64&&M.complete_counts.changed_units===1&&M.complete_counts.whole_unchanged_units===63,"fixed new population and unit boundary");
    need(M.complete_counts.external_calls===32397&&M.qualification_only_counts.external_calls===32404&&N.strict_external_call_limit===32768,"main and probe strict unchanged external cap");
    need(same(F.native_template,M.native_contract)&&same(F.source_contract,M.source_contract)&&same(F.source_checker,M.source_checker)&&same(F.consumer_checker,M.consumer_checker),"configuration actual consumer identity closure");
    for(const name of ["native_tools","repository_sources","runtime_stack_inputs","fresh_phases","outer_supervisor_seconds","original_bootstrap_phase_seconds","original_tool_process_seconds","allowed_refs"])
      need(same(F[name],PF[name]),"fresh original toolchain unchanged "+name);
    for(const [name,pin] of Object.entries(F.runtime_builder_sources))
      need(same(triple(pin),triple(PF.runtime_builder_sources[name])),"complete runtime builder alias "+name);
    need(F.unit49_diagnostic.blob_sha==="8d8e40a9cec495fd23586a92e42909025f45d2d2"&&F.unit49_diagnostic_grants_full_image_qualification===false,"exact independently reviewed unit49 diagnostic only");
    const controller=byName["activate_source.py"].after;
    need(controller.includes('ACTIVE_FIELDS = ("native_execution_enabled", "actual_source_qualification", "status")'),"exact three active fields");
    need(controller.includes('SOURCE_STATUS = "'+M.interfaces.SOURCE.status+'"')&&controller.includes('schema="'+M.interfaces.build.source_qualification_schema+'"'),"actual source and build qualification schema match");
    need(controller.includes('returned is None and C.encode(value) == raw')&&controller.includes('validated = checker.validate_complete_source_report(value, source, binder)'),"None original return and complete finally report required");
    need(controller.includes('returned = build.source_admission(spec, scope / "prepared-source", inputs)')&&controller.includes('type(returned) is dict and returned == qualification'),"original source admission returns exact qualification dict");
    need(controller.includes('"build/unified3997-loan-native/"')&&!controller.includes('"build/unified3997-native/"'),"new one-use actual run scope");
    need(byName["activation_controls.py"].after.includes('len(rows) == 25'),"original25 future activation controls retained");
    const compiled=["source_checker","lineage","lineage_controls","typed_calls","consumer_checker"].map(k=>M[k]);
    compiled.push(...Object.entries(M.native_files).filter(([n])=>n.endsWith(".py")).map(([,p])=>p),
      ...["controller","activation_controller","activation_controls"].map(k=>F[k]),
      ...Object.entries(F.runtime_builder_sources).filter(([n])=>n.endsWith(".py")).map(([,p])=>p),F.unit49_diagnostic);
    need(compiled.length===23&&new Set(compiled.map(p=>p.path)).size===23,"exact23 whole source compile inputs");
    const wf=byName["native-workflow"].after,lines=wf.split("\n"),names=lines.filter(s=>s.startsWith("      - name:")).map(s=>s.slice(14)),runs=[];
    need(wf.startsWith("name: "+F.workflow_name+"\n")&&wf.includes("ref: ${{ github.sha }}"),"workflow exact same commit and controller name");
    need(names.length===14&&names[9]==="Build and verify fresh runtime tools under the original supervisor"&&names[10]==="Compile the exact repaired unit49 before the complete cold-image gate"&&names[11]==="Execute both cold images and every original low-level native and reference predicate","three tools then diagnostic then complete original gate");
    need(wf.includes('--repository "$GITHUB_WORKSPACE"')&&wf.includes('--output "$MSE3997_SCOPE/unit49-compile"'),"diagnostic active repository and distinct output");
    need(wf.includes(F.unit49_diagnostic.sha256+"  "+F.unit49_diagnostic.path),"complete diagnostic SOURCE pin checked");
    for(let i=0;i<lines.length;i++)if(lines[i]==="        run: |") {
      let j=i+1,body=[];
      while(j<lines.length&&(lines[j].startsWith("          ")||lines[j]==="")) {body.push(lines[j].startsWith("          ")?lines[j].slice(10):"");j++;}
      const text=body.join("\n");need(text.length<=21000,"run scalar bound at "+(i+2));
      const pending=[];
      for(const line of body) {const m=line.match(/<<'([A-Z_]+)'/);if(m)pending.push(m[1]);if(pending.length&&line===pending[0])pending.shift();}
      need(pending.length===0,"complete literal heredoc at "+(i+2));
      runs.push({start_line:i+2,characters:text.length});
    }
    need(runs.length===11,"eleven complete run scalars");
    need(lines.filter(s=>s.trim()==="PY").every(s=>s==="          PY"),"exact ten-space Python heredoc terminators");
    need(wf.includes('("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")')&&!wf.includes("source.stat() == before"),"atime excluded from read stability");
    need(wf.includes("if: failure()")&&wf.includes("if: always()")&&wf.includes("include-hidden-files: true")&&wf.includes("cancel-in-progress: false"),"complete failure diagnostics and unconditional artifact preservation");
    return {schema:"heptatorch.mse3997.single-mutbuf-finite-interface-review.v1",
      status:"PASS_FINITE_SOURCE_INTERFACE_AND_COMPLETE_INVERSES_ONLY",checks:checks.length,complete_checks:checks,
      complete_input_callbacks:reads,production_paths:roster.rows.length,
      literal_derivations:texts.map(r=>({role:r.name,complete_before:U.identity(r.before),complete_after:U.identity(r.after),edits:r.edits,whole_forward:true,whole_inverse:true})),
      JSON_derivations:contracts.rows.map(r=>({role:r.role,changed_fields:r.changed_fields.length,whole_forward:true,whole_inverse:true})),
      complete_compile_inputs:compiled,workflow:input.workflow,step_names:names,run_scalars:runs,
      original_graph_not_reexecuted:true,CPython_controls_generated_not_executed:25,
      actual_CPython:false,actual_bash:false,actual_compiler:false,actual_native:false,actual_Torch:false,
      old_image_qualification_transferred:false};
  }
  return {run};
}
