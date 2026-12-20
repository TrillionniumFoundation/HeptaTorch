async function inspectTensor3908SavedManifest(input, deps, readBlob) {
 const {U,UTF8,codec,parseJSON,streamingSHA256}=deps,checks=[];
 function need(ok,message){checks.push({check:message,passed:!!ok});if(!ok)throw Error(message);}
 function pin(raw,p){const x=U.identity(raw);need(x.bytes===p.bytes&&x.sha256===p.sha256,"whole blob "+p.blob_sha);}
 const rRaw=await readBlob(input.manifest_receipt);pin(rRaw,input.manifest_receipt);const r=parseJSON(rRaw).value;
 need(r.path==="original-manifest.json"&&r.ordinal===8&&r.complete_identity.bytes===16446169&&r.complete_identity.sha256==="251260fc6d8d61592c48f893a68f7bf4d17835ef9a3b52e22672253d6af0632b"&&r.complete_parts.length===25&&r.whole_raw_SHA256_and_EOF_verified===true,"complete saved25part manifest receipt");
 const bytes=new Uint8Array(16446169),hash=streamingSHA256.create(),readRoster=[];let offset=0;
 for(let begin=0;begin<25;begin+=3){
  const group=r.complete_parts.slice(begin,begin+3),results=await Promise.allSettled(group.map(p=>readBlob(p.base64)));
  for(let q=0;q<results.length;q++){const result=results[q],p=group[q];need(result.status==="fulfilled","saved part read "+p.index);pin(result.value,p.base64);
   const b=codec.decodeBase64(result.value),id=U.identity(b);
   need(id.bytes===p.raw_identity.bytes&&id.sha256===p.raw_identity.sha256,"raw part "+p.index);
   need(p.index===begin+q&&p.start===offset&&p.end===offset+b.length&&b.length===Math.min(675000,bytes.length-offset),"part EOF "+p.index);
   bytes.set(b,offset);hash.update(b);offset=p.end;readRoster.push(p.base64);}
 }
 const whole=hash.finish();need(offset===16446169&&whole.sha256===r.complete_identity.sha256,"whole manifest EOF/SHA");
 const parsed=parseJSON(UTF8.decode(bytes)),m=parsed.value;
 need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"whole lossless JSON and exact unsafe integer lexemes");
 need(m.schema==="heptatorch-evidence-archive-v1"&&m.qualification==="transport-only"&&m.members.length===44386,"original44386manifest");
 const cRaw=await readBlob(input.contract);pin(cRaw,input.contract);const c=parseJSON(cRaw).value;
 const wRaw=await readBlob(input.original_workflow);pin(wRaw,input.original_workflow);
 const copyBody='          if (output/"public-cli.json").exists():\n              raw=(output/"public-cli.json").read_bytes()\n              (records/"public-cli.json").write_bytes(raw)\n              receipt["actual_launcher_result"]=identity(raw)\n              sys.stdout.buffer.write(raw)';
 need(wRaw.includes(copyBody)&&wRaw.includes('records=temporary/"hia-public-tensor-main3908-native-launcher"')&&wRaw.includes('output=temporary/"hia-public-tensor-main3908-native"'),"exact original whole-byte copy source");
 const map=new Map();for(const row of m.members){if(map.has(row.path))throw Error("duplicate path "+row.path);map.set(row.path,row);}
 const regular=m.members.filter(x=>x.kind==="file"),physical=regular.filter(x=>!Object.hasOwn(x,"hardlink_to")),payload=physical.reduce((n,x)=>n+x.size,0);
 need(payload===c.original_regular_payload_bytes&&m.archive.sha256===c.tar_sha256,"original payload census excludes only hardlink records");
 const selected=regular.filter(r=>c.selected_prefixes.some(p=>r.path.startsWith(p))||c.selected_exact_paths.includes(r.path)).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),selectedSet=new Set(selected.map(r=>r.path));
 const required=c.required_members.map(path=>({path,exists:map.has(path),regular:map.get(path)?.kind==="file",selected:selectedSet.has(path),complete_original_row:map.get(path)||null,complete_requested_includes:m.requested_inputs.filter(p=>path===p||path.startsWith(p+"/"))}));
 const copyPath="runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json",wrongPath="runner-temp/hia-public-tensor-main3908-native/public-cli.json";
 return {schema:"heptatorch.tensor3908.saved-manifest-selection-complete-review.v1",status:"PASS_COMPLETE_SAVED_MANIFEST_READ_ONLY_ORIGINAL_RECEIVER_FAIL_RETAINED",
 original_manifest:r.complete_identity,complete_original_manifest_receipt:input.manifest_receipt,complete_saved_base64_read_roster:readRoster,complete_parse_stats:parsed.stats,
 complete_original_archive:m.archive,complete_source_roots:m.source_roots,complete_requested_inputs:m.requested_inputs,complete_missing_inputs:m.missing_inputs,
 manifest_members:m.members.length,regular_rows:regular.length,hardlink_rows:regular.length-physical.length,physical_payload_bytes:payload,
 complete_required_path_findings:required,complete_missing_required:required.filter(x=>!x.selected),complete_selected_rows:selected,
 selected_count:selected.length,selected_bytes:selected.reduce((n,x)=>n+x.size,0),
 unchanged_selected_member_limit:c.limits.maximum_selected_member_bytes,unchanged_selected_total_limit:c.limits.maximum_selected_total_bytes,
 selected_oversized:selected.filter(x=>x.size>c.limits.maximum_selected_member_bytes),
 public_cli_original_required_path:wrongPath,public_cli_original_required_row:map.get(wrongPath)||null,
 public_cli_existing_byte_copy_path:copyPath,public_cli_existing_byte_copy_row:map.get(copyPath)||null,
 complete_existing_original_carriers:regular.filter(r=>r.path.startsWith("runner-temp/hia-public-tensor-main3908-native-launcher/")||r.path.startsWith("runner-temp/hia-public-tensor-main3908-native-artifact/")||r.path.endsWith("/public-cli.json")),
 complete_original_copy_source:copyBody,original_copy_source_identity:input.original_workflow,complete_checks:checks,checks:checks.length,
 decoder_called:false,inflate_called:false,original_ZIP_read:false,original_log_decoded_again:false,
 original_metadata_decoder_failure_retained:true,missing_workflow_context436_bytes_still_not_received:true,original_application_bytes_not_received:true,numerical_qualification:false};
}