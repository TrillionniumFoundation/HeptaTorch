function createIntScalarAdmissionSaver(H) {
"use strict";
const PART=400000, IDS=["blob_sha","bytes","sha256"];
function need(x,m){if(!x)throw Error("int-scalar-admission-saver: "+m);}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function identity(raw){need(typeof raw==="string","whole raw UTF8 including empty string");return H.identity(raw);}
function json(value){
 return JSON.stringify(value,(_key,v)=>{
  if(typeof v==="bigint")return {__derived_exact_decimal_integer__:v.toString()};
  if(typeof v==="number"&&Object.is(v,-0))return {__derived_negative_zero__:true};
  need(v!==undefined&&typeof v!=="function"&&typeof v!=="symbol","complete derived JSON without discarded fields");
  need(typeof v!=="number"||Number.isFinite(v),"finite derived number");
  return v;
 },2)+"\n";
}
function negativeZeroPaths(value){
 const paths=[];
 function visit(v,path){
  if(typeof v==="number"&&Object.is(v,-0)){paths.push(path);return;}
  if(v&&typeof v==="object")for(const key of Object.keys(v))visit(v[key],path.concat(key));
 }
 visit(value,[]);return paths;
}
function* pieces(raw){
 let start=0,bytes=0;
 for(let n=0;n<raw.length;){
  const c=raw.codePointAt(n),width=c>65535?2:1;
  need(c<0xd800||c>0xdfff,"valid UTF8 code point, no lone surrogate substitution");
  const size=c<128?1:c<2048?2:c<65536?3:4;
  if(bytes+size>PART){yield raw.slice(start,n);start=n;bytes=0;}
  bytes+=size;n+=width;
 }
 if(start<raw.length||raw.length===0)yield raw.slice(start);
}
async function save(IO,result,prefix,onSeal){
 need(IO&&typeof IO.put==="function"&&typeof IO.read==="function"&&typeof onSeal==="function","whole immutable IO and immediate per-pin callback required");
 need(typeof IO.forCapture==="function"&&typeof IO.stats==="function"&&IO.evidence_cache_policy&&Object.keys(IO.evidence_cache_policy).sort().join(",")==="functions_store_evidence_bodies,raw_body_cache_bytes"&&IO.evidence_cache_policy.raw_body_cache_bytes===0&&IO.evidence_cache_policy.functions_store_evidence_bodies===false,"exact71a bare IO with zero shared evidence-body cache; not forCapture IO");
 need(result&&result.schema==="heptatorch.int-scalar.admission-readback.plain-result.v1"&&result.native_qualification===false&&result.qualification_transferred===false,"actual reader plain result, no cold getter interface");
 const I=result.complete_fixed_input,F=result.finding;
 need(eq(identity(result.complete_input_raw),F.input),"complete bound input raw retained");
 need(I.binding_complete===true&&prefix===I.persistence_prefix&&typeof prefix==="string"&&prefix.endsWith("/")&&!prefix.includes("..")&&prefix.startsWith("continuation/main64_int_scalar_admission_v1/actual-static-run"),"explicit bound independent preservation namespace");
 need(F.capture.path===I.target.capture_prefix+"capture.json"&&F.target.head_sha===I.target.head_sha&&F.target.run_id===I.target.run_id&&F.target.job_id===I.target.job_id,"same immutable capture target");
 async function put(path,raw,kind){
  const expected=identity(raw),pin=await IO.put(path,raw);
  need(pin.path===path&&eq(pin,expected),"new physical object complete identity");
  await onSeal({schema:"heptatorch.int-scalar.admission-save.sealed-pin.v1",kind,pin});
  const back=await IO.read(pin);
  need(back===raw&&eq(identity(back),expected),"new physical object complete readback");
  return pin;
 }
 async function complete(logicalPath,raw,kind){
  const full=identity(raw),rows=[];let byteOffset=0,characterOffset=0,ordinal=0;
  for(const piece of pieces(raw)){
   const partIdentity=identity(piece);need(partIdentity.bytes<=PART&&raw.slice(characterOffset,characterOffset+piece.length)===piece,"400000-byte codepoint-safe exact partition");
   const pin=await put(logicalPath+".parts/"+String(ordinal).padStart(4,"0")+".txt",piece,kind+"-part");
   rows.push({ordinal,byte_offset:byteOffset,pin});byteOffset+=partIdentity.bytes;characterOffset+=piece.length;ordinal++;
  }
  need(rows.length>0&&byteOffset===full.bytes&&characterOffset===raw.length,"all original bytes, including an empty physical part");
  const manifest={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:logicalPath,whole_identity:full,
   parts:rows,whole_forward_join_verified:true,partial_body_not_substituted:true};
  const pin=await put(logicalPath+".complete-manifest.json",json(manifest),kind+"-manifest");
  return {identity:full,storage:"complete-UTF8-parts",manifest:pin,parts:rows};
 }
 const originals=result.original_raw_bodies;
 need(originals&&typeof originals==="object"&&!Array.isArray(originals),"complete original body map");
 const expected=Object.keys(F.original_body_availability),originalOrder=Object.keys(originals);
 const isReport=name=>originals[name]?.kind==="ORIGINAL_REPORT_FILE_BYTES_FROM_COMPLETE_ENVELOPE";
 const isFinite=name=>originals[name]?.kind==="ORIGINAL_FINITE_STDOUT_FILE_BYTES_FROM_COMPLETE_ENVELOPE";
 const actual=originalOrder.filter(isReport).concat(originalOrder.filter(isFinite),originalOrder.filter(name=>!isReport(name)&&!isFinite(name)));
 need(expected.length===actual.length&&expected.every(k=>Object.prototype.hasOwnProperty.call(originals,k)),"no verified body omitted or unavailable body synthesized");
 const saved={},metadataBodies={};let n=0,totalOriginalBytes=0;
 for(const name of actual){
  need(/^[A-Za-z0-9_]+$/.test(name),"fixed body role");
  const body=originals[name],availability=F.original_body_availability[name];
  need(body.availability==="COMPLETE_VERIFIED_UTF8"&&availability.availability===body.availability&&
   body.kind===availability.kind&&eq(body.identity,availability.identity)&&eq(identity(body.raw),body.identity)&&
   body.original_body_reencoded===false,"exact original body and unchanged availability");
  const storage=await complete(prefix+"bodies/"+String(n).padStart(4,"0")+"/"+name+".utf8",body.raw,"original-"+name);
  const withoutRaw={};for(const key of Object.keys(body))if(key!=="raw")withoutRaw[key]=body[key];
  metadataBodies[name]={...withoutRaw,physical_storage:storage};
  saved[name]={kind:body.kind,availability:body.availability,original_identity:body.identity,storage};
  totalOriginalBytes+=body.identity.bytes;n++;
 }
 const metadata={};for(const key of Object.keys(result))if(key!=="original_raw_bodies")metadata[key]=result[key];
 const completeMetadata={schema:"heptatorch.int-scalar.admission-readback.persisted-metadata.v1",
  result_metadata:metadata,original_raw_body_metadata:Object.fromEntries(originalOrder.map(name=>[name,metadataBodies[name]])),
  reconstruction:"First restore Number(\"-0\") only at the exact root-relative property paths in derived_negative_zero_paths, requiring the single-key marker {__derived_negative_zero__:true}. Identical marker-shaped original objects at other paths remain objects. Then for each original_raw_body_metadata member, remove physical_storage and add raw from its fully verified UTF8 parts; other result fields are result_metadata unchanged.",
  raw_originals_reencoded:false,independent_process_stream_receipts_created:false,
  finite_stdout_payload_preserved_from_complete_envelope:actual.some(isFinite),
  unsafe_original_integer_lexemes_preserved_in_original_raw:true,
  derived_bigint_marker:"__derived_exact_decimal_integer__",
  derived_negative_zero_marker:"__derived_negative_zero__",
  negative_zero_markers_apply_only_at_listed_paths:true,
  native_qualification:false,qualification_transferred:false};
 completeMetadata.derived_negative_zero_paths=negativeZeroPaths(completeMetadata);
 const metadataStorage=await complete(prefix+"complete-result-metadata.json",json(completeMetadata),"complete-derived-metadata");
 const index={schema:"heptatorch.int-scalar.admission-readback.output-index.v1",target:I.target,
  input:F.input,capture:F.capture,registered_target:I.registered_target,
  status:F.status,complete_static_source_validation:F.complete_static_source_validation,complete_finite_source_validation:F.complete_finite_source_validation,
  original_bodies:saved,original_body_count:actual.length,total_original_UTF8_bytes:totalOriginalBytes,
  fixed_SOURCE_body_roles:actual.filter(name=>originals[name].execution_output_observed===false),
  complete_report_payload_body_roles:actual.filter(isReport),
  complete_finite_stdout_payload_body_roles:actual.filter(isFinite),
  complete_result_metadata:metadataStorage,availability_upgraded:false,
  original_JSON_log_slices_are_not_standalone_file_claims:true,
  terminal_is_merged_Actions_log:true,independent_process_receipt_present:false,
  native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"};
 const indexStorage=await complete(prefix+"OUTPUT-INDEX.json",json(index),"output-index");
 const receipt={schema:"heptatorch.int-scalar.admission-readback.save-receipt.v1",
  status:"COMPLETE_ORIGINAL_AVAILABLE_BODIES_PERSISTED",reader_status:F.status,
  target:I.target,input:F.input,capture:F.capture,output_index:indexStorage,
  complete_result_metadata:metadataStorage,original_body_count:actual.length,total_original_UTF8_bytes:totalOriginalBytes,
  complete_static_source_validation:F.complete_static_source_validation,complete_finite_source_validation:F.complete_finite_source_validation,
  pin_callback_required:true,availability_upgraded:false,
  additional_log_or_artifact_GETs:0,native_qualification:false,qualification_transferred:false};
 const receiptPin=await put(prefix+"SAVE-RECEIPT.json",json(receipt),"save-receipt");
 return {receipt:receiptPin,output_index:indexStorage,complete_result_metadata:metadataStorage,
  original_body_count:actual.length,status:F.status,
  complete_static_source_validation:F.complete_static_source_validation,complete_finite_source_validation:F.complete_finite_source_validation,
  native_qualification:false,qualification_transferred:false};
}
return Object.freeze({save});
}
