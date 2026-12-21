"use strict";
function deriveTypedOptimizerAutomaticWorkflow(beforeRaw,beforePin,I,U,G){
 const checks=[],edits=[],id=r=>({blob_sha:G(r,U),...U.identity(r)}),need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 need(beforePin.path===".github/workflows/hia-public-optimizer3924-native.yml"&&["blob_sha","bytes","sha256"].every(k=>id(beforeRaw)[k]===beforePin[k]),"whole immutable Automatic3924 workflow");
 function nativeSteps(raw){const start=raw.indexOf("  native:\n"),end=raw.indexOf("\n  source_receipts:",start);need(start>0&&end>start,"native exact boundary");const block=raw.slice(start,end),m=[...block.matchAll(/^      - name: ([^\n]+)\n/gm)];return m.map((r,i)=>({name:r[1],body:block.slice(r.index,m[i+1]?.index??block.length)}));}
 const oldSteps=nativeSteps(beforeRaw);need(oldSteps.length===42,"original42 native gates");
 let raw=beforeRaw;
 function edit(label,a,b,want=null){let n=0,at=0;while((at=raw.indexOf(a,at))>=0){edits.push({ordinal:edits.length,label,offset:at,before:a,after:b});raw=raw.slice(0,at)+b+raw.slice(at+a.length);at+=b.length;n++;}need(want===null?n>0:n===want,"exact workflow "+label);}
 edit("own typed workflow","hia-public-optimizer3924-native.yml","hia-public-optimizer3924-typed-native.yml");
 edit("new workflow name","name: Own3924 public Module and optimizer native pipeline","name: Typed3924 F32 F64 mixed Module optimizer native pipeline",1);
 edit("independent concurrency","group: hia-public-optimizer3924-","group: hia-public-optimizer3924-typed-",1);
 for(const[a,b]of [["main3908_optimizer_activation_v1","main3908_optimizer_typed_activation_v1"],["source_receipts_v2","source_receipts_v3"],["public_tensor_optimizer_main3908_v1","public_tensor_optimizer_typed_main3908_v1"],["main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1"]])edit("namespace "+a,a,b);
 // Original source32 steps and frozen parent corpus remain physically identical.
 edit("complete old and typed report sparse roots","            /reports/public_tensor_optimizer_typed_main3908_v1/\n","            /reports/public_tensor_optimizer_main3908_v1/\n            /reports/public_tensor_optimizer_typed_main3908_v1/\n",2);
 edit("new typed HIA source trigger","      - tools/current_runtime/main3908_optimizer_state_v1/**\n","      - tools/current_runtime/main3908_optimizer_state_v1/**\n      - tools/current_runtime/main3908_optimizer_typed_state_v1/**\n",1);
 edit("one exact typed artifact prefix","hia-optimizer3924-source","hia-optimizer3924-typed-source");
 edit("one exact typed transport kind","optimizer3924joint","optimizer3924typedjoint");
 edit("new evidence artifact prefix","name: hia-public-optimizer3924-","name: hia-public-optimizer3924-typed-",1);
 for(const pair of I.pin_replacements){if(raw.includes(pair.before))edit("complete pin "+pair.label,pair.before,pair.after);}
 const anchor='          source_paths = [".optimizer/tools/current_runtime/main3908_optimizer_state_v1",';
 edit("complete new SOURCE plus original parent custody",anchor,
 '          source_paths = [".optimizer/tools/current_runtime/main3908_optimizer_typed_state_v1",\n'+
 '              ".optimizer/tools/current_runtime/main3908_optimizer_typed_activation_v1",\n'+
 '              ".optimizer/tools/ci/source_receipts_v3",\n'+
 '              ".optimizer/tools/current_runtime/main3908_optimizer_native_v1",\n'+
 '              ".optimizer/tools/public_tensor_optimizer_main3908_v1",\n'+
 '              ".optimizer/tests/public_tensor_optimizer_main3908_v1",\n              '+anchor.slice(anchor.indexOf('".optimizer')),1);
 const current=nativeSteps(raw);need(current.length===42,"all42 final native steps");
 for(const i of [...Array(28).keys(),36,37,38,39])need(current[i].body===oldSteps[i].body,"complete original dtype Tensor step "+(i+1));
 const starts=[...raw.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)].map(m=>({name:m[1],at:m.index}));
 const populations={};for(let n=0;n<starts.length;n++){const r=starts[n],part=raw.slice(r.at,starts[n+1]?.at??raw.length);populations[r.name]=[...part.matchAll(/^      - name:/gm)].length;}
 need(JSON.stringify(populations)===JSON.stringify({source:3,native:42,source_receipts:5,source_admission:5}),"exact3/42/5/5 jobs");
 need(raw.includes("    timeout-minutes: 360\n")&&raw.includes("    timeout-minutes: 15\n"),"original strict job time limits");
 need(!raw.includes("    if: false\n")&&raw.includes("needs.source_admission.result == 'success'"),"automatic source-gated native job");
 const lines=raw.split("\n"),runs=[];
 for(let i=0;i<lines.length;i++)if(/^        run: \|$/.test(lines[i])){
  const first=i+1;let end=first;while(end<lines.length&&(lines[end]===""||lines[end].startsWith("          ")))end++;
  let body=lines.slice(first,end).map(l=>l===""?"":l.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
  need(body.length<=21000,"actual YAML run scalar "+(runs.length+1)+" <=21000");runs.push({ordinal:runs.length+1,line:first+1,characters:body.length});i=end-1;
 }
 need(runs.length===40,"all40 exact literal run blocks");
 let inverse=raw;for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse workflow coordinate "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===beforeRaw,"complete original automatic workflow inverse");
 return{schema:"heptatorch.optimizer3924.typed-state.automatic-workflow-derivation.v1",path:".github/workflows/hia-public-optimizer3924-typed-native.yml",before:{...beforePin,complete_utf8:beforeRaw},after:{...id(raw),complete_utf8:raw},complete_edits:edits,complete_checks:checks,checks:checks.length,populations,complete_run_scalar_census:runs,max_run_characters:Math.max(...runs.map(r=>r.characters)),original_dtype_steps_whole_unchanged:32,actual_CPython:false,actual_native:false,actual_Torch:false};
}
