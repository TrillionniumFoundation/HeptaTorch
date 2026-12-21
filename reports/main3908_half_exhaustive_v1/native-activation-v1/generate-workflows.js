function generateMain3908ActivationWorkflows(rows,core,U,G,editSource){
 const E=new Function(editSource+";return activationEdits;")()(U,G),{need}=E;
 const N="tools/current_runtime/main3908_exp_native_v1",A="tests/main3908_exp_public48_v1",W="tools/current_runtime/main3908_exp_application_gate_v1",R="tests/main3908_exp_callers13_v1",H="tools/current_runtime/main3908_half_exhaustive_v1",P="tools/current_runtime/main3908_half_prepared_inputs_v1",S="tools/current_runtime/main3908_exp_production_callers_v1";
 const newRows=Object.fromEntries(core.outputs.map(r=>[r.path,r]));
 const pin=r=>({bytes:r.pin.bytes,sha256:r.pin.sha256}),same=(a,b)=>E.canonical(a)===E.canonical(b),body=p=>newRows[p]?.raw||rows[p]?.raw;
 const config=p=>JSON.parse(body(p)),state=p=>E.state(rows[p]),cfgH=config(H+"/contract.json"),cfgR=config(R+"/contract.json"),prep=config(P+"/inputs.json");
 const sha=p=>E.id(body(p)).sha256;
 function maps(raw,marker="          pins = "){const out=[];let at=0;while((at=raw.indexOf(marker+"{",at))>=0){const start=at+marker.length,end=raw.indexOf("\n          }",start)+"\n          }".length;need(end>start,"complete workflow JSON map");out.push({start,end,data:JSON.parse(raw.slice(start,end))});at=end;}return out;}
 const render=o=>JSON.stringify(o,null,2).split("\n").map((l,i)=>i?"          "+l:l).join("\n");
 function replaceAll(s,before,after,reason,wanted){let ats=[],at=0;while((at=s.raw.indexOf(before,at))>=0){ats.push(at);at+=before.length;}need(ats.length===wanted,"exact replacement population "+reason);for(const p of ats.reverse())E.at(s,p,before,after,reason);}
 function rebind(map){const result={...map};for(const [path,row]of Object.entries(newRows)){if(Object.prototype.hasOwnProperty.call(result,path))result[path]=pin(row);}return result;}
 const main=state(".github/workflows/hia-main3908-exp-native.yml"),originalMaps=maps(main.raw);
 need(originalMaps.length===4&&originalMaps.map(x=>Object.keys(x.data).length).join(",")==="635,635,135,5","whole original map populations");
 need(same(originalMaps[0].data,originalMaps[1].data),"same original complete SOURCE/runtime source map");
 const sourceMap=rebind(originalMaps[0].data),additional={};
 function add(name,wanted){need(typeof name==="string"&&name&&!name.startsWith("/")&&!name.split("/").includes(".."),"canonical fixed path");if(Object.prototype.hasOwnProperty.call(sourceMap,name))need(same(sourceMap[name],wanted),"duplicate dependency whole identity "+name);else sourceMap[name]=wanted;additional[name]=wanted;}
 function addPackage(root,c){add(root+"/contract.json",E.id(body(root+"/contract.json")));for(const [name,wanted]of Object.entries(c.local_inputs))add(root+"/"+name,wanted);for(const [name,wanted]of Object.entries(c.original_inputs))add(name,wanted);}
 addPackage(R,cfgR);addPackage(H,cfgH);
 add(P+"/inputs.json",E.id(body(P+"/inputs.json")));for(const[name,p]of Object.entries(prep.local_inputs))add(P+"/"+name,p);for(const[name,p]of Object.entries(prep.source_inputs))add(name,p);
 for(const prefix of [S,"tools/current_runtime/main3908_exp_direct_helper_v1"])add(prefix+"/contract.json",E.id(body(prefix+"/contract.json")));
 for(const r of core.outputs)need(same(sourceMap[r.path],pin(r)),"all exact current activation files in SOURCE map "+r.path);
 const runtimeMap={...sourceMap};for(const row of prep.archive_part_git_metadata){need(!Object.prototype.hasOwnProperty.call(runtimeMap,row.path)&&row.body_read===false,"twelve runtime-only archive part identities");runtimeMap[row.path]={bytes:row.bytes,sha256:row.sha256};}
 need(prep.archive_part_git_metadata.length===12,"complete original archive population");
 const windowMap=rebind(originalMaps[3].data),replacementMaps=[sourceMap,runtimeMap,null,windowMap];
 for(let i=3;i>=0;i--)if(replacementMaps[i])E.at(main,originalMaps[i].start,main.raw.slice(originalMaps[i].start,originalMaps[i].end),render(replacementMaps[i]),"complete fixed map "+i+" exact activation dependency closure");
 const sourceCount=Object.keys(sourceMap).length,runtimeCount=Object.keys(runtimeMap).length;
 E.replace(main,'name: "HIA Exp3908 SOURCE controls and disabled double-cold original48 qualification"','name: "HIA Exp3908 mandatory SOURCE and automatic double-cold original48 Caller13 complete Half qualification"',"automatic runtime after exact complete SOURCE");
 E.replace(main,'    if: "false"\n    runs-on:', '    if: "${{ needs.source_controls.result == \'success\' }}"\n    runs-on:',"mandatory current SOURCE job is the automatic native prerequisite");
 E.replace(main,'Bind all635 complete SOURCE inputs and new native source controls','Bind all'+sourceCount+' complete SOURCE inputs and new native source controls',"exact full new SOURCE count");
 E.replace(main,"len(report['complete_inputs'])==635","len(report['complete_inputs'])=="+sourceCount,"SOURCE identity loop exact full count");
 E.replace(main,"PASS_COMPLETE635_EXP_NATIVE_SOURCE_PINS_ONLY","PASS_COMPLETE"+sourceCount+"_EXP_NATIVE_SOURCE_PINS_ONLY","accurate complete SOURCE receipt scope");
 E.replace(main,"assert len(pins)==635","assert len(pins)=="+runtimeCount,"runtime includes every original fixed archive part");
 replaceAll(main,E.id(rows[N+"/contract.json"].raw).sha256,sha(N+"/contract.json"),"native exact CLI identity",1);
 replaceAll(main,E.id(rows[A+"/contract.json"].raw).sha256,sha(A+"/contract.json"),"application exact CLI identity",1);
 replaceAll(main,E.id(rows[W+"/contract.json"].raw).sha256,sha(W+"/contract.json"),"window exact source/runtime/archive CLI identity",3);
 replaceAll(main,E.id(rows[R+"/contract.json"].raw).sha256,sha(R+"/contract.json"),"Caller13 exact source/runtime CLI identity",2);
 const sparse=[...main.raw.matchAll(/^          sparse-checkout: \|\n(?:            .*\n)+/gm)];
 need(sparse.length===5,"all five original checkout populations");
 for(const i of [1,0]){
  const m=sparse[i],old=m[0],entries=old.split("\n").slice(1).filter(Boolean).map(x=>x.trim());
  const wanted=i===0?Object.keys(sourceMap):Object.keys(runtimeMap);
  const extra=wanted.filter(name=>!entries.some(root=>name===root||name.startsWith(root+"/"))).sort();
  const after="          sparse-checkout-cone-mode: false\n"+old+extra.map(name=>"            "+name+"\n").join("");
  E.at(main,m.index,old,after,"complete "+(i===0?"SOURCE":"runtime")+" sparse checkout with exact files; other three checkouts untouched");
 }
 const pathStart=main.raw.indexOf("    paths:\n"),pathEnd=main.raw.indexOf("permissions:\n",pathStart),pathBlock=main.raw.slice(pathStart,pathEnd);
 const oldPaths=[...pathBlock.matchAll(/^      - "([^"]+)"$/gm)].map(x=>x[1]);
 const requested=[H+"/**",P+"/**",S+"/contract.json","tools/current_runtime/main3908_exp_direct_helper_v1/contract.json","validation/unified-round-arg-20261204/**",...Object.keys(additional)];
 const extraPaths=[...new Set(requested)].filter(name=>!oldPaths.some(p=>p===name||p.endsWith("/**")&&name.startsWith(p.slice(0,-2)))).filter(name=>!requested.some(p=>p!==name&&p.endsWith("/**")&&name.startsWith(p.slice(0,-2)))).sort();
 E.at(main,pathStart,pathBlock,pathBlock+extraPaths.map(name=>"      - "+JSON.stringify(name)+"\n").join(""),"preserve all old push paths and bind every new prerequisite change");
 const sourceSteps=[
 '      - name: "Verify complete fixed858 preparation SOURCE without archive reads or tools"',
 '        id: "half_inputs_source"',
 '        run: |',
 '          set -euo pipefail',
 '          python3.12 -I -S -B '+P+'/check_source.py --repository "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-exp-source-controls/half-inputs" --manifest-sha256 '+sha(P+"/inputs.json")+' 2>&1 | tee "$RUNNER_TEMP/hia-main3908-exp-source-controls/half-inputs.stdout-stderr.txt"',
 '      - name: "Compile full Half and current F64 sources; census all original literal encodings"',
 '        id: "complete_half_source"',
 '        run: |',
 '          set -euo pipefail',
 '          python3.12 -I -S -B '+H+'/check_source.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-exp-source-controls/complete-half" --contract-sha256 '+sha(H+"/contract.json")+' 2>&1 | tee "$RUNNER_TEMP/hia-main3908-exp-source-controls/complete-half.stdout-stderr.txt"',
 ''
 ].join("\n");
 E.replace(main,'      - name: "Save complete SOURCE reports and failures"\n',sourceSteps+'      - name: "Save complete SOURCE reports and failures"\n',"mandatory two new source gates before original whole SOURCE upload");
 const runtimeSteps=[
 '      -',
 '        name: "Recover only three fixed historical inputs and compose exact fixed858 without old native builds"',
 '        id: "half_inputs"',
 '        if: "always() && steps.cold.outcome == \'success\' && steps.source.outcome == \'success\'"',
 '        run: |',
 '          set -euo pipefail',
 '          mkdir -p "$RUNNER_TEMP/hia-main3908-half-inputs-process"',
 '          python3.12 -I -S -B '+P+'/prepare.py --repository "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-half-fixed858" --manifest-sha256 '+sha(P+"/inputs.json")+' > "$RUNNER_TEMP/hia-main3908-half-inputs-process/stdout.txt" 2> "$RUNNER_TEMP/hia-main3908-half-inputs-process/stderr.txt"',
 '      -',
 '        name: "Run all original Half65536 paths and separate current F64 forward and gradients on both admitted cold images"',
 '        id: "complete_half"',
 '        if: "always() && steps.cold.outcome == \'success\' && steps.source.outcome == \'success\' && steps.remaining13.outcome == \'success\' && steps.half_inputs.outcome == \'success\'"',
 '        run: |',
 '          set -euo pipefail',
 '          mkdir -p "$RUNNER_TEMP/hia-main3908-complete-half-process"',
 '          python3.12 -I -S -B '+H+'/run.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3908-exp" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --prepared-runtime "$RUNNER_TEMP/hia-main3908-half-fixed858" --reference-preparation "$RUNNER_TEMP/hia-main3908-exp-callers13/reference-preparation.json" --output "$RUNNER_TEMP/hia-main3908-complete-half-current51" --contract-sha256 '+sha(H+"/contract.json")+' > "$RUNNER_TEMP/hia-main3908-complete-half-process/stdout.txt" 2> "$RUNNER_TEMP/hia-main3908-complete-half-process/stderr.txt"',
 ''
 ].join("\n");
 E.replace(main,'      -\n        name: "Preserve every original attempted tool input without changing failures"\n',runtimeSteps+'      -\n        name: "Preserve every original attempted tool input without changing failures"\n',"complete same-image runtime gates before unchanged original custody");
 const upload=[
 '      -',
 '        name: "Preserve complete Half current F64 and fixed858 preparation outputs and every failure"',
 '        id: "complete_half_upload"',
 '        if: "always() && (steps.half_inputs.outcome != \'skipped\' || steps.complete_half.outcome != \'skipped\')"',
 '        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"',
 '        with:',
 '          name: "hia-main3908-complete-half-current-f64-${{ github.run_id }}-${{ github.run_attempt }}"',
 '          path: |',
 '            ${{ runner.temp }}/hia-main3908-half-fixed858/',
 '            ${{ runner.temp }}/hia-main3908-half-inputs-process/',
 '            ${{ runner.temp }}/hia-main3908-complete-half-current51/',
 '            ${{ runner.temp }}/hia-main3908-complete-half-process/',
 '          include-hidden-files: true',
 '          if-no-files-found: "error"',
 '          retention-days: 14',
 '          compression-level: 6',''
 ].join("\n");
 E.at(main,main.raw.length,"",upload,"separate complete outputs preserve original archive caps and all original uploads");
 const afterMaps=maps(main.raw);need(afterMaps.length===4&&same(afterMaps[2].data,originalMaps[2].data),"all135 original historical identities remain unchanged");
 const half=state(".github/workflows/hia-main3908-half-exhaustive-source.yml");
 const hm=/pins=json\.loads\(r'''([^\n]+)'''\)/.exec(half.raw);need(hm,"full three-source Half bootstrap");
 const hData=JSON.parse(hm[1]);for(const name of [H+"/check_source.py",H+"/contract.json"])hData[name]=E.id(body(name));
 E.replace(half,hm[0],"pins=json.loads(r'''"+JSON.stringify(hData)+"''')","standalone Half exact active checker and contract");
 replaceAll(half,E.id(rows[H+"/contract.json"].raw).sha256,sha(H+"/contract.json"),"standalone exact Half CLI",1);
 const scalar=state(".github/workflows/hia-main3908-exp-scalar97-source.yml"),sm=maps(scalar.raw,"          pins=");
 need(sm.length===1&&Object.keys(sm[0].data).length===22,"original scalar22 SOURCE population");const sd=rebind(sm[0].data);
 E.at(scalar,sm[0].start,scalar.raw.slice(sm[0].start,sm[0].end),render(sd),"scalar independent pending SOURCE follows three exact current contracts");
 replaceAll(scalar,E.id(rows[S+"/contract.json"].raw).sha256,sha(S+"/contract.json"),"scalar unchanged SOURCE CLI exact dependent contract",1);
 const outputs=[E.finish(main),E.finish(half),E.finish(scalar)];
 const countSteps=t=>(t.match(/^      -(?: name:|[ \t]*$)/gm)||[]).length;
 return{schema:"heptatorch.main3908.exact-automatic-activation.workflow-generation.v1",scope:"SOURCE_ONLY",outputs,
   complete_SOURCE_inputs:sourceMap,complete_runtime_inputs:runtimeMap,complete_historical_inputs:originalMaps[2].data,
   SOURCE_inputs:sourceCount,runtime_inputs:runtimeCount,runtime_archive_parts:12,historical_inputs:135,
   main_source_steps:countSteps(main.raw.split("\n  native:\n")[0]),main_native_steps:countSteps(main.raw.split("\n  native:\n")[1]),
   Half_standalone_steps:countSteps(half.raw),scalar_standalone_steps:countSteps(scalar.raw),
   original_Source_concurrency_field_present:/^concurrency:|^    concurrency:/m.test(main.before.raw),
   original_SOURCE_job_needs_present:/^    needs:/m.test(main.before.raw.split("\n  native:\n")[0]),
   queue_root_cause:"UNKNOWN",native_executed:false,Torch_executed:false,archive_parts_read_by_author:false,numerical_qualification:false};
}
