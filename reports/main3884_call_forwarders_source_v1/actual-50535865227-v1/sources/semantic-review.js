function reviewActual3908SourceReports(I, rawReports, fixedRaw, officialRaw, roster, transport, U, parseJSON) {
  let checks=0;const groups={},functionRows=[],unitRows=[];
  const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
  const need=(v,label,group="general")=>{checks++;groups[group]=(groups[group]||0)+1;if(!v)throw Object.assign(Error("actual3908 source semantic: "+label),{check:checks,group});};
  const same=(a,b,label,group)=>need(canon(a)===canon(b),label,group);
  const pick=(o,ks)=>Object.fromEntries(ks.map(k=>[k,o[k]]));
  const parsed={},reportPins={},basis={};
  same(Object.keys(rawReports).sort(),I.complete_report_names.slice().sort(),"entire17 raw report population","reports");
  for(const row of roster.complete_original_files) {
    const raw=rawReports[row.path];need(typeof raw==="string","entire raw "+row.path,"reports");
    same(U.identity(raw),row.identity,"whole identity "+row.path,"reports");
    const pr=parseJSON(raw);need(pr.stats.complete_parse&&pr.stats.duplicate_keys_rejected,"strict complete original JSON "+row.path,"reports");
    parsed[row.path]=pr.value;reportPins[row.path]=row.identity;
    const tr=transport.complete_files.find(x=>x.path===row.path);
    need(!!tr,"unique transport report "+row.path,"reports");
    same(tr.identity,row.identity,"transport whole identity "+row.path,"reports");
    same(tr.physical,row.complete_original_physical,"original physical row "+row.path,"reports");
    same(pr.stats,row.complete_parse_stats,"full original parser census "+row.path,"reports");
    let pos=0;
    row.complete_parts.forEach((piece,n)=>{
      need(piece.index===n&&piece.start===pos&&piece.end-piece.start===piece.identity.bytes&&piece.identity.bytes>0&&piece.identity.bytes<=900000,"contiguous bounded raw part "+row.path+"/"+n,"reports");
      same(U.identity(raw.slice(piece.start,piece.end)),piece.identity,"exact ASCII original part "+row.path+"/"+n,"reports");
      same(piece.identity,pick(piece.storage,["bytes","sha256"]),"storage identity "+row.path+"/"+n,"reports");
      need(/^[\x00-\x7f]*$/.test(raw.slice(piece.start,piece.end)),"original ASCII byte/character positions "+row.path+"/"+n,"reports");
      pos=piece.end;
    });
    need(pos===row.identity.bytes,"whole report covered "+row.path,"reports");
  }
  for(const [name,pin] of Object.entries(I.complete_fixed_inputs)) {
    need(typeof fixedRaw[name]==="string","complete fixed input "+name,"basis");
    same(U.identity(fixedRaw[name]),pick(pin,["bytes","sha256"]),"whole fixed identity "+name,"basis");
    if(name.endsWith(".json"))basis[name]=parseJSON(fixedRaw[name]).value;
  }
  const manifest=basis["input-pins.json"], plan=basis["complete-plan.json"], model=basis["model.json"], frozen=basis["composition-report.json"], facts=basis["facts.json"];
  const official={};for(const name of ["run","jobs","artifacts"]) {same(U.identity(officialRaw[name]),pick(I.official[name],["bytes","sha256"]),"complete official "+name,"official");official[name]=parseJSON(officialRaw[name]).value;}
  same(U.identity(officialRaw.log),pick(I.official.log,["bytes","sha256"]),"complete original terminal job log","official");
  const run=official.run,jobs=official.jobs,artifacts=official.artifacts;
  need(run.id===50535865227&&run.run_attempt===1&&run.head_sha===I.source_publication&&run.workflow_id===460736148
       &&run.path===I.workflow_path&&run.event==="push"&&run.head_branch==="hia/continuation-20261215"
       &&run.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&run.status==="completed"&&run.conclusion==="success","fixed complete official run","official");
  need(jobs.total_count===1&&jobs.jobs.length===1,"complete one job population","official");
  const job=jobs.jobs[0];need(job.id===155932550459&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha
       &&job.name==="source_preflight"&&job.status==="completed"&&job.conclusion==="success","fixed successful original job","official");
  same(job.steps.map(x=>pick(x,["name","number"])),I.original_required_job_steps,"all exact original job steps","official");
  for(const s of job.steps)need(s.status==="completed"&&s.conclusion==="success","original successful step "+s.number,"official");
  need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete artifact population","official");
  const artifact=artifacts.artifacts[0];
  need(artifact.id===17329693185&&artifact.size_in_bytes===26497684&&artifact.digest==="sha256:22b7931dccf1f5230fa41600a081fe18f36cea86bfdee5861333118d3a43bffb"
       &&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"complete fixed actual artifact metadata only","official");
  same(transport.whole_log,pick(I.official.log,["bytes","sha256"]),"transport full log binding","reports");
  need(transport.status==="PASS_COMPLETE_ORIGINAL_SOURCE_REPORT_TRANSPORT"&&transport.checks===2001,"complete original transport receipt","reports");
  same(transport.counts,{files:17,parts:26,chunks:136,report_bytes:10680173,encoded_characters:1938512},"complete exact transport counts","reports");
  same(transport.complete_export.missing,["prepared/failure.json"],"only genuinely absent failure report","reports");
  need(transport.complete_export.result_exists===true&&transport.complete_export_EOF.files===17&&transport.complete_export_EOF.all_exported_bytes_unchanged===true,"complete export EOF","reports");
  need(transport.artifact_record.RECEIVED_ARTIFACT_ID===String(artifact.id)&&transport.artifact_record.RECEIVED_ARTIFACT_DIGEST===artifact.digest.slice(7),"artifact output independently tied to official whole row","official");
  const before=parsed["input-custody-before.json"],after=parsed["input-custody-after.json"],result=parsed["result.json"],context=parsed["workflow-context.json"];
  const expectedContext={GITHUB_JOB:"source_preflight",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",
       GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"50535865227",GITHUB_SHA:I.source_publication,
       GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/"+I.workflow_path+"@refs/heads/hia/continuation-20261215"};
  for(const [name,row] of Object.entries({before,after,result,context}))same(row.official_context,expectedContext,"entire official context "+name,"custody");
  need(before.phase==="before"&&after.phase==="after"&&before.Python_sources_compiled===19&&after.all_inputs_unchanged===true,"actual compile and custody phases","custody");
  same(before.manifest,U.identity(fixedRaw["input-pins.json"]),"before entire fixed manifest","custody");
  same(after.manifest,before.manifest,"after entire fixed manifest","custody");
  same(before.complete_inputs,after.complete_inputs,"all original physical input rows unchanged","custody");
  same(Object.keys(before.complete_inputs).sort(),Object.keys(manifest.inputs).sort(),"all207 exact input paths","custody");
  const physicalFields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
  let inputBytes=0;
  for(const [path,pin] of Object.entries(manifest.inputs)) {
    const row=before.complete_inputs[path];same(row.identity,pin,"complete actual input "+path,"custody");
    same(Object.keys(row.physical).sort(),physicalFields.slice().sort(),"all original physical fields "+path,"custody");
    for(const f of physicalFields)need(typeof row.physical[f]==="string"&&/^\d+$/.test(row.physical[f]),"lossless original physical integer "+path+"/"+f,"custody");
    need(BigInt(row.physical.st_size)===BigInt(pin.bytes)&&(BigInt(row.physical.st_mode)&61440n)===32768n,"original regular whole input "+path,"custody");
    inputBytes+=pin.bytes;
  }
  need(Object.keys(manifest.inputs).length===manifest.complete_inputs&&manifest.complete_inputs===207&&inputBytes===manifest.input_bytes&&inputBytes===95828832,"all actual input bytes","custody");
  need(before.actual_native_execution===false&&after.actual_native_execution===false&&context.native_executed===false&&context.result_exists===true&&context.qualification==="HOLD","custody is source-only","boundary");
  same(context.source_publication,manifest.source_publication,"original static null source-publication remains distinct from actual head","custody");
  need(result.source_publication===run.head_sha,"actual result source publication","custody");
  const prep=parsed["prepared/report.json"], admission=parsed["prepared/source/source-admission.json"],composition=parsed["prepared/source/composition.json"],
        partition=parsed["prepared/partition/partition.json"],build=parsed["prepared/independent-check-only/build.json"],parent=parsed["prepared/parent-preparation/report.json"];
  const source=manifest.source,oldSource=manifest.parent;
  same(source,plan.source,"complete source plan identity","basis");same(oldSource,plan.parent_source,"complete original parent","basis");
  same(source,frozen.candidate_source,"frozen complete composition source","basis");same(oldSource,frozen.parent_source,"frozen complete parent","basis");
  const expectedReportNames=["prepared/report.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/partition/partition.json","prepared/partition/manifest.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/parent-preparation/report.json"];
  same(Object.keys(result.complete_reports).sort(),expectedReportNames.slice().sort(),"all complete actual result report bindings","reports");
  for(const name of expectedReportNames)same(result.complete_reports[name],reportPins[name],"result whole report "+name,"reports");
  need(prep.status==="PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"&&admission.status==="PASS_COMPLETE3908_FORWARDER_SOURCE_ONLY"
      &&result.status==="PASS_COMPLETE_MAIN3908_PYTHON_SOURCE_PREFLIGHT_ONLY","original actual status sequence","source");
  for(const r of [prep,admission,composition,result]){same(r.source,source,"each actual whole source identity","source");same(r.parent,oldSource,"each actual whole parent identity","source");}
  same(prep.Owner_source,manifest.Owner_source,"unchanged entire Owner","source");same(prep.RNG_source,manifest.RNG_source,"unchanged entire RNG","source");
  same(result.Owner_source,manifest.Owner_source,"result exact Owner","source");
  for(const [key,name] of [["source_report","prepared/source/source-admission.json"],["partition_report","prepared/partition/partition.json"],["independent_build_report","prepared/independent-check-only/build.json"],["parent_report","prepared/parent-preparation/report.json"]])
    same(prep[key],reportPins[name],"preparation whole report "+key,"reports");
  same(prep.complete_original_build_report,build,"entire embedded original check-only","reports");
  same(prep.complete_original_partition_report,partition,"entire embedded partition","reports");
  same(prep.complete_original_parent_report,parent,"entire embedded unchanged parent preparation","reports");
  const packageInputs=Object.fromEntries(Object.entries(manifest.inputs).filter(([path])=>path.startsWith(manifest.source_namespace+"/")).map(([path,pin])=>[path.slice(manifest.source_namespace.length+1),pin]));
  need(Object.keys(packageInputs).length===89,"all89 package inputs","source");same(admission.source_inputs,packageInputs,"all original admission source inputs","source");same(prep.complete_package_inputs,packageInputs,"all original preparation source inputs","source");
  const root=prep.parent_invocation.argv[2],out=prep.parent_invocation.argv[4].replace(/\/parent-preparation$/,"");
  need(root.startsWith("/")&&root.endsWith("/HeptaTorch/HeptaTorch")&&out.endsWith("/hia-main3884-call-forwarders-source-preflight/prepared"),"fixed actual absolute invocation roots","invocation");
  same(prep.parent_invocation.argv,[root+"/tools/current_runtime/main3884_step64_source_v1/prepare.py","--producer-root",root,"--output",out+"/parent-preparation"],"entire original parent argv","invocation");
  same(prep.parent_invocation.module,manifest.inputs["tools/current_runtime/main3884_step64_source_v1/prepare.py"],"entire original parent module","invocation");
  need(prep.parent_invocation.same_process===true&&prep.parent_invocation.sys_argv_restored===true,"original parent invocation and argv restoration","invocation");
  same(prep.partition_invocation.argv,[root+"/"+manifest.source_namespace+"/partition.py","--runtime",out+"/source/aggregate.hepta","--rng",root+"/"+manifest.source_namespace+"/units/rng03.hepta","--owners",root+"/"+manifest.source_namespace+"/units/owners.hepta","--name",plan.profile,"--prefix",plan.prefix,"--output",out+"/partition"],"entire actual partition argv","invocation");
  same(prep.partition_invocation.module,packageInputs["partition.py"],"whole partition module","invocation");
  need(prep.partition_invocation.same_process===true&&prep.partition_invocation.sys_argv_restored===true,"partition same-process restoration","invocation");
  same(prep.original_build_check_only.argv,["--manifest",out+"/partition/manifest.json","--source-root",out+"/partition","--check-only","--output",out+"/independent-check-only"],"entire unchanged check-only argv","invocation");
  same(prep.original_build_check_only.module,packageInputs["build_portable.py"],"entire original check-only module","invocation");
  need(prep.original_build_check_only.native_children===0&&prep.original_build_check_only.same_process===true,"check-only creates no native children","invocation");
  need(prep.original_parent_inputs.length===118,"entire118 original parent input custody","custody");
  for(const row of prep.original_parent_inputs){need(row.path.startsWith(root+"/"),"actual parent path scope","custody");same(pick(row,["identity","physical"]),before.complete_inputs[row.path.slice(root.length+1)],"exact parent input and original physical row "+row.path,"custody");}
  need(parent.status==="PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"&&parent.functions===3884&&parent.units_planned===63&&parent.complete_all63_source_bytes_read_back===true
      &&parent.source_external_call_prediction===40265&&parent.original_global_prediction_accepted===false&&parent.qualification==="HOLD","entire original3884 refusal preserved","parent");
  same(parent.source,oldSource,"old source identity","parent");same(parent.source_report,reportPins["prepared/parent-preparation/source/source-admission.json"],"entire parent source admission","parent");
  same(reportPins["prepared/parent-preparation/source/source-admission.json"],I.unchanged_parent_source_admission,"parent actual admission is exact frozen original source report","parent");
  same(reportPins["prepared/parent-preparation/source/composition.json"],I.unchanged_parent_composition,"parent composition remains exact original source report","parent");
  for(const [path,pin] of Object.entries(parent.complete_package_inputs))same(pin,manifest.inputs["tools/current_runtime/main3884_step64_source_v1/"+path],"unchanged parent complete input "+path,"parent");
  const metrics={functions:3908,blocks:42392,instructions:178732,units_planned:64,complete_core_bodies_matched:3908,global_exports:3919,scoped_definitions:3936,all_calls:43583,external_calls:32732};
  same(manifest.source_metrics,metrics,"entire fixed metrics","source");
  need(prep.functions===3908&&prep.units_planned===64&&prep.complete_all64_source_bytes_read_back===true&&prep.source_all_calls===43583&&prep.source_external_calls===32732
      &&prep.strict_global_prediction_accepted===true&&prep.strict_global_source_limit===32768&&prep.parent_original_global_prediction_accepted===false,"entire actual preparation gates","source");
  need(admission.functions===3908&&admission.scoped_functions===3936&&admission.original_functions===3884&&admission.original_ABIs_preserved===3884
      &&admission.unchanged_original_bodies===2902&&admission.changed_original_bodies===982&&admission.complete_current_facts_recomputed===true,"complete actual core and ABI population","source");
  same(admission.current_facts_raw,U.identity(fixedRaw["facts.json"]),"entire actual recomputed facts raw","source");same(admission.current_facts_canonical,U.identity(fixedRaw["facts.json"]),"entire actual canonical facts","source");
  const expectedEdits=frozen.complete_body_edits.map(r=>({name:r.name,ordinal:r.ordinal,original_offset:r.original.start,candidate_offset:r.candidate.start,before:pick(r.original,["bytes","sha256"]),after:pick(r.candidate,["bytes","sha256"]),complete_call_edits:r.complete_call_edits}));
  need(expectedEdits.length===982&&expectedEdits.reduce((n,r)=>n+r.complete_call_edits.length,0)===7571,"entire exact body/call-edit population","derivation");
  same(admission.complete_body_edits,expectedEdits,"all982 actual complete body edits and7571 call occurrences","derivation");same(composition.complete_body_edits,expectedEdits,"composition exact complete edits","derivation");
  same(admission.complete_forwarders,frozen.complete_new_forwarders,"all24 entire forwarder bodies","derivation");same(admission.complete_forwarders,model.complete_forwarders,"entire original source model forwarders","derivation");same(composition.complete_forwarders,admission.complete_forwarders,"actual composition full forwarders","derivation");
  same(admission.complete_moved_originals,frozen.complete_moved_originals,"all22 actual full moved originals","derivation");same(admission.complete_moved_originals,model.complete_moved_originals,"all22 model moved originals","derivation");
  const oldUnits=frozen.complete_original_unit_bindings.map(r=>pick(r,["ordinal","name","source"]));
  same(admission.complete_parent_unit_bindings,oldUnits,"all63 full original unit identities","derivation");same(composition.complete_original_units,oldUnits,"actual composition all63 original units","derivation");
  need(oldUnits.length===63&&admission.complete_forwarders.length===24&&admission.complete_moved_originals.length===22&&composition.unchanged_original_bodies===2902
      &&composition.global_inverse===true&&composition.coordinate_inverse===true&&admission.complete_parent_global_inverse===true&&admission.complete_parent_coordinate_inverse===true
      &&frozen.whole_global_inverse===true&&frozen.whole_coordinate_inverse===true,"all actual original whole source inverses","derivation");
  same(admission.complete_support,{owners:manifest.Owner_source,rng03:manifest.RNG_source,Owner_imports:21},"complete unchanged support identities and imports","source");
  same(admission.original_hard_limits,plan.unchanged_original_builder_limits,"unchanged original hard limits","limits");same(admission.original_hard_limits,model.unchanged_hard_limits,"original model hard limits","limits");
  same(admission.original_packing_limits,plan.unchanged_original_packing_limits,"unchanged original packing limits","limits");same(admission.original_packing_limits,model.unchanged_packing_limits,"model packing limits","limits");
  same(admission.dynamic_overhead,model.dynamic_overhead,"explicit real added dynamic call cost","boundary");same(admission.runtime_risks,model.runtime_obligations,"all original pending runtime obligations","boundary");
  need(admission.original_global_prediction_refusal_preserved===40265&&admission.candidate_all_source_calls===43583&&admission.candidate_external_source_calls===32732
      &&admission.strict_global_source_limit===32768&&admission.candidate_strict_global_prediction_accepted===true&&32732<32768
      &&admission.all_original_case_objects_unchanged===true,"unchanged strict gate and no original case changes","limits");
  same(facts.source,source,"whole facts source","facts");same(facts.aggregate,{functions:3908,blocks:42392,instructions:178732},"complete facts aggregate","facts");
  need(facts.core.length===3908&&facts.support.length===2&&facts.core.reduce((n,r)=>n+r.blocks,0)===42392&&facts.core.reduce((n,r)=>n+r.instructions,0)===178732,"independent full facts metrics","facts");
  const domains={aggregate:facts.core}, providers=new Map(), locals={}, byScope={};let supportDefinitions=0;
  for(const s of facts.support){need(["rng03","owners"].includes(s.name)&&!Object.hasOwn(domains,s.name),"unique original support scope","facts");domains[s.name]=s.definitions;supportDefinitions+=s.definitions.length;same(s.source,s.name==="owners"?manifest.Owner_source:manifest.RNG_source,"complete support facts source "+s.name,"facts");if(s.name==="owners")need(Object.keys(s.imports).length===21&&Object.hasOwn(s.imports,"saved6prefix_v1_prepare")&&Object.hasOwn(s.imports,"retainedfreed57_v1_prepare"),"all21 original Owner imports","facts");}
  for(const [scope,rows] of Object.entries(domains)){locals[scope]=new Set(rows.map(r=>r.name));byScope[scope]=new Map(rows.map(r=>[r.name,r]));need(locals[scope].size===rows.length,"no duplicate scoped definition "+scope,"facts");}
  for(const r of facts.core)providers.set(r.name,"aggregate");
  for(const s of facts.support)for(const name of s.exports){need(!providers.has(name),"unique exported provider "+name,"facts");providers.set(name,s.name);}
  need(supportDefinitions===28&&providers.size===3919,"complete original28 support definitions and3919 exports","facts");
  const current=byScope.aggregate,oldFactMap=new Map(frozen.complete_original_fact_bindings.map(r=>[r.name,r])),editMap=new Map(expectedEdits.map(r=>[r.name,r]));let unchanged=0;
  for(const r of facts.core){if(oldFactMap.has(r.name)){const old=oldFactMap.get(r.name),edit=editMap.get(r.name);same(r.body,edit?edit.after:old.source,"exact final whole body "+r.name,"bodies");if(!edit)unchanged++;}}
  need(unchanged===2902&&oldFactMap.size===3884,"all2902 unchanged original bodies","bodies");
  for(const r of admission.complete_forwarders){same(U.identity(r.complete_source),r.source,"whole forwarding body "+r.name,"derivation");same(current.get(r.name).body,r.source,"final forwarding body identity "+r.name,"derivation");same(current.get(r.name).ABI,current.get("getw").ABI,"same original getw ABI "+r.name,"derivation");same(current.get(r.name).calls,[["getw",1]],"one real added call "+r.name,"derivation");need(r.instructions===1&&r.blocks===1&&r.call_sites===1,"minimal real forwarding structure "+r.name,"derivation");}
  const expectedOrder=Object.entries(domains).flatMap(([scope,rows])=>rows.map(r=>[scope,r.name]));
  const structural=admission.complete_original_source_and_SSA_checks,calls=admission.complete_scoped_calls;
  need(structural.length===3936&&calls.length===3936,"complete3936 scoped structure and call records","facts");
  same(structural.map(r=>[r.scope,r.function]),expectedOrder,"entire scoped structural order","facts");same(calls.map(r=>[r.scope,r.function]),expectedOrder,"entire scoped call order","facts");
  let allCalls=0;
  for(let n=0;n<expectedOrder.length;n++){const [scope,name]=expectedOrder[n],fact=byScope[scope].get(name),s=structural[n],c=calls[n];
    same(s.whole_body,fact.body,"actual whole body structure "+scope+"::"+name,"SSA");same(c.whole_body,fact.body,"actual whole call-body "+scope+"::"+name,"calls");
    need(s.original_structural_checker===true&&Number.isInteger(s.highest_ssa_slot)&&s.highest_ssa_slot>=0&&s.highest_ssa_slot<=2047,"original strict SSA ceiling "+scope+"::"+name,"SSA");
    let occurrence=0;const targets=[];
    for(const [target,count] of fact.calls){need(Number.isInteger(count)&&count>0,"exact positive call count "+scope+"::"+name,"calls");occurrence+=count;const provider=locals[scope].has(target)?scope:providers.get(target);need(typeof provider==="string","resolved complete call provider "+target,"calls");targets.push(provider+"::"+target);}
    need(c.calls===fact.call_sites&&occurrence===fact.call_sites,"all call occurrences "+scope+"::"+name,"calls");
    same(c.callees,[...new Set(targets)].sort(),"entire call dependency set "+scope+"::"+name,"calls");allCalls+=c.calls;
    functionRows.push([scope,name,s.highest_ssa_slot,c.calls]);
  }
  need(allCalls===43583&&allCalls===plan.total_call_sites,"independent complete all-call count","calls");
  const unitProvider=new Map(),unitIndex=new Map(),unitFactMaps=new Map();let coreDefs=0,scopedDefs=0;
  plan.unit_roster.forEach((r,n)=>{need(!unitIndex.has(r.name),"unique unit "+r.name,"units");unitIndex.set(r.name,n);const scope=r.name==="rng03"||r.name==="owners"?r.name:"aggregate",defs=r.complete_defined_function_order.map(x=>byScope[scope].get(x));need(defs.every(Boolean)&&new Set(r.complete_defined_function_order).size===defs.length,"all exact unit definitions "+r.name,"units");unitFactMaps.set(r.name,new Map(defs.map(x=>[x.name,x])));scopedDefs+=defs.length;if(scope==="aggregate")coreDefs+=defs.length;for(const name of r.exports){need(!unitProvider.has(name),"unique unit exporter "+name,"units");unitProvider.set(name,r.name);}});
  need(plan.unit_roster.length===64&&coreDefs===3908&&scopedDefs===3936&&unitProvider.size===3919,"all64 original-limit units and no cloned or private core functions","units");
  let external=0,unitCalls=0;
  for(const r of plan.unit_roster){const fm=unitFactMaps.get(r.name),defs=[...fm.values()],deps=new Set(),imports={},localOrder=new Map(r.complete_defined_function_order.map((n,i)=>[n,i]));let total=0,cross=0;
    for(const fact of defs){for(const [target,count] of fact.calls){total+=count;if(!fm.has(target)){const provider=unitProvider.get(target);need(typeof provider==="string"&&unitIndex.get(provider)<unitIndex.get(r.name),"original dependency order "+r.name+"->"+target,"units");deps.add(provider);cross+=count;const providerScope=provider==="rng03"||provider==="owners"?provider:"aggregate";imports[target]=byScope[providerScope].get(target).ABI;}}}
    same(imports,r.imports,"entire exact ABI import map "+r.name,"units");same([...deps].sort(),plan.module_dependencies[r.name],"entire module dependency set "+r.name,"units");
    need(defs.length===r.functions&&defs.reduce((n,f)=>n+f.blocks,0)===r.blocks&&defs.reduce((n,f)=>n+f.instructions,0)===r.instructions&&r.signatures===r.functions+Object.keys(r.imports).length,"complete rederived unit cost "+r.name,"units");
    const L=plan.unchanged_original_builder_limits;need(r.signatures<=L.functions&&r.blocks<=L.blocks&&r.instructions<=L.instructions&&r.source.bytes<=L.source_bytes,"unchanged unit limits "+r.name,"limits");
    for(const f of defs)need(f.blocks<=L.blocks_per_function&&f.ABI[0].length<=L.parameters&&f.ABI[1].length<=L.results,"original per-function limits "+r.name+"::"+f.name,"limits");
    const row={name:r.name,all_call_sites:total,predicted_external_call_sites:cross};same(row,plan.complete_unit_call_metrics.find(x=>x.name===r.name),"complete independently recounted unit calls "+r.name,"units");unitCalls+=total;external+=cross;
    unitRows.push({...row,source:r.source,functions:r.functions,blocks:r.blocks,instructions:r.instructions,signatures:r.signatures,complete_ABI_and_dependency_maps_equal:true});
  }
  need(unitCalls===43583&&external===32732&&external<32768&&plan.predicted_external_call_sites===external,"independent actual source global gate","limits");
  same(result.units,plan.unit_roster.map(r=>({name:r.name,source:r.source,complete_three_way_equal:true})),"all64 actual frozen/emitted/independent source equality rows","units");
  same(parsed["prepared/partition/manifest.json"],plan.manifest,"entire emitted manifest","units");same(parsed["prepared/independent-check-only/manifest.json"],plan.manifest,"entire independent manifest","units");
  need(rawReports["prepared/partition/manifest.json"]===rawReports["prepared/independent-check-only/manifest.json"]&&rawReports["prepared/partition/manifest.json"]===plan.manifest_raw,"all original manifest bytes identical","units");
  same(U.identity(plan.manifest_raw),plan.manifest_identity,"whole fixed manifest identity","units");
  for(const r of [partition,build]){need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.source_sha256===source.sha256&&r.manifest_sha256===plan.manifest_identity.sha256,"complete original source-only check report","source");for(const k of ["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports"])same(r[k],metrics[k],"actual original metric "+k,"source");same(r.module_dependencies,plan.module_dependencies,"whole actual original module dependencies","units");}
  same(build.limits,plan.unchanged_original_builder_limits,"entire original independent checker hard limits","limits");
  same(partition.frozen_complete_plan,U.identity(fixedRaw["complete-plan.json"]),"whole actual frozen plan","source");
  need(partition.all_frozen_unit_identities_and_ABIs_reparsed===true&&partition.complete_source_call_sites===43583&&partition.predicted_external_source_call_sites===32732&&partition.original_global_prediction_accepted===true,"all actual partition gates","source");
  const expectedBuildInputs={[root+"/"+manifest.source_namespace+"/build_portable.py"]:packageInputs["build_portable.py"],[out+"/partition/manifest.json"]:plan.manifest_identity,[out+"/partition/runtime.hepta"]:source};
  for(const r of plan.unit_roster)expectedBuildInputs[out+"/partition/"+r.path]=r.source;
  same(build.inputs,expectedBuildInputs,"all67 complete original independent checker inputs","custody");
  const expectedPartitionInputs={[root+"/"+manifest.source_namespace+"/build_portable.py"]:packageInputs["build_portable.py"].sha256,[root+"/"+manifest.source_namespace+"/complete-plan.json"]:U.identity(fixedRaw["complete-plan.json"]).sha256,[root+"/"+manifest.source_namespace+"/partition.py"]:packageInputs["partition.py"].sha256,[root+"/"+manifest.source_namespace+"/units/owners.hepta"]:manifest.Owner_source.sha256,[root+"/"+manifest.source_namespace+"/units/rng03.hepta"]:manifest.RNG_source.sha256,[out+"/source/aggregate.hepta"]:source.sha256};
  same(partition.inputs,expectedPartitionInputs,"all original partition complete inputs","custody");
  for(const name of ["prepared/report.json","prepared/source/source-admission.json","prepared/parent-preparation/source/source-admission.json"]){
    const idx=parsed[name+".parts/index.json"],raw=rawReports[name];same(idx.whole,reportPins[name],"original whole sidecar "+name,"sidecars");
    need(idx.maximum_part_bytes===900000&&idx.all_part_payloads_read_back===true&&idx.complete_original_report_retained===true&&idx.whole_reconstruction_exact===true,"original complete sidecar guarantees "+name,"sidecars");
    let at=0;idx.parts.forEach((r,n)=>{need(r.ordinal===n&&r.offset===at&&r.bytes>0&&r.bytes<=900000,"contiguous original source sidecar "+name+"/"+n,"sidecars");same(U.identity(raw.slice(at,at+r.bytes)),pick(r,["bytes","sha256"]),"whole original sidecar bytes "+name+"/"+n,"sidecars");at+=r.bytes;});
    need(at===reportPins[name].bytes,"all original sidecar bytes "+name,"sidecars");
  }
  same(prep.source_report_parts,parsed["prepared/source/source-admission.json.parts/index.json"],"complete current source sidecar embedded","sidecars");same(parent.source_report_parts,parsed["prepared/parent-preparation/source/source-admission.json.parts/index.json"],"complete original parent sidecar embedded","sidecars");
  for(const [r,keys] of [[prep,["compiler_executed","linker_executed","HIA_VM_executed","native_executed","Torch_executed","actual_ELF_relocation_rows_received","actual_stack_path_checked","actual_performance_compared"]],[admission,["compiler_executed","linker_executed","HIA_executed","native_executed","Torch_executed","actual_ELF_relocation_rows_received"]],[build,["objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"]],[partition,["compiler_executed","runtime_executed","actual_ELF_relocation_rows_received"]],[result,["HIA_VM_executed","native_executed","Torch_executed","runtime_qualified","actual_ELF_relocation_rows_received","actual_stack_or_performance_checked"]],[parent,["compiler_executed","native_executed"]]])
    for(const key of keys)need(r[key]===false,"original unexecuted qualification field "+key,"boundary");
  same(build.processes,[],"no check-only subprocesses","boundary");same(build.units,[],"no compiled objects in check-only report","boundary");
  need(build.all_inputs_unchanged===true&&prep.native_image===null&&admission.native_image===null&&prep.qualification==="HOLD"&&admission.qualification==="HOLD"&&result.qualification==="HOLD"&&partition.streamed_linker_native_qualification==="HOLD","no native image or runtime qualification inherited","boundary");
  need(result.functions===3908&&result.complete_fixed_inputs===207&&result.all_inputs_unchanged===true&&result.actual_forwarder_composition_executed===true&&result.original_parent_prepare_executed===true&&result.original_check_only_builder_executed===true&&result.old_global_prediction_accepted===false&&result.candidate_global_prediction_accepted===true&&result.source_all_calls===43583&&result.source_external_calls===32732,"entire source result contract","source");
  return {schema:"heptatorch.main3908.complete-actual-source-report-semantics.v1",status:"PASS_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORT_SEMANTICS_ONLY",checks,complete_check_counts_by_group:groups,
    producing_run:{id:run.id,head:run.head_sha,attempt:run.run_attempt,workflow:run.workflow_id,job:job.id,all_original_steps:job.steps.map(x=>pick(x,["name","number","status","conclusion"]))},
    complete_official_context:expectedContext,complete_original_reports:reportPins,complete_transport_counts:transport.counts,complete_fixed_basis:Object.fromEntries(Object.entries(I.complete_fixed_inputs).map(([k,v])=>[k,pick(v,["blob","bytes","sha256"])])),
    source,parent:oldSource,Owner_source:manifest.Owner_source,RNG_source:manifest.RNG_source,actual_complete_inputs:207,actual_input_bytes:inputBytes,actual_original_parent_inputs:118,actual_candidate_package_inputs:89,
    complete_function_audit_columns:["scope","name","original_highest_ssa_slot","all_call_occurrences"],complete_function_audit_rows:functionRows,
    complete_unit_source_and_call_audit:unitRows,all_original_function_bodies_and_ABIs_bound:true,all_original_structural_and_SSA_results_bound:true,all_complete_scoped_calls_recomputed:true,
    original_body_derivation:{unchanged_original_bodies:2902,changed_original_bodies:982,exact_call_name_occurrences:7571,entire_forwarders:24,whole_moved_originals:22,original_parent_units:63,both_whole_source_inverses_reported_and_fixed:true},
    actual_source_counts:{functions:3908,scoped_definitions:3936,blocks:42392,instructions:178732,units:64,global_exports:3919,all_calls:43583,external_calls:32732},
    original_global_prediction_refusal:{external_calls:40265,strict_limit:32768,accepted:false},current_strict_source_prediction:{external_calls:32732,strict_limit:32768,accepted:true,additional_calls_before_rejection:35},
    exact_original_hard_limits:plan.unchanged_original_builder_limits,exact_original_packing_limits:plan.unchanged_original_packing_limits,original_runtime_obligations:model.runtime_obligations,dynamic_overhead:model.dynamic_overhead,
    original_missing_reports:["prepared/failure.json"],source_only:true,complete_reports_independently_received:true,actual_CPython_source_report_qualification:true,
    archived_code_executed_by_this_reader:false,whole_HIA_source_received_by_this_transport:false,ZIP_bytes_received:false,actual_native_image:null,actual_ELF_rows_received:false,native_executed:false,Torch_executed:false,old_image_qualification_transferred:false,runtime_qualification:"HOLD"};
}
