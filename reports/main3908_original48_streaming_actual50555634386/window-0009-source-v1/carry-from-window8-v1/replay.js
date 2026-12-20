async function replayMain3908Window9CarrySource(packet,readBlobRawString){
 "use strict";
 const reads=[],checks=[];
 function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("W9 carry source replay: "+label);}
 const identityRaw=await readBlobRawString(packet.identity.blob_sha),U=new Function(identityRaw)();
 function check(raw,p,label){need(typeof raw==="string","complete string "+label);const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole identity "+label);return raw;}
 check(identityRaw,packet.identity,"identity");
 async function get(p,label){const raw=check(await readBlobRawString(p.blob_sha),p,label);reads.push({role:label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
 const program=await get(packet.program,"bindingProgram"),fixedRaw=await get(packet.input,"fixedInput"),fixed=JSON.parse(fixedRaw);
 const output=await new Function("return ("+program+");")()(fixed,readBlobRawString),actualRaw=JSON.stringify(output,null,2)+"\n";
 const expectedRaw=await get(packet.complete_result,"completeExpectedResult");need(actualRaw===expectedRaw,"complete carry result whole-byte equality");
 const templateRaw=await get(packet.template,"futureInputTemplate");need(templateRaw===output.complete_bound_future_template.raw,"complete future template whole-byte equality");
 const derivation=JSON.parse(await get(packet.template_derivation,"templateDerivation")),at=derivation.character_offset;
 need(derivation.complete_before_raw.slice(at,at+derivation.before_fragment.length)===derivation.before_fragment&&derivation.complete_before_raw.slice(0,at)+derivation.after_fragment+derivation.complete_before_raw.slice(at+derivation.before_fragment.length)===templateRaw,"complete single template forward edit");
 need(templateRaw.slice(at,at+derivation.after_fragment.length)===derivation.after_fragment&&templateRaw.slice(0,at)+derivation.before_fragment+templateRaw.slice(at+derivation.after_fragment.length)===derivation.complete_before_raw,"complete single template inverse");
 const delta=JSON.parse(await get(packet.publication_delta,"publishedW8Delta"));let forward=delta.complete_original_source_raw;
 need(delta.source_edits.length===3,"only three W8 publication-binding source edits");
 for(const e of delta.source_edits){need(forward===e.input_raw&&forward.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"exact complete source beforeimage");forward=forward.slice(0,e.character_offset)+e.after+forward.slice(e.character_offset+e.before.length);need(forward===e.output_raw,"exact complete source afterimage");}
 need(forward===program&&forward===delta.complete_current_source_raw,"current complete source equals final derivation");
 for(const e of [...delta.source_edits].reverse()){need(forward===e.output_raw&&forward.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"complete reverse source afterimage");forward=forward.slice(0,e.character_offset)+e.before+forward.slice(e.character_offset+e.after.length);need(forward===e.input_raw,"complete reverse source beforeimage");}
 need(forward===delta.complete_original_source_raw,"all three source edits fully reversed");
 const e=delta.input_edit,before=delta.complete_original_input_raw,after=delta.complete_current_input_raw;
 need(before.slice(0,e.character_offset)+e.after_fragment+before.slice(e.character_offset+e.before_fragment.length)===after&&after===fixedRaw,"complete fixed-input forward edit");
 need(after.slice(0,e.character_offset)+e.before_fragment+after.slice(e.character_offset+e.after_fragment.length)===before,"complete fixed-input reverse edit");
 need(output.original_payload_reads===0&&output.original_W8_log_reads===0&&output.original_W9_log_reads===0&&output.original_payload_decodes===0&&output.actual_publications_or_START_created===0&&output.loader_or_executor_invoked===false,"metadata-only execution boundary");
 return{schema:"heptatorch.main3908.fixed1071.window9.carry-source-fresh-replay.v1",status:"PASS_COMPLETE_CARRY_METADATA_AND_SOURCE_REPLAY_W9_ACTUAL_HOLD",source_checks:output.checks,replay_checks:checks.length,complete_checks:checks,complete_result:U.identity(actualRaw),complete_future_template:output.complete_bound_future_template.blob_sha,complete_source_read_ledger:output.complete_source_read_ledger,complete_replay_read_ledger:reads,complete_W8_publication:output.complete_W8_publication,complete_W8_published_ready:output.complete_W8_published_ready_pin,complete_W8_terminal:output.complete_W8_terminal_pin,planned_work:output.planned_work,original_payload_reads:0,original_log_reads:0,actual_decoders_invoked:0,actual_START_created:false,refs_written:false};
}