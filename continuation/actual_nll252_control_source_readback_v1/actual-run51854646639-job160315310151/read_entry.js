return async function readBoundNLLControlCapture(IO,H,capturePin) {
  const PROGRAM={"path":"continuation/actual_nll252_control_source_readback_v1/read_capture.js","blob_sha":"aad3458546b7e555ca5a5c4e43c8cfba58254b80","bytes":48219,"sha256":"f1622e5874db88fb2975b5e4dc37b9ff52f81d60fb52c04f576ccb5877c6d8f2"};
  const INPUT={"path":"continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/input-pending-capture.json","blob_sha":"122e26dcd7266986cfbae7aa41a01eb819977849","bytes":8385,"sha256":"860dfbd942bc6c44c9aed92e9c6f2c72410af16c424d69f1bf5268d13f0e216b"};
  const REGISTERED={"path":"continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/registered-target.json","blob_sha":"cf65a0d909cdb466e2e186299df4c74d26ced14f","bytes":20099,"sha256":"311d8a609eb8cae42236cfe5ee59da22e8db5d77246ca4f27e4836fa861a0160"};
  const CODEC={"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};

  function need(ok,message){if(!ok)throw Error("bound-nll-control-capture: "+message);}
  function same(a,b){
    if(typeof a!==typeof b)return false;
    if(Object.is(a,b))return true;
    if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((k,n)=>k===bk[n]&&same(a[k],b[k]));
  }
  function pin4(p){return{path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function whole(pin){
    const raw=await IO.read(pin),got=H.identity(raw);
    need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),
         "complete fixed "+pin.path);
    return raw;
  }
  need(IO&&typeof IO.read==="function"&&H&&typeof H.identity==="function","fixed read-only API");
  const [programRaw,inputRaw,registeredRaw,codecRaw]=await Promise.all([
    whole(PROGRAM),whole(INPUT),whole(REGISTERED),whole(CODEC)
  ]);
  const exact=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  const inputRecord=exact.parseBody(inputRaw),registeredRecord=exact.parseBody(registeredRaw);
  need(inputRecord.unsafe_integer_lexemes.length===0&&registeredRecord.unsafe_integer_lexemes.length===0,
       "registry and fixed target numeric fields have exact safe representation");
  const input=inputRecord.value,registered=registeredRecord.value,T=input.target;
  need(input.schema==="heptatorch.nll252.source-control-capture-readback.input.v1"
    && input.status==="BOUND_REAL_NEW_JOB_AWAITING_ROOT_COMPLETE_CAPTURE"
    && input.capture===null&&input.actual_execution_claimed===false
    && same(input.program,PROGRAM)&&same(input.registered_target,REGISTERED)
    && same(input.libraries.strict_integer_codec,CODEC),"fixed actual reader input and registration");
  need(registered.schema==="heptatorch.actual-nll-control-source.registered-target.v1"
    && registered.status==="REGISTERED_NEW_REAL_JOB_QUEUED"
    && registered.capture===null&&registered.capture_requests===0
    && registered.actual_reader_invocations===0&&registered.maximum_log_GETs===1
    && registered.capture_requires_exact_job_completed===true&&registered.qualification_promoted===false,
    "original immutable registration was created before capture and qualification");
  need(same(Object.keys(T).sort(),["repository","ref","run_id","run_attempt","job_id","head_sha",
    "workflow_path","job_name","capture_prefix"].sort())&&same(T,registered.target),"exact complete nine-field target");
  need(same(input.capture_spec,registered.capture_spec)
    && same(registered.capture_spec,{run:T.run_id,job:T.job_id,head:T.head_sha,
      workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix}),
    "complete six-field sole-capture specification");
  need(T.run_id===51854646639&&T.run_attempt===1&&T.job_id===160315310151
    &&T.head_sha==="cd4adaa41fc2beef457808b97828b4003c0c4d51"
    &&T.repository==="TrillionniumFoundation/HeptaTorch"
    &&T.ref==="refs/heads/hia/continuation-20261215"
    &&T.workflow_path===".github/workflows/hia-nll252-control-source-extraction.yml"
    &&T.job_name==="source-control-extraction","only this new real source-extraction job");
  need(registered.activation.commit===T.head_sha&&same(registered.workflow,input.workflow)
    &&same(registered.source_program,pin4(input.source_program))
    &&same(registered.source_input,pin4(input.source_input)),
    "exact published repaired workflow and original source package");
  const run=registered.run_metadata,job=registered.job_metadata;
  need(run.id===T.run_id&&run.run_attempt===T.run_attempt&&run.head_sha===T.head_sha
    &&run.path===T.workflow_path&&run.event==="push"&&run.head_branch==="hia/continuation-20261215"
    &&job.id===T.job_id&&job.run_id===T.run_id&&job.run_attempt===T.run_attempt
    &&job.head_sha===T.head_sha&&job.name===T.job_name
    &&job.head_branch==="hia/continuation-20261215","whole original run/job metadata identities");
  need(registered.old_run_not_reused===51853250360&&T.run_id!==registered.old_run_not_reused,
       "closed no-job failure is not a reader target");
  need(capturePin&&typeof capturePin==="object"
    &&capturePin.path===T.capture_prefix+"capture.json","caller supplies only registered new complete capture");
  const create=Function(programRaw+";return createNLLControlSourceReadback;")();
  need(typeof create==="function","fixed new reader factory");
  const reader=create(H);
  need(reader&&typeof reader.read==="function","fixed new read-only reader API");
  const result=await reader.read(IO,INPUT,capturePin);
  result.registered_target=REGISTERED;
  result.registered_capture_spec=registered.capture_spec;
  result.fixed_actual_entry={program:PROGRAM,input:INPUT,registry:REGISTERED,codec:CODEC,
    this_new_entry_called:true,registration_record_is_historical_pre_capture:true,
    old_CLOSED_entry_called:false,Actions_logs_or_artifacts_API_called:false};
  return result;
};
