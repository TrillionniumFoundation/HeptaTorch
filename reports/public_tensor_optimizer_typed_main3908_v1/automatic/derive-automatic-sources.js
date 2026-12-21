"use strict";
function deriveTypedAutomaticSources(I,U,G){
 const output={},rows=[],checks=[];
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function need(v,m){if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});}
 function derive(role,path,mutate){
  const p=I.parents[role],before=p.raw;
  need(typeof before==="string"&&["blob_sha","bytes","sha256"].every(k=>id(before)[k]===p.pin[k]),"whole parent "+role);
  let raw=before;const edits=[];
  function edit(label,a,b,count=1){let n=0,at=0;while((at=raw.indexOf(a,at))>=0){edits.push({ordinal:edits.length,label,offset:at,before:a,after:b});raw=raw.slice(0,at)+b+raw.slice(at+a.length);at+=b.length;n++;}need(n===count,"exact "+role+" "+label);}
  function all(label,a,b){const n=raw.split(a).length-1;if(n)edit(label,a,b,n);}
  mutate(edit,all,()=>raw);
  let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+role+"/"+e.ordinal);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===before,"whole inverse "+role);output[role]=raw;rows.push({role,path,before:{...p.pin,complete_utf8:before},after:{...id(raw),complete_utf8:raw},complete_edits:edits});return raw;
 }
 const exportPath="tools/ci/source_receipts_v3",root="tools/current_runtime/main3908_optimizer_typed_activation_v1";
 derive("exporter",exportPath+"/export.py",(edit)=>{
  edit("one exact typed workflow/artifact allowlist addition",
   '    "optimizer3924joint": ("hia-public-optimizer3924-native.yml", "hia-optimizer3924-source"),',
   '    "optimizer3924joint": ("hia-public-optimizer3924-native.yml", "hia-optimizer3924-source"),\n    "optimizer3924typedjoint": ("hia-public-optimizer3924-typed-native.yml", "hia-optimizer3924-typed-source"),');
 });
 derive("exporter_controls",exportPath+"/controls.py",()=>{});
 derive("receipt_workflow",exportPath+"/workflow.js",(edit,all)=>{
  edit("one exact typed receipt transformer kind",
   '    optimizer3924joint:{workflow:".github/workflows/hia-public-optimizer3924-native.yml",artifact:"hia-optimizer3924-source"}',
   '    optimizer3924joint:{workflow:".github/workflows/hia-public-optimizer3924-native.yml",artifact:"hia-optimizer3924-source"},\n    optimizer3924typedjoint:{workflow:".github/workflows/hia-public-optimizer3924-typed-native.yml",artifact:"hia-optimizer3924-typed-source"}');
  all("independent exporter namespace","source_receipts_v2","source_receipts_v3");
  edit("only two exact joint kinds",'const joint=configuration.kind==="optimizer3924joint";','const joint=["optimizer3924joint","optimizer3924typedjoint"].includes(configuration.kind);');
 });
 function names(all){
  all("separate typed schema","heptatorch.optimizer3924.","heptatorch.optimizer3924.typed-state.");
  all("typed activation namespace","main3908_optimizer_activation_v1","main3908_optimizer_typed_activation_v1");
  all("exact typed workflow","hia-public-optimizer3924-native.yml","hia-public-optimizer3924-typed-native.yml");
  all("exact typed receipt kind","optimizer3924joint","optimizer3924typedjoint");
 }
 derive("common",root+"/common.py",(edit,all)=>{
  names(all);all("source exporter namespace","source_receipts_v2","source_receipts_v3");
  edit("whole derived exporter hash",I.parents.exporter.pin.sha256,id(output.exporter).sha256);
  const py=o=>'{"bytes": '+o.bytes+', "sha256": "'+o.sha256+'"}';
  edit("own typed source bytes",py(I.old_source),py(I.source));
 });
 const oldCommon=I.parents.common.pin.sha256,newCommon=id(output.common).sha256;
 derive("reports",root+"/reports.py",(edit,all)=>{
  names(all);all("own derived activation common",oldCommon,newCommon);
  all("typed native SOURCE materialization","main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1");
  edit("all three additional typed SOURCE inputs",
   '                source["complete_plan_manifest"], source["complete_original_state_functions"]):',
   '                source["complete_plan_manifest"], source["complete_original_state_functions"],\n                source["complete_reused_adam27"], source["complete_typed_state_body"],\n                source["official_Torch_policy"]):');
  all("exact typed HIA schema","heptatorch.optimizer3924.typed-state.actual-python-source.v1","heptatorch.optimizer3924.typed-state-actual-python-source.v1");
  all("complete calls","43728","43729");all("external calls","32638","32639");
  all("exact typed public status","PASS_COMPLETE_OWN3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY","PASS_COMPLETE_TYPED3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY");
 });
 derive("entry",root+"/activate.py",(edit,all)=>{names(all);all("whole derived common",oldCommon,newCommon);});
 derive("controls",root+"/controls.py",(edit,all)=>{
  names(all);all("whole derived common",oldCommon,newCommon);
  all("typed public source status","PASS_COMPLETE_OWN3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY","PASS_COMPLETE_TYPED3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY");
  all("typed reference source status","PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE","PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_FIXED_REFERENCE");
  edit("original interface for archived15 reproducer",
   '    interface = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))\n    root = output / "synthetic-reference"',
   '    interface = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))\n    original_interface = C.decode(C.source_file(spec["dependencies"]["original_interface_contract"]))\n    C.need(len(interface["shared_scenarios"]) == 30 and len(original_interface["shared_scenarios"]) == 15\n           and interface["shared_scenarios"][:15] == original_interface["shared_scenarios"],\n           "EXACT_ORIGINAL15_AND_TYPED30_REFERENCE_POPULATIONS")\n    root = output / "synthetic-reference"');
  edit("exact selected actual guard text",'    def selected(source):','    def selected(source, message):');
  edit("actual guard selection parameter",'and contains(node, "all15 exact-reference training/state cases actually completed")]','and contains(node, message)]');
  edit("separate original and typed guards",
   '    original, old_ast = selected(old)\n    repaired, new_ast = selected(new)',
   '    original, old_ast = selected(old, "all15 exact-reference training/state cases actually completed")\n    repaired, new_ast = selected(new, "all30 exact-reference training/state cases actually completed")');
  edit("explicit invocation contract",'    def invoke(code, value):','    def invoke(code, value, selected_interface=interface):');
  edit("original or typed complete interface",'"spec": interface, "child": root}','"spec": selected_interface, "child": root}');
  edit("archived first15 missing-output reproducer",
   '    truncated = clone(reference); truncated["case_outputs"] = []\n    S.check("original-empty-zip-reproducer", invoke(original, truncated))',
   '    truncated = clone(reference); truncated["case_outputs"] = []\n    truncated["cases"] = truncated["cases"][:15]\n    truncated["status"] = "PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE"\n    S.check("original-empty-zip-reproducer", invoke(original, truncated, original_interface))');
  all("complete30 repaired case label","repaired-all15-complete-original-facts","repaired-all30-complete-original-facts");
 });
 need(output.exporter_controls===I.parents.exporter_controls.raw,"all original exporter controls whole and all allowlisted kinds dynamically checked");
 need(output.entry.includes('exact_artifact_population(snap, spec)')&&output.entry.includes('len(expected) == 73'),"complete73 reports retained");
 return {schema:"heptatorch.optimizer3924.typed-state.automatic-source-derivation.v1",output,rows,complete_checks:checks,checks:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,no_refs_written:true};
}
