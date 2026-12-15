function generate(p){
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const old=p.parent, edits=[];let w=old;
 function edit(label,before,after,count=1){need(before!==after,label+" differs");need(w.split(before).length-1===count,label+" occurrences");w=w.split(before).join(after);edits.push({label,before,after,count});}
 const workflow=".github/workflows/transpose2044-bool-integrated.yml",base="tools/ci/transpose_bool2044_integrated_v1",root="transpose2044-bool-integrated-ci";
 const oldRoot="typed-autograd217-version-layout-ci";
 edit("isolated namespace",oldRoot,root,old.split(oldRoot).length-1);
 edit("evidence namespace","typed-autograd217-version-layout-evidence","transpose2044-bool-integrated-evidence",w.split("typed-autograd217-version-layout-evidence").length-1);
 edit("workflow file identity",".github/workflows/typed-autograd217-version-layout-native.yml",workflow,w.split(".github/workflows/typed-autograd217-version-layout-native.yml").length-1);
 edit("workflow name","name: Repaired typed autograd217 original4 native and official comparison","name: Bool2044 same-image144 transpose plus4 and12 typed autograd");
 edit("concurrency group","group: typed-autograd217-version-layout-native-","group: transpose2044-bool-integrated-");
 edit("job identity","  original4-on-repaired-native:","  transpose144-autograd4-boundary12:");
 const paths=[workflow,...Object.keys(p.expected)].sort();
 const start=w.indexOf("    paths:\n"),end=w.indexOf("  workflow_dispatch:\n",start);
 edit("exact complete input triggers",w.slice(start,end),"    paths:\n"+paths.map(x=>"      - "+x+"\n").join(""));
 const m=/          expected = (\{[^\n]+\})\n/.exec(w);need(m,"original full source pin table");
 edit("complete78 frozen input pins",m[1],JSON.stringify(p.expected));
 edit("source counts","assert len(result) == 38 and modules == 29","assert len(result) == 78 and modules == 55");
 edit("source status","PASS_COMPLETE38_SOURCES_AND29_PYTHON_AST","PASS_COMPLETE78_SOURCES_AND55_PYTHON_AST");
 edit("source step id","      - name: Verify all fixed sources and Python syntax without imports\n        run: |","      - name: Verify all78 fixed sources and55 Python bodies without imports\n        id: source\n        run: |");
 const coldStart=w.indexOf("      - name: Build37 fresh objects and bind the actual repaired ELF\n"),coldEnd=w.indexOf("      - name: Execute the original four lifecycle",coldStart);
 edit("own exact Bool source37 object cold",w.slice(coldStart,coldEnd),
`      - name: Build37 fresh objects from the actual Bool2044 source
        id: cold
        run: |
          python3.12 -I -S -B tools/ci/transpose_bool2044_cold_discovery_v1/build.py \\
            --repository "$GITHUB_WORKSPACE" \\
            --source "$GITHUB_WORKSPACE/tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta" \\
            --source-sha256 "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a" --source-bytes 6413558 \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/cold"
      - name: Reproduce the repaired original15 source package
        id: parent_derive
        run: |
          python3.12 -I -S -B tools/current_runtime/typed_autograd217_version_layout_v1/derive.py \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/parent15"
      - name: Freeze all35 runtime sources to the same actual new image
        id: bound
        run: |
          python3.12 -I -S -B tools/ci/transpose_bool2044_integrated_v1/freeze_autograd_entry.py \\
            --parent "$RUNNER_TEMP/transpose2044-bool-integrated-ci/parent15" \\
            --reference "$GITHUB_WORKSPACE/tools/current_runtime/typed_autograd217_version_layout_v1/reference217-v1" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries" \\
            --binary-sha256 "061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14" --binary-bytes 7864320
          python3.12 -I -S -B tests/transpose_copy168_bool2044_v1/freeze_entry.py \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/transpose-entry" \\
            --binary-sha256 "061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14" --binary-bytes 7864320
          python3.12 -I -S -B tools/ci/transpose_bool2044_integrated_v1/verify_integrated.py \\
            --root "$RUNNER_TEMP/transpose2044-bool-integrated-ci" --repository "$GITHUB_WORKSPACE" --phase bound
      - name: Execute original72 transpose cases both release orders and16 protocol controls
        id: native72
        if: \${{ !cancelled() && steps.bound.outcome == 'success' }}
        run: |
          python3.12 -I -S -B "$RUNNER_TEMP/transpose2044-bool-integrated-ci/transpose-entry/qualify.py" \\
            --build "$RUNNER_TEMP/transpose2044-bool-integrated-ci/cold/native" \\
            --binary "$RUNNER_TEMP/transpose2044-bool-integrated-ci/cold/native/heptatorch" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/native72"
`);
 const n4Start=w.indexOf("      - name: Execute the original four lifecycle"),n4End=w.indexOf("      - name: Install fixed official Torch",n4Start);
 const old4=w.slice(n4Start,n4End);let new4=old4.replace("        id: native4\n","        id: native4\n        if: \${{ !cancelled() && steps.bound.outcome == 'success' }}\n").replace("tools/current_runtime/typed_autograd217_version_layout_v1/fixed4/qualify.py",'"$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries/typed/fixed4/qualify.py"');
 new4+=`      - name: Execute the separate12 exact layouts and empty-view cases
        id: native12
        if: \${{ !cancelled() && steps.bound.outcome == 'success' }}
        run: |
          python3.12 -I -S -B "$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries/typed/boundary12/qualify.py" \\
            --build "$RUNNER_TEMP/transpose2044-bool-integrated-ci/cold/native" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/native12"
      - name: Replay every separate12 frame and Owner and all17 fields
        id: replay12
        if: \${{ !cancelled() && steps.native12.outcome == 'success' }}
        run: |
          python3.12 -I -S -B "$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries/typed/boundary12/replay.py" \\
            --build "$RUNNER_TEMP/transpose2044-bool-integrated-ci/cold/native" \\
            --native "$RUNNER_TEMP/transpose2044-bool-integrated-ci/native12" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/replay12"
`;
 edit("same image original4 and separate12 independent gates",old4,new4);
 edit("private official environment requires admitted new image","if: \${{ !cancelled() && steps.cold.outcome == 'success' }}\n        run: |\n          python3.12 -m venv","if: \${{ !cancelled() && steps.bound.outcome == 'success' }}\n        run: |\n          python3.12 -m venv");
 const refMarker="      - name: Collect the original four typed AD cases under independent private custody\n";
 edit("retain independent original72 official collector",refMarker,
`      - name: Collect original72 reference recipes and both releases under full private custody
        id: reference72
        if: \${{ !cancelled() && steps.install_reference.outcome == 'success' }}
        run: |
          python3.12 -I -S -B tests/transpose_copy168_common2019_v1/collect.py \\
            --repository "$GITHUB_WORKSPACE" \\
            --prefix "$RUNNER_TEMP/transpose2044-bool-integrated-ci/private-reference" \\
            --copied-manifest "$RUNNER_TEMP/transpose2044-bool-integrated-ci/private-copy-manifest.json" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/transpose-reference"
`+refMarker);
 const compareMarker="      - name: Replay all original native records and compare every17-field observation\n";
 edit("independent strict144 comparison",compareMarker,
`      - name: Compare all144 actual transpose lifetimes and strict17 fields
        id: comparison72
        if: \${{ !cancelled() && steps.native72.outcome == 'success' && steps.reference72.outcome == 'success' }}
        run: |
          reference_root="$RUNNER_TEMP/transpose2044-bool-integrated-ci/transpose-reference"
          reference_report_sha="$(python3.12 -I -S -B -c 'import json,sys; from pathlib import Path; r=json.loads(Path(sys.argv[1]).read_bytes()); assert r["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"; print(r["reference"]["observer_report"]["sha256"])' "$reference_root/report.json")"
          observations_sha="$(python3.12 -I -S -B -c 'import json,sys; from pathlib import Path; r=json.loads(Path(sys.argv[1]).read_bytes()); assert r["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"; print(r["reference"]["observations"]["sha256"])' "$reference_root/report.json")"
          python3.12 -I -S -B "$RUNNER_TEMP/transpose2044-bool-integrated-ci/transpose-entry/compare-reference.py" \\
            --native "$RUNNER_TEMP/transpose2044-bool-integrated-ci/native72" \\
            --reference "$reference_root/reference" \\
            --reference-report-sha256 "$reference_report_sha" \\
            --reference-observations-sha256 "$observations_sha" \\
            --output "$RUNNER_TEMP/transpose2044-bool-integrated-ci/comparison72.json"
`+compareMarker);
 edit("bound complete original4 reader","python3.12 -I -S -B tools/current_runtime/typed_autograd217_version_layout_v1/reference217-v1/compare-reference.py","python3.12 -I -S -B \"$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries/reference4/compare-reference.py\"");
 edit("same actual original4 gate for pure replay",'--gate "$GITHUB_WORKSPACE/tools/current_runtime/typed_autograd217_version_layout_v1/fixed4/qualify.py"','--gate "$RUNNER_TEMP/transpose2044-bool-integrated-ci/entries/typed/fixed4/qualify.py"');
 const oldNames="('native4/report.json', 'native4/failure.json', 'autograd-reference/report.json', 'autograd-reference/failure.json', 'comparison4/report.json', 'comparison4/failure.json')";
 const allNames="('native72/report.json', 'native72/failure.json', 'transpose-reference/report.json', 'comparison72.json', 'native4/report.json', 'native4/failure.json', 'autograd-reference/report.json', 'autograd-reference/failure.json', 'comparison4/report.json', 'comparison4/failure.json', 'native12/report.json', 'native12/failure.json', 'replay12/report.json', 'replay12/failure.json')";
 edit("print all three actual families and complete differences",oldNames,allNames);
 const afterStart=w.indexOf("      - name: Rebind every117 cold artifact and all38 source bodies after execution\n"),afterEnd=w.indexOf("      - name: Preserve every fresh build",afterStart);
 edit("whole after-binding plus strict integrated result",w.slice(afterStart,afterEnd),
`      - name: Rebind all117 cold artifacts all78 inputs and35 derived sources after execution
        id: after
        if: \${{ !cancelled() && steps.bound.outcome == 'success' }}
        run: |
          python3.12 -I -S -B tools/ci/transpose_bool2044_integrated_v1/verify_integrated.py \\
            --root "$RUNNER_TEMP/transpose2044-bool-integrated-ci" --repository "$GITHUB_WORKSPACE" --phase after
      - name: Require every strict144 plus4 plus12 result on this exact image
        id: integrated
        if: \${{ !cancelled() && steps.after.outcome == 'success' }}
        run: |
          python3.12 -I -S -B tools/ci/transpose_bool2044_integrated_v1/verify_integrated.py \\
            --root "$RUNNER_TEMP/transpose2044-bool-integrated-ci" --repository "$GITHUB_WORKSPACE" --phase results
`);
 edit("archive new cold helper and source freezer","            --include workspace/tools/ci/caller2044_cold_discovery_v1 \\","            --include workspace/tools/ci/transpose_bool2044_cold_discovery_v1 \\\n            --include workspace/tools/ci/transpose_bool2044_integrated_v1 \\\n            --include workspace/tools/current_runtime/transpose_copy168_bool2044_v1 \\\n            --include workspace/tests/transpose_copy168_bool2044_v1 \\\n            --include workspace/tests/transpose_copy168_common2019_v1 \\");
 edit("artifact namespace","name: typed-autograd217-version-layout-\${{","name: transpose2044-bool-integrated-\${{",2);
 edit("summary title","Repaired autograd217 original4 evidence:","Bool2044 same-image144 plus4 plus12 evidence:");
 const oldScope="Scope: repaired c068 source and exact97fa ELF, a fresh37-object build, original4 native lifecycle and Owner cases, and independent official Torch with unchanged98/466/7922 comparison. Artifact availability does not override any failed native or comparison step. General AD, full PyTorch qualification and separate12 boundary cases remain outside this workflow.";
 const newScope="Scope: exact Bool2044 source7658d895 and actual061d6502 ELF, fresh37 objects plus one link and all117 artifacts; original72 transpose cases in two release orders and strict168912-field comparison; original4 typed AD native and complete98/466/7922 replay/comparison; separate12 full168/588/564x17 native and pure replay against unchanged recorded official observations. All numeric and Owner predicates remain strict. Artifact availability never overrides failure. General AD and full PyTorch qualification remain outside this finite result.";
 edit("precise same-image scope",oldScope,newScope);
 let inverse=w;for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.count,"inverse unique "+e.label);inverse=inverse.split(e.after).join(e.before);}need(inverse===old,"complete workflow inverse");
 return{workflow:w,edits,paths,source_files:Object.keys(p.expected).length,Python_sources:Object.keys(p.expected).filter(p=>p.endsWith(".py")).length};
}