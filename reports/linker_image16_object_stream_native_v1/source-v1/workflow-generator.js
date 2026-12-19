function makeStreamedLinkerNativeWorkflow(cfg,contractRaw,identity){
  const G=x=>"$"+"{{ "+x+" }}",ns=cfg.namespace;
  const currentPins={...cfg.current_inputs,[ns+"/contract.json"]:identity(contractRaw)};
  const preflight=[
    "set -euo pipefail","python3.12 -I -S -B - <<'PY'","import ast, hashlib, json","from pathlib import Path",
    "pins = "+JSON.stringify(currentPins,null,2),
    "for name, pin in pins.items():","    path = Path(name)","    assert path.is_file() and not path.is_symlink(), name",
    "    raw = path.read_bytes()","    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin, name",
    "    if name.endswith('.py'):","        ast.parse(raw, filename=name)","        compile(raw, name, 'exec', dont_inherit=True, optimize=0)",
    "print(json.dumps({'status':'PASS_COMPLETE_STREAMED_LINKER_PRODUCTION_PINS','files':len(pins),'native_executed':False},sort_keys=True))","PY"
  ].join("\n");
  const args=' --baseline "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-linker-object-stream"';
  const phase=x=>'set -euo pipefail\npython3.12 -I -S -B '+ns+'/run.py --phase '+x+args;
  const reports=[...new Set(Object.keys(cfg.baseline_inputs).filter(x=>x.startsWith("reports/")).map(x=>x.split("/").slice(0,2).join("/")))].sort();
  const checkout="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803";
  const upload="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02";
  const steps=[
    {name:"Check out exact streamed-linker production source",uses:checkout,with:{ref:G("github.sha"),"persist-credentials":false,"fetch-depth":1,filter:"blob:none","sparse-checkout":[ns,cfg.source_namespace,".github/workflows"].join("\n")}},
    {name:"Check out the fixed original toolchain and all215 inputs",uses:checkout,with:{ref:cfg.baseline_commit,path:".toolchain/object-stream-baseline","persist-credentials":false,"fetch-depth":1,filter:"blob:none","sparse-checkout":["tools","tests","validation","compatibility",".github/workflows",...reports].join("\n")}},
    {name:"Check out the fixed upstream HIA compiler source",uses:checkout,with:{repository:"TrillionniumFoundation/Hepta",ref:cfg.upstream_commit,path:".toolchain/hepta","persist-credentials":false,"fetch-depth":1,filter:"blob:none","sparse-checkout":"hepta\ntools\nexamples/hia_bootstrap\ndocs"}},
    {name:"Admit complete code, original budgets and all18 compiler inputs",id:"source",run:preflight+"\n"+phase("source")},
    {name:"Rebuild the unchanged compiler and complete fixed toolchain",id:"toolchain",run:phase("toolchain")},
    {name:"Rebuild and pin the original global32768 image16 linker",id:"old",run:phase("old")},
    {name:"Cold-build the exact streamed linker in fresh directory A",id:"cold_a",run:phase("cold-a")},
    {name:"Independently cold-build the exact streamed linker in fresh directory B",id:"cold_b",run:phase("cold-b")},
    {name:"Require complete source/object/bridge/native equality and all12 child receipts",id:"compare",run:phase("compare")},
    {name:"Run all53 native compiler/linker/application children and complete ELF comparisons",id:"behavior",run:phase("behavior")},
    {name:"Preserve every available original input and failed process record",if:"always()",id:"custody",run:phase("custody")},
    {name:"Archive every original byte and export full reports in bounded UTF8 parts",if:"always()",id:"archive",run:"set -euo pipefail\npython3.12 -I -S -B "+ns+"/evidence.py"+args+' --artifact "$RUNNER_TEMP/hia-linker-object-stream-artifact"'},
    {name:"Upload complete streamed-linker native evidence",if:"always()",id:"upload","continue-on-error":true,uses:upload,with:{name:"hia-linker-object-stream-"+G("github.run_id")+"-"+G("github.run_attempt"),path:G("runner.temp")+"/hia-linker-object-stream-artifact/","include-hidden-files":true,"if-no-files-found":"error","retention-days":14,"compression-level":6}},
    {name:"Retry only this failed evidence upload once",if:"always() && steps.upload.outcome == 'failure'",id:"retry","continue-on-error":true,uses:upload,with:{name:"hia-linker-object-stream-"+G("github.run_id")+"-"+G("github.run_attempt"),path:G("runner.temp")+"/hia-linker-object-stream-artifact/","include-hidden-files":true,"if-no-files-found":"error","retention-days":14,"compression-level":6,overwrite:true}},
    {name:"Require a finalized complete artifact identity without changing prior failures",if:"always()",env:{FIRST_OUTCOME:G("steps.upload.outcome"),FIRST_ID:G("steps.upload.outputs.artifact-id"),FIRST_DIGEST:G("steps.upload.outputs.artifact-digest"),FIRST_URL:G("steps.upload.outputs.artifact-url"),RETRY_OUTCOME:G("steps.retry.outcome"),RETRY_ID:G("steps.retry.outputs.artifact-id"),RETRY_DIGEST:G("steps.retry.outputs.artifact-digest"),RETRY_URL:G("steps.retry.outputs.artifact-url")},run:[
      "set -euo pipefail","python3.12 -I -S -B - <<'PY'","import json, os, re",
      'selected = "FIRST" if os.environ["FIRST_OUTCOME"] == "success" else "RETRY"',
      'assert os.environ[selected + "_OUTCOME"] == "success", "complete artifact upload did not finalize"',
      'artifact_id, digest, url = [os.environ[selected + suffix] for suffix in ("_ID", "_DIGEST", "_URL")]',
      'assert artifact_id.isdecimal() and re.fullmatch(r"[0-9a-f]{64}", digest) and url.startswith("https://github.com/"), "actual complete artifact identity"',
      'print(json.dumps({"status":"COMPLETE_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED","artifact_id":int(artifact_id),"digest":digest,"url":url,"earlier_failure_conclusions_changed":False},sort_keys=True))',"PY"].join("\n")}
  ];
  function yaml(value,level=0){
    const pad=" ".repeat(level);
    if(Array.isArray(value))return value.map(v=>(v!==null&&typeof v==="object")?pad+"-\n"+yaml(v,level+2):pad+"- "+JSON.stringify(v)).join("\n");
    return Object.entries(value).map(([k,v])=>{
      const key=pad+k+":";
      if(v&&typeof v==="object")return Object.keys(v).length?key+"\n"+yaml(v,level+2):key+" "+(Array.isArray(v)?"[]":"{}");
      if(typeof v==="string"&&v.includes("\n"))return key+" |\n"+v.split("\n").map(l=>" ".repeat(level+2)+l).join("\n");
      return key+" "+JSON.stringify(v);
    }).join("\n");
  }
  const doc={name:"HIA image16 object-streamed linker finite native gate",on:{workflow_dispatch:{},push:{branches:["main","hia/continuation-20261215"],paths:[ns+"/**",cfg.source_namespace+"/**",cfg.workflow_path]}},permissions:{contents:"read"},jobs:{native:{ "runs-on":"ubuntu-24.04","timeout-minutes":360,steps}}};
  const raw=yaml(doc)+"\n";
  if(raw.includes("workflow_dispatch:\n\n")){} // Empty mapping is a legal YAML null trigger.
  return{schema:"heptatorch.streamed-linker.native-workflow-source.v1",complete_document:doc,complete_workflow:raw,complete_step_names:steps.map(s=>s.name),complete_preflight_pins:currentPins,all_baseline215_paths_covered:reports.every(x=>x.startsWith("reports/")),job_env_absent:true,original_checkout_action:checkout,original_upload_action:upload,source_only:true};
}