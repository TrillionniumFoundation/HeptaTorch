function reviewAdam16VerifiedContextManifest(input,U){
 "use strict";
 const rows=[],need=(v,label)=>{rows.push({label,pass:!!v});if(!v)throw Error(label);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(same(U.identity(input.complete_draft_raw),{bytes:432075,sha256:"1e0ecd71decc6529053dfefd340b0f1aa0f263b20d5263feefcaa77f6ec32f96"}),"whole fixed draft input");
 const p=JSON.parse(input.complete_draft_raw),o=p.complete_input,v=p.complete_output,paths=o.paths;
 need(p.schema==="heptatorch.adam16.verified-outer-context.complete-source-draft.v1"&&o.fixed_head==="65591efeca2b6152b5ea84494e270d3608a8f39a","exact original failing source draft");
 const changed=Object.fromEntries(v.production.map(x=>[x.path,x.raw])),old=Object.fromEntries(Object.entries(o.originals).map(([k,x])=>[paths[k],x.raw]));
 need(v.production.length===4&&v.complete_source_edits.length===12,"four production files and twelve source edits only");
 for(const [k,x]of Object.entries(o.originals))need(same(U.identity(x.raw),x.identity),"complete original source "+k);
 for(const x of v.production)need(same(U.identity(x.raw),x.identity),"complete candidate source "+x.path);
 for(const [path,raw0]of Object.entries(old)){
  let value=raw0;const edits=v.complete_source_edits.filter(x=>x.file===path);
  for(const e of edits){need(same(U.identity(value),e.complete_before_identity)&&value.indexOf(e.before)===e.offset&&value.split(e.before).length===2,"complete unique source before "+e.label);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);need(same(U.identity(value),e.complete_after_identity),"complete source after "+e.label);}
  need(value===changed[path],"whole forward source "+path);
  for(const e of [...edits].reverse()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"reverse exact span "+e.label);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
  need(value===raw0,"whole original source restored "+path);
 }
 const b=changed[paths.binding],c=changed[paths.controller],C=JSON.parse(changed[paths.contract]),oldC=JSON.parse(old[paths.contract]);
 for(const [name,x]of Object.entries(input.original_consumers)){
  need(/^[0-9a-f]{40}$/.test(x.blob)&&same(U.identity(x.raw),x.identity),"whole original unchanged consumer "+name);
  need(same(x.identity,name==="run"?C.native_producer_files[x.path]:C.files[x.path.split("/").at(-1)]),"actual current contract binds complete consumer "+name);
 }
 need(same(Object.keys(input.original_consumers).sort(),["native","run","run_native","supervisor"]),"only four necessary complete original consumers");
 const r=input.original_consumers.run_native.raw,n=input.original_consumers.native.raw,w=input.original_consumers.run.raw,s=input.original_consumers.supervisor.raw;
 function order(text,parts,label){let at=-1;for(const part of parts){const next=text.indexOf(part,at+1);need(next>at,label+" :: "+part);at=next;}}
 function def(text,name){const a=text.indexOf("def "+name+"(");need(a>=0,"whole function exists "+name);const z=text.indexOf("\ndef ",a+4);return text.slice(a,z<0?text.length:z);}
 const ctx=def(w,"workflow_context");
 need(ctx.includes('values = {key: os.environ[key] for key in keys if key in os.environ}')&&ctx.includes("return values"),"original context returns only present environment fields");
 for(const key of ["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"])need(ctx.includes('"'+key+'"'),"original official context field "+key);
 need(s.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}"),"complete original supervisor passes only the fixed three environment fields");
 need(!b.includes("os.environ[")&&!c.includes("os.environ["),"bridge does not inject workflow environment");
 order(c,['native_binding_pending=True','binding=B.verify(gate,producer,config)','config.update(native=binding["native"],native_binding_pending=False,','outer_workflow_context=binding["actual_workflow_context"]','production=dict(resource_report=binding["current_run"],paired_report=binding["current_cold"]))','write(source/"native/production-binding.json",encoded(config))','native_files={','write(source/"native/native-source-manifest.json",encoded(native_manifest))','source_files={','write(source/"source-manifest.json",encoded(manifest))','command(side+"/native16",argv'],'outer actual verification precedes complete config/manifests and launch');
 need(c.includes('json.dumps(value,sort_keys=True,indent=2,allow_nan=False)')&&c.includes('need(C.read(path)[0]==raw,"full generated source/config readback")'),"generated full config bytes are stable and completely read back");
 need(c.includes('for path in sorted((source/"native").rglob("*")) if path.is_file()')&&c.includes('for path in sorted(source.rglob("*")) if path.is_file()'),"both source manifests contain the actual generated config");
 need(c.includes('"--manifest-sha256",C.identity(encoded(native_manifest))["sha256"]')&&c.includes('"--manifest-sha256",C.identity(encoded(manifest))["sha256"]'),"both original CLIs bind complete actual manifest bytes");
 order(r,["manifest_raw=admit(HERE/'native-source-manifest.json')","need(pin(manifest_raw)['sha256']==a.manifest_sha256","for name,want in manifest['files'].items():admit(HERE/name,want)","argv=[sys.executable,'-I','-S','-B',str(HERE/'native.py')","terminal=P.execute(argv"],"original wrapper pins every complete source/config before child");
 need(r.includes("for path,want in inputs.items():need(pin(read(path))==want,'all full public observer inputs unchanged')"),"original wrapper checks all complete files again after child");
 order(n,["config_raw=admit(HERE/'production-binding.json');config=json.loads(config_raw)","config['native_binding_pending'] is False","production,production_pin=A.admit","resource_raw=admit(a.build_output/'run.json',config['production']['resource_report'])","pair_raw=admit(a.build_output/'cold/result.json',config['production']['paired_report'])","for index,spec in enumerate(plan['cases']):"],"original observer full admission occurs before native case loop");
 need(n.includes("for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')"),"original observer rechecks complete production/config bytes");
 order(b,['registry_raw=inputs.read(build_root/"run.json")','current_context=run.workflow_context()','if config["native_binding_pending"] is False:','pin(registry_raw)==config["production"]["resource_report"]','pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"]','outer_context=config["outer_workflow_context"]','not current_context or current_context==outer_context','current_context=outer_context','need(type(current_context) is dict and set(current_context)=={','and registry["source"]==SOURCE and registry["context"]==current_context'],'inner context bridge follows full actual report identity equality');
 need(b.includes('all(type(value) is str and value for value in current_context.values())')&&b.includes('current_context["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch"'),"all seven context fields remain nonempty exact strings for the fixed repository");
 need(b.includes('need(config.get("native") is not None')&&b.includes('need(config["native"]==actual["native"],"entire actual image bound before observations")'),"current actual native image required before and after the unchanged cold checks");
 order(b,['tuple(row["phase"] for row in registry["phases"])==run.NORMAL','actual=obj(build_root/"cold/result.json")','len(actual["supervised_processes"])==4','len(comparisons)==130','facts=inputs.finish()','actual_workflow_context=current_context,'],'all seven phases, four cold processes and130 files still precede returned context');
 need(c.includes('need(B.verify(gate,producer,config)==binding,"complete current cold bytes/custody unchanged through all application observations")'),"complete outer binding checked again after application observations");
 need(c.split("outer_workflow_context=").length===2&&b.split('config["outer_workflow_context"]').length===2,"one explicit manifest transfer and one inner consumer");
 for(const name of ["need","pin","common_module","admit"])need(def(b,name)===def(old[paths.binding],name),"whole unchanged reader helper "+name);
 const restored=JSON.parse(JSON.stringify(C));for(const key of ["build_admission.py","controller.py"])restored.files[key]=oldC.files[key];need(same(restored,oldC),"all other complete contract values preserved");
 for(const key of ["original_resource_limits","current_controller_outer_phase_timeout_seconds","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","fixed_reference","fixed_case_source","comparison","planned_per_image","planned_images","planned_native_case_processes","native_producer_files","staged_source_map"])need(same(C[key],oldC[key]),"unchanged original source population/budget "+key);
 need(v.source_review_scope.CPython_executed_here===false&&v.source_review_scope.native_executed_here===false&&v.source_review_scope.corrected_application_qualified===false,"source-only draft boundaries preserved");
 return{schema:"heptatorch.adam16.verified-context.independent-manifest-interface-peer.v1",status:"PASS_FINITE_SOURCE_CONTEXT_AND_MANIFEST_INTERFACE_ONLY",checks:rows.length,complete_checks:rows,complete_original_consumers:Object.fromEntries(Object.entries(input.original_consumers).map(([k,x])=>[k,{path:x.path,blob:x.blob,identity:x.identity}])),complete_candidate_sources:v.production.map(x=>({path:x.path,identity:x.identity})),confirmed_source_defects:[],original_draft_case_count_not_used_as_actual_evidence:true,complete_original_run_cold_identity_required_before_transported_context:true,manifest_pinned_config_and_final_full_source_checks_preserved:true,original_environment_budget_and_numeric_logic_unchanged:true,original_failure_not_reclassified:true,Python_executed:false,native_executed:false,Torch_executed:false,actual_corrected_execution_pending:true,qualification:"SOURCE_ONLY"};
}
