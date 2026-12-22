"use strict";
/* Source-only literal construction. H.identity is ordinary whole-file identity verification. */
function deriveF64MeanDriver(I, B, H) {
  const checks = [];
  function need(ok, name) {
    if (!ok) throw new Error(name);
    checks.push({name, passed:true});
  }
  function same(a,b) {
    return a.bytes===b.bytes && a.sha256===b.sha256 && a.blob_sha===b.blob_sha;
  }
  function whole(pin) {
    const raw=B[pin.blob_sha];
    need(typeof raw==="string", "complete input present "+pin.path);
    need(same(H.identity(raw),pin), "whole input three identities "+pin.path);
    return raw;
  }
  function definition(raw,name) {
    const entries=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)];
    const found=entries.filter(m=>m[1]===name);
    need(found.length===1,"unique full definition "+name);
    const at=entries.indexOf(found[0]);
    return raw.slice(found[0].index,at+1<entries.length?entries[at+1].index:raw.length);
  }
  need(I.schema==="heptatorch.f64.mean-noad.complete-driver-construction-input.v1",
       "fixed complete construction input schema");
  need(I.edits.length===37 && I.preserve_whole_definitions.length===15,
       "37 literal edits and15 original full definitions");
  const before=whole(I.before);
  const dependencies={};
  for(const [role,pin] of Object.entries(I.dependencies)) dependencies[role]=whole(pin);
  const plan=JSON.parse(dependencies.case_plan);
  need(plan.paired_case_count===36 && plan.native_only_case_count===12
       && plan.empty_owner_proofs_per_native===1,
       "fixed actual36/12/1 plan");
  need(dependencies.suite.includes('def run_suite(api, plan):')
       && dependencies.suite.includes('def compare_paired(native_report, torch_report, plan):'),
       "unchanged actual suite callable interfaces");
  need(dependencies.api_extension.includes('def native_api_class(base):')
       && dependencies.api_extension.includes('def torch_api_class(base):'),
       "actual small API extension interfaces");
  need(dependencies.native_adapter.includes('len(self.empty_checks) == 1')
       && dependencies.native_adapter.includes('def verify_after_close(self):'),
       "unchanged original NativeAPI one final empty proof");
  let current=before;
  need(/^[\x00-\x7f]*$/.test(before),"ASCII byte offsets for original driver");
  for(const [index,e] of I.edits.entries()) {
    need(Number.isSafeInteger(e.offset) && e.offset>=0
         && typeof e.before==="string" && e.before.length>0
         && typeof e.after==="string" && /^[\x00-\x7f]*$/.test(e.before+e.after)
         && current.slice(e.offset,e.offset+e.before.length)===e.before,
         "exact ordered forward edit "+index+" "+e.label);
    current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
  }
  need(same(H.identity(current),I.after),"whole constructed driver identity");
  const after=current;
  for(let index=I.edits.length-1;index>=0;index--) {
    const e=I.edits[index];
    need(current.slice(e.offset,e.offset+e.after.length)===e.after,
         "exact ordered inverse edit "+index+" "+e.label);
    current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
  }
  need(current===before && same(H.identity(current),I.before),
       "complete original driver restored byte for byte");
  const preserved=I.preserve_whole_definitions.map(name=>{
    const original=definition(before,name),candidate=definition(after,name);
    need(original===candidate,"whole original helper/class unchanged "+name);
    return {name,identity:H.identity(original),unchanged:true};
  });
  const constants=I.preserve_constants.map(name=>{
    const pattern=new RegExp("^"+name+"=.*$","m");
    const a=before.match(pattern),b=after.match(pattern);
    need(a!==null && b!==null && a[0]===b[0],"complete original constant "+name);
    return {name,identity:H.identity(a[0]),unchanged:true};
  });
  need(before.includes(I.original_native_audit) && after.includes(I.original_native_audit),
       "complete original native terminal/journal/physical custody block retained");
  need(after.includes('original_Prepared_SOURCE_controls"]=13')
       && after.includes('controlled_process_fixtures=32')
       && after.includes('actual_supervised_smoke_processes"]=1'),
       "original13 Prepared,32 controlled boundary and one real smoke process");
  need(after.includes('native-adapter/suite-progress.json')
       && after.includes('complete_available_outputs')
       && after.indexOf('row["complete_available_outputs"]=preserve_child_outputs(')
         <after.indexOf('row["complete_streams"]=verify_process('),
       "complete failed outputs precede process exit validation");
  need(after.includes('comparison_fact=base.write(out/("comparison-"+side+".json"),compared)')
       && after.indexOf('comparison_fact=base.write(out/("comparison-"+side+".json"),compared)')
         <after.indexOf('need(all(row["equal"] for row in report["complete_comparisons"])'),
       "all actual comparison returns persist before final strict verdict");
  need(after.includes('actual_native_only_controls"]=24')
       && after.includes('complete_original_empty_Owner_proofs"]=2')
       && after.includes('len(report["complete_comparisons"])==72'),
       "actual two-cold36/12/1 aggregate contract");
  need(after.includes('rows={p["path"]:p for p in I["files"]}')
       && after.includes('len(rows)==len(I["files"])')
       && !after.includes('len(I["files"])==118'),
       "all exact fixed inputs without guessed total population");
  return {
    schema:"heptatorch.f64.mean-noad.complete-driver-forward-inverse.v1",
    status:"PASS_COMPLETE_LITERAL_SOURCE_CONSTRUCTION_ONLY",
    before:{pin:I.before,source:before},
    after:{pin:I.after,source:after},
    complete_restored:{pin:I.before,source:current},
    complete_ordered_edits:I.edits,
    dependencies:I.dependencies,
    unchanged_definitions:preserved,
    unchanged_constants:constants,
    original_native_audit:{identity:H.identity(I.original_native_audit),source:I.original_native_audit},
    complete_checks:checks,check_count:checks.length,
    actual_Hosted_JavaScript_literal_replay:true,
    actual_CPython:false,actual_HIA_compilation:false,actual_native:false,actual_Torch:false,
    reference_environment_changed:false,
    full_F64_mean_equivalence_claimed:false
  };
}
