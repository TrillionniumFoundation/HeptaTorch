function createSameImagePublicWorkflowReview(U) {
  function requireThat(condition, message) { if (!condition) throw new Error(message); }
  function same(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
  function identity(raw) {
    const p=U.identity(raw);
    requireThat(typeof raw==="string" && /^[a-f0-9]{40}$/.test(p.blob_sha) && /^[a-f0-9]{64}$/.test(p.sha256) && Number.isSafeInteger(p.bytes), "complete triple identity interface");
    return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  }
  function splitSteps(raw) {
    const m=[...raw.matchAll(/^      - name: ([^\n]+)\n/gm)];
    return m.map((x,i)=>({index:i,name:x[1],raw:raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)}));
  }
  function runBody(raw) {
    const at=raw.indexOf("        run: |\n");if(at<0)return null;
    const lines=raw.slice(at+15).split("\n");
    requireThat(lines.every(x=>!x.trim()||x.startsWith("          ")),"all run scalar lines retain ten-space YAML indentation");
    return lines.map(x=>x.startsWith("          ")?x.slice(10):x).join("\n");
  }
  function options(raw) {
    const start=raw.indexOf("def main():");
    requireThat(start>=0,"complete actual CLI main");
    const stop=raw.indexOf("p.parse_args()",start);
    requireThat(stop>start,"actual argparse parse point");
    const body=raw.slice(start,stop),out=[];
    for(const m of body.matchAll(/p\.add_argument\("--([^"]+)"/g))out.push(m[1]);
    for(const m of body.matchAll(/for name in \(([\s\S]*?)\):\n\s+p\.add_argument\("--"\+name/g))
      for(const q of m[1].matchAll(/"([^"]+)"/g))out.push(q[1]);
    return [...new Set(out)].sort();
  }
  return {async run(fixed, read) {
    const source={},reads=[],checks=[];
    function check(name,condition,details=null) {
      checks.push({name,pass:!!condition,details});
      requireThat(condition,name);
    }
    for(const role of fixed.role_order) {
      const pin=fixed.roles[role],raw=await read(role,pin);
      const got=identity(raw);check("whole source "+role,same(got,{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),got);
      source[role]=raw;reads.push({role,path:pin.path,...got});
    }
    check("exact finite complete input count",reads.length===21);
    const w=source.workflow,D=JSON.parse(source.inputs),L=JSON.parse(source.workflow_inverse),
      V=JSON.parse(source.dtype_reuse),I=JSON.parse(source.public_contract),E=JSON.parse(source.execution_contract),
      T=JSON.parse(source.typed_contract),R=JSON.parse(source.reductions19_contract);
    const steps=splitSteps(w),old=splitSteps(L.derivation.complete_before),byName=n=>steps.find(x=>x.name===n);
    check("all54 steps",steps.length===54);
    check("whole workflow after",L.derivation.complete_after===w);
    let forward=L.derivation.complete_before;
    for(const [i,e] of L.derivation.edits.entries()) {
      check("complete forward edit "+i,forward.slice(e.offset,e.offset+e.before.length)===e.before);
      forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);
    }
    check("five complete edits",L.derivation.edits.length===5 && forward===w);
    let reverse=w;
    for(const [i,e]of [...L.derivation.edits].reverse().entries()) {
      check("complete reverse edit "+i,reverse.slice(e.offset,e.offset+e.after.length)===e.after);
      reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
    }
    check("entire original workflow restored",reverse===L.derivation.complete_before);
    const oldIndices=[];
    for(const s of old) {
      const hits=steps.filter(x=>x.raw===s.raw);
      check("unchanged complete native step "+s.index,hits.length===1,{name:s.name,new_index:hits[0]?.index});
      oldIndices.push(hits[0].index);
    }
    check("all14 original native steps in original order",old.length===14&&oldIndices.every((v,i)=>!i||oldIndices[i-1]<v));
    const runCensus=[];
    for(const s of steps) {
      const body=runBody(s.raw);if(body===null)continue;
      let pending=null;const heredocs=[];
      for(const [i,line]of body.split("\n").entries()) {
        if(pending) { if(line===pending.word){heredocs.push({...pending,closing_line:i+1});pending=null;} continue; }
        const m=/<<(['"])([A-Za-z0-9_]+)\1/.exec(line);if(m)pending={word:m[2],opening_line:i+1};
      }
      check("bounded complete run scalar "+s.index,body.length<=21000,{characters:body.length});
      check("exact heredoc closing "+s.index,pending===null);
      runCensus.push({index:s.index,name:s.name,characters:body.length,identity:identity(body),heredocs});
    }
    check("46 complete runs",runCensus.length===46);
    check("same workflow and native job identity",w.startsWith("name: Unified3997 F64 MSE reductions loan repair native\n")&&/^jobs:\n  native:\n/m.test(w));
    check("no cancellation",w.includes("  cancel-in-progress: false\n"));
    check("explicit read-only Actions artifact permission",w.includes("permissions:\n  contents: read\n  actions: read\n"));
    check("no broad new evidence trigger",!w.slice(0,w.indexOf("permissions:")).includes("      - continuation/f64_mse_none_sum_v1/**\n"));
    check("outside repository public outputs",w.includes('"$RUNNER_TEMP/hia-training3997-loan-public/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" >> "$GITHUB_ENV"'));
    const jobEnv=w.slice(w.indexOf("    env:\n"),w.indexOf("    steps:\n"));
    check("runner context excluded from job env",!jobEnv.includes("runner."));
    check("first step initializes public env without creating its directory",steps[0].name==="Set the public scope through the supported runner environment"&&steps[0].raw.includes("printf 'MSE3997_PUBLIC_SCOPE=%s\\n'")&&!steps[0].raw.includes("mkdir"));
    check("whole original dtype workflow",same(identity(V.complete_original_workflow),{blob_sha:V.original_workflow.blob_sha,bytes:V.original_workflow.bytes,sha256:V.original_workflow.sha256}));
    const nativeSection=V.complete_original_workflow.indexOf("\n  native:\n");
    check("original native job section exists",nativeSection>=0);
    const dtypeOriginal=splitSteps(V.complete_original_workflow.slice(nativeSection));
    check("23 original dtype run steps",V.complete23_step_derivations.length===23);
    const dtypeIndices=[];
    for(const x of V.complete23_step_derivations) {
      check("complete old dtype body "+x.original_index,dtypeOriginal[x.original_index].raw===x.before);
      let expected=x.before.replace("\n        run: |\n","\n        working-directory: .dtype-legacy\n        run: |\n");
      if([8,25,26,27].includes(x.original_index))expected=expected.replaceAll('--legacy-root "$GITHUB_WORKSPACE"','--legacy-root "$GITHUB_WORKSPACE/.dtype-legacy"');
      check("only explicit dtype root adaptation "+x.original_index,expected===x.after);
      const hits=steps.filter(s=>s.raw===x.after);check("whole derived dtype step "+x.original_index,hits.length===1);
      dtypeIndices.push(hits[0].index);
    }
    check("original dtype relative order",dtypeIndices.every((v,i)=>!i||dtypeIndices[i-1]<v));
    const privateOld=runBody(V.private_reference.old_raw),privateNew=runBody(V.private_reference.new_raw);
    check("single shared private reference preparation",privateNew.replace('test ! -e "$RUNNER_TEMP/hia-dtype-properties-runtime"\n',"").replace(/\n+$/,"\n")===privateOld.replace(/\n+$/,"\n"));
    check("one private environment creation",(w.match(/python3\.12 -m venv --copies "\$RUNNER_TEMP\/hia-dtype-properties-runtime\/reference"/g)||[]).length===1);
    for(const i of [4,39,40,41])check("whole original fixed dtype step "+i,steps.some(s=>s.raw===dtypeOriginal[i].raw));
    check("all267 physical public source declarations",D.source_files.length===267&&new Set(D.source_files.map(x=>x.path)).size===267);
    const declared=new Map(D.source_files.map(x=>[x.path,x]));
    for(const [role,spec]of [["I",I],["E",E],["T",T],["R",R]])
      for(const section of ["production_files","basis_files"])
        for(const [key,p]of Object.entries(spec[section])) {
          const path=p.path||key,row=declared.get(path);
          check("declared "+role+"/"+section+"/"+path,!!row&&row.bytes===p.bytes&&row.sha256===p.sha256);
        }
    check("canonical active native contract excluded from immutable declarations",!declared.has("tools/current_runtime/main3908_unified_f64_mse_reduction_loan_native_v1/contract.json"));
    check("corrected actual installer is declared",D.installer.blob_sha===fixed.roles.installer.blob_sha&&source.installer.includes('native_path=a.repository.resolve(strict=True)/"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_native_v1/contract.json"'));
    const execution={
      install:{name:"Install one qualified loan-image package after the complete original dtype gate",role:"installer",sha:fixed.roles.public_contract.sha256},
      original135:{name:"Execute the complete original135 and all270 comparisons on the installed image",role:"original135_runner",sha:fixed.roles.execution_contract.sha256},
      typed126:{name:"Execute all original30 typed92 and binary4 with all252 comparisons",role:"typed126_runner",sha:fixed.roles.typed_contract.sha256},
      mse:{name:"Execute fixed21 MSE reference native15 and shared1 with all32 comparisons",role:"mse_runner",sha:fixed.roles.execution_contract.sha256},
      reductions19:{name:"Execute the separate reductions19 population with all38 comparisons",role:"reductions19_runner",sha:fixed.roles.public_contract.sha256}
    };
    const executionRows=[];
    for(const [role,x]of Object.entries(execution)) {
      const step=byName(x.name);check("unique concrete execution step "+role,!!step);
      const body=runBody(step.raw),shellOptions=[...new Set([...body.matchAll(/^\s+--([a-z][a-z0-9-]*)\s/gm)].map(x=>x[1]))].sort(),actual=options(source[x.role]);
      check("whole actual CLI option set "+role,same(shellOptions,actual),{shell:shellOptions,actual});
      check("exact contract CLI "+role,body.includes("--contract-sha256 "+x.sha));
      check("active native source repository "+role,body.includes('--repository "$GITHUB_WORKSPACE"'));
      executionRows.push({role,step:step.index,actual_options:actual,contract_sha256:x.sha});
    }
    check("typed complete binding SHA",byName(execution.typed126.name).raw.includes("--image-binding-sha256 "+D.image_binding.sha256));
    check("nineteen exact execution identity",byName(execution.reductions19.name).raw.includes("--execution-sha256 "+fixed.roles.reductions19_contract.sha256));
    check("native then all dtype then installation",oldIndices[11]<Math.min(...dtypeIndices)&&Math.max(...dtypeIndices)<executionRows[0].step);
    check("all public families ordered",executionRows.every((x,i)=>!i||executionRows[i-1].step<x.step));
    check("six-argument original prior populations",source.mse_runner.includes("original135")&&source.reductions19_runner.includes("original_mse"));
    check("strict distinct installation roles remain",source.execution_common.includes('source_root.resolve(strict=True) == source_root == ROOT')&&source.execution_common.includes('native_root.resolve(strict=True) == native_root == requested'));
    check("all original installed package members",Object.keys(I.installed_package).length===23);
    check("source grants no qualification",D.actual_CPython===false&&D.actual_native===false&&D.actual_Torch===false&&D.old_gate_replacement===false);
    check("original270/252/32 separate from19/38",D.exact_populations.original135.comparisons===270&&D.exact_populations.typed126.comparisons===252&&D.exact_populations.MSE_shared.comparisons===32&&D.reductions19_counts.comparisons===38);
    check("fixed helper complete identity in root preparer",source.reference_roots.includes(fixed.roles.reference_helper.sha256)&&source.reference_roots.includes(fixed.roles.reference_helper.blob_sha));
    check("actual original prepare_installed call retained",source.reference_roots.includes('helper.prepare_installed(\n            target_root, wheel=build / "pytorch-reference-wheel.whl", snapshot_pool=None)'));
    check("synthetic controls bound to exact preparer",source.reference_controls.includes(fixed.roles.reference_roots.sha256));
    check("two independent source roots",byName("Prepare independent original reference roles for both new source roots").raw.includes('--repository "$GITHUB_WORKSPACE/.dtype-legacy"')&&byName("Prepare independent original reference roles for both new source roots").raw.includes('--repository "$GITHUB_WORKSPACE/.dtype-legacy/.frontend"'));
    check("complete archives retain all public source declarations",w.includes("source_files"));
    return {schema:"heptatorch.unified3997.complete-public-workflow-finite-source-result.v1",status:"PASS_FINITE_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,workflow:identity(w),total_steps:steps.length,run_census:runCensus,complete_execution_interfaces:executionRows,original_native_steps_preserved:14,dtype_steps_reused:23,declared_public_sources:267,actual_Python:false,actual_bash:false,actual_native:false,actual_Torch:false,old_image_qualification_transferred:false};
  }};
}
