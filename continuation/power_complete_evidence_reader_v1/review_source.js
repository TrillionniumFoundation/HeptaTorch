(async function reviewPowerEvidenceSource(IO,H,D_PIN,GAPS_PIN){
"use strict";
let checks=0;const facts=[],cache=new Map(),need=(ok,message)=>{checks++;if(!ok)throw Error("Power reader source review: "+message);};
const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function same(a,b){if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a===null||b===null||typeof a!=="object")return a===b;if(Array.isArray(a))return a.length===b.length&&a.every((v,i)=>same(v,b[i]));const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));}
async function read(pin){if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);need(same(H.identity(raw),p3(pin)),"cached complete identity "+pin.path);facts.push(pin);return raw;}const raw=await IO.read(pin);need(typeof raw==="string"&&same(H.identity(raw),p3(pin)),"whole exact source "+pin.path);cache.set(pin.blob_sha,raw);facts.push(pin);return raw;}
function one(text,before,after){need(typeof before==="string"&&before.length>0&&text.split(before).length===2,"unique complete literal");return text.replace(before,after);}
function py(raw,needle){const at=raw.indexOf(needle);need(at>=0&&raw.indexOf(needle,at+needle.length)<0,"one original function header "+needle);const m=(needle.startsWith("    ")?/\n    def /:/\n(?:def |class )/).exec(raw.slice(at+needle.length));return raw.slice(at,m?at+needle.length+m.index:raw.length).trimEnd()+"\n";}
const D=JSON.parse(await read(D_PIN)),Iraw=await read(D.input),I=JSON.parse(Iraw),gaps=JSON.parse(await read(GAPS_PIN));
need(D.schema==="heptatorch.power-complete-evidence-reader.complete-source-derivation.v1"&&D.status==="SOURCE_INTERFACE_PREPARED_ACTUAL_EVIDENCE_PENDING","finite source-only scope");
need(I.schema==="heptatorch.power-complete-evidence-reader.input.v1"&&I.actual_recovery_evidence===null&&I.authoring.actual_evidence_read===false,"no fabricated actual recovery fixture");
need(same(I.program,D.program)&&same(I.helpers,D.helpers)&&same(I.recovery_authority,D.recovery_authority)&&same(I.original_programs,D.original_sources),"complete input binding");
const program=await read(I.program),entry=await read(D.entry),modules={};
for(const [name,pin]of Object.entries(I.helpers))modules[name]=await read(pin);
const original={};for(const [name,pin]of Object.entries(I.original_programs))original[name]=await read(pin);
const recoveryProgram=await read(I.recovery_authority.program),recoveryRequest=JSON.parse(await read(I.recovery_authority.request)),recoveryReady=JSON.parse(await read(I.recovery_authority.ready));
const FIraw=await read(I.functional_input),casesRaw=await read(I.cases),selectionRaw=await read(I.selection);
const Exact=Function("return ("+modules.exact_json+"\n)")()(H),FI=Exact.parse(FIraw).value,cases=Exact.parse(casesRaw).value;
need(FI.case_count===37n&&FI.primary_calls===111n&&cases.case_count===37n&&cases.cases.length===37,"same fixed original37/111 population");
need(same(FI.forms,["method","function","operator"])&&FI.dtype==="int64"&&FI.requires_grad===false&&FI.overload==="pow.Tensor_Tensor","original ordinary operation domain");
need(FI.profile===I.profile.name&&FI.source_runtime.blob_sha==="86c827b0aca6be4d5d16339d5561e58e693a7b3c"&&Object.keys(FI.client14).length===14,"fixed86 source/14 client domain");
for(const [name,pin]of Object.entries(I.original_programs)){const role={functional:"runner",profile_program:"profile"}[name]||name;const actual=FI.programs[role];need(actual&&actual.path===pin.path&&actual.blob_sha===pin.blob_sha&&actual.bytes===BigInt(pin.bytes)&&actual.sha256===pin.sha256,"full original program role "+role);}
need(same(recoveryRequest.program,I.recovery_authority.program)&&same(recoveryRequest.sources.selection,I.selection)&&same(recoveryRequest.sources.functional_input,I.functional_input)&&same(recoveryRequest.sources.cases,I.cases),"actual recovery request all fixed sources");
need(same(recoveryRequest.target,I.target)&&same(recoveryRequest.artifact,I.artifact)&&I.artifact.id===17857324446&&I.target.run_id===51796478080,"one fixed original artifact/current Power target");
need(recoveryProgram.includes('SCHEMA = "heptatorch.fixed-power-artifact-evidence-recovery.v1"')&&recoveryProgram.includes('"PASS_FIXED_POWER_ARTIFACT_EVIDENCE_RECOVERY"'),"real recovery receipt interface");
const C=D.whole_gzip_derivation,originalGzip=await read(C.gzip_original),strict=await read(C.strict_source);
let forward=originalGzip;for(const edit of C.gzip_literals)forward=one(forward,edit.before,edit.after);
need(forward===modules.owner_gzip,"three literals produce entire Owner gzip decoder");let inverse=modules.owner_gzip;
for(const edit of C.gzip_literals.slice().reverse())inverse=one(inverse,edit.after,edit.before);
need(inverse===originalGzip&&C.gzip_literals.length===3,"entire Owner gzip inverse to unchanged closed profile decoder");
need(original.public_support.includes(C.original_owner_gzip_literal)&&C.original_owner_gzip_literal==="gzip.compress(raw, compresslevel=1, mtime=0)","fixed producer level1/mtime0 serializer");
need(strict.includes(C.strict_complete_before)&&modules.exact_json.includes(C.strict_complete_after),"whole original exact JSON parser retained with explicit BigInt successor");
let exact=C.strict_complete_before;
exact=one(exact,'if(!/[.eE]/.test(literal)&&!Number.isSafeInteger(number)){tokens.push({offset_utf16:at,lexeme:literal});return {__exact_decimal_integer__:literal};}','if(!/[.eE]/.test(literal)){tokens.push({offset_utf16:at,lexeme:literal});return BigInt(literal);}');
exact=one(exact,"unsafe_integer_lexemes:tokens","integer_lexemes:tokens");
need(exact===C.strict_complete_after,"only all-integer BigInt and lexeme result-name parser changes");
need(D.owner_serializer.complete_original_body===py(original.public_support,"    def owner(self, label):"),"whole original Owner serializer");
need(D.complete_original_function_mappings.length===15,"all finite original source mappings retained");
for(const row of D.complete_original_function_mappings){const raw=await read(row.source);need(py(raw,row.source_function)===row.complete_original_body,"whole exact original function "+row.source_function);need(same(row.new_module,I.helpers.core)||same(row.new_module,I.program),"explicit new JS module locator");}
const first=await read(D.finite_coordinator_initial_body);let result=first;
for(const edit of D.finite_coordinator_complete_literal_edits)result=one(result,edit.before,edit.after);
need(result===program,"entire prepared coordinator source successor");for(const edit of D.finite_coordinator_complete_literal_edits.slice().reverse())result=one(result,edit.after,edit.before);
need(result===first,"whole coordinator inverse, no actual fixture");
for(const [name,source]of Object.entries({program,entry,exact_json:modules.exact_json,owner_gzip:modules.owner_gzip,core:modules.core})){need(typeof Function("return ("+source+"\n)")()==="function","full JS syntax/factory only "+name);}
need(typeof Function(modules.decoder+";return createFixedPowerRecoveryDecoder;")()==="function","fixed existing decoder API syntax");
need(entry.includes(JSON.stringify(D.input))&&entry.includes("reader.read(IO,evidence)")&&entry.includes("reader.encodeFinding(value)"),"entry binds whole actual program/input and preserves exact finding integers");
need(program.includes("class PendingEvidence extends Error")&&program.includes('if(!evidence||typeof evidence.raw!=="string"||!evidence.pin)')&&program.includes("PENDING_COMPLETE_ORIGINAL_POWER_EVIDENCE"),"mandatory real receipt or explicit pending");
for(const marker of ['recordIndex===111','comparisons.length===111','native.cases.length===37','reference.case_files.length===37','actual_recovery','Owner','transport']){if(marker==="actual_recovery")continue;need(program.includes(marker),"fixed original finite gate source "+marker);}
for(const marker of ["readFacts.size===members.size","bytesEqual(inflated,separate.raw)","Gzip.decodeGzip(carrier.raw,ioPin(item.raw))","snapshot(before[side])","snapshot(result,true)","verifyTransport(transportFiles","K.signedValues","full_PyTorch_qualification:false","CPU_source_installation_qualification:false","qualification_transferred_to_4397:false"])need(program.includes(marker),"complete original body/semantic/scope source gate "+marker);
need(program.includes('Exact.parse')&&!program.includes("JSON.parse(")&&!program.includes("IO.put(")&&!program.includes("tools."),"evidence parse exact, read-only runtime");
need(gaps.actual_recovered_original_reports_read===false&&gaps.individual_external_entities.length===23&&gaps.qualifications.main64_4397==="NOT_TRANSFERRED","explicit external entity pending map");
for(const row of gaps.individual_external_entities){need(row.path===null||typeof row.path==="string"&&row.path.startsWith("/"),"literal existing path or explicit unresolved selector");need(row.expected_identity===null||typeof row.expected_identity.blob_sha==="string","no invented missing entity identity");need(Number.isSafeInteger(row.original_limit_bytes)&&row.original_limit_bytes>0,"original entity bound");}
need(D.actual_evidence.receipt===null&&D.actual_evidence.manifest===null&&D.actual_evidence.complete_evidence_entry_called===false&&!D.actual_evidence.Python_Torch_HIA_executed,"no actual entry/evidence/program execution claim");
const L=D.loader_expression_successor;
need(L&&L.source_only_failure.actual_evidence_read===false&&L.code_body_changes===false,"explicit source-only loader failure retained");
for(const pair of [{before:L.entry_before,after:L.entry_after,edits:L.entry_complete_literals},{before:L.reviewer_before,after:L.reviewer_after,edits:L.reviewer_complete_literals}]){
 const b=await read(pair.before),a=await read(pair.after);let v=b;for(const e of pair.edits)v=one(v,e.before,e.after);need(v===a,"entire parenthesized-expression successor");for(const e of pair.edits.slice().reverse())v=one(v,e.after,e.before);need(v===b,"whole loader inverse");
}
need(modules.core.startsWith("\n")&&typeof Function("return "+modules.core)()==="undefined"&&typeof Function("return ("+modules.core+"\n)")()==="function","actual source ASI cause and exact-expression remedy; no evidence execution");
const unique=new Map(facts.map(p=>[p.blob_sha,p]));
return{schema:"heptatorch.power-complete-evidence-reader.source-review.v1",status:"PASS_SOURCE_INTERFACE_AND_LITERAL_DERIVATION_ONLY",checks,whole_logical_reads:facts.length,whole_unique_objects:unique.size,whole_unique_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),source_inputs:facts,program:I.program,input:D.input,entry:D.entry,derivation:D_PIN,external_admission_map:GAPS_PIN,complete_original_function_mappings:15,Owner_gzip_full_forward_and_inverse:true,all_integer_BigInt_parser_derivation:true,JS_syntax_only:true,reader_actual_entry_called:false,actual_recovered_bodies_read:0,original37_case_population_changed:false,original111_call_population_changed:false,new_protocol_or_memory_cases:false,Python_Torch_HIA_executed:false,old_closed_entries_replayed:false,native_numeric_qualification:false,CPU_source_installation_qualification:false,full_PyTorch_qualification:false,qualification_transferred_to_4397:false};
})