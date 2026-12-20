function reviewCompleteOriginal35Coordinator(sources,U,UTF8,G) {
 const checks=[];
 function need(value,label,evidence){checks.push({ordinal:checks.length,label,pass:!!value,...(evidence===undefined?{}:{evidence})});if(!value)throw Error("complete original35 source review: "+label);}
 function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
 function identity(raw){return U.identity(raw);}
 const raw={};
 for(const name of Object.keys(sources).sort()){
  const v=sources[name];need(v&&typeof v.raw==="string","whole input exists "+name);
  need(v.pin&&/^[0-9a-f]{40}$/.test(v.pin.blob_sha)&&G.gitBlob(UTF8.encode(v.raw))===v.pin.blob_sha,"whole Git identity "+name);
  same(identity(v.raw),{bytes:v.pin.bytes,sha256:v.pin.sha256},"whole bytes and SHA256 "+name);raw[name]=v.raw;
 }
 need(Object.keys(raw).length===35,"thirty-five complete focused replay inputs");
 const parse=n=>JSON.parse(raw[n]);
 const ci=parse("coordinator_input"),ledger=parse("coordinator_ledger");
 const derive=new Function(raw.coordinator_deriver+"\nreturn deriveMain3908Original35Coordinator;")();
 const replay=derive(ci,U);
 need(JSON.stringify(replay,null,2)+"\n"===raw.coordinator_result,"entire 78-edit derivation result replay");
 need(replay.complete_current_coordinator===raw.coordinator_current,"entire generated coordinator source");
 need(replay.complete_edits.length===78&&ledger.complete_edits.length===78,"exact final edit population");
 same(replay.complete_edits,ledger.complete_edits,"complete production ledger exactly matches derivation");
 same(replay.complete_unchanged_definitions,ledger.complete_unchanged_definitions,"all complete unchanged definition identities");
 const old76=parse("prior76_derivation");
 need(old76.complete_edits.length===76,"preserved prior76 derivation");
 for(let i=0;i<76;i++)same(replay.complete_edits[i],old76.complete_edits[i],"unchanged original explicit coordinator edit "+i);
 same(replay.complete_changed_definitions.map(x=>x.name),["build_binding","cat_source_binding","public_f64_view_binding","runner_command","qualify_resource7","main"],"only six whole coordinator definitions changed");
 need(replay.complete_unchanged_definitions.length===17&&replay.complete_whole_inverse===true,"all17 whole definitions and full inverse");
 need(replay.original_groups===35&&replay.original_comparisons===16365&&replay.separate_original_F64_view_comparisons===1124,"full old35 and separate strict view obligations");
 for(const key of ["canonical800_modified","old_profile_globals_monkeypatched","original_numeric_functions_modified","native_executed","Torch_executed","CPython_executed"])need(replay[key]===false,"coordinator boundary "+key);
 need(replay.original_group_timeouts_unchanged===true&&replay.original_process_supervisor_unchanged===true,"complete original resource and process limits retained");
 function defs(text){
  const m=[...text.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b/gm)];
  return Object.fromEntries(m.map((x,i)=>[x[1],text.slice(x.index,m[i+1]?.index??text.length)]));
 }
 function assignmentBlock(text,name){
  const m=new RegExp("^"+name+"\\s*=","m").exec(text);need(m,"original constant present "+name);
  const start=m.index+name.length,next=/^(?:[A-Z_][A-Z_0-9]*\s*=|def |class )/m.exec(text.slice(start));
  return text.slice(m.index,next?start+next.index:text.length);
 }
 for(const name of ["FORWARD_PROOFS","WHEEL_PROOF","GROUPS","SUITE_TIMEOUT_SECONDS"])
  need(assignmentBlock(ci.complete_original_coordinator,name)===assignmentBlock(raw.coordinator_current,name),"entire original constant text "+name);
 function exactEdits(before,after,edits,label){
  let value=before;const steps=[];
  for(let i=0;i<edits.length;i++){
   const e=edits[i];need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after,label+" nontrivial full edit "+i);
   const count=value.split(e.before).length-1;need(count===e.count,label+" exact occurrence count "+i);
   if(e.complete_input)same(identity(value),e.complete_input,label+" complete input "+i);
   const previous=value,positions=[];let at=0;
   while((at=value.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
   value=value.split(e.before).join(e.after);
   if(e.original_character_offsets)same(positions,e.original_character_offsets,label+" complete offsets "+i);
   if(e.complete_output)same(identity(value),e.complete_output,label+" complete output "+i);
   let inverse=value;
   for(let j=positions.length-1;j>=0;j--){const pos=positions[j]+j*(e.after.length-e.before.length);
    need(inverse.slice(pos,pos+e.after.length)===e.after,label+" inverse slice "+i+"/"+j);
    inverse=inverse.slice(0,pos)+e.before+inverse.slice(pos+e.after.length);
   }
   need(inverse===previous,label+" whole coordinate inverse "+i);
   need(value.split(e.after).length-1===e.count&&value.split(e.after).join(e.before)===previous,label+" whole unique inverse "+i);
   steps.push({before:identity(previous),after:identity(value),count,complete_inverse:true});
  }
  need(value===after,label+" whole forward output");return steps;
 }
 const first=parse("helper_first_increment"),final=parse("helper_private_increment");
 exactEdits(first.before,first.after,[{...first.edit,count:1}],"whole phase-run report binding");
 need(final.complete_before===first.after,"private helper follows the exact first increment");
 const helperProof=exactEdits(final.complete_before,final.complete_after,final.complete_edits,"private Generator helper");
 need(final.complete_after===raw.helper_current&&final.complete_edits.length===8,"complete final helper and eight edits");
 const privateLedger=parse("private_controller_ledger");
 same(identity(raw.original_controller),privateLedger.original,"whole unchanged published Generator controller");
 same(identity(raw.private_controller),privateLedger.current,"whole separate private-run controller");
 const privateProof=exactEdits(raw.original_controller,raw.private_controller,privateLedger.complete_edits,"run-only controller");
 need(privateLedger.complete_edits.length===4,"only four whole private controller edits");
 const beforeDefs=defs(raw.original_controller),afterDefs=defs(raw.private_controller);
 same(Object.keys(beforeDefs),Object.keys(afterDefs),"all original controller definitions retained");
 same(Object.keys(beforeDefs).filter(n=>beforeDefs[n]!==afterDefs[n]),["main"],"run-only controller changes no original phase body");
 for(const name of ["source_phase","prepare_phase","run_phase","qualify_phase","custody_phase"])need(beforeDefs[name]===afterDefs[name],"entire original phase body "+name);
 for(const text of ['choices=("run",)','not sys.flags.isolated and not sys.flags.no_site','Path(sys.executable).absolute() == requested_python','complete_original_argv": list(sys.orig_argv)','source.apply(original, ledger["complete_edits"])','original_run_phase_body_unchanged": True'])
  need(raw.private_controller.includes(text),"explicit private-run evidence "+text);
 need(raw.private_controller.includes('HERE = Path(__file__).resolve().parents[1] / "main3908_generator131_v1"'),"private controller retains the exact original nineteen-file namespace");
 for(const text of ["PRIVATE_RUN_PATH","--torch-python","--controller-edits-sha256","complete_original_argv",'self.command("run")','CONTROLLER_TIMEOUT_SECONDS = {"qualify": 600, "custody": 600}'])need(raw.helper_current.includes(text),"complete helper evidence "+text);
 const oracleGuard="provenance = support['PROVENANCE']; assert provenance['status']=='PASS' and len(provenance['checks'])==11 and all(provenance['checks'].values())";
 need(raw.Torch_oracle.includes(oracleGuard)&&raw.Torch_oracle.indexOf(oracleGuard)<raw.Torch_oracle.indexOf("    for name in PLAN:"),"complete original eleven provenance predicate precedes original native case loop");
 need(/\bimport torch\b/.test(raw.Torch_support)&&raw.Torch_support.includes("importlib.metadata"),"original private oracle requires actual installed Torch and package metadata");
 const repair=parse("resource_repair");
 need(repair.complete_before!==repair.complete_after&&repair.complete_after===raw.resource_current,"entire Resource7 before/current body");
 const repairProof=exactEdits(repair.complete_before,repair.complete_after,repair.complete_edits,"Resource7 complete-proof JSON boundary");
 need(repair.complete_edits.length===1,"one inherited producer comparison changes");
 same(identity(repair.complete_before),repair.original,"original Resource7 identity");
 same(identity(repair.complete_after),repair.current,"current Resource7 identity");
 need(repair.complete_edits[0].before==="proof['complete_candidate_build_admission']==proofs[0]"&&repair.complete_edits[0].after==="_candidate.canonical(proof['complete_candidate_build_admission'])==_candidate.canonical(proofs[0])","whole producer proof retains every key and array index");
 const outer=replay.complete_edits[77];
 need(outer.scope==="qualify_resource7"&&outer.before==="report['complete_candidate_build_admission'] == current_proofs[0]"&&outer.after==="_candidate.canonical(report['complete_candidate_build_admission']) == _candidate.canonical(current_proofs[0])","whole outer proof has the same exact JSON boundary");
 need(raw.context.includes("proof_sink(admitted.proof)")&&raw.provider.includes("complete_original_public_build_readback"),"actual complete provider proof crosses the explicit context boundary");
 const contractInput=parse("contract_input");
 const generated=new Function(raw.contract_generator+"\nreturn generateMain3908CompleteCoordinatorContract;")()(contractInput,U);
 need(generated.raw===raw.contract_current,"entire final source contract regenerated");
 const spec=generated.contract,packagePaths=Object.keys(spec.package_files),originalPaths=Object.keys(spec.original_files);
 need(packagePaths.length===117&&originalPaths.length===285&&spec.complete_source_file_count===402,"all current and original complete source populations");
 need(spec.unchanged_existing_source_files===105&&spec.explicitly_repaired_existing_source_files===1,"one explicit inherited change and105 unchanged files");
 need(spec.candidate_units===64&&spec.candidate_calls===43583&&spec.candidate_actual_relocations===32732,"only original main3908 object/call/relocation population");
 const oldInputs=[...contractInput.published_candidate87,...contractInput.published_generator19];
 let unchanged=0;
 for(const row of oldInputs){
  const actual=spec.package_files[row.path],old={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};
  need(!!actual,"all old complete current paths present "+row.path);
  if(row.path===repair.path){same({bytes:row.bytes,sha256:row.sha256},repair.original,"Resource7 beforeimage is the published source");same(actual,Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,contractInput.complete_existing_boundary_repair[k]])),"exact Resource7 replacement pin");}
  else{same(actual,old,"whole unchanged inherited source "+row.path);unchanged++;}
 }
 need(unchanged===105,"exact unchanged inherited source count");
 for(const row of contractInput.complete_new_files){
  same(identity(row.complete_raw),{bytes:row.bytes,sha256:row.sha256},"complete new source body "+row.path);
  same(spec.package_files[row.path],{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256},"new source identity in final contract "+row.path);
 }
 const production=parse("production_roster"),expectedPublished=[...contractInput.complete_new_files.map(x=>({path:x.path,blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256})),
  {path:"tests/main3908_original35_candidate_v1/coordinator-contract.json",...sources.contract_current.pin},
  {path:".github/workflows/hia-main3908-original35-complete-source-preflight.yml",...sources.workflow_current.pin},
  contractInput.complete_existing_boundary_repair];
 same(production.files,expectedPublished,"all fourteen final production outputs");
 need(production.new_paths===13&&production.existing_paths_changed===1&&production.native_or_Torch_executed===false,"publication shape does not transfer runtime qualification");
 const tree=parse("before_tree"),commit=JSON.parse(tree.complete_commit_raw),trees=new Map();
 need(commit.sha===tree.publication_head&&commit.tree.sha===tree.root_tree,"whole fixed current commit/tree");
 for(const row of tree.complete_directory_responses){
  const value=JSON.parse(row.raw);need(value.sha===row.sha&&value.truncated===false&&Array.isArray(value.tree),"complete tree response "+row.path);
  need(!trees.has(row.path),"unique complete tree "+row.path);trees.set(row.path,value);
 }
 need(trees.size===83&&trees.get("").sha===tree.root_tree,"all83 current complete directories");
 const expectedBefore={...spec.original_files,...Object.fromEntries(oldInputs.map(x=>[x.path,x]))};
 need(Object.keys(expectedBefore).length===391&&tree.complete_path_count===391,"exact285 original plus106 inherited beforepaths");
 for(const[path,row]of Object.entries(expectedBefore)){
  const at=path.lastIndexOf("/"),dir=path.slice(0,at),base=path.slice(at+1),parent=trees.get(dir);
  need(parent&&parent.tree.filter(x=>x.path===base).length===1,"one current complete path "+path);
  const actual=parent.tree.find(x=>x.path===base);
  need(actual.type==="blob"&&actual.sha===row.blob_sha&&actual.size===row.bytes,"current before whole identity "+path);
  same(actual,tree.complete_actual_paths[path],"complete recorded before row "+path);
 }
 for(const[path,body]of trees){
  if(path==="")continue;const at=path.lastIndexOf("/"),parent=trees.get(at<0?"":path.slice(0,at)),name=path.slice(at+1);
  need(parent&&parent.tree.some(x=>x.path===name&&x.type==="tree"&&x.sha===body.sha),"complete directory linked to fixed parent "+path);
 }
 const wi=parse("workflow_input");
 need(wi.complete_checker===raw.source_checker&&wi.complete_contract===raw.contract_current,"workflow consumes final complete checker and contract");
 const wr=new Function(raw.workflow_generator+"\nreturn generateMain3908CompleteSourceWorkflow;")()(wi,U);
 need(wr.raw===raw.workflow_current&&JSON.stringify(wr.derivation,null,2)+"\n"===raw.workflow_derivation,"entire workflow and six inverse edits regenerated");
 const w=wr.derivation;
 need(w.complete_edits.length===6&&w.source_step_count===4&&w.whole_forward_and_two_inverses===true,"exact whole original workflow derivation");
 same(w.current_checkout_paths,[...packagePaths,...originalPaths,"tests/main3908_original35_candidate_v1/coordinator-contract.json"].sort(),"all403 sparse paths match complete manifest plus contract");
 need(raw.workflow_current.includes('path: "current35"')&&raw.workflow_current.includes('path: ".original35-parent"'),"source-only checkout roots are disjoint");
 need(raw.workflow_current.includes('if: always()')&&raw.workflow_current.includes('timeout-minutes: 15')&&raw.workflow_current.includes('actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'),"bounded source gate and always failure preservation");
 for(const text of [
  'len(ledger["complete_edits"]) == 78',
  '["build_binding", "cat_source_binding", "public_f64_view_binding",',
  'def complete_proof_JSON_controls(',
  'ast.Expression(body=copy.deepcopy(found[0]))','fresh != serialized',
  'evaluate(serialized) == [True, True]','range(7)',
  'for key in ("bytes", "sha256")',
  'list(reversed(value["image_physical_facts"]["a"]["physical"]))',
  'def private_run_source_controls(','sys.addaudithook(audit)',
  'for name in coordinator.GROUPS:',
  'compile(raw, str(repository / path), "exec", dont_inherit=True, optimize=0)',
  'complete source report artifact-input readback','len(raw) <= 1048576',
  '"native_executed": False','no process, Torch, connection or FFI activity',
  'every actual repository module import belongs to the fixed complete manifest'
 ])need(raw.source_checker.includes(text),"complete CPython source requirement "+text);
 need(raw.source_checker.includes('parse_constant=lambda token:')&&raw.source_checker.includes('object_pairs_hook=unique'),"precise JSON integers and unique fields retained by real CPython");
 need(!raw.source_checker.includes("float(")&&!raw.source_checker.includes("subprocess.run("),"source checker does not coerce physical integers or launch processes");
 need(raw.package_binder.includes('set(roles) == {"inherited_candidate87", "published_generator19", "new_coordinator"}')&&raw.package_binder.includes('not set(spec["original_files"]).intersection(spec["package_files"])'),"source binder uses final disjoint roles");
 need(raw.package_binder.includes('"st_mtime_ns", "st_ctime_ns", "st_nlink"')&&raw.package_binder.includes('row(before) == row(opened) == row(closed) == row(filename.lstat())'),"all seven physical source fields remain exact before/open/close/after");
 const cat=parse("cat_model");
 need(cat.source.sha256===spec.candidate_source.sha256&&cat.canonical_source.sha256==="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","cat bridge keeps actual main3908 and original800 domains separate");
 need(cat.numerical_qualification_transferred===false&&cat.original_four_actual_packets_and_expanded_capacity_required===true,"cat model does not transfer original numerical qualification");
 const history=parse("source_history");
 need(history.private_Generator_defect.status==="CONFIRMED_SOURCE_ONLY_NO_PROCESS_EXECUTED"&&history.Resource7_defect.status==="CONFIRMED_SOURCE_ONLY_NO_CASE_EXECUTED"&&history.actual_new_CPython_executed===false,"all prior source blockers preserved without fabricated runtime failure");
 need(raw.readme.includes("These are source obligations, not completed runtime results.")&&raw.readme.includes("other 105 inherited files are unchanged")&&raw.readme.includes("all 78 edits"),"published scope distinguishes obligations and one explicit inherited repair");
 return{schema:"heptatorch.main3908.original35.complete-coordinator-source-review.v1",
  status:"PASS_COMPLETE_ORIGINAL35_COORDINATOR_SOURCE_CONSTRUCTION_ONLY",
  complete_checks:checks,checks:checks.length,failed_checks:0,
  complete_focused_inputs:Object.fromEntries(Object.entries(sources).map(([name,v])=>[name,v.pin])),
  complete_production_files:production.files,
  complete_current_tree:{head:tree.publication_head,root_tree:tree.root_tree,paths:391,directories:83,all_before_paths_equal:true},
  original35_comparison_obligations:16365,original_groups:35,
  separate_F64_view_comparison_obligations:1124,separate_F64_view_native_sessions:1175,
  final_coordinator_edits:78,unchanged_complete_definitions:17,
  private_run_controller_edits:privateProof.length,private_helper_edits:helperProof.length,
  Resource7_producer_edits:repairProof.length,complete_existing_unchanged:105,complete_existing_repaired:1,
  complete_current_package_files:117,complete_original_dependency_files:285,
  complete_source_inputs:402,complete_source_input_bytes:spec.complete_source_bytes,
  complete_new_workflow_steps:4,exact_private_Torch_provenance_preserved_in_source:true,
  complete_proof_JSON_controls_in_real_CPython_preflight:true,
  actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false,
  archives_decoded:false,canonical800_changed:false,original_numeric_or_resource_predicates_relaxed:false,
  runtime_qualification:"HOLD_ACTUAL_GENERATOR_PREREQUISITES_AND_ALL_ORIGINAL_NUMERICAL_RUNS"};
}
