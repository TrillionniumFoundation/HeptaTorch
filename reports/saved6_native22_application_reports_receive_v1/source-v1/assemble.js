function assembleSaved6BodyPublication(input,U){
  const checks=[];
  function ok(value,label,details){const row={label,pass:!!value};if(details!==undefined)row.details=details;checks.push(row);if(!value)throw new Error("Saved6 body publication: "+label);}
  const same=(a,b)=>JSON.stringify(ordered(a))===JSON.stringify(ordered(b));
  const canonical=v=>JSON.stringify(v,null,2)+"\n";
  function ordered(v){if(Array.isArray(v))return v.map(ordered);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])]));return v;}
  const pythonRaw=v=>canonical(ordered(v)).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
  function tx(label,before,edits,expected){
    let text=before;
    const rows=[];
    edits.forEach((e,i)=>{
      ok(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string",label+" typed edit "+i);
      ok(text.slice(e.offset,e.offset+e.before.length)===e.before,label+" exact before "+i);
      const previous=text;text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);
      ok(text.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact after "+i);
      ok(text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length)===previous,label+" coordinate inverse "+i);
      let inverseAfter=e.after,inverseBefore=e.before,context=null;
      if(!inverseAfter.length){
        let extent=96;
        for(;;){const start=Math.max(0,e.offset-extent),end=Math.min(text.length,e.offset+extent);
          inverseAfter=text.slice(start,end);inverseBefore=previous.slice(start,e.offset+e.before.length+(end-e.offset));
          context={start,end,complete_after:inverseAfter,complete_before:inverseBefore};
          if(inverseAfter.length&&text.indexOf(inverseAfter)===text.lastIndexOf(inverseAfter))break;
          ok(extent<text.length,label+" deletion inverse context exists "+i);extent=Math.min(text.length,extent*2);
        }
      }
      ok(inverseAfter.length>0&&text.indexOf(inverseAfter)===text.lastIndexOf(inverseAfter),label+" unique whole global inverse token "+i);
      ok(text.replace(inverseAfter,inverseBefore)===previous,label+" global inverse "+i);
      rows.push({...e,index:i,before_whole:U.identity(previous),after_whole:U.identity(text),deletion_inverse_context:context});
    });
    ok(text===expected,label+" complete forward");
    for(let i=edits.length-1;i>=0;i--){const e=edits[i];ok(text.slice(e.offset,e.offset+e.after.length)===e.after,label+" reverse step "+i);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
    ok(text===before,label+" complete reverse");
    return {label,before:U.identity(before),after:U.identity(expected),edits:rows,complete_before:before,complete_after:expected};
  }
  function wholeTx(label,before,after){
    if(before===after)return {label,unchanged:true,before:U.identity(before),after:U.identity(after),edits:[]};
    let start=0;while(start<before.length&&start<after.length&&before[start]===after[start])start++;
    let end=0;while(end<before.length-start&&end<after.length-start&&before[before.length-1-end]===after[after.length-1-end])end++;
    const edit={offset:start,before:before.slice(start,before.length-end),after:after.slice(start,after.length-end)};
    const result=before.slice(0,start)+edit.after+before.slice(start+edit.before.length);
    ok(result===after,label+" whole exact forward");
    ok(result.slice(0,start)+edit.before+result.slice(start+edit.after.length)===before,label+" whole coordinate inverse");
    ok(result===after&&result.slice(0,start)===before.slice(0,start)&&result.slice(start+edit.after.length)===before.slice(start+edit.before.length),label+" entire unchanged prefix and suffix");
    return {label,unchanged:false,before:U.identity(before),after:U.identity(after),edits:[edit],complete_before:before,complete_after:after};
  }
  const OLD="tools/saved6_native22_application_manifest_receive_v1";
  const NS="tools/saved6_native22_application_reports_receive_v1";
  const WF=".github/workflows/hia-saved6-native22-application-reports-receive.yml";
  const OWF=".github/workflows/hia-saved6-native22-application-manifest-receive.yml";
  ok(input.namespace===NS&&input.workflow===WF,"new isolated namespace and workflow");
  const old=input.complete_original_sources;
  ok(old&&Object.keys(old).length===32&&input.complete_original_source_files_roster.length===32,"entire old32 source roster");
  for(const row of input.complete_original_source_files_roster)ok(typeof old[row.path]==="string"&&same(U.identity(old[row.path]),{bytes:row.bytes,sha256:row.sha256}),"whole original source "+row.path);
  ok(old[OLD+"/receive.py"]===input.complete_original_driver&&old[OLD+"/source-contract.json"]===input.complete_original_contract,"complete original driver and contract exact");
  ok(old[OLD+"/source-lock.json"]===input.complete_original_lock&&old[OWF]===input.complete_original_workflow,"complete original lock and workflow exact");
  ok(old[OLD+"/basis-driver.py"]===input.complete_original_Bool_basis_driver,"whole original Bool archive basis exact");
  const originalContract=JSON.parse(input.complete_original_contract),contract=JSON.parse(input.complete_contract);
  ok(contract.current_workflow===WF&&contract.mode==="COMPLETE_FIXED_ORIGINAL_REPORT_WINDOW_ONLY","exact new read-only report scope");
  ok(same(contract.limits,originalContract.limits),"all original numeric bounds unchanged");
  const allowed=new Set(["schema","current_workflow","mode","limits_scope","original_application_root","original_native_root","fixed_actual_selection","fixed_actual_selection_path","fixed_actual_manifest_receiving","complete_body_windows","fixed_oversized_original_members_manifest","fixed_oversized_original_members","body_windows_executed"]);
  for(const key of Object.keys(originalContract))if(!allowed.has(key))ok(same(contract[key],originalContract[key]),"whole original contract field preserved "+key);
  for(const key of Object.keys(contract))ok(Object.prototype.hasOwnProperty.call(originalContract,key)||allowed.has(key),"only explicit new contract field "+key);
  ok(contract.limits.maximum_selected_file_count===2048&&contract.limits.maximum_original_member_bytes===67108864&&contract.limits.maximum_selected_original_bytes===268435456,"old selection limits");
  ok(contract.limits.maximum_total_export_bytes===402653184&&contract.limits.maximum_encoded_characters===33554432&&contract.limits.maximum_part_bytes===900000&&contract.limits.maximum_original_stream_bytes===1048576&&contract.limits.chunk_characters===16384,"old complete byte transport limits");
  const selection=JSON.parse(input.complete_selection_raw);
  ok(same(U.identity(input.complete_selection_raw),contract.fixed_actual_selection),"whole actual selection bytes fixed");
  ok(same(selection.original_manifest,contract.manifest)&&same(selection.unchanged_limits,contract.limits),"actual manifest and complete original limits bound");
  ok(selection.chosen_files.length===4861&&selection.chosen_file_count===4861&&selection.chosen_total_bytes===247561021,"complete actual population");
  ok(same(selection.failed_bounds,["original_member_bytes","selected_file_count"])&&selection.complete_bounds.selected_file_count===false,"original global count refusal remains false");
  ok(same(selection.chosen_files.map(r=>r.path),[...new Set(selection.chosen_files.map(r=>r.path))].sort()),"unique complete original sorted paths");
  let cursor=0,total=0;const windowRows=[];
  for(const [i,w]of contract.complete_body_windows.entries()){
    ok(w.index===i&&w.start===cursor&&w.end>w.start&&w.end<=selection.chosen_files.length,"window contiguous exact coordinates "+i);
    const rows=selection.chosen_files.slice(w.start,w.end),bytes=rows.reduce((a,r)=>a+r.identity.bytes,0);
    ok(rows.length===w.file_count&&rows.length<=contract.limits.maximum_selected_file_count&&bytes===w.file_bytes&&bytes<=contract.limits.maximum_selected_original_bytes,"window unchanged count and bytes "+i);
    ok(same(U.identity(pythonRaw(rows)),w.complete_selected_records),"whole Python-serialized selected rows "+i);
    for(const row of rows)ok(row.identity.bytes<=contract.limits.maximum_original_member_bytes||same(contract.fixed_oversized_original_members_manifest,contract.manifest)&&same(row.identity,contract.fixed_oversized_original_members[row.path]),"fixed original member admission "+i+" "+row.path);
    cursor=w.end;total+=bytes;windowRows.push({window:i,files:rows.length,bytes,ordered_rows:w.complete_selected_records});
  }
  ok(contract.complete_body_windows.length===3&&cursor===4861&&total===247561021,"all actual selected original bytes covered once by three windows");
  const oversized=Object.fromEntries(selection.chosen_files.filter(r=>r.identity.bytes>contract.limits.maximum_original_member_bytes).map(r=>[r.path,r.identity]));
  ok(same(oversized,contract.fixed_oversized_original_members)&&same(Object.keys(oversized),["application/qualification/report.json","application/report.json"]),"only the two complete measured original exceptions");
  ok(contract.body_windows_executed===false&&contract.qualification==="HOLD","unexecuted producer remains HOLD");
  const driverTx=tx("complete driver",input.complete_original_driver,input.complete_driver_edits,input.complete_driver);
  const admissionTx=tx("source admission",input.complete_original_source_admission,input.complete_source_admission_edits,input.complete_source_admission);
  const archiveTx=tx("original complete archive reader",input.complete_original_archive_function,[...input.complete_archive_edits,input.complete_archive_diagnostic_edit],input.complete_archive_function);
  ok(input.complete_driver_edits.length===10&&input.complete_driver.includes(input.complete_source_admission)&&input.complete_driver.includes(input.complete_archive_function),"whole final driver includes exact10 derived blocks");
  ok(input.complete_driver.includes("CONTRACT_PIN = "+JSON.stringify(U.identity(input.complete_contract)))&&input.complete_driver.includes('NAMESPACE = "'+NS+'"'),"whole current contract and namespace hard pins");
  ok(input.complete_new_README.includes("global selection of 4,861 files still FAILS")&&input.complete_new_README.includes("combined encoded bytes fit the original 32 MiB global bound"),"explicit historical global count failure and unknown combined encoded total");
  const files={},unchanged=[];
  const replaced=new Set(["receive.py","source-contract.json","source-construction.json","README.md","source-lock.json"]);
  for(const [path,raw]of Object.entries(old)){
    if(path===OWF)continue;
    ok(path.startsWith(OLD+"/"),"old source remains within exact namespace "+path);
    const leaf=path.slice(OLD.length+1);if(replaced.has(leaf))continue;
    files[NS+"/"+leaf]=raw;unchanged.push({original_path:path,path:NS+"/"+leaf,identity:U.identity(raw)});
  }
  files[NS+"/receive.py"]=input.complete_driver;
  files[NS+"/source-contract.json"]=input.complete_contract;
  files[NS+"/README.md"]=input.complete_new_README;
  files[NS+"/basis-manifest-receive.py"]=input.complete_original_driver;
  files[NS+"/original-selection.json"]=input.complete_selection_raw;
  const construction={
    schema:"heptatorch.saved6-native22.application-reports-receive.source-construction.v1",
    status:"PASS_SOURCE_CONSTRUCTION_ONLY",parent_publication:input.fixed_original_source_publication,
    complete_original_source_files_roster:input.complete_original_source_files_roster,
    complete_driver_transaction:driverTx,complete_admission_transaction:admissionTx,
    complete_archive_transaction:archiveTx,
    complete_contract_transaction:wholeTx("whole exact contract",input.complete_original_contract,input.complete_contract),
    complete_README_transaction:wholeTx("whole exact scope README",old[OLD+"/README.md"],input.complete_new_README),
    complete_unchanged_sources:unchanged,
    original_actual_selection:input.complete_actual_selection,
    original_actual_metadata_ready:input.complete_actual_metadata_ready,
    complete_preparation_failures:input.complete_preparation_failures,
    original_global_selection_refusal_preserved:true,combined_original_encoded_total:null,
    combined_original_32MiB_encoded_limit_passed:null,
    Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
  files[NS+"/source-construction.json"]=canonical(construction);
  const lock={
    schema:"heptatorch.saved6-native22.application-reports-receive.source-lock.v1",
    files:Object.fromEntries(Object.keys(files).sort().map(p=>[p,U.identity(files[p])])),
    scope:"Three independently bounded fixed original report windows. The original global2048 count failure remains failure; no combined32MiB encoded-total pass is claimed.",
    qualification:"HOLD"
  };
  ok(Object.keys(lock.files).length===32,"all32 executable/source basis inputs fully locked");
  files[NS+"/source-lock.json"]=canonical(lock);
  const expression=name=>"${"+"{ "+name+" }}";
  const workflow=JSON.parse(input.complete_original_workflow);
  workflow.name="Receive complete original Saved6 native22 report windows without replay";
  workflow.on.push.paths=[NS+"/**",WF];
  workflow.concurrency.group="hia-saved6-native22-report-windows-"+expression("github.ref");
  const job=workflow.jobs.receive;job.name="Original Saved6 report window "+expression("matrix.window");
  job.strategy={"fail-fast":false,"max-parallel":1,matrix:{window:[0,1,2]}};
  const steps=job.steps;
  steps[0].name="Checkout only exact Saved6 native22 complete-report receiver sources";
  steps[0].with["sparse-checkout"]=NS+"\n";
  const entryPins=JSON.stringify({[NS+"/receive.py"]:U.identity(files[NS+"/receive.py"]),[NS+"/source-lock.json"]:U.identity(files[NS+"/source-lock.json"])});
  steps[1].run="set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B - <<'PY'\nimport hashlib,sys\nfrom pathlib import Path\nassert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\nexpected="+entryPins+"\nfor name,pin in expected.items():\n p=Path(name).resolve(strict=True);raw=p.read_bytes()\n assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==pin\nprint('PASS_FIXED_RECEIVER_ENTRY_AND_COMPLETE_LOCK')\nPY\n";
  steps[2].name="Receive one exact complete original report window with full archive readback";
  steps[2].env={GH_TOKEN:expression("github.token"),SAVED6_BODY_WINDOW:expression("matrix.window"),
    SAVED6_BODY_OUTPUT:expression("runner.temp")+"/hia-saved6-native22-reports-window-"+expression("matrix.window"),
    SAVED6_BODY_CACHE:expression("runner.temp")+"/hia-saved6-native22-reports-cache-window-"+expression("matrix.window")};
  steps[2].run="set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "+NS+"/receive.py --source-lock-sha256 "+U.identity(files[NS+"/source-lock.json"]).sha256+' --window "$SAVED6_BODY_WINDOW" --output "$SAVED6_BODY_OUTPUT" --cache "$SAVED6_BODY_CACHE"\n';
  steps[3].with.name="hia-saved6-native22-reports-"+expression("github.run_id")+"-"+expression("github.run_attempt")+"-window-"+expression("matrix.window");
  steps[3].with.path=expression("runner.temp")+"/hia-saved6-native22-reports-window-"+expression("matrix.window")+"/";
  steps[4].env.SAVED6_BODY_WINDOW=expression("matrix.window");
  steps[4].run="python3.12 -I -S -B - <<'PY'\nimport json,os,re\nassert re.fullmatch('[1-9][0-9]*',os.environ['RECEIPT_ID'])\nassert re.fullmatch('[0-9a-f]{64}',os.environ['RECEIPT_DIGEST'])\nassert os.environ['SAVED6_BODY_WINDOW'] in ('0','1','2')\nprint(json.dumps(dict(status='SAVED6_NATIVE22_REPORT_WINDOW_RECEIPT_ARTIFACT',window=int(os.environ['SAVED6_BODY_WINDOW']),artifact_id=int(os.environ['RECEIPT_ID']),sha256=os.environ['RECEIPT_DIGEST']),sort_keys=True))\nPY\n";
  files[WF]=canonical(workflow);
  const originalWorkflow=JSON.parse(input.complete_original_workflow);
  ok(Object.keys(files).length===34&&steps.length===5,"exact34 production files and original five workflow steps");
  ok(same(workflow.permissions,originalWorkflow.permissions)&&job["timeout-minutes"]===90&&job["runs-on"]===originalWorkflow.jobs.receive["runs-on"],"original read-only permissions host and90minute bound");
  ok(steps[0].uses===originalWorkflow.jobs.receive.steps[0].uses&&steps[3].uses===originalWorkflow.jobs.receive.steps[3].uses&&steps[3].if==="always()"&&steps[4].if===originalWorkflow.jobs.receive.steps[4].if,"original pinned actions and failed-attempt custody");
  for(const name of ["archive_xz.py","original_zip_receiver.py","original_download.py"])ok(files[NS+"/"+name]===old[OLD+"/"+name],"entire original parser/downloader unchanged "+name);
  const transactions=[];
  for(const [path,raw]of Object.entries(files)){
    if(path===WF){transactions.push({...wholeTx("workflow",old[OWF],raw),original_path:OWF,path});continue;}
    const leaf=path.slice(NS.length+1),before=old[OLD+"/"+leaf];
    if(before===undefined){transactions.push({label:"new complete isolated source",original_path:null,path,before:null,after:U.identity(raw),complete_after:raw,whole_delete_inverse:true});continue;}
    transactions.push({...wholeTx("complete source "+leaf,before,raw),original_path:OLD+"/"+leaf,path});
  }
  const roster=Object.keys(files).sort().map(path=>({path,...U.identity(files[path])}));
  return {schema:"heptatorch.saved6-native22.application-reports-receive.publication.v1",status:"PASS_SOURCE_CONSTRUCTION_ONLY",namespace:NS,workflow:WF,
    complete_files:files,complete_file_roster:roster,complete_file_transactions:transactions,
    complete_original_source_files_roster:input.complete_original_source_files_roster,
    complete_body_windows:windowRows,complete_actual_selection:U.identity(input.complete_selection_raw),
    complete_driver_transaction:driverTx,complete_source_admission_transaction:admissionTx,complete_archive_transaction:archiveTx,
    original_global_selection_failed_bounds:selection.failed_bounds,combined_encoded_total:null,combined_32MiB_encoded_bound_passed:null,
    complete_checks:checks,check_count:checks.length,
    Python_executed:false,original_application_rerun:false,archive_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
