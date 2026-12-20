function reviewAutogradActualFailureRepair(input,U) {
  const checks=[], evidence=[], equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label,detail) {
    if(!ok){const e=new Error("Autograd repair peer: "+label);e.complete_checks=checks;e.detail=detail;throw e;}
    checks.push({check:label,status:"PASS"});
  }
  function whole(raw,pin,label) {
    need(typeof raw==="string"&&equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),label);
    evidence.push({label,blob_sha:pin.blob_sha,identity:U.identity(raw)});
    return raw;
  }
  const ready=JSON.parse(whole(input.complete_root_ready,input.root_ready_pin,"whole frozen repair Ready"));
  need(ready.status==="SOURCE_READY_PENDING_PEER_AND_ACTUAL_CPYTHON"&&ready.production_rows.length===4
    &&ready.new_regression_rows.length===2&&ready.unchanged_whole_dependencies.length===8,"exact source-only 4+2+8 population");
  const rows=[...ready.production_rows,...ready.new_regression_rows,ready.complete_derivation,ready.root_source_review,...ready.unchanged_whole_dependencies];
  const files={};
  for(const row of rows) {
    const stored=input.complete_sources[row.path];
    need(stored&&equal(stored.pin,row),"exact frozen input row "+row.path);
    files[row.path]=whole(stored.raw,row,"whole received "+row.path);
  }
  const extra={};
  for(const [label,row] of Object.entries(input.complete_additional_sources))extra[label]=whole(row.raw,row.pin,"whole additional source "+label);
  const lineagePath="tests/public_tensor_autograd_main3908_frontend_v1/source_lineage.py";
  const contractPath="tools/public_tensor_autograd_main3908_frontend_v1/contract.json";
  const wf3908=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
  const wf3777=".github/workflows/hia-public-tensor-autograd-frontend.yml";
  const regressionPath="tests/public_tensor_autograd_actual_failures_v1/check_repair.py";
  const regressionWF=".github/workflows/hia-public-tensor-autograd-repair-source.yml";
  const derivation=JSON.parse(files[ready.complete_derivation.path]);
  need(derivation.base_publication===ready.base_publication&&derivation.files.length===4,"four full original and current production images");
  let edits=0;
  const before={};
  for(const row of derivation.files) {
    whole(row.complete_original,row.original_pin,"whole original production "+row.path);
    whole(row.complete_current,row.current_pin,"whole derived production "+row.path);
    need(row.complete_current===files[row.path],"actual candidate equals complete after-image "+row.path);
    let forward=row.complete_original;
    for(const [i,edit] of row.complete_edits.entries()) {
      need(Number.isSafeInteger(edit.offset)&&edit.offset>=0&&forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,
        "exact forward source edit "+row.path+" #"+i);
      forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);edits++;
    }
    need(forward===row.complete_current,"complete forward result "+row.path);
    let reversed=row.complete_current;
    for(let i=row.complete_edits.length-1;i>=0;i--) {
      const e=row.complete_edits[i];
      need(reversed.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse source edit "+row.path+" #"+i);
      reversed=reversed.slice(0,e.offset)+e.before+reversed.slice(e.offset+e.after.length);
    }
    need(reversed===row.complete_original,"complete original recovered "+row.path);
    before[row.path]=row.complete_original;
  }
  need(edits===11,"exact eleven production source edits, no additional edits");
  need(equal(derivation.new_files,ready.new_regression_rows),"two new regressions fully pinned");
  const contract=JSON.parse(files[contractPath]),oldContract=JSON.parse(before[contractPath]);
  need(equal(contract.production_files[lineagePath],U.identity(files[lineagePath])),"current contract pins whole repaired helper");
  const restoredContract=JSON.parse(files[contractPath]);
  restoredContract.production_files[lineagePath]=oldContract.production_files[lineagePath];
  need(equal(restoredContract,oldContract),"contract only changes the whole helper identity");
  const core=JSON.parse(files["tools/public_tensor_autograd_main3908_frontend_v1/package-derivations.json"]);
  const old=JSON.parse(core.complete_parent_ABI);
  const current=JSON.parse(files["tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json"]);
  const owner=extra.complete_original_owner;
  need(old.complete_support_module===owner&&current.complete_support_module===owner
    &&equal(U.identity(owner),old.Owner)&&equal(old.Owner,current.Owner)&&equal(old.Owner,contract.Owner),
    "whole original 26483-byte Owner independently bound in both complete ABI objects");
  need(equal(U.identity(owner),{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),
    "exact unchanged original Owner identity");
  const oldRows=Object.fromEntries(old.complete_selected_functions.map(r=>[r.name,r]));
  const newRows=Object.fromEntries(current.complete_selected_functions.map(r=>[r.name,r]));
  need(Object.keys(oldRows).length===204&&old.complete_selected_functions.length===204
    &&Object.keys(newRows).length===221&&current.complete_selected_functions.length===221,"all unique 204 and 221 complete interface rows");
  const missing=Object.keys(oldRows).filter(name=>!Object.hasOwn(oldRows[name],"ABI"));
  need(equal(missing,["step_impl","step","close"]),"the actual three historical missing serialized ABI fields are retained");
  need(Object.values(newRows).every(r=>Object.hasOwn(r,"ABI")),"every current interface has complete typed ABI");
  function parseHeader(body,name) {
    const header=body.slice(0,body.indexOf("\n"));
    const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z0-9_]+\)$/.exec(header);
    need(!!m&&m[1]===name,"full Owner header grammar "+name);
    const params=m[2]?m[2].split(",").map(x=>{const p=/^[A-Za-z_][A-Za-z0-9_]*:([A-Za-z0-9_]+)$/.exec(x);need(!!p,"typed Owner parameter "+name);return p[1];}):[];
    return {header,ABI:[params,m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]]};
  }
  const owners=[];
  for(const [name,row]of Object.entries(oldRows)) {
    need(Object.hasOwn(newRows,name),"current still contains original "+name);
    if(!missing.includes(name)) {
      need(equal(row.ABI,newRows[name].ABI),"complete unchanged original serialized ABI "+name);
      continue;
    }
    const n=newRows[name], parsed=parseHeader(row.body,name);
    need(/^[\x00-\x7f]*$/.test(owner)&&row.body===n.body,"full ASCII Owner body equality "+name);
    need(Number.isSafeInteger(row.offset)&&row.offset>=0&&n.offset===row.offset
      &&owner.slice(row.offset,row.offset+row.body.length)===row.body
      &&owner.indexOf(row.body)===owner.lastIndexOf(row.body),"exact original and current whole Owner offsets "+name);
    need(equal(U.identity(row.body),{bytes:row.bytes,sha256:row.sha256})
      &&equal(U.identity(n.body),{bytes:n.bytes,sha256:n.sha256}),"both entire Owner function identities "+name);
    need(equal(parsed.ABI,n.ABI),"full typed header supplies missing historical ABI "+name);
    owners.push({name,offset:row.offset,header:parsed.header,ABI:parsed.ABI,identity:U.identity(row.body)});
  }
  need(Object.values(oldRows).filter(r=>r.body===newRows[r.name].body).length===172,
    "the existing whole-body equality population remains 172");
  need(equal(old.canonical_matmul_route,current.canonical_matmul_route)
    &&current.current3908_rebinding.complete_transitive_HIA_closure_reproved===false,
    "historical matmul route identity and explicit closure limitation retained");
  const lineage=files[lineagePath];
  function functionSource(raw,name) {
    const begin=raw.indexOf("def "+name+"(");
    need(begin>=0,"complete source function present "+name);
    const end=raw.indexOf("\ndef ",begin+4);
    return raw.slice(begin,end<0?raw.length:end+1);
  }
  const helper=functionSource(lineage,"historical_interfaces");
  for(const phrase of [
    'all("ABI" in row for row in new_rows.values())',
    '{name for name, row in old_rows.items() if "ABI" not in row} == set(owner_rows)',
    'owner == current_abi["complete_support_module"]',
    'c.identity(owner.encode("ascii")) == original_abi["Owner"] == current_abi["Owner"]',
    'body.startswith(header + "\\n") and body == new["body"]',
    'type(old["offset"]) is int and old["offset"] >= 0',
    'owner[old["offset"]:old["offset"] + len(body)] == body',
    'owner.count(body) == 1',
    '{key: old[key] for key in ("bytes", "sha256")} ==',
    '{key: new[key] for key in ("bytes", "sha256")}',
    'and new["ABI"] == interface',
    'set(interfaces) == set(old_rows)',
    'all(new_rows[name]["ABI"] == interface for name, interface in interfaces.items())'
  ])need(helper.includes(phrase),"production helper retains required whole guard "+phrase);
  for(const row of owners)need(helper.includes(JSON.stringify(row.header)),"exact production literal header "+row.name);
  need(lineage.includes("old_rows, new_rows, old_interfaces = historical_interfaces(c, original_abi, current_abi)")
    &&lineage.includes('all(new_rows[name]["ABI"] == old_interfaces[name] for name in old_rows)'),
    "actual bind calls helper and still compares all 204 returned interfaces");
  need(functionSource(lineage,"methods")===functionSource(before[lineagePath],"methods")
    &&functionSource(lineage,"transform")===functionSource(before[lineagePath],"transform"),
    "original source transformation and method readers unchanged");
  function workflowSteps(raw) {
    const start=raw.indexOf("    steps:\n");need(start>=0,"literal workflow steps exists");
    const tail=raw.slice(start),matches=[...tail.matchAll(/^      -(?: name:.*)?$/gm)];
    const list=matches.map((m,i)=>{const block=tail.slice(m.index,i+1<matches.length?matches[i+1].index:tail.length);
      const name=(block.match(/^(?:      -|       ) name: ([^\n]+)$/m)||[])[1];
      need(typeof name==="string","complete workflow step name");
      return {name:name.replace(/^"(.*)"$/,"$1"),block};
    });
    need(new Set(list.map(x=>x.name)).size===list.length,"unique original workflow step names");
    return list;
  }
  function step(list,name) {const found=list.filter(x=>x.name===name);need(found.length===1,"exact workflow step "+name);return found[0].block;}
  function script(block) {
    const at=block.indexOf("        run: |\n");need(at>=0,"literal workflow run block");
    const lines=block.slice(at+"        run: |\n".length).split("\n");
    need(lines.every(x=>!x||x.startsWith("          ")),"complete literal run indentation");
    return lines.map(x=>x?x.slice(10):"").join("\n");
  }
  const snapshotName="Prepare the complete original installed-wheel snapshot for the reference process";
  const stageName="Bind the entire existing private wheel and stage the exact reference sources";
  const executeName="Execute the complete fixture in the original supervised pinned Torch process";
  const archiveName="Archive every attempted original3908 build and complete report window";
  const changed3908=new Set(["Bind every autograd source all original reference inputs and the complete native Owner interface",
    executeName,archiveName,"Archive every source, original ZIP and actual cold stream with mode-preserving complete readback"]);
  const workflowResults=[];
  for(const [path,stem]of [[wf3777,"hia-public-tensor-autograd"],[wf3908,"hia-public-tensor-autograd-main3908"]]) {
    const prev=workflowSteps(before[path]),next=workflowSteps(files[path]);
    need(equal(next.filter(x=>x.name!==snapshotName).map(x=>x.name),prev.map(x=>x.name)),
      "all original workflow steps retain exact order "+stem);
    need(next.length===prev.length+1,"exactly one snapshot preparation step added "+stem);
    let changed=[];
    for(const original of prev) {
      const now=step(next,original.name);
      if(original.block!==now)changed.push(original.name);
      if(path===wf3777||!changed3908.has(original.name))
        need(original.block===now,"whole unchanged workflow step "+stem+" / "+original.name);
    }
    need(path===wf3777?changed.length===0:equal([...changed].sort(),[...changed3908].sort()),
      "only authorized workflow bodies changed "+stem);
    const ids=next.map(x=>x.name),a=ids.indexOf(stageName),b=ids.indexOf(snapshotName),c=ids.indexOf(executeName);
    need(b===a+1&&c===b+1,"stage then snapshot then supervised reference "+stem);
    const stage=script(step(next,stageName)),snapshot=script(step(next,snapshotName)),execute=script(step(next,executeName));
    const root='"$RUNNER_TEMP/'+stem+'/reference-source"';
    need(stage.includes("--output "+root)&&snapshot.includes("reference_root="+root)
      &&execute.includes('root="$RUNNER_TEMP/'+stem+'"'),"all reference roots match exact namespace "+stem);
    const expected='set -euo pipefail\nreference_root='+root+'\n'
      +'"$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" -I -B \\\n'
      +'  "$reference_root/tests/pinned_reference_custody.py" \\\n'
      +'  --prepare-installed \\\n  --repository "$reference_root" \\\n'
      +'  --wheel "$reference_root/build/pytorch-reference-wheel.whl" \\\n'
      +'  | tee "$reference_root/installed-snapshot-preparation.json"\n\n';
    need(snapshot===expected,"complete actual private metadata snapshot invocation "+stem);
    need(!snapshot.includes("-S")&&execute.includes(" -I -S -B "),"snapshot uses site metadata while original supervised host flags remain "+stem);
    workflowResults.push({path,original_steps:prev.length,current_steps:next.length,changed_original_steps:changed,added_step:snapshotName});
  }
  const custody=files["tests/pinned_reference_custody.py"],prep=functionSource(custody,"prepare_installed");
  need(custody.includes("import importlib.metadata")&&!/^import torch(?:\s|$)|^from torch(?:\s|$)/m.test(custody),
    "whole unchanged snapshot tool has metadata access and no Torch import");
  need(prep.includes("distribution=importlib.metadata.distribution('torch')")
    &&prep.includes("root=Path(distribution.locate_file('')).resolve(strict=True)")
    &&prep.includes("raw,record=stable_bytes(root/name)")
    &&prep.includes("record['sha256']==expected['sha256']")
    &&prep.includes("record['mode']==installed_mode(expected)"),
    "snapshot checks complete actual installed bytes and modes against immutable wheel");
  need(prep.includes("else repo/INSTALLED_PATH")&&prep.includes("_publish_snapshot(pooled,raw,record['mode'])")
    &&prep.includes("destination=repo/INSTALLED_PATH/name")
    &&!prep.includes("root/name).write")&&!prep.includes("import torch"),
    "snapshot writes the separate staged repository and preserves original installation");
  need(custody.includes("require(len(result)==12567")&&custody.includes("saved==raw and snapshot['mode']==record['mode']"),
    "all original 12567 immutable members are later re-read against exact installed bytes");
  need(extra.original_reference_run.includes('custodian.supervise(supervisor, argv, execution, 300, c.ROOT, reads.bind)')
    &&extra.original_reference_run.includes('pure.read(actual, execution)')
    &&extra.original_reference_run.includes('python_file == stage["private_reference_python"]')
    &&extra.original_reference_run.includes('stage["Torch_executed"] is False'),
    "unchanged original supervised reference and interpreter custody remain the consumers");
  for(const suffix of ["","_main3908"]) {
    const stagePath="tests/public_tensor_autograd"+suffix+"_frontend_v1/reference_stage.py";
    const sourceContract="tests/public_tensor_autograd"+suffix+"_reference_v1/source-contract.json";
    const s=files[stagePath],c=JSON.parse(files[sourceContract]);
    need(equal(c.complete_original_sources["tests/pinned_reference_custody.py"],U.identity(custody)),
      "whole original snapshot program pinned by reference contract "+suffix);
    need(s.includes('for relative, pin in ref["complete_original_sources"].items():')
      &&s.includes("c, original / relative, output / relative, pin, observed)")
      &&s.includes('result["private_reference_python"] = python_fact')
      &&s.includes('status"] = "PASS_COMPLETE_REFERENCE_SOURCE_STAGING_UNEXECUTED"'),
      "unchanged source stager copies pinned snapshot code and exact interpreter "+suffix);
  }
  const afterSteps=workflowSteps(files[wf3908]),oldSteps=workflowSteps(before[wf3908]);
  const archive=script(step(afterSteps,archiveName)),oldArchive=script(step(oldSteps,archiveName));
  const oldCommand=oldArchive.split("\n").find(x=>x.startsWith("python3.12 "));
  need(archive.split("\n").filter(x=>x.trim()===oldCommand).length===1,
    "present-root archive executes the complete original command unchanged");
  need(archive.includes('if [ -d "$native_root" ]; then')&&archive.includes('if native_root.exists() or native_root.is_symlink():')
    &&archive.includes('raise RuntimeError("native output exists but is not an archiveable directory")')
    &&archive.includes('artifact_root.mkdir(parents=True, exist_ok=False)'),
    "only true missing native root produces a fresh absence record");
  for(const value of ['status="NATIVE_OUTPUT_DIRECTORY_ABSENT"','source_commit=os.environ["GITHUB_SHA"]',
    'workflow_run=os.environ["GITHUB_RUN_ID"]','workflow_attempt=os.environ["GITHUB_RUN_ATTEMPT"]',
    'full_native_qualified=False','full_Tensor_qualified=False','failed_computation_reclassified=False',
    'artifact_root / "early-native-absence.json"'])
    need(archive.includes(value),"absence record preserves actual scope "+value);
  need(!archive.slice(archive.indexOf("\nelse\n")).includes("archive_windows.py"),
    "absent native directory does not execute the native archive builder");
  const general=step(afterSteps,"Archive every source, original ZIP and actual cold stream with mode-preserving complete readback");
  need(general.includes('original_complete_native_archive_present=(native_archive.exists()\n')
    &&general.includes('and not (native_archive / "early-native-absence.json").exists())')
    &&general.includes('native_output_absence_record_present=(native_archive / "early-native-absence.json").is_file()')
    &&general.includes('includes += ["runner-temp/hia-public-tensor-autograd-main3908-native-artifact"]'),
    "general archive retains absence body but does not label it a complete native archive");
  need(step(afterSteps,archiveName).includes("working-directory: .tensor-native"),"archive working directory unchanged");
  const checkout=afterSteps.findIndex(x=>x.block.includes('path: ".tensor-native"'));
  const sourceCheck=afterSteps.findIndex(x=>x.name==="Bind every autograd source all original reference inputs and the complete native Owner interface");
  need(checkout>=0&&checkout<sourceCheck,"fixed native checkout precedes the observed early lineage failure");
  const regression=files[regressionPath],testWF=files[regressionWF];
  for(const fragment of [
    'check.identity(lineage_raw) == contract["production_files"][lineage_path]',
    'compile(lineage_raw, str(root / lineage_path), "exec", dont_inherit=True)',
    'all(new_rows[name]["ABI"] == row["ABI"] for name, row in old_rows.items())',
    'except KeyError as error:', 'error.args == ("ABI",)',
    'module.historical_interfaces(check, original, current)',
    'module.historical_interfaces(Check(), before, after)',
    'subprocess.run(["bash", "-n"]',
    'for kind in ("absent", "regular-file"):',
    'subprocess.run(["bash", "-euo", "pipefail", "-c", archive]',
    'executed.returncode == 0', 'executed.returncode != 0 and not output.exists()',
    'native_execution_performed=False, Torch_reference_performed=False'
  ])need(regression.includes(fragment),"actual CPython regression source interface "+fragment);
  const negativeLabels=[...regression.matchAll(/reject\("([^"]+)"/g)].map(x=>x[1]);
  need(negativeLabels.length===10&&new Set(negativeLabels).size===10,"all ten concrete actual-helper mutation controls preserved");
  const testSteps=workflowSteps(testWF);
  need(testSteps.length===3&&testWF.includes("timeout-minutes: 10")&&testWF.includes("contents: read"),
    "bounded standalone source-only workflow with three steps");
  need(testWF.includes("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803")
    &&testWF.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02")
    &&testWF.includes("persist-credentials: false")&&testWF.includes("if: always()"),
    "immutable Actions and always preservation of actual regression output");
  const sparse=[...testWF.matchAll(/^            \/(.+)$/gm)].map(x=>x[1]);
  need(equal([...sparse].sort(),[wf3777,wf3908,regressionPath,lineagePath,contractPath,
    "tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json",
    "tools/public_tensor_autograd_main3908_frontend_v1/package-derivations.json"].sort()),
    "complete exact seven-input sparse source regression checkout");
  need(testWF.includes("python3.12 -I -S -B "+regressionPath)&&testWF.includes('set -euo pipefail')
    &&testWF.includes('tee "$RUNNER_TEMP/autograd-repair-regression.json"'),
    "source regression invokes actual CPython entry with full stdout preserved");
  need(ready.original_failures.length===2&&ready.original_failures[0].run===50560124914
    &&ready.original_failures[1].run===50561145090,"both original failures retain exact separate evidence locators");
  need(ready.native_execution_performed===false&&ready.Torch_execution_performed===false
    &&ready.full_frontend_qualified===false,"author source package does not reclassify either failure or claim runtime success");
  return {
    schema:"heptatorch.public.autograd.failure-repair-independent-peer-result.v1",
    status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
    complete_received_sources:evidence,complete_owner_interface_bindings:owners,
    workflow_changes:workflowResults,original204_interfaces_retained:true,original201_serialized_ABIs_equal:true,
    independent_owner_three_typed_ABIs_equal:true,source_edits:edits,
    planned_actual_CPython_controls:{actual_source_helper_positive:1,actual_source_helper_negative:negativeLabels,
      actual_absence_shell_branches:2,actual_CPython_or_shell_execution_performed_by_this_peer:false},
    original_failures:ready.original_failures,confirmed_production_blockers:[],
    no_production_changes_by_peer:true,no_ref_writes:true,no_native_or_Torch_or_archive_execution:true,
    original_failure_logs_redecoded:false,original_root_241_and425_reviews_not_rerun:true,
    actual_new_workflow_result:"PENDING",full_frontend_qualified:false
  };
}