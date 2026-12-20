function generateOriginal35ReceiptConsumerSources(input,U,G,T){
"use strict";
function need(v,s){if(!v)throw Error("four-source runtime bindings: "+s);}
function id(raw){return {blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const rows=[];
function begin(name){const source=input.before[name];need(source&&same(id(source.raw),source.pin),"entire before "+name);return {path:name,before:source.pin,complete_before:source.raw,complete_after:source.raw,complete_edits:[]};}
function edit(row,label,before,after){const raw=row.complete_after,at=raw.indexOf(before);need(before&&before!==after&&at>=0&&raw.indexOf(before,at+before.length)<0,"unique complete before "+label);const next=raw.slice(0,at)+after+raw.slice(at+before.length);row.complete_edits.push({label,before,after,byte_offset:T.encode(raw.slice(0,at)).length,character_offset:at,complete_input:U.identity(raw),complete_output:U.identity(next)});row.complete_after=next;}
function finish(row){let raw=row.complete_after;for(const e of row.complete_edits.slice().reverse()){need(same(U.identity(raw),e.complete_output)&&raw.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole reverse input");raw=raw.slice(0,e.character_offset)+e.before+raw.slice(e.character_offset+e.after.length);need(same(U.identity(raw),e.complete_input),"whole reverse output");}need(raw===row.complete_before,"whole original recovered");row.after=id(row.complete_after);row.whole_forward=row.whole_reverse=row.whole_second_forward=true;rows.push(row);}
const NS="tools/current_runtime/main3908_original35_execution_v1/";
const a=begin(NS+"activation.py");
edit(a,"explicitly name the reviewed source consumer layer",
'"""Verify original receipt activation, exact partial-source alignment, and fresh402 source results."""',
'"""Verify original activation, exact source-consumer and partial alignment, and fresh402 results."""');
edit(a,"insert exact complete final-consumer source layer before the original partial verifier",
'\ndef partial_source_alignment(C, repository, spec, inputs, base_result):',
input.complete_alignment_helper+'\ndef partial_source_alignment(C, repository, spec, inputs, base_result, source_alignment):');
edit(a,"bind the actual final coordinator while preserving the old partial proof",
'        C.need(inputs.bind(C.relative(repository, name), row["after"]) == after,\n               "the real current workspace contains the complete allowed afterimage")',
'        current_pin = source_alignment["coordinator_identity"] if name == COORDINATOR else row["after"]\n        current_raw = source_alignment["coordinator_raw"] if name == COORDINATOR else after\n        C.need(inputs.bind(C.relative(repository, name), current_pin) == current_raw,\n               "the actual final coordinator or unchanged partial afterimage is completely bound")');
edit(a,"final402 input map must be the explicitly derived source successor",
'    C.need(current == expected and proof["manifest_alignment"] == metadata\n           and spec["active402_package_inputs"] == current["package_files"]\n           and spec["fixed402_original_inputs"] == current["original_files"]',
'    C.need(current == expected and proof["manifest_alignment"] == metadata\n           and spec["active402_package_inputs"] == source_alignment["coordinator"]["package_files"]\n           and spec["fixed402_original_inputs"] == current["original_files"]');
edit(a,"admit the complete source correction before either historical alignment is used",
'    alignment = partial_source_alignment(C, repository, spec, inputs, result)',
'    source_alignment = final_composition_consumer_alignment(C, repository, spec, inputs, result)\n    alignment = partial_source_alignment(C, repository, spec, inputs, result, source_alignment)\n    C.need(alignment["coordinator_identity"] == source_alignment["complete_proof"]["parent_active_coordinator"],\n           "exact original partial afterimage is the new source-consumer beforeimage")');
edit(a,"current Generator and coordinator read the new whole afterimages",
'        current_pin = alignment["coordinator_identity"] if row["path"] == COORDINATOR else row["after"]\n        current_raw = alignment["coordinator_raw"] if row["path"] == COORDINATOR else after',
'        current_pin = (source_alignment["rows"][row["path"]]["after"]\n                       if row["path"] in (GENERATOR, COORDINATOR) else row["after"])\n        current_raw = (source_alignment["rows"][row["path"]]["complete_after"].encode("ascii")\n                       if row["path"] in (GENERATOR, COORDINATOR) else after)');
edit(a,"state the exact unchanged F64 and current source checks",
'"actual final coordinator or unchanged Generator/F64 equals its complete reviewed source"',
'"actual final Generator/coordinator or unchanged F64 equals its complete reviewed source"');
edit(a,"return the final manifest for the mandatory fresh402 checker",
'            "active_coordinator":alignment["coordinator"], "active_Generator":new_generator,\n            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),\n            "active_Generator_raw":rows[GENERATOR]["complete_after"].encode("ascii"),\n            "active_coordinator_identity":alignment["coordinator_identity"],\n            "complete_source_alignment":alignment["complete_proof"]}',
'            "active_coordinator":source_alignment["coordinator"], "active_Generator":source_alignment["Generator"],\n            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),\n            "active_Generator_raw":source_alignment["Generator_raw"],\n            "active_coordinator_identity":source_alignment["coordinator_identity"],\n            "complete_source_alignment":alignment["complete_proof"],\n            "complete_receipt_consumer_alignment":source_alignment["complete_proof"]}');
edit(a,"insert only the necessary concrete producer boundary controls",
'\ndef admit_fresh_active402(C, repository, path, active, inputs):',
input.complete_composition_controls+'\ndef admit_fresh_active402(C, repository, path, active, inputs):');
finish(a);
const c=begin(NS+"check_source.py");
edit(c,"require the real source-control API",
'                         "F64_complete_proof_controls":["C","repository","active","inputs"]},',
'                         "F64_complete_proof_controls":["C","repository","active","inputs"],\n                         "Generator_composition_controls":["C","repository","active","inputs"]},');
edit(c,"pending actual activation cannot execute source controls",
'        boundary = {"status":"HOLD_COMPLETE_ACTIVATION_REQUIRED",\n                    "actual_current_F64_control_executed":False}',
'        boundary = {"status":"HOLD_COMPLETE_ACTIVATION_REQUIRED",\n                    "actual_current_F64_control_executed":False}\n        composition_boundary = {"status":"HOLD_COMPLETE_ACTIVATION_REQUIRED",\n                                "actual_Generator_source_control_executed":False}');
edit(c,"execute the exact current source block on complete saved producer reports",
'        boundary = modules["activation.py"].F64_complete_proof_controls(C,repository,active,inputs)',
'        boundary = modules["activation.py"].F64_complete_proof_controls(C,repository,active,inputs)\n        composition_boundary = modules["activation.py"].Generator_composition_controls(\n            C,repository,active,inputs)');
edit(c,"retain the complete concrete producer boundary result",
'            "complete_F64_proof_boundary_controls":boundary,"audit_counts":counts,',
'            "complete_F64_proof_boundary_controls":boundary,\n            "complete_Generator_composition_controls":composition_boundary,"audit_counts":counts,');
finish(c);
const r=begin(NS+"run.py");
edit(r,"mandatory exact final-composition controls precede receipt and native phases",
'           and source["audit_counts"] == {"process_starts":0,"Torch_imports":0,\n                                           "network_connections":0,"FFI_calls":0},',
'           and source["complete_Generator_composition_controls"]["status"] ==\n             "PASS_EXACT_FINAL_COMPOSITION_SOURCE_BOUNDARY_ONLY"\n           and source["complete_Generator_composition_controls"]["negative_control_count"] == 12\n           and source["complete_Generator_composition_controls"]["actual_consumer_identity"] ==\n             {key:spec["active402_package_inputs"][GEN + "/common.py"][key]\n              for key in ("bytes", "sha256")}\n           and source["audit_counts"] == {"process_starts":0,"Torch_imports":0,\n                                           "network_connections":0,"FFI_calls":0},');
finish(r);
const previous=input.before[NS+"activation.py"].raw;
function defBody(raw,name){const start=raw.indexOf("\ndef "+name+"(");need(start>=0,"old definition "+name);const next=raw.indexOf("\ndef ",start+1);return raw.slice(start,next<0?raw.length:next);}
for(const name of ["F64_complete_proof_controls","admit_fresh_active402"])need(defBody(previous,name)===defBody(a.complete_after,name),"full original source/numeric gate unchanged "+name);
const beforeRun=input.before[NS+"run.py"].raw;
const names=[...beforeRun.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(x=>x[1]);
for(const name of names.filter(x=>x!=="receipts"))need(defBody(beforeRun,name)===defBody(r.complete_after,name),"entire original phase/helper unchanged "+name);
return {schema:"heptatorch.original35.final-composition-runtime-source-layer.v1",status:"SOURCE_ONLY_REQUIRES_ACTUAL_CPYTHON_AND_NATIVE",
complete_derivations:rows,complete_after_pins:Object.fromEntries(rows.map(x=>[x.path,x.after])),
complete_unchanged_run_definitions:names.filter(x=>x!=="receipts"),complete_F64_and_fresh402_functions_unchanged:true,
old_source_receipts_and_activation_proofs_modified:false,native_or_Torch_executed:false,refs_written:false};
}