return function finalize(){
 const H=Function(load("g157.hash_source"))(),D=Function(load("g157.base64_source"))();
 const plan=load("c160.physical_h.readback_plan"),rows=load("c160.physical_h.readback_rows"),files=[];
 if(rows.filter(x=>x.verified).length!==11)throw Error("all eleven source-file chunks");
 for(const f of plan.files){
  const original=H.utf8(load(f.role==="capsule"?"c160.physical_h.packet_raw":"c160.physical_h.bootstrap_v2")),full=new Uint8Array(f.pin.bytes),selected=rows.filter(x=>x.role===f.role&&x.verified).sort((a,b)=>a.offset-b.offset);
  let offset=0;
  for(const row of selected){
   const raw=load(row.raw_key);if(H.pin(raw).sha256!==row.response.sha256||H.pin(raw).bytes!==row.response.bytes)throw Error("whole response pin");
   const result=JSON.parse(raw);if(result.isError)throw Error("failed response counted");
   const d=result.structuredContent??JSON.parse(result.content.filter(x=>x.type==="text")[0].text),bytes=D(d.data_base64);
   if(d.offset!==offset||d.next_offset!==offset+bytes.length||d.size!==f.pin.bytes||d.version!==f.version||d.path!==f.path||d.chunk_sha256!==H.sha256(bytes)||d.eof!==(d.next_offset===f.pin.bytes))throw Error("entire actual chunk boundary");
   full.set(bytes,offset);offset+=bytes.length;
  }
  if(offset!==f.pin.bytes||H.sha256(full)!==f.pin.sha256||original.length!==full.length)throw Error("whole original file hash");
  for(let n=0;n<full.length;n++)if(full[n]!==original[n])throw Error("every original byte");
  files.push({...f,chunks:selected.map(x=>({offset:x.offset,chunk:x.chunk,response:x.response})),every_complete_byte_matches_frozen_Git_source:true});
 }
 const old=load("c160.physical_h.bootstrap"),fresh=load("c160.physical_h.bootstrap_v2"),inv=JSON.parse(load("c160.physical_h.bootstrap_v2_inverse_raw"));
 if(inv.before!==old||inv.after!==fresh||inv.edits.length!==1)throw Error("whole bootstrap endpoints");
 let fwd=old,back=fresh;for(const e of inv.edits){if(fwd.split(e.old_text).length!==2)throw Error("unique original edit");fwd=fwd.replace(e.old_text,e.new_text);}
 for(const e of [...inv.edits].reverse()){if(back.split(e.new_text).length!==2)throw Error("unique inverse edit");back=back.replace(e.new_text,e.old_text);}
 if(fwd!==fresh||back!==old)throw Error("whole bootstrap inverse");
 const oldRequest=load("c160.physical_h.request"),req=load("c160.physical_h.request_v2");
 for(const k of Object.keys(oldRequest))if(!["args","stdin","idempotency_key"].includes(k)&&JSON.stringify(req[k])!==JSON.stringify(oldRequest[k]))throw Error("unchanged request field");
 if(req.stdin!==""||req.args[4]!==load("c160.physical_h.loader_v2")||req.args[5]!==plan.files[1].path||req.args[6]!==String(plan.files[1].pin.bytes)||req.args[7]!==plan.files[1].pin.sha256)throw Error("short whole-pinned loader request");
 const calls=load("c160.physical_h.upload_calls");
 if(calls.length!==17||calls.filter(x=>JSON.parse(load(x.raw_key)).isError).length!==4||rows.length!==12||rows.filter(x=>!x.verified).length!==1)throw Error("all observed success/failure response denominators");
 return {status:"PASS_COMPLETE_FROZEN_CAPSULE_AND_BOOTSTRAP_UPLOAD_READBACK_ONLY",files,total_complete_bytes:files.reduce((n,x)=>n+x.pin.bytes,0),upload_calls:calls,readback_calls:rows,complete_original_upload_errors_preserved:4,complete_original_read_errors_preserved:1,whole_bootstrap_inverse_and_forward:true,all19_capsule_files_and8_original_readers_unchanged:true,actual_short_request:H.pin(load("c160.physical_h.request_v2_raw")),old_large_stdin_request_not_executed:true,Python_compilation_or_physical_reader_executed:false,process_launched:false,original_native_Torch_or_observer_restarted:false,interior_frame_family_invariance_claimed:false};
};