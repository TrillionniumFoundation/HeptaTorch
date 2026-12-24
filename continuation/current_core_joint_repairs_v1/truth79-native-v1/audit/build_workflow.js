function buildJointTruthWorkflow(original, W) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const once=(s,a,b)=>{need(s.split(a).length===2,"exact workflow literal "+a.slice(0,70));return s.replace(a,b);};
 let out=original;
 out=once(out,"name: HIA four-repair complete two-cold builds","name: "+W.workflow_name);
 const begin=out.indexOf("    paths:\n"),end=out.indexOf("  workflow_dispatch:",begin);
 need(begin>=0&&end>begin,"exact original trigger interval");
 const trigger=[W.programs.support.path,W.programs.controller.path,W.programs.worker.path,W.programs.emit.path,W.self_path,W.workflow_path];
 out=out.slice(0,begin)+"    paths:\n"+trigger.map(p=>"      - '"+p+"'\n").join("")+out.slice(end);
 out=once(out,"    name: Same-job complete SOURCE and two original cold53 builds","    name: Same-job SOURCE cold53 twice and original truth79");
 out=once(out,"    timeout-minutes: 90\n","    timeout-minutes: 140\n");
 const paths=[...W.files.map(p=>p.path),W.self_path,W.workflow_path].sort();
 need(new Set(paths).size===paths.length,"unique full current checkout");
 const rx=/(          sparse-checkout: \|\n)((?:            \/[^\n]*\n)+)/g;
 let blocks=0;
 out=out.replace(rx,(whole,header,body)=>{blocks++;return blocks===1?header+paths.map(p=>"            /"+p+"\n").join(""):whole;});
 need(blocks===2,"both original fixed sparse checkouts");
 const marker="      - name: Emit one bounded console and retain every original whole output\n";
 const phase=[
"      - name: Run original truth79 SOURCE and native on this same joint image",
"        id: truth79",
"        timeout-minutes: 50",
"        shell: bash",
"        working-directory: .joint-cold-current",
"        run: |",
"          set -euo pipefail",
"          set +e",
'          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/.joint-cold-current/'+W.programs.controller.path+'" \\',
'            --repository "$GITHUB_WORKSPACE/.joint-cold-current" \\',
'            --input "$GITHUB_WORKSPACE/.joint-cold-current/'+W.self_path+'" \\',
"            --input-sha256 @JOINT_TRUTH_INPUT_SHA256@ \\",
'            --scope "$CURRENT_CORE_COLD_SCOPE" \\',
'            --output "$CURRENT_CORE_COLD_SCOPE/truth79" \\',
'            >"$CURRENT_CORE_COLD_SCOPE/truth79-controller.stdout" 2>"$CURRENT_CORE_COLD_SCOPE/truth79-controller.stderr"',
"          truth_code=$?",
"          set -e",
'          printf \'%s\\n\' "$truth_code" >"$CURRENT_CORE_COLD_SCOPE/truth79-controller.exit"',
'          exit "$truth_code"',
""
 ].join("\n");
 out=once(out,marker,phase+marker);
 const oldEmitter="continuation/current_core_joint_repairs_v1/cold-workflow-v1/emit_outputs.py";
 const oldInput="continuation/current_core_joint_repairs_v1/cold-workflow-v1/workflow-input.json";
 const emitAt=out.indexOf(marker),prefix=out.slice(0,emitAt),suffix=out.slice(emitAt);
 let emit=suffix;
 emit=once(emit,oldEmitter,W.programs.emit.path);
 emit=once(emit,oldInput,W.self_path);
 emit=once(emit,"59729467e607c72983e6b7716e9dc65df805604843c5b7784267b2f16ef013ae","@JOINT_TRUTH_INPUT_SHA256@");
 out=prefix+emit;
 out=once(out,"name: current-core-joint-cold-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}",
                 "name: current-core-joint-truth79-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}");
 need(out.split("@JOINT_TRUTH_INPUT_SHA256@").length===3,"exact two final input markers");
 return out;
}
