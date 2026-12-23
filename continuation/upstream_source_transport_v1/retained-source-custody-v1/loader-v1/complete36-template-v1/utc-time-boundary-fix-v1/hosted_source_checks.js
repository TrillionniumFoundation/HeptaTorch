"use strict";
async function checkRetained36Template(create,H,pending,baseLoaderRaw) {
  const binder=create(H),rows=[];
  const need=(ok,m)=>{if(!ok)throw Error("template SOURCE: "+m);};
  const copy=v=>JSON.parse(JSON.stringify(v));
  async function attempt(name,request,expected,{bodyText="",expectedReads=0}={}) {
    let reads=0,result=null,error=null;
    try{result=await binder.prepare(request,async()=>{reads++;return bodyText;});}catch(e){error=String(e);}
    if(expected==="HELD")need(result&&result.status==="HELD_MISSING_COMPLETE_BINDINGS"&&result.files.length===0
      &&result.source_materialization_eligible===false&&result.production_files_created===0,"held result "+name);
    else need(error!==null&&result===null&&error.includes(expected),"rejection "+name);
    need(reads===expectedReads,"bounded read side effect "+name);
    rows.push({name,status:"PASS",reads,result:result?{status:result.status,files:result.files.length,production_files_created:result.production_files_created}:null,error});
  }
  await attempt("missing_all_three_returns_HELD_without_reads_or_files",copy(pending),"HELD");
  const partial=copy(pending),m=binder.policy.missing[0];
  partial.bindings[0].body_pin={path:m.body_path,blob_sha:"0".repeat(40),bytes:m.expected.bytes,sha256:m.expected.sha256};
  await attempt("partial_binding_cannot_read_or_publish_candidate",partial,"HELD");
  const wrongCommit=copy(pending);wrongCommit.source_commit="0".repeat(40);
  await attempt("wrong_fixed_source_commit_rejected",wrongCommit,"fixed request schema/commit");
  const reordered=copy(pending);reordered.bindings.reverse();
  await attempt("wrong_missing_path_order_rejected",reordered,"exact ordered missing-body contract");
  const extra=copy(pending);extra.bindings.push(copy(extra.bindings[0]));
  await attempt("additional_source_path_rejected",extra,"exact three binding rows");
  const falseIdentity=copy(partial);falseIdentity.bindings[0].body_pin.sha256="0".repeat(64);
  await attempt("declared_wrong_source_identity_rejected_before_read",falseIdentity,"fixed actual body destination");
  const escape=copy(partial);escape.bindings[0].body_pin.path="../not-a-source";
  await attempt("destination_escape_rejected_before_read",escape,"canonical relative pin path");
  const completeMetadata=copy(pending);
  for(let i=0;i<3;i++){
    const r=completeMetadata.bindings[i],p=binder.policy.missing[i];
    r.body_pin={path:p.body_path,blob_sha:"0".repeat(40),bytes:p.expected.bytes,sha256:p.expected.sha256};
    r.receipt_pin={path:p.receipt_path,blob_sha:"0".repeat(40),bytes:1,sha256:"0".repeat(64)};
    r.receipt_request_path=["request"];r.receipt_response_path=["response"];
    r.receipt_requested_at_path=["requested_at"];r.receipt_completed_at_path=["completed_at"];
  }
  await attempt("complete_metadata_cannot_substitute_for_real_source_bytes",completeMetadata,
    "whole supplied UTF8 three-identity read",{bodyText:"explicit-invalid-negative-control",expectedReads:1});
  const proof=binder.inspectBase(baseLoaderRaw);
  need(proof.round_trip===true&&proof.function_names.length===21&&proof.actual36_admission===false
    &&proof.production_files_created===0,"two-literal rendering proof");
  rows.push({name:"both_literal_edits_round_trip_all21_function_regions_unchanged",status:"PASS",proof});
  let alteredRejected=false;try{binder.inspectBase(baseLoaderRaw+" ");}catch(e){alteredRejected=String(e).includes("base whole loader");}
  need(alteredRejected,"changed original loader");
  rows.push({name:"altered_base_loader_rejected",status:"PASS"});
  const original=binder.policy.missing[0].expected.sha256;let frozen=false;
  try{binder.policy.missing[0].expected.sha256="0".repeat(64);}catch(e){frozen=true;}
  need(frozen&&binder.policy.missing[0].expected.sha256===original&&Object.isFrozen(binder.policy.missing[0].expected),"deep immutable policy");
  rows.push({name:"policy_and_original_expected_identities_deeply_frozen",status:"PASS"});
  return {schema:"heptatorch.retained36.hosted-template-controls.v1",status:"PASS_HELD_TEMPLATE_CONTROLS_ONLY",
    checks:rows,count:rows.length,complete36_positive_execution:false,CPython_executed:false,
    Git_writes:false,HTTP_requests:0,archive_reads:0,log_reads:0,production_files_created:0};
}

async function checkRetained36UTCTemplate(create,H,pending,baseLoaderRaw,binderSource) {
  const need=(ok,m)=>{if(!ok)throw Error("UTC template SOURCE: "+m);};
  const expectedBinder={"path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-template-v1/utc-time-boundary-fix-v1/prepare_complete_bundle.js","blob_sha":"7b3df0869973d0c089c2b86e4d5b9bc755358c41","bytes":24092,"sha256":"541b8861a88619c021dab0e36ca0b068f303380d689f4579d3a7bd605e239173"};
  need(typeof binderSource==="string","complete current binder source");
  const got=H.identity(binderSource);
  need(got.blob_sha===expectedBinder.blob_sha&&got.bytes===expectedBinder.bytes
    &&got.sha256===expectedBinder.sha256,"whole current binder three identities");
  const declarationAt=binderSource.indexOf("function createRetained36Binder(H) {");
  need(declarationAt>=0&&binderSource.endsWith("\n")
    &&Function.prototype.toString.call(create)===binderSource.slice(declarationAt,-1),
    "actual complete factory used by original11 and by exact time extraction");
  const original=await checkRetained36Template(create,H,pending,baseLoaderRaw);
  need(original.status==="PASS_HELD_TEMPLATE_CONTROLS_ONLY"&&original.count===11
    &&original.checks.length===11&&original.checks.every(r=>r.status==="PASS"),
    "all original11 complete control records remain passing");
  const start=binderSource.indexOf("  function time(s) {");
  const end=binderSource.indexOf("  function unique(",start);
  need(start>=0&&end>start&&binderSource.split("  function time(s) {").length===2,
    "one exact current private time function");
  const timeSource=binderSource.slice(start,end);
  const guard='      check(time(ended)>=time(started),"actual request time ordering");';
  need(binderSource.split(guard).length===2,"one unchanged actual prepare time-order guard");
  const probe=Function("check",timeSource+"\nreturn function(started,ended) {\n"+guard+
    "\nconst before=time(started),after=time(ended);\n"+
    "check(typeof before==='bigint'&&typeof after==='bigint','exact integer microsecond values');\n"+
    "return {before:before.toString(),after:after.toString(),delta:(after-before).toString(),type:'bigint'};\n};")
    ((ok,m)=>{if(!ok)throw Error("retained36: "+m);});
  const cases=[
    {name:"reversed-microseconds-within-one-millisecond-rejected",
     started:"2026-12-23T20:00:00.000900Z",ended:"2026-12-23T20:00:00.000100Z",
     accept:false,expected_message:"actual request time ordering"},
    {name:"invalid-February31-rejected-without-calendar-normalization",
     started:"2026-02-31T00:00:00Z",ended:"2026-03-03T00:00:00Z",
     accept:false,expected_message:"valid UTC calendar day"},
    {name:"valid-Gregorian-leap-day-to-March-one-microsecond-accepted",
     started:"2024-02-29T23:59:59.999999Z",ended:"2024-03-01T00:00:00.000000Z",
     accept:true,expected_delta:"1"},
    {name:"increasing-microseconds-within-one-millisecond-accepted",
     started:"2026-12-23 20:00:00.000100 UTC",ended:"2026-12-23T20:00:00.000900Z",
     accept:true,expected_delta:"800"}
  ];
  const added=[];
  for(const c of cases){
    let value=null,error=null;
    try{value=probe(c.started,c.ended);}catch(e){error={type:e.name,message:String(e.message)};}
    if(c.accept)need(error===null&&value!==null&&value.type==="bigint"
      &&value.delta===c.expected_delta,"actual UTC positive "+c.name);
    else need(value===null&&error!==null&&error.type==="Error"
      &&error.message.includes(c.expected_message),"actual UTC refusal "+c.name);
    added.push({name:c.name,status:"PASS",expected_acceptance:c.accept,started:c.started,ended:c.ended,
      value,error,complete_actual_time_function_executed:true,unchanged_actual_prepare_order_guard_executed:true,
      read_callback_invocations:0,complete36_prepare_invoked:false,production_files_created:0});
  }
  need(added.length===4&&added.filter(r=>r.expected_acceptance).length===2
    &&added.filter(r=>!r.expected_acceptance).length===2,"two positive/two negative exact UTC controls");
  return {schema:"heptatorch.retained36.hosted-strict-UTC-template-controls.v1",
    status:"PASS_HELD_TEMPLATE_ORIGINAL11_PLUS_STRICT_UTC4_ONLY",binder:expectedBinder,
    complete_original11:original,original_control_count:11,strict_UTC_control_count:4,
    strict_UTC_positive_count:2,strict_UTC_rejection_count:2,controls:original.checks.concat(added),
    count:15,actual_time_source_identity:H.identity(timeSource),actual_prepare_guard_identity:H.identity(guard),
    exact_time_source:timeSource,exact_original_prepare_guard:guard,
    both_actual_original_counterexamples_rejected:true,integer_microsecond_arithmetic:true,
    calendar_date_normalization:false,CPython_executed:false,complete36_positive_execution:false,
    original35_or_blocked13_reexecuted:false,Git_writes:false,HTTP_requests:0,archive_reads:0,log_reads:0,
    materialized_original_files:0,production_files_created:0,workflow_created:false,actual_native:false,actual_Torch:false};
}
