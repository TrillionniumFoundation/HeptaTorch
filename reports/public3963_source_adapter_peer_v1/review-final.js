function reviewPublic3963SourceAdapters(U,G){
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const pair=p=>({bytes:p.bytes,sha256:p.sha256});
 const need=(ok,label)=>{if(!ok)throw Error("public3963 finite SOURCE peer: "+label);};
 function functions(raw){
  const starts=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],out={};
  for(let i=0;i<starts.length;i++){
   const m=starts[i],end=starts[i+1]?.index??raw.indexOf('\nif __name__',m.index);
   need(!Object.prototype.hasOwnProperty.call(out,m[1]),"unique top-level source definition "+m[1]);
   out[m[1]]=raw.slice(m.index,end<0?raw.length:end);
  }
  return out;
 }
 function classMethod(body,name){
  need(typeof body==="string","full class source before method extraction");
  const starts=[...body.matchAll(/^    def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];
  const matches=starts.map((v,i)=>({v,i})).filter(x=>x.v[1]===name);
  need(matches.length===1,"unique whole class method "+name);
  const {v,i}=matches[0];return body.slice(v.index,starts[i+1]?.index??body.length);
 }
 function validateSets(d,expected){
  const roles=["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"];
  need(d.schema==="heptatorch.unified3963.complete-source-input-sets.v1"&&d.status==="SOURCE_ONLY_EXACT_DECLARED_RUNTIME_INPUTS","input descriptor schema/status");
  need(d.actual_CPython===false&&d.actual_native===false&&d.actual_Torch===false&&d.logical_aggregate_reads===0&&d.logical_plan_reads===0,"declared inputs do not claim actual execution");
  need(same(Object.keys(expected).sort(),roles.slice().sort()),"exact four count roles");
  const maps={};
  for(const role of roles){
   const r=d[role],rows=r.files;
   need(Array.isArray(rows)&&Number.isSafeInteger(r.count)&&rows.length===r.count&&r.count===expected[role],"exact count "+role);
   const names=rows.map(x=>x.path);
   need(names.length===new Set(names).size&&same(names,names.slice().sort()),"unique ordered paths "+role);
   const map={};let bytes=0;
   for(const p of rows){
    need(typeof p.path==="string"&&p.path.length>0&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"relative input path");
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete input identity");
    map[p.path]=p3(p);bytes+=p.bytes;
   }
   need(r.bytes===bytes,"full declared byte census "+role);maps[role]=map;
  }
  for(const [name,p] of Object.entries(maps.unchanged_parent3960_source_report))need(same(p,maps.current_source_report[name]),"whole parent path retained "+name);
  for(const role of roles.slice(0,3))for(const [name,p] of Object.entries(maps[role]))need(same(p,maps.complete_checkout_closure[name]),"whole checkout path retained "+name);
  return maps;
 }
 return async function review(I,readRaw){
  const checks=[],reads=[],raws={},fullDefinitions=[],models=[];
  const check=(ok,label)=>{need(ok,label);checks.push({label,pass:true});};
  const get=async(p,role)=>{
   need(p&&p.bytes<=900000&&p.path!==I.forbidden_logical_aggregate,"only bounded physical source reads");
   let raw;const reused=Object.prototype.hasOwnProperty.call(raws,p.blob_sha);
   if(reused)raw=raws[p.blob_sha];
   else{raw=await readRaw(p);need(typeof raw==="string","complete source text "+role);need(same(id(raw),p3(p)),"whole source identity "+role);raws[p.blob_sha]=raw;}
   reads.push({role,pin:p,mode:reused?"complete_verified_in_review_reuse":"complete_input_reader_callback",complete_identity:id(raw)});return raw;
  };
  const json=async(p,role)=>JSON.parse(await get(p,role));
  check(I.schema==="heptatorch.public3963.finite-source-adapter-peer-input.v1","one finite public66 review scope");
  const cp=await json(I.checkpoint,"stable public66 checkpoint"),P=cp.stable_production;
  check(P.length===66&&new Set(P.map(x=>x.path)).size===66,"all66 stable path declarations unique");
  check(cp.status==="PASS_STABLE66_SOURCE_BODY_FREEZE_FINAL_AUX_GATE_BINDING_PENDING","historical checkpoint retains pending final gate identities");
  const pubByPath=Object.fromEntries(P.map(r=>[r.path,r]));
  const current=async(relative)=>{const row=pubByPath[I.public_namespace+"/"+relative];need(row,"stable current source "+relative);return get(row.after,relative);};
  const S=await json(I.source_contract,"final source contract"),N=await json(I.native_contract,"final native contract");
  const CI=await json(I.consumer_interface,"final complete consumer interface");
  const inputSets=await json(I.complete_input_sets,"exact247/164/18/280 source input sets");
  const counts={current_source_report:247,unchanged_parent3960_source_report:164,consumer_source_report:18,complete_checkout_closure:280};
  const maps=validateSets(inputSets,counts);check(true,"complete declared current247 parent164 consumer18 checkout280 identity sets");
  const reportsRaw=await current("activation/reports.py"),reports=functions(reportsRaw);
  const commonRaw=await current("activation/common.py"),common=functions(commonRaw);
  const activateRaw=await current("activation/activate.py"),activate=functions(activateRaw);
  const exportRaw=await current("receipts/export.py"),exporter=functions(exportRaw);
  exporter.ensure_blob=classMethod(exporter.Github,"ensure_blob");
  const installRaw=await current("install.py"),install=functions(installRaw);
  const admitRaw=await current("package/heptatorch/_training_admit.py"),admit=functions(admitRaw);
  const publicCheckerRaw=await get(I.public_checker,"public source checker"),publicChecker=functions(publicCheckerRaw);
  const checkerRaw=await get(I.source_checker,"original complete3963 source checker"),checker=functions(checkerRaw);
  const prepareRaw=await get(I.prepare,"original3963 preparation"),prepare=functions(prepareRaw);
  const buildRaw=await get(I.build,"original3963 build/source admission"),build=functions(buildRaw);
  const nativeCommonRaw=await get(I.native_common,"original3963 complete native Inputs"),nativeCommon=functions(nativeCommonRaw);
  const publicCommonRaw=await get(I.public_common,"public complete Inputs"),publicCommon=functions(publicCommonRaw);
  const publicContract=await json(P.find(r=>r.path===I.public_namespace+"/contract.json").after,"public contract");
  const oldPublicContract=await json(P.find(r=>r.path===I.public_namespace+"/contract.json").complete_source_parent,"whole original public contract");
  const oldActivation=await json(I.parent_activation_contract,"unchanged parent3960 activation contract");
  const oldReportsRaw=await get(I.parent_reports,"unchanged parent3960 report predicates"),oldReports=functions(oldReportsRaw);
  const basis=await json(P.find(r=>r.path===I.public_namespace+"/basis/unified-source-native-interface.json").after,"new public/native interface");
  const finalActivation=await json(I.final_activation_contract,"final exact active-job source contract");
  const finalWorkflow=await get(I.final_workflow,"final public3963 workflow");
  check(same(S.source,I.source_identity)&&same(N.candidate_source,S.source)&&same(publicContract.candidate_source,S.source),"one exact new3963 source across all contracts");
  check(same(basis.complete_consumer_interface,I.consumer_interface)&&same(basis.native_contract,I.native_contract),"public basis binds final460da and final8beb");
  check(same(finalActivation.complete_SOURCE_input_counts,counts),"actual activation contract owns exact declared input counts");
  check(same(finalActivation.dependencies.complete_SOURCE_input_sets,I.complete_input_sets),"activation binds complete input descriptor");
  check(same(finalActivation.dependencies.source_contract,I.source_contract)&&same(finalActivation.dependencies.hia_checker,I.source_checker)&&same(finalActivation.dependencies.native_template,{name:"contract.json",...I.native_contract}),"final actual source and native dependencies exact");
  check(same(finalActivation.dependencies.original3960_activation_contract,I.parent_activation_contract)&&same(finalActivation.dependencies.original3960_reports,I.parent_reports),"full parent report reader and parent contract bound");
  check(same(oldActivation.dependencies.source_contract,S.immediate_parent_contract)&&same(oldActivation.dependencies.hia_checker,S.immediate_parent_checker),"unchanged ancestor reader matches exact immediate parent source");
  check(finalActivation.required_source_reports.complete_artifact_files===74,"final contract retains complete74 source artifacts");
  check(finalActivation.original_source_steps===3&&finalActivation.original_source_minutes===15&&finalActivation.original_native_steps===42&&finalActivation.original_native_minutes===360,"original SOURCE/native bounds retained");
  check(same(finalActivation.activation_changes,["native_execution_enabled","actual_source_qualification","status"]),"only original three activation fields");
  const has=(body,tokens,label)=>{for(const token of tokens)check(body.includes(token),label+": "+token);};
  const ordered=(body,tokens,label)=>{let at=-1;for(const token of tokens){const n=body.indexOf(token,at+1);check(n>at,label+": "+token);at=n;}};
  has(reports.hia_report,['"heptatorch.unified3963.actual-python-source.v1"','"PASS_COMPLETE3963_SOURCE_ONLY"','value["native_definitions"] == 3991','value["original_functions_bound"] == 35','len(value["complete_typed_calls"])==3991','len(value["complete_structure_and_SSA"])==3991','checker.validate_two_layer_source_report(value, source)','previous.hia_report(checker.encode(parent), previous_spec,','sets["unchanged_parent3960_source_report"]','parent["complete_inputs"][name], rows[name]'],"complete current and parent SOURCE report predicates");
  has(reports.hia_report,['"changed-reconstruction"','"SOURCE_DESCRIPTOR_CONTROL"','set(rows) == set(expected)','C.equal(rows, value["complete_inputs_after"])'],"current SOURCE full inputs and all eight controls");
  has(oldReports.hia_report,['3988','3960','"swapped-pieces"'],"original parent report predicates retained separately");
  has(checker.execute_original_parent_source,['original.run(directory)','"complete-parent3960-source"','relative_output="complete-parent3960-source/source-report.json"','every original ancestor seven-field input identity retained'],"actual parent report writer and complete custody");
  has(checker.validate_two_layer_source_report,['identity(encode(ancestor["complete_report"])) == ancestor["complete_report_identity"]','"complete_current_source_reconstruction"','"complete_immediate_component_inverse"'],"actual producer two-layer report associations");
  has(reports.preparation_report,['alternate=True','C.equal(value["complete_inputs"], value["complete_inputs_after"])','ancestor_raw == checker.encode(ancestor["complete_report"])','value["both_source_inverse_layers_completed"] is True','value["complete_parent3960_source_report"] == ancestor["complete_report_identity"]'],"complete preparation adapter including physical ancestor report");
  has(reports.fact,['set(row) == keys','C.equal(row["identity"], C.pair(identity))','C.validate_physical(row["physical"], identity["bytes"], alternate=alternate)'],"full recorded input row");
  has(common.validate_physical,['set(value) == set(keys)','all(type(value[key]) is int for key in keys)','stat.S_ISREG(value[mode])','value[size] == length'],"seven physical integers without lossy coercion");
  has(commonRaw,['FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")','ALTERNATE_FIELDS = ("device", "inode", "mode", "size", "mtime_ns", "ctime_ns", "links")'],"both actual physical schemas");
  const planIndex=await json(S.complete_plan_manifest,"current seven-part plan manifest"),manifest=await json(S.manifest,"actual64 materialization manifest");
  const repo={};function add(row,label){need(row&&typeof row.path==="string","full path "+label);const p=p3(row);need(repo[row.path]===undefined||same(repo[row.path],p),"no conflicting preparation pin");repo[row.path]=p;}
  const nb=I.native_contract.path.slice(0,I.native_contract.path.lastIndexOf("/"));
  for(const row of [I.native_contract,I.source_contract,I.source_checker,S.manifest,S.complete_plan_manifest,S.aggregate_reconstruction,{path:nb+"/portable.py",...N.local_inputs["portable.py"]},N.dependencies.probe_composer,{path:nb+"/probe.hepta",...N.probe}])add(row,"preparation fixed input");
  check(planIndex.complete_ordered_parts.length===7&&same(planIndex.whole,S.complete_plan_identity)&&planIndex.logical_aggregate_GET_permitted===false,"seven physical plan parts full identity only");
  let offset=0;for(const [i,p] of planIndex.complete_ordered_parts.entries()){check(p.ordinal===i&&p.start===offset&&p.bytes>0&&p.bytes<=675000&&p.end_exclusive===offset+p.bytes,"complete plan piece "+i);offset+=p.bytes;add(p,"plan");}
  check(offset===S.complete_plan_identity.bytes,"complete declared plan EOF");
  for(const row of S.complete_units)add(row,"complete unit");
  check(Object.keys(repo).length===80,"actual preparation80 repository identities");
  check(S.complete_units.length===64&&manifest.units.length===64,"complete ordered64 materialization");
  const outputs={"source-check/source-report.json":"fresh complete actual SOURCE report","runtime.hepta":S.source};
  for(let i=0;i<64;i++){const a=manifest.units[i],b=S.complete_units[i];check(a.name===b.name&&a.sha256===b.sha256,"manifest/unit association "+i);need(outputs[a.path]===undefined,"unique generated path");outputs[a.path]=p3(b);}
  check(Object.keys(outputs).length===66,"actual generated preparation66 inputs");
  has(prepare.prepare,['checker.run(checked)','inputs.bind(checked / "source-report.json")','checker.reconstruct_current_aggregate(source,plan,B,source_bind)','C.write_bytes(output / "runtime.hepta", aggregate)','C.write_bytes(output / "manifest.json", manifest_raw)','B.check_sources(manifest, output, inputs.bind)','inputs.bind(HERE / "probe.hepta", spec["probe"])'],"whole actual preparation read/write chain");
  has(nativeCommon.contract,['inputs.bind(HERE / "contract.json", expected_sha)'],"actual initial preparation contract input");
  has(reports.prepared_expected,['len(repository) == 80','len(outputs) == 66','materialized_manifest == C.pin(source["manifest"], C.E.MAX_FILE_BYTES)','C.pair(outputs["runtime.hepta"]) == C.SOURCE'],"consumer matches actual80 and66 plus full materialized manifest");
  const artifact=["public/source.json","native/runtime.hepta","native/manifest.json","native/source-check/source-report.json","native/qualification/owners_probe.hepta","native/source-check/complete-parent3960-source/source-report.json","native/complete-source-facts.json","native/qualification/complete-source-facts.json","native/qualification/composition.json","native/source.json"].concat(manifest.units.map(r=>"native/"+r.path)).sort();
  check(artifact.length===74&&new Set(artifact).size===74,"all74 actual artifact paths unique");
  has(activate.exact_artifact_population,['"native/source-check/complete-parent3960-source/source-report.json"','spec["required_source_reports"]["complete_artifact_files"] == 74','set(snap["data"]) == expected'],"actual exact74 reader");
  const outputContracts=[["source.json","preparation"],["complete-source-facts.json","main source facts"],["qualification/complete-source-facts.json","probe facts"],["qualification/composition.json","Owner inverse"]];
  for(const [path,label] of outputContracts)has(prepare.prepare,['output / "'+path+'"'],"actual writer "+label);
  has(publicChecker.check,['C.write(output/"source.json",report)','complete_inputs_after=inputs.recheck()','report["complete_inputs"]=inputs.rows'],"actual public source collector");
  ordered(reports.admit_reports,["apply_original_native_gate(","P.check(args)","compare_public(","C.E.recheck(snap)"],"full report adapter order");
  ordered(activate.admit,["C.official(","C.read_receipt(","C.E.snapshot(","exact_artifact_population(","C.compare_snapshot(","R.admit_reports(","publish_document(","C.qualification(","C.validate_qualification(","git.ensure_blob(raw)"],"same-run complete admission before qualification");
  ordered(activate.consume,["C.official(","C.validate_qualification(","read_document(","verify_original_official(","C.read_receipt(","C.restore_file(","C.E.snapshot(","exact_artifact_population(","R.hia_report(prior","R.hia_report(snap","R.preparation_report(","R.compare_public(","B.source_admission(","ENTIRE_THREE_FIELD_ACTIVATION_INVERSE","os.replace(","WHOLE_ACTIVE_NATIVE_CONTRACT_READBACK"],"fresh same-run consume before native contract replacement");
  has(reports.apply_original_native_gate,['B.source_admission(candidate, source_directory, original_inputs)','returned is candidate["actual_source_qualification"]','original_inputs.recheck()','SOURCE_TEMPLATE_WAS_NOT_ACTIVATED'],"same original build source reader reapplied without activation");
  has(build.source_admission,['source_checker.validate_two_layer_source_report(value,source_contract)','all8 current SOURCE refusals','current prepared materialization binds both complete inverse layers','complete actual source/provider/body facts, not an object qualification'],"unchanged actual native consumer predicates");
  has(common.active_contract,['template["native_execution_enabled"] is False','template["actual_source_qualification"] is None','ONLY_THREE_ACTIVATION_FIELDS','COMPLETE_ACTIVATION_INVERSE'],"original narrow activation inverse");
  has(common.validate_official,['run["id"] == ctx["run_id"]','run["run_attempt"] == ctx["run_attempt"]','run.get("head_sha") == ctx["commit"]','run.get("path") == WORKFLOW','completed_job(by_name["source"], SOURCE_STEPS)','completed_job(by_name[RECEIPT_JOB])','completed_job(by_name[ADMISSION_JOB])','artifact.get("digest") == "sha256:" + ctx["artifact_digest"]'],"same official run/attempt/head/workflow and prerequisite jobs");
  ordered(exporter.export_snapshot,["git.artifact(ctx)","source_plan(snap)","git.ensure_blob(chunk)","for raw in objects.values():","recheck(snap)","manifest_raw = encode(manifest)","git.ensure_blob(index_raw)","recheck(snap)"],"whole byte transport and complete recheck before terminal");
  has(exporter.context,['environment.get("GITHUB_WORKFLOW_REF") == workflow_ref','environment.get("GITHUB_REF") == REF','source_job_result": outcome'],"original exact source transport context");
  has(exporter.ensure_blob,['if self._get(expected):','self.request("POST"','BLOB_CREATE_HTTP_STATUS_STOP_NO_RETRY','CREATED_BLOB_READBACK_MISSING_STOP_NO_RETRY'],"immutable export ordinary miss/create/readback no retry");
  has(common.read_receipt,['expected_count = max(1, (original["bytes"] + E.CHUNK_BYTES - 1) // E.CHUNK_BYTES)','stored["bytes"] == 4 * ((count + 2) // 3)','offset == original["bytes"]','validate_physical(row["transport_snapshot_physical"]','len(blobs) == manifest["unique_data_blobs"]'],"full manifest parts physical/source identity census");
  has(common.restore_file,['base64.b64encode(value) == raw','identity(whole) == pin(row["original_file"], E.MAX_FILE_BYTES)'],"original source text restoration and EOF identity");
  check(same(publicContract.populations,oldPublicContract.populations)&&same(publicContract.population_order,oldPublicContract.population_order),"all original135 population declarations unchanged");
  check(publicContract.actual_gate.exact_comparisons===270&&publicContract.actual_gate.supervised_processes===12,"original270 comparisons and12 isolated workers remain pending execution");
  has(install.install,['old.finish(ctx)','proof=A.admit(','template_contract=template_raw','"PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY"','"PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"','old_image_qualification_transferred=False'],"whole dtype prerequisite then new native image admission");
  has(admit.admit,['B.source_admission(spec, source, inputs)','B.inspect_build(','relocations == 31940 < 32768','joint_budget["maximum_path_bytes"] <= 8384512','joint_budget["required_stack_bytes"] <= 8388608','all82 exact original cross-execution comparisons','producer_or_native_executed_by_reader=False'],"actual new image remains independently required");
  check(same(CI.complete_SOURCE_input_sets,I.complete_input_sets)&&same(CI.SOURCE_input_counts,{current_source:247,unchanged_parent3960_source:164,consumer_source:18,full_checkout_closure:280}),"public reader aligns final460da exact input declarations");
  for(const [role,schema] of [["source","heptatorch.unified3963.actual-python-source.v1"],["ancestor3960","heptatorch.unified3960.actual-python-source.v1"],["consumer","heptatorch.unified3963.actual-consumer-source.v1"],["preparation","heptatorch.unified3963.native-source-preparation.v1"]])
   check(CI.reports[role].schema===schema,"final460da report schema "+role);
  const ledgerManifest=await json(publicContract.complete_derivation,"bounded complete public derivation manifest");
  let ledgerRaw="",ledgerOffset=0;
  for(const [i,p] of ledgerManifest.parts.entries()){
   check(p.ordinal===i&&p.offset===ledgerOffset&&p.bytes>0&&p.bytes<=600000,"ordered public derivation physical part "+i);
   const part=await get(p,"complete public derivation part "+i);ledgerRaw+=part;ledgerOffset+=p.bytes;
  }
  check(same(id(ledgerRaw),p3(ledgerManifest.whole)),"whole public derivation rebuilt only from physical pieces");
  const ledger=JSON.parse(ledgerRaw),scopedDerivations=[];
  check(ledger.actual_Python===false&&ledger.actual_native===false&&ledger.actual_Torch===false,"author derivation qualification boundary");
  for(const path of [I.public_namespace+"/package/heptatorch/_training_admit.py",I.public_namespace+"/package/heptatorch/profiles/training-source-spec.json",I.public_namespace+"/package/heptatorch/profiles/training-native-source-contract.json",I.public_namespace+"/install.py",I.public_namespace+"/basis/unified-source-native-interface.json",I.public_checker.path]){
   const matches=ledger.rows.filter(r=>r.path===path);check(matches.length===1,"one complete scoped source derivation "+path);const row=matches[0],before=row.before.complete_utf8,after=row.after.complete_utf8;
   check(same(id(before),p3(row.before))&&same(id(after),p3(row.after)),"entire scoped before/after identities "+path);
   check(same(p3(row.before),p3(pubByPath[path].complete_source_parent))&&same(p3(row.after),p3(pubByPath[path].after)),"scoped derivation joins actual parent/current pins "+path);
   let f=before;for(const [i,e] of row.complete_edits.entries()){check(e.ordinal===i&&f.slice(e.offset,e.offset+e.before.length)===e.before,"exact full forward edit "+path+"#"+i);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
   check(f===after,"whole scoped forward "+path);let b=after;
   for(const e of row.complete_edits.slice().reverse()){check(b.slice(e.offset,e.offset+e.after.length)===e.after,"exact full inverse edit "+path+"#"+e.ordinal);b=b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length);}
   check(b===before,"whole scoped inverse "+path);
   scopedDerivations.push({path,before:p3(row.before),after:p3(row.after),complete_edits:row.complete_edits,whole_forward_equal:true,whole_inverse_equal:true});
  }
  const knownSchemas=["heptatorch.unified3963.actual-python-source.v1","heptatorch.unified3963.native-source-preparation.v1","heptatorch.unified3963.actual-source-qualification.v1"];
  for(const schema of knownSchemas)check(reportsRaw.includes(schema)||activateRaw.includes(schema)||commonRaw.includes(schema),"actual3963 report schema "+schema);
  const declMutations=[
   ["missing current row",d=>d.current_source_report.files.pop()],
   ["duplicate current path",d=>d.current_source_report.files[1].path=d.current_source_report.files[0].path],
   ["incorrect consumer count",d=>d.consumer_source_report.count--],
   ["parent content drift",d=>d.unchanged_parent3960_source_report.files[0].sha256="0".repeat(64)],
   ["unsorted checkout",d=>d.complete_checkout_closure.files.reverse()],
   ["incorrect complete byte census",d=>d.current_source_report.bytes++],
   ["source declaration promoted",d=>d.actual_CPython=true]
  ];
  for(const [name,mutate] of declMutations){const d=JSON.parse(JSON.stringify(inputSets));mutate(d);let failure=null;try{validateSets(d,counts);}catch(e){failure={name:e.name,message:e.message,stack:e.stack};}check(failure!==null,"NON_NATIVE declared-input refusal "+name);models.push({name,classification:"NON_NATIVE_SOURCE_DESCRIPTOR_MODEL_NOT_CPYTHON",rejected:true,complete_error_descriptor:failure});}
  function artifactModel(names){need(names.length===74&&new Set(names).size===74&&same(names.slice().sort(),artifact),"exact artifact model");}
  for(const [name,mutate] of [["missing physical parent report",x=>x.filter(p=>!p.includes("complete-parent3960-source"))],["extra artifact path",x=>x.concat("native/extra.json")],["renamed complete unit",x=>x.map((p,i)=>i===0?p+".renamed":p)]]){let failure=null;try{artifactModel(mutate(artifact.slice()));}catch(e){failure={name:e.name,message:e.message,stack:e.stack};}check(failure!==null,"NON_NATIVE archive refusal "+name);models.push({name,classification:"NON_NATIVE_EXACT_ARTIFACT_SET_MODEL_NOT_CPYTHON",rejected:true,complete_error_descriptor:failure});}
  const modules=[["reports",reports],["activation",activate],["activation-common",common],["exporter",exporter],["prepare",prepare],["build",build],["source-checker",checker],["installer",install],["installed-admit",admit]];
  const selected={reports:["declared_input_sets","hia_expected","hia_report","prepared_expected","preparation_report","public_projection","compare_public","apply_original_native_gate","admit_reports"],activation:["exact_artifact_population","admit","consume"],"activation-common":["validate_physical","qualification","validate_qualification","active_contract"],exporter:["source_plan","ensure_blob"],prepare:["prepare"],build:["source_admission"],"source-checker":["validate_two_layer_source_report","execute_original_parent_source"],installer:["install"],"installed-admit":["admit"]};
  for(const [role,defs] of modules)for(const name of selected[role]){need(defs[name],"full actual function "+role+"."+name);fullDefinitions.push({role,name,complete_utf8:defs[name],identity:id(defs[name])});}
  const wfJobs=[...finalWorkflow.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)],jobCounts={};
  for(let i=0;i<wfJobs.length;i++){const j=wfJobs[i];jobCounts[j[1]]=[...finalWorkflow.slice(j.index,wfJobs[i+1]?.index??finalWorkflow.length).matchAll(/^      - name:/gm)].length;}
  check(same(jobCounts,{source:3,native:43,source_receipts:5,source_admission:5}),"actual final workflow3/43/5/5 step populations");
  const publicContractPin=pubByPath[I.public_namespace+"/contract.json"].after;
  for(const p of [I.final_activation_contract,I.native_contract,publicContractPin])check(finalWorkflow.includes(p.sha256),"final workflow pins actual CLI contract "+p.path);
  check(same(N.source_contract,I.source_contract)&&same(N.source_checker,I.source_checker),"workflow native contract pins exact SOURCE contract and checker");
  check(same(publicContract.production_files[I.public_checker.path],I.public_checker),"workflow public contract pins complete public checker");
  has(finalWorkflow,[I.public_checker.path,"tools/current_runtime/main3908_unified_f64_cumsum_native_v1/prepare.py"],"actual SOURCE command entry paths");
  has(finalWorkflow,["needs: [source, source_receipts, source_admission]","needs.source.result == 'success'","needs.source_receipts.result == 'success'","needs.source_admission.result == 'success'","--kind 'training3963joint'"],"actual prerequisite execution edges");
  check(!/^    if: false$/m.test(finalWorkflow),"new workflow has automatic same-run gating, no qualification shortcut");
  return {schema:"heptatorch.public3963.finite-source-adapter-peer-result.v1",status:"PASS_FINITE_SOURCE_ADAPTER_AND_COMPLETE_INPUT_BINDINGS_ONLY",
   scope:{author_of_underlying3963_consumers:true,independent_of_public66_author:true,reviewed_public_adapters_against_complete_original_source_functions:true,original135_suite_executed:false,actual_CPython:false,actual_native:false,actual_Torch:false,whole64_graph_reexecuted:false,refs_written:false},
   checkpoint:I.checkpoint,final_activation_contract:I.final_activation_contract,final_workflow:I.final_workflow,
   complete_source_reads:reads,source_input_accesses:reads.length,source_read_callbacks:reads.filter(r=>r.mode==="complete_input_reader_callback").length,source_read_bytes:reads.filter(r=>r.mode==="complete_input_reader_callback").reduce((n,r)=>n+r.pin.bytes,0),
   complete_checks:checks,checks:checks.length,complete_declared_input_counts:counts,
   complete_preparation_repository_inputs:repo,complete_preparation_generated_inputs:outputs,complete_artifact_paths:artifact,
   complete_original_function_sources:fullDefinitions,complete_scoped_derivations:scopedDerivations,complete_NON_NATIVE_models:models,
   retained_original_public_population:publicContract.populations,complete_source_report_schemas:knownSchemas,
   qualification:"SOURCE_ONLY_ACTUAL_NATIVE_AND_TORCH_PENDING",final_gate_dynamic_profile_review:"AUX_OWNED_OUTSIDE_THIS_FINITE_REVIEW"};
 };
}
