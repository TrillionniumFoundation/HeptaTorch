async function replayMain3908Window9PendingSource(packet,readBlobRawString){
 const identityRaw=await readBlobRawString(packet.identity.blob_sha),U=new Function(identityRaw)();
 async function get(pin){const raw=await readBlobRawString(pin.blob_sha),id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("window9 source replay full identity");return raw;}
 if(U.identity(identityRaw).sha256!==packet.identity.sha256||U.identity(identityRaw).bytes!==packet.identity.bytes)throw Error("window9 identity source");
 const source=await get(packet.prepare),fixed=JSON.parse(await get(packet.input));
 const output=await new Function("return ("+source+");")()(fixed,readBlobRawString),raw=JSON.stringify(output,null,2)+"\n",id=U.identity(raw),storage=JSON.parse(await get(packet.storage));
 if(id.bytes!==storage.whole.bytes||id.sha256!==storage.whole.sha256)throw Error("window9 full pending source result identity");
 let expected="",bytes=0,chars=0;
 for(let i=0;i<storage.parts.length;i++){const p=storage.parts[i];if(p.index!==i||p.byte_offset!==bytes||p.character_offset!==chars)throw Error("source piece interval");const s=await get(p);expected+=s;bytes+=p.bytes;chars+=s.length;if(chars!==p.character_end)throw Error("source piece character end");}
 if(expected!==raw)throw Error("window9 full pending source result bytes");
 return{schema:"heptatorch.main3908.fixed1071.window9.source-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_RESULT_EXACT_ACTUAL_HOLD",source_checks:output.source_checks,unchanged_plan_checks:output.unchanged_plan_checks,complete_result:id,complete_source_read_ledger:output.complete_source_read_ledger,new_part_count:output.complete_plan.expected_new_part_count,prior_part_count:output.complete_plan.required_prior_part_ordinals.length,finishing_files:output.complete_plan.planned_finished_file_count,actual_W8_receipts_read:0,actual_W9_log_reads:0,payload_decodes:0,START_created:false,original12_host_sources_modified:0,refs_written:0};
}
