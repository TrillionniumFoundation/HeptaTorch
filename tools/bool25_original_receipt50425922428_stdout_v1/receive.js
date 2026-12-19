function parseBoolReceiptDiagnosticJSON(raw){
 let at=0;const fail=m=>{throw Error("strict diagnostic JSON "+m+" at "+at);};
 function space(){while(at<raw.length&&" \t\r\n".includes(raw[at]))at++;}
 function string(){const start=at;if(raw[at++]!=='"')fail("string");while(at<raw.length){const c=raw[at++];if(c==='"'){const token=raw.slice(start,at);return{kind:"string",raw:token,value:JSON.parse(token)};}if(c==="\\"){if(at===raw.length)fail("escape");const e=raw[at++];if(e==="u"){if(!/^[0-9a-fA-F]{4}$/.test(raw.slice(at,at+4)))fail("unicode");at+=4;}else if(!'"\\/bfnrt'.includes(e))fail("escape");}else if(c.charCodeAt(0)<32)fail("control");}fail("unterminated");}
 function value(depth){if(depth>128)fail("depth");space();const start=at,c=raw[at];let node;
  if(c==='"')node=string();
  else if(c==="{"){at++;space();const rows=[],keys=new Set();if(raw[at]!=="}")for(;;){space();const k=string();if(keys.has(k.value))fail("duplicate key");keys.add(k.value);space();if(raw[at++]!==":")fail("colon");const v=value(depth+1);rows.push([k,v]);space();if(raw[at]!==",")break;at++;}if(raw[at++]!=="}")fail("object closing");node={kind:"object",rows};}
  else if(c==="["){at++;space();const rows=[];if(raw[at]!=="]")for(;;){rows.push(value(depth+1));space();if(raw[at]!==",")break;at++;}if(raw[at++]!=="]")fail("array closing");node={kind:"array",rows};}
  else{const m=/^(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/.exec(raw.slice(at));if(!m)fail("value");at+=m[0].length;node={kind:"scalar",raw:m[0]};}
  node.start=start;node.end=at;return node;
 }
 const tree=value(0);space();if(at!==raw.length)fail("EOF");
 function pretty(node,depth=0){const pad="  ".repeat(depth+1),end="  ".repeat(depth);if(node.kind==="object")return node.rows.length?"{\n"+node.rows.map(([k,v])=>pad+k.raw+": "+pretty(v,depth+1)).join(",\n")+"\n"+end+"}":"{}";if(node.kind==="array")return node.rows.length?"[\n"+node.rows.map(v=>pad+pretty(v,depth+1)).join(",\n")+"\n"+end+"]":"[]";return node.raw;}
 function field(name){if(tree.kind!=="object")fail("top object");const row=tree.rows.find(([k])=>k.value===name);return row?.[1];}
 return{value:JSON.parse(raw),tree,field,pretty};
}

function createBool25OriginalReceiptStdoutHost(input, identityTools) {
  "use strict";
  const FIXED_SOURCES = [
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/receive.py",
    "bytes": 34882,
    "sha256": "667192c418630dee62cf7b904fa7de61e096be51da191c091abd91b1303c1667"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/diagnose.py",
    "bytes": 10304,
    "sha256": "282442b4f89845c40a2c743700198bda851ad3e3e0da93efc20f2ceffbbc7cdc"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/ordinary_archive_reader.py",
    "bytes": 27313,
    "sha256": "04df517352307a6d22d7aeb41efea3579bf78fdbd2f206f1bb58d6a6cee66b5e"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/original_zip_receiver.py",
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/original_download_codec.py",
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/archive_reader.py",
    "bytes": 15682,
    "sha256": "f80408c548ac19416e79450fff2406e996835fb4d6180950967ed5fffad532a3"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/contract.json",
    "bytes": 24719,
    "sha256": "6b2a62d55ce98442d733fa7ecbad299497c7cd9299f5f88406926a5cb8239869"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/source-evidence.json",
    "bytes": 362207,
    "sha256": "eb23eb2ae4ff3ef8cd66ed9d63d340e383eb56e635d9d3450661f4f329b7990b"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/original-official.json",
    "bytes": 23989,
    "sha256": "b6e84d436b126261788f232a61f0f9ab73d2c8f8a8920e941cf0c382ba120c12"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/README.md",
    "bytes": 4731,
    "sha256": "70262e9b512de956fe03fff7dd70a9185926d1db88cb358a50edd16dbed9ee83"
  },
  {
    "path": "tools/bool_not25_actual50411623228_receipt_v1/source-lock.json",
    "bytes": 1944,
    "sha256": "05bade9ef0973bd494867c32d214a1e963d1f6d5e852cd084465b16aa3858ec6"
  },
  {
    "path": ".github/workflows/hia-bool25-original-archives-receipt.yml",
    "bytes": 6017,
    "sha256": "374dda9d9593deacbd8601cef60e6df4d356aade49c0bc2181b71e75d051aca8"
  }
];
  const EXPECTED_RUN = 50425922428, EXPECTED_JOB = 155587349216, EXPECTED_ATTEMPT = 1;
  const EXPECTED_HEAD = "40667f56ca2256d2e3e948b3762fa4a9be974c05";
  const WORKFLOW = ".github/workflows/hia-bool25-original-archives-receipt.yml";
  const NS = "tools/bool_not25_actual50411623228_receipt_v1/";
  const FIELDS = ["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements",
    "version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
  const need = (ok, why) => { if (!ok) throw Error("Bool25 exact original diagnostic stdout: " + why); };
  const object = x => x !== null && typeof x === "object" && !Array.isArray(x);
  const same = (a,b) => {
    if(typeof a!==typeof b||a===null||b===null) return a===b;
    if(Array.isArray(a)||Array.isArray(b)) return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));
    if(object(a)||object(b)) return object(a)&&object(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.prototype.hasOwnProperty.call(b,k)&&same(a[k],b[k]));
    return a===b;
  };
  const id = raw => identityTools.identity(raw);
  const pin = p => object(p)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);
  need(identityTools && typeof identityTools.identity==="function" && typeof identityTools.digest==="function","complete fixed identity helpers");
  need(object(input) && object(input.complete_sources),"complete producer sources");
  need(same(Object.keys(input.complete_sources).sort(), FIXED_SOURCES.map(x=>x.path).sort()),"exact twelve-source population");
  const sourceFacts=[];
  for(const row of FIXED_SOURCES){
    const raw=input.complete_sources[row.path];
    need(typeof raw==="string" && same(id(raw),{bytes:row.bytes,sha256:row.sha256}),"whole fixed source "+row.path);
    sourceFacts.push({...row});
  }
  const lexical = parseBoolReceiptDiagnosticJSON;
  const contract=lexical(input.complete_sources[NS+"contract.json"]).value;
  const evidence=lexical(input.complete_sources[NS+"source-evidence.json"]).value;
  const lock=lexical(input.complete_sources[NS+"source-lock.json"]).value;
  const wf=lexical(input.complete_sources[WORKFLOW]).value;
  need(contract.run_id===50411623228&&contract.job_id===155539228339&&contract.head==="3ae87b3da2f15b868b42129f029454540bf30716","original failed Bool25 run remains separate");
  need(contract.limits.maximum_diagnostic_stdout_bytes===1048576,"unchanged diagnostic byte limit");
  for(const [name,expected] of Object.entries(lock.files)) need(same(id(input.complete_sources[name]),expected),"complete original source-lock "+name);
  need(wf.jobs.receive.steps.length===4 && wf.jobs.receive["timeout-minutes"]===30,"exact four-step source workflow");
  const stepNames=wf.jobs.receive.steps.map(x=>x.name);
  need(wf.jobs.receive.env===undefined && wf.jobs.receive.steps[1].env.BOOL_RECEIPT_ROOT==="$"+"{{ runner.temp }}/hia-bool25-original-receipt"
      && wf.jobs.receive.steps[2].env.BOOL_RECEIPT_ROOT===wf.jobs.receive.steps[1].env.BOOL_RECEIPT_ROOT,"corrected step-level output environment");
  const fixtures=lexical(evidence.originals["fixtures.json"].content).value;
  need(fixtures.cases.length===1,"one unchanged whole fixture");
  const recipe=fixtures.cases[0].recipe, literal=recipe.bool_input;
  need(literal.physical_hex==="0d0001000002ff09"&&recipe.bool_input_logical_hex==="0000020100ff","exact noncanonical original input");
  const sourceAdmission={
    schema:"heptatorch.bool25.original-diagnostic-stdout.source-admission.v1",
    status:"PASS_FIXED_SOURCE_INTERFACES_ONLY",
    receipt_run_id:EXPECTED_RUN,receipt_job_id:EXPECTED_JOB,receipt_attempt:EXPECTED_ATTEMPT,receipt_head:EXPECTED_HEAD,
    complete_source_facts:sourceFacts,original_failed_run_id:contract.run_id,
    original_archives:contract.artifacts,original_source:contract.source,
    actual_diagnostic_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
  function nodeField(node,name){need(node?.kind==="object","complete object node");const v=node.rows.find(([k])=>k.value===name);need(v!==undefined,"complete field "+name);return v[1];}
  function nodeCanonical(node){
    if(node.kind==="object")return "{"+node.rows.slice().sort((a,b)=>a[0].value<b[0].value?-1:a[0].value>b[0].value?1:0).map(([k,v])=>k.raw+":"+nodeCanonical(v)).join(",")+"}";
    if(node.kind==="array")return "["+node.rows.map(nodeCanonical).join(",")+"]";
    return node.raw;
  }
  function bytes(hex){
    need(typeof hex==="string"&&hex.length%2===0&&/^[0-9a-f]*$/.test(hex),"complete canonical byte hex");
    return Uint8Array.from(hex.match(/../g)??[],x=>parseInt(x,16));
  }
  function inspectDiagnostic(d, tree){
    const checks=[],check=(ok,label)=>{need(ok,label);checks.push(label);};
    check(d.schema==="heptatorch.bool25.complete-original-failure-diagnostic.v1"&&d.status==="PASS_ORIGINAL_REFERENCE_FAILURE_DATA_RECEIVED_ONLY","complete diagnostic schema/status");
    check(d.original_run_id===50411623228&&d.original_attempt===1&&d.original_head===contract.head,"exact original failure identity");
    check(d.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&d.original_reference_status==="FAIL_ACTUAL_REFERENCE","original failed verdicts retained");
    check(d.original_native_executed===false&&d.original_Torch_executed===true,"original execution flags");
    for(const k of ["original_bitwise_not_reached","original_native_launch_attempted","original_qualification_report_available","current_Torch_executed","current_native_executed","original_qualifier_reexecuted","archived_code_executed","original_fixture_changed","original_expected_values_changed","original_failure_reclassified","runtime_qualified"])
      check(d[k]===false,"exact false scope "+k);
    check(d.qualification==="HOLD"&&d.complete_original_reference_observations===1,"one original observation and retained HOLD");
    check(d.original_reference_failure?.type==="AssertionError"&&d.original_reference_failure.message==="complete actual fixed Torch shape/strides/offset/raw physical/logical bytes: bool-input-before","original whole reference failure");
    check(d.original_application_failure?.type==="ValueError"&&d.original_application_failure.message==="complete successful exact original300-second reference child","original whole application failure");
    check(object(d.original_reports)&&same(Object.keys(d.original_reports).sort(),["application","reference","process","stderr","original_manifest"].sort())&&Object.values(d.original_reports).every(pin),"all five complete original report pins");
    check(same(d.original_reports.original_manifest,contract.artifacts.application.known_zip_member_pins["manifest.json"]),"fixed whole 30MB application manifest pin");
    check(same(d.complete_original_input_fixture,literal),"full original literal fixture unchanged");
    const observation=d.complete_original_first_observation, t=observation?.tensor, c=d.complete_original_three_stage_constructor,l=d.complete_original_partial_lifecycle;
    check(observation?.label==="bool-input-before"&&object(t),"whole first-observation tensor");
    check(l?.name===recipe.name&&l.status==="IN_PROGRESS"&&l.actual_fixed_Torch_executed===true&&l.observations?.length===1&&l.complete_constructors?.length===1&&same(l.negative_events,[])&&same(l.complete_publication_release_roles,[]),"full partial original lifecycle");
    const lnode=nodeField(tree,"complete_original_partial_lifecycle");
    check(nodeCanonical(nodeField(lnode,"observations").rows[0])===nodeCanonical(nodeField(tree,"complete_original_first_observation")),"exact raw first observation also preserved in lifecycle");
    check(nodeCanonical(nodeField(lnode,"complete_constructors").rows[0])===nodeCanonical(nodeField(tree,"complete_original_three_stage_constructor")),"exact raw constructor also preserved in lifecycle");
    check(c?.role==="bool_input"&&same(c.operations,["torch.frombuffer(bytearray(physical),dtype)","backing.as_strided(shape,strides,offset)","view.detach()"])&&c.unsafe_version_setter_used===false&&c.original_expected_values_modified===false,"whole original three-stage constructor");
    check(nodeCanonical(nodeField(nodeField(tree,"complete_original_three_stage_constructor"),"complete_leaf"))===nodeCanonical(nodeField(nodeField(tree,"complete_original_first_observation"),"tensor")),"complete detached leaf equals complete actual tensor, including original raw numeric tokens");
    check(t.device==="cpu"&&t.grad_fn===null&&c.complete_intermediate_view.is_view===true,"original CPU detached constructor state");
    const constructorNode=nodeField(tree,"complete_original_three_stage_constructor");
    const storageTokens=["complete_backing","complete_intermediate_view","complete_leaf"].map(k=>nodeCanonical(nodeField(nodeField(constructorNode,k),"storage_identity")));
    storageTokens.push(nodeCanonical(nodeField(nodeField(nodeField(tree,"complete_original_first_observation"),"tensor"),"storage_identity")));
    check(storageTokens.every(x=>x===storageTokens[0]),"original constructor shared storage identity with exact numeric tokens");
    check(t.storage_bytes_hex===literal.physical_hex&&c.exact_input_bytes_hex===literal.physical_hex,"all original physical bytes preserved");
    const expected={dtype:"torch.bool",element_size:1,shape:literal.shape,strides:literal.strides,numel:6,
      storage_bytes:literal.storage_elements,storage_offset_elements:literal.offset,version:0,requires_grad:false,
      is_leaf:true,is_view:false,logical_bytes:6,logical_bytes_hex:recipe.bool_input_logical_hex,storage_bytes_hex:literal.physical_hex};
    const fields=FIELDS.map(name=>{check(Object.prototype.hasOwnProperty.call(t,name),"original complete field "+name);return{field:name,expected:expected[name],actual:t[name],exactly_equal:same(expected[name],t[name])};});
    check(same(d.complete_original_fourteen_field_comparison,fields),"all fourteen independent whole field comparisons");
    const names=["shape","strides","storage_offset_elements","storage_bytes_hex","logical_bytes_hex"];
    const predicates=names.map((name,ordinal)=>({ordinal,field:name,expected:expected[name],actual:t[name],exactly_equal:same(expected[name],t[name])}));
    const different=fields.filter(x=>!x.exactly_equal), failed=predicates.filter(x=>!x.exactly_equal);
    check(failed.length>0&&same(d.complete_original_five_predicates_in_evaluation_order,predicates)&&same(d.first_original_failed_predicate,failed[0])&&same(d.complete_differing_fields,different),"complete predicate order, first actual failure and all differing fields");
    const physical=bytes(t.storage_bytes_hex),logical=bytes(t.logical_bytes_hex);
    check(t.storage_bytes===physical.length&&t.logical_bytes===logical.length&&t.storage_sha256===identityTools.digest(physical)&&t.logical_sha256===identityTools.digest(logical),"both whole actual byte arrays and hashes");
    check(t.dtype==="torch.bool"&&t.element_size===1&&Array.isArray(t.shape)&&Array.isArray(t.strides)&&t.shape.length===t.strides.length&&t.shape.every(x=>Number.isSafeInteger(x)&&x>0)&&t.strides.every(Number.isSafeInteger)&&t.shape.reduce((a,b)=>a*b,1)===6&&t.numel===6&&t.storage_bytes===8&&Number.isSafeInteger(t.storage_offset_elements),"recorded six-coordinate Bool geometry");
    const coordinates=[],values=[];
    for(let ordinal=0;ordinal<6;ordinal++){
      let rem=ordinal,off=t.storage_offset_elements;const indices=new Array(t.shape.length);
      for(let axis=t.shape.length-1;axis>=0;axis--){indices[axis]=rem%t.shape[axis];rem=Math.floor(rem/t.shape[axis]);off+=indices[axis]*t.strides[axis];}
      check(rem===0&&Number.isSafeInteger(off)&&off>=0&&off<physical.length,"original physical coordinate "+ordinal);
      values.push(physical[off]);coordinates.push({ordinal,indices,physical_byte_offset:off,original_physical_byte:physical[off]});
    }
    const rawHex=values.map(x=>x.toString(16).padStart(2,"0")).join("");
    const reconstruction={complete_coordinates:coordinates,logical_bytes_hex:rawHex,logical_bytes:6,source:"full archived physical bytes and archived geometry only",Torch_reexecuted:false,physical_bytes_modified:false};
    check(same(d.complete_archived_physical_coordinate_reconstruction,reconstruction),"all six independently reconstructed archived coordinates");
    check(d.raw_coordinate_bytes_equal_original_fixture===(rawHex===recipe.bool_input_logical_hex)&&d.archived_observer_logical_bytes_equal_raw_coordinates===(t.logical_bytes_hex===rawHex),"both actual logical/physical comparisons without normalization");
    check(same(d.original_native_pure_and_qualification_report_absence,["application/native/report.json","application/pure/report.json","application/qualification/report.json"]),"complete original absence evidence retained");
    return {checks,check_count:checks.length,complete_field_comparison:fields,complete_predicates:predicates,first_original_failed_predicate:failed[0],complete_differing_fields:different,complete_coordinate_reconstruction:reconstruction};
  }
  function receive(actual){
    need(object(actual),"complete official actual input");
    const complete={},parsed={};
    for(const k of ["run","jobs","artifacts","job_log"]){
      need(typeof actual[k+"_raw"]==="string"&&actual[k+"_raw"].length>0,"complete official "+k);
      complete[k]=id(actual[k+"_raw"]);
      if(k!=="job_log")parsed[k]=lexical(actual[k+"_raw"]).value;
    }
    const r=parsed.run,jobs=parsed.jobs,arts=parsed.artifacts;
    need(r.id===EXPECTED_RUN&&r.run_attempt===EXPECTED_ATTEMPT&&r.head_sha===EXPECTED_HEAD&&r.event==="push"&&r.path===WORKFLOW&&r.repository?.full_name==="TrillionniumFoundation/HeptaTorch","exact real receipt run/head/attempt/path");
    need(r.status==="completed"&&typeof r.conclusion==="string","real terminal receipt run required");
    need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"all and only receipt job");
    const job=jobs.jobs[0];
    need(job.id===EXPECTED_JOB&&job.run_id===EXPECTED_RUN&&job.run_attempt===1&&job.head_sha===EXPECTED_HEAD&&job.name==="receive"&&job.status==="completed","exact real terminal job");
    need(Array.isArray(job.steps)&&job.steps.length>0,"complete official step list");
    const named=stepNames.map(name=>{const a=job.steps.filter(s=>s.name===name);need(a.length===1,"unique original step "+name);return a[0];});
    need(named.every((s,i)=>i===0||s.number>named[i-1].number),"four original workflow steps in order");
    need(arts.total_count===arts.artifacts?.length&&new Set(arts.artifacts.map(x=>x.id)).size===arts.artifacts.length,"whole official artifact list, not one selected row");
    const artifactName="hia-bool25-original-receipt-"+EXPECTED_RUN+"-1";
    const matched=arts.artifacts.filter(a=>a.name===artifactName);
    need(matched.length<=1&&arts.artifacts.every(a=>a.workflow_run?.id===EXPECTED_RUN&&a.workflow_run?.head_sha===EXPECTED_HEAD),"all actual archive metadata linked to this run");
    const records=[],jsonErrors=[];
    for(const [ordinal,line] of actual.job_log_raw.split("\n").entries()){
      const value=line.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z /,"").replace(/\r$/,"");
      if(!value.startsWith("{"))continue;
      let decoded;try{decoded=lexical(value);}catch(error){if(value.includes("heptatorch.bool25.original-archive"))jsonErrors.push({line:ordinal+1,error:String(error)});continue;}
      if(["heptatorch.bool25.original-archive.diagnostic-stdout.v1","heptatorch.bool25.original-archives.receipt-stdout.v1"].includes(decoded.value?.schema))
        records.push({line:ordinal+1,raw:value,decoded});
    }
    need(jsonErrors.length===0,"no malformed diagnostic/receipt JSON record in complete original log");
    const diags=records.filter(x=>x.decoded.value.schema==="heptatorch.bool25.original-archive.diagnostic-stdout.v1");
    const summaries=records.filter(x=>x.decoded.value.schema==="heptatorch.bool25.original-archives.receipt-stdout.v1");
    const actualSummaries=summaries.filter(x=>x.decoded.value.status!=="PASS_FIXED_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY");
    need(diags.length<=1&&actualSummaries.length<=1,"unique full diagnostic and actual receipt summary");
    const result={
      schema:"heptatorch.bool25.original-diagnostic-stdout.host-receipt.v1",
      status:"NO_COMPLETE_ORIGINAL_DIAGNOSTIC_IN_OFFICIAL_LOG",
      receipt_run_id:EXPECTED_RUN,receipt_job_id:EXPECTED_JOB,receipt_attempt:EXPECTED_ATTEMPT,receipt_head:EXPECTED_HEAD,
      actual_workflow_status:r.status,actual_workflow_conclusion:r.conclusion,actual_job_conclusion:job.conclusion,
      complete_official_input_identities:complete,complete_official_run:parsed.run,complete_official_jobs:parsed.jobs,complete_official_artifacts:parsed.artifacts,
      complete_original_step_records:named,actual_output_artifact:matched[0]??null,
      complete_source_admission:sourceAdmission,complete_original_diagnostic:null,diagnostic_identity:null,diagnostic_raw:null,
      producer_receipt_summary:actualSummaries[0]?.decoded.value??null,complete_receipt_summaries:summaries.map(x=>({line:x.line,record:x.decoded.value})),
      complete_log_schema_records:records.map(x=>({line:x.line,identity:id(x.raw),schema:x.decoded.value.schema})),
      complete_diagnostic_independently_recomputed:null,original_qualification:"HOLD",
      reported_full_original_archives_received:actualSummaries[0]?.decoded.value.original_archives_fully_received??null,
      host_received_original_ZIP_payloads:false,host_received_full_reference_and_application_reports:false,
      host_native_executed:false,host_Torch_executed:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"
    };
    if(!diags.length)return result;
    need(named[0].conclusion==="success"&&named[1].conclusion==="success"&&named[2].status==="completed","actual diagnostic follows fixed checkout and all source admissions");
    const row=diags[0],envelope=row.decoded.value,dt=row.decoded.field("complete_diagnostic");
    need(dt&&pin(envelope.diagnostic_identity),"entire actual diagnostic and full emitted identity");
    const raw=row.decoded.pretty(dt)+"\n";
    need(id(row.raw).bytes<=contract.limits.maximum_diagnostic_stdout_bytes&&same(id(raw),envelope.diagnostic_identity),"entire original Python-formatted diagnostic reconstructed including float and large-int lexical tokens");
    const review=inspectDiagnostic(envelope.complete_diagnostic,dt);
    if(actualSummaries.length){
      const s=actualSummaries[0].decoded.value;
      need(actualSummaries[0].line>row.line&&same(s.complete_original_diagnostic,envelope.diagnostic_identity),"actual receipt summary follows and binds whole diagnostic");
      need(pin(s.complete_report)&&s.receipt_native_executed===false&&s.receipt_Torch_executed===false&&s.original_failure_reclassified===false&&s.qualification==="HOLD","actual receipt summary scope and complete report identity");
      if(s.status==="PASS_WHOLE_ORIGINAL_BOOL_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY")
        need(named[2].conclusion==="success"&&s.original_archives_fully_received===true&&s.original_reference_status==="FAIL_ACTUAL_REFERENCE"&&s.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&s.original_native_executed===false&&s.original_Torch_executed===true,"reported complete archive receipt preserves original failure and original execution");
    }
    Object.assign(result,{
      status:"PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_STDOUT_AND_INDEPENDENT_FIELDS_ONLY",
      complete_original_diagnostic:envelope.complete_diagnostic,diagnostic_identity:envelope.diagnostic_identity,diagnostic_raw:raw,
      complete_diagnostic_independently_recomputed:review,
      raw_numeric_and_string_tokens_preserved_in_diagnostic_raw:true,
      diagnostic_raw_is_authoritative:true,
      parsed_diagnostic_numbers_may_round_outside_JS_safe_integer_range:true,
      producer_full_archive_readback_is_reported_and_not_reexecuted_by_this_host:true
    });
    return result;
  }
  return {source_admission:sourceAdmission,receive};
}
