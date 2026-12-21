"use strict";
function deriveUnifiedTrainingAutomaticWorkflow(beforeRaw,beforePin,I,U,G){
 const checks=[],edits=[],id=r=>({blob_sha:G(r,U),...U.identity(r)});
 const need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 need(beforePin.path===".github/workflows/hia-public-optimizer3924-typed-native.yml"&&["blob_sha","bytes","sha256"].every(k=>id(beforeRaw)[k]===beforePin[k]),"whole immutable Typed3924 automatic workflow");
 function nativeSteps(raw){const start=raw.indexOf("  native:\n"),end=raw.indexOf("\n  source_receipts:",start);need(start>0&&end>start,"native exact boundary");const block=raw.slice(start,end),m=[...block.matchAll(/^      - name: ([^\n]+)\n/gm)];return m.map((r,i)=>({name:r[1],body:block.slice(r.index,m[i+1]?.index??block.length)}));}
 const oldSteps=nativeSteps(beforeRaw);need(oldSteps.length===42,"original42 native gates");
 let raw=beforeRaw;
 function edit(label,a,b,want=null){need(typeof a==="string"&&a.length>0&&typeof b==="string","complete replacement "+label);let n=0,at=0;while((at=raw.indexOf(a,at))>=0){edits.push({ordinal:edits.length,label,offset:at,before:a,after:b});raw=raw.slice(0,at)+b+raw.slice(at+a.length);at+=b.length;n++;}need(want===null?n>0:n===want,"exact workflow "+label);}
 edit("one exact workflow name","name: Typed3924 F32 F64 mixed Module optimizer native pipeline","name: Unified3960 Module Linear Cumsum and typed optimizer native pipeline",1);
 edit("one exact workflow path","hia-public-optimizer3924-typed-native.yml","hia-public-training3960-native.yml");
 edit("independent concurrency","group: hia-public-optimizer3924-typed-","group: hia-public-training3960-",1);
 edit("public toolchain path before native namespace","tools/current_runtime/main3908_optimizer_typed_native_v1/toolchain.py","tools/public_tensor_training_main3908_v1/toolchain.py",3);
 for(const[a,b]of [
 ["main3908_optimizer_typed_activation_v1","public_tensor_training_main3908_v1/activation"],
 ["tools/current_runtime/public_tensor_training_main3908_v1/activation","tools/public_tensor_training_main3908_v1/activation"],
 ["tools/ci/source_receipts_v3","tools/public_tensor_training_main3908_v1/receipts"],
 ["tools/current_runtime/main3908_optimizer_typed_state_v1","tools/current_runtime/main3908_unified_f64_headroom_v1"],
 ["tools/current_runtime/main3908_optimizer_typed_native_v1","tools/current_runtime/main3908_unified_training_native_v1"],
 ["tools/public_tensor_optimizer_typed_main3908_v1","tools/public_tensor_training_main3908_v1"],
 ["tests/public_tensor_optimizer_typed_main3908_v1","tests/public_tensor_training_main3908_v1"]])edit("namespace "+a,a,b);
 edit("public source checker filename","tests/public_tensor_training_main3908_v1/native_check_source.py","tests/public_tensor_training_main3908_v1/check_source.py",2);
 edit("source artifact and output root","hia-optimizer3924-typed-source","hia-training3960-source");
 edit("current exact transport kind","optimizer3924typedjoint","training3960joint");
 edit("new native temporary root","hia-optimizer3924","hia-training3960");
 edit("new evidence artifact","name: hia-public-optimizer3924-typed-","name: hia-public-training3960-",1);
 edit("admission evidence namespace","optimizer3924-activation","training3960-activation");
 edit("admission artifact namespace","optimizer3924-source-admission","training3960-source-admission");
 edit("same-run SOURCE job step1","Check out the complete own3924 SOURCE and exact inherited dependencies","Check out the complete unified3960 SOURCE and exact inherited dependencies",1);
 edit("same-run SOURCE job step2","Execute full own3924 SOURCE and explicit NON_NATIVE interface controls","Execute full unified3960 SOURCE and explicit NON_NATIVE interface controls",1);
 edit("same-run admission job name","Admit complete own3924 SOURCE from this run","Admit complete unified3960 SOURCE from this run",1);
 edit("own current image name","Check out the complete current own3924 image and public optimizer SOURCE","Check out the complete current unified3960 image and complete public training SOURCE",1);
 edit("own cold build name","Build and qualify two own3924 images with all original low-level gates","Build and qualify two unified3960 images with all original low-level gates",1);
 edit("own installer name","Install one shared own3924 Runtime Module Parameter and optimizer package","Install one same-image unified3960 Tensor Module Linear Cumsum and optimizer package",1);
 edit("own archive name","Archive all complete own3924 sources products and actual process streams","Archive all complete unified3960 sources products and actual process streams",1);
 edit("own evidence name","Preserve all complete own3924 evidence including failed phases","Preserve all complete unified3960 evidence including failed phases",1);
 edit("actual new installer result","PASS_OPTIMIZER3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED",1);
 edit("complete historical and current report sparse roots",
      "            /reports/public_tensor_optimizer_typed_main3908_v1/\n",
      "            /reports/public_tensor_optimizer_typed_main3908_v1/\n            /reports/public_tensor_training_main3908_v1/\n",2);
 const anchor='          source_paths = [".optimizer/tools/current_runtime/main3908_unified_f64_headroom_v1",';
 edit("whole new and parent native sources in evidence",anchor,
 '          source_paths = [".optimizer/tools/current_runtime/main3908_optimizer_typed_state_v1",\n'+
 '              ".optimizer/tools/current_runtime/main3908_optimizer_typed_native_v1",\n'+
 '              ".optimizer/tools/public_tensor_optimizer_typed_main3908_v1",\n'+
 '              ".optimizer/tests/public_tensor_optimizer_typed_main3908_v1",\n'+
 '              ".optimizer/reports/public_tensor_optimizer_main3908_v1",\n'+
 '              ".optimizer/reports/public_tensor_optimizer_typed_main3908_v1",\n'+
 '              ".optimizer/reports/public_tensor_training_main3908_v1",\n              '+anchor.slice(anchor.indexOf('".optimizer')),1);
 for(const pair of I.pin_replacements)edit("complete fixed identity "+pair.label,pair.before,pair.after,pair.count??null);
 const current=nativeSteps(raw);need(current.length===42,"all42 final native steps");
 for(const i of [...Array(28).keys(),36,37,38,39])need(current[i].body===oldSteps[i].body,"complete original dtype Tensor step "+(i+1));
 const starts=[...raw.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)].map(m=>({name:m[1],at:m.index}));
 const populations={};for(let n=0;n<starts.length;n++){const r=starts[n],part=raw.slice(r.at,starts[n+1]?.at??raw.length);populations[r.name]=[...part.matchAll(/^      - name:/gm)].length;}
 need(JSON.stringify(populations)===JSON.stringify({source:3,native:42,source_receipts:5,source_admission:5}),"exact3/42/5/5 jobs");
 need(raw.includes("    timeout-minutes: 360\n")&&raw.includes("    timeout-minutes: 15\n"),"original strict job time limits");
 need(!raw.includes("    if: false\n")&&raw.includes("needs.source_admission.result == 'success'"),"automatic same-run source-gated native job");
 need(raw.includes("--kind 'training3960joint'")&&!raw.includes("optimizer3924typedjoint"),"one exact new transport boundary");
 const lines=raw.split("\n"),runs=[];
 for(let i=0;i<lines.length;i++)if(/^        run: \|$/.test(lines[i])){
  const first=i+1;let end=first;while(end<lines.length&&(lines[end]===""||lines[end].startsWith("          ")))end++;
  const body=lines.slice(first,end).map(l=>l===""?"":l.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
  need(body.length<=21000,"actual YAML run scalar "+(runs.length+1)+" <=21000");runs.push({ordinal:runs.length+1,line:first+1,characters:body.length});i=end-1;
 }
 need(runs.length===40,"all40 exact literal run blocks");
 let inverse=raw;for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse workflow coordinate "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===beforeRaw,"complete original automatic workflow inverse");
 return{schema:"heptatorch.training-unified.automatic-workflow-derivation.v1",path:".github/workflows/hia-public-training3960-native.yml",before:{...beforePin,complete_utf8:beforeRaw},after:{...id(raw),complete_utf8:raw},complete_edits:edits,complete_checks:checks,checks:checks.length,populations,complete_run_scalar_census:runs,max_run_characters:Math.max(...runs.map(r=>r.characters)),original_dtype_steps_whole_unchanged:32,actual_CPython:false,actual_native:false,actual_Torch:false};
}
