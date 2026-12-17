function parseOriginalSteps(raw) {
 const lines=raw.split("\n"),starts=[];for(let i=0;i<lines.length;i++)if(/^      - name: /.test(lines[i]))starts.push(i);
 const scalar=x=>x==="true"?true:x==="false"?false:/^[0-9]+$/.test(x)?Number(x):/^".*"$/.test(x)?JSON.parse(x):x;
 const rows=[];
 for(let si=0;si<starts.length;si++){
  const lo=starts[si],hi=starts[si+1]??lines.length;
  const offset=n=>lines.slice(0,n).join("\n").length+(n?1:0);
  const source=raw.slice(offset(lo),hi<lines.length?offset(hi):raw.length),o={};
  let i=lo;while(i<hi){
   const m=/^(      - |        )([a-zA-Z0-9_-]+):(?: (.*))?$/.exec(lines[i]);
   if(!m){if(lines[i].trim())throw Error("unparsed original step "+i+":"+lines[i]);i++;continue;}
   const key=m[2],value=m[3]??"";i++;
   if(value==="|"){
    const body=[];while(i<hi&&(!lines[i].trim()||/^          /.test(lines[i])))body.push(lines[i++].slice(10));
    o[key]=body.join("\n").replace(/\n*$/,"\n");continue;
   }
   if(value!==""){o[key]=scalar(value);continue;}
   const obj={};while(i<hi){
    const n=/^          ([a-zA-Z0-9_-]+):(?: (.*))?$/.exec(lines[i]);if(!n){if(!lines[i].trim()){i++;continue;}break;}
    const nk=n[1],nv=n[2]??"";i++;
    if(nv==="|"){const body=[];while(i<hi&&(!lines[i].trim()||/^            /.test(lines[i])))body.push(lines[i++].slice(12));obj[nk]=body.join("\n").replace(/\n*$/,"\n");}
    else obj[nk]=scalar(nv);
   }
   o[key]=obj;
  }
  rows.push({line:lo+1,source,object:o});
 }
 return rows;
}
function auditShortDiscovery(data, identity, whole, definitions, parseSteps=parseOriginalSteps) {
 const checks=[], need=(ok,message)=>{if(!ok)throw Error(message);checks.push(message);};
 const canonical=x=>JSON.stringify(x), eq=(a,b)=>canonical(a)===canonical(b);
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 const files=Object.fromEntries(data.files.map(row=>[row.path,row]));
 const fixed=Object.fromEntries(data.fixed.map(row=>[row.path,row]));
 const source=path=>(files[path]||fixed[path]).content;
 for(const row of [...data.files,...data.fixed])need(eq(identity(row.content),pin(row)),"whole input "+row.path);
 need(data.files.length===13&&data.fixed.length===107,"13 complete production and107 fixed whole sources");
 const p="tools/current_runtime/linker_short_entry_v1/",wp=".github/workflows/hia-linker-short-entry-discovery.yml",
       lp=".github/workflows/hia-linker-short-entry-discovery-edits.json";
 const wf=JSON.parse(source(wp)),wfl=JSON.parse(source(lp)),job=wf.jobs["linker-short-entry-discovery"],steps=job.steps;
 const dl=JSON.parse(source(p+"discovery-source-edits.json")),contract=JSON.parse(source(p+"source-contract.json"));
 const rootContract=JSON.parse(data.rootFiles.find(r=>r.path===p+"source-contract.json").content);
 for(const r of data.rootFiles.filter(r=>r.path!==p+"source-contract.json"))need(source(r.path)===r.content,"complete unchanged root source "+r.path);
 need(Object.keys(contract.fixed_inputs).length===13,"13 non-circular source preflight inputs");
 const copy=JSON.parse(JSON.stringify(contract));copy.fixed_inputs=rootContract.fixed_inputs;
 need(eq(copy,rootContract),"only one additional fixed reader in whole original contract");
 need(Object.keys(contract.fixed_inputs).filter(n=>!(n in rootContract.fixed_inputs)).join()==p+"discovery.py","exact additional discovery path");
 for(const [path,expected]of Object.entries(contract.fixed_inputs))need(eq(identity(source(path)),expected),"whole contract pin "+path);
 const inv=[];
 need(dl.records.length===2,"two complete source before-images");
 for(const r of dl.records){
  whole(r,source(r.path),r.path);need(eq(identity(r.original_source),r.original),"complete original source "+r.path);
  if(r.original_physical_source_required)need(source(r.parent_path)===r.original_source,"whole physical parent "+r.parent_path);
  if(r.path.endsWith(".py")){
   const old=definitions(r.original_source),current=definitions(source(r.path));
   need(!/^\s*@/m.test(r.original_source)&&!/^\s*@/m.test(source(r.path)),"no decorator omitted by source-only lexical census");
   const rows=v=>Object.fromEntries(Object.entries(v).map(([k,x])=>[k,identity(x.body)]));
   need(eq(rows(old),r.complete_original_definitions)&&eq(rows(current),r.complete_current_definitions),"all complete qualified definitions "+r.path);
   for(const [name,fact]of Object.entries(r.preserved_complete_definitions))
    need(old[name].body===current[name].body&&eq(identity(current[name].body),fact),"whole protected definition "+name);
  }
  inv.push({path:r.path,original:r.original,current:r.derived,edits:r.edits.length,positions:r.positions.length,
   original_definitions:r.complete_original_definitions||null,current_definitions:r.complete_current_definitions||null,
   protected:r.preserved_complete_definitions||null});
 }
 const parentSteps=parseSteps(data.originalWorkflow);
 need(parentSteps.length===22&&eq(identity(data.originalWorkflow),pin(wfl.original_workflow_source)),"complete original22-step workflow");
 need(wfl.record.original_source===data.originalWorkflow,"whole exact original workflow before-image");
 whole(wfl.record,source(wp),wp);
 need(job["timeout-minutes"]===360&&job["runs-on"]==="ubuntu-24.04"&&steps.length===14,"original360-minute Ubuntu24.04 budget and14 stages");
 need(eq(steps[0],parentSteps[0].object)&&eq(steps[1],parentSteps[1].object),"both entire original checkout steps");
 need(steps[1].with.ref==="f33d8da316de8fdf27b504371f1a5310997ff548","exact original upstream source commit");
 need(eq(wf.on.push.paths,[p+"**",wp,lp])&&Object.keys(wf.jobs).length===1,"isolated namespace trigger and one discovery job");
 need(eq(job.env,{ATEN_CPU_CAPABILITY:"avx2",OMP_NUM_THREADS:"1",MKL_NUM_THREADS:"1",OPENBLAS_NUM_THREADS:"1",PYTHONDONTWRITEBYTECODE:"1"})
      &&eq(job.defaults,{run:{shell:"bash"}}),"complete original execution environment");
 for(const item of wfl.complete_step_inverses){
  need(item.original_yaml_step===parentSteps[item.original_step].source,"exact complete original YAML step bytes "+item.original_step);
  need(item.record.original_source===parentSteps[item.original_step].object.run,"entire original retained step "+item.original_step);
  whole(item.record,steps[item.current_step].run,item.record.path);
 }
 need(wfl.complete_step_inverses.length===3,"three complete bootstrap/archive/finalizer step inverses");
 need(wfl.complete_original_checkout_yaml.every((s,i)=>s===parentSteps[i].source),"both whole original checkout YAML byte slices");
 need(wfl.complete_original_upload_yaml.every((s,i)=>s===parentSteps[19+i].source),"both whole original upload YAML byte slices");
 for(let i=0;i<2;i++){
  const old=JSON.parse(JSON.stringify(parentSteps[19+i].object));
  for(const key of ["name","path"])old.with[key]=old.with[key].replaceAll("hia-typed-view-coexistence2492","hia-linker-short-entry-discovery");
  need(eq(old,steps[11+i]),"whole original upload/retry contract "+i);
 }
 need(steps[13].if===parentSteps[21].object.if&&eq(steps[13].env,parentSteps[21].object.env),
      "unchanged artifact finalization outcomes and identity inputs");
 const match=/\bpins = (\{[\s\S]*?\n\})\ndef fact\(/.exec(steps[2].run);
 need(!!match,"one complete literal source pin map");
 const pins=JSON.parse(match[1]);
 need(Object.keys(pins).length===118&&eq(pins,wfl.current_literal_pins),"all118 literal pins and exact ledger equality");
 need((steps[2].run.match(/\bpins = /g)||[]).length===1,"entire literal source-map census");
 for(const [path,fact]of Object.entries(pins))need(eq(identity(source(path)),fact),"whole workflow source pin "+path);
 const required=[...new Set([...Object.keys(pins),wp,lp])];
 const sparse=steps[0].with["sparse-checkout"].trim().split("\n");
 need(required.length===120&&required.every(n=>sparse.some(v=>n===v||n.startsWith(v+"/"))),"all120 source paths covered by complete original sparse checkout");
 need(steps[2].run.includes("top_definitions(original,qualified=True)")&&steps[2].run.includes("child.decorator_list")
      &&steps[2].run.includes("ast.iter_child_nodes"),"actual CI qualified AST definition census includes decorators and transparent containers");
 need(steps[2].run.includes("evidence/fixed-sources")&&steps[2].run.includes('destination.chmod(0o400)')
      &&steps[2].run.includes("st_nlink"),"initial entire source snapshots and seven-field identity");
 const reader=source(p+"discovery.py");
 need(reader.includes('complete_fixed_source_admission=fixed_source')&&reader.includes('set(fixed_source["complete_inputs"])==set(pins)')
      &&reader.includes('inputs.rows[str(ROOT/relative)]["physical"]==row["physical"]')
      &&reader.includes('inputs.read(root/row["snapshot"],fact)==raw'),"every initial source and readonly snapshot re-read after both builds");
 need(steps[3].run.includes('check.py --output "$root/source-check"'),"exact complete source-check CLI");
 need(steps[4].run.includes('guard-controls-run.cjs --source "$root/source-check/linker.hepta" --output "$root/evidence/guard-controls.json"')
      &&!steps[4].run.includes("--request"),"actual Node controller on produced whole HIA with zero unreceived requests");
 need(steps[5].run.includes('rankn_toolchain/bootstrap.py --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --output "$root/toolchain"')
      &&!steps[5].run.includes("--phase-timeout"),"complete original bootstrap invocation and default600s");
 for(let i=0;i<2;i++)need(steps[6+i].run.includes('build.py --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --stack-build "$root/toolchain/hepta-stack-budget" --output "$root/'+["a","b"][i]+'" --discovery'),"independent whole unpinned build "+i);
 need(steps[8].run.includes('discovery.py --phase read --root "$root" --output "$root/evidence/discovery.json"')
      &&steps[9].if==="always()"&&steps[9].run.includes('discovery.py --phase export --root "$root"'),"complete final reader plus unconditional original report export");
 const originalIncludes=[...parentSteps[18].object.run.matchAll(/--include (workspace\/[^\s]+)/g)].map(m=>m[1]);
 const currentIncludes=[...steps[10].run.matchAll(/--include (workspace\/[^\s]+)/g)].map(m=>m[1]);
 need(originalIncludes.every(v=>currentIncludes.includes(v)),"all original workspace archive selections retained");
 need(currentIncludes.length===originalIncludes.length+5&&new Set(currentIncludes).size===currentIncludes.length,"five exact additional full upstream source roots");
 const nativeMembers=[...steps[10].run.matchAll(/--member ([^\s]+)/g)].map(m=>m[1]);
 need(nativeMembers.length===5&&new Set(nativeMembers).size===5,"all three original tools and both complete dedicated ELF members");
 need(steps[10].run.includes("for part in source-check toolchain a b discovery-input-snapshots evidence; do")
      &&steps[10].if==="always()"&&steps[10].run.includes('mkdir -p "$root/evidence"'),"all six discovery evidence roots and partial failures preserved");
 const bootstrap=source("tools/current_runtime/rankn_toolchain/bootstrap.py"),build=source("tools/current_runtime/linker_input32_v1/build.py");
 need(bootstrap.includes('parser.add_argument("--phase-timeout", type=int, default=600)')
      &&bootstrap.includes('need(not stderr, label + " emitted stderr; original process logs retained")'),"original bootstrap600s and strict stderr contract read");
 need(build.includes('capture_output=True, env={"PATH": ""}, timeout=120)')
      &&build.includes('need(row["exit_code"] == 0 and not stderr and stdout.startswith(b"\\x7fELF")'),"original complete native120s process and output contract read");
 need(reader.includes('row["timeout_seconds"]==600')&&reader.includes('row["both_stream_eof"] is True')
      &&reader.includes('row["stdout_EOF"] is True')&&reader.includes('row["stderr_EOF"] is True')
      &&reader.includes('stderr==b""'),"reader requires all original success, EOF and unaltered stderr evidence");
 const fixedNames=["evidence/fixed-source-admission.json","source-check/source-check.json","source-check/source-check-failure.json","evidence/guard-controls.json","toolchain/build.json","a/build.json","b/build.json","a/source-admission.json","b/source-admission.json","a/build-derivation.json","b/build-derivation.json","evidence/discovery.json"];
 const stages=["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"];
 const bootstrapStages=["seed","capacity-source","capacity-packer","capacity-native","capacity-controls","module-compiler-source","module-linker-source","modules-native","owned-native","sessions-native","stack-native","entropy-native"];
 const names=[...fixedNames];
 for(const side of ["a","b"])for(const label of stages)for(const member of ["input.bin","stdout.bin","stderr.bin"])names.push(side+"/"+label+"/"+member);
 for(const label of bootstrapStages)for(const suffix of [".json",".stdout.bin",".stderr.bin"])names.push("toolchain/processes/"+label+suffix);
 need(names.length===72&&new Set(names).size===72&&fixedNames.every(n=>reader.includes('"'+n+'"')),"whole72 named report and process stream exports");
 need(reader.includes('raw_a==raw_b')&&reader.includes('a["report"]["inputs"]==b["report"]["inputs"]')
      &&reader.includes('complete_readonly_input_snapshots=inputs.finish()'),"whole actual ELFs and producer inputs equal with final physical EOF reads");
 need(reader.includes('native_lock_created=False,production_linker_replaced=False')
      &&reader.includes('original_application_or_Owner_tests_executed=False'),"explicit tool-discovery-only scope");
 const definitionsCurrent=dl.records[0].complete_current_definitions;
 return {schema:"heptatorch.linker-short-entry.discovery-static-audit.v1",status:"PASS_COMPLETE_SOURCE_ONLY_WORKFLOW_READER_AUDIT",
   checks,check_count:checks.length,complete_current_files:data.files.map(({content,...r})=>r),
   fixed_source_readbacks:data.fixed.map(({content,...r})=>r),fixed_source_files:data.fixed.length,
   fixed_source_bytes:data.fixed.reduce((n,r)=>n+r.bytes,0),production_files:data.files.length,
   production_bytes:data.files.reduce((n,r)=>n+r.bytes,0),whole_source_inverses:inv,
   whole_workflow_inverse:{original:wfl.record.original,current:wfl.record.derived,edits:wfl.record.edits.length,positions:wfl.record.positions.length},
   complete_step_inverses:wfl.complete_step_inverses.map(r=>({original_step:r.original_step,current_step:r.current_step,purpose:r.purpose,original:r.record.original,current:r.record.derived,edits:r.record.edits.length,positions:r.record.positions.length})),
   complete_current_reader_definitions:definitionsCurrent,whole_protected_export_helpers:dl.records[0].preserved_complete_definitions,
   complete_current_step_order:steps.map(r=>r.name),literal_pin_maps:1,literal_pin_occurrences:Object.keys(pins).length,unique_literal_paths:Object.keys(pins).length,
   complete_required_paths:required,original_repository_sparse_selections:sparse,complete_original_workspace_archives:originalIncludes,
   complete_current_workspace_archives:currentIncludes,complete_native_archive_members:nativeMembers,
   complete_lossless_export_paths:names,original_bootstrap_child_seconds:600,original_dedicated_child_seconds:120,original_job_minutes:360,
   expected_native_build_processes:8,expected_independent_builds:2,expected_original_toolchain_stages:12,
   actualPythonExecuted:false,actualNodeExecuted:false,actualNativeExecuted:false,actualTorchExecuted:false,
   nativeCandidateIdentity:null,nativeLockCreated:false,applicationQualified:false,
   scope:"Pure host-JavaScript whole-source and interface audit. Runtime/native identities await actual CI; fixed source readbacks use the explicitly recorded immutable commit."};
}return auditShortDiscovery;