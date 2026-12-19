function assembleMain3908Performance(input,U){
  const checks=[];function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("performance source assembly: "+label);}
  const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
  function sort(x){if(Array.isArray(x))return x.map(sort);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])]));return x;}
  const json=x=>JSON.stringify(sort(x),null,2)+"\n";
  const c=JSON.parse(input.complete_profile_basis),ns=c.namespace,wfpath=c.workflow_path;
  need(ns==="tools/current_runtime/main3908_performance_v1"&&wfpath===".github/workflows/hia-main3908-same-host-performance.yml","one independent namespace and workflow");
  need(c.execution_enabled===false&&c.required_current_behavior_qualification===null,"source-only actual receipt HOLD remains explicit");
  need(c.original_components_modified===false,"no edits to original producer components");
  const parents={};
  for(const name of ["main3884","main3908"]){
    const n=JSON.parse(input.complete_native_contracts[name]),a=JSON.parse(input.complete_application_contracts[name]),v=c.variants[name];
    need(same(U.identity(input.complete_native_contracts[name]),v.native_contract),"whole original native contract "+name);
    need(same(U.identity(input.complete_application_contracts[name]),v.application_contract),"whole original application contract "+name);
    for(const [label,value,wanted] of [["source",n.candidate,v.source],["application source",a.source,v.source],
      ["compiler",n.compiler,c.compiler],["linker",n.linker,c.linker],["native Owner",n.Owner_source,c.Owner_source],
      ["application Owner",a.Owner_source,c.Owner_source],["native limits",n.limits,c.native_limits],
      ["partition limits",n.source_partition_limits,c.source_partition_limits],
      ["application resource",a.original_resource_limits,c.application_resource_limits],
      ["entire populations",a.combined_expected_populations.both_images,c.expected_populations],
      ["source prediction",n.original_global_source_prediction,v.original_global_source_prediction]]){
      need(same(value,wanted),label+" is complete and unchanged "+name);
    }
    need(n.functions===v.functions&&n.units===v.units&&n.expected_application_compiler_linker_children===v.actual_build_children_expected,"actual original build shape "+name);
    need(a.native_producer.namespace===v.native_namespace&&same(a.native_producer.contract,v.native_contract),"original application calls its exact original native producer "+name);
    for(const [prefix,values]of [[n.namespace,n.local_inputs],[a.namespace,a.local_inputs]])
      for(const [path,pin]of Object.entries(values))need(same(c.repository_inputs[prefix+"/"+path],pin),"complete original local input "+prefix+"/"+path);
    need(same(U.identity(input.complete_original_workflows[name]),c.repository_inputs[n.workflow_path]),"entire original component workflow "+name);
    parents[name]={native:n,app:a};
  }
  need(c.variants.main3884.original_global_source_prediction.accepted===false&&c.variants.main3884.original_global_source_prediction.external_calls===40265,"baseline failed strict prediction is not promoted");
  need(c.variants.main3908.original_global_source_prediction.accepted===true&&c.variants.main3908.original_global_source_prediction.external_calls===32732&&32732<32768,"candidate strict original limit unchanged");
  need(same(c.expected_populations,{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968}),"complete original48 by2 population for each variant");
  need(same(c.sampling,{samples_per_variant:1,warmup_runs:0,build_order:["main3884","main3908"],application_order:["main3908","main3884"]}),"one explicit order and no fabricated warmup");
  need(c.budgets.job_timeout_minutes===360&&c.budgets.outer_phase_seconds===1800&&c.budgets.native_tool_seconds===120&&c.budgets.application_observer_child_seconds===1200&&c.budgets.request_response_seconds===120&&c.budgets.finish_EOF_seconds===15,"all original process budgets");
  for(const [key,row]of Object.entries(input.complete_original_component_sources)){
    need(typeof row.complete_source==="string"&&same(U.identity(row.complete_source),row.identity),"whole original source input "+key);
    need(same(c.repository_inputs[row.path],row.identity),"original source is an exact repository contract input "+key);
  }
  const authored=input.complete_authored_files;
  need(same(Object.keys(authored).sort(),["README.md","archive.py","check_source.py","metrics.py","run.py"].sort()),"all authored production files exactly present");
  for(const [path,raw]of Object.entries(authored))need(typeof raw==="string"&&raw.length>0,"complete new source "+path);
  need(authored["run.py"].includes('variant["run"].execute("cold", target, base, upstream, variant["native"])')
    &&authored["run.py"].includes('return variant["application"].main()')
    &&authored["run.py"].includes('finally:\n        sys.argv = previous'),"original cold/main direct call and actual context retained");
  need(!/\bPopen\b|\bos\.system\b|\bsubprocess\b/.test(authored["run.py"]),"new driver does not replace original child supervision");
  need(authored["metrics.py"].includes("time.monotonic_ns()")&&authored["metrics.py"].includes("resource.RUSAGE_SELF")&&authored["metrics.py"].includes("resource.RUSAGE_CHILDREN"),"actual wall and complete OS CPU endpoints");
  need(authored["run.py"].includes('row["complete_failure"] = traceback.format_exc()')&&authored["run.py"].includes('row["measurement_failure"] = traceback.format_exc()')&&authored["run.py"].includes('row["verification_failure"] = traceback.format_exc()'),"three distinct complete failure channels");
  need(authored["metrics.py"].includes("faster_conclusion=False")&&authored["metrics.py"].includes("statistical_significance_assessed=False"),"no unmeasured or unsupported speed claim");
  c.local_inputs=Object.fromEntries(Object.entries(authored).map(([p,r])=>[p,U.identity(r)]));
  c.expected_finite_CPython_protocol_controls=23;
  const contractRaw=json(c),contractPin=U.identity(contractRaw);
  const files=Object.fromEntries(Object.entries(authored).map(([p,r])=>[ns+"/"+p,r]));files[ns+"/contract.json"]=contractRaw;
  const localPins=Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)]));
  const originalChunks=input.complete_original_workflows.main3908.split("\n      -\n");
  need(originalChunks.length===19,"all18 original d55 steps preserved as immutable input");
  const baseStep=originalChunks[2],upstreamStep=originalChunks[3],historyStep=originalChunks[4];
  need(baseStep.includes('ref: "'+c.baseline_commit+'"')&&upstreamStep.includes('ref: "'+c.upstream_commit+'"')&&historyStep.includes('ref: "'+c.historical_reference_commit+'"'),"all three entire original checkout steps");
  const sourceDirs=[...new Set([".github/workflows",ns,...Object.values(c.variants).flatMap(v=>[v.native_namespace,v.application_namespace]),"tools/current_runtime/main3908_original48_application_gate_v1"])].sort();
  const measurementDirs=new Set(sourceDirs);
  for(const p of Object.keys(parents.main3884.native.repository_inputs).concat(Object.keys(parents.main3908.native.repository_inputs))){
    if(p.startsWith(".github/"))measurementDirs.add(".github/workflows");
    else measurementDirs.add(p.split("/").slice(0,3).join("/"));
  }
  function checkout(dirs,label){
    return '        name: "'+label+'"\n        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"\n        with:\n          ref: "${{ github.sha }}"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n'+dirs.map(p=>"            "+p).join("\n")+'\n          # COMPLETE_ACTUAL_BEHAVIOR_RECEIPT_PATHS_PENDING\n';
  }
  function verifyThen(command,label){
    const body='import ast, hashlib, json\nfrom pathlib import Path\npins = '+JSON.stringify(sort(localPins),null,2)+'\nfor name, expected in pins.items():\n    raw = Path(name).read_bytes()\n    assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected, name\n    if name.endswith(".py"):\n        compile(raw, name, "exec", dont_inherit=True, optimize=0)\n        ast.parse(raw, filename=name)\nprint(json.dumps({"status":"COMPLETE_PERFORMANCE_SOURCE_PINS_ONLY","files":len(pins),"native_executed":False},sort_keys=True))';
    return '        name: "'+label+'"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B - <<\'PY\'\n'+body.split("\n").map(x=>"          "+x).join("\n")+'\n          PY\n          '+command+'\n';
  }
  const sourceCommand='python3.12 -I -S -B '+ns+'/check_source.py --output "$RUNNER_TEMP/hia-main3908-performance-source" --contract-sha256 '+contractPin.sha256;
  const measureSourceCommand='python3.12 -I -S -B '+ns+'/check_source.py --output "$RUNNER_TEMP/hia-main3908-performance-before" --contract-sha256 '+contractPin.sha256;
  const sourceSteps=[
    checkout(sourceDirs,"Check out all exact performance and unchanged component sources"),
    verifyThen(sourceCommand,"Compile whole fixed sources and execute finite CPU-counter protocol controls only"),
    '        name: "Preserve the complete source-control report and any original failure"\n        if: "always()"\n        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"\n        with:\n          name: "main3908-performance-source-${{ github.run_id }}-${{ github.run_attempt }}"\n          path: "${{ runner.temp }}/hia-main3908-performance-source/"\n          if-no-files-found: "error"\n          include-hidden-files: true\n          retention-days: 14\n          compression-level: 6\n'
  ];
  const measureSteps=[
    checkout([...measurementDirs].sort(),"Check out both entire fixed pipelines and the independent performance profile"),
    baseStep+"\n",upstreamStep+"\n",historyStep+"\n",
    verifyThen(measureSourceCommand,"Recheck every fixed component before any actual performance process"),
    '        name: "Observe the complete original cold and original48 pipelines on this same runner"\n        id: "observe"\n        run: |\n          set -euo pipefail\n          ulimit -s 8192\n          python3.12 -I -S -B '+ns+'/run.py --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --historical-root "$GITHUB_WORKSPACE/.toolchain/step3884-historical-reference" --output "$RUNNER_TEMP/hia-main3908-performance" --contract-sha256 '+contractPin.sha256+'\n',
    '        name: "Archive every attempted byte through the unchanged bounded-window component"\n        if: "always()"\n        id: "archive"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B '+ns+'/archive.py --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --root "$RUNNER_TEMP/hia-main3908-performance" --output "$RUNNER_TEMP/hia-main3908-performance-artifact" --contract-sha256 '+contractPin.sha256+'\n'
  ];
  for(let index=16;index<=18;index++){
    let s=originalChunks[index];
    s=s.replaceAll("hia-main3908-call-forwarders-artifact","hia-main3908-performance-artifact")
       .replaceAll("hia-main3908-call-forwarders-${{ github.run_id }}","hia-main3908-performance-${{ github.run_id }}")
       .replaceAll("Upload complete3908 native, ELF, stack and failure evidence","Upload both complete original pipelines and all performance observations")
       .replaceAll("COMPLETE_MAIN3908_NATIVE_EVIDENCE_UPLOAD_FINALIZED","COMPLETE_MAIN3908_PERFORMANCE_EVIDENCE_UPLOAD_FINALIZED");
    s=s.replace('          path: "${{ runner.temp }}/hia-main3908-performance-artifact/"',
      ['          path: |',
       '            ${{ runner.temp }}/hia-main3908-performance-artifact/',
       '            ${{ runner.temp }}/hia-main3908-performance/',
       '            ${{ runner.temp }}/hia-main3908-performance-before/'].join("\n"));
    measureSteps.push(s+"\n");
  }
  const header='name: "HIA original3884 versus3908 bounded same-host observations"\non:\n  workflow_dispatch: {}\n  push:\n    branches:\n      - "main"\n      - "hia/continuation-20261215"\n    paths:\n      - "'+ns+'/**"\n      - "'+wfpath+'"\npermissions:\n  contents: "read"\nconcurrency:\n  group: "main3908-performance-${{ github.ref }}"\n  cancel-in-progress: false\njobs:\n  source:\n    runs-on: "ubuntu-24.04"\n    timeout-minutes: 30\n    steps:\n';
  const between='  measurement:\n    needs: "source"\n    if: "false"\n    runs-on: "ubuntu-24.04"\n    timeout-minutes: 360\n    steps:\n';
  const stepjoin=steps=>steps.map(s=>"      -\n"+s).join("");
  const workflow=header+stepjoin(sourceSteps)+between+stepjoin(measureSteps);
  files[wfpath]=workflow;
  need(sourceSteps.length===3&&measureSteps.length===10,"complete3 source-only and10 inactive measurement steps");
  need(workflow.includes('if: "false"')&&!workflow.includes('if: "true"'),"measurement cannot activate from source-only preparation");
  need(workflow.split(contractPin.sha256).length-1===6,"all six exact workflow contract references include archive and both complete pin maps");
  need(baseStep===measureSteps[1].slice(0,-1)&&upstreamStep===measureSteps[2].slice(0,-1)&&historyStep===measureSteps[3].slice(0,-1),"all three original dependency checkout steps are whole-byte unchanged");
  const identities=Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)]));
  return {schema:"heptatorch.main3908.performance-source-publication.v1",
    status:"PASS_COMPLETE_SOURCE_ASSEMBLY_ONLY",complete_files:files,complete_file_identities:identities,
    original_component_inputs:c.repository_inputs,existing_production_files_modified:[],
    complete_new_workflow_step_sources:{source:sourceSteps,measurement:measureSteps},
    original_workflow_bodies_unchanged_in_repository:true,
    planned_finite_CPython_controls:23,actual_CPython_controls_executed:false,
    native_executed:false,application_executed:false,performance_measured:false,
    qualification:"SOURCE_ONLY_HOLD_ACTUAL_ORIGINAL48_RECEIPT",check_count:checks.length,checks};
}