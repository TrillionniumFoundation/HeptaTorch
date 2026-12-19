function reviewAdam16OuterContextBridge(input,identity){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("Adam16 context bridge review: "+m);};
const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const result=input.generated;
need(result.production.length===4&&result.complete_source_edits.length===12,"four exact production files and twelve edits");
for(const f of result.production)need(eq(identity(f.raw),f.identity),"whole new production source "+f.path);
for(const [name,row]of Object.entries(input.originals))need(eq(identity(row.raw),row.identity),"whole original input "+name);
for(const name of ["supervisor","resource","observer","wrapper","comparator","nativeRun","wideController","wideBinding"])
 need(eq(identity(input.dependencies[name].raw),input.dependencies[name].identity),"complete original source interface "+name);
const original=input.originals.binding.raw,changed=result.production.find(x=>x.path===input.paths.binding).raw;
const begin=original.indexOf('    need(registry["status"]'),end=original.indexOf('    workflow,workflow_fact=');
const first=original.slice(begin,end),next=changed.slice(changed.indexOf('    need(registry["status"]'),changed.indexOf('    workflow,workflow_fact='));
need(next===first.replace('registry["context"]==run.workflow_context()','registry["context"]==current_context'),"complete original ten-term predicate otherwise exact");
const suffix='    workflow,workflow_fact=';
need(changed.slice(changed.indexOf(suffix)).replace('        actual_workflow_context=current_context,\n','')===original.slice(end),"all existing workflow/phase/source/cold/physical/EOF/return predicates unchanged");
const prefix=original.slice(0,original.indexOf('    registry=obj'));
need(changed.startsWith(prefix),"all original source/canonical roots/contract admission unchanged");
const exactBlock=[
'    registry_raw=inputs.read(build_root/"run.json")',
'    registry=C.decode(registry_raw)',
'    current_context=run.workflow_context()',
'    if config["native_binding_pending"] is False:',
'        need(config.get("native") is not None',
'             and pin(registry_raw)==config["production"]["resource_report"]',
'             and pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"],',
'             "complete current run and cold bytes already verified by the outer admission")',
'        outer_context=config["outer_workflow_context"]',
'        need(type(outer_context) is dict and (not current_context or current_context==outer_context),',
'             "all present process context fields equal the complete verified outer context")',
'        current_context=outer_context',
'    need(type(current_context) is dict and set(current_context)=={',
'             "GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID",',
'             "GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"}',
'         and all(type(value) is str and value for value in current_context.values())',
'         and current_context["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch",',
'         "complete exact official outer workflow context")'
].join("\n");
need(changed.includes(exactBlock),"entire bridge source block represented by the following limited guard model");
const controller=result.production.find(x=>x.path===input.paths.controller).raw;
need(controller.includes('outer_workflow_context=binding["actual_workflow_context"]')&&controller.indexOf('outer_workflow_context=binding["actual_workflow_context"]')>controller.indexOf('binding=B.verify(gate,producer,config)')&&controller.indexOf('outer_workflow_context=binding["actual_workflow_context"]')<controller.indexOf('write(source/"native/production-binding.json",encoded(config))'),"only validated complete outer return is staged before the manifest");
need(controller.includes('native_files={str(path.relative_to(source/"native")):C.identity(C.read(path)[0])')&&controller.includes('write(source/"native/native-source-manifest.json",encoded(native_manifest))'),"complete config included in original whole observer manifest");
need(input.dependencies.wrapper.raw.includes("for name,want in manifest['files'].items():admit(HERE/name,want)")&&input.dependencies.observer.raw.includes("config_raw=admit(HERE/'production-binding.json');config=json.loads(config_raw)"),"same complete staged config admitted before original observation");
need(input.dependencies.comparator.raw.includes("current_build=admission_module.verify(Path(config['gate_root']),Path(config['producer_root']),config)")&&input.dependencies.comparator.raw.includes("current_build==saved_admission"),"pure comparison still rechecks full original two-cold bindings");
const oldContract=JSON.parse(input.originals.contract.raw),newContract=JSON.parse(result.production.find(x=>x.path===input.paths.contract).raw);
for(const key of Object.keys(oldContract)){
 if(key!=="files")need(eq(oldContract[key],newContract[key]),"exact unchanged full contract field "+key);
}
for(const [name,pin]of Object.entries(oldContract.files)){
 if(!["build_admission.py","controller.py"].includes(name))need(eq(pin,newContract.files[name]),"every other full original application file "+name);
}
for(const key of ["basis-supervisor.py","basis-resource.py","native.py","run_native.py","compare.py"]){
 const depName={"basis-supervisor.py":"supervisor","basis-resource.py":"resource","native.py":"observer","run_native.py":"wrapper","compare.py":"comparator"}[key];
 need(eq(newContract.files[key],input.dependencies[depName].identity),"preserved complete transport/resource/observer source "+key);
}
const untouchedScope={case_source:newContract.fixed_case_source,reference:newContract.fixed_reference,comparison:newContract.comparison,resource_limits:newContract.original_resource_limits,phase_timeout:newContract.current_controller_outer_phase_timeout_seconds,wrapper_timeout:newContract.original_observer_outer_timeout_seconds,command_timeout:newContract.original_public_command_timeout_seconds,EOF_timeout:newContract.original_public_EOF_timeout_seconds};
const keys=["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"];
const context=input.actualContext,normal=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
need(eq(Object.keys(context).sort(),keys.slice().sort()),"actual complete context supplies the finite metadata controls");
const fixture={status:"PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY",source:newContract.source,context,failed_phases:[],earlier_failure_conclusions_changed:false,qualification:"HOLD",runtime_qualified:false,application_executed:false,Torch_executed:false,phases:normal.map(phase=>({phase}))};
const registryRaw=JSON.stringify(fixture),coldRaw=JSON.stringify({native:input.actualNative,source:newContract.source,role:"context-guard-model-only"});
const config={native_binding_pending:false,native:input.actualNative,outer_workflow_context:context,production:{resource_report:identity(registryRaw),paired_report:identity(coldRaw)}};
function guardModel(current,cfg,registryText,coldText){
 const reject=m=>{throw Error(m);};const registry=JSON.parse(registryText);
 if(cfg.native_binding_pending===false){
  if(cfg.native==null||!eq(identity(registryText),cfg.production?.resource_report)||!eq(identity(coldText),cfg.production?.paired_report))reject("full outer-verified report identities");
  const outer=cfg.outer_workflow_context;
  if(!outer||Array.isArray(outer)||typeof outer!=="object"||(Object.keys(current).length!==0&&!eq(current,outer)))reject("all present runtime context fields");
  current=outer;
 }
 if(!current||typeof current!=="object"||Array.isArray(current)||!eq(Object.keys(current).sort(),keys.slice().sort())||!Object.values(current).every(v=>typeof v==="string"&&v.length>0)||current.GITHUB_REPOSITORY!=="TrillionniumFoundation/HeptaTorch")reject("complete exact official outer context");
 const terms=[registry.status===fixture.status,eq(registry.source,newContract.source),eq(registry.context,current),eq(registry.failed_phases,[]),registry.earlier_failure_conclusions_changed===false,registry.qualification==="HOLD",registry.runtime_qualified===false,registry.application_executed===false,registry.Torch_executed===false,eq(registry.phases.map(x=>x.phase),normal)];
 if(!terms.every(Boolean))reject("original complete ten-term registry predicate");
 return current;
}
const controls=[];
function one(label,want,current,cfg=config,reg=registryRaw,cold=coldRaw){
 let accepted=false,value=null,error=null;try{value=guardModel(current,cfg,reg,cold);accepted=true;}catch(e){error=String(e);}
 need(accepted===want,"finite actual-defect guard control "+label);
 controls.push({label,expected_accept:want,actual_model_accept:accepted,returned_context:value,error,production_Python_executed:false});
}
one("outer initial admission still requires actual complete environment",true,context,{native_binding_pending:true,native:null});
one("original isolated child uses whole outer-verified config",true,{});
one("outer final reread agrees exactly with transported context",true,context);
one("isolated first admission has no verified outer context",false,{}, {native_binding_pending:true,native:null});
one("unbound child image cannot activate the bridge",false,{}, {...config,native:null});
one("missing outer context is not guessed",false,{}, {...config,outer_workflow_context:undefined});
one("empty outer context is rejected",false,{}, {...config,outer_workflow_context:{}});
one("one missing outer context key is rejected",false,{}, {...config,outer_workflow_context:Object.fromEntries(Object.entries(context).filter(([k])=>k!=="GITHUB_SHA"))});
one("one extra outer context key is rejected",false,{}, {...config,outer_workflow_context:{...context,EXTRA:"unexpected"}});
one("blank actual context value is rejected",false,{}, {...config,outer_workflow_context:{...context,GITHUB_SHA:""}});
one("partial nonempty process environment cannot fall back",false,{GITHUB_RUN_ID:context.GITHUB_RUN_ID});
one("conflicting complete process context cannot fall back",false,{...context,GITHUB_RUN_ID:"0"});
one("different full transported context fails original registry equality",false,{}, {...config,outer_workflow_context:{...context,GITHUB_RUN_ID:"0"}});
one("one changed registry byte fails whole outer run pin",false,{},config,registryRaw+" ");
one("one changed cold byte fails whole outer cold pin",false,{},config,registryRaw,coldRaw+" ");
one("wrong registry byte count fails",false,{}, {...config,production:{...config.production,resource_report:{...config.production.resource_report,bytes:config.production.resource_report.bytes+1}}});
one("wrong registry SHA fails",false,{}, {...config,production:{...config.production,resource_report:{...config.production.resource_report,sha256:"0".repeat(64)}}});
for(const [label,phases]of [["missing one normal stage",fixture.phases.slice(0,6)],["reordered two normal stages",[fixture.phases[1],fixture.phases[0],...fixture.phases.slice(2)]],["later custody cannot be admitted as seven stages",[...fixture.phases,{phase:"custody"}]]]){
 const reg=JSON.stringify({...fixture,phases});one(label,false,{}, {...config,production:{...config.production,resource_report:identity(reg)}},reg);
}
need(controls.length===20&&controls.filter(x=>x.actual_model_accept).length===3,"bounded three positive and seventeen rejection controls");
return{schema:"heptatorch.adam16.verified-outer-context.finite-source-review.v1",status:"PASS_FINITE_SOURCE_AND_GUARD_MODEL_ONLY",checks,complete_controls:controls,guard_model_fixture:{kind:"explicit incomplete metadata fixture derived from actual context; never an actual producer report",registry:fixture,registry_identity:identity(registryRaw),cold_identity:identity(coldRaw),not_usable_as_complete_cold_admission:true},all_other_original_files_unchanged:untouchedScope,CPython_executed:false,native_executed:false,Torch_executed:false,HIA_math_modified:false,original_phase_order_and_environment_unchanged:true,corrected_runtime_result:"PENDING_ACTUAL_EXECUTION"};
}