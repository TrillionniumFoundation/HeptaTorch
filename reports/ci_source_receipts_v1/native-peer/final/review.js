async function reviewSourceReceipt(fixed,readWhole,U,G){
  const checks=[],reads=[],raws={};
  const need=(ok,label)=>{if(!ok)throw new Error("source receipt peer: "+label);checks.push({label,passed:true});};
  const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  const roles=Object.keys(fixed.sources);
  const settled=await Promise.allSettled(roles.map(role=>readWhole(fixed.sources[role])));
  for(let i=0;i<roles.length;i++){
    const role=roles[i],s=settled[i];need(s.status==="fulfilled","whole source read "+role);
    const raw=s.value,p=fixed.sources[role];need(typeof raw==="string","whole UTF8 source "+role);
    const got=identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]),"whole source identity "+role);
    raws[role]=raw;reads.push({role,...got});
  }
  function block(raw,name,indent=""){
    const m=new RegExp("^"+indent+"(?:def|class) "+name+"(?:\\(|:)","m").exec(raw);
    need(!!m,"complete lexical block "+name);
    const rest=raw.slice(m.index),r=new RegExp("^"+indent+"(?:def|class) ","gm");r.lastIndex=1;
    const next=r.exec(rest);return rest.slice(0,next?next.index:rest.length);
  }
  const old=raws.old_exporter,current=raws.exporter;
  const oldClass=block(old,"Github"),newClass=block(current,"Github");
  let derived=old;const edits=[];
  for(const name of ["__init__","_exchange","request"]){
    const before=block(oldClass,name,"    "),after=block(newClass,name,"    ");
    const offset=derived.indexOf(before);
    need(offset>=0&&derived.indexOf(before,offset+1)<0,"unique complete changed method "+name);
    edits.push({label:"Github."+name,offset,before,after});
    derived=derived.slice(0,offset)+after+derived.slice(offset+before.length);
  }
  const beforeMain=block(old,"main"),afterMain=block(current,"finalize")+block(current,"main");
  const offset=derived.indexOf(beforeMain);
  need(offset>=0&&derived.indexOf(beforeMain,offset+1)<0,"unique main/finalize boundary");
  edits.push({label:"main and explicit finalize boundary",offset,before:beforeMain,after:afterMain});
  derived=derived.slice(0,offset)+afterMain+derived.slice(offset+beforeMain.length);
  need(derived===current,"four complete code edits produce every corrected exporter byte");
  let inverse=current;
  for(const edit of edits.slice().reverse()){
    need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact reverse "+edit.label);
    inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
  }
  need(inverse===old,"complete inverse returns original exporter");
  for(const name of ["need","identity","encode","decode","physical","canonical_relative","directory_root","inventory","read_regular","snapshot","recheck","context","source_plan","write_new","export_snapshot"]){
    need(block(old,name)===block(current,name),"complete original predicate and transport body unchanged "+name);
  }
  need(block(old,"Journal")===block(current,"Journal"),"original Journal body unchanged");
  for(const name of ["artifact","_get","ensure_blob"]){
    need(block(oldClass,name,"    ")===block(newClass,name,"    "),"original immutable IO body unchanged "+name);
  }
  const exchange=block(newClass,"_exchange","    "),request=block(newClass,"request","    "),finalize=block(current,"finalize");
  for(const text of [
    'response.headers.get_all("Content-Length", [])',
    'need(len(lengths) <= 1',
    'need(declared is None or declared <= MAX_HTTP_BYTES',
    'need(not (response.chunked and lengths)',
    'raw = response.read(MAX_HTTP_BYTES + 1)',
    'need(declared is None or len(raw) == declared, "HTTP_PREMATURE_EOF")',
    'tail = response.read(1)',
    'tail == b"" and response.isclosed() and response.length in (None, 0)',
    'complete_response_identity=identity(raw)',
    'primary = error\n            raise',
    'if primary is None:\n                    raise ReceiptError("HTTP_CLEANUP_FAILED_AFTER_COMPLETE_RETURN")'
  ])need(exchange.includes(text),"complete HTTP framing / cleanup predicate "+text);
  need(request.indexOf("self.primary_failure = original")<request.indexOf("self.record(original)"),
       "original sanitized HTTP failure retained before fallible journal");
  need(request.includes('"RETURN_RECEIVED_LOCAL_FAILURE" if wire_return else "UNKNOWN"'),
       "known received result distinguished from unknown transport");
  need(request.includes('"phase": "primary_failure_journal"')&&request.includes("self.secondary_failures.append"),
       "secondary journal failure stored separately");
  need(request.includes('need(not self.halted, "PRIOR_IO_FAILURE_NO_RETRY")')&&
       request.includes('raise ReceiptError("REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY")'),
       "UNKNOWN stops all subsequent request entry");
  need(request.includes('"complete_sanitized_original_return": original')&&
       request.includes('"actual_HTTP_called": False'),"pre-dispatch and post-return journal failures distinguished");
  need(finalize.includes("original = dict(terminal)")&&
       finalize.includes('terminal["complete_original_result_before_local_failure"] = original')&&
       finalize.includes('if code == 0:'),"finalization preserves existing failure or complete original success");
  for(const text of ['failed("journal_close", error)','failed("terminal_write_or_readback", error)',
                     'terminal["last_known_export_progress"] = dict(progress)',
                     'terminal["primary_io_failure"] = git.primary_failure',
                     'terminal["local_terminal_file"] = terminal_file'])
    need(finalize.includes(text),"complete finalization primary/secondary field "+text);
  const controls=raws.controls;
  const obligations=[
    ["fixed exporter byte identity","hashlib.sha256(raw).hexdigest()==args.exporter_sha256"],
    ["offline token refusal",'"GH_RECEIPT_TOKEN" not in os.environ'],
    ["socket refusal","socket.create_connection=forbidden_network"],
    ["HTTP connect refusal","http.client.HTTPConnection.connect=forbidden_network"],
    ["original Git vectors","d670460b4b4aece5915caf5c68d12f560a9fe3e4"],
    ["binary/UTF8/empty complete reconstruction","restored==data[row[\"path\"]]"],
    ["crosschunk exact source","E.CHUNK_BYTES+37"],
    ["prepared/complete index distinction","PREPARED_INPUTS_ONLY_SOURCE_PARTS_NOT_YET_CONFIRMED"],
    ["fixed repository/ref/run metadata","context_bad = ("],
    ["only blob mutation","disallowed API "],
    ["preexisting full readback","preexisting object entire readback without POST"],
    ["unknown one POST stop","[\"GET\",\"POST\"]"],
    ["missing readback stop","CREATED_BLOB_READBACK_MISSING_STOP_NO_RETRY"],
    ["bad full readback","WHOLE_GIT_BLOB_READBACK"],
    ["directory mutation","SOURCE_TREE_CHANGED"],
    ["symlink refusal","SOURCE_SYMLINK_REFUSED"],
    ["hardlink refusal","SOURCE_REGULAR_SINGLE_LINK_REQUIRED"],
    ["16MiB complete edge","stream.truncate(E.MAX_FILE_BYTES)"],
    ["16MiB plus one","WHOLE_FILE_LIMIT"],
    ["separate output","SEPARATE_EXPORT_DIRECTORY"],
    ["declared truncation","HTTP_PREMATURE_EOF"],
    ["ambiguous framing","HTTP_AMBIGUOUS_FRAMING"],
    ["duplicate length","lengths=(\"2\",\"2\")"],
    ["exact final EOF","HTTP_FINAL_EOF"],
    ["pre-dispatch journal failure","INTENT_CAPTURE_FAILED_NO_HTTP_CALL"],
    ["received-return journal failure","RETURN_CAPTURE_FAILED_STOP_NO_RETRY"],
    ["unknown plus journal failure","unknown plus journal failure"],
    ["cleanup after known return","RETURN_RECEIVED_LOCAL_FAILURE"],
    ["primary and close failure","truncated plus close failure"],
    ["final close/write failure matrix","((True,False),(False,True),(True,True))"],
    ["unknown plus both final failures","UNKNOWN primary survives close and report write failures"],
    ["token redaction assertion","all finalization failure evidence remains credential-free"],
    ["explicit no network assertion","NETWORK_CALLS==0"]
  ];
  for(const [label,text] of obligations)need(controls.includes(text),"CPython control SOURCE obligation "+label);
  need(!controls.includes("subprocess")&&!controls.includes("urllib")&&
       controls.includes("def _exchange(self, method, path, body):"),"in-memory Git controls cannot dispatch through original HTTP");
  const transform=new Function(raws.workflow_generator+"\nreturn addSourceReceiptWorkflow;")();
  const optimizer=transform(raws.optimizer_workflow_before,fixed.sources.optimizer_workflow_before,
    fixed.configuration,U,G);
  need(optimizer.after.text===raws.optimizer_workflow_after,"whole optimizer workflow exact generated candidate");
  const historical=transform(raws.historical_module_workflow_before,
    fixed.sources.historical_module_workflow_before,{...fixed.configuration,kind:"module3919"},U,G);
  const rejections=[];
  for(const [label,raw,pin,config] of [
    ["wrong before identity",raws.optimizer_workflow_before,{...fixed.sources.optimizer_workflow_before,sha256:"0".repeat(64)},fixed.configuration],
    ["unknown kind",raws.optimizer_workflow_before,fixed.sources.optimizer_workflow_before,{...fixed.configuration,kind:"other"}],
    ["wrong exporter path",raws.optimizer_workflow_before,fixed.sources.optimizer_workflow_before,{...fixed.configuration,exporter:{...fixed.configuration.exporter,path:"elsewhere.py"}}],
    ["repeat transform",optimizer.after.text,{path:optimizer.path,...identity(optimizer.after.text)},fixed.configuration],
    ["source timeout changed",raws.optimizer_workflow_before.replace("timeout-minutes: 15","timeout-minutes: 16"),null,fixed.configuration],
    ["additional source step",raws.optimizer_workflow_before+"      - name: Extra\n        run: true\n",null,fixed.configuration]
  ]){
    let refusal=null;try{transform(raw,pin??{path:optimizer.path,...identity(raw)},config,U,G);}catch(error){refusal=String(error);}
    need(typeof refusal==="string","SOURCE transform refusal "+label);
    rejections.push({label,refusal});
  }
  return {schema:"heptatorch.ci.source-export.peer.v2",status:"PASS_BOUNDED_SOURCE_REVIEW_ONLY",
    complete_source_reads:reads,complete_checks:checks,
    corrected_exporter:{before:{...identity(old),text:old},after:{...identity(current),text:current},complete_four_edits:edits,whole_forward_and_inverse:true},
    optimizer_workflow:optimizer,
    historical_module_transform:{scope:"HISTORICAL_SOURCE_MODEL_ONLY_NOT_FINAL_MODULE_WORKFLOW",complete:historical},
    complete_transform_refusals:rejections,
    actual_CPython_controls_executed:false,actual_export_executed:false,actual_network:false,
    source_qualification:false,native_qualification:false,refs_written:false,
    peer_scope:"Complete source bodies and exact workflow construction; offline Python controls supplied for CI and not executed here",
    remaining_requirement:"Root must transform the complete corrected current Module workflow; original three-step SOURCE body remains unchanged"};
}