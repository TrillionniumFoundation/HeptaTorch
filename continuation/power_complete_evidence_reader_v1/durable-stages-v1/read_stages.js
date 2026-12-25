(function createDurablePowerEvidenceReader(H,S,I,Exact,Gzip,K,Decoder) {
"use strict";
const {need,equal,same,keys,index,integer,pin3,ioPin,identity,bytesEqual}=K;
const ROOT="/home/runner/work/_temp/",MAX=32*1024*1024,FORMS=["method","function","operator"];
class PendingEvidence extends Error { constructor(message,details){super(message);this.name="PendingPowerEvidence";this.details=details;} }
function relative(name){need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")&&name.split("/").every(x=>x!==""&&x!=="."&&x!==".."),"canonical original relative path");return name;}
function parent(name){relative(name);const at=name.lastIndexOf("/");need(at>0,"original member parent");return name.slice(0,at);}
function absolute(member){return ROOT+relative(member);}
function memberOf(path){need(typeof path==="string"&&path.startsWith(ROOT),"historical output path belongs to original upload root");return relative(path.slice(ROOT.length));}
function flatPin(member,p){return{path:absolute(member),...pin3(p)};}
function encode(value,depth=0){const pad=n=>" ".repeat(n*2);if(value===null)return"null";if(typeof value==="bigint")return value.toString();if(typeof value==="string"||typeof value==="boolean")return JSON.stringify(value);if(typeof value==="number"){need(Number.isFinite(value)&&(!Number.isInteger(value)||Number.isSafeInteger(value)),"finding never serializes unsafe Number");return JSON.stringify(value);}need(value&&typeof value==="object","finding JSON type");if(Array.isArray(value))return value.length?"[\n"+value.map(x=>pad(depth+1)+encode(x,depth+1)).join(",\n")+"\n"+pad(depth)+"]":"[]";const ks=Object.keys(value);return ks.length?"{\n"+ks.map(k=>pad(depth+1)+JSON.stringify(k)+": "+encode(value[k],depth+1)).join(",\n")+"\n"+pad(depth)+"}":"{}";}
function descriptor(value){need(value&&typeof value==="object","whole descriptor");const copy={...value,original_identity:ioPin(value.original_identity),encoded_identity:ioPin(value.encoded_identity)};need(Array.isArray(value.parts),"all descriptor parts");copy.parts=value.parts.map(r=>({...r,index:index(r.index,"part ordinal",4096),encoded_offset:index(r.encoded_offset,"encoded offset",Math.ceil(MAX/3)*4),encoded_bytes:index(r.encoded_bytes,"part bytes",400000),physical:{...r.physical,...ioPin(r.physical)}}));return copy;}
function pending(message,details,extra={}){return{schema:"heptatorch.power-complete-evidence-reader.result.v1",status:"PENDING_COMPLETE_ORIGINAL_POWER_EVIDENCE",complete:false,reason:message,details,...extra,actual_evidence_complete:false,native_numeric_qualification:false,full_PyTorch_qualification:false,CPU_source_installation_qualification:false,qualification_transferred_to_4397:false};}

function newBinding(inputFact){return{reader:pin3(S.program),input:pin3(inputFact),original_reader:pin3(I.program),original_input:pin3(S.original_input),packet:pin3(S.packet),manifest:pin3(S.manifest),helpers:Object.fromEntries(Object.entries(I.helpers).map(([k,v])=>[k,pin3(v)]))};}
function checkpointPin(value){need(value&&typeof value.path==="string"&&value.path.startsWith(S.output_prefix+"/"),"checkpoint remains in new independent namespace");relative(value.path);return{path:value.path,...pin3({...value,bytes:typeof value.bytes==="bigint"?value.bytes:BigInt(value.bytes)})};}
function emptyHistory(){return{rows:[],facts:new Map(),owners:new Map(),phases:new Set(),cases:0,final:false};}
function memberBatch(history,members){
 const names=[...members.keys()].filter(n=>!history.facts.has(n)).sort(),out=[];let bytes=0n;
 for(const name of names){const n=members.get(name).original_identity.bytes;need(n>=0n&&n<=BigInt(MAX),"unchanged32MiB original member bound");
  if(out.length&&(out.length>=16||bytes+n>8n*1024n*1024n))break;
  out.push(name);bytes+=n;if(bytes>=8n*1024n*1024n)break;
 }return out;
}
function nextPhase(history,members,rawOwnerRows){
 if(history.final)return null;
 if(!history.phases.has("profile"))return{phase:"profile",ordinal:null,members:[]};
 if(history.cases<37)return{phase:"case",ordinal:BigInt(history.cases),members:[]};
 if(!history.phases.has("owners")){const todo=[...rawOwnerRows.keys()].filter(n=>!history.owners.has(n)).sort().slice(0,8);if(todo.length)return{phase:"owner-audit",ordinal:null,members:todo};}
 for(const phase of ["owners","transport","functional","external"])if(!history.phases.has(phase))return{phase,ordinal:null,members:[]};
 const names=memberBatch(history,members);if(names.length)return{phase:"members",ordinal:null,members:names};
 if(!history.phases.has("api"))return{phase:"api",ordinal:null,members:[]};
 return{phase:"final",ordinal:null,members:[]};
}
function mergeCheckpoint(history,row,pin,bindings,members,rawOwnerRows){
 need(row&&row.schema==="heptatorch.power-durable-stage.checkpoint.v1"&&row.status==="PASS_PERSISTED_ORIGINAL_EVIDENCE_STAGE"&&row.complete===true,"only whole successful stage checkpoints advance");
 equal(row.bindings,bindings,"every stage exact new code/input/helpers and original packet/manifest");
 need(row.sequence===BigInt(history.rows.length),"strict stage sequence");
 const expected=nextPhase(history,members,rawOwnerRows);need(expected!==null,"no stage after terminal convergence");
 equal({phase:row.phase,ordinal:row.ordinal,members:row.audited_members},expected,"strict next finite phase and no skipped member batch");
 const locator=S.output_prefix+"/"+String(history.rows.length).padStart(3,"0")+"-"+row.phase+(row.ordinal===null?"":"-"+row.ordinal.toString().padStart(2,"0"));
 need(pin.path===locator+"/checkpoint.json"&&row.intent?.path===locator+"/intent.json"&&row.result?.logical_path===locator+"/result.json","exact whole stage physical locators");
 equal(row.previous,history.rows.length?history.rows[history.rows.length-1].pin:null,"entire predecessor checkpoint identity/path");
 need(Array.isArray(row.read_facts)&&Array.isArray(row.owner_readback),"complete stage source identities");
 const local=new Set();for(const fact of row.read_facts){relative(fact.member);need(!local.has(fact.member)&&members.has(fact.member),"unique original logical member in stage");local.add(fact.member);
  equal(pin3(fact),pin3(members.get(fact.member).original_identity),"stage fact exact manifest logical identity");
  if(history.facts.has(fact.member))equal(history.facts.get(fact.member),pin3(fact),"same repeated full logical identity");else history.facts.set(fact.member,pin3(fact));
 }
 for(const name of expected.members)need(local.has(name),"entire planned member body actually covered by this stage");
 for(const fact of row.owner_readback){const name=memberOf(fact.carrier.path),owner=rawOwnerRows.get(name);
  need(owner&&fact.complete_raw_bytes_equal===true&&fact.level1_mtime0_crc_eof_and_three_identity===true,"whole original Owner audit entry");
  equal(pin3(fact.carrier),pin3(owner.compressed_identity),"exact original Owner carrier");equal(pin3(fact.raw),pin3(owner.raw_identity),"exact original Owner raw");
  if(history.owners.has(name))equal(history.owners.get(name),fact,"same repeated original Owner audit");else history.owners.set(name,fact);
 }
 need(row.result&&row.result.derived_metadata_not_original_evidence===true,"persistent derived result descriptor");
 if(row.phase==="owner-audit")for(const name of expected.members)need(row.owner_readback.some(x=>memberOf(x.carrier.path)===name),"every planned Owner fully decoded");
 if(row.phase==="case")history.cases++;else if(row.phase!=="members"&&row.phase!=="owner-audit")history.phases.add(row.phase);
 if(row.phase==="final")history.final=true;
 history.rows.push({pin,value:row});
}
async function readHistory(IO,previous,bindings,members,manifest){
 const backwards=[],seen=new Set();let current=previous,bytes=0;
 while(current!==null&&current!==undefined){
  const p=checkpointPin(current);need(p.bytes<=400000n&&!seen.has(p.blob_sha)&&backwards.length<128,"bounded acyclic checkpoint chain");seen.add(p.blob_sha);
  const raw=await IO.read({...p,...ioPin(p)});bytes+=H.utf8(raw).length;need(bytes<=8*1024*1024,"bounded checkpoint metadata across all phases");
  const row=Exact.parse(raw).value;backwards.push({pin:p,value:row});current=row.previous;
 }
 const history=emptyHistory(),rawOwnerRows=new Map(manifest.complete_original_Owner_raw_files.map(r=>[r.zip_member,r]));
 for(const row of backwards.reverse())mergeCheckpoint(history,row.value,row.pin,bindings,members,rawOwnerRows);
 return history;
}
async function resultOf(IO,row){const raw=await IO.readPublished(row.value.result),result=Exact.parse(raw).value;
 need(result&&result.schema==="heptatorch.power-durable-stage.result.v1"&&result.phase===row.value.phase&&result.ordinal===row.value.ordinal,"result exact stage schema and selector");
 return result.value;
}
async function saveStage(IO,history,stage,bindings,readFacts,ownerFacts,value,intent,onSeal){
 const n=history.rows.length,label=String(n).padStart(3,"0")+"-"+stage.phase+(stage.ordinal===null?"":"-"+stage.ordinal.toString().padStart(2,"0"));
 const root=S.output_prefix+"/"+label;
 const result=await IO.publish(root+"/result.json",encode({schema:"heptatorch.power-durable-stage.result.v1",phase:stage.phase,ordinal:stage.ordinal,value})+"\n");
 const checkpoint={schema:"heptatorch.power-durable-stage.checkpoint.v1",status:"PASS_PERSISTED_ORIGINAL_EVIDENCE_STAGE",complete:true,sequence:BigInt(n),phase:stage.phase,ordinal:stage.ordinal,
  audited_members:stage.members,bindings,previous:history.rows.length?history.rows[history.rows.length-1].pin:null,intent,
  read_facts:[...readFacts].map(([member,pin])=>({member,...pin})),owner_readback:ownerFacts,result,
  actual_original_programs_executed:false,all_previous_stages_whole_checkpoint_read:true,raw_original_bodies_in_global_store:false};
 const raw=encode(checkpoint)+"\n";need(H.utf8(raw).length<=400000,"one bounded whole checkpoint");
 const pin=await IO.put(root+"/checkpoint.json",raw);
 // Durable CREATE and whole GET precede notification, return, and any later stage.
 if(onSeal)onSeal({event:"POWER_STAGE_CHECKPOINT_SEALED",phase:stage.phase,ordinal:stage.ordinal===null?null:Number(stage.ordinal),checkpoint:pin,complete:stage.phase==="final"});
 return{schema:"heptatorch.power-durable-stage.receipt.v1",status:stage.phase==="final"?"COMPLETE_ORIGINAL_EVIDENCE_CONVERGED":"PERSISTED_STAGE_AWAITING_NEXT_EXEC",checkpoint:pin,result,phase:stage.phase,ordinal:stage.ordinal===null?null:Number(stage.ordinal),no_automatic_next_stage:true,original_programs_executed:false,qualifications_not_promoted:true,io:IO.stats()};
}


async function step(IO,inputFact,previousPin,onSeal){
 need(IO&&IO.no_global_store===true&&IO.limits.raw_cache_bytes===0,"actual stages require explicit zero-cache IO");
 need(S.schema==="heptatorch.power-durable-evidence-reader.input.v1","new independent staged input");
 equal(S.resources,{physical_part_bytes:400000n,raw_IO_cache_bytes:0n,logical_JSON_cache_entries:0n,Owner_cache_entries:2n,member_batch_entries:16n,member_batch_bytes:8388608n,single_member_bytes:33554432n,Owner_batch_entries:8n,checkpoint_bytes:400000n,checkpoint_chain_entries:128n,checkpoint_chain_bytes:8388608n,derived_result_bytes:16777216n},"fixed finite staging resources, original logical limit preserved");
 equal(S.original_input, {...S.original_input,...pin3(S.original_input)},"complete original input pin");
 const bindings=newBinding(inputFact),readFacts=new Map(),jsonCache=new Map(),ownerCache=new Map(),audit={fixed:[],logical:[],Owner:[]};
 let packetPin=null,manifestPin=null,stage=null,history=null,intent=null;
 try {
  const evidence={raw:await IO.read({...S.packet,...ioPin(S.packet)}),pin:S.packet,receipt_field:"receipt"};
  need(I.schema==="heptatorch.power-complete-evidence-reader.input.v1"&&I.recovery_authority!==null,"fixed real recovery authority");
  const supplied={...evidence.pin,bytes:typeof evidence.pin.bytes==="bigint"?evidence.pin.bytes:BigInt(evidence.pin.bytes)};
  equal(identity(H.utf8(evidence.raw)),pin3(supplied),"entire root-supplied actual receipt/packet identity");packetPin=pin3(supplied);
  const parsed=Exact.parse(evidence.raw);let receipt;
  if(evidence.receipt_field===null||evidence.receipt_field===undefined)receipt=parsed.value;
  else{need(evidence.receipt_field==="receipt","only explicit one-level receipt packet selector");receipt=parsed.value.receipt;}
  if(!receipt||receipt.complete!==true||receipt.status!=="PASS_FIXED_POWER_ARTIFACT_EVIDENCE_RECOVERY")throw new PendingEvidence("The supplied fixed recovery receipt is not complete.",{packet:packetPin,receipt_status:receipt?.status??null});
  equal(receipt.original_target,I.target,"fixed original Power target");equal(receipt.original_artifact,I.artifact,"one fixed new Power artifact");
  equal(receipt.program,pin3(I.recovery_authority.program),"real final recovery program");equal(receipt.request,pin3(I.recovery_authority.request),"real final recovery request");
  need(receipt.original_roles_recovered===403n&&receipt.additional_outer_original_files===3n&&receipt.original_case_recipes===37n&&receipt.original_native_call_records===111n&&receipt.original_reference_before_actual_files===222n,"fixed recovery scope and all original records");
  need(receipt.archive_download_body_requests===1n&&receipt.archive_complete_size_and_SHA256_verified===true&&receipt.all_ZIP_member_CRC_and_size_verified===true&&receipt.original_files_retained===true&&receipt.original_execution_repeated===false&&receipt.native_numeric_qualification===false&&receipt.full_PyTorch_qualification===false,"recovery remains original-byte transport only");
  async function fixed(pin){const raw=await IO.read({...pin,...ioPin(pin)});need(typeof raw==="string","whole fixed UTF8 input");equal(identity(H.utf8(raw)),pin3(pin),"whole fixed input "+pin.path);audit.fixed.push({path:pin.path,...pin3(pin)});return raw;}
  const [selectionRaw,fiRaw,casesRaw,requestRaw]=await Promise.all([fixed(I.selection),fixed(I.functional_input),fixed(I.cases),fixed(I.recovery_authority.request)]);
  const selection=Exact.parse(selectionRaw).value,FI=Exact.parse(fiRaw).value,cases=Exact.parse(casesRaw).value,requestFixed=Exact.parse(requestRaw).value;
  equal(requestFixed.program,I.recovery_authority.program,"whole recovery request program");equal(requestFixed.sources.selection,I.selection,"whole recovery selection");equal(requestFixed.sources.functional_input,I.functional_input,"whole recovery functional input");equal(requestFixed.sources.cases,I.cases,"whole recovery original recipes");equal(requestFixed.target,I.target,"whole recovery target");equal(requestFixed.artifact,I.artifact,"whole recovery artifact");
  const originalSources={};for(const [role,pin]of Object.entries(I.original_programs))originalSources[role]=await fixed(pin);
  await fixed(I.recovery_authority.program);await fixed(I.recovery_authority.ready);
  need(FI.case_count===37n&&FI.primary_calls===111n&&same(FI.forms,FORMS)&&FI.dtype==="int64"&&FI.requires_grad===false&&FI.overload==="pow.Tensor_Tensor","exact original case population");
  need(Array.isArray(cases.cases)&&cases.cases.length===37&&new Set(cases.cases.map(x=>x.id)).size===37,"all original ordered recipes");
  equal(FI.cases,I.cases,"original recipe file identity");equal(FI.source_runtime,I.profile.source_runtime,"fixed86 source, not main64");need(FI.profile===I.profile.name&&Object.keys(FI.client14).length===14,"original profile and14clients");
  for(const [role,source]of Object.entries(I.original_programs)){const key={native:"native",reference:"reference",functional:"runner",support:"support",profile_program:"profile"}[role]||role;equal(FI.programs[key],source,"fixed original program "+key);}
  equal(FI.profile,I.profile.name,"fixed actual86 profile label");
  let mread=await Decoder.readLogical(IO,descriptor(receipt.manifest));manifestPin={...pin3(receipt.manifest.original_identity)};
  const manifest=Exact.parse(Exact.utf8(mread.raw)).value;mread=null;
  need(manifest.schema==="heptatorch.fixed-power-artifact-evidence-recovery.v1.manifest"&&manifest.status==="COMPLETE_FIXED_ORIGINAL_BYTES_RECOVERED"&&manifest.complete===true,"whole actual recovery manifest");
  equal(manifest.original_target,I.target,"manifest exact original target");equal(manifest.original_artifact,I.artifact,"manifest exact artifact");equal(pin3(manifest.request),pin3(I.recovery_authority.request),"manifest request fact");equal(pin3(manifest.recovery_program),pin3(I.recovery_authority.program),"manifest program fact");equal(manifest.original_role_selection,I.selection,"manifest selection");
  equal(manifest.current_recovery_context,receipt.current_recovery_context,"receipt current recovery context");equal(manifest.transport_limits,requestFixed.transport_limits,"all unchanged recovery transport limits");
  need(manifest.original_archive.bytes===I.artifact.bytes&&manifest.original_archive.sha256===I.artifact.sha256,"whole artifact identity retained");
  need(manifest.archive_audit.all_original_names_types_duplicates_and_ancestors_checked===true&&manifest.archive_audit.all_member_CRC_and_size_checked===true,"complete retained ZIP audit");
  need(manifest.original_role_count===415n&&manifest.original_existing_role_count===403n&&manifest.extra_outer_original_files===3n&&manifest.scope.original_SOURCE_executed===false&&manifest.scope.original_Torch_executed===false&&manifest.scope.original_HIA_executed===false&&manifest.scope.original_tests_rerun===false&&manifest.scope.Owner_memory_semantics_replayed===false,"manifest transport authority is not numerical or Owner semantic qualification");
  need(manifest.storage_contract.commits_trees_refs_created===false&&manifest.storage_contract.only_immutable_blobs_created===true,"immutable recovered blobs only");
  const members=new Map();need(Array.isArray(manifest.restored_original_files),"complete recovered original roster");
  for(const row of manifest.restored_original_files){relative(row.zip_member);need(!members.has(row.zip_member),"no duplicate recovered member");equal(pin3(row.original_identity),pin3(row.published.original_identity),"member publication original identity");need(row.published.logical_path===row.zip_member,"exact logical member path");members.set(row.zip_member,row);}
  need(BigInt(members.size)===receipt.selected_original_files&&BigInt(members.size)===manifest.archive_audit.selected_files,"all selected original member counts");
  const roots=selection.archive_layout.expected_upload_roots;need(Array.isArray(roots)&&roots.length===12,"fixed12 original upload roots");for(const name of members.keys())need(roots.includes(name.split("/")[0]),"recovered original in original upload root");
  const roles=new Map();need(selection.recorded_roles.length===415,"all415 original role declarations");let requiredExisting=0;
  for(const row of selection.recorded_roles){relative(row.expected_zip_member);need(!roles.has(row.role)&&row.physical_path===absolute(row.expected_zip_member),"unique exact historical role");roles.set(row.role,row.expected_zip_member);if(row.availability!=="MISSING"){requiredExisting++;const restored=members.get(row.expected_zip_member);if(!restored)throw new PendingEvidence("A captured existing original role has no whole recovery descriptor.",row);equal(pin3(restored.original_identity),pin3(row.identity),"full existing role identity "+row.role);}else need(row.identity===null,"original missing role is never reconstructed");}
  need(requiredExisting===403,"all403 existing original roles");
  for(const row of selection.extra_outer_process_files){const member=members.get(row.expected_zip_member);if(!member)throw new PendingEvidence("An original outer process stream/receipt is absent.",row);equal(pin3(member.original_identity),pin3(row.identity),"extra outer original identity");}
  async function get(name,expected){
   relative(name);const row=members.get(name);if(!row)throw new PendingEvidence("A required complete original member is not recovered.",{member:name,expected:expected??null});
   if(expected)equal(pin3(row.original_identity),pin3(expected),"full original member identity "+name);
   // No raw or parsed logical-member cache; each requested body is read and verified in this finite stage.
   const result=await Decoder.readLogical(IO,descriptor(row.published));equal(identity(result.raw),pin3(row.original_identity),"whole original bytes "+name);
   readFacts.set(name,pin3(row.original_identity));audit.logical.push({member:name,...pin3(row.original_identity)});
   const current={raw:result.raw,value:null,pin:flatPin(name,row.original_identity)};
   if(name.endsWith(".json"))current.value=Exact.parse(Exact.utf8(result.raw)).value;
   return current;
  }
  async function json(name,expected){const file=await get(name,expected);if(file.value===null)file.value=Exact.parse(Exact.utf8(file.raw)).value;file.raw=null;return file;}
  function role(name){need(roles.has(name),"original selected role "+name);return roles.get(name);}
  async function wholeTree(prefix,pins,label){
   need(Array.isArray(pins)&&pins.length<=4096,"bounded complete original "+label+" roster");const table=new Map(),order=[];
   for(const pin of pins){keys(pin,["path","blob_sha","bytes","sha256"],"original four-field artifact pin");relative(pin.path);need(pin.path!=="REPORT.json"&&!table.has(pin.path),"unique original artifact");table.set(pin.path,pin);order.push(pin.path);}
   equal(order,order.slice().sort(),"sorted original artifact roster");
   const actual=[...members.keys()].filter(n=>n.startsWith(prefix+"/")).map(n=>n.slice(prefix.length+1)).sort();
   equal(actual,["REPORT.json",...order].sort(),"entire restored "+label+" output tree");
   for(const pin of pins){const row=members.get(prefix+"/"+pin.path);if(!row)throw new PendingEvidence("A whole original roster member has no recovered descriptor.",{prefix,pin});equal(pin3(row.original_identity),pin3(pin),"whole roster descriptor");}
   // All bodies are read by semantic consumers or the final exhaustive member audit before PASS.
   return table;
  }

  equal(manifestPin,pin3(S.manifest),"new reader fixed entire actual manifest identity");
  equal(pin3(supplied),pin3(S.packet),"new fixed actual packet identity");
  history=await readHistory(IO,previousPin??null,bindings,members,manifest);
  const rawOwnerRows=new Map(manifest.complete_original_Owner_raw_files.map(r=>[r.zip_member,r]));
  stage=nextPhase(history,members,rawOwnerRows);
  if(stage===null)return{schema:"heptatorch.power-durable-stage.receipt.v1",status:"ALREADY_COMPLETE_NO_STAGE_EXECUTED",checkpoint:previousPin,no_original_member_body_read:true,io:IO.stats()};
  const stageLabel=String(history.rows.length).padStart(3,"0")+"-"+stage.phase+(stage.ordinal===null?"":"-"+stage.ordinal.toString().padStart(2,"0"));
  intent=await IO.put(S.output_prefix+"/"+stageLabel+"/intent.json",encode({schema:"heptatorch.power-durable-stage.intent.v1",bindings,previous:history.rows.length?history.rows[history.rows.length-1].pin:null,sequence:BigInt(history.rows.length),stage,actual_stage_result_not_yet_available:true})+"\n");
  if(onSeal)onSeal({event:"POWER_STAGE_INTENT_SEALED",stage:{phase:stage.phase,ordinal:stage.ordinal===null?null:Number(stage.ordinal)},intent});
  const nf=await json(role("native-report")),rf=await json(role("reference-report")),ff=await json(role("functional-report")),qf=await json(role("reference-request"));
  const native=nf.value,reference=rf.value,functional=ff.value,request=qf.value;
  const np=parent(role("native-report")),rp=parent(role("reference-report")),fp=parent(role("functional-report"));
  need(np===fp+"/native"&&rp===fp+"/reference"&&role("reference-request")===fp+"/reference-request.json","original collector layout");
  const nt=await wholeTree(np,native.artifacts,"native"),rt=await wholeTree(rp,reference.artifacts,"reference"),ft=await wholeTree(fp,functional.artifacts,"functional");
  need(reference.schema==="heptatorch.i64-tensor-power.exact-reference.v1"&&reference.status==="PASS_ACTUAL_EXACT31A_POWER37_REFERENCE"&&reference.complete===true&&reference.actual_Torch_executed===true&&reference.actual_HIA_execution===false&&reference.native_numeric_qualification===false&&reference.full_PyTorch_qualification===false,"whole original reference scope");
  need(reference.source_commit===FI.source_commit&&reference.oracle_version.git_version===FI.source_commit&&reference.oracle_version.version===FI.oracle_build_version,"frozen31a reference identity");
  equal(reference.request,qf.pin,"original reference request");equal(reference.functional_input,request.functional_input,"reference functional input");
  equal(reference.initial_environment,request.environment,"original reference complete initial environment");equal(reference.final_environment,reference.environment_after_import,"original complete after-import environment");
  need(reference.process.cwd===absolute(rp)&&reference.python.executable===request.python&&reference.python.prefix===request.installed,"original reference interpreter and cwd");
  equal(reference.import_files_before,request.import_files,"whole original imported file descriptor map before");equal(reference.import_files_after,request.import_files,"whole original imported file descriptor map after");
  equal(reference.private_import_probe,FI.programs.private_import_probe,"fixed private import probe");need(reference.import_origin_scan_complete===true&&reference.primary_failure===null&&reference.current_case===null&&!("retention_error" in reference),"original reference completed its private origin and failure gates");
  equal(reference.original_source_oracle_admission,request.oracle,"original reference oracle admission evidence");
  const probeSource=originalSources.private_import_probe,originStart=probeSource.indexOf("ORIGIN_CONTRACT = ")+18,originEnd=probeSource.indexOf("\n\ndef imported_origins",originStart);
  need(originStart>=18&&originEnd>originStart,"complete fixed original probe contract source");const originContract=Exact.parse(probeSource.slice(originStart,originEnd)).value;
  equal(reference.import_origin_contract,originContract,"entire original private-import contract");
  equal(Object.keys(reference.import_origin_owner_files).sort(),Object.keys(originContract.source_files).sort(),"all original private namespace owner files");
  for(const [name,descriptor]of Object.entries(originContract.source_files)){const fact=reference.import_origin_owner_files[name];equal(pin3(fact),descriptor.identity,"original complete private namespace owner identity");need(fact.path===request.installed+"/lib/python3.12/site-packages/"+descriptor.relative,"exact original private owner physical path");}
  equal(Object.keys(reference.synthetic_torch_modules).sort(),Object.keys(originContract.synthetic_namespaces).sort(),"both exact original synthetic namespace observations");
  for(const [name,spec]of Object.entries(originContract.synthetic_namespaces)){equal(reference.synthetic_torch_modules[name],{owner:spec.owner,class_name:spec.class_name,export_name:spec.export_name,torch_attribute:spec.torch_attribute,sentinel:spec.sentinel,owner_file:reference.import_origin_owner_files[spec.owner],exact_registered_object:true,exact_owner_class:true,class_filename_sentinel:true,no_physical_loader_origin:true},"entire stored original namespace object/owner gate result");}
  for(const [name,path]of Object.entries(reference.imported_torch_modules)){need((name==="torch"||name.startsWith("torch."))&&typeof path==="string"&&path.startsWith(request.installed+"/"),"every recorded physical Torch import stays in original private installation");}

  need(reference.cases.length===37&&reference.case_files.length===37&&reference.actual_power_calls===111n,"all37 complete reference cases and111 calls");
  need(native.schema==="heptatorch.i64-tensor-power.actual-native.v1"&&native.status==="PASS_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS"&&native.complete===true&&native.actual_HIA_execution===true&&native.Torch_executed===false&&native.native_numeric_qualification===false&&native.exact_source_reference_compared===true&&native.requires_parent_oracle_admission===true&&native.full_PyTorch_qualification===false,"whole original native report scope");
  equal(native.reference,rf.pin,"native whole reference report binding");equal(native.reference_request,qf.pin,"native whole request binding");equal(native.source_runtime,FI.source_runtime,"native fixed86 runtime");need(native.source_commit===FI.source_commit,"native reference source commit");equal(native.client14,FI.client14,"all fourteen original clients");equal(native.profile_after,native.profile,"whole before/after profile binding");
  const profile=native.profile;
  need(native.process.cwd===profile.repository&&typeof native.native_pid==="bigint"&&native.native_pid>0n,"original actual native process identity");
  equal(request.functional_input,{path:profile.repository+"/"+I.functional_input.path,...pin3(I.functional_input)},"entire actual FI pin");
  need(request.schema==="heptatorch.i64-tensor-power.reference-request.v1"&&request.source_commit===FI.source_commit&&request.build_version===FI.oracle_build_version&&request.output===absolute(rp),"complete fixed original request domain");
  equal(request.programs,FI.programs,"all original request program identities");equal(request.cases,FI.cases,"whole original request cases");equal(request.version,reference.oracle_version,"original complete CPU version descriptor");
  const ownerRows=new Map();need(Array.isArray(manifest.complete_original_Owner_raw_files),"all separately published original raw Owner bodies");
  for(const row of manifest.complete_original_Owner_raw_files){relative(row.zip_member);need(!ownerRows.has(row.zip_member)&&row.entire_gzip_and_original_bytes_verified===true&&row.original_raw_bytes_retained===true&&row.memory_semantics_replayed===false,"one original carrier/raw publication without semantic promotion");equal(pin3(row.raw_identity),pin3(row.published_original_raw.original_identity),"separate original raw identity");ownerRows.set(row.zip_member,row);}
  const ownerPaths=new Map(),ownerEvidence=[];
  for(const item of native.owners){
   keys(item,["label","pointer","length","live","raw","compressed"],"original Owner record");
   need(typeof item.pointer==="string"&&/^[1-9][0-9]*$/.test(item.pointer)&&BigInt(item.pointer)<(1n<<64n)&&item.live===1n&&typeof item.length==="bigint"&&item.length>0n&&item.length===item.raw.bytes&&item.length<=64n*1024n*1024n,"complete exact original Owner pointer/length/live");
   const name=item.compressed.path;need(name==="owners/"+item.raw.sha256+".bin.gz","Owner carrier exact raw identity name");equal(item.compressed,nt.get(name),"whole original native Owner carrier pin");pin3(item.raw);
   if(ownerPaths.has(name))equal(ownerPaths.get(name).raw,item.raw,"same carrier same entire original raw");else ownerPaths.set(name,item);
   ownerEvidence.push(item);
  }
  equal([...ownerPaths.keys()].sort(),[...nt.keys()].filter(n=>n.startsWith("owners/")).sort(),"every original Owner carrier accounted for");
  equal([...ownerRows.keys()].sort(),[...ownerPaths.keys()].map(n=>np+"/"+n).sort(),"every whole original raw Owner publication accounted for");
  const auditedOwners=new Set();

  for(const [name,fact]of history.owners){need(name.startsWith(np+"/"),"prior Owner remains in exact native tree");const short=name.slice(np.length+1),item=ownerPaths.get(short);need(item,"prior complete Owner exists in current whole native report");equal(pin3(fact.raw),pin3(item.raw),"prior/current exact Owner raw identity");auditedOwners.add(short);}
  async function owner(item){
   need(ownerEvidence.some(old=>same(old,item)),"snapshot refers to a complete original captured Owner record");
   const name=item.compressed.path;if(ownerCache.has(name)){const memory=ownerCache.get(name);ownerCache.delete(name);ownerCache.set(name,memory);return memory;}
   const carrier=await get(np+"/"+name,item.compressed),row=ownerRows.get(np+"/"+name);
   if(!row)throw new PendingEvidence("Original whole Owner raw bytes have not been published.",{member:np+"/"+name,raw:item.raw});
   equal(pin3(row.compressed_identity),pin3(item.compressed),"whole Owner compressed identity");equal(pin3(row.raw_identity),pin3(item.raw),"whole Owner raw descriptor identity");
   const separate=await Decoder.readLogical(IO,descriptor(row.published_original_raw));
   equal(identity(separate.raw),pin3(item.raw),"independently published whole original raw Owner");
   const inflated=Gzip.decodeGzip(carrier.raw,ioPin(item.raw));
   need(bytesEqual(inflated,separate.raw),"single level1/mtime0 gzip decodes to every independently retained original Owner byte");
   const memory=new K.Memory(separate.raw);ownerCache.set(name,memory);if(ownerCache.size>2)ownerCache.delete(ownerCache.keys().next().value);
   if(!auditedOwners.has(name)){auditedOwners.add(name);audit.Owner.push({carrier:flatPin(np+"/"+name,item.compressed),raw:pin3(item.raw),complete_raw_bytes_equal:true,level1_mtime0_crc_eof_and_three_identity:true});}
   return memory;
  }
  async function snapshot(value,isOutput=false){
   const memory=await owner(value.owner),actual=memory.tensor(value.handle,isOutput),witness=memory.witness(value.handle);
   equal(actual,value.metadata,"whole Owner-derived Tensor bytes/layout");equal(witness,value.witness,"all complete owned Tensor/Storage/Version/geometry regions");
   need(value.version===witness.version_row[2],"actual version from whole original Owner");equal(value.signed_values,K.signedValues(actual),"all actual I64 values exact");
   const node=memory.node(memory.row(1,value.handle)[6]);need(value.storage===node[27]&&value.version_handle===node[28]&&value.incarnation===node[40],"all complete original Tensor identities");return memory;
  }
  function unchanged(memory,before){for(const [handle,witness]of Object.entries(before.input_witnesses)){need(/^[1-9][0-9]*$/.test(handle),"canonical fully witnessed original handle");equal(memory.witness(BigInt(handle)),witness,"all entire held base/alias input regions unchanged");}}

  let value;
  if(stage.phase==="profile"){
   const pf=await json(role("profile-report")),profileReport=pf.value;
  need(profile.schema==="heptatorch.integrated-operator-profile.readback.v1"&&profile.status==="PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"&&profile.profile===FI.profile,"original exact profile readback binding");
  equal(profile.source_runtime,FI.source_runtime,"fixed86 profile source");equal(profile.runtime_counts,{functions:4230n,blocks:43460n,instructions:199786n},"fixed86 complete counts");
  need(profile.units===53n&&profile.external_calls===22463n&&profile.actual_HIA_compilation===true&&profile.all44_original_objects_exact_each===true&&profile.all108_tool_processes_stopped===true&&profile.all114_product_instances_read===true&&profile.all57_products_equal===true,"original53/44/108/114/57 report gates");
  equal(Object.fromEntries(Object.entries(profile.complete_client14).map(([name,pin])=>[name,pin3(pin)])),FI.client14,"all14 full profile client identities");
  equal(profile.full_report,pf.pin,"whole original profile report body, not index");equal(native.binary,profile.binary,"native physical binary descriptor");equal(native.functional_input,request.functional_input,"native original FI pin");
  need(profileReport.schema==="heptatorch.integrated-operator-profile.build.v1"&&profileReport.status==="PASS_COMPLETE_OPERATOR_PROFILE_TWO_COLD_BUILD_ONLY"&&profileReport.profile===FI.profile&&profileReport.repository===profile.repository&&profileReport.profile_root===profile.profile_root&&profileReport.actual_HIA_compilation===true&&!("error" in profileReport)&&!("retention_error" in profileReport),"whole stored original profile report success fields");
  equal(profileReport.input,{path:profile.repository+"/"+FI.inputs.profile.path,...pin3(FI.inputs.profile)},"fixed original profile input identity");equal(profileReport.observed_images["cold-a"],native.binary,"actual native image is original cold-a image");
  need(profileReport.all108_tool_processes_stopped===true&&profileReport.all114_product_instances_read===true&&profileReport.all44_original_objects_exact_each===true&&profileReport.physical_relocations_each===22463n&&profileReport.all57_products_equal===true,"all original profile declarations preserved");

   value={profile_report:pf.pin,runtime_counts:profile.runtime_counts,units:profile.units,external_calls:profile.external_calls,all_original_profile_report_predicates_checked:true};
  }else if(stage.phase==="case"){
   const ordinal=index(stage.ordinal,"fixed original case ordinal",36),firstRecord=ordinal*3;
   const comparisons=new Array(firstRecord);let recordIndex=firstRecord;const nativeCases=[];
   need(native.records.length===111&&native.cases.length===37,"all original native records and cases");
   {
   const declared=cases.cases[ordinal],row=reference.cases[ordinal],pin=reference.case_files[ordinal],name="cases/"+declared.id+".json";
   need(pin.path===name,"original ordered reference case path");equal(pin,rt.get(name),"original complete reference case roster pin");equal(row.input,declared,"entire original reference recipe");
   equal((await json(rp+"/"+name,pin)).value,row,"whole original reference case body");
   for(const side of ["left","right"]){equal(row[side],K.inputMetadata(declared[side]),"all exact original reference operand bytes/layout");need(typeof row[side+"_version"]==="bigint"&&row[side+"_version"]>=0n,"original reference input version");}
   equal(row.results.map(x=>x.form),FORMS,"all three original reference forms");
   for(const observation of row.results){
    need(observation.status==="success"&&observation.action===8n&&observation.name==="pow","original successful Tensor/Tensor power observation");
    K.metadata(observation.default);equal(observation.default.shape,K.broadcast(declared.left.shape,declared.right.shape),"original output broadcast");equal(observation.signed_values,K.signedValues(observation.default),"every complete signed64 reference value");
    need(typeof observation.version==="bigint"&&observation.version>=0n&&observation.inputs_unchanged===true,"original result version and unchanged inputs");
    equal(observation.input_versions_after,[row.left_version,row.right_version],"original input versions remain exact");
    const stem="observations/"+String(ordinal).padStart(3,"0")+"-"+observation.form;
    const before=await json(rp+"/"+stem+"-before.json",rt.get(stem+"-before.json")),actual=await json(rp+"/"+stem+"-actual.json",rt.get(stem+"-actual.json"));
    equal(actual.value,observation,"entire original actual observation body");equal(before.value.input,declared,"whole before-call recipe");need(before.value.form===observation.form,"before-call public form");equal(before.value.left,row.left,"before-call original left");equal(before.value.right,row.right,"before-call original right");equal(before.value.input_versions,[row.left_version,row.right_version],"before-call exact versions");
    comparisons.push({case_id:declared.id,form:observation.form,reference_before:before.pin,reference_actual:actual.pin,reference_case:flatPin(rp+"/"+name,pin),complete_reference_body:true});
   }
   }
   {
   const declared=cases.cases[ordinal],original=reference.cases[ordinal],casePin=native.cases[ordinal],name="cases/"+declared.id+".json";
   need(casePin.path===name,"ordered native complete case path");equal(casePin,nt.get(name),"native original case pin");const caseFile=await json(np+"/"+name,casePin),item=caseFile.value;
   equal(item.input,declared,"entire original native recipe");need(item.record_first===BigInt(recordIndex),"original record start");const before=item.actual_inputs;
   for(const side of ["left","right"]){await snapshot(before[side]);equal(before[side].metadata,original[side],"whole native/reference input bytes/layout");need(before[side].version===original[side+"_version"],"whole native/reference input version");}
   unchanged(await owner(before.complete_owner),before);
   need(Array.isArray(item.released_handles)&&item.released_handles.every(h=>typeof h==="bigint"),"all original released handles exact");equal(Object.keys(before.input_witnesses).sort(),item.released_handles.map(h=>h.toString()).sort(),"every original base/alias fully witnessed and released");need(new Set(item.released_handles).size===item.released_handles.length,"released original handles unique");
   for(let formIndex=0;formIndex<3;formIndex++){
    const record=native.records[recordIndex],expected=original.results[formIndex],route={family:"power",case_id:declared.id,action:8n,name:"pow",opcode:150n,method:FORMS[formIndex]};
    equal(record.route,route,"exact original finite route");need(record.status===0n&&record.kind==="reference-success"&&record.full_input_owned_regions_unchanged===true&&record.left_handle===before.left.handle&&record.right_handle===before.right.handle,"original actual successful call with unchanged complete inputs");
    equal(record.expected_command,[150n,1n,8n,record.left_handle,record.right_handle,0n,0n,0n],"entire original power command");equal(record.expected_reference,expected,"entire original native/reference pair");
    const result=record.result,memory=await snapshot(result,true);unchanged(memory,before);equal(result.metadata,expected.default,"entire actual/reference I64 metadata and values");need(result.version===expected.version,"exact actual/reference result version");equal(result.signed_values,expected.signed_values,"all original actual signed64 values equal reference");
    need(result.handle!==record.left_handle&&result.handle!==record.right_handle&&!["left","right"].some(side=>result.storage===before[side].storage||result.version_handle===before[side].version_handle),"independent original Tensor/Storage/Version result ownership");
    comparisons[recordIndex]={...comparisons[recordIndex],native_case:caseFile.pin,native_record_index:BigInt(recordIndex),frame_start:record.frame_start,frame_end:record.frame_end,result_handle:result.handle,complete_actual_reference_equal:true,full_input_owned_regions_unchanged:true,result_owner:pin3(result.owner.raw)};recordIndex++;
   }
   need(item.record_end===BigInt(recordIndex)&&item.all_public_and_geometry_owners_released===true,"whole original case completion");unchanged(await owner(item.before_release),before);
   const counts=(await owner(item.after_release)).released();equal(counts,item.exact_eight_table_counts,"all eight original release tables from complete Owner");
   nativeCases.push({case_id:declared.id,original_case:caseFile.pin,record_first:item.record_first,record_end:item.record_end,exact_eight_table_counts:counts,all_owned_regions_checked:true});
   }

   need(recordIndex===firstRecord+3&&comparisons.length===firstRecord+3&&nativeCases.length===1,"one complete original case and all three ordered forms");
   value={case_ordinal:BigInt(ordinal),case_id:cases.cases[ordinal].id,comparisons:comparisons.slice(firstRecord),native_cases:nativeCases,record_first:BigInt(firstRecord),record_end:BigInt(recordIndex)};
  }else if(stage.phase==="owner-audit"){
   for(const name of stage.members){need(name.startsWith(np+"/"),"bounded original native Owner batch");const item=ownerPaths.get(name.slice(np.length+1));need(item,"planned original Owner present in full native report");await owner(item);}
   value={complete_original_owner_members:stage.members};
  }else if(stage.phase==="owners"){
  const finalCounts=(await owner(native.final_owner_before_close)).released();equal(finalCounts,native.final_exact_eight_table_counts,"original final complete Owner release");
  for(const flag of ["all37_cases_complete","all_input_owned_regions_unchanged","all_public_handles_released","all_geometry_holds_released","private_client_context_closed"])need(native[flag]===true,"original complete final flag "+flag);
  for(const item of ownerPaths.values())if(!auditedOwners.has(item.compressed.path))await owner(item);
  need(auditedOwners.size===ownerPaths.size,"every whole original Owner independently decoded and audited");

   value={final_exact_eight_table_counts:finalCounts,all_original_final_flags_checked:true,complete_owner_count:BigInt(auditedOwners.size)};
  }else if(stage.phase==="transport"){
  const transportFiles={};for(const name of nt.keys())if(name.startsWith("transport/"))transportFiles[name]=(await get(np+"/"+name,nt.get(name))).raw;
  const transport=K.verifyTransport(transportFiles,pin3(native.binary),native.records,Exact);equal(transport,native.transport_replay,"whole original frame replay value");
  need(transport.transport.pid===native.native_pid,"actual native PID belongs to original full transport");
  for(const row of selection.original_native_transport_payloads){const item=members.get(row.expected_zip_member);need(item&&item.original_identity.bytes===row.identity.bytes&&item.original_identity.sha256===row.identity.sha256,"all originally indexed frames are now whole recovered bytes");need(readFacts.has(row.expected_zip_member),"complete original transport body actually read");}

   value=transport;
  }else if(stage.phase==="functional"){
  need(functional.schema==="heptatorch.i64-tensor-power.portable-functional.v1"&&functional.status==="PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON"&&functional.complete===true&&functional.actual_Torch_executed===true&&functional.actual_HIA_execution===true&&functional.native_numeric_qualification===true&&functional.full_PyTorch_qualification===false&&functional.primary_failure===null&&!("retention_error" in functional),"whole historical original functional success report");
  need(functional.repository===profile.repository&&functional.output===absolute(fp)&&functional.profile_root===profile.profile_root&&functional.profile===FI.profile&&functional.source_commit===FI.source_commit&&functional.cases===37n&&functional.calls_each===111n,"original fixed collector paths and population");
  equal(functional.input,request.functional_input,"original functional complete input");equal(functional.source_runtime,FI.source_runtime,"original functional86 runtime");equal(functional.reference_request,qf.pin,"original functional request body");equal(functional.reference,rf.pin,"original whole functional reference report");equal(functional.native,nf.pin,"original whole functional native report");
  const context=functional.context,contextKeys=["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_ACTOR","GITHUB_EVENT_NAME","GITHUB_SERVER_URL"];
  keys(context,contextKeys,"entire original current consumer GitHub context");need(Object.values(context).every(x=>typeof x==="string"&&x.length>0),"all original context fields present");
  need(context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&context.GITHUB_SHA===I.target.head_sha&&context.GITHUB_REF==="refs/heads/"+I.target.branch&&context.GITHUB_RUN_ID===I.target.run_id.toString()&&context.GITHUB_RUN_ATTEMPT===I.target.run_attempt.toString()&&context.GITHUB_JOB===I.target.job_name&&context.GITHUB_SERVER_URL==="https://github.com"&&["push","workflow_dispatch"].includes(context.GITHUB_EVENT_NAME),"exact original current Power job");
  equal(request.consumer_job,context,"original reference consumer context");
  for(const stage of ["before","after"]){equal(functional["profile_"+stage],profile,"entire original before/after profile binding");equal((await json(fp+"/profile-"+stage+".json",ft.get("profile-"+stage+".json"))).value,profile,"whole saved profile admission "+stage);}
  equal(functional.oracle_after,functional.oracle_before,"entire original before/after portable admission");
  for(const stage of ["before","after"])equal((await json(fp+"/oracle-"+stage+".json",ft.get("oracle-"+stage+".json"))).value,functional["oracle_"+stage],"whole saved original oracle admission "+stage);
  const bindingFile=await json(role("oracle-binding")),binding=bindingFile.value,initialFile=await json(role("portable-initial-readback")),initial=initialFile.value,oracleFile=await json(role("oracle-report")),originFile=await json(role("origin"));
  equal(functional.oracle_binding_request,bindingFile.pin,"whole external original portable binding request");equal(functional.oracle_parameters,binding,"entire original portable parameters");
  keys(binding,["schema","source_commit","portable_input","origin","producer_checkout","artifact_root","artifact_archive","installation_root","installation_report","installation_readback"],"complete original external binding");
  need(binding.schema==="heptatorch.i64-tensor-power.portable-oracle-binding.v1"&&binding.source_commit===FI.source_commit&&binding.installation_root===functional.oracle_root,"original exact portable installation scope");equal(binding.portable_input,FI.inputs.portable_oracle,"original portable oracle input");
  equal(binding.installation_report,oracleFile.pin,"whole original portable report body");equal(binding.installation_readback,initialFile.pin,"whole original initial portable readback body");equal(binding.origin,originFile.pin,"whole original origin report body");
  need(initial.schema==="heptatorch.portable-frozen-source.stopped.v1"&&initial.exact_source_oracle_qualification===true&&initial.portable_installed_oracle_qualification===true&&initial.actual_Torch_executed===true&&initial.actual_CPU_compilation===false&&initial.historical_inodes_recreated===false&&initial.actual_HIA===false&&initial.native_numeric_qualification===false&&initial.full_PyTorch_qualification===false,"whole historical portable reader qualification domain");
  equal(initial.original_report.value,oracleFile.value,"whole original portable report embedded in initial readback");equal({path:initial.original_report.fact.path,...pin3(initial.original_report.fact)},oracleFile.pin,"whole initial portable report fact");
  equal(initial.consumer_context,context,"initial readback current consumer context");equal(initial.producer_context,functional.historical_producer_context,"original historical producer remains separate");equal(request.historical_producer_job,initial.producer_context,"reference historical producer context");
  need(initial.complete_source.commit===FI.source_commit,"whole historical source commit binding");
  const admission=functional.oracle_before;
  need(admission.schema==="heptatorch.i64-power.portable-oracle-content-binding.v1"&&admission.exact_source_oracle_qualification===true&&admission.portable_installed_oracle_qualification===true&&admission.historical_inodes_recreated===false&&admission.original_context_invoked===false&&admission.native_numeric_qualification===false&&admission.full_PyTorch_qualification===false,"original oracle content-binding domain");
  equal(admission.binding,{pin:bindingFile.pin,value:binding},"complete original binding content");equal(admission.original_complete_readback.pin,initialFile.pin,"original full readback identity");
  equal(pin3(admission.original_complete_readback.physical.identity),pin3(initialFile.pin),"original saved readback physical custody retains whole identity");
  for(const key of ["consumer_context","producer_context","complete_origin","complete_source","complete_built_wheel","producer_checkout","complete_original_export"])equal(admission[key],initial[key],"complete historical portable field "+key);
  equal(admission.original_report,{fact:initial.original_report.fact},"whole original portable report fact binding");
  const fresh=initial.fresh_installation;
  equal(admission.fresh_installation,{fact:fresh.fact,environment:fresh.value.environment,python:fresh.value.python,version:fresh.value.identity.version},"whole original fresh installation binding");
  equal(admission.complete_processes,initial.complete_processes.map(row=>({receipt:row.receipt,streams:row.streams})),"all original portable stopped-process descriptor bindings");
  equal(request.oracle,admission,"reference exact original admitted oracle");need(request.identity_report_domain==="current_portable_consumer"&&request.installed===functional.oracle_root+"/work/installed"&&request.python===request.installed+"/bin/python"&&request.source===binding.artifact_root&&request.source_boundary==="complete relocated producer archive; import exclusion root","original reference private installed/source domains");
  equal(request.version,fresh.value.identity.version,"reference original fresh CPU version");equal(request.import_files,fresh.value.identity.files,"entire original fresh import file descriptor map");
  const originalIdentity=fresh.value.identity;
  need(originalIdentity.version.git_version===FI.source_commit&&originalIdentity.version.version===FI.oracle_build_version&&originalIdentity.version.debug===false&&["cuda","hip","rocm","xpu"].every(k=>originalIdentity.version[k]===null),"original CPU-only descriptor remains fixed");

  const processes=[];equal(functional.processes.map(x=>x.role),["reference","native"],"both original child roles in order, no added retries");
  const expectedReference=["/usr/bin/env","-i",...Object.keys(request.environment).sort().map(k=>k+"="+request.environment[k]),request.python,"-I","-B",profile.repository+"/"+FI.programs.reference.path,"--repository",profile.repository,"--input",request.functional_input.path,"--input-sha256",I.functional_input.sha256,"--request",qf.pin.path,"--request-sha256",qf.pin.sha256,"--output",absolute(rp)];
  for(let j=0;j<2;j++){
   const roleName=j===0?"reference":"native",directory=fp+"/"+roleName+"-process",runner=await json(directory+"/runner.json",ft.get(roleName+"-process/runner.json")),value=runner.value,original=functional.processes[j];
   need(!("timed_out" in value)&&!("execution_error" in value),"original successful child has neither error key");
   need(value.timeout_seconds===600n&&value.started===true&&typeof value.pid==="bigint"&&value.pid>0n&&value.exit_code===0n&&value.stdout_EOF===true&&value.stderr_EOF===true&&value.forced_cleanup===false&&value.stderr_mirrored===false&&same(value.cleanup_errors,[])&&same(value.terminated_process_groups,[])&&same(value.running_descendants_after_cleanup,[])&&value.termination_method==="exact-PID-starttime-and-pidfd-signals","whole original600s successful stop and EOF evidence");
   need(Array.isArray(value.tracked_processes)&&new Set(value.tracked_processes.map(r=>r.pid)).size===value.tracked_processes.length&&value.tracked_processes.some(r=>r.pid===value.pid&&typeof r.start_ticks==="bigint"),"original exact parent PID/starttime retained");
   for(const tracked of value.tracked_processes)need(typeof tracked.pid==="bigint"&&tracked.pid>0n&&typeof tracked.start_ticks==="bigint"&&tracked.start_ticks>=0n,"every original tracked process incarnation lexical integer");
   const streams={};for(const name of ["stdout","stderr"]){const file=await get(directory+"/runner."+name,ft.get(roleName+"-process/runner."+name));need(file.pin.bytes===value[name+"_bytes"]&&file.pin.sha256===value[name+"_sha256"],"complete original process stream");streams[name]=file.pin;if(name==="stderr")need(file.raw.length===0,"original required empty child stderr");}
   const stdout=await get(directory+"/runner.stdout"),mirror=await get(directory+"/supervisor-mirror.stdout",ft.get(roleName+"-process/supervisor-mirror.stdout"));
   need(bytesEqual(stdout.raw,mirror.raw),"every original stdout mirror byte");
   equal(original,{role:roleName,receipt:runner.pin,value,complete_streams:streams,all_exact_incarnations_stopped:true},"entire original stopped-result object");
   if(j===0)equal(value.argv,expectedReference,"complete original site-enabled reference command");
   else{
    need(Array.isArray(value.argv)&&typeof value.argv[0]==="string"&&value.argv[0].startsWith("/"),"original native interpreter absolute identity");
    const expected=[value.argv[0],"-I","-S","-B",profile.repository+"/"+FI.programs.native.path,"--mode","run","--repository",profile.repository,"--input",request.functional_input.path,"--input-sha256",I.functional_input.sha256,"--profile-root",profile.profile_root,"--reference-request",qf.pin.path,"--reference-output",absolute(rp),"--output",absolute(np)];
    equal(value.argv,expected,"complete original strict native argv suffix; interpreter is retained historical descriptor");
   }
   need((j===0?reference:native).process.pid===value.pid,"whole original report belongs to exact child PID");
   const actualStdout=Exact.parse(Exact.utf8(stdout.raw)).value;
   equal(actualStdout,j===0?{status:reference.status,report:rf.pin,actual_Torch_executed:true}:{status:"PASS_COMPLETE_POWER37_STOPPED_NATIVE_READBACK",original_report:nf.pin,cases:37n,actual_calls:111n,native_numeric_qualification:false,requires_parent_oracle_admission:true},"entire actual original child stdout");
   processes.push({role:roleName,receipt:runner.pin,complete_streams:streams,full_original_result_equal:true,original_exact_incarnation_records:value.tracked_processes,live_process_table_rechecked:false});
  }
  const scope={cases:37n,public_forms:FI.forms,calls_each:111n,overload:"pow.Tensor_Tensor",dtype:"int64",requires_grad:false,source_runtime:FI.source_runtime,source_commit:FI.source_commit,complete_shape_stride_dtype_version_and_values:true,original_owner_release_and_transport_gates:true};
  equal(functional.qualification_scope,scope,"entire original finite qualification scope");
  const expectedExpansion=manifest.report_driven_expansion;
  need(expectedExpansion.original_recipes===37n&&expectedExpansion.original_native_records===111n&&expectedExpansion.original_reference_calls===111n&&expectedExpansion.original_before_actual_files===222n&&expectedExpansion.exact_native_reference_and_parent_output_trees_restored===true&&expectedExpansion.unique_Owner_files===BigInt(ownerPaths.size)&&expectedExpansion.Owner_records===BigInt(native.owners.length),"whole manifest expansion agrees with original bodies");
  equal(pin3(expectedExpansion.native_report),pin3(nf.pin),"manifest native report identity");equal(pin3(expectedExpansion.reference_report),pin3(rf.pin),"manifest reference report identity");equal(pin3(expectedExpansion.functional_report),pin3(ff.pin),"manifest functional report identity");
  for(const known of selection.observed_owner_carriers.files){const row=ownerRows.get(known.expected_zip_member);need(row,"all previously visible original Owner carriers remain");equal(row.compressed_identity,known.compressed_identity,"old visible Owner compressed identity");equal(row.raw_identity,known.original_identity,"old visible Owner raw identity");}

   value={processes,scope,portable_initial_readback:initialFile.pin,portable_report:oracleFile.pin,origin:originFile.pin,historical_original_functional_numeric_claim:functional.native_numeric_qualification,all_original_oracle_profile_context_and_process_predicates_checked:true};
  }else if(stage.phase==="external"){
   const pf=await json(role("profile-report")),profileReport=pf.value;
  const external=[];
  async function externalBody(label,pin,source,limit,descriptorPath){
   const entry={label,path:pin.path,identity:pin3(pin),original_program:source,original_descriptor:descriptorPath,original_read_limit_bytes:BigInt(limit)};
   let member=null;try{member=memberOf(pin.path);}catch(_){external.push({...entry,complete_body_read:false,reason:"Original physical source or installation entity is outside the recovered selected upload evidence."});return;}
   if(!members.has(member)){external.push({...entry,complete_body_read:false,reason:"Complete original body is not included in the fixed recovery selection or report roster."});return;}
   if(pin.bytes>BigInt(MAX)){external.push({...entry,complete_body_read:false,reason:"Entity is outside this fixed recovery decoder32MiB logical-member bound; original program bound remains unchanged."});return;}
   await get(member,pin);external.push({...entry,complete_body_read:true,original_live_physical_custody_rechecked:false});
  }
  await externalBody("original_native_binary",native.binary,I.original_programs.native,16*1024*1024,"native REPORT.binary / profile.binary; read_native");
  for(const [name,pin]of Object.entries(request.import_files))await externalBody("installed_import_file:"+name,pin,I.original_programs.support,2*1024*1024*1024,"reference-request.import_files."+name+"; inspect_reference");
  await externalBody("original_installed_identity_json",{path:functional.oracle_root+"/identity.json",...pin3(request.original_identity_report)},I.original_programs.functional,512*1024*1024,"reference-request.original_identity_report; read_complete");
  for(const [name,pin]of Object.entries(profile.complete_client14)){const actual={path:profile.client_root+"/"+relative(name),...pin3(pin)};if(typeof pin.path==="string")need(pin.path===actual.path,"complete original client physical path");await externalBody("profile_client14:"+name,actual,I.original_programs.profile_program,32*1024*1024,"profile.complete_client14."+name+"; read_profile/read_source");}
  for(const [name,pin]of Object.entries(reference.import_origin_owner_files))await externalBody("private_namespace_owner:"+name,pin,FI.programs.private_import_probe,1024*1024,"reference REPORT.import_origin_owner_files."+name+"; imported_origins");

  await externalBody("original_profile_interpreter",profileReport.interpreter,I.original_programs.profile_program,32*1024*1024,"PROFILE.interpreter; read_profile");
  await externalBody("original_native_compiler",profileReport.compiler,I.original_programs.profile_program,1024*1024,"PROFILE.compiler; read_profile");
  await externalBody("original_native_linker",profileReport.linker,I.original_programs.profile_program,1024*1024,"PROFILE.linker; read_profile");
  need(profileReport.complete_output_tree&&profileReport.complete_output_tree.file_limit_bytes===64n*1024n*1024n&&profileReport.complete_output_tree.total_limit_bytes===1n*1024n*1024n*1024n,"original complete profile output bounds retained");
  for(const [name,pin]of Object.entries(profileReport.complete_output_tree.files)){need(pin.path===profile.profile_root+"/"+relative(name),"literal original profile output path");await externalBody("complete_profile_output:"+name,pin,I.original_programs.profile_program,64*1024*1024,"PROFILE.complete_output_tree.files."+name+"; read_output_tree");}
  for(const [path,fact]of Object.entries(profileReport.complete_input_custody)){need(fact.path===path,"literal original profile input custody path");await externalBody("complete_profile_input:"+path,{path,...pin3(fact.identity)},I.original_programs.profile_program,Math.max(32*1024*1024,index(fact.identity.bytes,"original profile input custody extent",1024*1024*1024)),"PROFILE.complete_input_custody."+path+"; read_profile");}
  external.push({label:"complete_original_SOURCE_toolchain_all57_products_and_CPU_installation",original_programs:[I.original_programs.profile_program,FI.programs.portable_oracle],original_descriptors:["PROFILE.source","PROFILE.complete_output_tree","PROFILE.complete_input_custody","portable_initial_readback.complete_source","portable_initial_readback.complete_built_wheel","portable_initial_readback.complete_original_export","portable_initial_readback.fresh_installation"],complete_body_read:false,reason:"This finite evidence reader does not rerun the original profile/portable admission or substitute report values/descriptors for the complete original verified trees."});

   value={external_original_admission_pending:external,complete_original_native_parent_readback:false};
  }else if(stage.phase==="members"){
   for(const name of stage.members)await get(name);
   value={complete_original_member_batch:stage.members,all_json_bodies_losslessly_parsed:true};
  }else if(stage.phase==="api"){
  const metadataFacts=[];
  for(const name of ["run","jobs","job","artifact"]){const row=manifest.original_API_metadata[name];need(row,"all original recovery API metadata bodies retained");const body=await Decoder.readLogical(IO,descriptor(row.published));equal(identity(body.raw),pin3(row.fact),"whole original API metadata identity");metadataFacts.push({name,...identity(body.raw)});}

   value={metadataFacts};
  }else if(stage.phase==="final"){
   const comparisons=[],nativeCases=[];let transport=null,processes=null,scope=null,profileResult=null,functionalResult=null,externalResult=null,metadataFacts=null,ownerResult=null;
   const results=new Map();let totalResultBytes=0n;
   for(const row of history.rows){
    totalResultBytes+=pin3(row.value.result.identity).bytes;
    need(totalResultBytes<=S.resources.derived_result_bytes,"bounded combined derived stage metadata before each final read");
    const result=await resultOf(IO,row);
    if(row.value.phase==="members"){equal(result.complete_original_member_batch,row.value.audited_members,"entire persisted original member batch");need(result.all_json_bodies_losslessly_parsed===true,"original JSON syntax and integer gates retained");continue;}
    if(row.value.phase==="owner-audit"){equal(result.complete_original_owner_members,row.value.audited_members,"entire persisted original Owner batch");continue;}
    if(row.value.phase==="case"){
     const ordinal=index(row.value.ordinal,"converged case ordinal",36);
     need(result.case_ordinal===BigInt(ordinal)&&result.case_id===cases.cases[ordinal].id,"every exact original case in fixed order");
     need(result.record_first===BigInt(ordinal*3)&&result.record_end===BigInt(ordinal*3+3)&&result.comparisons.length===3&&result.native_cases.length===1,"exact case record interval");
     for(let form=0;form<3;form++){const c=result.comparisons[form];need(c.case_id===result.case_id&&c.form===FORMS[form]&&c.native_record_index===BigInt(ordinal*3+form)&&c.complete_reference_body===true&&c.complete_actual_reference_equal===true&&c.full_input_owned_regions_unchanged===true,"all111 exact ordered form results");
      const stem="observations/"+String(ordinal).padStart(3,"0")+"-"+FORMS[form];
      equal(c.reference_before,flatPin(rp+"/"+stem+"-before.json",rt.get(stem+"-before.json")),"converged original before identity");
      equal(c.reference_actual,flatPin(rp+"/"+stem+"-actual.json",rt.get(stem+"-actual.json")),"converged original actual identity");
      equal(c.reference_case,flatPin(rp+"/"+reference.case_files[ordinal].path,reference.case_files[ordinal]),"converged reference case identity");
      equal(c.native_case,flatPin(np+"/"+native.cases[ordinal].path,native.cases[ordinal]),"converged native case identity");
      comparisons.push(c);
     }
     const release=result.native_cases[0];need(release.case_id===result.case_id&&release.record_first===result.record_first&&release.record_end===result.record_end&&release.all_owned_regions_checked===true,"all37 complete release results");nativeCases.push(release);
    }else{need(!results.has(row.value.phase),"one global result per finite phase");results.set(row.value.phase,result);}
   }
   need(comparisons.length===111,"all111 reference before/actual pairs, no summary substitution");
   const recordIndex=comparisons.length;need(recordIndex===111,"every original native call consumed");
   need(nativeCases.length===37,"all37 original case release results");
   profileResult=results.get("profile");functionalResult=results.get("functional");externalResult=results.get("external");ownerResult=results.get("owners");
   need(profileResult&&functionalResult&&externalResult&&ownerResult&&results.has("transport")&&results.has("api"),"all original global predicate phases persisted");
   transport=results.get("transport");equal(transport,native.transport_replay,"whole original frame replay value");
   processes=functionalResult.processes;scope=functionalResult.scope;metadataFacts=results.get("api").metadataFacts;
   need(profileResult.all_original_profile_report_predicates_checked===true&&functionalResult.all_original_oracle_profile_context_and_process_predicates_checked===true&&ownerResult.all_original_final_flags_checked===true,"complete original global predicate attestations from fixed stage code");
   equal(scope,{cases:37n,public_forms:FI.forms,calls_each:111n,overload:"pow.Tensor_Tensor",dtype:"int64",requires_grad:false,source_runtime:FI.source_runtime,source_commit:FI.source_commit,complete_shape_stride_dtype_version_and_values:true,original_owner_release_and_transport_gates:true},"entire original finite qualification scope");
   equal(metadataFacts.map(x=>x.name),["run","jobs","job","artifact"],"all four complete original API metadata bodies");
   for(const item of metadataFacts)equal(pin3(item),pin3(manifest.original_API_metadata[item.name].fact),"converged API body identity");
   const beforeActual=new Set();for(const c of comparisons){beforeActual.add(c.reference_before.path);beforeActual.add(c.reference_actual.path);}need(beforeActual.size===222,"exactly222 distinct original before/actual bodies");
   for(const [name,pin]of history.facts){if(readFacts.has(name))equal(readFacts.get(name),pin,"same repeated complete original member");else readFacts.set(name,pin);}
   for(const name of members.keys())need(readFacts.has(name),"every manifest original member full body actually read");
   const expectedExpansion=manifest.report_driven_expansion;
  need(readFacts.size===members.size,"every manifest original member full body actually read");
  let totalOriginal=0n;for(const row of readFacts.values())totalOriginal+=row.bytes;
  let totalOwner=0n;for(const row of ownerRows.values())totalOwner+=row.raw_identity.bytes;
  need(totalOriginal===manifest.archive_audit.selected_original_bytes&&totalOwner===expectedExpansion.unique_Owner_raw_bytes&&totalOriginal+totalOwner===manifest.all_selected_and_Owner_original_bytes&&receipt.selected_and_Owner_bytes===totalOriginal+totalOwner,"all original and Owner byte totals independently recomputed");

   need(history.owners.size===ownerPaths.size&&ownerResult.complete_owner_count===BigInt(ownerPaths.size),"every whole original Owner independently decoded and audited");
   equal([...history.owners.keys()].sort(),[...ownerRows.keys()].sort(),"entire exact original Owner logical set");
   const pf={pin:profileResult.profile_report},initialFile={pin:functionalResult.portable_initial_readback},oracleFile={pin:functionalResult.portable_report},originFile={pin:functionalResult.origin},external=externalResult.external_original_admission_pending;
   equal(pf.pin,flatPin(role("profile-report"),members.get(role("profile-report")).original_identity),"persisted original profile-report identity");
   audit.Owner=[...history.owners.values()];
  value={schema:"heptatorch.power-complete-evidence-reader.result.v1",status:"PASS_COMPLETE_ORIGINAL_POWER37_CASE_OWNER_TRANSPORT_BYTES_ONLY",complete:true,packet:packetPin,manifest:manifestPin,recovery_program:pin3(I.recovery_authority.program),recovery_request:pin3(I.recovery_authority.request),original_target:I.target,original_artifact:I.artifact,original_scope:scope,
   original_reports:{functional:ff.pin,native:nf.pin,reference:rf.pin,request:qf.pin,profile:pf.pin,portable_initial_readback:initialFile.pin,portable_report:oracleFile.pin,origin:originFile.pin},
   complete_case_comparisons:comparisons,complete_case_release_results:nativeCases,complete_original_Owner_files:audit.Owner,complete_original_transport:transport,complete_original_child_receipts:processes,
   coverage:{all37_original_cases:true,all111_before_actual_pairs:true,all111_native_reference_pairs:true,all_original_metadata_versions_and_signed64_words:true,all37_original_eight_table_zero_conditions:true,all_original_Owner_carriers_and_separate_raw_bytes:true,all_original_transports_frames_and_streams:true,all_original_artifact_rosters:true,original_member_count:BigInt(members.size),original_member_bytes:totalOriginal,unique_original_Owner_files:BigInt(ownerRows.size),original_Owner_bytes:totalOwner,complete_API_metadata:metadataFacts},
   original_member_readback:[...readFacts].map(([member,pin])=>({member,...pin})),fixed_inputs_read:audit.fixed,external_original_admission_pending:external,complete_original_native_parent_readback:false,actual_evidence_complete:true,original_programs_executed:false,actual_Torch_reexecuted:false,actual_HIA_reexecuted:false,protocol_frames_reexecuted:false,new_numerical_cases:0n,new_protocol_or_memory_population:false,
   historical_original_functional_numeric_claim:functional.native_numeric_qualification,independent_live_process_table_rechecked:false,native_numeric_qualification:false,full_PyTorch_qualification:false,CPU_source_installation_qualification:false,qualification_transferred_to_4397:false};

   value.staged_recovery={schema:"heptatorch.power-durable-stage.convergence.v1",all_original_c9f_predicates_partitioned:true,original_closed_entry_invoked:false,
    whole_checkpoint_chain:history.rows.map(row=>({phase:row.value.phase,ordinal:row.value.ordinal,pin:row.pin,result_identity:row.value.result.identity})),raw_global_cache_bytes:0,
    every_stage_persisted_before_next_exec:true,stage_code_and_input:bindings};
  }else throw new Error("Unknown finite Power evidence stage");
  return await saveStage(IO,history,stage,bindings,readFacts,audit.Owner,value,intent,onSeal);
 }catch(error){
  const failure={schema:"heptatorch.power-durable-stage.failure.v1",status:error instanceof PendingEvidence?"PENDING_COMPLETE_ORIGINAL_POWER_EVIDENCE":"FAILED_ORIGINAL_EVIDENCE_PREDICATE",complete:false,
   bindings,stage,previous:previousPin??null,intent,reason:String(error?.message??error),details:error instanceof PendingEvidence?error.details:null,
   packet:packetPin,manifest:manifestPin,complete_original_members_read:BigInt(readFacts.size),no_next_stage_permitted:true,native_numeric_qualification:false,full_PyTorch_qualification:false,qualification_transferred_to_4397:false};
  if(stage){const label=String(history?.rows.length??0).padStart(3,"0")+"-"+stage.phase;const p=await IO.put(S.output_prefix+"/"+label+"/failure.json",encode(failure)+"\n");if(onSeal)onSeal({event:"POWER_STAGE_FAILURE_SEALED",failure:p});return{status:failure.status,failure:p,complete:false,no_automatic_retry:true};}
  throw error;
 }finally{ownerCache.clear();jsonCache.clear();readFacts.clear();audit.fixed.length=0;audit.logical.length=0;audit.Owner.length=0;IO.close();}
}
return{step,encodeFinding:value=>encode(value)+"\n",scope:"New persistent finite stages for the same fixed original86 evidence; no original execution or automatic qualification."};
})