function verify185a5Preparation(input,helpers){
 const {h,bh}=helpers,enc=bh.utf8,sha=h.sha256;
 const need=(v,m)=>{if(!v)throw Error(m);};
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 const same=(a,b)=>canonical(a)===canonical(b),keys=(o,w,m)=>need(same(Object.keys(o).sort(),w.slice().sort()),m);
 const pin=t=>{const b=enc(t);return{bytes:b.length,sha256:sha(b),git_blob_sha1:bh.gitBlob(b)};};
 const txt=s=>s.content.filter(x=>x.type==="text").map(x=>x.text).join("\n");
 const raw=s=>{need(s&&s.isError!==true&&!s.tool_exception,"successful original SDK");return h.losslessJson(txt(s));};
 function exactInteger(v){if(typeof v==="number"){need(Number.isSafeInteger(v)&&v>=0,"safe nonnegative integer");return String(v);}keys(v,["__hepta_exact_integer_v1__"],"exact large integer token");need(/^(0|[1-9][0-9]*)$/.test(v.__hepta_exact_integer_v1__),"exact nonnegative decimal");return v.__hepta_exact_integer_v1__;}
 function version(m){keys(m,["dev","ino","size","mode","mtime_ns","ctime_ns","nlink"],"seven physical metadata fields");for(const v of Object.values(m))exactInteger(v);need(m.nlink===1,"single link");return[m.dev,m.ino,m.size,m.mtime_ns,m.ctime_ns].map(exactInteger).join(":");}
 function fileRow(r){keys(r,["bytes","sha256","mode","physical_metadata"],"whole file row");need(Number.isSafeInteger(r.bytes)&&r.bytes>=0&&/^[0-9a-f]{64}$/.test(r.sha256)&&Number.isSafeInteger(r.mode),"whole byte/mode fields");const v=version(r.physical_metadata);need(r.physical_metadata.size===r.bytes&&r.physical_metadata.mode===r.mode,"metadata matches byte/mode");return v;}
 function physicalAgainstInfo(r,f){need(fileRow(r)===f.version&&r.bytes===f.size&&r.sha256===f.sha256&&r.mode===f.mode&&f.metadata.link_count===1,"original report metadata equals independent info");}
 const decision=h.losslessJson(input.decisionText),cfg=h.losslessJson(input.configText),payload=h.losslessJson(input.payloadText),intent=h.losslessJson(input.intentText),H=h.losslessJson(input.authorityText),first=h.losslessJson(input.firstText),C=h.losslessJson(input.CResultText);
 need(pin(input.decisionText).git_blob_sha1==="aae488ca71b14ffabd601542213336ded632dc74","exact ROOT preparation authorization");
 need(pin(input.authorityText).git_blob_sha1==="0bdd20d911245c9905e9b52e46b7277e36169e96","complete original six-field H");
 need(pin(input.firstText).git_blob_sha1==="4ca01e9129a4b517531110dc6d189fabb6160330","untouched original FIRST capsule");
 need(pin(input.CResultText).git_blob_sha1==="0e88191de4b44b92f52249bf7585fa358343b799","ROOT-closed complete C verification result");
 need(pin(input.configText).sha256==="cb385e00a2defe55a1ffa9f65fe2732f1372adb37cf4b510144f41f8c10df92d","exact installation config");
 need(pin(input.payloadText).bytes===cfg.payload.bytes&&pin(input.payloadText).sha256===cfg.payload.sha256,"entire frozen 43-source payload");
 need(pin(input.controllerText).bytes===cfg.controller.bytes&&pin(input.controllerText).sha256===cfg.controller.sha256,"entire frozen preparer");
 need(pin(input.intentText).git_blob_sha1==="49bcfa1c804d33b29fbc99de8cefcd63631eb206","exact frozen intent");
 keys(H,["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"],"six original H fields");
 need(H.schema==="heptatorch.original-H-authority.v1"&&H.job_id==="1a2742fb611-10ced-185a5","one original actual job");
 need(same(H.request,decision.exact_request)&&same(H.request,intent.request)&&sha(enc(canonical(H.request)))===decision.request_canonical_sha256&&decision.request_canonical_sha256==="c5fc27de3a69d54e030e73c0b6816b703ada33afc9ec70502fa12709c4666d97","entire frozen request no changed field");
 need(same(first.original_FIRST_SDK,H.launch_raw)&&first.job_id===null,"original FIRST summary error and original SDK retained");
 const launch=raw(H.launch_raw),status=raw(H.terminal_raw);
 need(launch.reused===false&&launch.launch.ok===true&&launch.job.id===H.job_id&&launch.job.launch_state==="launched"&&launch.job.idempotency_key===H.request.idempotency_key,"unique original launched identity");
 for(const key of["args","cwd","executable","host"])need(same(launch.job[key],H.request[key]),"launch original "+key);
 need(same(launch.job.env_keys,[])&&status.job_id===H.job_id&&status.state==="succeeded"&&status.exit_code===0&&status.cancelled===false&&status.timed_out===false&&status.automatic_retry===false,"actual complete successful terminal");
 for(const key of["output_complete","output_durable","terminal_publication_confirmed"])need(status[key]===true,"durable original terminal "+key);
 need(H.output_pages_raw.length===1,"one complete actual output page");
 const page=raw(H.output_pages_raw[0]),streams={};
 need(page.job_id===H.job_id,"whole output page job");
 for(const ch of["stdout","stderr"]){
  const v=page[ch];need(typeof v.bytes_hex==="string"&&/^(?:[0-9a-f]{2})*$/.test(v.bytes_hex),"whole hex "+ch);
  const b=new Uint8Array(v.bytes_hex.length/2);for(let i=0;i<b.length;i++)b[i]=parseInt(v.bytes_hex.slice(i*2,i*2+2),16);
  need(v.offset===0&&v.next_offset===b.length&&v.size===b.length&&v.eof===true&&sha(b)===sha(enc(v.text))&&b.length===enc(v.text).length,"full lossless text and EOF "+ch);
  need(same(status.log_bytes[ch],{seen:b.length,stored:b.length})&&status.log_synced[ch]===true&&status.log_truncated[ch]===false&&status.log_errors[ch]===null,"entire terminal byte counters "+ch);
  streams[ch]=v.text;
 }
 need(enc(streams.stdout).length===3079&&streams.stderr==="","3079 and 0 original complete streams");
 const names=["report.json","preparation-inputs-before.json","preparation-inputs-after.json","prepared-source-manifest.json","source-contract.json"];
 keys(input.bodyTextMap,names,"five complete actual bodies");
 const paths=Object.fromEntries(names.map(n=>[n,(n==="source-contract.json"?cfg.paths.source:cfg.paths.output)+"/"+n]));
 const infos={},reads={},errors=[];
 need(input.records.length===17,"all17 original physical SDKs");
 for(let ordinal=0;ordinal<input.records.length;ordinal++){
  const r=input.records[ordinal];need(names.includes(r.name)&&["file_info","binary_read"].includes(r.kind)&&r.request.host==="ai395"&&r.request.path===paths[r.name],"exact bounded read domain");
  if(r.sdk.isError===true){need(!r.verification_error&&!r.parse_error&&txt(r.sdk).includes("failed with 255"),"original known SSH error preserved");errors.push({ordinal,name:r.name,kind:r.kind,original_text:txt(r.sdk)});continue;}
  need(!r.verification_error&&!r.parse_error&&!r.sdk.tool_exception,"no ignored verifier or tool error");
  const v=raw(r.sdk);
  if(r.kind==="file_info"){
   need(!infos[r.name]&&v.path===paths[r.name]&&v.mode===384&&v.metadata.mode===384&&v.metadata.link_count===1&&v.size>0&&/^[0-9a-f]{64}$/.test(v.sha256),"independent whole ordinary 0600 single-link info");
   need(typeof v.version==="string"&&/^[0-9]+:[0-9]+:[0-9]+:[0-9]+:[0-9]+$/.test(v.version),"full version string");
   infos[r.name]={...v,ordinal};
  }else (reads[r.name]??=[]).push({ordinal,request:r.request,value:v});
 }
 keys(infos,names,"all five independent infos");need(errors.length===3,"all three original SSH255 errors retained");
 const bodyPins={},pageRows=[];let totalBytes=0;
 for(const name of names){
  const info=infos[name],rows=(reads[name]||[]).sort((a,b)=>a.request.offset-b.request.offset),bytes=new Uint8Array(info.size);let offset=0;
  for(const row of rows){
   const v=row.value,b=h.b64(v.data_base64);
   need(row.request.expected_version===info.version&&row.request.limit===65536&&row.request.offset===offset&&v.offset===offset&&v.path===info.path&&v.version===info.version&&v.size===info.size,"same-version original page identity");
   need(v.next_offset===offset+b.length&&b.length===Math.min(65536,info.size-offset)&&v.eof===(v.next_offset===info.size)&&sha(b)===v.chunk_sha256,"complete page extent/hash/EOF");
   bytes.set(b,offset);pageRows.push({name,ordinal:row.ordinal,offset,bytes:b.length,sha256:v.chunk_sha256,version:v.version});offset+=b.length;
  }
  need(offset===info.size&&sha(bytes)===info.sha256&&sha(enc(input.bodyTextMap[name]))===info.sha256&&enc(input.bodyTextMap[name]).length===info.size&&h.boundedUtf8Decode(bytes)===input.bodyTextMap[name],"whole physical text from original pages "+name);
  bodyPins[name]={path:info.path,...pin(input.bodyTextMap[name]),mode:info.mode,version:info.version,link_count:info.metadata.link_count,independent_info_ordinal:info.ordinal};totalBytes+=offset;
 }
 need(pageRows.length===9&&totalBytes===326929,"all9 original pages and326929 bytes");
 const report=h.losslessJson(input.bodyTextMap["report.json"]),before=h.losslessJson(input.bodyTextMap["preparation-inputs-before.json"]),after=h.losslessJson(input.bodyTextMap["preparation-inputs-after.json"]),manifest=h.losslessJson(input.bodyTextMap["prepared-source-manifest.json"]),contract=h.losslessJson(input.bodyTextMap["source-contract.json"]);
 need(same(report,h.losslessJson(streams.stdout)),"physical JSON equals original stdout; formatting deliberately separate");
 need(input.bodyTextMap["report.json"]!==streams.stdout&&enc(input.bodyTextMap["report.json"]).length===3603,"3603 physical versus3079 stdout boundary");
 need(same(before,after)&&input.bodyTextMap["preparation-inputs-before.json"]===input.bodyTextMap["preparation-inputs-after.json"],"all290 original input metadata before/after exactly unchanged");
 keys(manifest,["schema","files"],"complete installed manifest");
 need(manifest.schema==="heptatorch.where1524.fixed60-pure-prepared-source-manifest.v1"&&manifest.files.length===43,"43 actual installed sources");
 keys(payload,["schema","files"],"whole original payload");
 const sourceNames=Object.keys(cfg.files).sort();need(sourceNames.length===43&&same(Object.keys(payload.files).sort(),sourceNames)&&same(manifest.files.map(x=>x.path),sourceNames),"exact whole source domain/order");
 let sourceBytes=0;const actualSources=[];
 for(const row of manifest.files){
  keys(row,["path","source_path","git_blob_sha1","bytes","sha256","mode","physical_metadata"],"complete installed row");
  const expected=cfg.files[row.path],f=payload.files[row.path],p=pin(f.text),physical={bytes:row.bytes,sha256:row.sha256,mode:row.mode,physical_metadata:row.physical_metadata};
  need(row.source_path===cfg.paths.source+"/"+row.path&&same({bytes:row.bytes,sha256:row.sha256,mode:row.mode},expected)&&f.mode===expected.mode&&p.bytes===expected.bytes&&p.sha256===expected.sha256&&p.git_blob_sha1===row.git_blob_sha1,"complete known source bytes/Git/mode "+row.path);
  const ver=fileRow(physical);sourceBytes+=row.bytes;actualSources.push({path:row.path,source_path:row.source_path,bytes:row.bytes,sha256:row.sha256,mode:row.mode,git_blob_sha1:row.git_blob_sha1,version:ver});
 }
 need(sourceBytes===1841600&&sourceBytes===cfg.source_bytes,"complete43 source extent");
 need(input.bodyTextMap["source-contract.json"]===payload.files["source-contract.json"].text&&contract.local_inputs&&Object.keys(contract.local_inputs).length===42,"actual unchanged noncircular source contract");
 const contractRow=manifest.files.find(x=>x.path==="source-contract.json");
 need(same(report.pure_contract,contractRow),"whole actual contract manifest row in report");
 physicalAgainstInfo({bytes:contractRow.bytes,sha256:contractRow.sha256,mode:contractRow.mode,physical_metadata:contractRow.physical_metadata},infos["source-contract.json"]);
 keys(report.output_files,["preparation-inputs-before.json","preparation-inputs-after.json","prepared-source-manifest.json"],"all three pre-report outputs");
 for(const name of Object.keys(report.output_files))physicalAgainstInfo(report.output_files[name],infos[name]);
 const expectedInputs={},insert=(path,p)=>{const row={bytes:p.bytes,sha256:p.sha256,mode:p.mode};need(!expectedInputs[path]||same(expectedInputs[path],row),"duplicate input consistency");expectedInputs[path]=row;};
 insert(cfg.paths.config,{...pin(input.configText),mode:384});insert(cfg.paths.controller,cfg.controller);insert(cfg.paths.payload,cfg.payload);insert(cfg.paths.intent,{...pin(input.intentText),mode:384});insert(cfg.python.path,cfg.python);insert(cfg.image.path,cfg.image);
 const producerManifest=h.losslessJson(payload.files["producer-source-manifest.json"].text);
 need(Array.isArray(producerManifest)&&producerManifest.length===267,"whole frozen267 producer manifest");
 for(const row of producerManifest){need(row.source_path===cfg.producer.directory+"/"+row.path,"exact producer path");insert(row.source_path,row);}
 for(const [path,p]of Object.entries(cfg.readonly_outputs))insert(path,p);
 need(Object.keys(expectedInputs).length===290&&same(Object.keys(before).sort(),Object.keys(expectedInputs).sort()),"complete290 input union no omitted or extra row");
 for(const [path,row]of Object.entries(before)){fileRow(row);need(same({bytes:row.bytes,sha256:row.sha256,mode:row.mode},expectedInputs[path]),"every290 original bytes/SHA/mode "+path);}
 for(const row of C.complete_files){need(row.path===cfg.paths[row.name]&&version(before[row.path].physical_metadata)===row.version,"original C metadata exactly unchanged "+row.name);}
 need(version(before[cfg.python.path].physical_metadata)===C.fresh_python.version,"original Python metadata exactly unchanged");
 const fixed={schema:"heptatorch.where1524.fixed60-pure-source-preparation.v1",status:"PASS_CREATE_ONLY_43_SOURCE_PREPARATION",source_directory:cfg.paths.source,pure_contract_sha256:cfg.files["source-contract.json"].sha256,source_files:43,source_bytes:1841600,parent_files:20,producer_source_files:267,unchanged_decoder_files:4,source_module_inverses:3,all_installed_python_parsed:sourceNames.filter(n=>n.endsWith(".py")),original_native_job_id:cfg.native_job_id,original_record_files:1480,complete_declared_native_files:1482,native_root_review:cfg.root_native_result,input_count:290,all_preparation_inputs_unchanged:true,source_controls_executed:false,numerical_records_replayed:false,native_executed:false,Torch_executed:false,HIA_interpreter_used:false,subprocess_executed:false};
 keys(report,[...Object.keys(fixed),"pure_contract","output_files","seconds"],"every report field accounted");
 for(const [k,v]of Object.entries(fixed))need(same(report[k],v),"exact report field "+k);
 need(typeof report.seconds==="number"&&Number.isFinite(report.seconds)&&report.seconds>=0&&report.all_installed_python_parsed.length===18,"actual AST18 and nonnegative observed time");
 return{schema:"heptatorch.where1524.fixed60-pure-preparation-lossless-verification.v1",status:"PASS_ORIGINAL_185A5_PREPARATION_AND_FIVE_PHYSICAL_BODIES_ONLY",job_id:H.job_id,exit_code:0,stdout_bytes:3079,stderr_bytes:0,original_H_pages:1,original_FIRST_summary_null_preserved:true,authoritative_job_id_origin:"original_FIRST_SDK.job.id",physical_original_sdk_records:17,original_errors_preserved:errors,successful_physical_pages:pageRows,complete_physical_files:bodyPins,whole_physical_bytes:326929,physical_report_JSON_equals_original_stdout:true,physical_report_and_stdout_bytes_not_equal:true,installed_source_files:43,installed_source_bytes:1841600,installed_sources:actualSources,installed_sources_identity_basis:"complete original prepared manifest plus preparer full-read report; frozen full bodies exact SHA/Git/mode; only source-contract body independently H-transferred",actual_Python_AST_source_files:report.all_installed_python_parsed,complete_input_files:290,complete_input_rows_unchanged:true,source_controls_executed:false,pure_records_replayed:false,native_executed:false,Torch_executed:false,HIA_interpreter_used:false,independent_SOURCE_and_pure_require_later_exact_decisions:true};
}
