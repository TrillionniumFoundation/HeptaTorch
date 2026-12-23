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
