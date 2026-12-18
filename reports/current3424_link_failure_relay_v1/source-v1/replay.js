async function replayCompleteLinkFailureRelay(packet, readBlob) {
  const I = new Function(packet.complete_identity_utility)();
  function need(ok, message) { if (!ok) throw Error("complete fixed link-failure replay: " + message); }
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  async function read(row) {
    const raw=await readBlob(row.blob);
    need(typeof raw==="string"&&same(I.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole immutable source input "+row.path);
    return raw;
  }
  const files={},inputs={};
  for(const row of packet.production_roster) {
    const raw=await read(row);
    need(raw===packet.complete_files[row.path],"complete new production body "+row.path);
    files[row.path]=raw;
  }
  for(const row of packet.fixed_input_roster) inputs[row.path]=await read(row);
  const originalWorkflow=await read(packet.original_relay_workflow);
  const originalInspector=await read(packet.original_inspector);
  need(originalInspector===files[packet.namespace+"/original_inspect_stack.py"],"complete unchanged original inspector body");
  function inverse(t) {
    let s=t.complete_original;
    need(same(I.identity(s),t.ledger.original),"whole original transaction input");
    for(const e of t.ledger.edits) {
      need(s.split(e.before).length===2&&s.indexOf(e.before)===e.at&&same(I.identity(s),e.original),"forward complete source context");
      s=s.slice(0,e.at)+e.after+s.slice(e.at+e.before.length);
      need(same(I.identity(s),e.current),"whole transaction intermediate");
    }
    need(s===t.current&&same(I.identity(s),t.ledger.current),"whole transaction target");
    let g=s,p=s;
    for(const e of [...t.ledger.edits].reverse()) {
      need(g.split(e.after).length===2&&p.slice(e.at,e.at+e.after.length)===e.after,"both complete inverse contexts");
      g=g.replace(e.after,e.before);
      p=p.slice(0,e.at)+e.before+p.slice(e.at+e.after.length);
    }
    need(g===p&&p===t.complete_original,"both complete source inverses");
    return s;
  }
  need(packet.complete_workflow_transaction.complete_original===originalWorkflow,"fixed complete original workflow bytes");
  need(inverse(packet.complete_workflow_transaction)===files[packet.workflow],"entire new workflow derives from original");
  need(inverse(packet.complete_prepublication_pin_repair)===files[packet.workflow],"full prepublication duplicate-path repair and inverse");
  const fn=new Function(packet.complete_review_program+"\nreturn reviewCompleteLinkFailureRelay;")();
  const result=fn(files,inputs,originalWorkflow,I.identity);
  need(same(result,packet.complete_review_result),"every complete source review value reproduced");
  return {status:"PASS_COMPLETE_LINK_FAILURE_RELAY_SOURCE_REPLAY_ONLY",
    complete_production_files:Object.keys(files).length,
    complete_fixed_inputs:Object.keys(inputs).length,
    complete_independent_original_review_sources:2,
    complete_source_checks:result.complete_checks,
    complete_review_identity:I.identity(JSON.stringify(result,null,2)+"\n"),
    planned_complete_streams:152,
    Python_executed:false,original_artifact_downloaded:false,
    actual_ELF_received:false,first_native_linker_refusal_proven:false,
    compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
    qualification:"HOLD"};
}
