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


function createCombined22OriginalReceiptStdoutHost(input,U){
"use strict";
const RUN=50433232958,JOB=155611575510,ATTEMPT=1,HEAD="4490137b647faa0a4c87f9f4174b1e170593558b";
const WF=".github/workflows/hia-bool-ordinary57-native22-original-archives-receipt.yml";
const NS="tools/bool_ordinary57_native22_actual50419639592_receipt_v1/";
const ORIGINAL_RUN=50419639592,ORIGINAL_HEAD="665af54df3d146bd48b41fa6cb0774b9f5b0d05e";
const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
const MEMBERS=["application/report.json","application/reference/report.json","application/native/report.json","application/pure/report.json","application/qualification/report.json","application/cold-binding/binding.json"];
const SCHEMA_CHUNK="heptatorch.combined22.original-archive.diagnostic-chunk.v1";
const SCHEMA_DIAGNOSTIC="heptatorch.combined22.original-archive.diagnostic-stdout.v1";
const SCHEMA_RECEIPT="heptatorch.combined22.original-archives.receipt-stdout.v1";
const DIAGNOSTIC_SCHEMA="heptatorch.combined22.original-archives.negative-diagnostic.v1";
const need=(ok,m)=>{if(!ok)throw Error("combined22 exact original stdout: "+m);};
const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(object(a)||object(b))return object(a)&&object(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.prototype.hasOwnProperty.call(b,k)&&same(a[k],b[k]));return a===b;}
const id=x=>U.identity(x),pin=p=>object(p)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);
const parse=parseBoolReceiptDiagnosticJSON;

const FIXED_SOURCES=[
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/contract.json",
    "bytes": 28200,
    "sha256": "5c029bba99b1fbb57465d101a1dff10ee3fecd4df87ecd05464021abfc65986e"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/ordinary_archive_reader.py",
    "bytes": 27313,
    "sha256": "04df517352307a6d22d7aeb41efea3579bf78fdbd2f206f1bb58d6a6cee66b5e"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/original_zip_receiver.py",
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/original_download_codec.py",
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/archive_reader.py",
    "bytes": 15693,
    "sha256": "dbd377ed1074a8537d63b066fc29cd95cf6d7bf9d00d9e49f2e1ece8a6a1e68b"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/diagnose.py",
    "bytes": 19471,
    "sha256": "9ac9e155ba66ea0166d0549d5f7f3d2480fb9f1b193a99349c77b83ba50a5b4e"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/source-evidence.json",
    "bytes": 1062487,
    "sha256": "690d08849c6817358c7fdd6d6571c5afdd28ce75c3ca3b49e77d1981d952da93"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/original-official.json",
    "bytes": 24102,
    "sha256": "a7c04b1ff07b30848e37077cb6033ee417e9b61b26e58290b6222531172cb6ae"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/receive.py",
    "bytes": 45816,
    "sha256": "a9625f1f906ffea1e22cde198ca1376f89a1688f677baf99522b272985e8aef8"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/README.md",
    "bytes": 3285,
    "sha256": "388d59b2ff81e3cf4ac39ad1f0a1273c6b3cc1ff3b9ef44c518e8086919c69f1"
  },
  {
    "path": "tools/bool_ordinary57_native22_actual50419639592_receipt_v1/source-lock.json",
    "bytes": 2089,
    "sha256": "234ed43f526433b65901eae9834e8ce120b803d41ae24556f73d3a2d7da86c50"
  },
  {
    "path": ".github/workflows/hia-bool-ordinary57-native22-original-archives-receipt.yml",
    "bytes": 6349,
    "sha256": "4fe1d91c8493aced856545fb8ff19a82e9e58ab16b09a5ea6409bda3bacceba4"
  }
];

need(U&&typeof U.identity==="function"&&typeof U.digest==="function","fixed identity tools");
need(object(input)&&object(input.complete_sources),"complete source map");
need(same(Object.keys(input.complete_sources).sort(),FIXED_SOURCES.map(x=>x.path).sort()),"all and only twelve fixed producer sources");
const sourceFacts=[];
for(const p of FIXED_SOURCES){need(typeof input.complete_sources[p.path]==="string"&&same(id(input.complete_sources[p.path]),{bytes:p.bytes,sha256:p.sha256}),"whole source "+p.path);sourceFacts.push(p);}
need(typeof input.complete_codec_source==="string"&&same(id(input.complete_codec_source),{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"}),"complete unchanged base64/zlib/Adler32/EOF codec");
const codec=new Function(input.complete_codec_source)();
const contract=parse(input.complete_sources[NS+"contract.json"]).value;
const lock=parse(input.complete_sources[NS+"source-lock.json"]).value;
const evidence=parse(input.complete_sources[NS+"source-evidence.json"]).value;
const workflow=parse(input.complete_sources[WF]).value;
need(contract.run_id===ORIGINAL_RUN&&contract.job_id===155566441972&&contract.attempt===1&&contract.head===ORIGINAL_HEAD,"fixed original failed application tuple");
need(contract.source.bytes===11275912&&contract.source.sha256==="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a","fixed complete original combined3435 source");
const LIMITS={maximum_zip_member_bytes:2147483648,maximum_manifest_bytes:67108864,maximum_original_file_count:131072,maximum_tar_bytes:8589934592,xz_decoder_memory_bytes:1073741824,maximum_selected_member_bytes:67108864,maximum_selected_files:11,maximum_selected_total_bytes:201326592,maximum_diagnostic_stdout_bytes:1048576};
need(same(contract.limits,LIMITS),"all nine fixed original receipt budgets");
need(lock.schema==="heptatorch.combined22.original-archives.source-lock.v1"&&Object.keys(lock.files).length===10,"complete exact source lock");
for(const[name,p]of Object.entries(lock.files))need(same(id(input.complete_sources[name]),p),"every complete locked source "+name);
for(const[name,row]of Object.entries(evidence.originals)){need(typeof row.content==="string"&&same(id(row.content),{bytes:row.bytes,sha256:row.sha256}),"whole original source evidence "+name);}
const fixtures=parse(evidence.originals["fixtures.json"].content).value;
need(Array.isArray(fixtures.cases)&&fixtures.cases.length===22,"all original22 fixtures");
need(workflow.jobs.receive.steps.length===4&&workflow.jobs.receive["timeout-minutes"]===30&&workflow.jobs.receive.env===undefined,"whole four-step receiving workflow");
const stepNames=workflow.jobs.receive.steps.map(s=>s.name);
need(workflow.jobs.receive.steps[1].env.COMBINED22_RECEIPT_ROOT==="$"+"{{ runner.temp }}/hia-combined22-original-receipt"&&workflow.jobs.receive.steps[2].env.COMBINED22_RECEIPT_ROOT===workflow.jobs.receive.steps[1].env.COMBINED22_RECEIPT_ROOT,"exact step-scoped output path");
const sourceAdmission={schema:"heptatorch.combined22.original-diagnostic-stdout.source-admission.v1",status:"PASS_FIXED_SOURCE_INTERFACES_ONLY",receipt_run_id:RUN,receipt_job_id:JOB,receipt_attempt:ATTEMPT,receipt_head:HEAD,complete_source_facts:sourceFacts,complete_codec:id(input.complete_codec_source),original_failed_run_id:ORIGINAL_RUN,original_source:contract.source,original_archives:contract.artifacts,actual_diagnostic_received:false,host_original_report_bytes_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
function field(node,name){need(node?.kind==="object","whole object node");const row=node.rows.find(([k])=>k.value===name);need(row!==undefined,"complete field "+name);return row[1];}
function canonical(node){if(node.kind==="object")return "{"+node.rows.slice().sort((a,b)=>a[0].value<b[0].value?-1:a[0].value>b[0].value?1:0).map(([k,v])=>JSON.stringify(k.value)+":"+canonical(v)).join(",")+"}";if(node.kind==="array")return "["+node.rows.map(canonical).join(",")+"]";return node.kind==="string"?JSON.stringify(node.value):node.raw;}
const isNull=node=>node.kind==="scalar"&&node.raw==="null";
function nodeDifferences(before,after,path="$"){
 const out=[];
 if(before.kind==="object"&&after.kind==="object"){
  const a=new Map(before.rows.map(([k,v])=>[k.value,v])),b=new Map(after.rows.map(([k,v])=>[k.value,v]));
  for(const k of [...new Set([...a.keys(),...b.keys()])].sort()){const next=path+"/"+k.replace(/~/g,"~0").replace(/\//g,"~1");
   if(!a.has(k)||!b.has(k))out.push({path:next,before_present:a.has(k),after_present:b.has(k),before:a.get(k),after:b.get(k)});
   else out.push(...nodeDifferences(a.get(k),b.get(k),next));
  }
 }else if(before.kind==="array"&&after.kind==="array"){
  for(let i=0;i<Math.max(before.rows.length,after.rows.length);i++)if(i>=before.rows.length||i>=after.rows.length)out.push({path:path+"/"+i,before_present:i<before.rows.length,after_present:i<after.rows.length,before:before.rows[i],after:after.rows[i]});else out.push(...nodeDifferences(before.rows[i],after.rows[i],path+"/"+i));
 }else if(canonical(before)!==canonical(after))out.push({path,before_present:true,after_present:true,before,after});
 return out;
}
function expectedLabels(recipe){
 if(recipe.forward_refusal)return["forward:"+recipe.forward_refusal.name];
 return [...(recipe.wrong_seed?["wrong-seed-atomic-refusal"]:[]),recipe.backward_expected_error?"backward-first-retained":"after-freed-ordinary57"];
}

function inspectParts(value,node){
 need(value.schema==="heptatorch.combined22.original-archives.complete-report-parts.v1"&&value.original_run_id===ORIGINAL_RUN&&value.original_head===ORIGINAL_HEAD&&value.original_attempt===1,"whole original six-report parts index identity");
 need(value.bytes_per_part===2000000&&value.original_file_count===6&&Array.isArray(value.complete_files)&&value.complete_files.length===6,"fixed original six reports and two-million-byte part size");
 need(value.every_original_byte_retained===true&&value.complete_independent_ordered_readback===true&&value.original_failure_reclassified===false&&value.qualification==="HOLD","producer full ordered part readback scope");
 let total=0,count=0;const paths=new Set();
 for(let i=0;i<6;i++){
  const r=value.complete_files[i];need(r.ordinal===i&&r.original_member===MEMBERS[i]&&pin(r.identity)&&r.identity.bytes<=LIMITS.maximum_selected_member_bytes,"complete fixed original report "+i);
  need(object(r.original_physical)&&Array.isArray(r.ordered_parts),"original physical metadata and all ordered intervals");
  let offset=0;
  for(let j=0;j<r.ordered_parts.length;j++){
   const q=r.ordered_parts[j],path=String(i).padStart(2,"0")+"/part-"+String(j).padStart(4,"0")+".bin";
   need(q.index===j&&q.offset===offset&&q.path===path&&!paths.has(path)&&pin(q.identity),"exact unique ordered original interval");
   const expected=Math.min(2000000,r.identity.bytes-offset);
   need(expected>0&&q.identity.bytes===expected,"full interval extent including last partial interval");
   offset+=expected;paths.add(path);count++;
  }
  need(offset===r.identity.bytes,"all claimed original byte coordinates covered without gap");
  total+=offset;
 }
 need(total===value.complete_original_bytes&&total<=LIMITS.maximum_selected_total_bytes&&count===value.exact_part_count&&count<=128,"whole report byte and interval budgets unchanged");
 return {original_file_count:6,complete_original_bytes:total,exact_part_count:count,full_ordered_intervals_preserved:true,report_interval_bytes_received_by_this_host:false,original_whole_report_hashes_recomputed_by_this_host:false};
}
function inspectDiagnostic(parsed,parts,partsNode){
 const d=parsed.value,root=parsed.tree,checks=[],check=(v,m)=>{need(v,m);checks.push(m);};
 check(d.schema===DIAGNOSTIC_SCHEMA&&["PASS_COMPLETE_ORIGINAL_NEGATIVE_VALUES_READ_ONLY","UNKNOWN_MISSING_OR_INCONSISTENT_ORIGINAL_DATA"].includes(d.status),"complete original diagnostic schema and honest status");
 for(const key of ["original_failure_reclassified","original_qualifier_reexecuted","native_executed_by_diagnostic","Torch_executed_by_diagnostic","original_report_fields_omitted","entire_original_Owner_bytes_reexecuted_or_recompared","native_or_Torch_qualification_inferred"])
  check(d[key]===false,"diagnostic scope "+key);
 check(d.original_reports_retained_separately===true&&d.qualification==="HOLD"&&same(d.all_original_fourteen_fields_in_order,FIELDS),"all original fields and HOLD preserved");
 const origins=d.original_report_origins,originsNode=field(root,"original_report_origins"),filesNode=field(partsNode,"complete_files");
 check(object(origins)&&same(Object.keys(origins).sort(),[...MEMBERS,"manifest"].sort()),"all six complete report origins and original manifest");
 check(same(origins.manifest,contract.artifacts.application.known_zip_member_pins["manifest.json"]),"original whole application manifest identity");
 for(let i=0;i<6;i++){
  const name=MEMBERS[i],v=origins[name],p=parts.complete_files[i];
  check(v.original_member===name&&same(v.identity,p.identity),"diagnostic origin and whole indexed report "+name);
  check(canonical(field(field(originsNode,name),"physical"))===canonical(field(filesNode.rows[i],"original_physical")),"all exact original physical metadata tokens "+name);
 }
 if(d.status==="UNKNOWN_MISSING_OR_INCONSISTENT_ORIGINAL_DATA"){
  check(object(d.unknown)&&d.unknown.no_missing_value_invented===true&&d.unknown.original_complete_reports_retained===true,"explicit unavailable or inconsistent data stays UNKNOWN");
  return {status:"UNKNOWN_COMPLETE_DIAGNOSTIC_RETAINED_NO_MISSING_VALUE_INVENTED",complete_checks:checks,actual_case_count:d.actual_case_count??null,actual_semantic_negative_count:d.actual_semantic_negative_count??null,all_required_negative_values_recomputed:false,first_global_failure_independently_recomputed_from_all_original_report_bytes:false};
 }
 check(d.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&d.original_qualification_status==="FAIL_BOUNDED_ACTUAL_QUALIFICATION","original application and qualifier failures retained");
 check(d.original_native_status==="PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES"&&d.original_pure_status==="PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"&&d.original_reference_status==="PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES","original process-level successes remain distinct from failed qualification");
 check(same(d.complete_original_qualification_failure,{type:"AssertionError",message:contract.old_failure.exact_original_child_message}),"whole original actual qualifier failure");
 check(d.actual_case_count===22&&d.actual_semantic_negative_count===29&&d.actual_reference_observation_count===449,"complete original22 case29 negative449 observation populations");
 check(d.every_negative_leaf_complete_before_after_retained===true&&d.all_required_leaf_maps_present===true&&d.original_all_none_predicate_preserved===true,"complete leaf values and original predicate retained");
 check(Array.isArray(d.complete_case_census)&&d.complete_case_census.length===22&&Array.isArray(d.complete_negative_events)&&d.complete_negative_events.length===29,"full original case and event lists");
 const eventNodes=field(root,"complete_negative_events");check(eventNodes.kind==="array"&&eventNodes.rows.length===29,"full exact-token event tree");
 const negativePlan=[];let observations=0;
 for(let i=0;i<22;i++){
  const f=fixtures.cases[i],r=f.recipe,c=d.complete_case_census[i],labels=expectedLabels(r);
  check(c.index===i&&c.name===r.name&&same(c.complete_negative_event_labels,labels)&&c.actual_negative_events===labels.length&&c.actual_reference_observations===f.plan.tensors,"complete source recipe/event/observation census "+i);
  observations+=c.actual_reference_observations;
  for(let j=0;j<labels.length;j++)negativePlan.push({index:i,event:j,label:labels[j],recipe:r});
 }
 check(negativePlan.length===29&&observations===449,"independent immutable fixture population");
 const deltaProof=[],nonemptyCases=new Set();let firstNonempty=null;
 for(let i=0;i<29;i++){
  const plan=negativePlan[i],row=d.complete_negative_events[i],node=eventNodes.rows[i],event=row.complete_original_event,eventNode=field(node,"complete_original_event");
  const req=Object.entries(plan.recipe.inputs).filter(([,v])=>v.requires).map(([k])=>k);
  check(row.case_index===plan.index&&row.case_name===plan.recipe.name&&row.event_ordinal===plan.event&&row.label===plan.label&&row.original_reference_path==="reference/trajectories/"+plan.index+"/negative_events/"+plan.event,"exact original case/label/path "+i);
  check(same(row.complete_original_required_leaf_order,req)&&event.label===plan.label&&event.actual_exception?.type==="RuntimeError"&&event.native_status_not_invented_for_Torch===true,"actual semantic exception and source leaf order "+i);
  const before=event.actual_leaf_gradients_before,after=event.actual_leaf_gradients_after;
  check(object(before)&&object(after)&&same(Object.keys(before).sort(),req.slice().sort())&&same(Object.keys(after).sort(),req.slice().sort()),"all and only complete original gradient binding maps "+i);
  const beforeNode=field(eventNode,"actual_leaf_gradients_before"),afterNode=field(eventNode,"actual_leaf_gradients_after"),leafNodes=field(node,"complete_before_after_leaf_rows");
  check(leafNodes.kind==="array"&&leafNodes.rows.length===req.length&&row.complete_before_after_leaf_rows.length===req.length,"one complete leaf record per required leaf "+i);
  let allNone=true;
  for(let j=0;j<req.length;j++){
   const name=req[j],a=field(beforeNode,name),b=field(afterNode,name),leaf=row.complete_before_after_leaf_rows[j],leafNode=leafNodes.rows[j];
   for(const value of [a,b])check(isNull(value)||(value.kind==="object"&&FIELDS.every(k=>value.rows.some(([key])=>key.value===k))),"full14-field tensor or original null "+i+"/"+name);
   check(leaf.name===name&&canonical(field(leafNode,"complete_before"))===canonical(a)&&canonical(field(leafNode,"complete_after"))===canonical(b)&&leaf.all_original_fourteen_fields_present_when_bound===true,"every original before/after token preserved "+i+"/"+name);
   const deltas=nodeDifferences(a,b),reported=field(leafNode,"every_recursive_difference");
   check(reported.kind==="array"&&reported.rows.length===deltas.length,"all recursive field differences "+i+"/"+name);
   const records=[];
   for(let k=0;k<deltas.length;k++){
    const q=deltas[k],value=leaf.every_recursive_difference[k],n=reported.rows[k];
    const keys=["path","before_present","after_present",...(q.before_present?["before"]:[]),...(q.after_present?["after"]:[])];
    check(same(n.rows.map(([key])=>key.value).sort(),keys.sort())&&value.path===q.path&&value.before_present===q.before_present&&value.after_present===q.after_present,"difference exact presence/path "+i+"/"+name+"/"+k);
    if(q.before_present)check(canonical(field(n,"before"))===canonical(q.before),"whole before difference value "+i+"/"+name+"/"+k);
    if(q.after_present)check(canonical(field(n,"after"))===canonical(q.after),"whole after difference value "+i+"/"+name+"/"+k);
    records.push({path:q.path,before_present:q.before_present,after_present:q.after_present,...(q.before_present?{before_exact_JSON:canonical(q.before)}:{}),...(q.after_present?{after_exact_JSON:canonical(q.after)}:{})});
   }
   if(!isNull(b))allNone=false;
   deltaProof.push({case_index:plan.index,event_ordinal:plan.event,label:plan.label,leaf:name,complete_before_exact_JSON:canonical(a),complete_after_exact_JSON:canonical(b),independently_recomputed_differences:records});
  }
  check(event.actual_all_leaf_gradients_none===allNone&&row.recomputed_all_after_gradients_none===allNone,"actual all-none field equals every complete original leaf value "+i);
  check(object(row.complete_actual_native_frames)&&same(Object.keys(row.complete_actual_native_frames).sort(),["a","b"]),"both complete original native frames "+i);
  for(const side of ["a","b"]){
   const f=row.complete_actual_native_frames[side];check(Number.isSafeInteger(f.ordinal)&&f.ordinal>=0&&f.complete_original_frame?.label===plan.label&&f.complete_original_frame.expected_status===event.expected_native_status&&f.complete_original_frame.complete_Owner_unchanged===true,"original native refused frame and reported atomicity "+i+"/"+side);
  }
  if(!allNone){nonemptyCases.add(plan.index);if(firstNonempty===null)firstNonempty=i;}
 }
 const firstNonemptyNode=field(root,"first_nonempty_after_gradient");
 check(firstNonempty===null?isNull(firstNonemptyNode):canonical(firstNonemptyNode)===canonical(eventNodes.rows[firstNonempty]),"complete first nonempty negative event is derived from all29 in source order");
 const failures=d.complete_source_order_comparison_failures,failNodes=field(root,"complete_source_order_comparison_failures");
 check(Array.isArray(failures)&&failNodes.kind==="array"&&failures.length===failNodes.rows.length,"complete emitted source-order failure list");
 let last=0;const cases=new Set(nonemptyCases);
 for(const f of failures){check(Number.isSafeInteger(f.projection_ordinal)&&f.projection_ordinal>last&&Number.isSafeInteger(f.case)&&f.case>=0&&f.case<22&&typeof f.original_value_path==="string","reported source comparison order");last=f.projection_ordinal;cases.add(f.case);}
 check(Number.isSafeInteger(d.projected_predicate_count)&&d.projected_predicate_count>=last,"full reported source projection count");
 const first=field(root,"first_source_order_comparison_failure");
 check(failures.length?canonical(first)===canonical(failNodes.rows[0]):isNull(first),"whole emitted first source-order failure");
 check(d.source_projection_first_message_matches_original_failure===(failures.length>0&&failures[0].source_rule===d.complete_original_qualification_failure.message),"first emitted message alignment is reported honestly");
 const expectedCases=[...cases].sort((a,b)=>a-b),off=d.complete_offending_cases,offNodes=field(root,"complete_offending_cases");
 check(Array.isArray(off)&&offNodes.kind==="array"&&same(off.map(x=>x.index),expectedCases)&&d.actual_offending_case_count===expectedCases.length,"all complete offending case records");
 for(let i=0;i<off.length;i++){
  const o=off[i],n=offNodes.rows[i],index=o.index,recipe=fixtures.cases[index].recipe;
  check(same(o.complete_original_fixture,fixtures.cases[index]),"whole original offending fixture "+index);
  check(o.complete_original_reference_case.name===recipe.name&&same(o.complete_original_reference_case.recipe,recipe),"whole original reference case identity "+index);
  for(const side of ["a","b"]){const v=o["complete_original_native_"+side];check(v.index===index&&v.variant===side&&v.trajectory.name===recipe.name&&same(v.trajectory.recipe,recipe),"complete original native case identity "+index+"/"+side);}
  check(Array.isArray(o.complete_original_native_execution_records)&&o.complete_original_native_execution_records.length===2,"both full original native execution records "+index);
  const refNode=field(n,"complete_original_reference_case"),negNode=field(refNode,"negative_events");
  for(let j=0;j<negativePlan.length;j++)if(negativePlan[j].index===index)check(canonical(negNode.rows[negativePlan[j].event])===canonical(field(eventNodes.rows[j],"complete_original_event")),"full negative event bound to complete original offending reference case "+index+"/"+j);
 }
 return {status:"PASS_COMPLETE_NEGATIVE_EVENT_VALUES_AND_RECURSIVE_DIFFERENCES_ONLY",complete_checks:checks,total_checks:checks.length,complete_leaf_value_recomputations:deltaProof,actual_case_count:22,actual_semantic_negative_count:29,actual_reference_observation_count:449,actual_offending_case_indices:expectedCases,first_nonempty_negative_event_ordinal:firstNonempty,global_projection_remains_the_fixed_producer_result:true,first_global_failure_independently_recomputed_from_all_original_report_bytes:false,all_original_report_byte_intervals_received:false,qualification:"HOLD"};
}

function receive(actual){
 need(object(actual)&&same(Object.keys(actual).sort(),["run_raw","jobs_raw","artifacts_raw","job_log_raw"].sort()),"all four complete official raw inputs");
 const complete={};for(const[k,v]of Object.entries(actual)){need(typeof v==="string"&&v.length>0,"whole official raw "+k);complete[k]=id(v);}
 const runParsed=parse(actual.run_raw),jobsParsed=parse(actual.jobs_raw),artsParsed=parse(actual.artifacts_raw);
 const r=runParsed.value,jobs=jobsParsed.value,arts=artsParsed.value;
 need(r.id===RUN&&r.run_attempt===ATTEMPT&&r.head_sha===HEAD&&r.workflow_id===459972910&&r.event==="push"&&r.path===WF&&r.repository?.full_name==="TrillionniumFoundation/HeptaTorch","exact real receiver run/head/attempt/workflow");
 need(r.status==="completed"&&typeof r.conclusion==="string","real terminal receipt run required");
 need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"all and only receiving job");
 const job=jobs.jobs[0];
 need(job.id===JOB&&job.run_id===RUN&&job.run_attempt===ATTEMPT&&job.head_sha===HEAD&&job.name==="receive"&&job.status==="completed"&&typeof job.conclusion==="string","exact real terminal receiver job");
 need(Array.isArray(job.steps)&&job.steps.length>0,"complete actual original step list");
 const named=stepNames.map(n=>{const a=job.steps.filter(s=>s.name===n);need(a.length===1,"one actual workflow step "+n);return a[0];});
 need(named.every((s,i)=>Number.isSafeInteger(s.number)&&(i===0||s.number>named[i-1].number)),"four fixed steps remain in source order");
 need(Array.isArray(arts.artifacts)&&arts.total_count===arts.artifacts.length&&new Set(arts.artifacts.map(a=>a.id)).size===arts.artifacts.length,"whole official artifact population");
 const artifactName="hia-combined22-original-receipt-"+RUN+"-"+ATTEMPT;
 const matched=arts.artifacts.filter(a=>a.name===artifactName);
 need(matched.length<=1&&arts.artifacts.every(a=>a.workflow_run?.id===RUN&&a.workflow_run?.head_sha===HEAD),"all reported archive metadata belongs to the actual receiving run");
 if(matched.length)need(Number.isSafeInteger(matched[0].id)&&matched[0].id>0&&Number.isSafeInteger(matched[0].size_in_bytes)&&matched[0].size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(matched[0].digest)&&matched[0].expired===false,"actual finalized output artifact full identity");
 const schemas=[SCHEMA_CHUNK,SCHEMA_DIAGNOSTIC,SCHEMA_RECEIPT],records=[],jsonErrors=[];
 need(actual.job_log_raw.endsWith("\n"),"whole official log ends at complete line EOF");
 for(const[ordinal,line]of actual.job_log_raw.split("\n").entries()){
  const raw=line.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z /,"").replace(/\r$/,"");
  if(!raw.startsWith("{"))continue;
  let decoded;try{decoded=parse(raw);}catch(error){if(raw.includes("heptatorch.combined22.original-archive"))jsonErrors.push({line:ordinal+1,error:String(error)});continue;}
  if(schemas.includes(decoded.value?.schema))records.push({line:ordinal+1,raw,decoded});
 }
 need(jsonErrors.length===0,"all original schema JSON records complete without duplicate keys");
 const chunks=records.filter(x=>x.decoded.value.schema===SCHEMA_CHUNK);
 const envelopes=records.filter(x=>x.decoded.value.schema===SCHEMA_DIAGNOSTIC);
 const summaries=records.filter(x=>x.decoded.value.schema===SCHEMA_RECEIPT);
 const sourceSummaries=summaries.filter(x=>x.decoded.value.status==="PASS_FIXED_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY");
 const finalSummaries=summaries.filter(x=>x.decoded.value.status!=="PASS_FIXED_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY");
 need(envelopes.length<=1&&sourceSummaries.length<=1&&finalSummaries.length<=1,"unique diagnostic, source-only and final receipt records");
 const successfulTerminal=r.conclusion==="success"&&job.conclusion==="success"&&named.every(s=>s.status==="completed"&&s.conclusion==="success");
 const fs=finalSummaries[0]?.decoded.value??null;
 if(r.conclusion==="success")need(successfulTerminal&&matched.length===1&&sourceSummaries.length===1&&envelopes.length===1&&fs?.status==="PASS_WHOLE_ORIGINAL_COMBINED22_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY","successful receiver must contain every complete actual source/diagnostic/archive result");
 const result={
  schema:"heptatorch.combined22.original-diagnostic-stdout.host-receipt.v1",status:"NO_COMPLETE_ORIGINAL_DIAGNOSTIC_IN_OFFICIAL_LOG",
  receipt_run_id:RUN,receipt_job_id:JOB,receipt_attempt:ATTEMPT,receipt_head:HEAD,
  actual_workflow_status:r.status,actual_workflow_conclusion:r.conclusion,actual_job_conclusion:job.conclusion,
  complete_official_input_identities:complete,complete_official_run:runParsed.value,complete_official_jobs:jobsParsed.value,complete_official_artifacts:artsParsed.value,
  complete_original_step_records:named,actual_output_artifact:matched[0]??null,
  complete_source_admission:sourceAdmission,complete_original_diagnostic:null,diagnostic_identity:null,diagnostic_raw:null,
  complete_original_parts_index:null,complete_original_parts_index_identity:null,complete_original_parts_index_raw:null,
  producer_receipt_summary:fs,complete_receipt_summaries:summaries.map(x=>({line:x.line,record:x.decoded.value})),
  complete_log_schema_records:records.map(x=>({line:x.line,identity:id(x.raw),schema:x.decoded.value.schema})),
  complete_diagnostic_independent_review:null,
  reported_full_original_archives_received:fs?.original_archives_fully_received??null,
  both_original_archives_reported_received_with_successful_receiving_run:false,
  host_received_original_ZIP_payloads:false,host_received_original_report_part_payloads:false,host_received_all_six_original_reports:false,
  host_native_executed:false,host_Torch_executed:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"
 };
 if(!envelopes.length){need(!successfulTerminal,"no complete diagnostic cannot be successful receiving workflow");result.incomplete_diagnostic_chunk_records=chunks.map(x=>({line:x.line,record:x.decoded.value}));return result;}
 need(named[0].conclusion==="success"&&named[1].conclusion==="success"&&named[2].status==="completed"&&sourceSummaries.length===1,"diagnostic follows successful exact checkout and whole source admission");
 const envRow=envelopes[0],env=envRow.decoded.value;
 need(env.status==="COMPLETE_ORIGINAL_NEGATIVE_DIAGNOSTIC_AND_REPORT_PART_INDEX"&&env.original_run_id===ORIGINAL_RUN&&env.original_head===ORIGINAL_HEAD&&env.original_attempt===1,"exact original diagnostic envelope scope");
 need(pin(env.diagnostic_identity)&&env.diagnostic_identity.bytes>0&&env.diagnostic_identity.bytes<=LIMITS.maximum_selected_member_bytes&&pin(env.compressed_identity)&&env.compressed_identity.bytes>0&&env.compressed_identity.bytes<=LIMITS.maximum_diagnostic_stdout_bytes,"original complete diagnostic and compressed byte bounds");
 need(Number.isSafeInteger(env.chunk_count)&&env.chunk_count>=1&&env.chunk_count<=64&&chunks.length===env.chunk_count&&Number.isSafeInteger(env.complete_encoded_characters)&&env.complete_encoded_characters>0&&env.complete_encoded_characters<=LIMITS.maximum_diagnostic_stdout_bytes,"bounded complete original chunk population");
 need(sourceSummaries[0].line<chunks[0].line&&chunks.every(x=>x.line<envRow.line),"all source and diagnostic records emitted in original order");
 const sourceSummary=sourceSummaries[0].decoded.value;
 need(pin(sourceSummary.complete_report)&&sourceSummary.original_archives_fully_received===false&&sourceSummary.complete_original_diagnostic===null&&sourceSummary.receipt_native_executed===false&&sourceSummary.receipt_Torch_executed===false&&sourceSummary.original_failure_reclassified===false&&sourceSummary.qualification==="HOLD","exact source-only receiving summary before any archive");
 const encoded=[];
 for(let i=0;i<chunks.length;i++){
  const q=chunks[i].decoded.value;
  need(q.status==="COMPLETE_ORIGINAL_NEGATIVE_DIAGNOSTIC_CHUNK"&&q.encoding==="base64-zlib"&&q.chunk_index===i&&q.chunk_count===env.chunk_count&&q.text_offset===i*16384&&q.complete_zlib_EOF_and_byte_roundtrip===true,"all original chunk coordinates and format");
  need(same(q.complete_identity,env.diagnostic_identity)&&same(q.compressed_identity,env.compressed_identity),"every chunk bound to the same full original diagnostic");
  need(typeof q.encoded==="string"&&q.encoded.length===Math.min(16384,env.complete_encoded_characters-i*16384)&&q.encoded.length>0&&/^[A-Za-z0-9+/]*={0,2}$/.test(q.encoded)&&U.digest(U.utf8(q.encoded))===q.chunk_text_sha256,"whole original chunk text and independent SHA256");
  if(i>0)need(chunks[i].line>chunks[i-1].line,"no reordered original chunk records");
  encoded.push(q.encoded);
 }
 const text64=encoded.join("");
 need(text64.length===env.complete_encoded_characters&&Math.ceil(text64.length/16384)===chunks.length,"complete base64 character extent and EOF");
 const allStdoutBytes=chunks.reduce((sum,x)=>sum+id(x.raw+"\n").bytes,0)+id(envRow.raw+"\n").bytes;
 need(allStdoutBytes<=LIMITS.maximum_diagnostic_stdout_bytes,"all original chunks plus whole parts index fit unchanged1MiB stdout bound");
 const compressed=codec.decodeBase64(text64);
 need(same(id(compressed),env.compressed_identity),"entire compressed diagnostic SHA256");
 const bytes=codec.inflateZlib(compressed,env.diagnostic_identity.bytes);
 need(same(id(bytes),env.diagnostic_identity),"entire inflated diagnostic SHA256 length Adler32 and complete deflate EOF");
 const raw=codec.ascii(bytes),parsed=parse(raw);
 need(raw.endsWith("\n")&&parsed.pretty(parsed.tree)+"\n"===raw,"exact complete original canonical JSON including every large integer and numeric lexical token");
 const partNode=envRow.decoded.field("complete_original_parts_index");
 need(partNode&&pin(env.complete_original_parts_index_identity),"whole original parts index and identity");
 const partsRaw=envRow.decoded.pretty(partNode)+"\n";
 need(same(id(partsRaw),env.complete_original_parts_index_identity),"full original Python formatted report index identity");
 const partsReview=inspectParts(env.complete_original_parts_index,partNode);
 const diagnosticReview=inspectDiagnostic(parsed,env.complete_original_parts_index,partNode);
 need(env.diagnostic_status===parsed.value.status&&env.actual_semantic_negative_count===parsed.value.actual_semantic_negative_count&&canonical(envRow.decoded.field("first_source_order_comparison_failure"))===canonical(field(parsed.tree,"first_source_order_comparison_failure")),"stdout summary matches entire original diagnostic, no reduced replacement");
 need(env.native_executed===false&&env.Torch_executed===false&&env.original_failure_reclassified===false&&env.qualification==="HOLD","read-only diagnostic envelope scope");
 if(fs){
  need(finalSummaries[0].line>envRow.line&&same(fs.complete_original_diagnostic,env.diagnostic_identity)&&pin(fs.complete_report),"final receiving result follows and binds the entire early diagnostic");
  need(fs.receipt_native_executed===false&&fs.receipt_Torch_executed===false&&fs.original_failure_reclassified===false&&fs.qualification==="HOLD","original failure and no application rerun preserved");
  if(fs.status==="PASS_WHOLE_ORIGINAL_COMBINED22_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY"){
   need(named[2].conclusion==="success"&&fs.original_archives_fully_received===true&&fs.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&fs.original_qualification_status==="FAIL_BOUNDED_ACTUAL_QUALIFICATION"&&fs.original_reference_status==="PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"&&fs.original_native_executed===true&&fs.original_Torch_executed===true,"complete original dual-archive receipt keeps the actual original failure and prior process evidence");
   result.both_original_archives_reported_received_with_successful_receiving_run=successfulTerminal&&matched.length===1;
  }
 }
 Object.assign(result,{
  status:"PASS_COMPLETE_ORIGINAL_NEGATIVE_DIAGNOSTIC_STDOUT_ONLY",
  complete_original_diagnostic:parsed.value,diagnostic_identity:env.diagnostic_identity,diagnostic_raw:raw,
  complete_original_parts_index:env.complete_original_parts_index,complete_original_parts_index_identity:env.complete_original_parts_index_identity,complete_original_parts_index_raw:partsRaw,
  complete_diagnostic_independent_review:diagnosticReview,complete_report_parts_index_review:partsReview,
  complete_chunk_reception:{chunks:chunks.length,encoded_characters:text64.length,stdout_bytes:allStdoutBytes,compressed:env.compressed_identity,uncompressed:env.diagnostic_identity,all_piece_hashes_and_offsets_checked:true,complete_base64_zlib_Adler32_and_EOF_checked:true},
  raw_numeric_and_string_tokens_preserved_in_diagnostic_raw:true,diagnostic_raw_is_authoritative:true,
  parsed_diagnostic_numbers_may_round_outside_JS_safe_integer_range:true,
  producer_full_original_archive_readback_reported_not_reexecuted_by_this_host:true,
  first_global_source_order_failure_not_independently_replayed_without_all_original_report_bytes:true
 });
 return result;
}
return {source_admission:sourceAdmission,receive};
}
