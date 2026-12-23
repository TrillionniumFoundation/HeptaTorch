function buildOwnerNativeWorkflow(B, I, H) {
 const old=B.workflow, rows=stepRows(old), pairs=[], beforeSteps=rows;
 function change(role,before,after){need(before!==after,"actual edit "+role);pairs.push([role,before,after]);}
 function replaceAll(raw,before,after){need(raw.includes(before),"present binding "+before);return raw.split(before).join(after);}
 function pinRows(pins){return pins.map(p=>"          "+p.sha256+"  "+p.path).join("\n");}
 function step(name,minutes,body,extra=""){return "      - name: "+name+"\n"+extra+"        timeout-minutes: "+minutes+"\n        working-directory: .frontend\n        shell: bash\n        run: |\n"+body.split("\n").map(x=>"          "+x).join("\n")+"\n";}
 function bindStep(raw,mapping){for(const [a,b] of mapping)raw=replaceAll(raw,a,b);return raw;}
 const oldOn=old.slice(old.indexOf("on:\n"),old.indexOf("\npermissions:\n"));
 change("HELD-manual-only-workflow-trigger",oldOn,"on:\n  workflow_dispatch:\n");
 change("separate-non-cancelling-concurrency","  group: hia-public4019-unified-native-v2-${{ github.ref }}","  group: hia-public4019-owner-repair-native-${{ github.ref }}");
 let check=rows[5].raw;
 for(const path of I.workflow_inputs){if(!check.includes("            /"+path+"\n"))check+="            /"+path+"\n";}
 if(!check.includes("            /"+I.workflow_path+"\n"))check+="            /"+I.workflow_path+"\n";
 change("complete-new-workflow-inputs-in-active-checkout",rows[5].raw,check);
 let compile=rows[9].raw;
 compile=bindStep(compile,[
 ["$RUNNER_TEMP/hia-public4019-unified-v2-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT","$RUNNER_TEMP/hia-public4019-owner-native-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"],
 ['mkdir -p "$UNION_SCOPE/mean" "$UNION_SCOPE/typed" "$UNION_SCOPE/join-source"',
  'mkdir -p "$UNION_SCOPE/join-source" "$UNION_SCOPE/collector-source" "$UNION_SCOPE/owner-pipeline-source"\n          export OWNER_COLLECTOR_SOURCE_DIR="$UNION_SCOPE/collector-source"\n          printf \'OWNER_COLLECTOR_SOURCE_DIR=%s\\n\' "$OWNER_COLLECTOR_SOURCE_DIR" >> "$GITHUB_ENV"'],
 [I.old_compile.path,I.compile.path],[I.old_compile.sha256,I.compile.sha256],
 [I.old_inventory.path,I.inventory.path],[I.old_inventory.sha256,I.inventory.sha256]
 ]);
 change("compile-both-whole-current-checkouts-and-inline-bodies",rows[9].raw,compile);
 const activation=step("Bind all six complete actual SOURCE parents while refusing this HELD activation",5,
 'set -euo pipefail\nsha256sum --check <<\'PINS\'\n'+pinRows([I.activation_program,I.activation_input]).replace(/^          /gm,"")+'\nPINS\n'
 +'timeout --signal=TERM --kill-after=30s 240s python3.12 -I -S -B '+I.activation_program.path+' \\\n'
 +'  --repository "$GITHUB_WORKSPACE/.frontend" \\\n'
 +'  --input "$GITHUB_WORKSPACE/.frontend/'+I.activation_input.path+'" --input-sha256 '+I.activation_input.sha256+' \\\n'
 +'  --output "$UNION_SCOPE/source-activation" \\\n'
 +'  >"$UNION_SCOPE/source-activation.stdout" 2>"$UNION_SCOPE/source-activation.stderr"',
 '        id: unified_source_activation\n');
 change("six-whole-source-parent-explicit-HELD-guard",rows[10].raw,activation);
 const pipe=stepRows(B.pipeline);
 let pipeline="";
 for(const index of [2,3,4]){
  let raw=pipe[index].raw.replace("        shell: bash\n","        working-directory: .frontend\n        shell: bash\n");
  if(index===4){
   raw=raw.replace('directory=Path(".scalar-index-owner-pipeline-source-proof")','directory=Path(os.environ["UNION_SCOPE"])/"owner-pipeline-source"');
  }else{
   raw=raw.replace('"$PWD/.scalar-index-owner-pipeline-source-proof/owner-controls/source-report.json"','"$UNION_SCOPE/owner-pipeline-source/owner-controls/source-report.json"');
   raw=raw.replace(/\.scalar-index-owner-pipeline-source-proof\/([A-Za-z0-9.\/-]+)/g,'"$UNION_SCOPE/owner-pipeline-source/$1"');
  }
  need(!raw.includes(".scalar-index-owner-pipeline-source-proof"),"pipeline all execution targets rebound");
  pipeline+=raw;
 }
 change("original95-Owner-and-complete-pipeline-SOURCE-before-HIA",rows[11].raw,pipeline);
 const layout=stepRows(B.layout);
 let coordinator=layout[2].raw.replace("        shell: bash\n","        working-directory: .frontend\n        shell: bash\n");
 const gate=step("Read all seven direct native SOURCE locations and exact canonical report",6,
 'set -euo pipefail\nsha256sum --check <<\'PINS\'\n'+I.source_gate.sha256+'  '+I.source_gate.path+'\nPINS\n'
 +'timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B '+I.source_gate.path+' \\\n'
 +'  >"$UNION_SCOPE/collector-source-gate.stdout" 2>"$UNION_SCOPE/collector-source-gate.stderr"');
 change("all-seven-source-producers-in-original-native-directories",rows[12].raw,coordinator+gate);
 let diagnostic=stepRows(B.diagnostic)[1].raw;
 diagnostic=diagnostic.replace("        shell: bash\n","        working-directory: .frontend\n        shell: bash\n");
 diagnostic=replaceAll(diagnostic,'"$RUNNER_TEMP/hia-owner-current-stopped-failure-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"','"$UNION_SCOPE/diagnostic-source"');
 diagnostic=replaceAll(diagnostic,'--repository "$GITHUB_WORKSPACE"','--repository "$GITHUB_WORKSPACE/.frontend"');
 diagnostic=replaceAll(diagnostic,'--input "$GITHUB_WORKSPACE/continuation/','--input "$GITHUB_WORKSPACE/.frontend/continuation/');
 change("fresh-current-stopped-diagnostic28-and-four-producer-bindings",rows[13].raw,diagnostic);
 const sourceReadback=step("Run all42 actual provenance and five exact helper-boundary controls before HIA",20,
 'set -euo pipefail\nsha256sum --check <<\'PINS\'\n'
 +pinRows([I.readback_source,I.reduction_join,I.unified_join,I.completion]).replace(/^          /gm,"")+'\nPINS\n'
 +'timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B '+I.readback_source.path+' \\\n'
 +'  --repository "$GITHUB_WORKSPACE/.frontend" --scope "$UNION_SCOPE" --output "$UNION_SCOPE/join-source/owner-bindings.json" \\\n'
 +'  >"$UNION_SCOPE/join-source.stdout" 2>"$UNION_SCOPE/join-source.stderr"\n'
 +'timeout --signal=TERM --kill-after=30s 180s python3.12 -I -S -B '+I.reduction_join.path+' source \\\n'
 +'  --repository "$GITHUB_WORKSPACE/.frontend" --output "$UNION_SCOPE/join-source/reductions.json" \\\n'
 +'  >>"$UNION_SCOPE/join-source.stdout" 2>>"$UNION_SCOPE/join-source.stderr"\n'
 +'timeout --signal=TERM --kill-after=30s 180s python3.12 -I -S -B '+I.unified_join.path+' source \\\n'
 +'  --repository "$GITHUB_WORKSPACE/.frontend" --output "$UNION_SCOPE/join-source/unified.json" \\\n'
 +'  >>"$UNION_SCOPE/join-source.stdout" 2>>"$UNION_SCOPE/join-source.stderr"\n'
 +'timeout --signal=TERM --kill-after=30s 120s python3.12 -I -S -B '+I.completion.path+' \\\n'
 +'  >"$UNION_SCOPE/source-stage-completion.stdout" 2>"$UNION_SCOPE/source-stage-completion.stderr"',
 '        id: union_source\n');
 change("all-nine-fresh-source-reports-required-before-any-HIA",rows[14].raw,sourceReadback);
 const emitterMap=[
 [I.old_emitter.path,I.emitter.path],[I.old_emitter.sha256,I.emitter.sha256],
 ["$RUNNER_TEMP/hia-public4019-unified-v2-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT","$RUNNER_TEMP/hia-public4019-owner-native-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"]];
 change("source-evidence-emitter-new-complete-roles",rows[15].raw,bindStep(rows[15].raw,emitterMap));
 let prep=rows[24].raw.replace("Reconstruct the numerical successor and all four whole parent routes with original SOURCE guards","Reconstruct the exact Owner successor and all original full source routes");
 prep=bindStep(prep,[[I.old_prepare.path,I.prepare.path],[I.old_prepare.sha256,I.prepare.sha256],[I.old_build_fixture.path,I.build_fixture.path],[I.old_build_fixture.sha256,I.build_fixture.sha256]]);
 change("exact-current-Owner-preparation",rows[24].raw,prep);
 let build=rows[25].raw;
 build=bindStep(build,[[I.old_gate.path,I.gate.path],[I.old_gate.sha256,I.gate.sha256],[I.old_build.path,I.build.path],[I.old_build.sha256,I.build.sha256],[I.old_build_fixture.path,I.build_fixture.path],[I.old_build_fixture.sha256,I.build_fixture.sha256]]);
 change("one-exact-current-two-cold-build-and-original-probe",rows[25].raw,build);
 let launcher=bindStep(rows[54].raw,[[I.old_launcher.path,I.launcher.path],[I.old_launcher.sha256,I.launcher.sha256]]);
 const stopped=step("Retain exact stopped failures and complete scalar Owner request evidence",15,
 'set -euo pipefail\nsha256sum --check <<\'PINS\'\n'+pinRows([I.diagnostic_consumer,I.diagnostic_input]).replace(/^          /gm,"")+'\nPINS\n'
 +'set +e\ntimeout --signal=TERM --kill-after=30s 600s python3.12 -I -S -B '+I.diagnostic_consumer.path+' \\\n'
 +'  --repository "$GITHUB_WORKSPACE/.frontend" --input "$GITHUB_WORKSPACE/.frontend/'+I.diagnostic_input.path+'" \\\n'
 +'  --input-sha256 '+I.diagnostic_input.sha256+' --scope "$UNION_SCOPE" \\\n'
 +'  --output "$UNION_SCOPE/stopped-failure-diagnostics" \\\n'
 +'  >"$UNION_SCOPE/stopped-failure-diagnostics.stdout" 2>"$UNION_SCOPE/stopped-failure-diagnostics.stderr"\n'
 +'stopped_exit=$?\nset -e\n'
 +'printf \'{\"schema\":\"heptatorch.scalar-owner.stopped-failure.exit.v1\",\"exit_code\":%s,\"deadline_seconds\":600,\"kill_after_seconds\":30,\"old_failure_reclassified\":false}\\n\' \\\n'
 +'  "$stopped_exit" >"$UNION_SCOPE/stopped-failure-diagnostics.exit.json"\nexit "$stopped_exit"',
 '        id: stopped_native_diagnostics\n        if: ${{ always() && !cancelled() && steps.stopped_source.outcome == \'success\' && steps.unified_collectors.outcome != \'skipped\' }}\n');
 change("original-seven-bounded-collectors-plus-stopped-file-diagnostics",rows[54].raw,launcher+stopped);
 let join=rows[55].raw;
 for(const key of ["core_join","public_join","reduction_join","unified_join"])
  join=bindStep(join,[[I["old_"+key].path,I[key].path],[I["old_"+key].sha256,I[key].sha256]]);
 change("all-original-native-comparators-and-Owner-readbacks",rows[55].raw,join);
 change("native-evidence-emitter-new-complete-roles",rows[56].raw,bindStep(rows[56].raw,emitterMap));
 let archive=bindStep(rows[57].raw,[[I.old_archive.path,I.archive.path],[I.old_archive.sha256,I.archive.sha256],[I.old_inventory.path,I.inventory.path],[I.old_inventory.sha256,I.inventory.sha256]]);
 change("single-shared-build-full-PAX-archive",rows[57].raw,archive);
 change("raw-fallback-current-native-scope-only",rows[60].raw,replaceAll(rows[60].raw,"/hia-public4019-unified-v2-${{ github.run_id }}-${{ github.run_attempt }}/","/hia-public4019-owner-native-${{ github.run_id }}-${{ github.run_attempt }}/"));
 const route=literalRoute(old,pairs,H);
 const currentRows=stepRows(route.raw);
 const changed=new Set([5,9,10,11,12,13,14,15,24,25,54,55,56,57,60]);
 const retained=beforeSteps.map((r,i)=>({r,i})).filter(x=>!changed.has(x.i));
 need(retained.every(x=>route.raw.includes(x.r.raw)),"every whole original unaffected step");
 need(route.raw.slice(route.raw.indexOf("  transport_source:"),route.raw.indexOf("\n  native:"))===old.slice(old.indexOf("  transport_source:"),old.indexOf("\n  native:")),"whole original transport job");
 need(route.raw.indexOf("id: union_source")<route.raw.indexOf("Compile exact sources and execute finite SOURCE activation controls"),"all new gates precede original HIA source chain");
 return {raw:route.raw,route,retained_steps:retained.map(x=>({original_index:x.i,name:x.r.name,...H.identity(x.r.raw)})),
         step_count:currentRows.length,workflow_embedded_python:embedded(route.raw,10).map(H.identity),
         original_transport_job:H.identity(old.slice(old.indexOf("  transport_source:"),old.indexOf("\n  native:")))};
}
