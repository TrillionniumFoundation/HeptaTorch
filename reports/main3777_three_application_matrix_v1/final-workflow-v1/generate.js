function generateMain3777ApplicationMatrixWorkflow(input, U) {
  const need=(x,m)=>{if(!x)throw Error("main3777 matrix WF: "+m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const clone=x=>JSON.parse(JSON.stringify(x));
  const id=raw=>U.identity(raw), edits=[];
  const ns="tools/current_runtime/main3777_matrix_native_v1";
  const wfPath=".github/workflows/hia-main3777-three-application-matrix.yml";
  const oldNS="tools/current_runtime/main3777_streamed_linker_native_v1";
  const base=input.base_workflow;
  need(same(id(base),input.base_workflow_identity),"complete fixed original fifteen-step workflow");
  const gate=JSON.parse(input.gate.complete_current_contract);
  need(gate.namespace===ns&&gate.workflow_path===wfPath&&gate.units===63
    &&gate.expected_application_compiler_linker_children===128
    &&gate.candidate.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"
    &&gate.Owner_source.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19",
    "exact new source, Owner, namespace and counts");
  const profiles=input.applications.map(x=>({ ...x, contract:JSON.parse(x.contract_raw) }));
  need(profiles.length===3&&profiles.map(x=>x.contract.profile_name).join(",")==="original94,bool25,saved6_22","all three entire original applications");
  const qualification=input.complete_runtime_activation;
  need(qualification&&qualification.schema==="heptatorch.main3777.actual-runtime-gate-qualification-for-applications.v1"
    &&qualification.status==="PASS_COMPLETE_ACTUAL_CURRENT3777_RUNTIME_GATE_ONLY"
    &&qualification.source.sha256===gate.candidate.sha256&&same(qualification.Owner,gate.Owner_source)
    &&qualification.native.bytes===13737984
    &&qualification.native.sha256==="8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"
    &&qualification.actual_gate.run_id===50461919395&&qualification.actual_gate.job_id===155703222548
    &&qualification.actual_gate.head_sha==="060b3dfc11da2e080508d7a435a65191207e0097"
    &&qualification.actual_gate.attempt===1&&qualification.application_qualification_transferred===false,
    "complete separately admitted actual runtime gate; no planned image or application transfer");
  for(const p of profiles) need(p.contract.application_execution_enabled===true
    &&same(p.contract.required_runtime_identity,qualification.native)
    &&same(p.contract.current3777_actual_gate_qualification,qualification)
    &&same(p.contract.native_gate.contract,id(input.gate.complete_current_contract))
    &&p.contract.native_gate.namespace===ns&&p.contract.application_workflow_path===wfPath,
    "each full application explicitly activated by same actual gate and current matrix producer");
  const old=input.original_workflows.map(JSON.parse);
  need(old.length===3&&old.every(x=>x.jobs.native["timeout-minutes"]===360),"full fixed original application workflows and original job budget");
  const cut=base.indexOf("    steps:\n");
  need(cut>0,"original complete step list");
  const originalPrefix=base.slice(0,cut+"    steps:\n".length);
  const blocks=base.slice(cut+"    steps:\n".length).split(/(?=^      -\r?$)/m).filter(Boolean);
  need(blocks.length===15,"entire original15 steps");
  function replaceAll(raw,before,after,label){
    need(before!==after&&before&&raw.includes(before),label+" original occurrence");
    const beforeOffsets=[];let at=-1;while((at=raw.indexOf(before,at+1))>=0)beforeOffsets.push(at);
    const next=raw.split(before).join(after);
    need(next.split(after).join(before)===raw,label+" full inverse");
    edits.push({label,before,after,count:beforeOffsets.length,original:id(raw),current:id(next)});
    return next;
  }
  function yaml(obj,indent){
    const pad=" ".repeat(indent),lines=[];
    for(const [key,value]of Object.entries(obj)){
      if(typeof value==="string"&&value.includes("\n")){
        lines.push(pad+key+": |");
        for(const line of value.replace(/\n$/,"").split("\n"))lines.push(pad+"  "+line);
      }else if(value&&typeof value==="object"&&!Array.isArray(value)){
        lines.push(pad+key+":");lines.push(yaml(value,indent+2));
      }else lines.push(pad+key+": "+JSON.stringify(value));
    }
    return lines.join("\n");
  }
  const render=s=>"      -\n"+yaml(s,8)+"\n";
  const additions=[],currentBlocks=[],stepSources=[];
  const add=(step,origin)=>{need(step&&typeof step.name==="string","whole named step");additions.push(step);stepSources.push({name:step.name,origin:origin??"new exact interface",complete_current_step:step});return render(step);};
  const baseRoot="$GITHUB_WORKSPACE/.toolchain/object-stream-baseline";
  const upstream="$GITHUB_WORKSPACE/.toolchain/hepta";
  const references="$GITHUB_WORKSPACE/.toolchain/affinity3434-reference-base";
  const commonEnv={
    MAIN3777_NATIVE_ROOT:"${{ runner.temp }}/hia-main3777-matrix-native",
    MAIN3777_ORIGINAL94_ROOT:"${{ runner.temp }}/hia-main3777-matrix-native/original94",
    MAIN3777_BOOL25_ROOT:"${{ runner.temp }}/hia-main3777-bool25",
    MAIN3777_BOOL25_PRIVATE:"${{ runner.temp }}/hia-main3777-bool25-private",
    MAIN3777_SAVED6_ROOT:"${{ runner.temp }}/hia-main3777-saved6-native22",
    MAIN3777_SAVED6_PRIVATE:"${{ runner.temp }}/hia-main3777-saved6-native22-private"
  };
  const gateCondition="always() && !cancelled() && steps.cold.outcome == 'success'";
  const pinMap={};function pin(path,value,role){
    need(!path.startsWith("/")&&!path.split("/").includes(".."),"canonical full source path");
    need(!pinMap[path]||same(pinMap[path],value),"no conflicting full source pin: "+path+" "+role);pinMap[path]=clone(value);
  }
  for(const [p,v]of Object.entries(gate.repository_inputs))pin(p,v,"gate");
  for(const [p,raw]of Object.entries(input.gate.complete_files))pin(p,id(raw),"gate");
  for(const p of profiles){
    need(p.namespace===p.contract.namespace,"full application namespace");
    for(const row of p.files)if(row.path!==p.namespace+"/contract.json")pin(row.path,{bytes:row.bytes,sha256:row.sha256},"application");
    pin(p.namespace+"/contract.json",id(p.contract_raw),"activated contract");
    for(const field of ["historical_inputs","producer_inputs","original_stage_inputs"])
      for(const [path,v]of Object.entries(p.contract[field]))pin(path,v,field);
  }
  const sortedPins=Object.fromEntries(Object.entries(pinMap).sort(([a],[b])=>a.localeCompare(b)));
  let prefix=replaceAll(originalPrefix,oldNS,ns,"workflow trigger native namespace");
  prefix=replaceAll(prefix,".github/workflows/hia-main3777-qualified-streamed-linker-native.yml",wfPath,"new unique workflow trigger");
  prefix=replaceAll(prefix,'"HIA main3777 qualified streamed-linker complete double-cold build"','"HIA current3777 exact Original94 Bool25 Saved6-22 shared-image application matrix"',"workflow name");
  const marker='      - "'+wfPath+'"\n';
  const trigger=profiles.map(p=>'      - "'+p.namespace+'/**"\n').join("");
  prefix=replaceAll(prefix,marker,marker+trigger,"three complete application source triggers");
  let b0=blocks[0];
  const beforeSparse=b0.slice(b0.indexOf("          sparse-checkout: |\n"));
  const dirs=new Set([".github/workflows"]);
  for(const path of Object.keys(pinMap)){if(path.startsWith(".github/"))continue;dirs.add(path.slice(0,path.lastIndexOf("/")));}
  beforeSparse.split("\n").slice(1).map(x=>x.trim()).filter(Boolean).forEach(p=>dirs.add(p));
  const newSparse="          sparse-checkout: |\n"+[...dirs].sort().map(x=>"            "+x+"\n").join("");
  b0=replaceAll(b0,beforeSparse,newSparse,"complete fixed current plus historical source checkout");
  currentBlocks.push(b0,blocks[1],blocks[2]);
  const origCheckout=clone(old[0].jobs.native.steps[1]),refCheckout=clone(old[0].jobs.native.steps[2]),torchCheckout=clone(old[2].jobs.native.steps[3]);
  need(same(torchCheckout,old[1].jobs.native.steps[2]),"same17 original source checkout");
  currentBlocks.push(add(origCheckout,{profile:0,index:1}),add(refCheckout,{profile:0,index:2}),add(torchCheckout,{profile:2,index:3}));
  for(let i=3;i<=9;i++){
    let b=blocks[i];
    b=replaceAll(b,oldNS,ns,"native step"+i+" exact producer namespace");
    b=replaceAll(b,"hia-main3777-qualified-streamed","hia-main3777-matrix-native","native step"+i+" isolated output root");
    if(i===3){
      const start=b.indexOf("          pins = "),end=b.indexOf("\n          for name, pin in pins.items():",start);
      need(start>=0&&end>start,"complete original literal pin block");
      const before=b.slice(start,end),after="          pins = "+JSON.stringify(sortedPins,null,2).split("\n").join("\n          ");
      b=replaceAll(b,before,after,"all complete source pins including original historical gates and active applications");
      b=replaceAll(b,"import ast, hashlib, json","import ast, hashlib, json, textwrap","original reference-fragment compile dependency");
      const fragments=["tests/int64_original94_combined3439_v1/historical-reference-block.py","tests/main3777_original94_v1/historical-reference-block.py"];
      need(fragments.every(path=>pinMap[path].bytes===3987&&pinMap[path].sha256==="dd23640c1fc79417b7bf02e08ffbf61c39c18330f161771ea93556b9ee78a68e"),"only the exact original indented reference fragment");
      b=replaceAll(b,"                  ast.parse(raw, filename=name)\n                  compile(raw, name, 'exec', dont_inherit=True, optimize=0)","                  code = textwrap.dedent(raw.decode(\"utf-8\")) if name in [\"tests/int64_original94_combined3439_v1/historical-reference-block.py\",\"tests/main3777_original94_v1/historical-reference-block.py\"] else raw\n                  ast.parse(code, filename=name)\n                  compile(code, name, 'exec', dont_inherit=True, optimize=0)","same original reference block dedent; every whole source pin remains mandatory");
    }
    currentBlocks.push(b);
  }
  const initialApps=currentBlocks.length;
  const envFor=(i)=>({MAIN3777_NATIVE_ROOT:commonEnv.MAIN3777_NATIVE_ROOT,
    MAIN3777_APPLICATION_ROOT:commonEnv[["MAIN3777_ORIGINAL94_ROOT","MAIN3777_BOOL25_ROOT","MAIN3777_SAVED6_ROOT"][i]],
    ...(i?{MAIN3777_PRIVATE:commonEnv[i===1?"MAIN3777_BOOL25_PRIVATE":"MAIN3777_SAVED6_PRIVATE"]}:{})});
  function sourceGate(i){
    const p=profiles[i],env=envFor(i),staged=i?"root / 'staged-repository'":"producer";
    const process=i?'supervisor, proof = G.original(G.PROCESS, "main3777_original_application_source_supervisor")':
      'process_path = original_root / "basis-native/basis/process.py"\nsupervisor, proof = G.load(process_path, "main3777_original94_source_supervisor", value["original_suite_inputs"]["basis-native/basis/process.py"])';
    const budget=i?p.contract.source_gate_timeout_seconds:p.contract.budgets.source_phase_seconds;
    need(budget===(i?900:600),"unchanged original source-stage budget");
    const script=[
      "import hashlib, importlib.util, json, os, sys","from pathlib import Path",
      'producer = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)',
      'root = Path(os.environ["MAIN3777_APPLICATION_ROOT"]).absolute()',
      "root.mkdir(parents=True, exist_ok=True)","staged = "+staged,
      "here = staged / "+JSON.stringify(p.namespace),'path = here / "common.py"',"raw = path.read_bytes()",
      "assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()) == "+JSON.stringify(p.contract.local_inputs["common.py"]),
      'spec = importlib.util.spec_from_file_location("main3777_matrix_source_common", path)',
      "G = importlib.util.module_from_spec(spec)","spec.loader.exec_module(G)","assert path.read_bytes() == raw",
      "reads = G.Reads()","value = G.source_inventory(reads)",
      'original_root = producer / ".toolchain/int64-original94-base/tests/int64_matmul3033_v1"',process,
      'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"),',
      '        "--baseline", str(producer / ".toolchain/affinity3434-reference-base"),',
      '        "--producer-root", str(producer), "--original-root", str(original_root),',
      '        "--reference-source", str(producer / ".toolchain/int64-fixed92-reference"),',
      '        "--output", str(root / "source-admission")]',
      'receipt = G.C.stage(supervisor, staged, root, "source-admission", argv, '+budget+")",
      'report_raw = reads.bind(root / "source-admission/report.json")',"report = G.parse(report_raw)",
      'G.need(report["status"] == "PASS_COMPLETE_CURRENT3777_APPLICATION_SOURCE_ONLY"',
      '       and report["source"] == value["source"] and report["required_Owner"] == value["required_Owner"]',
      '       and report["qualification"] == "HOLD"',
      '       and all(report[key] is False for key in ("HIA_executed","compiler_executed","native_executed","Torch_executed")),',
      '       "complete original and current source gates; no native or Torch execution")',
      'workflow_raw, workflow_physical = G.C.read(producer / value["application_workflow_path"])',
      'G.dump(root / "source-admission-context.json", dict(schema="heptatorch.main3777.matrix-source-context.v1",',
      '    status=report["status"], profile=value["profile_name"], source=value["source"],',
      '    source_report=G.identity(report_raw), complete_original_supervisor_code=proof,',
      '    complete_source_process_receipt=receipt, complete_workflow_source=workflow_raw.decode("utf-8"),',
      '    complete_workflow_identity=G.identity(workflow_raw), complete_workflow_physical=workflow_physical,',
      '    official_context={k:os.environ[k] for k in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF",',
      '        "GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF") if k in os.environ},',
      '    historical_qualifications_not_transferred=True, captured_source_inputs=reads.unchanged(),',
      '    native_executed=False, Torch_executed=False, qualification="HOLD"))',
      'print(json.dumps(dict(status=report["status"],profile=value["profile_name"],source_report=G.identity(report_raw))),flush=True)'
    ].join("\n");
    return {name:"Run complete original and current "+p.contract.profile_name+" source gates",
      id:p.contract.profile_name+"_source",if:i?gateCondition+" && steps."+p.contract.profile_name+"_stage.outcome == 'success'":gateCondition,
      env,run:"set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B - <<'PY'\n"+script+"\nPY\n"};
  }
  currentBlocks.push(add(sourceGate(0)));
  const originalEnv=envFor(0),old94=old[0].jobs.native.steps;
  function from94(index,run,name,condition){
    const before=clone(old94[index]),after=clone(before);
    after.name=name??after.name;after.env=originalEnv;after.run=run;
    if(condition)after.if=condition;
    stepSources.push({profile:0,index,complete_original_step:before,complete_current_step:after});
    return add(after,{profile:0,index});
  }
  let prep=old94[17].run.split("tests/int64_original94_combined3439_v1").join(profiles[0].namespace)
    .split("$RETAINED_INT643439_AFFINITY_ROOT").join("$MAIN3777_NATIVE_ROOT")
    .split("$INT64_ORIGINAL94_ROOT").join("$MAIN3777_APPLICATION_ROOT")
    .split(".toolchain/public32-fixed-base").join(".toolchain/object-stream-baseline");
  currentBlocks.push(from94(17,prep,"Bind exact current3777 paired images and recover full fixed92 reference",gateCondition+" && steps.original94_source.outcome == 'success'"));
  for(const index of [18,19,20]){
    const run=old94[index].run.split("tests/int64_original94_combined3439_v1").join(profiles[0].namespace)
      .split("INT64_ORIGINAL94_ROOT").join("MAIN3777_APPLICATION_ROOT")
      .split("PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION").join("PASS_CURRENT3777_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION");
    currentBlocks.push(from94(index,run,undefined,gateCondition+" && steps.original94_prepare.outcome == 'success'"));
  }
  for(const i of [1,2]){
    const p=profiles[i],env=envFor(i);
    currentBlocks.push(add({name:"Stage entire "+p.contract.profile_name+" and the original17 fixed reference inputs",
      id:p.contract.profile_name+"_stage",if:gateCondition,env,
      run:'set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+p.namespace+'/stage.py --baseline "'+references+'" --output "$MAIN3777_APPLICATION_ROOT/staged-repository"\n'}));
    currentBlocks.push(add(sourceGate(i)));
    currentBlocks.push(add({name:"Run all "+p.contract.profile_name+" original native and fixed Torch trajectories on the same current3777 pair",
      id:p.contract.profile_name+"_application",if:gateCondition+" && steps."+p.contract.profile_name+"_source.outcome == 'success'",env,
      run:'set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "$MAIN3777_APPLICATION_ROOT/staged-repository/'+p.namespace+'/run.py"'+
        ' --producer-root "$GITHUB_WORKSPACE" --native-baseline "'+baseRoot+'" --upstream "'+upstream+'"'+
        ' --source "$MAIN3777_NATIVE_ROOT/admission" --cold "$MAIN3777_NATIVE_ROOT/cold"'+
        ' --private-root "$MAIN3777_PRIVATE" --output "$MAIN3777_APPLICATION_ROOT/application"\n'}));
  }
  const appEnd=currentBlocks.length;
  for(let i=10;i<blocks.length;i++){
    let b=blocks[i];
    if(b.includes(oldNS))b=replaceAll(b,oldNS,ns,"native final"+i+" producer namespace");
    if(b.includes("hia-main3777-qualified-streamed"))b=replaceAll(b,"hia-main3777-qualified-streamed","hia-main3777-matrix-native","native final"+i+" output root");
    if(i===11){
      const oldContract=JSON.parse(input.gate.complete_original_contract);
      b=replaceAll(b,id(JSON.stringify(oldContract,null,2)+"\n").sha256,id(input.gate.complete_current_contract).sha256,"whole matrix native contract archive binding");
    }
    currentBlocks.push(b);
  }
  for(let i=0;i<3;i++){
    const p=profiles[i],label=p.contract.profile_name,env=envFor(i),artifact="hia-main3777-"+label+"-artifact";
    let run;
    if(i===0){
      run='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+p.namespace+'/archive.py --base "'+baseRoot+'"'+
        ' --root "$MAIN3777_NATIVE_ROOT" --output "$RUNNER_TEMP/'+artifact+'" --contract-sha256 '+id(p.contract_raw).sha256+"\n";
    }else{
      run='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B - <<\'PY\'\nimport json,os\nfrom pathlib import Path\n'+
        'root=Path(os.environ["MAIN3777_APPLICATION_ROOT"]).absolute()\nroot.mkdir(parents=True,exist_ok=True)\n'+
        'context={k:os.environ[k] for k in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF") if k in os.environ}\n'+
        'value=dict(schema="heptatorch.main3777.matrix-application-archive-context.v1",profile='+JSON.stringify(label)+',official_context=context,'+
        'qualification="HOLD",success_inferred=False,source_report_exists=(root/"source-admission/report.json").is_file(),application_report_exists=(root/"application/report.json").is_file())\n'+
        'with (root/"workflow-archive-context.json").open("x") as stream:stream.write(json.dumps(value,indent=2,sort_keys=True)+"\\n")\nPY\n'+
        'python3.12 -I -S -B '+p.namespace+'/archive.py --root "$MAIN3777_APPLICATION_ROOT" --private-root "$MAIN3777_PRIVATE" --output "$RUNNER_TEMP/'+artifact+'"\n';
    }
    currentBlocks.push(add({name:"Always archive all complete "+label+" evidence and failures",if:"always()",env,run}));
    const upload=clone(old[i].jobs.native.steps[i===0?22:i===1?10:19]);
    upload.name="Upload entire current3777 "+label+" evidence";upload.id=label+"_evidence";
    upload.with.name="hia-main3777-"+label+"-${{ github.run_id }}-${{ github.run_attempt }}";
    upload.with.path="${{ runner.temp }}/"+artifact+"/";
    currentBlocks.push(add(upload,{profile:i,index:i===0?22:i===1?10:19}));
    const identityStep=clone(old[i].jobs.native.steps[i===0?23:i===1?11:20]);
    identityStep.name="Record official complete current3777 "+label+" artifact identity";
    for(const key of Object.keys(identityStep.env))identityStep.env[key]=identityStep.env[key].replace(/steps\.[A-Za-z0-9_]+\.outputs/,"steps."+label+"_evidence.outputs");
    identityStep.run=identityStep.run.replace(/status="[^"]+"/,'status="CURRENT3777_'+label.toUpperCase()+'_COMPLETE_APPLICATION_ARTIFACT_IDENTITY"');
    currentBlocks.push(add(identityStep,{profile:i,index:i===0?23:i===1?11:20}));
  }
  const workflow=prefix+currentBlocks.join("");
  need(!/^    env:\s*$/m.test(workflow),"all environment expressions are step-local");
  need(!workflow.includes("continue-on-error: true")||workflow.match(/continue-on-error: true/g).length===2,"only unchanged upload retry tolerates step outcome");
  need(profiles.every(p=>workflow.includes(p.namespace+"/run.py")),"all current complete application controllers reached");
  need(initialApps===13&&appEnd===24&&currentBlocks.length===38,"complete original gate and all independent application steps");
  const refs=[...workflow.matchAll(/steps\.([A-Za-z0-9_]+)\./g)].map(x=>x[1]);
  const defined=new Set([...workflow.matchAll(/^        id: "([^"]+)"$/mg)].map(x=>x[1]));
  need(refs.every(x=>defined.has(x)),"every real condition and artifact reference has exact step id");
  for(const p of profiles)need(workflow.includes('"'+p.namespace+'/contract.json"'),"whole application contract pin");
  need(workflow.includes('timeout-minutes: 360')&&gate.units===63&&gate.limits.objects===64,"original workflow, module and native resource gates");
  return {schema:"heptatorch.main3777.complete-three-application-workflow-source.v1",
    workflow_path:wfPath,complete_workflow:workflow,complete_original_workflow:base,
    complete_step_origins:stepSources,complete_source_edits:edits,complete_original_application_workflows:input.original_workflows,
    complete_source_pin_map:sortedPins,complete_runtime_activation:qualification,
    actual_application_run:null,actual_application_job:null,actual_application_images:null,
    workflow_steps:currentBlocks.length,application_native_processes_planned:236,
    separately_recorded_fresh_linker_children:8,shared_runtime_children:128,
    all_original_case_objects_unchanged:true,all_original_numeric_tolerances_unchanged:true,
    all_original_negative_predicates_preserved:true,full_source_only:true,
    compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
