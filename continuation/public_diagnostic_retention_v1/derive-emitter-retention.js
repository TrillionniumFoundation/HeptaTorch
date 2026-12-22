// Exact bounded source derivation only. This program executes no CPython, HIA or native process.
function createPublicDiagnosticRetentionPatch(H) {
  "use strict";
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?
    Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n";
  const same=(a,b)=>encode(a)===encode(b);
  function functions(raw){
    const starts=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];
    return starts.map((x,i)=>({name:x[1],body:raw.slice(x.index,i+1<starts.length?starts[i+1].index:raw.indexOf('\nif __name__ == "__main__":',x.index))}));
  }
  async function run(I,readWhole){
    const checks=[];
    const need=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,passed:true});};
    need(I.schema==="heptatorch.public-diagnostic-retention.fixed-input.v1","fixed input schema");
    need(I.base_commit==="3b84f3c88f16295ee29aa0de4a888ec7c9dbe57b"&&I.base_tree==="7e8cc61f66fefc1be0854bc5ead65257610ffe6a","actual running production basis");
    const raw={};
    for(const role of ["emitter","training_run","supervisor"]){
      raw[role]=await readWhole(I.sources[role]);
      need(typeof raw[role]==="string","whole source string "+role);
      need(["blob_sha","bytes","sha256"].every(k=>H.identity(raw[role])[k]===I.sources[role][k]),"three exact source identities "+role);
    }
    need(raw.training_run.includes('primary=error;report["error"]=traceback.format_exc()'),"original complete training traceback field");
    need(raw.training_run.includes('complete_original_runner=C.decode(inputs.read(runner))'),"original whole runner JSON field");
    for(const term of ['receipt["started"] is True','receipt["exit_code"]==0','receipt["stdout_EOF"] is True','receipt["stderr_EOF"] is True','not receipt["forced_cleanup"]','not receipt.get("timed_out")','not receipt.get("execution_error")','not receipt["cleanup_errors"]','not receipt["running_descendants_after_cleanup"]','not receipt["terminated_process_groups"]','raw==b""']){
      need(raw.training_run.includes(term),"original strict process/readback predicate "+term);
    }
    need(raw.supervisor.includes("def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):"),"actual original supervisor signature");
    need(raw.supervisor.includes("(directory / 'runner.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\\n')"),"actual full runner is physically saved");
    need(raw.supervisor.includes("console.buffer.write(raw); console.buffer.flush()"),"actual original child raw stream mirroring remains outside emitter");
    need(I.edits.length===4&&same(I.edits.map(e=>e.id),["complete-original-training-error","whole-original-failed-runner","read-original-runner-without-projection","recognize-original-training-process-refusal"]),"exact four scoped edits");
    let candidate=raw.emitter;const applied=[];
    for(const e of I.edits){
      need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after,"nonempty literal replacement "+e.id);
      need(candidate.split(e.before).length===2,"unique full old literal "+e.id);
      const at=candidate.indexOf(e.before),prior=candidate;
      candidate=candidate.slice(0,at)+e.after+candidate.slice(at+e.before.length);
      need(candidate.replace(e.after,e.before)===prior,"immediate exact inverse "+e.id);
      applied.push({...e,offset_in_current_before_UTF8:H.utf8(prior.slice(0,at)).length});
    }
    need(same(H.identity(candidate),I.expected_after),"fixed candidate whole three identities");
    let restored=candidate;
    for(const e of [...I.edits].reverse()){
      need(restored.split(e.after).length===2,"unique full new literal "+e.id);
      restored=restored.replace(e.after,e.before);
    }
    need(restored===raw.emitter,"complete reverse source equals actual production before");
    need(same(H.identity(restored),H.identity(raw.emitter)),"whole inverse triple identity");
    const oldFunctions=functions(raw.emitter),newFunctions=functions(candidate);
    need(same(oldFunctions.map(x=>x.name),newFunctions.map(x=>x.name)),"original seven-function inventory preserved");
    need(oldFunctions.length===7,"original function count");
    const function_inventory=oldFunctions.map((v,i)=>{
      const next=newFunctions[i],changed=v.body!==next.body;
      need(changed===(v.name==="projection"),"only projection body changes: "+v.name);
      return {name:v.name,unchanged:!changed,before:H.identity(v.body),after:H.identity(next.body)};
    });
    for(const token of ["REPORT_LIMIT = 64 << 20","PROJECTION_LIMIT = 2 << 20","LOG_LIMIT = 12 << 20","CHUNK = 4096",'PREFIX = "PUBLIC4005_DIAGNOSTIC "']){
      need(raw.emitter.includes(token)&&candidate.includes(token),"unchanged framing/budget "+token);
    }
    need(raw.emitter.slice(raw.emitter.indexOf("SECRET_KEYS = {"),raw.emitter.indexOf("\ndef encoded("))===candidate.slice(candidate.indexOf("SECRET_KEYS = {"),candidate.indexOf("\ndef encoded(")),"complete credential keys and token filter unchanged");
    const production={path:I.sources.emitter.path,before:H.identity(raw.emitter),after:H.identity(candidate)};
    const component={schema:"heptatorch.public-diagnostic-retention.complete-forward-inverse.v1",base_commit:I.base_commit,base_tree:I.base_tree,production,actual_sources:I.sources,edits:applied,complete_before_source:raw.emitter,complete_after_source:candidate,complete_restored_source:restored,function_inventory,qualification:{source_derivation_only:true,actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false,original_running_job_changed:false,execution_or_exit_predicates_changed:false,credential_filters_or_caps_changed:false}};
    const component_raw=encode(component);
    const result={schema:"heptatorch.public-diagnostic-retention.complete-generation-return.v1",actual_sources:I.sources,production,component:H.identity(component_raw),checks,check_count:checks.length,function_inventory,complete_forward_and_inverse_verified:true,qualification:component.qualification};
    return {candidate_raw:candidate,component_raw,return_raw:encode(result)};
  }
  return {run,encode};
}
