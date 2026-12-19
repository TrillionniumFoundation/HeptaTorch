async function replayMain3908StoredMetadata(packet, readBlob) {
 const identityRaw=await readBlob(packet.identity.blob_sha);
 const U=new Function(identityRaw)();
 function need(ok,reason){checks++;if(!ok)throw Error("stored3908metadata: "+reason);}
 let checks=0; const readbacks=[], cache=new Map();
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 async function whole(pin,label){need(pin&&typeof pin.blob_sha==="string","complete locator "+label);let raw=cache.get(pin.blob_sha);if(raw===undefined){raw=await readBlob(pin.blob_sha);cache.set(pin.blob_sha,raw);}need(typeof raw==="string"&&eq(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole source/data identity "+label);readbacks.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;}
 need(eq(U.identity(identityRaw),{bytes:packet.identity.bytes,sha256:packet.identity.sha256}),"whole identity helper");
 const codec=new Function(await whole(packet.codec,"codec"))();
 const UTF8=new Function(await whole(packet.utf8,"UTF8")+";return createStrictUtf8();")();
 const parse=new Function(await whole(packet.lossless,"losslessJSON"))();
 const value=raw=>parse(raw).value;
 const resultRaw=await whole(packet.actual_result,"entire original actual receipt"), result=value(resultRaw);
 need(result.status==="PASS_COMPLETE_SIXTEEN_ORIGINAL_METADATA_FILES_ONLY"&&result.checks===450&&result.complete_inventory_admission.checks===134,"recorded single actual receipt, exact scope");
 need(result.complete_files.length===16&&result.native_qualification===false&&result.actual_TAR_payload_reports_received===false&&result.whole_ZIP_received_in_this_host===false&&result.native_or_Torch_reexecuted===false,"metadata-only original boundary");
 const originals={}, files=[];let parts=0,totalBytes=0;
 for(let ordinal=0;ordinal<result.complete_files.length;ordinal++){
  const row=result.complete_files[ordinal];need(row.ordinal===ordinal&&row.whole_original_byte_identity_verified===true&&row.all_original12fields_and_chunk_hashes_checked===true,"each complete recorded original file");
  const wholeRaw=await whole(row.whole_original_UTF8_blob,"original/"+row.path), entire=UTF8.encode(wholeRaw);
  need(eq({bytes:entire.length,sha256:U.digest(entire)},row.complete_original_identity),"complete original bytes "+row.path);
  let offset=0;
  for(let i=0;i<row.complete_parts.length;i++){
   const p=row.complete_parts[i],encoded=await whole(p.base64,"part/"+row.path+"/"+i),raw=codec.decodeBase64(encoded);
   need(p.index===i&&p.start===offset&&p.end===offset+raw.length&&p.end<=entire.length,"exact original part interval");
   need(eq({bytes:raw.length,sha256:U.digest(raw)},p.raw_identity),"complete stored part identity");
   need(raw.every((x,n)=>x===entire[offset+n]),"complete part equals whole original bytes");
   need(p.complete_strict_chunk_proof.complete_original_chunk_fields_verified===true&&p.complete_strict_chunk_proof.whole_compressed_and_raw_SHA256_verified===true,"strict actual transport proof retained");
   offset=p.end;parts++;
  }
  need(row.complete_parts.length>0&&offset===entire.length,"complete original EOF including empty files");
  originals[row.path]=wholeRaw;files.push({path:row.path,whole:row.whole_original_UTF8_blob,parts:row.complete_parts.length});totalBytes+=entire.length;
 }
 need(parts===19&&totalBytes+result.complete_original_inventory.bytes===2267732,"exact full sixteen-file raw/part census");
 const inventory=value(await whole(result.complete_original_inventory,"entire original transport inventory"));
 need(inventory.files.length===16&&inventory.file_count===16&&inventory.complete_raw_file_bytes===totalBytes,"actual complete inventory census");
 for(let i=0;i<files.length;i++)need(inventory.files[i].path===files[i].path&&eq(inventory.files[i].complete_identity,result.complete_files[i].complete_original_identity),"actual inventory and whole original association");
 const official={};
 for(const item of packet.official)official[item.path]=value(item.path.endsWith(".log")?JSON.stringify({raw:await whole(item,item.path)}):await whole(item,item.path));
 const run=official["official/run.json"],job=official["official/jobs.json"].jobs[0];
 need(run.id===50543842989&&run.head_sha==="fb6f9ebf474100f63eb84d85da2ce608e2e55833"&&run.run_attempt===1&&run.conclusion==="success","metadata original official run");
 need(job.id===155957469108&&job.run_id===run.id&&job.conclusion==="success"&&job.steps.length===8&&job.steps.every(s=>s.conclusion==="success"),"metadata original complete job");
 for(const leaf of ["run","jobs","artifacts","binding"])need(originals["before-"+leaf+".json"]===originals["after-"+leaf+".json"],"whole original failed-run provenance before/after "+leaf);
 const failed=value(originals["before-run.json"]),failedJobs=value(originals["before-jobs.json"]);
 need(failed.id===50541854499&&failed.head_sha==="70104e04014a1e7523b84389d7058629495dc709"&&failed.conclusion==="failure"&&failedJobs.jobs[0].id===155951286411,"original native failure preserved");
 need(eq(failedJobs.jobs[0].steps.filter(s=>s.conclusion==="failure").map(s=>s.number),[13]),"only original export step13 failed");
 const sb=value(originals["source-before.json"]),sa=value(originals["source-after.json"]);
 need(canonical(sb.complete_sources)===canonical(sa.complete_sources)&&sa.complete_source_bytes_unchanged===true,"entire source and physical before/after facts");
 const archive=value(originals["original-complete-archive.json"]),plan=value(originals["original-complete-export-plan.json"]),byName=new Map();
 for(const row of archive.complete_files){need(!byName.has(row.path),"unique whole original archive file");byName.set(row.path,row);}
 need(byName.size===3480&&archive.runtime_qualified===false&&archive.independent_every_payload_readback===true,"whole original archive metadata");
 let rawBytes=0,encodedCharacters=0,streamCount=0; const selected=[];
 for(const [ordinal,row]of plan.complete_files.entries()){
  const original=byName.get(row.path);need(original&&eq(original.identity,row.complete_identity)&&canonical(original.physical)===canonical(row.complete_original_physical),"whole plan-to-manifest original association");
  let at=0;for(const [i,p]of row.complete_parts.entries()){
   need(p.part_index===i&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"complete fixed original range");
   need(p.member==="reports/"+row.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3908-call-forwarders-complete-report-part","original exact member and role");
   at=p.end_exclusive;encodedCharacters+=p.encoded_characters;streamCount++;
  }
  need(row.complete_parts.length>0&&at===row.complete_identity.bytes&&at<=16777216,"whole report extent");
  rawBytes+=at;selected.push({ordinal,path:row.path,identity:row.complete_identity,parts:row.complete_parts.length});
 }
 need(selected.length===85&&streamCount===114&&rawBytes===33665062&&encodedCharacters===6714624&&plan.original_global_encoded_character_cap===4194304,"full original selected population and real encoded cap failure");
 return {schema:"heptatorch.main3908.stored-metadata-whole-replay.v1",status:"PASS_STORED_COMPLETE_METADATA_PARTS_AND_CUSTODY_REPLAY_ONLY",checks,complete_whole_readbacks:readbacks,complete_sixteen_files:files,complete_original_selected_plan:selected,archive_files:3480,selected_files:85,selected_parts:114,selected_raw_bytes:rawBytes,original_selected_encoded_characters_without_index:encodedCharacters,recorded_actual_transport_checks:450,recorded_inventory_checks:134,original_failed_run_preserved:true,original_ZIP_or_gzip_or_TAR_redecoded:false,original_native_or_Torch_reexecuted:false,native_qualification:false};
}