return function verify(bundle) {
 const h=new Function(bundle.helper_source)();
 const need=(ok,label)=>{if(!ok)throw Error(label);};
 const eq=(a,b)=>h.canonical(a)===h.canonical(b);
 const parseSDK=s=>{need(!s.isError,"successful SDK");const t=s.content.filter(x=>x.type==="text");need(t.length===1,"one exact SDK text");return JSON.parse(t[0].text);};
 const pin=raw=>h.pin(raw);
 const authority=JSON.parse(bundle.authority_raw),intent=JSON.parse(bundle.intent_raw);
 need(pin(bundle.authority_raw).git_blob_sha1==="5d9d3006ce0f098d56490cdf247fdc198de6f435","actual six-field H");
 need(pin(bundle.intent_raw).git_blob_sha1==="0bb731035f66b4e7a8a5b92df43fd1cb07af572a","frozen intent");
 need(eq(authority.request,intent.request)&&pin(h.canonical(authority.request)).sha256==="8bede2cd2c63a82525c1c7c031d387e2147b30485e63413db0e968ff609ae390","entire exact request");
 const launch=JSON.parse(authority.launch_raw),terminal=JSON.parse(authority.terminal_raw);
 need(authority.schema==="heptatorch.original-H-authority.v1"&&authority.job_id==="1a273eab51e-10ced-17cc3","exact original job");
 need(launch.job.id===authority.job_id&&launch.job.launch_state==="launched"&&launch.reused===false&&launch.job.request_digest==="a77291d4b2cee17a0d44584c2bd638a3b24e9a8cbc08dbfe563e2443e9736611","unique actual FIRST");
 need(terminal.job_id===authority.job_id&&terminal.state==="succeeded"&&terminal.exit_code===0&&terminal.output_complete&&terminal.output_durable&&terminal.terminal_publication_confirmed&&!terminal.timed_out&&!terminal.cancelled,"complete actual terminal");
 need(authority.output_pages_raw.length===1,"one complete output page");
 const page=JSON.parse(authority.output_pages_raw[0]);
 for(const [name,size]of [["stdout",897],["stderr",0]]){
  const r=page[name],bytes=h.utf8(r.text);
  need(r.offset===0&&r.next_offset===size&&r.size===size&&r.eof&&bytes.length===size,"complete "+name);
  need(Array.from(bytes,x=>x.toString(16).padStart(2,"0")).join("")===r.bytes_hex,"original hex/text "+name);
  need(terminal.log_bytes[name].seen===size&&terminal.log_bytes[name].stored===size&&terminal.log_synced[name]&&!terminal.log_truncated[name]&&terminal.log_errors[name]===null,"durable "+name);
 }
 const lines=page.stdout.text.trimEnd().split("\n");need(lines.length===2,"two complete original stdout records");
 const builderLine=JSON.parse(lines[0]),ownLine=JSON.parse(lines[1]);
 const infos={},errors=[];
 for(const raw of bundle.info_call_raws){
  const row=JSON.parse(raw),sdk=row.original_sdk;
  need(row.tool==="mcp__codex_apps__h_file_info","exact readonly tool");
  if(sdk.isError){need(sdk.content[0].text.includes("failed with 255"),"preserved actual transport failure");errors.push(pin(raw));continue;}
  const inf=parseSDK(sdk);need(inf.path===row.request.path&&inf.metadata.link_count===1,"independent original info path/link");
  need(typeof inf.version==="string"&&inf.version.split(":").length===5,"raw version string");
  if(infos[row.role])need(eq(infos[row.role],inf),"repeat info stable");
  infos[row.role]=inf;
 }
 need(Object.keys(infos).length===7&&errors.length===4,"seven positive infos and four preserved SSH255 records");
 const smallCall=JSON.parse(bundle.small5_call_raw),small=parseSDK(smallCall.original_sdk);
 need(smallCall.tool==="mcp__codex_apps__h_read_multiple_files"&&small.files.length===5&&!small.atomic_snapshot,"original five-file whole read");
 const physical={};
 for(const row of small.files){
  const role=Object.keys(infos).find(k=>infos[k].path===row.path);need(role&&role!=="inventory"&&role!=="ELF","five exact roles");
  const inf=infos[role];need(row.eof&&row.version===inf.version&&row.size===inf.size&&row.sha256===inf.sha256&&pin(row.text).bytes===inf.size&&pin(row.text).sha256===inf.sha256,"complete same-version body "+role);
  physical[role]=row.text;
 }
 const chunks=[];let offset=0;
 for(const raw of bundle.inventory_page_raws){
  const row=JSON.parse(raw),p=parseSDK(row.original_sdk),bytes=h.unb64(p.data_base64);
  need(row.tool==="mcp__codex_apps__h_binary_read"&&row.request.expected_version===infos.inventory.version&&row.request.path===infos.inventory.path,"whole inventory original request");
  need(p.path===infos.inventory.path&&p.version===infos.inventory.version&&p.offset===offset&&p.size===infos.inventory.size&&p.next_offset===offset+bytes.length&&h.sha256(bytes)===p.chunk_sha256,"inventory page exact identity");
  offset=p.next_offset;need(p.eof===(offset===infos.inventory.size),"inventory EOF");chunks.push(bytes);
 }
 need(offset===81467&&chunks.length===2,"whole inventory extent");
 const joined=new Uint8Array(offset);let pos=0;for(const b of chunks){joined.set(b,pos);pos+=b.length;}
 need(h.sha256(joined)===infos.inventory.sha256,"whole inventory SHA");
 physical.inventory=h.utf8decode(joined);
 need(Object.keys(bundle.files).length===6,"six complete physical files");
 for(const [role,raw]of Object.entries(physical)){need(bundle.files[role].text===raw&&eq(bundle.files[role].pin,pin(raw)),"complete supplied body "+role);need(infos[role].mode===384&&infos[role].metadata.mode===384,"physical0600 "+role);}
 const build=JSON.parse(physical.build),report=JSON.parse(physical.report),config=JSON.parse(physical.configuration),admit=JSON.parse(physical.admission),inventory=JSON.parse(physical.inventory);
 const planned=JSON.parse(bundle.planned_inputs_raw),sourceBuild=JSON.parse(bundle.source_build_contract_raw);
 need(pin(bundle.planned_inputs_raw).git_blob_sha1==="cd4f55eea33ac51bd079d3c81a778497073d7338","root-reviewed complete274 table");
 need(pin(bundle.source_build_contract_raw).git_blob_sha1==="60cc82334215bd6a971d1901c67644c301d5a22b","original source build contract");
 need(pin(physical.controller).sha256===intent.controller.sha256&&pin(physical.configuration).sha256===intent.configuration.sha256,"actual copied controller/config unchanged");
 need(eq(report,ownLine)&&report.status==="PASS_OWN_TYPED_VJP1555_COLD_BUILD_ONLY"&&report.build_sha256===pin(physical.build).sha256&&report.configuration_sha256===pin(physical.configuration).sha256,"whole physical report exactly original stdout");
 need(build.status===builderLine.status&&build.source_sha256===builderLine.source_sha256&&build.functions===builderLine.functions&&build.units_planned===builderLine.units_planned&&build.native_sha256===builderLine.native_sha256&&build.runtime_qualified===builderLine.runtime_qualified,"original builder stdout all six fields");
 need(build.source_sha256===config.candidate.sha256&&build.source_sha256==="44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"&&config.candidate.bytes===5095294&&build.functions===1555&&build.complete_core_bodies_matched===1555,"exact own1555 source");
 need(build.units_planned===30&&build.units.length===30&&build.processes.length===31&&report.units===30&&report.tool_processes===31,"actual30 objects31 tool processes");
 need(!build.objects_reused&&!build.result_executable_executed&&!build.runtime_qualified&&!build.torch_executed&&!build.historical_runtime_executed&&!build.full_pytorch_rewrite_complete&&build.all_inputs_unchanged,"build-only scope");
 need(report.objects_reused===false&&report.Tensor_executed===false&&report.Torch_executed===false&&report.full_upstream_contract_qualified===false,"no numeric qualification transferred");
 need(eq(build.limits,sourceBuild.limits)&&sourceBuild.own_fresh_object_count===30&&sourceBuild.own_tool_processes===31,"original resource limits");
 const names=sourceBuild.expected_manifest.units.map(u=>u.name);
 need(eq(build.units.map(u=>u.name),names)&&eq(build.processes.slice(0,30).map(p=>p.name),names)&&new Set(names).size===30,"whole manifest/order/object/process bijection");
 need(eq(Object.keys(build.module_dependencies).sort(),[...names].sort()),"all original dependency nodes");
 for(let i=0;i<30;i++){
  const unit=build.units[i],process=build.processes[i],original=sourceBuild.expected_manifest.units[i];
  need(unit.source_sha256===original.sha256&&process.input_sha256===unit.source_sha256,"unit source identity");
  need(unit.compiler_exit===0&&unit.compiler_stderr_bytes===0&&unit.object_bytes===process.stdout_bytes&&unit.object_sha256===process.stdout_sha256,"whole compiled object/process output");
  need(unit.object_bytes>0&&unit.object_bytes<=build.limits.object_bytes&&unit.functions<=build.limits.functions&&unit.blocks<=build.limits.blocks&&unit.instructions<=build.limits.instructions,"each original per-unit compiler limit");
 }
 for(const p of build.processes){need(p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.stderr_bytes===0&&p.stderr_sha256===h.sha256(new Uint8Array())&&Number.isFinite(p.elapsed_seconds)&&p.elapsed_seconds>=0,"all original tool outcomes/EOF");}
 const link=build.processes[30];need(link.name==="link"&&build.link_exit===0&&link.stdout_sha256===build.native_sha256&&link.stdout_bytes===build.native_bytes,"actual link output");
 need(build.manifest_sha256===config.actual_SOURCE.files["partition/manifest.json"].sha256&&build.blocks===sourceBuild.expected_manifest.runtime.blocks&&build.instructions===sourceBuild.expected_manifest.runtime.instructions,"actual original partition identity");
 need(build.stack.maximum_path_bytes+build.stack.reserved_helper_and_startup_bytes===build.stack.required_stack_bytes&&build.stack.reserved_helper_and_startup_bytes===4096&&build.stack.required_stack_bytes<=build.limits.stack_bytes&&build.stack.maximum_path_bytes<=build.limits.stack_path_bytes,"complete original stack budget");
 need(infos.ELF.mode===320&&infos.ELF.metadata.mode===320&&infos.ELF.size===6479872&&infos.ELF.size===build.native_bytes&&infos.ELF.sha256===build.native_sha256&&infos.ELF.sha256===report.native_sha256&&infos.ELF.size===report.native_bytes,"independent whole ELF identity0500");
 need(build.native_bytes<=build.limits.link_bytes,"original ELF size limit");
 need(planned.rows.length===274&&planned.planned_preflight_input_count===274&&planned.planned_final_controller_input_count===276,"frozen planned denominator");
 const expected={};for(const r of planned.rows){need(!(r.path in expected),"distinct frozen input path");expected[r.path]={bytes:r.bytes,sha256:r.sha256,mode:r.mode};}
 expected[infos.build.path]={bytes:infos.build.size,sha256:infos.build.sha256,mode:infos.build.mode};
 expected[infos.ELF.path]={bytes:infos.ELF.size,sha256:infos.ELF.sha256,mode:infos.ELF.mode};
 need(eq(inventory,expected)&&Object.keys(inventory).length===276,"exact complete274 plus build/ELF all276 rows");
 need(Object.keys(build.inputs).length===36,"36 complete builder inputs");
 for(const [path,row]of Object.entries(build.inputs)){need(inventory[path]&&row.bytes===inventory[path].bytes&&row.sha256===inventory[path].sha256,"every complete builder input bound");}
 const S=config.source_directory,toolRoot=S+"/portable/HeptaTorch";
 const builderExpected=[S+"/partition/manifest.json",S+"/partition/runtime.hepta",...sourceBuild.expected_manifest.units.map(u=>S+"/partition/"+u.path),"/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler",toolRoot+"/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py",toolRoot+"/tools/stack_budget/inspect_stack.py"];
 need(eq(Object.keys(build.inputs).sort(),builderExpected.sort()),"exact whole builder36 set");
 for(const row of Object.values(config.actual_SOURCE.files)){const r=inventory[row.path];need(r&&r.bytes===row.bytes&&r.sha256===row.sha256&&r.mode===row.mode,"all exact actual SOURCE fixed inputs");}
 need(admit.source_job===config.actual_SOURCE.job_id&&admit.actual_SOURCE_units===30&&admit.actual_expected_tool_processes===31&&admit.source_sha256===build.source_sha256&&admit.controller_sha256===pin(physical.controller).sha256&&admit.configuration_sha256===pin(physical.configuration).sha256,"whole actual cold admission identity");
 need(admit.minimum_free_bytes===17179869184&&admit.free_bytes>=admit.minimum_free_bytes&&admit.no_Tensor_execution&&admit.no_native_qualification_transferred,"original minimum-free and scope gates");
 need(admit.builder_sha256===build.inputs[toolRoot+"/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py"].sha256,"original exact builder");
 const argv=["--manifest",S+"/partition/manifest.json","--source-root",S+"/partition","--compiler","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler","--linker","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker","--output",config.output_directory];
 need(eq(admit.argv,argv)&&config.output_directory===intent.planned.output_directory,"entire original builder argv");
 return {schema:"heptatorch.nativeops.typed-vjp1555-cold-complete-byte-validation.v1",status:"PASS_ORIGINAL_H_AND_SIX_COMPLETE_PHYSICAL_BODIES",job_id:authority.job_id,original_H:pin(bundle.authority_raw),original_stream_bytes:[897,0],physical_files:Object.fromEntries(Object.entries(physical).map(([k,v])=>[k,pin(v)])),physical_total_bytes:Object.values(physical).reduce((n,v)=>n+pin(v).bytes,0),positive_independent_infos:7,preserved_SSH255_infos:errors,preflight_inputs:274,final_controller_inputs:276,builder_inputs:36,objects:30,tool_processes:31,ELF:{path:infos.ELF.path,bytes:infos.ELF.size,sha256:infos.ELF.sha256,mode:infos.ELF.mode,version:infos.ELF.version},stack:build.stack,compiler_outputs_bound_through_complete_original_build_report:true,object_binary_bodies_retransported:false,ELF_binary_body_retransported:false,result_ELF_executed:false,Tensor_executed:false,Torch_executed:false,runtime_qualification:false};
};