async function verifyTensor3908RecoveredMetadata(input,U,parseJSON,read){
 const checks=[],sources=[];function need(ok,text){checks.push({check:text,passed:!!ok});if(!ok)throw Error("Tensor3908 metadata join: "+text);}
 function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
 async function get(pin){const raw=await read(pin),id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole exact blob "+pin.blob_sha);sources.push(pin);return raw;}
 const invRaw=await get(input.inventory),inv=parseJSON(invRaw).value;
 need(inv.file_count===11&&inv.files.length===11&&inv.raw_part_bytes===675000,"all11 original inventory files");
 const old=parseJSON(await get(input.first_failure)).value,oldIO=parseJSON(await get(input.first_IO)).value;
 need(old.status==="FAIL_SINGLE_METADATA_RECEIPT_ATTEMPT"&&old.last_durable_part.complete_parts===34&&old.last_durable_part.ordinal===9,"first10/11 failure retained");
 need(oldIO.complete_events.length===262,"complete first262 IO events");
 const failed=oldIO.complete_events[261];
 need(failed.request.blob_sha==="171eeb326ca00e3dd2ad365a753fe20055051175"&&failed.request.tool==="github_fetch_blob"&&failed.status==="COMPLETE_TOOL_RESPONSE_UNAVAILABLE_BODY"&&failed.complete_tool_response.structuredContent.error_code==="UNKNOWN","complete original initial-GET failure without fabricated body");
 need(!oldIO.complete_events.some(x=>x.request.tool==="github_create_blob"&&x.request.expected_git_blob_sha===failed.request.blob_sha),"no first-attempt mutation for final436 bytes");
 const last=parseJSON(await get(input.last_result)).value;
 need(last.status==="PASS_EXACT_FINAL436_ORIGINAL_METADATA_ONLY"&&eq(last.complete_original_file,inv.files[10]),"separate final436 receipt matches the complete original inventory row");
 need(eq(last.actual_redecode_scope,{streams:1,chunks:1,raw_bytes:436,encoded_characters:352,redecoding_this_single_stream_disclosed:true,other_manifest_or_metadata_streams_decoded:0}),"exact one repeated small stream and no repeated manifest");
 const lastRaw=await get(last.complete_plain_original);need(eq(U.identity(lastRaw),inv.files[10].complete_identity),"last436 whole original text identity");
 need(eq(parseJSON(lastRaw).value,last.complete_original_context),"all seven original workflow context fields");
 let total=0,parts=0;const whole=[];
 for(let i=0;i<10;i++){
  const receipt=parseJSON(await get(input.first_whole[i])).value,f=inv.files[i];
  need(receipt.ordinal===i&&receipt.path===f.path&&eq(receipt.complete_identity,f.complete_identity)&&eq(receipt.complete_original_physical,f.current_physical),"complete original whole file and lossless physical row "+i);
  need(receipt.complete_parts.length===f.complete_parts.length&&receipt.whole_raw_SHA256_and_EOF_verified===true&&receipt.whole_original_UTF8_roundtrip_verified===true,"complete prior whole-file verification "+i);
  for(let j=0;j<f.complete_parts.length;j++){const a=receipt.complete_parts[j],b=f.complete_parts[j];
   need(a.index===j&&a.start===b.start&&a.end===b.end&&eq(a.raw_identity,b.raw_identity)&&a.base64.bytes===4*Math.ceil(b.raw_identity.bytes/3),"every exact saved rawpart interval and canonical base64 extent "+i+"/"+j);}
  if(receipt.complete_plain_original){const raw=await get(receipt.complete_plain_original);need(eq(U.identity(raw),f.complete_identity),"complete plain original file "+i);}
  else need(i===8&&f.path==="original-manifest.json"&&f.complete_parts.length===25,"only the complete25part manifest remains in original binary parts");
  total+=f.complete_identity.bytes;parts+=f.complete_parts.length;whole.push({original:f,receipt:input.first_whole[i]});
 }
 whole.push({original:inv.files[10],receipt:input.last_result});total+=436;parts++;
 need(total===inv.complete_raw_file_bytes&&total+input.inventory.bytes===16531289&&parts===35,"all11 distinct files and35 original parts including complete inventory budget");
 const manifest=parseJSON(await get(input.manifest_review)).value;
 need(manifest.status==="PASS_COMPLETE_SAVED_MANIFEST_READ_ONLY_ORIGINAL_RECEIVER_FAIL_RETAINED"&&eq(manifest.original_manifest,inv.files[8].complete_identity)&&manifest.manifest_members===44386&&manifest.physical_payload_bytes===4159221547,"complete actual saved-manifest analysis binding");
 const missing=manifest.complete_missing_required;
 need(missing.length===1&&missing[0].path==="runner-temp/hia-public-tensor-main3908-native/public-cli.json"&&missing[0].exists===false&&missing[0].complete_requested_includes.length===0,"exact absent original required path, not a size refusal");
 const copy=manifest.public_cli_existing_byte_copy_row;
 need(copy.path==="runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json"&&copy.size===563079&&copy.sha256==="8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d"&&manifest.selected_count===158&&manifest.selected_bytes===33880354&&manifest.selected_oversized.length===0,"actual preserved byte-copy carrier and original bounded population");
 const run=parseJSON(await get(input.run)).value,jobs=parseJSON(await get(input.jobs)).value,artifacts=parseJSON(await get(input.artifacts)).value;
 need(run.id===50558465958&&run.run_attempt===1&&run.head_sha==="ba964ac3f2253999718dddbaacbc9ef7a310a905"&&run.status==="completed"&&run.conclusion==="failure","complete terminal original receiver metadata");
 const job=jobs.jobs.find(j=>j.id===156003245557);need(job&&job.run_id===run.id&&job.status==="completed"&&job.conclusion==="failure","exact terminal original receiver job");
 need(job.steps.find(s=>s.number===4)?.conclusion==="failure"&&job.steps.find(s=>s.number===5)?.conclusion==="success","original selection failure plus full failure-export step success");
 const artifact=artifacts.artifacts.find(a=>a.id===17341373184);
 need(artifact&&artifact.size_in_bytes===2293429&&artifact.digest==="sha256:f627598941048dd02d6c182d4f5fbf5a70a40b102012004935cd8ae96be97075","original complete failed-receiver artifact identity");
 return {schema:"heptatorch.tensor3908.complete-recovered-metadata-join.v1",status:"PASS_COMPLETE_ELEVEN_ORIGINAL_METADATA_FILES_ONLY",
  complete_whole_file_bindings:whole,inventory:input.inventory,complete_manifest_review:input.manifest_review,
  receiver_original_conclusion:"failure",first_host_attempt_conclusion:"failure",final436_separate_attempt_conclusion:"success",
  distinct_original_files:11,distinct_original_parts:35,distinct_streams_including_inventory:36,
  total_decoder_calls_across_both_attempts:37,one436_stream_redecoded_after_initial_read_failure:true,
  complete_raw_bytes_including_inventory:16531289,original_export_encoded_characters:3138252,original_manifest_complete_identity:inv.files[8].complete_identity,
  missing_required:missing,existing_complete_copy_row:copy,all_required_payload_files_received:false,
  selected_original_file_count:158,selected_original_bytes:33880354,original_encoded_selected_payload_bytes:null,
  complete_official_steps:job.steps,complete_original_failed_artifact:artifact,complete_read_roster:sources,complete_checks:checks,checks:checks.length,
  no_zip_or_native_reexecution:true,numerical_qualification:false,window2_started:false};
}