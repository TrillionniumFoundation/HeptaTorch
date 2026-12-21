async function reviewOptimizer3924Joint(fixed,readWhole,U,G) {
 const checks=[],reads=[],cache=new Map(),sources=new Map();
 const need=(ok,label)=>{if(!ok){const error=Error(label);error.complete_checks=checks.slice();error.complete_source_reads=reads.slice();throw error;}checks.push({label,passed:true,scope:"SOURCE"});};
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const identityEqual=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function read(pin,label) {
  need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)
    &&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=2000000,"full bounded source pin "+label);
  let raw;
  if(cache.has(pin.blob_sha))raw=cache.get(pin.blob_sha);
  else {raw=await readWhole(pin);need(typeof raw==="string","whole UTF8 SOURCE "+label);cache.set(pin.blob_sha,raw);}
  need(identityEqual(id(raw),pin),"whole Git/bytes/SHA256 "+label);
  reads.push({ordinal:reads.length,label,pin:{...pin},identity:id(raw)});
  if(pin.path)sources.set(pin.path,raw);
  return raw;
 }
 const contract=JSON.parse(await read(fixed.contract,"public interface contract"));
 const native=JSON.parse(await read(fixed.native_contract,"frozen native contract"));
 const workflow=await read(fixed.workflow,"complete new workflow");
 const generator=await read(fixed.workflow_generator,"workflow constructor");
 const workflowInput=JSON.parse(await read(fixed.workflow_input,"whole workflow source input"));
 const workflowExpected=JSON.parse(await read(fixed.workflow_expected,"whole workflow expected result"));
 for(const [path,pin]of Object.entries(contract.production_files))await read({path,...pin},"production "+path);
 for(const [path,pin]of Object.entries(contract.basis_files))await read({path,...pin},"basis "+path);
 need(contract.schema==="heptatorch.public.optimizer3924.native-interface-contract.v1","public SOURCE schema");
 need(eq(contract.candidate_source,{bytes:12901676,sha256:"ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293"}),"unique3924 complete source");
 need(eq(contract.source_population,{core_functions:3924,objects:64,all_calls:43728,external_calls:32638,probe_external_calls:32645,changed_units:14,whole_unchanged_units:50}),"full new population");
 for(const name of ["actual_native_qualified","actual_Module_Torch_qualified","actual_Optimizer_Torch_qualified","old_image_qualification_transferred"])need(contract[name]===false,"public qualification remains false "+name);
 need(native.native_execution_enabled===false&&native.actual_source_qualification===null&&native.actual_native_image===null,"lowlevel remains disabled without actual SOURCE");
 need(native.source_publication==="16dcd48c6f5a58fcfd2dc81f234ea73c3157be76"&&eq(native.candidate_source,contract.candidate_source),"real3924 SOURCE publication");
 need(native.strict_external_call_limit===32768,"strict32768 unchanged");
 need(eq(native.owners_probe,{bytes:native.owners_probe_complete_storage_pin.bytes,sha256:native.owners_probe_complete_storage_pin.sha256}),"exact complete Owner/probe identity and storage join");
 need(Object.keys(native.owners_probe).join(",")==="bytes,sha256"||Object.keys(native.owners_probe).sort().join(",")==="bytes,sha256","complete Owner/probe identity excludes storage locator");
 const m=JSON.parse(await read(contract.complete_derivation,"complete derivation manifest"));
 let ledgerRaw="",at=0;
 for(let n=0;n<m.parts.length;n++){
   const p=m.parts[n];need(p.ordinal===n&&p.offset===at&&p.bytes<=600000,"contiguous complete source piece "+n);
   const raw=await read(p,"full derivation piece "+n);ledgerRaw+=raw;at+=p.bytes;
 }
 need(identityEqual(id(ledgerRaw),m.whole),"entire logical ledger identity from all physical pieces");
 const ledger=JSON.parse(ledgerRaw),derivations=[];
 for(const r of ledger.rows){
  need(identityEqual(id(r.before.complete_utf8),r.before)&&identityEqual(id(r.after.complete_utf8),r.after),"whole before/after "+r.label);
  let forward=r.before.complete_utf8;
  for(let n=0;n<r.complete_edits.length;n++){
   const e=r.complete_edits[n];need(e.ordinal===n&&Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact before coordinate "+r.label+"/"+n);
   forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);
  }
  need(forward===r.after.complete_utf8,"whole forward "+r.label);
  let inverse=r.after.complete_utf8;
  for(const e of [...r.complete_edits].reverse()){
   need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact after coordinate "+r.label+"/"+e.ordinal);
   inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
  }
  need(inverse===r.before.complete_utf8,"whole inverse "+r.label);
  if(r.current)need(sources.get(r.path)===r.after.complete_utf8,"entire current production "+r.path);
  derivations.push({label:r.label,path:r.path,current:r.current,before:id(r.before.complete_utf8),after:id(r.after.complete_utf8),edits:r.complete_edits.length,whole_inverse:true});
 }
 need(ledger.rows.length===19&&ledger.rows.reduce((n,r)=>n+r.complete_edits.length,0)===116,"all19 derivations and116 edits");
 for(const row of ledger.unchanged_complete_files)need(identityEqual(id(sources.get(row.path)),row.whole_before_and_after),"whole original lowlevel body unchanged "+row.path);
 need(ledger.unchanged_complete_files.length===5,"five whole original lowlevel sources");
 const runtime=ledger.rows.find(r=>r.label==="Module Runtime to own3924 Runtime");
 function directMethods(raw){
  const lines=raw.split("\n"),out={},occurrences={};let current=null;
  for(let i=0;i<lines.length;i++){
   const cls=/^class ([A-Za-z_][A-Za-z_0-9]*)\b/.exec(lines[i]);
   if(cls){current=cls[1];continue;}
   if(/^\S/.test(lines[i])){current=null;continue;}
   const method=current&&/^    def ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(lines[i]);
   if(method){
    let end=i+1;
    while(end<lines.length&&(!lines[end].trim()||/^ {8}|^\t/.test(lines[end])))end++;
    const stem=current+"."+method[1],ordinal=occurrences[stem]||0;occurrences[stem]=ordinal+1;
    const name=stem+"#"+ordinal;need(!(name in out),"ordered lexical direct definition "+name);
    let start=i;while(start>0&&/^    @/.test(lines[start-1]))start--;
    out[name]=lines.slice(start,end).join("\n");
   }
  }
  return out;
 }
 const beforeMethods=directMethods(runtime.before.complete_utf8),afterMethods=directMethods(runtime.after.complete_utf8);
 need(eq(Object.keys(beforeMethods),Object.keys(afterMethods))&&Object.keys(afterMethods).length===123,"123 complete Module lexical direct definitions; actual AST is future CPython gate");
 for(const name of Object.keys(beforeMethods))if(name!=="Runtime._load#0")need(beforeMethods[name]===afterMethods[name],"complete unchanged Owner/Tensor method "+name);
 need(Object.keys(afterMethods).filter(x=>x.startsWith("Tensor.")).length===50&&Object.keys(afterMethods).filter(x=>x.startsWith("Runtime.")).length===72&&Object.keys(afterMethods).filter(x=>x.startsWith("NativeError.")).length===1,"50/72/1 exact Module class locations including grad getter/setter");
 need(afterMethods["Tensor.grad#0"].trimStart().startsWith("@property\n")&&afterMethods["Tensor.grad#1"].trimStart().startsWith("@grad.setter\n"),"complete original grad getter/setter order and decorators");
 need(eq(contract.actual_gate.direct_runtime_class_methods,{Tensor:50,Runtime:72,NativeError:1,total:123,nested_pairs_excluded:true,same_name_definitions_preserved_by_occurrence:true}),"contract whole Module method-definition census agrees with both complete bodies");
 const installed=contract.installed_package;
 need(Object.keys(installed).length===22,"all22 installed files");
 for(const [target,pin]of Object.entries(installed))need(identityEqual(id(sources.get(pin.path)),pin),"whole installed source "+target);
 need(installed["heptatorch/nn.py"].blob_sha==="f847901c46af4f83a0fe0e1c08baf9b00f3804f4","complete original Module/Parameter implementation");
 const spec=JSON.parse(sources.get(installed["heptatorch/profiles/optimizer-state-source-spec.json"].path));
 const pending=JSON.parse(sources.get(installed["heptatorch/profiles/optimizer-state-runtime.json"].path));
 const nativeTemplate=sources.get(installed["heptatorch/profiles/optimizer-native-source-contract.json"].path);
 need(nativeTemplate===cache.get(fixed.native_contract.blob_sha),"exact immutable native template");
 need(eq(spec.source,contract.candidate_source)&&spec.native_image===null&&spec.source_only===true&&pending.activation===null&&pending.native===null,"own3924 pending Runtime profile");
 need(eq(spec.new_population,{core_functions:3924,all_calls:43728,external_calls:32638,probe_external_calls:32645,changed_units:14,whole_unchanged_units:50}),"Runtime source population agrees");
 need(spec.original_limits.strict_external_calls===32768&&spec.original_limits.request_bytes===1048576&&spec.original_limits.stack_bytes===8388608,"original wire/external/stack caps");
 need(Object.keys(contract.optimizer_sources).length===11,"all11 fixed optimizer source bodies");
 for(const [name,pin]of Object.entries(contract.optimizer_sources)){
  const raw=sources.get(pin.path);need(identityEqual(id(raw),pin),"unchanged public state body "+name);
  const relative=pin.path.split("/package/heptatorch/")[1];
  need(eq(spec.optimizer_sources[relative],{bytes:pin.bytes,sha256:pin.sha256}),"Runtime full optimizer binding "+name);
 }
 const prefix="tests/public_tensor_optimizer_main3908_v1/";
 const scenarios=sources.get(prefix+"scenarios.py"),caseBlock=scenarios.match(/CASE_NAMES = \(([\s\S]*?)\n\)/);
 need(caseBlock!==null,"complete literal scenario declaration");
 const cases=[...caseBlock[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]);
 need(eq(cases,contract.shared_scenarios)&&cases.length===15,"exact15 shared scenario order");
 for(const word of ["state-read-does-not-sync-config","same-group-duplicates-warning","adamw-load-numeric-step","Module-and-optimizer-roundtrip","ordered-groups-after-missing-lr"])need(cases.includes(word),"concrete public scenario "+word);
 const reader=sources.get(prefix+"readback.py");
 for(const phrase of ['len(records)==len(commands)','magic in (b"HTORCH03",b"HTOPT067")','commands[0][0] in (71,72,79)','mask in ((0,1) if algorithm==0 else (0,14,30))','1<=first<=last+1','[71,72,73,79,60201,60202]','one complete raw-wire state-read purity observation'])need(reader.includes(phrase),"actual saved-wire predicate "+phrase);
 need(!reader.includes("len(records)==count"),"corrected actual reader bound count");
 const upstream=ledger.history.upstream_original_empty_bootstrap;
 need(identityEqual(id(upstream.complete_utf8),upstream)&&upstream.blob_sha==="857774f2693a6ef9b95cc1a8888bc3ac0fe7faa9","whole Root corrected Module empty-bootstrap reader");
 for(const phrase of ['type(frame_index) is int and frame_index==0','response==struct.pack("<8s3Q",b"HTORSP03",3,0,0)','frame_index=index,response=response','(0<count<=16383 or initial_empty)'])need(reader.includes(phrase),"exact contextual original bootstrap boundary "+phrase);
 need(eq(contract.actual_gate.original_initial_empty_Owner_bootstrap,{frame_index:0,request_magic:"HTORCH03",request_count:0,request_bytes:32,reserved:0,response_magic:"HTORSP03",response_version:3,response_status:0,response_records:0,response_bytes:32,later_empty_frames_allowed:false,wide_optimizer_empty_requests_allowed:false}),"complete exact empty bootstrap metadata boundary");
 const protocolControls=sources.get(prefix+"native_source_controls.py");
 for(const name of ["original-saved-owner-success-branch","saved-owner-foreign-source","saved-owner-incomplete-exit","saved-owner-missing-frame","saved-owner-wrong-frame-pid","one-MiB-payload-bound","complete-state-","clear-config-rebind-one-original-frame"])need(protocolControls.includes(name),"concrete pending CPython NON_NATIVE control "+name);
 need(!/^import (?:subprocess|torch)|^from (?:subprocess|torch)/m.test(protocolControls),"packet controls do not import actual process/Torch");
 for(const name of ["exact-initial-empty-bootstrap","empty-later-frame","empty-bool-frame-index","empty-wide-header","empty-refusal-response","empty-response-tail","initial-empty-bootstrap-complete-saved-owner"])need(protocolControls.includes(name),"necessary contextual NON_NATIVE bootstrap control "+name);
 const common=sources.get(prefix+"native_common.py"),checker=sources.get(prefix+"native_check_source.py");
 for(const phrase of ["ast.ClassDef","Runtime._load","controls.run(sources,archived[\"complete_sources\"])","protocol.run(C,inputs,spec)","complete_inputs_after=inputs.recheck()","SOURCE cannot grant prior image"])need(checker.includes(phrase),"executable SOURCE checker boundary "+phrase);
 need(common.includes('sys.flags.isolated and sys.flags.no_site')&&common.includes('"st_nlink"'),"actual CPython isolation and7 physical fields");
 const worker=sources.get(prefix+"worker.py"),run=sources.get(prefix+"run.py"),installer=sources.get("tools/public_tensor_optimizer_main3908_v1/install.py");
 const torch=JSON.parse(sources.get(contract.pinned_Torch_complete_source_bundle.path));
 need(torch.tag==="v2.15.0"&&torch.files.length===4&&contract.pinned_Torch_source_files.length===4,"four full fixed original Torch source files");
 for(let i=0;i<4;i++){const r=torch.files[i];need(identityEqual(id(r.body),r)&&eq(contract.pinned_Torch_source_files[i],Object.fromEntries(Object.entries(r).filter(([k])=>k!=="body"))),"whole fixed Torch source "+r.path);}
 for(const phrase of ['"2.15.0+cpu"','"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"','len(provenance["checks"])==11','torch.get_num_threads()==1','complete_original_Torch_optimizer_sources'])need(worker.includes(phrase),"actual reference provenance "+phrase);
 need(run.includes('left==right')&&run.includes('len(report["complete_comparisons"])==30')&&run.includes('raw==b""')&&run.includes('S.execute(argv,process_root,600,cwd=ROOT)'),"30 exact comparisons with original supervisor and stderr");
 need(installer.includes('dtype_before=old.finish(ctx)')&&installer.includes('os.replace(temporary,target)')&&installer.indexOf('dtype_before=old.finish(ctx)')<installer.indexOf('os.replace(temporary,target)'),"complete dtype custody before one atomic init extension");
 need(installer.includes('actual_ELF_relocation_rows_per_cold"]==32638')&&installer.includes('Module_application_qualified"] is False')&&installer.includes('Optimizer_application_qualified"] is False'),"own low-level gate does not grant public qualification");
 const toolConfig=JSON.parse(sources.get("tools/current_runtime/main3908_optimizer_native_v1/toolchain-contract.json"));
 const tool=sources.get("tools/current_runtime/main3908_optimizer_native_v1/toolchain.py");
 need(toolConfig.no_archived_runtime_inputs===true&&toolConfig.fresh_runtime_input_copies===427&&toolConfig.upstream_support_sources===413,"fresh toolchain source input closure");
 need(eq(toolConfig.native_tools,native.tools)&&toolConfig.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548","exact original tool identities and upstream");
 need(tool.includes('PHASES=("bootstrap","session","runtime")')&&tool.includes('never reuse an attempted phase')&&tool.includes('terminal["native_source_qualification"]==native["actual_source_qualification"]'),"exact sequential fresh tool phases and prior complete terminals");
 for(const value of ["PASS_NATIVE_TOOLCHAIN_BUILD_ONLY","PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY","PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD","original complete native process birth","whole actual executed tool identity","strict original session tool stderr"])need(tool.includes(value),"full original tool process/readback predicate "+value);
 const rebuild=new Function(generator+"\nreturn buildOptimizer3924Workflow;")()(workflowInput,U,G);
 need(eq(rebuild,workflowExpected)&&rebuild.workflow===workflow,"whole deterministic workflow reconstruction");
 need(rebuild.report.original_native_steps===32&&rebuild.report.native_steps===42&&rebuild.report.source_steps===3,"32 old and10 added native steps; SOURCE3");
 need(workflow.includes("    needs: source\n    if: false\n")&&workflow.includes("    timeout-minutes: 15\n")&&workflow.includes("    timeout-minutes: 360\n"),"source first and explicit disabled native");
 for(const root of ["/pyproject.toml","/tools/","/tests/","/compatibility/","/validation/","/reports/public_tensor_optimizer_main3908_v1/"])need(workflow.includes("            "+root+"\n"),"complete explicit checkout source root "+root);
 need(!workflow.includes("GH_RECEIPT_TOKEN"),"no export token in training pipeline");
 const result={schema:"heptatorch.optimizer3924.joint-source-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY",
  actual_Python:false,actual_compiler:false,actual_native:false,actual_Torch:false,native_image:null,
  qualification_inherited:false,full_Optimizer_qualified:false,full_Module_qualified:false,
  complete_checks:checks,checks:checks.length,complete_source_reads:reads,
  distinct_source_objects:cache.size,complete_source_bytes:[...cache.values()].reduce((n,r)=>n+U.identity(r).bytes,0),
  source_contract:fixed.contract,native_contract:fixed.native_contract,workflow:fixed.workflow,
  complete_derivation_results:derivations,whole_original_files:ledger.unchanged_complete_files,
  complete_lexical_direct_method_names:Object.keys(afterMethods),actual_AST_pending:true,
  installed_files:Object.keys(installed),shared_scenarios:cases,planned_exact_reference_comparisons:30,
  complete_workflow_source_report:rebuild.report,
  remaining_actual:["isolated CPython SOURCE/packet/interface controls","Root exact own3924 SOURCE qualification and native activation",
    "fresh compiler and image16 tool phases","two new cold images/ELF/stack/Owner/low-level Torch gate",
    "two actual public Module/Parameter/optimizer workers and complete fixed Torch15 comparisons"],
  no_old_image_reused:true};
 return result;
}