function deriveOriginal597Workflow(before,input,U){
 const edits=[];let raw=before;
 function need(v,m){if(!v)throw Error(m);}
 function replace(label,a,b){const at=raw.indexOf(a);need(at>=0&&raw.indexOf(a,at+1)<0,"unique workflow source edit "+label);edits.push({label,character_offset:at,before:a,after:b});raw=raw.slice(0,at)+b+raw.slice(at+a.length);}
 function insert(label,at,value){edits.push({label,character_offset:at,before:"",after:value});raw=raw.slice(0,at)+value+raw.slice(at);}
 function blocks(value){const result=[];for(const m of value.matchAll(/^(\s*)pins = \{/gm)){const at=m.index+m[0].lastIndexOf("{");let depth=0,string=false,escape=false,end=-1;for(let i=at;i<value.length;i++){const c=value[i];if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;}else if(c==='"')string=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0){end=i+1;break;}}need(end>at,"complete JSON map");result.push({at,end,value:JSON.parse(value.slice(at,end))});}return result;}
 const old=blocks(before);need(old.map(x=>Object.keys(x.value).length).join(",")==="855,867,135,5","fixed four original whole pin maps");
 need(U.identity(before).bytes===input.before.bytes&&U.identity(before).sha256===input.before.sha256,"entire original workflow");
 const added=input.new_fixed_inputs,names=Object.keys(added).sort();
 need(names.length===31&&input.contract_path in added&&added[input.contract_path].sha256===input.contract_sha256,"complete20new production plus11 derived-source input pins");
 for(const block of old.slice(0,2))for(const name of names)need(!(name in block.value),"no old path silently overwritten");
 for(const count of [867,855]){
   const block=blocks(raw).find(x=>Object.keys(x.value).length===count);need(block,"one main map");
   const at=raw.lastIndexOf("\n",block.end-1);need(raw.slice(at,block.end)==="\n          }","exact original main map closure");
   const fields=JSON.stringify(Object.fromEntries(names.map(n=>[n,added[n]])),null,2).split("\n").slice(1,-1).map(line=>"          "+line).join("\n");
   insert("append complete current597 input pins to "+count+" map",at,",\n"+fields);
 }
 replace("complete source count label",'Bind all855 complete SOURCE inputs and new native source controls','Bind all886 complete SOURCE inputs and new native source controls');
 replace("complete source count assertion","assert len(report['complete_inputs'])==855","assert len(report['complete_inputs'])==886");
 replace("complete source status count","PASS_COMPLETE855_EXP_NATIVE_SOURCE_PINS_ONLY","PASS_COMPLETE886_EXP_NATIVE_SOURCE_PINS_ONLY");
 replace("complete native count assertion","assert len(pins)==867","assert len(pins)==898");
 replace("new source path triggers",'      - "tools/current_runtime/main3908_half_exhaustive_v1/**"\n',
   '      - "tools/current_runtime/main3908_half_exhaustive_v1/**"\n      - "tools/current_runtime/main3908_original597_v1/**"\n      - "reports/main3908_original597_reference_v1/case-extraction-v1/**"\n');
 const additions=names.map(n=>"            "+n).join("\n")+"\n";
 const sparse=[...raw.matchAll(/          sparse-checkout: \|\n/g)].slice(0,2).map(m=>m.index+m[0].length);
 need(sparse.length===2,"two actual producer checkouts");
 for(const at of sparse.reverse())insert("add complete current597 SOURCE checkout closure",at,additions);
 const sourceStep=
 '      - name: "Compile every new597 source and bind all recovered original specifications"\n'+
 '        id: "original597_source"\n'+
 '        run: |\n'+
 '          set -euo pipefail\n'+
 '          python3.12 -I -S -B tools/current_runtime/main3908_original597_v1/check_source.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-exp-source-controls/original597" --contract-sha256 '+input.contract_sha256+' 2>&1 | tee "$RUNNER_TEMP/hia-main3908-exp-source-controls/original597.stdout-stderr.txt"\n';
 replace("mandatory pure original597 SOURCE before upload",'      - name: "Save complete SOURCE reports and failures"\n',sourceStep+'      - name: "Save complete SOURCE reports and failures"\n');
 const nativeStep=
 '      -\n        name: "Run all original597 specifications with fresh fixed Torch on both admitted current64 images"\n'+
 '        id: "original597"\n'+
 '        if: "always() && steps.cold.outcome == \'success\' && steps.source.outcome == \'success\' && steps.remaining13.outcome == \'success\'"\n'+
 '        run: |\n          set -euo pipefail\n'+
 '          mkdir -p "$RUNNER_TEMP/hia-main3908-original597-process"\n'+
 '          python3.12 -I -S -B tools/current_runtime/main3908_original597_v1/run.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3908-exp" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --reference-preparation "$RUNNER_TEMP/hia-main3908-exp-callers13/reference-preparation.json" --output "$RUNNER_TEMP/hia-main3908-original597" --contract-sha256 '+input.contract_sha256+' > "$RUNNER_TEMP/hia-main3908-original597-process/stdout.txt" 2> "$RUNNER_TEMP/hia-main3908-original597-process/stderr.txt"\n';
 replace("whole new numerical scope before unchanged custody",'      -\n        name: "Preserve every original attempted tool input without changing failures"\n',nativeStep+'      -\n        name: "Preserve every original attempted tool input without changing failures"\n');
 const upload=
 '      -\n        name: "Preserve every original597 reference native and pure-readback file including failures"\n'+
 '        id: "original597_upload"\n'+
 '        if: "always() && steps.original597.outcome != \'skipped\'"\n'+
 '        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"\n'+
 '        with:\n          name: "hia-main3908-original597-${{ github.run_id }}-${{ github.run_attempt }}"\n'+
 '          path: |\n            ${{ runner.temp }}/hia-main3908-original597/\n            ${{ runner.temp }}/hia-main3908-original597-process/\n'+
 '          include-hidden-files: true\n          if-no-files-found: "error"\n          retention-days: 14\n          compression-level: 6\n';
 insert("new complete separate original597 artifact",raw.length,upload);
 const next=blocks(raw);need(next.map(x=>Object.keys(x.value).length).join(",")==="886,898,135,5","all final whole pin maps");
 for(let i=0;i<4;i++)for(const [name,pin] of Object.entries(old[i].value))need(JSON.stringify(next[i].value[name])===JSON.stringify(pin),"old complete pin retained "+name);
 for(let i=0;i<2;i++)for(const name of names)need(JSON.stringify(next[i].value[name])===JSON.stringify(added[name]),"same exact new input in each job "+name);
 need(raw.includes('    needs: "source_controls"\n    if: "${{ needs.source_controls.result == \'success\' }}"')
   &&raw.includes("    timeout-minutes: 60\n")&&raw.includes("    timeout-minutes: 360\n"),"original mandatory job dependency and complete deadlines");
 let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"complete inverse fragment");reverse=reverse.slice(0,e.character_offset)+e.before+reverse.slice(e.character_offset+e.after.length);}
 need(reverse===before,"complete workflow inverse");
 return {schema:"heptatorch.main3908.original597.complete-workflow-derivation.v1",before:U.identity(before),after:U.identity(raw),
   complete_after:raw,edits,whole_reverse_equal:true,old_pin_counts:[855,867,135,5],new_pin_counts:[886,898,135,5],
   all_original_pin_values_unchanged:true,added_paths:names,added_source_steps:1,added_native_steps:2,
   original_source_deadline_minutes:60,original_native_deadline_minutes:360,CPython_executed:false,native_executed:false,Torch_executed:false};
}
