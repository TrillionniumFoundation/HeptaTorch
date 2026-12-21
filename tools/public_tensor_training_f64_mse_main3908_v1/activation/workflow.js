"use strict";
function deriveMse3991AutomaticWorkflow(beforeRaw,beforePin,fixed,U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),checks=[],edits=[];
 const need=(v,l)=>{if(!v)throw Error("MSE3991 workflow: "+l);checks.push({label:l,passed:true});};
 const target=".github/workflows/hia-public-training3991-mse-native.yml";
 need(beforePin.path===".github/workflows/hia-public-training3963-native.yml"&&beforePin.blob_sha==="ca056bb8099cb419bae0fbbfee1c9727490f2833"&&beforePin.bytes===105460&&beforePin.sha256==="a3c89a51034211d6b9e556186a1c78b1df1c64903a6344c03532ac5edc41b486","complete published3963 workflow with actual receipt fix");
 need(["blob_sha","bytes","sha256"].every(k=>id(beforeRaw)[k]===beforePin[k]),"whole before bytes");
 need(fixed.schema==="heptatorch.mse3991.automatic-workflow-input.v1"&&fixed.repository==="TrillionniumFoundation/HeptaTorch"&&fixed.ref==="refs/heads/hia/continuation-20261215"&&fixed.workflow===target,"exact new workflow boundary");
 function nativeSteps(raw){
  const a=raw.indexOf("  native:\n"),b=raw.indexOf("\n  source_receipts:",a);
  need(a>=0&&b>a,"complete native job");const block=raw.slice(a,b),rows=[...block.matchAll(/^      - name: ([^\n]+)\n/gm)];
  return rows.map((m,i)=>({name:m[1],body:block.slice(m.index,rows[i+1]?.index??block.length)}));
 }
 const old=nativeSteps(beforeRaw);need(old.length===43,"all42 original gates and original independent126 gate");
 let raw=beforeRaw;
 need(Array.isArray(fixed.complete_text_edits)&&fixed.complete_text_edits.length>0,"complete literal edit specification");
 for(const e of fixed.complete_text_edits){
  need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.before!==e.after&&Number.isSafeInteger(e.count)&&e.count>0,"complete edit "+e.label);
  let at=0,n=0;while((at=raw.indexOf(e.before,at))>=0){edits.push({ordinal:edits.length,label:e.label,offset:at,before:e.before,after:e.after});raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);at+=e.after.length;n++;}
  need(n===e.count,"exact edit multiplicity "+e.label);
 }
 const current=nativeSteps(raw),mseName="Execute complete fixed21 MSE reference,15 same-image cases and shared-Parameter training";
 need(current.length===44&&current[36].name==="Execute all original30 typed92 and binary4 cumsum cases on this same image"&&current[37].name===mseName&&current.filter(s=>s.name===mseName).length===1,"complete135 then126 then separate15/21 plus shared1 before archival");
 const withoutMse=current.filter(s=>s.name!==mseName);
 for(const index of [...Array(28).keys(),37,38,39,40])need(withoutMse[index].body===old[index].body,"whole unchanged original dtype/Tensor gate "+(index+1));
 need(current[37].body.includes("mse_run.py")&&current[37].body.includes("--original135")&&current[37].body.includes("--typed126"),"MSE collector requires both exact completed prior populations");
 const starts=[...raw.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)],jobs={};
 for(let i=0;i<starts.length;i++){const m=starts[i],body=raw.slice(m.index,starts[i+1]?.index??raw.length);jobs[m[1]]=[...body.matchAll(/^      - name:/gm)].length;}
 need(JSON.stringify(jobs)===JSON.stringify({source:3,native:44,source_receipts:5,source_admission:5}),"exact3/44/5/5 jobs");
 need(raw.includes("    timeout-minutes: 15\n")&&raw.includes("    timeout-minutes: 360\n"),"original SOURCE15/native360 minute bounds");
 need(raw.includes("needs: [source, source_receipts, source_admission]")&&raw.includes("needs.source.result == 'success'")&&raw.includes("needs.source_receipts.result == 'success'")&&raw.includes("needs.source_admission.result == 'success'")&&raw.includes("needs.source_admission.outputs.qualification_blob != ''")&&!/^    if: false$/m.test(raw),"automatic same-run full SOURCE admission before native");
 need(raw.includes("--kind 'training3991msejoint'")&&!raw.includes("--kind 'training3963joint'"),"new exact receipt scope");
 need(raw.includes("github.repository == '"+fixed.repository+"'")&&raw.includes("github.ref == '"+fixed.ref+"'"),"repository and branch guard");
 const lines=raw.split("\n"),runs=[];
 for(let i=0;i<lines.length;i++)if(/^        run: \|$/.test(lines[i])){
  const first=i+1;let end=first;while(end<lines.length&&(lines[end]===""||lines[end].startsWith("          ")))end++;
  const body=lines.slice(first,end).map(l=>l===""?"":l.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
  need(body.length<=21000,"complete YAML default-clip run scalar "+(runs.length+1));
  runs.push({ordinal:runs.length+1,line:first+1,characters:body.length,identity:id(body)});i=end-1;
 }
 need(runs.length===42,"all42 complete run scalars");
 const quoteLines=lines.filter(l=>l.includes('dtype_runtime="$('));
 need(quoteLines.length===3&&quoteLines.every(l=>l.endsWith('")"')),"three exact dtype-runtime command substitutions close shell quotes");
 const source=raw.slice(raw.indexOf("  source:\n"),raw.indexOf("  native:\n"));
 need(source.includes("            /continuation/\n")&&raw.slice(raw.indexOf("      - name: Check out the complete current unified3991 MSE image")).includes("            /continuation/\n"),"both current checkouts include complete immutable continuation SOURCE dependencies");
 let inverse=raw;for(const e of edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse edit "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===beforeRaw,"whole exact workflow inverse");
 return{schema:"heptatorch.mse3991.automatic-workflow-generation.v1",path:target,before:{...beforePin,complete_utf8:beforeRaw},after:{...id(raw),complete_utf8:raw},fixed,complete_edits:edits,complete_checks:checks,checks:checks.length,jobs,complete_run_scalars:runs,maximum_run_characters:Math.max(...runs.map(r=>r.characters)),original_native_steps:42,original_dtype_steps_whole_unchanged:32,independent126_steps:1,new_MSE_steps:1,populations:{original135_comparisons:270,separate126_comparisons:252,fixed_MSE_reference_cases:21,same_image_MSE_cases:15,MSE_comparisons:30,shared_Parameter_cases:1,shared_comparisons:2,additional_supervised_processes:6},actual_CPython:false,actual_native:false,actual_Torch:false,qualification_transferred:false,refs_written:false};
}
