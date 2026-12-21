function build3991ActualFailureCore(input, bodies, U, G) {
  const checks=[];
  function need(ok,label){if(!ok)throw Error(label); checks.push(label);}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  for (const [role,pin] of Object.entries(input.inputs)) {
    const raw=bodies[role];
    need(typeof raw==="string" && G(raw,U)===pin.blob_sha
      && same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole input "+role);
  }
  function part(raw,name){
    const token="def "+name+"(",a=raw.indexOf(token);
    need(a>=0&&raw.indexOf(token,a+1)<0,"one complete function "+name);
    const b=raw.indexOf("\ndef ",a+1);
    return raw.slice(a,b<0?raw.length:b);
  }
  function rewrite(path,before,operations){
    let raw=before; const edits=[];
    function edit(label,old,replacement){
      const offset=raw.indexOf(old);
      need(old.length>0&&offset>=0&&raw.indexOf(old,offset+old.length)<0,"unique edit "+label);
      raw=raw.slice(0,offset)+replacement+raw.slice(offset+old.length);
      edits.push({ordinal:edits.length,label,offset,before:old,after:replacement});
    }
    operations(edit,()=>raw);
    let inverse=raw;
    for(const e of edits.slice().reverse()){
      need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse range "+e.label);
      inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
    }
    need(inverse===before,"whole inverse "+path);
    return {path,before:{blob_sha:G(before,U),...U.identity(before),complete_utf8:before},
      after:{blob_sha:G(raw,U),...U.identity(raw),complete_utf8:raw},
      complete_edits:edits,whole_forward_and_inverse:true};
  }
  const parent="public_tensor_training_f64_cumsum_main3908_v1", current="public_tensor_training_f64_mse_main3908_v1";
  const aux=JSON.parse(bodies.aux_derivation);
  const own=part(bodies.reports,"preparation_report");
  need(own.endsWith("    return value\n"),"actual failed return is last and exact");
  const boundary=part(bodies.aux_reports,"public_traceback").split(parent).join(current);
  const boundaryWalker=part(bodies.aux_reports,"public_tracebacks");
  const difference=part(bodies.aux_reports,"public_difference");
  const profile=["mse_profile_traceback","mse_profile_note_suffix","public_mse_profile_tracebacks"]
    .map(n=>part(bodies.fragments,n)).join("\n");
  const rows=[];
  rows.push(rewrite(input.inputs.reports.path,bodies.reports,(edit)=>{
    edit("restore the two-value protocol at both actual callers",own,
      own.slice(0,-"    return value\n".length)+"    return value, normalized\n");
    edit("source-fixed boundary and profile traceback prefixes; original note association",
      "def public_projection(value, spec):\n",
      boundary+"\n"+boundaryWalker+"\n"+profile+"\n"+difference+"\ndef public_projection(value, spec):\n");
    edit("validate all complete inputs before projecting only bound exception structures",
      "    projected = project(value)\n    return projected, bound\n",
      "    projected = public_tracebacks(project(value), prefix, bound)\n"+
      "    projected = public_mse_profile_tracebacks(projected, prefix, bound)\n    return projected, bound\n");
    const a=aux.rows.find(r=>r.path.endsWith("/reports.py")).complete_edits;
    const diagnostic=a.find(e=>e.label==="preserve precise comparison error and tagged structured detail");
    need(!!diagnostic,"exact final auxiliary diagnostic edit");
    edit("same exact source-bound structured comparison diagnosis",diagnostic.before,diagnostic.after);
    edit("precise finite projection description",
      '"only_projection": "seven physical fields and absolute repository prefix; all content fields exact"',
      '"only_projection": "seven physical fields and absolute repository prefix in two fixed boundary traceback prefixes, three fixed MSE profile traceback prefixes and two exactly associated case13 notes; all message tails and other content exact"');
  }));
  rows.push(rewrite(input.inputs.activate.path,bodies.activate,(edit)=>{
    const a=aux.rows.find(r=>r.path.endsWith("/activate.py")).complete_edits;
    need(a.length===1,"one final auxiliary activation boundary");
    edit("only exact bound comparison error; whole reports and primary retention",a[0].before,a[0].after);
  }));
  let traceControls=part(bodies.aux_controls,"traceback_projection_controls")
    .split(parent).join(current).split("training3963_bound_traceback_controls").join("mse3991_bound_traceback_controls")
    .split("PASS_COMPLETE_UNIFIED3963_PUBLIC_SOURCE_INTERFACE_ONLY").join("PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY");
  let archiveControls=part(bodies.aux_controls,"archive_overlap_controls");
  function one(raw,before,after,label) {
    const p=raw.indexOf(before);
    need(p>=0&&raw.indexOf(before,p+before.length)<0,"control derivation "+label);
    return raw.slice(0,p)+after+raw.slice(p+before.length);
  }
  archiveControls=one(archiveControls,"unified3963 sources products","unified3991 MSE sources products","archive marker");
  archiveControls=one(archiveControls,
    '    parent = ".optimizer/tools/'+parent+'"\n',
    '    parents = (".optimizer/tools/'+parent+'",\n'+
    '               ".optimizer/tools/'+current+'")\n',"both complete selected parents");
  archiveControls=one(archiveControls,
    '        parent in names and parent + "/activation" not in names and parent + "/receipts" not in names\n'+
    '        and len(names) == len(set(names)) == 18)',
    '        all(parent in names and parent + "/activation" not in names\n'+
    '            and parent + "/receipts" not in names for parent in parents)\n'+
    '        and len(names) == len(set(names)) == 27)',"all four removed child selections");
  archiveControls=one(archiveControls,
    '    original = {\n'+
    '        parent + "/activation/preserved.bin": b"EXPLICIT_NON_NATIVE_ACTIVATION\\n",\n'+
    '        parent + "/receipts/preserved.bin": b"EXPLICIT_NON_NATIVE_RECEIPTS\\n",\n'+
    '        parent + "/top.bin": b"EXPLICIT_NON_NATIVE_PARENT\\n"}',
    '    original = {parent + suffix: raw for parent in parents for suffix, raw in (\n'+
    '        ("/activation/preserved.bin", b"EXPLICIT_NON_NATIVE_ACTIVATION\\n"),\n'+
    '        ("/receipts/preserved.bin", b"EXPLICIT_NON_NATIVE_RECEIPTS\\n"),\n'+
    '        ("/top.bin", b"EXPLICIT_NON_NATIVE_PARENT\\n"))}',"preserve bytes below both parents");
  archiveControls=one(archiveControls,'["workspace/" + parent])',
    '["workspace/" + parent for parent in parents])',"pack both disjoint parent trees");
  archiveControls=one(archiveControls,
    '    for ordinal, selections in enumerate((\n'+
    '        [parent, parent + "/activation"], [parent + "/receipts", parent], [parent, parent])):',
    '    for ordinal, selections in enumerate([selection for parent in parents for selection in (\n'+
    '        [parent, parent + "/activation"], [parent + "/receipts", parent], [parent, parent])]):',
    "original strict overlap refusal for both parents");
  const diagnosticControls=part(bodies.aux_controls,"comparison_diagnostic_controls");
  const extra=traceControls+"\n"+archiveControls+"\n"+diagnosticControls+"\n"+
    part(bodies.fragments,"mse_profile_projection_controls")+"\n"+
    part(bodies.fragments,"preparation_return_controls")+"\n";
  rows.push(rewrite(input.inputs.controls.path,bodies.controls,(edit)=>{
    edit("actual reader, exact profile notes, strict archive, diagnostic and return boundary controls",
      "def source_descriptor_controls(S, spec):\n",extra+"def source_descriptor_controls(S, spec):\n");
    edit("run finite new controls after all original projection controls",
      "        projection = projection_controls(S, spec)\n",
      "        projection = projection_controls(S, spec)\n"+
      "        traceback_projection = traceback_projection_controls(S, spec)\n"+
      "        profile_projection = mse_profile_projection_controls(S, spec)\n"+
      "        archive_overlap = archive_overlap_controls(S, spec, output)\n"+
      "        comparison_diagnostic = comparison_diagnostic_controls(S, spec)\n"+
      "        preparation_return = preparation_return_controls(S, spec)\n");
    edit("retain complete finite new control results",
      '            "projection_controls": projection, "SOURCE_descriptor_controls": descriptor,\n',
      '            "projection_controls": projection, "SOURCE_descriptor_controls": descriptor,\n'+
      '            "traceback_projection_controls": traceback_projection,\n'+
      '            "MSE_profile_projection_controls": profile_projection,\n'+
      '            "archive_overlap_controls": archive_overlap,\n'+
      '            "comparison_diagnostic_controls": comparison_diagnostic,\n'+
      '            "preparation_return_controls": preparation_return,\n');
  }));
  need(part(rows[0].after.complete_utf8,"hia_report")===part(bodies.reports,"hia_report"),
    "complete strict HIA report reader unchanged");
  need(part(rows[1].after.complete_utf8,"main")===part(bodies.activate,"main"),
    "generic main exception policy unchanged");
  return {schema:"heptatorch.unified3991.actual-failure-core-repair.v1",source_only:true,
    actual_Python:false,actual_native:false,actual_fresh_report_received:false,
    original_failed_run:input.original_failed_run,
    complete_inputs:input.inputs,rows,checks,check_count:checks.length,
    unchanged_scope:["HIA","public Runtime","public contract","source input descriptor",
      "original SOURCE and native predicates","numerical and Owner gates","original control bodies"],
    new_controls_status:"GENERATED_CPYTHON_SOURCE_CONTROLS_NOT_EXECUTED_HERE"};
}