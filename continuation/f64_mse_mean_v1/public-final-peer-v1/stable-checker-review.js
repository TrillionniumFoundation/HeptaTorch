async function reviewStablePublic3991(U, input, read) {
  const checks = [], reads = [], raw = {};
  function need(ok, label, detail) {
    const row={label,passed:!!ok};
    if(detail!==undefined)row.detail=detail;
    checks.push(row);
    if(!ok){const e=new Error(label);e.complete_peer_checks=checks;throw e;}
  }
  const identity = x => U.identity(x);
  const equalPin=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  const entries=Object.entries(input.sources);
  const got=await Promise.allSettled(entries.map(async([role,pin])=>{
    const text=await read(pin,role);const actual=identity(text);
    return {role,pin,text,actual};
  }));
  for(let n=0;n<got.length;n++){
    const row=got[n];
    if(row.status!=="fulfilled"){const e=new Error("complete source callback failed: "+entries[n][0]);e.complete_source_callback_error=row.reason;throw e;}
    const v=row.value;need(equalPin(v.actual,v.pin),"complete SOURCE identity: "+v.role);
    raw[v.role]=v.text;reads.push({role:v.role,pin:v.pin,actual:v.actual});
  }
  function fn(text,name) {
    const begin=text.indexOf("def "+name+"(");
    need(begin>=0 && text.indexOf("def "+name+"(",begin+4)<0,"one complete SOURCE definition: "+name);
    const end=text.indexOf("\ndef ",begin+4);
    return text.slice(begin,end<0?text.length:end+1);
  }
  function inverse(label,before,after,edits,bpin,apin,actual) {
    need(equalPin(identity(before),bpin)&&equalPin(identity(after),apin),
      label+": full before/after identity");
    let value=before;
    for(const e of edits){
      need(value.slice(e.offset,e.offset+e.before.length)===e.before,label+": forward literal "+e.ordinal);
      value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);
    }
    need(value===after&&value===actual,label+": whole current afterimage");
    for(const e of [...edits].reverse()){
      need(value.slice(e.offset,e.offset+e.after.length)===e.after,label+": inverse literal "+e.ordinal);
      value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);
    }
    need(value===before,label+": whole original restored");
    return {label,before:bpin,after:apin,edits:edits.length,whole_forward_equal:true,whole_inverse_equal:true};
  }
  const change=JSON.parse(raw.checker_inverse);
  need(change.complete_edits.length===25,"public checker has exactly the 25 declared edits");
  const inverses=[inverse("public checker",change.before.complete_utf8,change.after.complete_utf8,
    change.complete_edits,change.before,change.after,raw.checker)];
  const main=fn(raw.checker,"check"),mse=fn(raw.checker,"mse_source_controls");
  const historical=fn(raw.checker,"historical_read"),newDerived=fn(raw.checker,"new_derivations");
  need(raw.checker.includes('def check(args):')&&raw.checker.includes("result=check(args)"),
    "actual CLI invokes existing check(args), not an absent run entry");
  need(raw.checker.includes('5d7de06c99f9aab6705eb4f9bd691bb0a335b721977fa4c7f26997200b2b7d3d')
    &&identity(raw.common).sha256==="5d7de06c99f9aab6705eb4f9bd691bb0a335b721977fa4c7f26997200b2b7d3d",
    "exact complete common module before all public SOURCE loading");
  need(main.includes('compile(raw,str(C.relative(ROOT,path)),"exec",dont_inherit=True,optimize=0)'),
    "future SOURCE entry compiles complete production and basis Python; peer itself does not compile");
  const callbacks=[
    {role:"adapter_controls",call:'module("adapter_controls").run(runtime_path)',signature:"def run(candidate_path):",resultKey:"count",declared:27},
    {role:"reader_controls",call:'module("mse_reader_controls").run(data("mse_reader"),population)',signature:"def run(reader_raw,population):",resultKey:"model_cases",declared:22},
    {role:"reference_profile_controls",call:'module("reference_profile_controls").run(\n        data("historical_reference_profile"),data("reference_profile"))',signature:"def run(before_raw,after_raw):",resultKey:"model_cases",declared:14},
    {role:"refusal_controls",call:'module("refusal_controls").run(\n        data("native_observer"),data("wire_reader"),data("original_reader"))',signature:"def run(observer_raw,wire_raw,original_reader_raw):",resultKey:"cases",declared:23}
  ];
  for(const c of callbacks){
    need(mse.includes(c.call)&&raw[c.role].includes(c.signature),"exact caller and full callee signature: "+c.role);
    need(new RegExp(c.resultKey+"\\s*=").test(raw[c.role])&&/actual_native\s*=\s*False/.test(raw[c.role])
      &&/actual_Torch\s*=\s*False/.test(raw[c.role]),"matching result fields and explicit NON_NATIVE flags: "+c.role);
  }
  need(mse.includes('adapter["count"]==27')&&mse.includes('reader["model_cases"]==22')
    &&mse.includes('profile["model_cases"]==14')&&mse.includes('refusal["cases"]==23')
    &&mse.includes('refusal["actual_complete_Owner_parser"] is False'),
    "mandatory exact four control censuses; synthetic Saved frames never count as complete Owner execution");
  need(raw.adapter_controls.includes('scope = {"_MSE_FUNCTION_COMPONENT": COMPONENT}')
    &&raw.adapter_controls.includes('ast.Module(body=[method], type_ignores=[])')
    &&raw.adapter_controls.includes('scope["mse_loss"]'),
    "adapter controls extract actual mse_loss method and explicitly provide declared fake Owner/constants");
  need(raw.runtime.includes('_MSE_FUNCTION_COMPONENT = {"bytes":398547,"sha256":"d506948261851dc2a42da14720c21f6ff93ac35f17f7cd4baac1cff7fd9d7a61"}')
    &&JSON.parse(raw.source_spec).f64_mse_mean.function_component.sha256==="d506948261851dc2a42da14720c21f6ff93ac35f17f7cd4baac1cff7fd9d7a61",
    "stable Runtime and source-spec component declarations agree; final contract overlay remains pending");
  need(raw.reader_controls.includes('compare=scope["compare_mse_observations"]')
    &&raw.mse_reader.includes("def compare_mse_observations(reference, cold_a, cold_b, exact_binding):")
    &&raw.reader_controls.includes('exec(compile(reader_raw,'),
    "22 observation controls call the actual full numeric reader using declared synthetic observations");
  need(raw.reference_profile_controls.includes('return scope["collect_profiled_reference"]')
    &&raw.historical_reference_profile.includes("def collect_profiled_reference(")
    &&raw.reference_profile.includes("def collect_profiled_reference("),
    "14 profile controls use both actual old/new wrappers");
  need(raw.reference_profile_controls.includes('trial("old-wrapper-rejects-original-custody-avx2"')
    &&raw.reference_profile_controls.includes('trial("new-wrapper-accepts-exact-original-custody-avx2"')
    &&raw.reference_profile.includes('os.environ.get("ATEN_CPU_CAPABILITY") != "avx2"'),
    "historical reference-wrapper refusal retained; exact new avx2 path separately tested in future CPython");
  need(raw.refusal_controls.includes('function(wire_raw,"_bind_saved_failures")')
    &&raw.refusal_controls.includes('function(original_reader_raw,"bind_expected_native_error")')
    &&raw.wire_reader.includes("def _bind_saved_failures(C, original, complete, owners):")
    &&raw.original_reader.includes("def bind_expected_native_error("),
    "23 Saved controls call actual revised frame binder and complete original refusal binder");
  need(raw.refusal_controls.includes('function(observer_raw,"_error",dict(traceback=traceback))')
    &&raw.native_observer.includes("def _error(")
    &&raw.refusal_controls.includes('node.name=="_single"'),
    "actual observer classifier and error function are extracted; no invented status reader");
  need(historical.includes('saved=spec["historical_complete_sources"][path]')
    &&historical.includes('("blob_sha","bytes","sha256")')
    &&historical.includes('return inputs.read(C.relative(ROOT,saved["path"]),saved)'),
    "historical derivations read exact immutable aliases, never silently substitute current paths");
  need(raw.checker.includes('C.need(set(spec["historical_complete_sources"])==\n        {row["path"] for row in ledger["rows"] if row["current"]} |\n        {row["path"] for row in ledger["unchanged_complete_files"]}')
    &&newDerived.includes('inputs.read(C.relative(ROOT,row["path"]),row["after"])'),
    "old historical map must be exact; new current afterimages are still bound at current paths");
  need(main.includes('cumsum_controls.check(package("tensors.py").decode("utf-8"))')
    &&main.includes('training_readback.py')&&main.includes('training_reader_controls.py'),
    "original cumsum/public135 SOURCE controls remain distinct from new MSE readers");
  need(main.includes('return report')&&main.includes('report["complete_inputs"]=inputs.rows')
    &&main.includes('C.write(output/"source.json",report)')
    &&main.includes('primary.add_note('),
    "complete SOURCE result and input custody persisted in finally without replacing primary exception");
  const receipt=JSON.parse(raw.receipt_inverse);
  need(receipt.outputs.length===2,"exact two receipt derivation records");
  for(const row of receipt.outputs)inverses.push(inverse("receipt "+row.role,row.complete_before,
    row.complete_after,row.complete_edits,row.before,row.after,
    raw[row.role==="exporter"?"receipt_export":"receipt_controls"]));
  need(receipt.outputs[0].complete_edits.length===3&&receipt.outputs[1].complete_edits.length===2,
    "only three exporter and two control edits");
  const context=fn(raw.receipt_export,"context"),snapshot=fn(raw.receipt_export,"snapshot"),
    exporter=fn(raw.receipt_export,"export_snapshot"),entry=fn(raw.receipt_export,"main"),
    newControls=fn(raw.receipt_controls,"mse_scope_controls");
  need(raw.receipt_export.includes('"training3991msejoint": ("hia-public-training3991-mse-native.yml", "hia-training3991-mse-source")'),
    "new receipt kind binds exactly the new workflow and artifact prefix");
  need(exporter.includes('(ctx["source_kind"] in ("training3963joint", "training3991msejoint"))')
    &&entry.includes('report_mode=ctx["source_kind"] in ("training3963joint", "training3991msejoint")'),
    "report mode selected consistently by caller and exporter for exactly the two report kinds");
  for(const token of ["MAX_FILE_BYTES = 16 * 1024 * 1024","MAX_TREE_BYTES = 256 * 1024 * 1024",
    "CHUNK_BYTES = 491520","MAX_BLOB_BYTES = 675000","MAX_HTTP_BYTES = 1000000"])
    need(raw.receipt_export.includes(token),"unchanged receipt hard limit: "+token);
  need(context.includes('EXACT_SOURCE_WORKFLOW')&&context.includes('ARTIFACT_URL')
    &&context.includes('SOURCE_JOB_OUTCOME')&&context.includes('artifact_archive_bytes_independently_hashed_by_exporter'),
    "exact trusted workflow/artifact provenance and no artifact-digest computation claim");
  need(newControls.includes('E.context(kind, wrong)')&&newControls.includes('E.context("training3963joint", env)')
    &&newControls.includes('E.snapshot(root, report_mode=True)')
    &&newControls.includes('E.export_snapshot(snap, ctx, git, out)')
    &&newControls.includes('NETWORK_CALLS == 0'),
    "new receipt controls use actual entry functions with explicit fake Git and cross-kind refusals");
  need(raw.receipt_controls.includes("    report_budget_controls()\n    mse_scope_controls()\n")
    &&raw.receipt_controls.includes('actual_Git_API_calls=0')&&raw.receipt_controls.includes('actual_refs_written=0'),
    "all prior controls run first; new controls add no real Git, refs or native acceptance");
  return {schema:"heptatorch.public3991.stable-source-interface-peer.v1",
    status:"PASS_FINITE_SOURCE_REVIEW_FINAL_BINDINGS_PENDING",
    qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,
      actual_Git_receipt_export:false,actual_ref_write:false,full_HIA_graph_replayed:false,
      future_Python_controls_executed:false,installable:false,final_contract_admitted:false},
    checks:checks.length,complete_checks:checks,complete_source_reads:reads,
    complete_derivation_summary:inverses,actual_callback_interfaces:callbacks,
    complete_reviewed_new_functions:{mse_source_controls:mse,historical_read:historical,
      new_derivations:newDerived,receipt_scope_controls:newControls},
    findings:[],pending:input.pending,
    limits:"Only exact source callback/identity/inverse and new receipt scope were reviewed. The four declared 27/22/14/23 CPython control suites have not run in this review."};
}
