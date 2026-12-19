function reviewMain3884ExactInlineDerivation(input,U){
"use strict";const checks=[],need=(v,m)=>{checks.push({check:m,pass:!!v});if(!v)throw Error("3884 exact original inline source: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const generated=new Function("return ("+input.generator+");")()(input.generator_input,U);
need(same(generated,input.derivation),"complete current receiver generation and all source edits");
let x=generated.complete_parent;
for(const e of generated.complete_edits){need(x.slice(e.offset,e.offset+e.complete_before.length)===e.complete_before,"entire forward source interval "+e.label);x=x.slice(0,e.offset)+e.complete_after+x.slice(e.offset+e.complete_before.length);}
need(x===generated.complete_current,"all forward source bytes exact");
for(const e of generated.complete_edits.slice().reverse()){need(x.slice(e.offset,e.offset+e.complete_after.length)===e.complete_after,"entire reverse source interval "+e.label);x=x.slice(0,e.offset)+e.complete_before+x.slice(e.offset+e.complete_after.length);}
need(x===generated.complete_parent,"whole admitted original 3870 receiver restored");
for(const [k,p]of Object.entries(input.generator_input.complete_fixed_inputs))need(same(U.identity(input.complete_receiving_inputs[k]),p),"complete fixed immutable input "+k);
const source=generated.complete_current,old=generated.complete_parent;
for(const predicate of ["chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304","plan.raw_part_bytes===900000","plan.original_raw_stream_cap===1048576","plan.original_global_encoded_character_cap===4194304","plan.original_chunk_characters===16384","f.complete_identity.bytes<=16777216","declaredRaw<=67108864","p.complete_identity.bytes<=900000","encoded<=4194304","samesentinel"]){if(predicate!=="samesentinel")need(old.includes(predicate)&&source.includes(predicate),"unchanged complete receiving limit "+predicate);}
const archive=input.complete_receiving_inputs.archiveSourceRaw;
const py=/intended = (\[[\s\S]*?\])\n    for side/.exec(archive),js=/const intended=(\[[\s\S]*?\]);/.exec(source);
need(py&&js,"whole exact intended-list source intervals");
need(same(JSON.parse(py[1]),JSON.parse(js[1])),"all exact original intended paths in source order");
for(const declaration of ["RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20"])need(archive.includes(declaration),"current original exporter still declares "+declaration);
const current=JSON.parse(input.complete_receiving_inputs.nativeContractRaw),app=JSON.parse(input.complete_receiving_inputs.applicationContractRaw);
need(current.functions===3884&&current.units===63&&current.expected_application_compiler_linker_children===128&&current.native_execution_enabled===true&&app.execution_enabled===true,"exact current active production controller counts");
need(same(current.candidate,app.source)&&same(current.Owner_source,app.Owner_source),"complete independent source and Owner bindings");
need(same(current.local_inputs["archive.py"],U.identity(archive)),"actual original export code pin");
const c=input.status_correction;
need(c.complete_before.slice(c.offset,c.offset+c.before_interval.length)===c.before_interval&&c.complete_before.slice(0,c.offset)+c.after_interval+c.complete_before.slice(c.offset+c.before_interval.length)===c.complete_after,"unexecuted uppercase status draft correction full forward");
need(c.complete_after.slice(c.offset,c.offset+c.after_interval.length)===c.after_interval&&c.complete_after.slice(0,c.offset)+c.before_interval+c.complete_after.slice(c.offset+c.after_interval.length)===c.complete_before,"unexecuted uppercase status draft correction full inverse");
need(c.complete_after===input.census_correction.complete_before_generator&&input.census_correction.complete_after_generator===input.generator&&c.actual_receipt_previously_executed===false,"initial static-only draft preserved through exact later BOM-census correction");
need(!source.includes("MAIN3870")&&source.includes("COMPLETE_MAIN3884_STEP64_EVIDENCE_UPLOAD_FINALIZED"),"all whole actual status identities are current3884");

const cc=input.census_correction;let g=cc.complete_before_generator;
for(const e of cc.complete_generator_edits){need(g.slice(e.offset,e.offset+e.complete_before.length)===e.complete_before,"BOM census generator exact forward interval");g=g.slice(0,e.offset)+e.complete_after+g.slice(e.offset+e.complete_before.length);}
need(g===cc.complete_after_generator&&g===input.generator,"entire final BOM-aware census generator");
for(const e of cc.complete_generator_edits.slice().reverse()){need(g.slice(e.offset,e.offset+e.complete_after.length)===e.complete_after,"BOM census generator exact reverse interval");g=g.slice(0,e.offset)+e.complete_before+g.slice(e.offset+e.complete_after.length);}
need(g===cc.complete_before_generator,"entire prior failed-census source generator retained");
const parse=new Function(input.complete_receiving_inputs.strictJSONRaw)(),lines=input.complete_receiving_inputs.logRaw.split(/\r?\n/),chunks=[];
for(const line of lines){const m=/^\uFEFF?(\d{4}-\d\d-\d\dT[\d:.]+Z) (\{.*\})$/.exec(line);if(m){const v=parse(m[2]).value;if(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK")chunks.push(v);}}
const plan=parse(input.complete_export_plan_raw).value;
const streams=plan.complete_files.flatMap(f=>f.complete_parts).map(v=>({member:v.member,encoded:v.encoded_characters}));
const planRows=chunks.filter(v=>v.original_member==="main3884-streamed-linker-complete-export-plan.json");
streams.unshift({member:"main3884-streamed-linker-complete-export-plan.json",encoded:planRows.reduce((n,v)=>n+v.encoded.length,0)});
need(lines[2720]===cc.complete_original_line&&lines[2720].charCodeAt(0)===0xfeff&&same(U.identity(lines[2720]),cc.complete_line_identity),"whole original line2721 carries actual leading BOM");
let required=0,encoded=0;
for(const s of streams){const found=chunks.filter(v=>v.original_member===s.member),n=Math.ceil(s.encoded/16384);required+=n;encoded+=s.encoded;need(found.length===n&&found.every((v,i)=>v.chunk_index===i&&v.chunk_count===n&&v.text_offset===i*16384)&&found.reduce((m,v)=>m+v.encoded.length,0)===s.encoded,"entire actual expected original chunk population "+s.member);}
need(streams.length===92&&required===226&&chunks.length===226&&encoded===2512876,"actual92 streams/226 chunks/2512876 encoded chars from complete original plan and log");
need(cc.first_receive_saved_original_reports===0&&cc.prior_failed_receive.blob_sha==="ed8c6b9485238d17bee5d38a208aa6357829a734","original pre-save receiver count failure retained");

need(typeof new Function("return ("+source+");")()==="function","complete current receiver parses without actual receive");
return {schema:"heptatorch.main3884.actual50505218848.source-derivation-review.v1",status:"PASS_EXACT_ORIGINAL_INLINE_DERIVATION_ONLY",check_count:checks.length,complete_checks:checks,complete_parent:generated.parent,complete_current:generated.current,complete_edit_count:generated.complete_edits.length,original_limits_unchanged:true,actual_original_reports_received:false,native_or_Torch_reexecuted:false,application_full_report_qualification:false};
}