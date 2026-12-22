function createPublicSourceWorkflowSuccessor(U){
  "use strict";
  const BASE={path:".github/workflows/hia-public-training3997-mse-source.yml",blob_sha:"8f44da481c1ca0ac279eb6df354853dcce8273fe",bytes:10054,sha256:"049b3a9f49ea37c3ed78bf67eba5477bd35510147efe1bc0f9b1016d3ee30aab"};
  const SHA_ROLES=[
    ["public", "4747bc6b8f45ec25fcfa976a4c891a5ac4a10804f8db3caea1f9977da4954333",5,"tools/public_tensor_training_f64_mse_reductions_v1/contract.json"],
    ["execution", "4697c8e585909bb30830242b46b2e3309edc3023c46cf00a8ee12f8329bd88bb",2,"tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json"],
    ["root19", "4eb3b2bf0c9081c69afdaba7918249d8aba4a85f57225dc782a80915380dbf89",1,"tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json"],
    ["scalar61", "b1818b1625dd7b143a951833e7a9f09ed9d7169889c3dd41ca7e088b3a4e6f86",3,"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"],
    ["saved", "d525aa8bb7bab7c83b7817e6be3599d7cadc3e015b3260a4c64304ed67a5209f",1,null],
    ["view", "e96fb9ab0d96fbe5abf3f9a8d98ca4022d6e532262ad53e4709b974b5bd479ed",1,null],
    ["sub12", "4efe5b29c2ed7286304d633930ae10ac8ede1e9ee62d9e0a589044367a75a650",2,"tools/public_tensor_f64_sub_v1/diagnostic.json"],
    ["sub12_checker", "4e046307d07f9d825b4a647a842c7a5f962f6fd43b343b7e318c4dbf8f7bbbb7",1,"tests/public_tensor_f64_sub_v1/check_source.py"]
  ];
  const SUB18_CHECKER={path:"tests/public_tensor_f64_sub_one_sided_v1/check_source.py",blob_sha:"b94c3401aa0c08aaedb3d198d7677b4064ddb03e",bytes:13671,sha256:"e055073aa588035a86bc552d4ea3a27767d54781045029991ddc9ef15e327a65"};
  const SUB18_COMMON={path:"tests/public_tensor_f64_sub_one_sided_v1/common.py",blob_sha:"effd1f0e2d0f73979e47c2f7c5580cf390f8b641",bytes:11873,sha256:"e06b1aeaec0f8babdca4c358d149493d419ec19ccc39a42d8c051e054bb04d2f"};
  const MSE20_CHECKER={path:"tests/public_tensor_mse_binary_queue_v1/check_source.py",blob_sha:"f652850e120510edb9d94240cfb26c1c2f55645b",bytes:14927,sha256:"3679d4f76fd7953837637e687e7b0558b5d94e8295a145240694299a611b159c"};
  const MSE20_COMMON={path:"tests/public_tensor_mse_binary_queue_v1/common.py",blob_sha:"9108a03c805ee66d22180231f8a311d604c45133",bytes:13064,sha256:"1473f073b294bd74ebcf326b9d779bd83b0a39893004d11a5fa11aea030f16c1"};
  const ARCHIVE="      - name: Preserve every complete SOURCE return and failure report\n";
  const STEP_NAMES=[
    "Check out the exact current SOURCE and complete immutable ancestry",
    "Execute unchanged parent SOURCE and complete4005 installation binding checks",
    "Execute complete original-population SOURCE and all nine refusal controls",
    "Execute actual Root19 and scalar61 SOURCE loaders in both contexts",
    "Execute both actual retained-root diagnostic SOURCE loaders",
    "Execute both actual nonzero view5 diagnostic SOURCE loaders",
    "Execute both actual Sub12 SOURCE loaders and all six refusals",
    "Preserve every complete SOURCE return and failure report"
  ];
  const count=(s,t)=>s.split(t).length-1;
  function need(v,m){if(!v)throw new Error(m);}
  function samePin(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
  function pin(p,path){
    need(p&&typeof p.path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(p.path)
      &&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"safe exact source path");
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)
      &&Number.isSafeInteger(p.bytes)&&p.bytes>0,"complete physical source identity");
    if(path!==null&&path!==undefined)need(p.path===path,"exact source role path "+path);
  }
  function steps(raw){
    const rows=[...raw.matchAll(/^      - name: (.+)\n/gm)].map(m=>({name:m[1],start:m.index}));
    return rows.map((r,i)=>({...r,raw:raw.slice(r.start,i+1<rows.length?rows[i+1].start:raw.length)}));
  }
  function runs(raw){
    const lines=raw.split("\n"),out=[];
    for(let i=0;i<lines.length;i++){
      if(lines[i]!=="        run: |")continue;
      let j=i+1,body=[];
      while(j<lines.length&&(lines[j].startsWith("          ")||lines[j]==="")){
        body.push(lines[j].slice(10));j++;
      }
      while(body.length&&body[body.length-1]==="")body.pop();
      out.push(body.join("\n")+"\n");i=j-1;
    }
    return out;
  }
  function exactDiagnostic(d,pub,checker,population,comparisons,schema){
    need(d&&d.schema===schema&&d.status==="BOUND_SOURCE_NOT_EXECUTED"&&d.pending_image===false,
      "actual bound diagnostic declaration");
    need(d.population===population&&d.comparisons===comparisons&&d.processes===4,
      "unchanged diagnostic population and process count");
    need(d.actual_native_qualification===null&&d.actual_Torch_qualification===null,
      "no invented numerical qualification");
    need(d.public_installation_contract&&samePin(d.public_installation_contract,pub)
      &&d.public_installation_contract.path===pub.path,"same actual public declaration");
    const declared=d.production_files&&d.production_files[checker.path];
    need(declared&&["bytes","sha256"].every(k=>declared[k]===checker[k]),
      "diagnostic binds its exact actual SOURCE checker");
    need(d.timeouts&&d.timeouts.source===600&&d.timeouts.native===600&&d.timeouts.reference===600,
      "all three original diagnostic timeouts");
  }
  function cli(raw,label){
    need(raw.includes('p.add_argument("--diagnostic-sha256",required=True)')
      &&raw.includes('p.add_argument("--output",type=Path,required=True)')
      &&raw.includes('allow_abbrev=False'),"actual complete SOURCE CLI "+label);
  }
  function addition(label,diagnostic,checker,output){
    return "      - name: Execute both actual "+label+" SOURCE loaders and complete refusal controls\n"+
      "        shell: bash\n"+
      "        run: |\n"+
      "          set -euo pipefail\n"+
      "          sha256sum --check <<'PINS'\n"+
      "          "+diagnostic.sha256+"  "+diagnostic.path+"\n"+
      "          "+checker.sha256+"  "+checker.path+"\n"+
      "          PINS\n"+
      "          python3.12 -I -S -B "+checker.path+" \\\n"+
      "            --diagnostic-sha256 "+diagnostic.sha256+" \\\n"+
      "            --output "+output+"\n";
  }
  async function run(input,readWhole,capture){
    need(input&&input.schema==="heptatorch.joint-public-source-workflow-input.v1","exact input protocol");
    need(input.roles&&typeof readWhole==="function","complete role bindings and reader");
    const roles=input.roles,records={},readRows=[],checks=[];
    function checked(v,label){need(v,label);checks.push({name:label,passed:true});}
    async function read(role,p,path){
      pin(p,path);const raw=await readWhole(p);
      need(typeof raw==="string"&&samePin(U.identity(raw),p),"whole physical read "+role);
      records[role]={pin:p,raw};readRows.push({role,pin:p});return raw;
    }
    const before=await read("before",BASE,BASE.path);
    for(const [role,, ,path]of SHA_ROLES)await read(role,roles[role],path);
    await read("sub18",roles.sub18,"tools/public_tensor_f64_sub_one_sided_v1/diagnostic.json");
    const sub18checker=await read("sub18_checker",SUB18_CHECKER,SUB18_CHECKER.path);
    const sub18common=await read("sub18_common",SUB18_COMMON,SUB18_COMMON.path);
    cli(sub18checker,"Sub18");
    checked(sub18common.includes('CONTRACT=ROOT/"tools/public_tensor_f64_sub_one_sided_v1/diagnostic.json"'),
      "actual Sub18 fixed declaration path");
    exactDiagnostic(JSON.parse(records.sub18.raw),roles.public,SUB18_CHECKER,18,36,
      "heptatorch.f64-sub-one-sided.actual-diagnostic.v1");
    cli(records.sub12_checker.raw,"Sub12");
    const beforeSteps=steps(before);
    checked(beforeSteps.length===8&&beforeSteps.every((r,i)=>r.name===STEP_NAMES[i]),
      "all eight exact original step names and order");
    checked(before.includes("    timeout-minutes: 15\n")&&before.includes("permissions:\n  contents: read\n"),
      "original timeout and contents-only permissions");
    let after=before;const edits=[];
    function replace(label,oldText,newText,n=1){
      need(typeof oldText==="string"&&oldText.length>0&&count(after,oldText)===n,
        "exact literal occurrence count "+label);
      const prior=after;after=after.split(oldText).join(newText);
      edits.push({label,occurrences:n,before:oldText,after:newText,
        complete_before_identity:U.identity(prior),complete_after_identity:U.identity(after)});
    }
    for(const [role,oldSha,n]of SHA_ROLES){
      checked(count(before,oldSha)===n,"original exact SHA census "+role);
      replace("refresh actual "+role,oldSha,roles[role].sha256,n);
    }
    const extensions=[{
      label:"Sub18",role:"sub18",checker:SUB18_CHECKER,
      output:"build/sub18-source",trigger:[
        "tools/public_tensor_f64_sub_one_sided_v1/**",
        "tests/public_tensor_f64_sub_one_sided_v1/**",
        "continuation/f64_sub_one_sided_v1/**"
      ]
    }];
    if(input.mse20!==undefined){
      need(input.mse20&&typeof input.mse20==="object","explicit complete MSE20 input");
      await read("mse20",input.mse20.diagnostic,"tools/public_tensor_mse_binary_queue_v1/diagnostic.json");
      const raw=await read("mse20_checker",MSE20_CHECKER,MSE20_CHECKER.path);
      const common=await read("mse20_common",MSE20_COMMON,MSE20_COMMON.path);
      cli(raw,"MSE20");
      checked(common.includes('CONTRACT=ROOT/"tools/public_tensor_mse_binary_queue_v1/diagnostic.json"'),
        "actual MSE20 fixed declaration path");
      exactDiagnostic(JSON.parse(records.mse20.raw),roles.public,MSE20_CHECKER,20,40,
        "heptatorch.mse-binary-queue.actual-diagnostic.v1");
      extensions.push({label:"MSE20",role:"mse20",checker:MSE20_CHECKER,
        output:"build/mse20-source",trigger:[
          "tools/public_tensor_mse_binary_queue_v1/**",
          "tests/public_tensor_mse_binary_queue_v1/**",
          "continuation/mse_f64_binary_queue_v1/**"
        ]});
    }
    let allSteps="",triggerLines="",archiveLines="";
    for(const e of extensions){
      const d=records[e.role].pin;
      allSteps+=addition(e.label,d,e.checker,e.output);
      triggerLines+=e.trigger.map(p=>"      - "+p+"\n").join("");
      archiveLines+="            "+e.output+"/\n";
    }
    const triggerAnchor="      - "+BASE.path+"\n";
    replace("new actual diagnostic trigger paths",triggerAnchor,triggerLines+triggerAnchor);
    replace("new SOURCE checks before original always archive",ARCHIVE,allSteps+ARCHIVE);
    const archiveAnchor="            build/sub12-source/\n";
    replace("new independent complete SOURCE output archives",archiveAnchor,archiveAnchor+archiveLines);
    let inverse=after;
    for(const e of [...edits].reverse()){
      need(count(inverse,e.after)===e.occurrences,"complete reverse occurrence "+e.label);
      inverse=inverse.split(e.after).join(e.before);
      need(samePin(U.identity(inverse),e.complete_before_identity),"complete reverse identity "+e.label);
    }
    checked(inverse===before,"complete literal inverse reproduces every original workflow byte");
    const afterSteps=steps(after),addedNames=extensions.map(e=>"Execute both actual "+e.label+" SOURCE loaders and complete refusal controls");
    checked(afterSteps.length===8+extensions.length,"original eight plus actual diagnostic steps only");
    const originalAfter=afterSteps.filter(r=>!addedNames.includes(r.name));
    checked(originalAfter.length===8&&originalAfter.every((r,i)=>r.name===beforeSteps[i].name),
      "all original steps retain their exact relative order");
    for(let i=0;i<8;i++){
      let normalized=originalAfter[i].raw;
      if(i===7)normalized=normalized.replace(archiveLines,"");
      for(const[role,oldSha]of SHA_ROLES)normalized=normalized.split(roles[role].sha256).join(oldSha);
      checked(normalized===beforeSteps[i].raw,"old complete step preserved except declared pins/archive "+(i+1));
    }
    checked(after.includes("        if: always()\n        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02\n"),
      "original always-upload action and condition");
    checked(after.includes("uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803\n"),
      "original exact checkout action");
    checked(after.includes("    timeout-minutes: 15\n")&&after.includes("permissions:\n  contents: read\n"),
      "timeout permissions and execution scope remain unchanged");
    const shell=runs(after);
    checked(shell.every(s=>s.length<21000),"every complete shell scalar below original Actions limit");
    checked(new Set(afterSteps.map(r=>r.name)).size===afterSteps.length,"unique step names");
    const declarationPins=Object.fromEntries(Object.entries(records).filter(([k])=>k!=="before").map(([k,v])=>[k,v.pin]));
    const derivation={
      schema:"heptatorch.joint-public-source-workflow-derivation.v1",
      status:"SOURCE_ONLY_NOT_EXECUTED",
      before:{...BASE,complete_text:before},
      after:{path:BASE.path,...U.identity(after),complete_text:after},
      complete_literal_edits:edits,complete_inverse_equal:true,
      complete_inputs:readRows,
      actual_declarations:declarationPins,
      original_steps:8,added_source_steps:extensions.length,
      shell_runs:shell.length,max_complete_run_chars:Math.max(...shell.map(s=>s.length)),
      original_step_preservation:checks,
      actual_CPython:false,actual_GitHub_Actions:false,actual_native:false,actual_Torch:false
    };
    const result={workflow:{path:BASE.path,...U.identity(after),complete_text:after},
      derivation,checks:checks.length,complete_inputs:readRows};
    if(capture)await capture("complete_workflow",after);
    if(capture)await capture("complete_derivation",JSON.stringify(derivation,null,2)+"\n");
    return result;
  }
  return {run};
}
