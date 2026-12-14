return function verify(input,h){
 const need=(v,m)=>{if(!v)throw new Error(m);};
 const eq=(a,b,m)=>need(h.canonical(a)===h.canonical(b),m);
 const compact=s=>{JSON.parse(s);let out="",quoted=false,escape=false;for(const ch of s){if(quoted){out+=ch;if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')quoted=false;}else if(ch==='"'){quoted=true;out+=ch;}else if(!/\s/.test(ch))out+=ch;}need(!quoted&&!escape,"complete JSON literal");return out;};
 const c=JSON.parse(input.original_contract_raw),body=input.physical;
 const readCall=input.physical_calls.find(x=>x.step==="whole-five-original-files");
 need(readCall&&!readCall.response.isError,"positive original complete read");
 const batch=JSON.parse(readCall.response.content[0].text);need(batch.files.length===5&&batch.atomic_snapshot===false,"five whole reads");
 for(const [role,x]of Object.entries(body)){
  const infoCall=input.physical_calls.find(y=>y.step===role+"-info");need(infoCall&&!infoCall.response.isError,"independent info");
  const info=JSON.parse(infoCall.response.content[0].text),file=batch.files.find(y=>y.path===x.path);
  need(file&&file.text===x.raw&&file.eof===true&&file.version===info.version&&file.size===info.size&&file.sha256===info.sha256,"whole original SDK body "+role);
  const pin=h.pin(x.raw);eq(pin,x.pin,"whole body pin");need(pin.bytes===info.size&&pin.sha256===info.sha256&&info.mode===384&&info.metadata.link_count===1,"positive physical identity");
 }
 need(body.contract.raw===input.original_contract_raw,"original unchanged contract");
 const H=JSON.parse(input.authority_raw),request=input.exact_request;
 eq(H.request,request,"whole exact request");const launch=JSON.parse(H.launch_raw),terminal=JSON.parse(H.terminal_raw);
 need(launch.job.id===H.job_id&&terminal.job_id===H.job_id&&launch.reused===false&&terminal.state==="succeeded"&&terminal.exit_code===0&&terminal.output_durable===true&&terminal.output_complete===true&&terminal.cancelled===false&&terminal.timed_out===false&&terminal.automatic_retry===false,"original complete actual SOURCE");
 need(H.output_pages_raw.length===1,"one complete original page");
 const page=JSON.parse(H.output_pages_raw[0]);for(const k of ["stdout","stderr"]){const r=page[k],raw=h.utf8(r.text);need(r.offset===0&&r.next_offset===raw.length&&r.size===raw.length&&r.eof&&Array.from(raw,b=>b.toString(16).padStart(2,"0")).join("")===r.bytes_hex&&terminal.log_bytes[k].seen===raw.length&&terminal.log_bytes[k].stored===raw.length&&terminal.log_synced[k]&&!terminal.log_truncated[k]&&terminal.log_errors[k]===null,"whole stream");}
 need(page.stderr.text===""&&h.utf8(page.stdout.text).length===2073,"original stream scope");
 need(compact(page.stdout.text)===compact(body.report.raw),"lossless complete stdout-report JSON tokens including every ns integer");
 const report=JSON.parse(body.report.raw),proof=JSON.parse(body.proof.raw),manifest=JSON.parse(body.manifest.raw),controls=JSON.parse(body.controls.raw);
 need(report.status==="PASS_REFERENCE_SOURCE_ONLY"&&controls.status==="PASS_SOURCE_ADMISSION_ONLY"&&report.source_rejections===9&&controls.rejection_count===9,"actual SOURCE and controls");
 const labels=["wrong-source-schema","wrong-upstream","lost-recipe","invented-reference-result","invented-native-result","lost-custody-check","contract-self-SHA-cycle","unbound-Oracle-activation","changed-observer-byte"];
 eq(controls.rejected,labels,"all9 original exact refusals");
 for(const k of ["HIA_executed","Torch_executed","compiler_executed","native_executed"])need(report[k]===false&&proof[k]===false,"SOURCE boundary");
 need(proof.original_HIA_model_replayed===false&&controls.original24_HIA_model_replayed===false&&controls.new_Torch_reference_executed===false&&controls.original_numerical_predicates_weakened===false,"no runtime/model execution");
 eq(report.source_contract,body.contract.pin,"contract report");eq(proof.source_contract,body.contract.pin,"contract proof");
 eq(report.source_proof,body.proof.pin,"proof report");eq(report.source_manifest,body.manifest.pin,"manifest report");eq(proof.source_manifest,body.manifest.pin,"manifest proof");
 eq(report.source_controls,body.controls.pin,"controls report");eq(proof.source_controls,body.controls.pin,"controls proof");
 const expected={};
 for(const [name,pin]of Object.entries(c.local_inputs))expected[c.paths.package+"/"+name]={path:c.paths.package+"/"+name,...pin};
 expected[c.paths.package+"/reference-contract.json"]={path:c.paths.package+"/reference-contract.json",mode:384,...body.contract.pin};
 for(const [path,pin]of Object.entries(c.external_sources)){need(!expected[path],"distinct external");expected[path]={path,...pin};}
 for(const row of input.four_C){need(!expected[row.path],"distinct C");expected[row.path]={path:row.path,...row.expected};delete expected[row.path].link_count;}
 eq(Object.keys(manifest).sort(),Object.keys(expected).sort(),"whole exact39 path set");
 need(Object.keys(expected).length===39&&report.complete_source_input_count===39&&proof.complete_source_input_count===39&&report.local_sources===24&&proof.local_sources===24&&report.external_sources===10&&proof.external_sources===10,"all original denominators");
 for(const [path,pin]of Object.entries(expected)){const row=manifest[path];for(const [key,val]of Object.entries(pin))eq(row[key],val,"complete row pin "+path+" "+key);need(row.nlink===1,"single link source");}
 eq(report.recipes,c.recipes,"original recipes");
 const recipe=input.recipe_raw;eq(h.pin(recipe),c.recipes,"whole original24 recipes");
 const strides=[...recipe.matchAll(/"strides":\[([^\]]*)\]/g)].flatMap(m=>m[1].split(",").filter(Boolean).map(x=>BigInt(x)));
 const max=strides.reduce((a,b)=>a>b?a:b,0n),literal=body.controls.raw.match(/"maximum_recipe_stride"\s*:\s*([0-9]+)/);
 need(literal&&BigInt(literal[1])===max,"full64bit recipe stride literal, never a rounded JS value");
 need(proof.all_sources_unchanged===true&&proof.whole_observer_inverse===true&&controls.origin.whole_observer_inverse===true&&controls.origin.snapshot_fields===17&&controls.origin.direct_observer_entry_closed===true,"whole observer and final source checks");
 eq(controls.origin.unchanged_functions,["need","pin","snapshot","make_tensor","images","relations","release_all","observe_one"],"all unchanged observer helpers");
 need(report.actual_reference_result===null&&report.root_SOURCE_review===null,"no future actual result");
 const version=input.original_Python_version.split(":");
 for(const [key,pos]of [["mtime_ns",3],["ctime_ns",4]]){
  const a=body.report.raw.match(new RegExp('"'+key+'"\\s*:\\s*([0-9]+)')),b=body.proof.raw.match(new RegExp('"'+key+'"\\s*:\\s*([0-9]+)'));
  need(a&&b&&a[1]===version[pos]&&b[1]===version[pos],"exact raw Python ns "+key);
 }
 return {schema:"heptatorch.nativeops.fixed24-reference-source-complete-physical-validation.v1",status:"PASS_COMPLETE_ORIGINAL_SOURCE_ONLY",job:H.job_id,stdout_bytes:2073,stderr_bytes:0,physical_files:5,physical_bytes:Object.values(body).reduce((n,x)=>n+x.pin.bytes,0),complete_actual_input_rows:39,original_package_files:25,external_sources:10,original_C_files:4,source_refusals:9,unchanged_observer_helpers:8,all17_snapshot_fields:true,maximum_recipe_stride_exact:literal[1],original_raw_ns_preserved:true,report_stdout_lossless_token_equality:true,current_independent_infos:5,physical_SOURCE_snapshots_separately_retransported:false,actual_SOURCE_gate_verified_all39_full_input_snapshots:true,Oracle_executed:false,native_executed:false};
};