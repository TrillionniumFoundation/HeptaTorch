"use strict";
function deriveTrainingF64CumsumAutomaticWorkflow(beforeRaw,beforePin,fixed,U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),checks=[],edits=[];
 const need=(ok,label)=>{if(!ok)throw Error("training3963 workflow: "+label);checks.push({label,pass:true});};
 const original=".github/workflows/hia-public-training3960-native.yml";
 const target=".github/workflows/hia-public-training3963-native.yml";
 need(fixed.schema==="heptatorch.training-f64-cumsum.workflow-input.v1","fixed configuration schema");
 need(beforePin.path===original&&beforePin.blob_sha==="060cece3c41e11becf142350d8be29bb30684720"
  &&beforePin.bytes===103611&&beforePin.sha256==="fcb1a13f1e15f9d6184a57076392e473c1ab7772f047565fcc915394eb864866",
  "one complete repaired current3960 workflow beforeimage");
 need(["blob_sha","bytes","sha256"].every(k=>id(beforeRaw)[k]===beforePin[k]),"entire beforeimage identity");
 need(fixed.repository==="TrillionniumFoundation/HeptaTorch"
  &&fixed.ref==="refs/heads/hia/continuation-20261215"&&fixed.workflow===target,
  "one exact repository branch workflow");
 function steps(raw){
  const start=raw.indexOf("  native:\n"),end=raw.indexOf("\n  source_receipts:",start);
  need(start>=0&&end>start,"complete native job boundary");
  const block=raw.slice(start,end),m=[...block.matchAll(/^      - name: ([^\n]+)\n/gm)];
  return m.map((r,i)=>({name:r[1],body:block.slice(r.index,m[i+1]?.index??block.length)}));
 }
 const oldSteps=steps(beforeRaw);need(oldSteps.length===42,"all42 original native steps");
 let raw=beforeRaw;
 need(Array.isArray(fixed.complete_text_edits)&&fixed.complete_text_edits.length>0,"complete literal/identity edit list");
 for(const edit of fixed.complete_text_edits){
  const a=edit.before,b=edit.after;
  need(typeof a==="string"&&a.length>0&&typeof b==="string"&&a!==b
    &&Number.isSafeInteger(edit.count)&&edit.count>0,"bounded exact edit "+edit.label);
  let n=0,at=0;
  while((at=raw.indexOf(a,at))>=0){
   edits.push({ordinal:edits.length,label:edit.label,offset:at,before:a,after:b});
   raw=raw.slice(0,at)+b+raw.slice(at+a.length);at+=b.length;n++;
  }
  need(n===edit.count,"exact edit multiplicity "+edit.label);
 }
 const current=steps(raw);
 const gateName="Execute all original30 typed92 and binary4 cumsum cases on this same image";
 need(current.length===43&&current.filter(s=>s.name===gateName).length===1
   &&current[36].name===gateName,"one extra126-case gate after original135 before original archival gates");
 const originalCurrent=current.filter(s=>s.name!==gateName);
 for(const index of [...Array(28).keys(),36,37,38,39])
  need(originalCurrent[index].body===oldSteps[index].body,"whole unchanged original dtype/Tensor gate "+(index+1));
 const starts=[...raw.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)];
 const counts={};
 for(let i=0;i<starts.length;i++){
  const m=starts[i],section=raw.slice(m.index,starts[i+1]?.index??raw.length);
  counts[m[1]]=[...section.matchAll(/^      - name:/gm)].length;
 }
 need(JSON.stringify(counts)===JSON.stringify({source:3,native:43,source_receipts:5,source_admission:5}),
  "all3/43/5/5 jobs, original42 step order and one additional native gate");
 need(raw.includes("    timeout-minutes: 360\n")&&raw.includes("    timeout-minutes: 15\n"),
  "unchanged SOURCE15/native360 minute bounds");
 need(raw.includes("needs: [source, source_receipts, source_admission]")
  &&raw.includes("needs.source.result == 'success'")
  &&raw.includes("needs.source_receipts.result == 'success'")
  &&raw.includes("needs.source_admission.result == 'success'")
  &&raw.includes("needs.source_admission.outputs.qualification_blob != ''")
  &&!/^    if: false$/m.test(raw),"automatic native requires all same-run SOURCE stages");
 need(raw.includes("--kind 'training3963joint'")&&!raw.includes("training3960joint"),
  "receipt transport admits only the new exact workflow kind");
 need(raw.includes("github.repository == '"+fixed.repository+"'")
  &&raw.includes("github.ref == '"+fixed.ref+"'"),"unchanged explicit repository and branch conditions");
 const lines=raw.split("\n"),runs=[];
 for(let i=0;i<lines.length;i++)if(/^        run: \|$/.test(lines[i])){
  const first=i+1;let end=first;
  while(end<lines.length&&(lines[end]===""||lines[end].startsWith("          ")))end++;
  const body=lines.slice(first,end).map(l=>l===""?"":l.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
  need(body.length<=21000,"complete YAML default-clip run scalar "+(runs.length+1));
  runs.push({ordinal:runs.length+1,line:first+1,characters:body.length,identity:id(body)});i=end-1;
 }
 need(runs.length===41,"all41 complete literal run scalars inspected");
 let reverse=raw;
 for(const e of [...edits].reverse()){
  need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+e.ordinal);
  reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
 }
 need(reverse===beforeRaw,"complete workflow inverse recovers repaired parent exactly");
 return {schema:"heptatorch.training-f64-cumsum.automatic-workflow-derivation.v1",
  path:target,before:{...beforePin,complete_utf8:beforeRaw},after:{...id(raw),complete_utf8:raw},
  fixed_configuration:fixed,complete_edits:edits,complete_checks:checks,checks:checks.length,
  jobs:counts,complete_run_scalar_census:runs,maximum_run_characters:Math.max(...runs.map(r=>r.characters)),
  original_dtype_steps_whole_unchanged:32,original_native_steps:42,additional_cumsum_steps:1,
  additional_cumsum_cases:126,additional_cumsum_comparisons:252,
  actual_CPython:false,actual_native:false,actual_Torch:false,
  source_and_image_qualification_transferred:false};
}
