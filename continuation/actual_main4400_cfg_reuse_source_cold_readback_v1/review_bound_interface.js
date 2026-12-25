"use strict";
return async function reviewFixedMain4400BoundInterface(IO,H) {
  const D_PIN = {"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/complete-bound-source-derivation.json","blob_sha":"626e66dc32f85b596cbdfd2ac9975f1aa9ad5287","bytes":49050,"sha256":"8447045fc0a0371b24d27ab0ff8592942e0aceaa3da077920688910cb717e38a"};

  let checks = 0;
  const inventory = new Map(), bodies = new Map();
  function need(v,m) { checks++; if (!v) throw Error("main4400-static-binding: "+m); }
  function same(a,b) {
    if (a===b) return true;
    if (!a || !b || typeof a!=="object" || typeof b!=="object" ||
        Array.isArray(a)!==Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
  }
  function equal(a,b,m) { need(same(a,b),m); }
  async function whole(pin) {
    need(pin && typeof pin.path==="string" && /^[0-9a-f]{40}$/.test(pin.blob_sha) &&
      /^[0-9a-f]{64}$/.test(pin.sha256) && Number.isSafeInteger(pin.bytes) &&
      pin.bytes>=0,"complete pin");
    const key=pin.path+":"+pin.blob_sha;
    if (bodies.has(key)) return bodies.get(key);
    const raw=await IO.read(pin);
    need(typeof raw==="string","whole UTF8");
    const id=H.identity(raw);
    equal(id,{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},"complete three identities");
    inventory.set(key,pin); bodies.set(key,raw);
    return raw;
  }
  const D=JSON.parse(await whole(D_PIN));
  const r=await whole(D.program),before=await whole(D.before.reader);
  const ir=await whole(D.input),I=JSON.parse(ir);
  const oldir=await whole(D.before.input),oldI=JSON.parse(oldir);
  const entry=await whole(D.entry);
  need(D.capture===null&&D.qualification.reader_executed===false &&
    D.code_interface.new_actual_reader_calls===0,"preparation only");
  equal(H.identity(r),D.explicit_identical_body_alias.from &&
    {blob_sha:D.explicit_identical_body_alias.from.blob_sha,
     bytes:D.explicit_identical_body_alias.from.bytes,
     sha256:D.explicit_identical_body_alias.from.sha256},"explicit existing draft body alias");
  let f=before,b=r;
  need(D.complete_reader_literal_edits.length===9,"nine complete source literals");
  for(const e of D.complete_reader_literal_edits) {
    need(f.split(e.before).length===2,"unique forward source literal");
    f=f.replace(e.before,e.after);
  }
  for(const e of D.complete_reader_literal_edits.slice().reverse()) {
    need(b.split(e.after).length===2,"unique inverse source literal");
    b=b.replace(e.after,e.before);
  }
  need(f===r && b===before,"complete file forward and inverse");
  const front=JSON.parse(JSON.stringify(oldI)),back=JSON.parse(JSON.stringify(I));
  need(D.input_field_operations.length===18,"eighteen complete input fields");
  for(const e of D.input_field_operations) {
    equal(Object.prototype.hasOwnProperty.call(oldI,e.key),e.before.present,"old field presence");
    if(e.before.present) equal(oldI[e.key],e.before.value,"whole old field");
    equal(I[e.key],e.after.value,"whole new field");
    front[e.key]=e.after.value;
    if(e.before.present) back[e.key]=e.before.value; else delete back[e.key];
  }
  need(JSON.stringify(front,null,2)+"\n"===ir,"complete input forward");
  need(JSON.stringify(back,null,2)+"\n"===oldir,"complete input inverse");
  for(const k of D.unchanged_input_fields) equal(I[k],oldI[k],"unchanged complete input "+k);
  function helper(raw,name) {
    const re=new RegExp("^  (?:async )?function "+name+"\\(","m"),m=re.exec(raw);
    need(!!m,"helper exists "+name);
    const rest=raw.slice(m.index+1),next=/^  (?:async )?function [A-Za-z_]\w*\(/m.exec(rest);
    return raw.slice(m.index,next?m.index+1+next.index:raw.length);
  }
  for(const name of D.donor_logic_preserved.whole_unchanged_functions)
    need(helper(r,name)===helper(before,name),"whole unchanged original helper "+name);
  need(D.donor_logic_preserved.whole_unchanged_functions.length===11,"eleven original helpers");
  // Parse only. Neither returned function nor actual reader factory is invoked.
  new Function(r+";return createFixedMain4400Readback;");
  new Function(entry);
  equal(I.reader,D.program,"input self program");
  need(entry.includes("const program = "+JSON.stringify(D.program)+";") &&
    entry.includes("const input = "+JSON.stringify(D.input)+";") &&
    entry.includes("const target = "+JSON.stringify(I.target)+";"),"entry fixed literal roles");
  need(entry.indexOf("need(capturePin") < entry.indexOf("await IO.read(program)") &&
    entry.includes('return await reader.read(IO, input, capturePin);'),"capture first and original full return");
  equal(I.target,D.actual_target,"complete target in derivation");
  equal([I.target.run_id,I.target.job_id,I.target.run_attempt,I.target.head_sha],
    [51844703399,160283331687,1,"a7f2ce0678b4d84620dce9fc6a1f9adfb6e80918"],"exact real new target");
  need(I.target.head_sha!==oldI.target.head_sha && I.target.run_id!==oldI.target.run_id &&
    I.target.job_id!==oldI.target.job_id,"no old target reuse");
  need(I.capture===null&&I.actual_execution_claimed===false&&I.binding_complete===true,"capture remains pending");
  need(I.target.repository==="TrillionniumFoundation/HeptaTorch" &&
    I.target.ref==="refs/heads/hia/continuation-20261215" &&
    I.target.job_name==="main4396-source-cold" &&
    I.activation_binding.event==="push" &&
    I.activation_binding.tree_sha==="8282401d2efd20f4a429708708f98bc392afad39","root supplied activation domain");
  const W=JSON.parse(await whole(I.workflow_input));
  const QI=JSON.parse(await whole(I.inspected_interfaces.Q_input));
  const MI=JSON.parse(await whole(I.inspected_interfaces.materializer_input));
  const BI=JSON.parse(await whole(I.batch.input));
  const FI=JSON.parse(await whole(I.source_authorities.input));
  const q=await whole(I.inspected_interfaces.Q);
  const m=await whole(I.inspected_interfaces.materializer);
  const outer=await whole(I.inspected_interfaces.outer);
  const pf=await whole(I.inspected_interfaces.preflight);
  const batch=await whole(I.batch.program);
  const yaml=await whole(I.workflow);
  equal(W.programs.workflow,I.inspected_interfaces.outer,"actual Outer");
  equal(W.programs.preflight,I.inspected_interfaces.preflight,"actual PF");
  equal(W.programs.cold,I.inspected_interfaces.Q,"actual Q");
  equal(W.inputs.cold,I.inspected_interfaces.Q_input,"actual QI");
  equal(QI.program,I.inspected_interfaces.Q,"QI self");
  equal(QI.materializer,I.inspected_interfaces.materializer,"actual M");
  equal(QI.materializer_input,I.inspected_interfaces.materializer_input,"actual MI");
  equal(QI.source_batch_program,I.batch.program,"actual Batch");
  equal(QI.source_batch_input,I.batch.input,"actual Batch input");
  equal(MI.batch,{program:I.batch.program,input:I.batch.input},"M Batch binding");
  equal(BI.program,I.batch.program,"BI self");
  equal(BI.stage_rows.map(x=>x.name),I.batch.stage_order,"all nine stage order");
  need(BI.stage_rows.length===9 && BI.process_seconds===600 && I.batch.seconds_each===600,"original stage cap");
  for(const k of ["program","input","derivation","ready"])
    equal(QI["final_source_"+k],I.source_authorities[k],"complete actual source authority "+k);
  equal(MI.final_source,I.source_authorities,"materializer final source");
  equal(FI.program,I.source_program,"actual SOURCE program");
  equal(FI.source_counts,I.expected_census,"actual SOURCE census");
  equal(I.expected_census,{functions:4400,blocks:44503,instructions:207236,units:64,external_calls:24044},"current4400 census");
  equal(FI.source_runtime,I.source_runtime,"whole SOURCE runtime identity");
  equal(W.source_runtime,I.source_runtime,"W same runtime");
  equal(FI.original14_limits,I.original14_limits,"all fourteen limits");
  equal(QI.limits,I.original14_limits,"Q same limits");
  equal(QI.build_scope,I.build_scope,"whole Q scope");
  equal(W.build_scope,I.build_scope,"whole W scope");
  equal(W.budget,I.budget,"whole W budget");
  equal(QI.budget,I.budget,"whole Q budget");
  equal(W.post_capture,I.post_capture,"original exact decoders");
  equal(W.profile,I.source_profile,"actual source profile");
  equal(MI.profile,I.observing_profile,"actual observing profile");
  need(m.includes('PROFILE = "'+I.observing_profile+'"') &&
    q.includes('and admission["profile"] == "'+I.observing_profile+'"') &&
    outer.includes('and admission["profile"] == "'+I.observing_profile+'"'),"repaired actual profiles");
  for(const pin of [I.inspected_interfaces.Q,I.inspected_interfaces.Q_input,
    I.inspected_interfaces.outer,I.inspected_interfaces.preflight,
    I.inspected_interfaces.materializer,I.inspected_interfaces.materializer_input,
    I.batch.program,I.batch.input,I.batch.cfg_lexical_reuse,I.batch.pool_dominators_reuse,
    ...Object.values(I.source_authorities)])
    need(W.files.some(p=>same(p,pin)),"every actual authority in W roster");
  need(batch.includes(I.batch.cfg_lexical_reuse.sha256) &&
    batch.includes(I.batch.pool_dominators_reuse.sha256) &&
    batch.includes("if raw == cfg_raws[1] and context is not None:") &&
    batch.includes("pool_cache.attach(value, raw, lexical_context=context)"),"actual sole loader authority and context boundary");
  need(I.batch.hit_or_miss_counters_exist===false,"no fabricated hit counters");
  need(W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209 &&
    W.required_success_whole_roles.length===25&&W.console_bytes===2097152,"exact536/209/25/twoMiB");
  equal(I.roles_contract,oldI.roles_contract,"original roles contract");
  equal(I.report_limits,oldI.report_limits,"all original report limits");
  equal(I.phases,oldI.phases,"all original sixteen phase caps");
  need(I.phases.length===16&&I.phases.reduce((n,x)=>n+x.seconds,0)===10500,"phase count and sum");
  need(W.file_count===1070&&W.python_count===163&&W.full_file_bytes===134163505,"actual complete W metadata census");
  need(yaml.split("\n")[0]==="name: "+I.target.workflow_name &&
    I.workflow.path===I.target.workflow_path && W.job===I.target.job_name,"actual workflow identity and target");
  need(yaml.split(I.workflow_input.sha256).length-1===3 &&
    yaml.includes("  cancel-in-progress: false\n"),"three real W SHAs and no cancellation");
  const marker="<<'MAIN4396_PREFLIGHT'\n",end="          MAIN4396_PREFLIGHT\n";
  const inline=yaml.slice(yaml.indexOf(marker)+marker.length,yaml.indexOf(end,yaml.indexOf(marker)))
    .split("\n").slice(0,-1).map(line=>line.slice(10)).join("\n")+"\n";
  need(inline===pf,"whole actual PF");
  const codec=await whole(I.post_capture.strict_integer_codec);
  const gzip=await whole(I.post_capture.gzip_decoder);
  const decoder=await whole(I.post_capture.console_decoder);
  need(codec.includes("createStoppedDiagnosticSourceDecoder") &&
    gzip.includes("decodeGzip") && decoder.includes("decoderFactory"),"actual original decoder source APIs");
  need(r.includes('availability = g.kind === "COMPLETE"') &&
    r.includes('g.kind === "INDEX_ONLY"') &&
    r.includes('missing_is_not_automatically_unreached: true') &&
    r.includes('INDEX_ONLY_is_not_body: true') &&
    r.includes('getWhole: role => rawRows.get(role) || binaryRows.get(role) || null') &&
    r.includes('getCompleteColdReport: () => common'),"all original evidence access and absence distinctions");
  const files=Array.from(inventory.values());
  return {
    schema:"heptatorch.fixed-main4400-bound-reader-static-review.v1",
    status:"PASS_COMPLETE_FIXED_TARGET_AND_READER_SOURCE_INTERFACE_REVIEW_ONLY",
    derivation:D_PIN,program:D.program,input:D.input,actual_entry:D.entry,target:I.target,
    assertions:checks,whole_files:files.length,whole_bytes:files.reduce((n,p)=>n+p.bytes,0),
    whole_inventory:files,source_literal_forward_inverse:true,input_field_forward_inverse:true,
    original_helpers_unchanged:11,original_roles:536,original_priorities:209,original_required:25,
    target_binding_complete:true,capture:null,
    actual_entry_invocations:0,actual_reader_factory_invocations:0,actual_reader_invocations:0,
    donor_reader_invocations:0,old_closed_entry_invocations:0,
    SOURCE_Python_native_or_fixture_execution:false,Actions_logs_or_artifacts_GET:false,refs_written:false,
    actual_evidence_or_qualification_granted:false,
    syntax_only:"The new reader and actual entry were JavaScript-syntax compiled but never invoked.",
    boundary:"Static review uses only listed source/metadata. No new capture or original evidence body exists here; its identity and result remain pending.",
    author_relationship:I.author_relationship
  };
}
