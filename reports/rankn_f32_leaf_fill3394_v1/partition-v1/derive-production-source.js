function current3394PipelineBase(input) {
 const id=new Function(input.identityCode)().identity;
 const need=(ok,m)=>{if(!ok)throw Error("3394 base: "+m);};
 const oldNS="tools/current_runtime/current_f32_opcode69_partition3393_v1";
 const ns="tools/current_runtime/rankn_f32_leaf_fill_partition3394_v1",component="tools/current_runtime/rankn_f32_leaf_fill_v1";
 const plan=JSON.parse(input.planRaw),old=input.originalConfig,files={};
 need(plan.complete_function_count===3394&&plan.units_planned===62&&plan.original_contiguous_grouping.units===65,"complete actual plan");
 need(JSON.stringify(plan.unchanged_original_builder_limits)===JSON.stringify(old.original_limits),"all original budget values");
 for(const name of ["partition_portable.py","build_portable.py","original_partition_portable.py","partition-derivation.json"])files[ns+"/"+name]=input.originalFiles[oldNS+"/"+name];
 files[ns+"/complete-plan.json"]=input.planRaw;files[ns+"/plan.js"]=input.planCode;
 const names=["compose.py","candidate.hepta","wrappers.hepta","contract.json","README.md"];
 need(Object.keys(input.componentFiles).length===5&&names.every(n=>typeof input.componentFiles[component+"/"+n]==="string"),"exact5 component files");
 need(input.componentFiles[component+"/candidate.hepta"]===input.completeComponent.helper&&input.componentFiles[component+"/wrappers.hepta"]===Object.values(input.completeComponent.wrappers).join(""),"literal unchanged HIA");
 const part=rows=>rows.map(({path,bytes,sha256})=>({path,bytes,sha256}));
 const cfg={namespace:ns,component,parent:{bytes:11123221,sha256:"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"},candidate:plan.source,parent_parts:part(input.parentParts),candidate_parts:part(input.candidateParts),new_component_files:Object.entries(files).map(([path,raw])=>({path,...id(raw)})),existing_inputs:[...names.map(n=>({path:component+"/"+n,...id(input.componentFiles[component+"/"+n])})),...old.existing_inputs.slice(3)],original_limits:old.original_limits,original_old_units:65,expected_new_units:62,prefix:plan.prefix,profile:plan.manifest.name,changed_functions:["ranknf64prefix_previous_u1524_rankn_fill_lookup","ranknf64prefix_previous_u1524_rankn_fill_admit"],added_functions:["ranknf32fill3394_candidate"],strict_affected:input.strictAffected,exact_call_bridge:input.exactCallBridge,protected_functions:input.protectedFunctions};
 for (const row of input.componentDependencies) { const found=cfg.existing_inputs.find(x=>x.path===row.path); if(found) need(JSON.stringify(found)===JSON.stringify(row),"same complete component dependency"); else cfg.existing_inputs.push(row); }
 const rows=[...cfg.parent_parts,...cfg.candidate_parts,...cfg.new_component_files,...cfg.existing_inputs];cfg.fixed_input_count=rows.length;
 need(rows.length===input.expectedFixedCount&&new Set(rows.map(x=>x.path)).size===input.expectedFixedCount,"exact complete unique input paths");
 const cp=input.originalFiles[oldNS+"/check.py"],matches=[...cp.matchAll(/^def (\w+)\(/gm)],defs={};
 for(let i=0;i<matches.length;i++)defs[matches[i][1]]=cp.slice(matches[i].index,matches[i+1]?.index??cp.length);
 const configLine=/^CONFIG = json.loads\(r'''[\s\S]*?'''\)$/m.exec(cp);
 need(configLine&&JSON.stringify(JSON.parse(configLine[0].slice("CONFIG = json.loads(r'''".length,-4)))===JSON.stringify(old),"whole original config");
 return {oldNS,ns,component,plan,files,cfg,cp,defs,configLine:configLine[0]};
}

function current3394Workflow(input, state, checker) {
 const id=new Function(input.identityCode)().identity,need=(ok,m)=>{if(!ok)throw Error("3394 WF: "+m);};
 const oldPath=".github/workflows/hia-current-f32-opcode69-source3393.yml",newPath=".github/workflows/hia-rankn-f32-leaf-fill-source3394.yml";
 const wf=JSON.parse(input.originalFiles[oldPath]),steps=wf.jobs.source.steps,cfg=state.cfg;
 const parentDir=cfg.parent_parts[0].path.slice(0,cfg.parent_parts[0].path.lastIndexOf("/")),candidateDir=cfg.candidate_parts[0].path.slice(0,cfg.candidate_parts[0].path.lastIndexOf("/"));
 need(steps.length===5&&wf.jobs.source["timeout-minutes"]===45&&wf.jobs.source["runs-on"]==="ubuntu-24.04","original5 steps and budget");
 need(cfg.parent_parts.every(x=>x.path.startsWith(parentDir+"/"))&&cfg.candidate_parts.every(x=>x.path.startsWith(candidateDir+"/")),"two exact literal directories");
 wf.name="Validate complete3394 F32 leaf-fill composition and original-budget62-unit partition";
 wf.on.push.paths=[newPath,state.ns+"/**",state.component+"/**",candidateDir+"/aggregate.part-*.hepta"];
 steps[0].name="Checkout exact3394 component and all complete source dependencies";
 steps[0].with["sparse-checkout"]=[state.ns,state.component,parentDir,candidateDir,...cfg.existing_inputs.filter(x=>!x.path.startsWith(state.component+"/")).map(x=>x.path)].join("\n");
 const pinBefore=JSON.stringify(id(state.cp)),pinAfter=JSON.stringify(id(checker));
 need(steps[1].run.split(pinBefore).length===2,"old complete checker pin");
 steps[1].run=steps[1].run.replace(state.oldNS+"/check.py",state.ns+"/check.py").replace(pinBefore,pinAfter).replace("PASS_WHOLE_CURRENT3393_CHECKER_PIN_AND_PYTHON_COMPILE","PASS_WHOLE_CURRENT3394_CHECKER_PIN_AND_PYTHON_COMPILE");
 steps[2].env.SOURCE_OUTPUT="${{ runner.temp }}/hia-current3394-python-source";
 steps[2].run=steps[2].run.replace(state.oldNS+"/check.py",state.ns+"/check.py");
 steps[3].with.name=steps[3].with.name.replace("3393","3394");steps[3].with.path=steps[3].with.path.replace("3393","3394");
 steps[4].run=steps[4].run.replace("CURRENT3393_SOURCE_ARTIFACT_IDENTITY","CURRENT3394_SOURCE_ARTIFACT_IDENTITY");
 need(steps[0].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[3].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"&&JSON.stringify(wf.permissions)==='{"contents":"read"}',"all original action pins and permissions");
 return {path:newPath,content:JSON.stringify(wf,null,2)+"\n"};
}

function generateSource3394(input) {
 const id=new Function(input.identityCode)().identity,derive=new Function(input.derivationEngine)(),need=(ok,m)=>{if(!ok)throw Error("3394 generation: "+m);};
 const s=current3394PipelineBase(input),run=derive(s.defs.run,input.runEditSpecs,id);
 const exporter=s.defs.emit_complete_reports.split("3393").join("3394");
 const edits=[
 ['"""Execute exact3393 composition and whole-runtime source partition."""','"""Execute exact3394 leaf-fill composition and whole-runtime source partition."""',1,"specific source task docstring"],
 ['ADDED = "owner69_f32_strided_view"','ADDED = "ranknf32fill3394_candidate"',1,"actual new helper"],
 [input.selectEdit.before,input.selectEdit.after,1,"strict u64 select; all old remaining typed branches stay literal"],
 [s.defs.exact_call_bridge,input.exactBridgeCode,1,"both complete original wrapper call ABIs"],
 [s.defs.run,run.current_text,1,"actual3394 whole source runner"],
 [s.defs.emit_complete_reports,exporter,1,"exact current3394 complete source stream roles"],
 [s.configLine,"CONFIG = json.loads(r'''"+JSON.stringify(s.cfg)+"''')",1,"entire fixed inputs and source scope"]
 ];
 const checker=derive(s.cp,edits,id);s.files[s.ns+"/check.py"]=checker.current_text;
 const wf=current3394Workflow(input,s,checker.current_text);s.files[wf.path]=wf.content;
 const oldWF=input.originalFiles[".github/workflows/hia-current-f32-opcode69-source3393.yml"];
 const wfEdit=derive(oldWF,[[oldWF,wf.content,1,"whole5-step workflow exact3394 checker and full dependencies"]],id);
 need(input.readmeTemplate.split("{{FIXED_INPUTS}}").length===2,"one README fixed-input placeholder");
 s.files[s.ns+"/README.md"]=input.readmeTemplate.replace("{{FIXED_INPUTS}}",String(s.cfg.fixed_input_count));
 const helperNames=["need","pin","physical","whole","unique","document","encode","write","invoke","original_module","parameters","main"];
 const unchanged=helperNames.map(name=>{need(checker.current_text.includes(s.defs[name]),"whole original helper "+name);return{name,...id(s.defs[name])};});
 const inverseBody=s.defs.check_inverse.split("\nidentity = pin")[0];
 need(checker.current_text.includes(inverseBody),"whole original partition inverse checker");unchanged.push({name:"check_inverse",...id(inverseBody)});
 return {files:s.files,config:s.cfg,check_derivation:checker,run_derivation:run,workflow_derivation:wfEdit,unchanged_helpers:unchanged,scope:{Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false}};
}
