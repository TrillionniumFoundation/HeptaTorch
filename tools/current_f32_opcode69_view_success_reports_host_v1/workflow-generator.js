function buildCurrent3206SuccessReportWorkflow(files,contract,identity){
 const ns=contract.current_namespace,wf=contract.current_workflow;
 const expr=body=>"$"+"{{ "+body+" }}";
 const ownPins=Object.fromEntries(Object.entries(files).filter(([p])=>p.startsWith(ns+"/")).map(([p,raw])=>[p,identity(raw)]));
 const baseArgs=' --legacy "$GITHUB_WORKSPACE/.owner69-readonly-legacy" --actual "$GITHUB_WORKSPACE/.owner69-actual-head" --baseline "$GITHUB_WORKSPACE/.owner69-original-baseline"';
 const checkout=(name,with_)=>({name,uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",with:{"persist-credentials":false,"fetch-depth":1,"sparse-checkout-cone-mode":false,...with_}});
 const checkouts=[
  checkout("Checkout exact current bounded report receiver",{"sparse-checkout":[ns,wf].join("\n")}),
  checkout("Checkout unchanged complete original read-only receiver sources",{ref:contract.legacy_source_commit,path:".owner69-readonly-legacy","sparse-checkout":Object.keys(contract.legacy_source_pins).join("\n")}),
  checkout("Checkout every fixed actual3206 stage source and original workflow",{ref:contract.actual_source_commit,path:".owner69-actual-head","sparse-checkout":Object.keys(contract.actual_source_pins).join("\n")}),
  checkout("Checkout all17 original stage dependencies at their immutable baseline",{ref:contract.baseline_commit,path:".owner69-original-baseline","sparse-checkout":Object.keys(contract.baseline_source_pins).join("\n")})
 ];
 const preflight='set -euo pipefail\npython3.12 -I -S -B - <<\'PY\'\nimport hashlib,os,stat,sys\nfrom pathlib import Path\nassert __debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\nassert sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)\nexpected='+JSON.stringify(ownPins)+'\nfields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")\nfor relative,wanted in expected.items():\n    path=Path(relative).absolute()\n    before=path.lstat()\n    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1\n    physical={key:getattr(before,key) for key in fields}\n    with path.open("rb") as stream:\n        assert physical=={key:getattr(os.fstat(stream.fileno()),key) for key in fields}\n        raw=stream.read()\n        assert physical=={key:getattr(os.fstat(stream.fileno()),key) for key in fields}\n    assert physical=={key:getattr(path.lstat(),key) for key in fields} and len(raw)==before.st_size\n    assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==wanted\n    if relative.endswith(".py"):\n        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)\nprint("PASS_COMPLETE_CURRENT3206_WINDOW_RECEIVING_SOURCE_PINS",len(expected),flush=True)\nPY\n';
 const sourceCheck={name:"Pin complete receiving files and execute all original source controls",run:preflight+
   'python3.12 -I -S -B '+ns+'/receive.py --phase check'+baseArgs+' --output "$RUNNER_TEMP/current3206-window-source-check"\n'};
 const upload=(name,id,condition,path,artifactName)=>({name,id,if:condition,"continue-on-error":true,
  uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
  with:{name:artifactName,path,"include-hidden-files":true,"if-no-files-found":"error","retention-days":30,"compression-level":6}});
 const artifactName="current3206-complete-report-windows-"+expr("github.run_id")+"-"+expr("github.run_attempt");
 const receiver={name:"Receive every original archive byte once and prepare all complete report windows",id:"receipt",env:{GITHUB_TOKEN:expr("github.token")},
  run:'set -euo pipefail\npython3.12 -I -S -B '+ns+'/receive.py --phase prepare'+baseArgs+
      ' --output "$RUNNER_TEMP/current3206-complete-report-preparation" --handoff "$RUNNER_TEMP/current3206-complete-report-handoff"\n'};
 const finalizerCode=
  'set -euo pipefail\npython3.12 -I -S -B - <<\'PY\'\nimport hashlib,json,os,re,types,time,urllib.error\nfrom pathlib import Path\npath=Path(".owner69-readonly-legacy/tools/explicit2492_short32_failure_recovery_v1/recover.py").absolute()\nraw=path.read_bytes()\nassert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())=={"bytes":51045,"sha256":"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"}\nhelper=types.ModuleType("current3206_unchanged_artifact_finalizer")\nhelper.__file__=str(path)\nexec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),helper.__dict__)\ncontract={"repository":"TrillionniumFoundation/HeptaTorch"}\nchosen="FIRST" if os.environ["FIRST_OUTCOME"]=="success" else "RETRY"\nassert os.environ[chosen+"_OUTCOME"]=="success"\nnumber=os.environ[chosen+"_ID"];digest=os.environ[chosen+"_DIGEST"]\nassert re.fullmatch(r"[1-9][0-9]*",number) and re.fullmatch(r"[0-9a-f]{64}",digest)\noutput=Path(os.environ["RUNNER_TEMP"])/"current3206-window-handoff-finalization"\noutput.mkdir(exist_ok=False)\ntoken=os.environ.pop("GITHUB_TOKEN")\ntry:\n    artifact=None\n    for attempt in range(3):\n        try:\n            artifact=helper.api_json(contract,"/actions/artifacts/"+number,token,output/("official-%d.json"%attempt))\n            break\n        except urllib.error.HTTPError as error:\n            code=error.code\n            (output/("official-%d-error.json"%attempt)).write_text(json.dumps(dict(attempt=attempt,status=code),sort_keys=True)+"\\n")\n            error.close()\n            if code!=404 or attempt==2: raise\n            time.sleep(2)\n    assert artifact is not None\nfinally:\n    del token\nname="current3206-complete-report-windows-"+os.environ["GITHUB_RUN_ID"]+"-"+os.environ["GITHUB_RUN_ATTEMPT"]\nif chosen=="RETRY": name+="-retry"\nassert artifact["id"]==int(number) and artifact["digest"]=="sha256:"+digest and artifact["name"]==name\nassert artifact["expired"] is False and artifact["workflow_run"]["id"]==int(os.environ["GITHUB_RUN_ID"])\nassert artifact["workflow_run"]["head_sha"]==os.environ["GITHUB_SHA"]\nassert type(artifact["size_in_bytes"]) is int and 0<artifact["size_in_bytes"]<=2147483648\nassert os.environ["RECEIPT_OUTCOME"]=="success","complete original preparation did not pass"\nwith Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as stream:\n    stream.write("artifact_id="+number+"\\n")\n    stream.write("artifact_sha256="+digest+"\\n")\n    stream.write("artifact_bytes="+str(artifact["size_in_bytes"])+"\\n")\nprint(json.dumps(dict(status="COMPLETE_CURRENT3206_WINDOW_HANDOFF_UPLOAD_FINALIZED",official_artifact=artifact,original_container_downloads=1,native_reexecuted=False,Torch_reexecuted=False),sort_keys=True),flush=True)\nPY\n';
 const finalizer={name:"Bind the entire official finalized handoff artifact",id:"finalize",if:"always()",env:{
  GITHUB_TOKEN:expr("github.token"),FIRST_OUTCOME:expr("steps.evidence.outcome"),FIRST_ID:expr("steps.evidence.outputs.artifact-id"),FIRST_DIGEST:expr("steps.evidence.outputs.artifact-digest"),
  RETRY_OUTCOME:expr("steps.retry.outcome"),RETRY_ID:expr("steps.retry.outputs.artifact-id"),RETRY_DIGEST:expr("steps.retry.outputs.artifact-digest"),RECEIPT_OUTCOME:expr("steps.receipt.outcome")},run:finalizerCode};
 const prepare={name:"Receive complete original3206 archive and freeze bounded windows","runs-on":"ubuntu-24.04","timeout-minutes":30,
  outputs:{windows:expr("steps.receipt.outputs.windows"),index_sha256:expr("steps.receipt.outputs.index_sha256"),index_bytes:expr("steps.receipt.outputs.index_bytes"),
   artifact_id:expr("steps.finalize.outputs.artifact_id"),artifact_sha256:expr("steps.finalize.outputs.artifact_sha256"),artifact_bytes:expr("steps.finalize.outputs.artifact_bytes")},
  steps:[...checkouts,sourceCheck,receiver,
   upload("Upload the complete ordered handoff once","evidence","always()",expr("runner.temp")+"/current3206-complete-report-handoff/",artifactName),
   upload("Retry the same complete handoff upload once","retry","always() && steps.evidence.outcome == 'failure'",expr("runner.temp")+"/current3206-complete-report-handoff/",artifactName+"-retry"),
   finalizer,
   upload("Retain complete preparation diagnostics and original metadata","diagnostics","always()",[
    expr("runner.temp")+"/current3206-complete-report-preparation/source-admission/",
    expr("runner.temp")+"/current3206-complete-report-preparation/*.json",
    expr("runner.temp")+"/current3206-complete-report-preparation/complete-members/manifest.json",
    expr("runner.temp")+"/current3206-complete-report-preparation/complete-members/checksums.json",
    expr("runner.temp")+"/current3206-complete-report-preparation/complete-members/readback.json",
    expr("runner.temp")+"/current3206-window-handoff-finalization/"
   ].join("\n"),"current3206-window-preparation-diagnostics-"+expr("github.run_id")+"-"+expr("github.run_attempt"))
  ]};
 const windowReceiver={name:"Read one exact whole window from the smaller immutable handoff",id:"receipt",env:{
   GITHUB_TOKEN:expr("github.token"),HANDOFF_ID:expr("needs.prepare.outputs.artifact_id"),
   HANDOFF_SHA256:expr("needs.prepare.outputs.artifact_sha256"),HANDOFF_BYTES:expr("needs.prepare.outputs.artifact_bytes"),
   INDEX_SHA256:expr("needs.prepare.outputs.index_sha256"),INDEX_BYTES:expr("needs.prepare.outputs.index_bytes"),WINDOW_INDEX:expr("matrix.window")
  },run:'set -euo pipefail\npython3.12 -I -S -B '+ns+'/receive.py --phase window'+baseArgs+
  ' --output "$RUNNER_TEMP/current3206-original-report-window" --handoff-id "$HANDOFF_ID" --handoff-sha256 "$HANDOFF_SHA256" --handoff-bytes "$HANDOFF_BYTES" --index-sha256 "$INDEX_SHA256" --index-bytes "$INDEX_BYTES" --window-index "$WINDOW_INDEX"\n'};
 const windows={name:"Receive complete current3206 report window "+expr("matrix.window"),needs:["prepare"],"runs-on":"ubuntu-24.04","timeout-minutes":30,
  strategy:{"fail-fast":false,"max-parallel":3,matrix:{window:expr("fromJSON(needs.prepare.outputs.windows)")}},
  steps:[...checkouts,sourceCheck,windowReceiver,
   upload("Retain every original byte and proof for this window","evidence","always()",[
    expr("runner.temp")+"/current3206-original-report-window/window-payloads/",
    expr("runner.temp")+"/current3206-original-report-window/current-read-only-execution.json",
    expr("runner.temp")+"/current3206-original-report-window/current-window-execution.json",
    expr("runner.temp")+"/current3206-original-report-window/source-admission/",
    expr("runner.temp")+"/current3206-original-report-window/handoff-before.json",
    expr("runner.temp")+"/current3206-original-report-window/handoff-after.json"
   ].join("\n"),"current3206-original-report-window-"+expr("matrix.window")+"-"+expr("github.run_id")+"-"+expr("github.run_attempt"))
  ]};
 delete prepare.steps.at(-1)["continue-on-error"];
 delete windows.steps.at(-1)["continue-on-error"];
 const document={name:"Read whole actual3206 success reports with bounded original byte windows",
  on:{push:{branches:["hia/continuation-20261215"],paths:[ns+"/**",wf]},workflow_dispatch:{}},
  permissions:{contents:"read",actions:"read"},
  concurrency:{group:"current3206-read-only-success-reports-"+expr("github.ref"),"cancel-in-progress":false},
  jobs:{prepare,windows}};
 return JSON.stringify(document,null,2)+"\n";
}
