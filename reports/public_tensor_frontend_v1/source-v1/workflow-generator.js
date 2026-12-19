function composePublicTensorWorkflow(input,U){
 const checks=[],edits=[];
 function need(x,label){checks.push({label,pass:!!x});if(!x)throw Error(label);}
 function pin(raw,p,label){need(typeof raw==="string"&&JSON.stringify(U.identity(raw))===JSON.stringify(p),label);}
 function change(raw,a,b,label,all=false){const at=raw.indexOf(a),count=raw.split(a).length-1;need(at>=0&&(all||count===1),label+" exact occurrences");need(!raw.includes(b)||b.includes(a),label+" replacement distinct");const out=all?raw.split(a).join(b):raw.slice(0,at)+b+raw.slice(at+a.length);edits.push({label,offset:at,occurrences:count,all,before:a,after:b,whole_before:U.identity(raw),whole_after:U.identity(out)});need((all?out.split(b).join(a):out.slice(0,at)+a+out.slice(at+b.length))===raw,label+" complete inverse");return out;}
 function parts(raw,n,label){const m=[...raw.matchAll(/^      -(?: name: ([^\n]+)\n|\n        name: ([^\n]+)\n)/gm)];need(m.length===n,label+" original count");return {header:raw.slice(0,m[0].index),steps:m.map((x,i)=>({name:x[1]||x[2],raw:raw.slice(x.index,m[i+1]?.index??raw.length)}))};}
 pin(input.original_dtype_workflow,{bytes:78407,sha256:"2c0f717c0410ca44ae189bcb9c79a2dfd8ee7a9360a62ff9a1ade03c165d6719"},"whole original dtype workflow");
 pin(input.original_native_workflow,{bytes:46715,sha256:"9de23f8b2f5a0cfa65b79d143a2965db60ffb9dcf6d15828ff4456c65e9c0b39"},"whole original main3777 workflow");
 const contract=JSON.parse(input.complete_contract);
 need(Object.keys(input.complete_production_files).length===15&&Object.keys(contract.production_files).length===15,"fifteen complete base sources");
 for(const [p,raw]of Object.entries(input.complete_production_files))pin(raw,contract.production_files[p],"complete current "+p);
 const dtype=parts(input.original_dtype_workflow,32,"dtype"),native=parts(input.original_native_workflow,15,"native");
 const ds=dtype.steps.map(x=>x.raw),ns=native.steps.map(x=>x.raw);
 ds[7]=change(ds[7],"          ref: ${{ github.sha }}\n","          ref: 51534c0901e48121d7b66133e168fcae704d5f80\n","dtype fixed unchanged package");
 const archiveAddition=String.raw`          tensor_output = runner / "hia-public-tensor-frontend"
          tensor_output.mkdir(parents=True, exist_ok=True)
          includes += ["runner-temp/hia-public-tensor-frontend"]
          tensor_paths = [".tensor-source/tools/public_tensor_frontend_v1",
              ".tensor-source/tests/public_tensor_frontend_v1",
              ".tensor-source/.github/workflows/hia-public-tensor-frontend.yml",
              ".tensor-native/.github/workflows/hia-main3777-qualified-streamed-linker-native.yml",
              ".tensor-native/tools/current_runtime/main3777_streamed_linker_native_v1",
              ".tensor-native/tools/current_runtime/main3777_streamed_linker_source_v1"]
          tensor_present = [name for name in tensor_paths if (workspace / name).exists()]
          tensor_missing = [name for name in tensor_paths if not (workspace / name).exists()]
          includes += ["workspace/" + name for name in tensor_present]
          native_archive = runner / "hia-main3777-qualified-streamed-artifact"
          if native_archive.exists():
              includes += ["runner-temp/hia-main3777-qualified-streamed-artifact"]
          (tensor_output / "archive-source-custody.json").write_text(json.dumps(dict(
              schema="heptatorch.public.tensor-archive-source-custody.v1",
              present_complete_paths=tensor_present, absent_paths_preserved=tensor_missing,
              original_complete_native_archive_present=native_archive.exists(),
              qualification="transport-only", failed_computation_reclassified=False),
              sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
`;
 ds[28]=change(ds[28],'          upstream = workspace / "upstream"\n',archiveAddition+'          upstream = workspace / "upstream"\n',"complete Tensor and native archive inclusion");
 for(let i=0;i<ns.length;i++){
  let s=ns[i];
  if(i===0)s=change(s,'          ref: "${{ github.sha }}"\n','          ref: "060b3dfc11da2e080508d7a435a65191207e0097"\n          path: ".tensor-native"\n',"native fixed producer separate checkout");
  if(s.includes("        run: |\n"))s=change(s,"        run: |\n","        working-directory: .tensor-native\n        run: |\n","native "+(i+1)+" working root");
  for(const m of [...s.matchAll(/^        id: "([^"]+)"\n/gm)])s=change(s,m[0],'        id: "tensor_native_'+m[1]+'"\n',"native "+(i+1)+" step id");
  for(const old of ["steps.upload.","steps.retry."])if(s.includes(old))s=change(s,old,old.replace("steps.","steps.tensor_native_"),"native "+(i+1)+" reference "+old,true);
  ns[i]=s;
 }
 let header=dtype.header;
 header=change(header,"name: Public HeptaTorch dtype entry with complete original native regression\n","name: Public HeptaTorch Tensor entry through complete original dtype and main3777 native gates\n","new workflow name");
 header=change(header,"      - .github/workflows/hia-public-dtype-frontend.yml\n      - heptatorch/**\n      - tools/public_dtype_frontend_v1/**\n      - tests/public_dtype_frontend_v1/**\n","      - .github/workflows/hia-public-tensor-frontend.yml\n      - tools/public_tensor_frontend_v1/**\n      - tests/public_tensor_frontend_v1/**\n","independent triggers");
 header=change(header,"  group: hia-public-dtype-frontend-${{ github.ref }}\n","  group: hia-public-tensor-frontend-${{ github.ref }}\n","independent concurrency");
 header=change(header,"  two-cold-native-objects:\n","  tensor:\n","independent job");
 const newSteps={};
 newSteps.checkout=[
 "      - name: Check out complete new Tensor source without changing original producer roots",
 "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
 "        with:","          ref: ${{ github.sha }}","          path: .tensor-source",
 "          persist-credentials: false","          fetch-depth: 1","          filter: blob:none",
 "          sparse-checkout-cone-mode: false","          sparse-checkout: |",
 "            /tools/public_tensor_frontend_v1/","            /tests/public_tensor_frontend_v1/",
 "            /.github/workflows/hia-public-tensor-frontend.yml","",""].join("\n");
 const pins=Object.fromEntries(Object.entries(input.complete_production_files).map(([p,r])=>[p,U.identity(r)]));
 pins["tools/public_tensor_frontend_v1/contract.json"]=U.identity(input.complete_contract);
 newSteps.source=String.raw`      - name: Bind every Tensor source and current four-argument Owner interface
        run: |
          set -euo pipefail
          python3.12 -I -S -B - <<'PY'
          import ast, hashlib, json
          from pathlib import Path
          root = Path('.tensor-source').resolve()
          pins = `+JSON.stringify(pins)+String.raw`
          for name, expected in pins.items():
              path = root / name
              assert path.is_file() and not path.is_symlink(), name
              raw = path.read_bytes()
              assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected, name
              if name.endswith('.py'):
                  ast.parse(raw, filename=str(path))
                  compile(raw, str(path), 'exec', dont_inherit=True, optimize=0)
          print(json.dumps(dict(status='PASS_COMPLETE_PUBLIC_TENSOR_SOURCE_PINS', files=len(pins), native_executed=False), sort_keys=True))
          PY
          python3.12 -I -S -B .tensor-source/tests/public_tensor_frontend_v1/check.py \
            --dtype-frontend "$GITHUB_WORKSPACE/.frontend" \
            --native-producer "$GITHUB_WORKSPACE/.tensor-native" \
            --output "$RUNNER_TEMP/hia-public-tensor-frontend/source.json"

`;
 newSteps.install=String.raw`      - name: Install Tensor bindings into the fully qualified unchanged public dtype package
        run: |
          set -euo pipefail
          python3.12 -I -S -B .tensor-source/tools/public_tensor_frontend_v1/install.py \
            --legacy-root "$GITHUB_WORKSPACE" \
            --dtype-frontend "$GITHUB_WORKSPACE/.frontend" \
            --dtype-installation "$RUNNER_TEMP/hia-public-dtype-frontend/installation/installation.json" \
            --dtype-qualification "$RUNNER_TEMP/hia-public-dtype-frontend/qualification.json" \
            --output "$RUNNER_TEMP/hia-public-tensor-frontend/installation"

`;
 newSteps.run=String.raw`      - name: Execute ordinary Tensor creation add query read release and persistent Owner lifetimes on both fresh images
        run: |
          set -euo pipefail
          python3.12 -I -S -B .tensor-source/tests/public_tensor_frontend_v1/run.py \
            --installation "$RUNNER_TEMP/hia-public-tensor-frontend/installation/installation.json" \
            --build "$RUNNER_TEMP/hia-main3777-qualified-streamed" \
            --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" \
            --output "$RUNNER_TEMP/hia-public-tensor-frontend/application"

`;
 newSteps.readback=String.raw`      - name: Re-read all original Tensor wire bytes full Owner rollback and complete process lifetimes
        run: |
          set -euo pipefail
          python3.12 -I -S -B .tensor-source/tests/public_tensor_frontend_v1/readback.py \
            --installation "$RUNNER_TEMP/hia-public-tensor-frontend/installation/installation.json" \
            --application "$RUNNER_TEMP/hia-public-tensor-frontend/application" \
            --output "$RUNNER_TEMP/hia-public-tensor-frontend/qualification.json"

`;
 const sequence=[...ds.slice(0,9),...ns.slice(0,3),newSteps.checkout,newSteps.source,ns[3],...ds.slice(9,28),...ns.slice(4,11),newSteps.install,newSteps.run,newSteps.readback,...ns.slice(11),...ds.slice(28)];
 const workflow=header+sequence.join(""),parsed=parts(workflow,52,"combined");
 need(parsed.steps.length===sequence.length&&parsed.steps.every((x,i)=>x.raw===sequence[i]),"complete step concatenation");
 for(let i=0;i<32;i++)need(workflow.includes(ds[i]),"dtype step present "+(i+1));
 for(let i=0;i<15;i++)need(workflow.includes(ns[i]),"native step present "+(i+1));
 need(ds.filter((s,i)=>s===dtype.steps[i].raw).length===30,"thirty complete dtype steps unchanged");
 need(ns[1]===native.steps[1].raw&&ns[2]===native.steps[2].raw,"two native dependency checkouts unchanged");
 for(let i=0;i<15;i++){let r=ns[i];r=r.replace('          ref: "060b3dfc11da2e080508d7a435a65191207e0097"\n          path: ".tensor-native"\n','          ref: "${{ github.sha }}"\n');r=r.replace("        working-directory: .tensor-native\n","");r=r.replace(/        id: "tensor_native_([^"]+)"\n/g,'        id: "$1"\n');r=r.replace(/steps\.tensor_native_(upload|retry)\./g,"steps.$1.");need(r===native.steps[i].raw,"whole native inverse "+(i+1));}
 need(ds[7].replace("          ref: 51534c0901e48121d7b66133e168fcae704d5f80\n","          ref: ${{ github.sha }}\n")===dtype.steps[7].raw,"whole dtype checkout inverse");
 need(ds[28].replace(archiveAddition,"")===dtype.steps[28].raw,"whole dtype archive inverse");
 const ids=[...workflow.matchAll(/^        id: "?([^"\n]+)"?\n/gm)].map(x=>x[1]);need(new Set(ids).size===ids.length,"unique complete step ids");const known=new Set(ids);for(const m of workflow.matchAll(/\bsteps\.([A-Za-z0-9_-]+)\./g))need(known.has(m[1]),"step reference exists "+m[1]);
 need(!header.includes("runner."),"job context has no runner context");
 for(const phase of ["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"])need(workflow.split(" --phase "+phase+" --base ").length-1===1,"one unchanged native phase "+phase);
 need(workflow.includes("timeout-minutes: 360")&&workflow.includes("runs-on: ubuntu-24.04"),"original runner and deadline");
 need(Object.keys(pins).length===16,"sixteen current source pins");
 return{schema:"heptatorch.public.tensor-workflow-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_workflow:workflow,workflow_identity:U.identity(workflow),complete_original_dtype_workflow:input.original_dtype_workflow,complete_original_native_workflow:input.original_native_workflow,complete_original_dtype_steps:dtype.steps,complete_original_native_steps:native.steps,complete_derived_dtype_steps:ds,complete_derived_native_steps:ns,complete_new_steps:newSteps,complete_archive_addition:archiveAddition,complete_source_pins:pins,complete_edits:edits,complete_checks:checks,planned_steps:52,original_dtype_steps_unchanged:30,actual_Python_or_native_executed:false,qualification:"SOURCE_ONLY"};
}
