function reviewCurrent3777MatrixNativeReports(input, identity, parseJSON) {
function makeCurrent3777EvidenceContext(input, identity, parseJSON) {
  const counts={}, notes=[], products=[], processes=[], sourceRows=[];
  const N=(ok,label)=>{if(!ok)throw new Error("current3777 evidence: "+label);const k=label.split(":")[0];counts[k]=(counts[k]||0)+1;};
  function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
  const EQ=(a,b,l)=>N(canonical(a)===canonical(b),l);
  const pin=x=>({bytes:x.bytes,sha256:x.sha256});
  const parsed=new Map();
  function report(name){N(Object.hasOwn(input.files,name),"report: complete original present "+name);if(!parsed.has(name))parsed.set(name,parseJSON(input.files[name]).value);return parsed.get(name);}
  const raw=name=>{N(typeof input.files[name]==="string","report: full raw string "+name);return input.files[name];};
  const NS="tools/current_runtime/main3777_matrix_native_v1/";
  const SN="tools/current_runtime/main3777_streamed_linker_source_v1/";
  const source=name=>{N(typeof input.sources[name]==="string","fixed-source: full current source "+name);return input.sources[name];};
  const contract=parseJSON(source(NS+"contract.json")).value;
  const plan=parseJSON(input.fixed.plan).value,facts=parseJSON(input.fixed.facts).value,lock=parseJSON(input.fixed.core_lock).value;
  const qualified=parseJSON(source(NS+"qualified-linker.json")).value;
  const root="/home/runner/work/_temp/hia-main3777-matrix-native",repo="/home/runner/work/HeptaTorch/HeptaTorch";
  const base=repo+"/.toolchain/object-stream-baseline",upstream=repo+"/.toolchain/hepta";
  EQ(identity(source(NS+"contract.json")),{"bytes":83697,"sha256":"59e538ee3c424cf3209648ae222d0ba4be7de432bd2d73334763fb50ba9d9e76"},"fixed-source: immutable actual contract");
  EQ(identity(input.fixed.plan),contract.repository_inputs[contract.source_plan_path],"fixed-source: whole frozen source plan");
  EQ(identity(input.fixed.facts),contract.repository_inputs[contract.facts_path],"fixed-source: whole original normalized facts");
  EQ(identity(input.fixed.core_lock),contract.repository_inputs[contract.core_composition_lock_path],"fixed-source: whole two-parent composition lock");
  EQ(identity(input.fixed.old_cold),{bytes:47620,sha256:"17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"},"fixed-source: unchanged original native/receipt predicates");
  for(const row of input.current_source_roster){EQ(identity(source(row.path)),pin(row),"fixed-source: actual head complete file "+row.path);sourceRows.push(row);}
  N(input.current_source_roster.length===15,"fixed-source: complete current 15-file set");
  const SOURCE={bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"};
  EQ(contract.candidate,SOURCE,"contract: fixed 3777 whole source");EQ(contract.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"contract: current 21-import Owner");
  N(contract.functions===3777&&contract.units===63&&contract.cold_builds===2&&contract.expected_application_compiler_linker_children===128,"contract: exact 63x2 build census");
  const LIMITS={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
  EQ(contract.limits,LIMITS,"contract: original full hard limits");N(contract.native_tool_timeout_seconds===120&&contract.outer_phase_timeout_seconds===1800,"contract: original native and outer time limits");
  const EMPTY=identity("");const expected={};
  for(const [prefix,key] of [[base,"base_inputs"],[repo+"/"+NS.slice(0,-1),"local_inputs"],[repo,"repository_inputs"]]){
    for(const [path,p] of Object.entries(contract[key])){const k=prefix+"/"+path;N(!Object.hasOwn(expected,k),"fixed-input: unique absolute source "+k);expected[k]=p;}
  }
  expected[repo+"/"+NS+"contract.json"]=identity(source(NS+"contract.json"));
  N(Object.keys(expected).length===368,"fixed-input: exact 215+139+13+contract population");
  function integer(v,label){if(Number.isSafeInteger(v))return BigInt(v);N(v&&typeof v==="object"&&Object.keys(v).length===1&&/^-?\d+$/.test(v.exact_integer),"physical: exact integral lexeme "+label);return BigInt(v.exact_integer);}
  function physical(f,p,label){
    EQ(pin(f),p,"physical: full identity "+label);N(Number.isSafeInteger(f.mode)&&f.mode>=0&&f.mode<=4095,"physical: recorded permission mode "+label);
    const s=f.stat;N(s&&integer(s.st_size,label)===BigInt(p.bytes)&&Number.isSafeInteger(s.st_mode)&&(s.st_mode&61440)===32768&&(s.st_mode&4095)===f.mode,"physical: regular whole size/mode "+label);
    N(integer(s.st_dev,label)>=0n&&integer(s.st_ino,label)>0n&&integer(s.st_mtime_ns,label)>=0n&&integer(s.st_ctime_ns,label)>=0n,"physical: exact inode/time values "+label);
    if("st_nlink" in s)N(integer(s.st_nlink,label)===1n,"physical: single-link original source "+label);
  }
  let firstFixed=null;
  function fixed(map,label,extra=false){
    N(map&&typeof map==="object"&&!Array.isArray(map),"fixed-input: actual complete map "+label);
    if(!extra)EQ(Object.keys(map).sort(),Object.keys(expected).sort(),"fixed-input: exact population "+label);
    for(const [path,p]of Object.entries(expected)){N(Object.hasOwn(map,path),"fixed-input: path present "+label+" "+path);physical(map[path],p,label+" "+path);if(firstFixed)EQ(map[path],firstFixed[path],"fixed-input: whole unchanged physical source "+label+" "+path);}
    if(!firstFixed)firstFixed=map;
  }
  function streamPin(r,prefix){return{bytes:r[prefix+"_bytes"],sha256:r[prefix+"_sha256"]};}
  function supervised(dir,embedded){
    const r=report(dir+"/runner.json");if(embedded)EQ(r,embedded,"supervisor: embedded original receipt "+dir);
    N(r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true&&!r.timed_out&&r.forced_cleanup===false&&!Object.hasOwn(r,"execution_error"),"supervisor: actual success and both EOF "+dir);
    EQ(r.cleanup_errors,[],"supervisor: no cleanup errors "+dir);EQ(r.running_descendants_after_cleanup,[],"supervisor: no live descendants "+dir);
    N(r.timeout_seconds===1800,"supervisor: original 1800-second bound "+dir);
    for(const s of ["stdout","stderr"])EQ(identity(raw(dir+"/runner."+s)),streamPin(r,s),"supervisor: full original output "+dir+" "+s);
    EQ(streamPin(r,"stderr"),EMPTY,"supervisor: unchanged empty stderr "+dir);
    N(Number.isSafeInteger(r.pid)&&r.pid>0&&Array.isArray(r.tracked_processes)&&r.tracked_processes.some(x=>x.pid===r.pid),"supervisor: real tracked process "+dir);
    const seen=new Set;for(const t of r.tracked_processes){const k=t.pid+":"+t.start_ticks;N(Number.isSafeInteger(t.pid)&&t.pid>0&&Number.isSafeInteger(t.start_ticks)&&t.start_ticks>0&&!seen.has(k),"supervisor: unique tracked PID/starttime "+dir);seen.add(k);}
    N(r.termination_method==="exact-PID-starttime-and-pidfd-signals","supervisor: original PID/starttime cleanup contract "+dir);
    processes.push({kind:"supervisor",path:dir,receipt:identity(raw(dir+"/runner.json")),pid:r.pid,argv:r.argv,tracked_processes:r.tracked_processes});
    return r;
  }
  function flags(o,keys,label){for(const k of keys)N(o[k]===false,"scope: "+label+" "+k+" remains false");}
  return {input,identity,parseJSON,counts,notes,products,processes,sourceRows,N,EQ,canonical,pin,report,raw,source,NS,SN,contract,plan,facts,lock,qualified,root,repo,base,upstream,SOURCE,LIMITS,EMPTY,expected,integer,physical,fixed,streamPin,supervised,flags};
}

function reviewCurrent3777RunCustody(X){
 const {N,EQ,identity,report,raw,source,NS,contract,repo,root,base,upstream,SOURCE,physical,fixed,supervised,flags}=X;
 const R=report("run.json");
 N(R.status==="PASS_COMPLETE_MAIN3777_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&R.schema==="heptatorch.main3777.qualified-streamed-linker.actual-native-build-run.v1","run: exact completed build-only producer");
 EQ(R.source,SOURCE,"run: fixed current source");
 EQ(R.context,{"GITHUB_JOB":"native","GITHUB_REF":"refs/heads/hia/continuation-20261215","GITHUB_REPOSITORY":"TrillionniumFoundation/HeptaTorch","GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"50494832298","GITHUB_SHA":"0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237","GITHUB_WORKFLOW_REF":"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3777-three-application-matrix.yml@refs/heads/hia/continuation-20261215"},"run: entire actual workflow context");
 const wf=source(".github/workflows/hia-main3777-three-application-matrix.yml");
 EQ(R.complete_workflow.identity,identity(wf),"run: full executed workflow identity");physical(R.complete_workflow.file,identity(wf),"executed workflow");
 EQ(R.failed_phases,[],"run: no failed phases");
 flags(R,["Torch_executed","application_executed","full_pytorch_rewrite_complete","runtime_qualified","earlier_failure_conclusions_changed"],"actual gate");
 N(R.qualification==="HOLD","scope: original application qualification remains HOLD");
 const ordered=[["source","admission/result.json"],["linker-source","linker-source/result.json"],["toolchain","streamed-linker/toolchain/build.json"],["streamed-a","streamed-linker/cold-a/build.json"],["streamed-b","streamed-linker/cold-b/build.json"],["linker-bind","linker-bind/result.json"],["cold","cold/result.json"],["custody","custody/result.json"]];
 EQ(R.phases.map(x=>[x.phase,x.report_path]),ordered,"run: all eight original stages in order");
 const supNames=[];
 for(const row of R.phases){
   const name=row.phase,producer=report(row.report_path);
   EQ(row.complete_producer_report,identity(raw(row.report_path)),"run: whole producer report "+name);
   N(row.status==="PASS"&&row.producer_status===producer.status&&row.all_fixed_inputs_unchanged===true,"run: phase successful actual producer "+name);
   fixed(row.complete_fixed_inputs,name);
   EQ(row.controller_environment_from_fixed_supervisor,{LANG:"C.UTF-8",LC_ALL:"C.UTF-8",PATH:"/bin:/usr/bin"},"run: fixed supervisor environment "+name);
   N(row.cwd===base&&row.output_directory===root+"/processes/"+name&&row.timeout_seconds===1800,"run: same producer workspace and budget "+name);
   const python=["/usr/bin/python3.12","-I","-S","-B"];
   const argv=name==="toolchain"?[...python,base+"/tools/current_runtime/rankn_toolchain/bootstrap.py","--upstream",upstream,"--output",root+"/streamed-linker/toolchain","--phase-timeout","600"]:(name==="streamed-a"||name==="streamed-b")?[...python,repo+"/"+contract.streamed_gate_namespace+"/run.py","--phase",name==="streamed-a"?"cold-a":"cold-b","--baseline",base,"--upstream",upstream,"--root",root+"/streamed-linker"]:[...python,repo+"/"+NS+"stage.py","--phase",name,"--base",base,"--upstream",upstream,"--root",root];
   EQ(row.argv,argv,"run: complete original stage argv "+name);
   const rec=supervised("processes/"+name,row.process_receipt);EQ(rec.argv,argv,"run: observed exact stage argv "+name);supNames.push("processes/"+name);
   if(producer.complete_fixed_inputs)fixed(producer.complete_fixed_inputs,"producer-"+name);
 }
 const C=report("custody/result.json");
 N(C.status==="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"&&C.all_fixed_inputs_unchanged===true,"custody: complete original input-custody outcome");
 EQ(C.missing_original_reports,[],"custody: no missing original reports");
 EQ(Object.keys(C.original_reports).sort(),["streamed-linker/cold-a","streamed-linker/cold-b","streamed-linker/toolchain"],"custody: exact three original build populations");
 for(const [dir,r]of Object.entries(C.original_reports)){
   EQ(r.original,identity(raw(dir+"/build.json")),"custody: original complete build report "+dir);
   N(r.source===root+"/"+dir+"/build.json","custody: original absolute build path "+dir);
   N(r.attempted_inputs===Object.keys(report(dir+"/build.json").inputs).length,"custody: complete attempted-input snapshot population "+dir);
 }
 flags(C,["Torch_executed","application_executed","runtime_qualified","full_pytorch_rewrite_complete","earlier_failure_conclusions_changed"],"custody");
 const allSup=Object.keys(X.input.files).filter(n=>n.endsWith("/runner.json")).map(n=>n.slice(0,-12)).sort();
 N(allSup.length===17,"supervisor: exact complete seventeen original process trees");
 X.expectedSupervisorPaths=allSup;X.outerSupervisorPaths=supNames;
 return {status:"PASS_COMPLETE_ORIGINAL_RUN_AND_CUSTODY",stages:ordered,context:R.context,workflow:identity(wf),fixed_input_count:368,supervisor_count:17,application_executed:false,Torch_executed:false,qualification:"NATIVE_BUILD_ONLY"};
}

function reviewCurrent3777SourceEvidence(X){
 const {N,EQ,identity,pin,report,raw,contract:C,plan,facts,lock,root,repo,base,NS,SN,SOURCE,LIMITS,physical,fixed,supervised,flags}=X;
 const A=report("admission/result.json"),L=report("admission/literal/source-admission.json"),D=report("admission/literal/composition.json"),I=report("admission/independent-source/build.json"),Q=A.complete_source_proof;
 N(A.status==="PASS_MAIN3777_FROZEN63_SOURCE_ADMISSION_ONLY"&&A.original_Python_executed===true&&A.frozen_mapping_emitted_and_reparsed===true&&A.all_fixed_inputs_unchanged===true,"source: actual complete Python source admission");
 EQ(A.source,SOURCE,"source: actual source pin");EQ(A.Owner_source,C.Owner_source,"source: actual current Owner pin");
 flags(A,["compiler_executed","linker_executed","application_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"],"source phase");
 N(A.functions===3777&&A.units===63&&A.original_global_prediction_accepted===false,"source: exact census and old global gate remains refused");
 EQ(Q.source,SOURCE,"source: full proof source");EQ(Q.Owner_source,C.Owner_source,"source: full proof Owner");
 N(Q.actual_ELF_relocations_received===false&&Q.original_global_prediction_accepted===false&&Q.source_call_sites===42250&&Q.predicted_external_source_call_sites===38026,"source: honest source-only call prediction");
 EQ(Q.actual_source_result.identity,identity(raw("admission/literal/source-admission.json")),"source: literal raw report binding");EQ(Q.actual_source_result.complete_result,L,"source: literal full embedded object");
 EQ(Q.complete_actual_composition.complete_report,identity(raw("admission/literal/composition.json")),"source: full composition raw binding");EQ(Q.complete_actual_composition.complete_result,D,"source: full embedded composition");
 EQ(Q.complete_frozen_plan,identity(X.input.fixed.plan),"source: frozen plan whole pin");
 EQ(Q.complete_frozen_partition_report,identity(raw("admission/frozen63/partition.json")),"source: actual frozen partition whole pin");
 EQ(Q.complete_independent_report,identity(raw("admission/independent-source/build.json")),"source: independent report whole pin");
 const fields=["source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"];
 EQ(Object.keys(Q.complete_partition.current.complete_original_source_check).sort(),fields.slice().sort(),"source: all original eight source fields");
 for(const k of fields)EQ(Q.complete_partition.current.complete_original_source_check[k],I[k],"source: unchanged original field "+k);
 N(L.status==="PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"&&L.actual_two_parent_composition_executed===true&&L.Python_executed===true&&L.all_inputs_unchanged===true,"source: actual two-parent Python composition");
 EQ(L.source,SOURCE,"source: literal candidate");EQ(L.Owner_source,C.Owner_source,"source: literal Owner");EQ(L.RNG_source,C.RNG_source,"source: literal RNG");
 N(L.functions===3777&&L.blocks===40065&&L.instructions===171456&&L.independent_support_definitions===28&&L.unique_global_exports===3788,"source: literal complete census");
 for(const k of ["all348_main_added_bodies_unchanged","all3727_main_ABIs_unchanged","published_literal_parts_equal","complete_original_body_facts_equal","original_block_checker_executed","original_ssa_slot_checker_executed","original_call_DAG_and_arity_checked"])N(L[k]===true,"source: original strict gate "+k);
 N(L.original_ssa_slot_limit===2047&&L.old_global_prediction_accepted===false,"source: original SSA and global prediction limits");
 flags(L,["HIA_VM_executed","native_executed","Torch_executed","runtime_qualified"],"literal source");
 EQ(L.complete_original_facts,identity(X.input.fixed.facts),"source: complete original facts identity");EQ(L.complete_plan,identity(X.input.fixed.plan),"source: literal frozen plan identity");
 EQ(L.complete_preparation_lock,C.repository_inputs[C.source_preparation_lock_path],"source: fixed preparation lock");
 EQ(L.source_index,C.repository_inputs[C.source_index_path],"source: fixed literal source index");
 EQ(L.exact_external_interfaces,C.exact_external_interfaces,"source: all nine exact external interfaces");
 N(Object.keys(L.complete_core_highest_ssa_slots).length===3777,"source: all core SSA maxima present");
 const factMap=new Map(facts.core.map(f=>[f.name,f]));N(factMap.size===3777&&facts.aggregate.functions===3777,"source: complete unique 3777 facts");
 for(const f of facts.core){const n=L.complete_core_highest_ssa_slots[f.name];N(Number.isSafeInteger(n)&&n>=0&&n<=2047,"source-ssa: whole core "+f.name);N(f.ABI[0].length<=16&&f.ABI[1].length<=3,"source-abi: original argument/result limits "+f.name);}
 EQ(Object.keys(L.complete_support_highest_ssa_slots).sort(),["owners","rng03"],"source: separate support namespaces");
 for(const s of facts.support){const maxima=L.complete_support_highest_ssa_slots[s.name];EQ(Object.keys(maxima).sort(),s.definitions.map(f=>f.name).sort(),"source: complete support SSA population "+s.name);for(const f of s.definitions){N(Number.isSafeInteger(maxima[f.name])&&maxima[f.name]>=0&&maxima[f.name]<=2047,"source-ssa: scoped support "+s.name+" "+f.name);N(f.ABI[0].length<=16&&f.ABI[1].length<=3,"source-abi: support limits "+s.name+" "+f.name);}EQ(L.complete_support_import_ABIs[s.name],s.imports,"source-abi: complete actual support imports "+s.name);}
 N(Object.keys(L.complete_support_import_ABIs.owners).length===21,"source-abi: current Owner twenty-one imports");
 for(const [path,p]of Object.entries(L.complete_inputs)){N(p.path===path,"source: exact literal relative input "+path);EQ(p.identity,C.repository_inputs[path],"source: complete literal input fixed "+path);const f=A.complete_fixed_inputs[repo+"/"+path];N(!!f,"source: literal input independently retained "+path);EQ(p.physical,{device:f.stat.st_dev,inode:f.stat.st_ino,mode:f.stat.st_mode,links:f.stat.st_nlink,bytes:f.stat.st_size,mtime_ns:f.stat.st_mtime_ns,ctime_ns:f.stat.st_ctime_ns},"source: entire literal physical source metadata "+path);}
 EQ(D.main_source,lock.main.source,"composition: main parent");EQ(D.donor_source,lock.donor.source,"composition: exact donor parent");EQ(D.source,SOURCE,"composition: whole output");EQ(D.Owner_source,C.Owner_source,"composition: Owner");EQ(D.rng_source,C.RNG_source,"composition: RNG");
 N(D.functions===3777&&D.original_functions===3727&&D.whole_global_forward===true&&D.whole_global_inverse===true&&D.whole_coordinate_inverse===true&&D.all348_main_added_bodies_unchanged===true&&D.all3727_main_ABIs_unchanged===true,"composition: complete two-parent inverses and conservation");
 EQ(D.changed,lock.complete_replacement_ledger.map(r=>r.name),"composition: exact eight changed functions");EQ(D.added,lock.added.map(r=>r.name),"composition: exact fifty added functions");
 N(D.complete_body_checks.length===3727&&new Set(D.complete_body_checks.map(r=>r.name)).size===3727,"composition: all original main body records");
 const changes=new Map(lock.complete_replacement_ledger.map(r=>[r.name,r]));
 for(const row of D.complete_body_checks){N(factMap.has(row.name),"composition-body: original survives "+row.name);EQ(row.candidate,factMap.get(row.name).body,"composition-body: current exact body "+row.name);const change=changes.get(row.name);if(change){N(row.unchanged===false,"composition-body: explicit replacement "+row.name);EQ(row.original,identity(change.old_body),"composition-body: complete old body "+row.name);EQ(row.candidate,identity(change.new_body),"composition-body: complete new body "+row.name);}else{N(row.unchanged===true,"composition-body: unchanged flag "+row.name);EQ(row.original,row.candidate,"composition-body: all other old bodies identical "+row.name);}}
 for(const a of lock.added)EQ(factMap.get(a.name).body,a.derived,"composition-body: all exact additions "+a.name);
 EQ(D.complete63_scope_mapping,lock.complete_original63_mapping,"composition: complete scoped callee mapping");EQ(D.complete60_missing_resolution,lock.complete_missing60_resolution,"composition: complete missing-resolution records");EQ(D.complete24_existing_original_aliases,lock.complete24_original_body_aliases,"composition: complete unchanged old aliases");
 EQ(D.hosted_complete_composition_report,lock.complete_composition_report,"composition: original full hosted report");EQ(D.hosted_full_ABI_CFG_call_review,lock.complete_source_review,"composition: full hosted ABI CFG call report");
 flags(D,["native_executed","HIA_VM_executed","Torch_executed","runtime_qualified"],"composition");
 function reportParts(desc,name){
   const idx=desc.complete_index,text=raw(name);N(idx.maximum_part_bytes===900000&&idx.full_report_preserved===true,"source-parts: original lossless 900000-byte policy "+name);
   EQ(idx.whole,identity(text),"source-parts: whole identity "+name);N(/^[\x00-\x7f]*$/.test(text),"source-parts: actual raw ASCII byte slicing "+name);
   let at=0;for(let i=0;i<idx.parts.length;i++){const r=idx.parts[i];N(r.ordinal===i&&r.offset===at&&r.bytes<=900000&&r.bytes>0,"source-parts: exact contiguous ranges "+name+" "+i);EQ(identity(text.slice(at,at+r.bytes)),pin(r),"source-parts: whole literal part "+name+" "+i);at+=r.bytes;}N(at===identity(text).bytes,"source-parts: complete EOF "+name);
 }
 reportParts(Q.complete_actual_composition.complete_report_parts,"admission/literal/composition.json");reportParts(Q.complete_literal_report_parts,"admission/literal/source-admission.json");
 EQ(L.complete_composition_report,identity(raw("admission/literal/composition.json")),"source: literal composition whole file");EQ(L.complete_composition_parts,Q.complete_actual_composition.complete_report_parts.complete_index,"source: two complete sidecar indices agree");
 EQ(plan.source,SOURCE,"source-plan: fixed output");N(plan.complete_function_count===3777&&plan.units_planned===63&&plan.total_native_defined_functions===3805&&plan.global_exports===3788&&plan.complete_import_declarations_checked===5513&&plan.all_core_bodies_matched===true&&plan.actual_units_emitted_and_reparsed===true,"source-plan: complete frozen module census");
 EQ(plan.manifest_raw,raw("admission/frozen63/manifest.json"),"source-plan: entire actual manifest raw bytes");
 EQ(plan.manifest,report("admission/frozen63/manifest.json"),"source-plan: full manifest object");
 EQ(plan.manifest_identity,identity(plan.manifest_raw),"source-plan: manifest identity");
 EQ(plan.unchanged_original_packing_limits,{functions:65,instructions:3600,blocks:1000},"source-plan: original conservative packing limits");
 const oldLimits={...LIMITS};delete oldLimits.image_bytes;oldLimits.link_bytes=8388608;EQ(C.source_partition_limits,oldLimits,"source-plan: explicit original 8MiB source-checker profile");EQ(plan.unchanged_original_builder_limits,oldLimits,"source-plan: exact original source checker hard limits");
 const providers=new Map,unitFacts=new Map,coreSeen=new Set;
 for(const u of plan.unit_roster){const defs=u.name==="rng03"||u.name==="owners"?facts.support.find(s=>s.name===u.name).definitions:u.complete_defined_function_order.map(n=>factMap.get(n));N(defs.every(Boolean),"source-plan: no missing definition "+u.name);EQ(defs.map(f=>f.name),u.complete_defined_function_order,"source-plan: complete definition order "+u.name);unitFacts.set(u.name,defs);if(!["owners","rng03"].includes(u.name)){for(const f of defs){N(!coreSeen.has(f.name),"source-plan: unique original body placement "+f.name);coreSeen.add(f.name);}N(u.functions<=65&&u.blocks<=1000&&u.instructions<=3600,"source-plan: original core packing budget "+u.name);}for(const f of defs)N(f.blocks<=256&&f.ABI[0].length<=16&&f.ABI[1].length<=3,"source-plan: per-function original hard budget "+u.name+" "+f.name);N(u.functions===defs.length&&u.functions<=256&&u.signatures<=256&&u.blocks<=2560&&u.instructions<=8192&&u.source.bytes<=1048576,"source-plan: all original module budgets "+u.name);N(defs.reduce((a,f)=>a+f.blocks,0)===u.blocks&&defs.reduce((a,f)=>a+f.instructions,0)===u.instructions,"source-plan: complete module fact totals "+u.name);for(const name of u.exports){N(!providers.has(name),"source-plan: unique global provider "+name);const f=defs.find(f=>f.name===name);N(!!f,"source-plan: actual exported definition "+name);providers.set(name,{unit:u.name,ABI:f.ABI});}}
 N(coreSeen.size===3777&&providers.size===3788&&unitFacts.size===63,"source-plan: no lost or duplicate core/provider population");
 let allCalls=0,externalCalls=0,imports=0,defsCount=0;const graph={},order=new Map(plan.unit_roster.map((u,i)=>[u.name,i]));
 for(const u of plan.unit_roster){const defs=unitFacts.get(u.name),local=new Set(defs.map(f=>f.name)),needed=new Set;defsCount+=defs.length;imports+=Object.keys(u.imports).length;
  for(const f of defs){N(f.calls.reduce((a,r)=>a+r[1],0)===f.call_sites,"source-call: exact call multiplicities "+u.name+" "+f.name);for(const [name,count]of f.calls){N(Number.isSafeInteger(count)&&count>0,"source-call: positive original multiplicity "+f.name+" "+name);allCalls+=count;if(!local.has(name)){N(providers.has(name),"source-call: complete provider "+u.name+" "+name);externalCalls+=count;needed.add(name);EQ(u.imports[name],providers.get(name).ABI,"source-call: exact imported ABI "+u.name+" "+name);N(order.get(providers.get(name).unit)<order.get(u.name),"source-call: original module dependency order "+u.name+" "+name);}}}
  EQ(Object.keys(u.imports).sort(),[...needed].sort(),"source-call: all and only required imports "+u.name);graph[u.name]=[...new Set([...needed].map(n=>providers.get(n).unit))].sort();
 }
 N(allCalls===42250&&externalCalls===38026&&imports===5513&&defsCount===3805,"source-call: full independent call/provider counts");
 EQ(graph,plan.module_dependencies,"source-call: full original module graph");N(externalCalls>=32768&&plan.source_call_prediction.original_global_prediction_accepted===false,"source-call: old global cutoff remains refused");
 const SFields=Q.complete_partition.current.complete_original_source_check;
 const partitionChecks=[];
 for(const [dir,binding]of [["admission/frozen63",A.complete_source_binding.complete_frozen_partition],["cold/a/source",report("cold/result.json").complete_partition_files.a],["cold/b/source",report("cold/result.json").complete_partition_files.b]]){
   const p=report(dir+"/partition.json");N(p.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&p.all_frozen_unit_identities_and_ABIs_reparsed===true,"partition: actual original partition reparsed "+dir);
   for(const k of fields)EQ(p[k],SFields[k],"partition: complete source field "+dir+" "+k);
   EQ(p.frozen_complete_plan,identity(X.input.fixed.plan),"partition: exact fixed whole plan "+dir);N(p.complete_source_call_sites===42250&&p.predicted_external_source_call_sites===38026&&p.original_global_prediction_accepted===false&&p.actual_ELF_relocation_rows_received===false,"partition: exact prediction and scope "+dir);flags(p,["compiler_executed","runtime_executed"],dir);
   EQ(raw(dir+"/manifest.json"),plan.manifest_raw,"partition: full manifest text "+dir);EQ(binding.manifest,identity(raw(dir+"/manifest.json")),"partition: manifest whole binding "+dir);EQ(binding.partition,identity(raw(dir+"/partition.json")),"partition: report whole binding "+dir);
   const wanted={[repo+"/"+C.source_plan_path]:identity(X.input.fixed.plan),[root+"/"+dir+"/manifest.json"]:plan.manifest_identity,[root+"/"+dir+"/partition.json"]:identity(raw(dir+"/partition.json")),[root+"/"+dir+"/runtime.hepta"]:SOURCE,[root+"/admission/complete-source/composed.hepta"]:SOURCE};
   for(const u of plan.unit_roster){wanted[repo+"/"+SN+u.path]=u.source;wanted[root+"/"+dir+"/"+u.path]=u.source;}
   EQ(Object.keys(binding.complete_files).sort(),Object.keys(wanted).sort(),"partition: exact all physical frozen and emitted paths "+dir);
   for(const [name,pinValue]of Object.entries(wanted))physical(binding.complete_files[name],pinValue,dir+" "+name);
   for(const [path,sha]of Object.entries(p.inputs)){const expected=path===root+"/admission/complete-source/composed.hepta"?SOURCE:C.repository_inputs[path.slice(repo.length+1)];N(expected&&expected.sha256===sha,"partition: full input identity "+dir+" "+path);}
   partitionChecks.push({directory:dir,report:identity(raw(dir+"/partition.json")),manifest:identity(raw(dir+"/manifest.json")),physical_files:Object.keys(wanted).length});
 }
 N(I.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&I.all_inputs_unchanged===true&&I.objects_reused===false,"source: original independent check-only result");
 EQ(I.units,[],"source: check-only built no objects");EQ(I.processes,[],"source: check-only executed no native children");EQ(I.limits,oldLimits,"source: original independent source limits");EQ(I.compiler_sha256,C.compiler.sha256,"source: original compiler pin");EQ(I.linker_sha256,C.source_checker_tools.linker_sha256,"source: original source-only checker linker");
 for(const k of fields)EQ(I[k],SFields[k],"source: independent original field "+k);
 flags(I,["result_executable_executed","historical_runtime_executed","runtime_qualified","torch_executed","full_pytorch_rewrite_complete"],"independent source checker");
 EQ(A.complete_source_binding.complete_literal_admission,identity(raw("admission/literal/source-admission.json")),"source: binding literal");EQ(A.complete_source_binding.complete_independent_report,identity(raw("admission/independent-source/build.json")),"source: binding independent report");N(A.complete_source_binding.fixed_inputs_unchanged===true,"source: full source input stability");fixed(A.complete_source_binding.complete_source_proof_files,"actual-source-proof",true);
 EQ(report("admission/source-processes.json"),A.supervised_processes,"source: separately exported complete three supervisor receipts");
 EQ(A.supervised_processes.map(r=>r.phase),["literal-compose","frozen-partition","independent-source"],"source: exact three Python phases");
 for(const row of A.supervised_processes){const r=supervised("admission/processes/"+row.phase,row.receipt);EQ(r.argv.slice(0,4),["/usr/bin/python3.12","-I","-S","-B"],"source: exact isolated Python flags "+row.phase);}
 return {status:"PASS_COMPLETE_ACTUAL_SOURCE_AND63_PARTITION_REPORTS",source:SOURCE,Owner:C.Owner_source,functions:3777,definitions:defsCount,exports:providers.size,imports,source_calls:allCalls,predicted_external_calls:externalCalls,original_global_prediction_accepted:false,actual_ELF_relocation_rows_received:false,composition:identity(raw("admission/literal/composition.json")),partitions:partitionChecks};
}

function reviewCurrent3777ColdEvidence(X){
 const {N,EQ,identity,pin,report,raw,source,contract:C,plan,SOURCE,LIMITS,EMPTY,NS,SN,root,repo,base,upstream,expected,physical,integer,supervised,flags}=X;
 const cold=report("cold/result.json"),admission=report("admission/result.json"),pair=report("linker-bind/result.json");
 N(cold.status==="PASS_EXACT_MAIN3777_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&cold.native_tools_executed===true&&cold.all_fixed_inputs_unchanged===true,"cold: full original actual double-cold outcome");
 N(cold.functions===3777&&cold.units_per_cold===63&&cold.independently_produced_objects===126&&cold.application_compiler_linker_children===128&&cold.separately_recorded_fresh_linker_children===8,"cold: exact independent runtime and linker populations");
 EQ(cold.source,SOURCE,"cold: actual source");EQ(cold.complete_qualified_streamed_linker_pair,pair,"cold: whole fresh linker qualification preserved");EQ(cold.complete_source_phase.report,identity(raw("admission/result.json")),"cold: full admitted source report");
 EQ(cold.complete_source_phase.binding,admission.complete_source_binding,"cold: whole source binding unchanged");
 flags(cold,["application_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete","actual_ELF_relocation_rows_independently_counted_here","original_global_source_prediction_accepted"],"current native cold build");
 N(cold.predicted_external_source_calls===38026&&cold.qualification==="HOLD","scope: source prediction does not become an ELF count or application pass");
 const native={bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"};
 EQ(cold.native,native,"cold: actually received native image identity");
 const names=plan.unit_roster.map(u=>u.name),unitByName=new Map(plan.unit_roster.map(u=>[u.name,u]));
 const builds={},observed=[];
 const productPins=new Map([["heptatorch",native],["runtime.hepta",SOURCE],["manifest.json",plan.manifest_identity]]);
 for(const side of ["a","b"]){
  const dir="cold/"+side+"/native",b=report(dir+"/build.json"),physicalSet=cold.physical_build_files[side];builds[side]=b;
  EQ(cold.original_build_reports[side],identity(raw(dir+"/build.json")),"cold: complete original native report "+side);
  N(b.schema==="heptatorch.complete-runtime-build.v1"&&b.status==="PASS_NATIVE_BUILD_ONLY"&&b.functions===3777&&b.complete_core_bodies_matched===3777&&b.units_planned===63&&b.global_exports===3788,"cold: original success and core census "+side);
  N(b.source_sha256===SOURCE.sha256&&b.blocks===40065&&b.instructions===171456&&b.manifest_sha256===plan.manifest_identity.sha256&&b.profile===C.partition_name,"cold: exact source checks "+side);
  EQ(b.limits,LIMITS,"cold: all original hard limits "+side);EQ(b.module_dependencies,plan.module_dependencies,"cold: all original module dependencies "+side);
  N(b.compiler_sha256===C.compiler.sha256&&b.linker_sha256===C.linker.sha256&&b.link_exit===0&&b.all_inputs_unchanged===true&&b.objects_reused===false,"cold: actual tools and no object reuse "+side);
  flags(b,["result_executable_executed","historical_runtime_executed","runtime_qualified","torch_executed","full_pytorch_rewrite_complete"],"cold "+side);
  EQ({bytes:b.native_bytes,sha256:b.native_sha256},native,"cold: complete image identity "+side);
  N(b.native_bytes>0&&b.native_bytes<=LIMITS.image_bytes,"cold: actual image hard bound "+side);
  EQ(b.stack,cold.stack,"cold: whole original stack result "+side);
  N(b.stack.maximum_path_bytes>0&&b.stack.maximum_path_bytes<=LIMITS.stack_path_bytes&&b.stack.required_stack_bytes===b.stack.maximum_path_bytes+LIMITS.stack_reserve_bytes&&b.stack.required_stack_bytes<=LIMITS.stack_bytes&&b.stack.reserved_helper_and_startup_bytes===4096&&b.stack.sum_all_frames_bytes>=b.stack.maximum_path_bytes,"cold: unchanged actual stack/reserve constraints "+side);
  const inspector=Object.entries(C.base_inputs).find(([p])=>p==="tools/stack_budget/inspect_stack.py");N(!!inspector&&b.stack_inspector_sha256===inspector[1].sha256,"cold: original complete ELF stack inspector pin "+side);
  EQ(b.units.map(u=>u.name),names,"cold: entire original unit order "+side);EQ(b.processes.map(p=>p.name),names.concat(["link"]),"cold: exact 63 compiler children and linker "+side);
  EQ(Object.keys(physicalSet.objects).sort(),names.slice().sort(),"cold: complete physical object population "+side);
  physical(physicalSet.executable,native,"native "+side);
  const filePins=new Map;
  for(const u of b.units){
    const p=unitByName.get(u.name);for(const k of ["functions","blocks","instructions"])EQ(u[k],p[k],"cold-unit: native compiled frozen unit "+side+" "+u.name+" "+k);
    N(u.source_sha256===p.source.sha256&&u.compiler_exit===0&&u.compiler_stderr_bytes===0&&Number.isSafeInteger(u.object_bytes)&&u.object_bytes>0&&u.object_bytes<=LIMITS.object_bytes,"cold-unit: compiler full object and original size bound "+side+" "+u.name);
    const op={bytes:u.object_bytes,sha256:u.object_sha256};physical(physicalSet.objects[u.name],op,"object "+side+" "+u.name);
    filePins.set(u.name,{input:p.source,output:op});if(side==="a"){productPins.set(u.name+".hepta",p.source);productPins.set(u.name+".o",op);}
  }
  for(const p of b.processes){
    const link=p.name==="link",t=link?C.linker:C.compiler,tool=root+"/"+dir+"/toolchain/"+(link?"stack-linker-session":"stack-module-compiler");
    EQ(p.argv,[tool],"native-process: actual argv "+side+" "+p.name);N(p.cwd===root+"/"+dir,"native-process: actual cwd "+side+" "+p.name);
    EQ(p.environment,{PATH:""},"native-process: original empty PATH "+side+" "+p.name);EQ(p.tool_identity,t,"native-process: actual whole executable pin "+side+" "+p.name);
    N(p.timeout_seconds===120&&p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&!p.timed_out&&!Object.hasOwn(p,"execution_error"),"native-process: original 120s exit/EOF gate "+side+" "+p.name);
    EQ(X.streamPin(p,"stderr"),EMPTY,"native-process: complete empty stderr "+side+" "+p.name);
    if(link){N(p.input_bytes>0&&p.input_bytes<=LIMITS.link_bytes,"native-process: original whole link input bound "+side);EQ(X.streamPin(p,"stdout"),native,"native-process: whole native image output "+side);if(side==="a")productPins.set("link.request.bin",{bytes:p.input_bytes,sha256:p.input_sha256});else EQ({bytes:p.input_bytes,sha256:p.input_sha256},productPins.get("link.request.bin"),"native-process: identical complete link request across colds");}
    else{EQ({bytes:p.input_bytes,sha256:p.input_sha256},filePins.get(p.name).input,"native-process: complete frozen HIA compiler input "+side+" "+p.name);EQ(X.streamPin(p,"stdout"),filePins.get(p.name).output,"native-process: complete compiler object output "+side+" "+p.name);}
    observed.push({side,name:p.name,argv:p.argv,tool:t,input:{bytes:p.input_bytes,sha256:p.input_sha256},stdout:X.streamPin(p,"stdout"),stderr:X.streamPin(p,"stderr"),elapsed_seconds:p.elapsed_seconds});
  }
  N(Object.keys(b.inputs).length===75,"cold-input: exact whole original native input population "+side);
  const emitted={};emitted[root+"/cold/"+side+"/source/manifest.json"]=plan.manifest_identity;emitted[root+"/cold/"+side+"/source/runtime.hepta"]=SOURCE;
  for(const u of plan.unit_roster)emitted[root+"/cold/"+side+"/source/"+u.path]=u.source;
  emitted[root+"/streamed-linker/cold-"+side+"/generator-session-linker-object-stream"]=C.linker;
  emitted[root+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler"]=C.compiler;
  for(const [path,p]of Object.entries(b.inputs)){const want=expected[path]||emitted[path];N(!!want,"cold-input: exact known input path "+side+" "+path);EQ(p,want,"cold-input: complete input identity "+side+" "+path);}
  const d=report(dir+"/complete-native-argument-derivation.json");EQ(d,b.actual_process_recording_derivation,"cold-builder: full separately exported derivation "+side);
  EQ(d.current,C.recorded_builder,"cold-builder: actual recorded 19784-byte builder "+side);EQ(d.original_Owner_support_source,C.original_Owner_source,"cold-builder: exact original Owner identity "+side);EQ(d.candidate_Owner_support_source,C.Owner_source,"cold-builder: exact current Owner identity "+side);
  N(d.Owner_support_source_unchanged===false&&d.exact_Owner_support_identity_rebound===true&&d.all_original_native_acceptance_predicates_preserved===true&&d.complete_original_source_inverse===true&&d.complete_position_inverse===true&&d.actual_argument_variables_are_passed_directly===true&&d.old_global_linker_profile_preserved_as_complete_parent===true&&d.only_selected_native_tool_change_is_qualified_streamed_linker===true,"cold-builder: explicit controlled derivation and inverses "+side);
  EQ(d.child_environment,{PATH:""},"cold-builder: original child environment "+side);N(d.child_timeout_seconds===120,"cold-builder: original child budget "+side);EQ(d.complete_historical_streamed_linker_qualification,pair.historical_qualification,"cold-builder: exact finite historical qualification "+side);
  EQ(b.qualified_streamed_linker_derivation,pair.historical_qualification,"cold-builder: qualified linker identity provenance "+side);
  EQ(d.parent_image16,b.linker_image16_derivation,"cold-builder: whole original image16 parent derivation "+side);
  const im=b.linker_image16_derivation;N(im.all_original_compiler_object_module_stack_abi_and_process_predicates_preserved===true&&im.complete_original_source_inverse===true&&im.new_image_size_check_tightens_old_outer_input_size_check===true&&im.selected_image_bytes===16777216&&im.unchanged_input_bytes===33554432&&im.unchanged_stack_bytes===8388608,"cold-builder: original image16 and resource predicates "+side);
 }
 for(const k of ["units","source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","limits","native_sha256","native_bytes","stack","linker_image16_derivation","qualified_streamed_linker_derivation"])EQ(builds.a[k],builds.b[k],"cold-equality: complete original paired report field "+k);
 EQ(cold.complete_compared_files.map(r=>r.path),["heptatorch","runtime.hepta","manifest.json","link.request.bin"].concat(names.flatMap(n=>[n+".hepta",n+".o"])),"cold-equality: complete exact 130 comparison products");
 for(const row of cold.complete_compared_files){N(row.distinct_inodes===true,"cold-equality: original independent physical products "+row.path);EQ(row.identity,productPins.get(row.path),"cold-equality: complete product identity "+row.path);X.products.push(row);}
 const distinct=[["heptatorch",cold.physical_build_files.a.executable,cold.physical_build_files.b.executable]];
 for(const n of names)distinct.push([n+".o",cold.physical_build_files.a.objects[n],cold.physical_build_files.b.objects[n]]);
 for(const [n,a,b]of distinct)N(integer(a.stat.st_dev,n)!==integer(b.stat.st_dev,n)||integer(a.stat.st_ino,n)!==integer(b.stat.st_ino,n),"cold-equality: independently compare exact device/inode "+n);
 EQ(cold.supervised_processes.map(r=>[r.side,r.phase]),[["a","partition"],["a","native"],["b","partition"],["b","native"]],"cold: exact original four outer cold phases");
 for(const r of cold.supervised_processes){const rec=supervised("cold/processes/"+r.side+"-"+r.phase,r.receipt);EQ(rec.argv.slice(0,4),["/usr/bin/python3.12","-I","-S","-B"],"cold: isolated original Python coordinator "+r.side+" "+r.phase);N(rec.argv.includes("--output")&&rec.argv.at(-1)===root+"/cold/"+r.side+"/"+(r.phase==="native"?"native":"source"),"cold: distinct output workspace "+r.side+" "+r.phase);}
 N(observed.length===128,"native-process: full two-cold 128 child census");
 X.processes.push(...observed.map(r=>({kind:"runtime-tool",...r})));
 return {status:"PASS_COMPLETE_ACTUAL_TWO_COLD_RUNTIME_BUILD_REPORTS",native,source:SOURCE,Owner:C.Owner_source,cold_builds:2,objects:126,runtime_native_children:128,separate_fresh_linker_children:8,paired_products:130,stack:cold.stack,complete_native_report_identities:cold.original_build_reports,object_bytes:builds.a.units.reduce((n,u)=>n+u.object_bytes,0),maximum_object_bytes:Math.max(...builds.a.units.map(u=>u.object_bytes)),actual_ELF_relocation_rows_received:false,raw_ELF_objects_received:false,whole_image_downloaded_here:false,application_executed:false,Torch_executed:false};
}

function reviewCurrent3777LinkerBinding(X){
 const {N,EQ,identity,pin,report,raw,contract:C,qualified:Q,repo,root,base,upstream,EMPTY,physical,flags}=X;
 const G=X.parseJSON(X.input.fixed.gate_contract).value;X.gateContract=G;
 for(const [key,name]of [["gate_contract","contract.json"],["gate_common","common.py"],["gate_run","run.py"]])EQ(identity(X.input.fixed[key]),C.repository_inputs[C.streamed_gate_namespace+"/"+name],"stream-source: whole original gate "+name);
 EQ(Q,C.qualified_streamed_linker,"stream-qualified: full activated historical qualification");EQ(Q.native,C.linker,"stream-qualified: actual historical executable pin");
 N(Q.run_id===50455917374&&Q.job_id===155684330402&&Q.attempt===1&&Q.head_sha==="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70","stream-qualified: immutable earlier actually qualified gate");
 const H=report("linker-source/result.json"),B=report("linker-bind/result.json"),S=report("streamed-linker/source/result.json"),T=report("streamed-linker/toolchain/build.json");
 N(H.status==="PASS_QUALIFIED_STREAMED_LINKER_CURRENT_SOURCE"&&S.status==="PASS_COMPLETE_FIXED_SOURCE_ADMISSION"&&B.status==="PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY","stream-source: complete source and fresh-binding outcomes");
 EQ(H.fresh_source,identity(raw("streamed-linker/source/result.json")),"stream-source: complete actual source result");
 EQ(B.candidate_source,G.candidate_source,"stream-source: exact candidate source");EQ(S.whole_candidate,G.candidate_source,"stream-source: fresh source identity");EQ(G.candidate_source,C.streamed_linker_source,"stream-source: current contract source identity");EQ(G.compiler,C.compiler,"stream-source: original fixed compiler");EQ(G.limits,C.limits,"stream-source: whole original resource contract");
 N(G.old_f5_global_capacity_inclusive===32768&&G.new_profile.per_object_nonzero_relocations_maximum_inclusive===32768&&G.new_profile.global_bitmap_retained_across_objects===true&&G.new_profile.two_pass_full_count_equality_required===true,"stream-source: original global versus new per-object capacity semantics");
 EQ(S.complete_candidate_composition.changed_functions,["f0","f4"],"stream-source: exact two changed functions");EQ(S.complete_candidate_composition.candidate,G.candidate_source,"stream-source: complete composition pin");
 N(S.complete_candidate_composition.whole_forward_and_global_and_coordinate_inverse===true&&S.complete_candidate_composition.original_global_capacity_profile_unchanged===true&&S.complete_candidate_composition.complete_unchanged_functions.length===42,"stream-source: full42 unchanged functions and original profile");
 const fixedExpected={};
 for(const [label,folder,key]of [["baseline",base,"baseline_inputs"],["current",repo,"current_inputs"]])for(const [path,p]of Object.entries(G[key]))fixedExpected[label+"/"+path]={path:folder+"/"+path,identity:p};
 fixedExpected["current-contract"]={path:repo+"/"+C.streamed_gate_namespace+"/contract.json",identity:identity(X.input.fixed.gate_contract)};
 fixedExpected["current-workflow"]={path:repo+"/"+G.workflow_path,identity:C.repository_inputs[G.workflow_path]};
 fixedExpected["upstream-contract"]={path:upstream+"/docs/HIA_SELFHOST_CORE_SUPPORT.json",identity:G.upstream_contract};
 EQ(Object.keys(S.complete_fixed_inputs).sort(),Object.keys(fixedExpected).sort(),"stream-fixed: complete230 original bindings");
 for(const [name,e]of Object.entries(fixedExpected)){const r=S.complete_fixed_inputs[name];N(r.path===e.path,"stream-fixed: actual absolute path "+name);EQ(r.identity,e.identity,"stream-fixed: complete original identity "+name);physical({...r.identity,mode:r.physical.st_mode&4095,stat:r.physical},e.identity,"stream "+name);}
 EQ(H.historical_qualification,B.historical_qualification,"stream-qualified: historical whole object preserved");
 const hist=B.historical_qualification;
 for(const k of ["run_id","job_id","head_sha","attempt","native"])EQ(hist[k],Q[k],"stream-qualified: historical field "+k);
 for(const [kind,rows]of [["complete_fixed_evidence",Q.evidence],["complete_object_reports",Q.object_reports]]){EQ(Object.keys(hist[kind]).sort(),Object.keys(rows).sort(),"stream-qualified: complete historical population "+kind);for(const [name,r]of Object.entries(rows)){EQ(hist[kind][name],pin(r),"stream-qualified: full original report "+name);EQ(C.repository_inputs[r.path],pin(r),"stream-qualified: historical source pin "+name);}}
 N(hist.historical_native_processes_received===65&&hist.historical_application_frames_received===22&&hist.original_physical_records_rewritten===false&&hist.historical_binary_downloaded_here===false,"stream-qualified: historical complete finite evidence scope");flags(hist,["current_application_executed","current_native_executed"],"historical binding");
 N(B.fresh_candidate_native_children===8&&B.independent_candidate_cold_builds===2&&B.current_original_control_builds===0&&B.current_finite_behavior_executions===0&&B.original_finite_behavior_evidence_reused===true,"stream-build: eight fresh children separate from reused finite behavior");
 EQ(B.native,C.linker,"stream-build: current actual qualified tool");flags(B,["application_executed","Torch_executed"],"fresh tools");N(B.all_fixed_inputs_unchanged===true,"stream-build: complete input stability");
 N(T.status==="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"&&T.all_inputs_unchanged===true&&T.original_capacity_controls===16&&T.host_seed_requires_Python_and_GNU_ld===true,"toolchain: original full build and reported16 capacity controls");
 N(T.upstream_commit===C.upstream_commit&&T.upstream===upstream,"toolchain: fixed upstream workspace");EQ(pin(T.tools.compiler),C.compiler,"toolchain: fixed compiler identity");N(T.tools.compiler.path===root+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler","toolchain: exact compiler path");
 flags(T,["native_application_built","native_application_executed","runtime_qualified","full_upstream_cold_qualification","historical_application_witness_compared"],"original toolchain");
 N(T.processes.length===12,"toolchain: separate twelve original bootstrap processes");
 for(const p of T.processes){N(p.returncode===0&&p.both_stream_eof===true&&p.timed_out===false&&p.timeout_seconds===600&&p.cwd===base,"toolchain-process: actual bounded original process "+p.label);EQ({bytes:p.stderr_bytes,sha256:p.stderr_sha256},EMPTY,"toolchain-process: complete empty stderr "+p.label);N(Array.isArray(p.argv)&&p.argv.length>0&&p.elapsed_ns>=0,"toolchain-process: original argument/time receipt "+p.label);}
 const boot=X.input.fixed.bootstrap,upsource=X.input.fixed.upstream_selfhost;
 EQ(identity(boot),C.base_inputs["tools/current_runtime/rankn_toolchain/bootstrap.py"],"toolchain-input: complete unchanged original bootstrap");
 EQ(identity(upsource),{bytes:466227,sha256:"388b182e42675f11435867dd99520e9452a4ff48e23c0766a3952b662acc7627"},"toolchain-input: complete fixed upstream selfhost");
 function constant(name){const m=boot.match(new RegExp("^"+name+' = "([0-9a-f]{64})"$',"m"));N(!!m,"toolchain-input: original full-source constant "+name);return m[1];}
 const tc=root+"/streamed-linker/toolchain",generated={
  [tc+"/hepta-compiler/native-compiler"]:"INITIAL_COMPILER",
  [tc+"/hepta-expanded/hia-native-compiler"]:"EXPANDED_COMPILER",
  [tc+"/hepta-modules-native/module-compiler"]:"MODULE_COMPILER",
  [tc+"/hepta-modules-native/module-linker"]:"MODULE_LINKER",
  [tc+"/hepta-stack-budget/native/stack-module-compiler"]:"STACK_COMPILER",
  [tc+"/hepta-current-entropy/generator-session-linker"]:"ENTROPY_LINKER"
 };
 const host=["/usr/bin/bash","/usr/bin/cmp","/usr/bin/git","/usr/bin/python3.12","/usr/bin/sha256sum","/usr/bin/x86_64-linux-gnu-ld.bfd"],seen={source:0,upstream:0,generated:0,host:0};
 const b=report("streamed-linker/cold-a/build.json");
 N(Object.keys(T.inputs).length===113,"toolchain-input: exact original113 input records");
 for(const [path,p]of Object.entries(T.inputs)){
  N(Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.mode)&&p.mode>0&&p.mode<=511,"toolchain-input: complete actual identity/mode "+path);
  if(path.startsWith(base+"/")){
   N(!!C.base_inputs[path.slice(base.length+1)],"toolchain-input: fixed source exists in original contract "+path);EQ(pin(p),C.base_inputs[path.slice(base.length+1)],"toolchain-input: complete fixed source "+path);seen.source++;
  }else if(path===upstream+"/examples/hia_bootstrap/selfhost.hepta"){
   EQ(pin(p),identity(upsource),"toolchain-input: whole upstream source");N(p.sha256===constant("COMPILER_SOURCE"),"toolchain-input: original compiler source constant");seen.upstream++;
  }else if(generated[path]){
   N(p.sha256===constant(generated[path])&&(p.mode&73)!==0,"toolchain-input: original compiled executable and mode "+path);seen.generated++;
  }else{
   N(host.includes(path)&&p.mode===493,"toolchain-input: exactly six original dynamic host executables "+path);seen.host++;
  }
  if(b.inputs[path])EQ(pin(b.inputs[path]),pin(p),"toolchain-input: actual intersection with fresh-linker snapshots "+path);
 }
 EQ(seen,{source:100,upstream:1,generated:6,host:6},"toolchain-input: complete separate input populations");
 EQ(Object.keys(T.inputs).filter(p=>host.includes(p)).sort(),host.slice().sort(),"toolchain-input: all six host identities retained");
 const cd=report("custody/result.json").original_reports["streamed-linker/toolchain"];
 N(cd.attempted_inputs===113,"toolchain-input: original custody captured all113 inputs");
 EQ(cd.original,identity(raw("streamed-linker/toolchain/build.json")),"toolchain-input: custody original report identity");
 const py=(name,args)=>["/usr/bin/python3.12","-I","-S","-B",base+"/"+name,...args];
 const profile=tc+"/hepta-profile-sources",expanded=tc+"/hepta-expanded",mods=tc+"/hepta-modules-sources",native=tc+"/hepta-modules-native",owned=tc+"/hepta-owned-modules",session=tc+"/hepta-owned-session-tools",stack=tc+"/hepta-stack-budget";
 const shared=["--source-root",upstream,"--capacity-adaptation",profile+"/adaptation.json"];
 const argv=[
 ["seed",py("tools/current_runtime/rankn_toolchain/bootstrap.py",["--upstream",upstream,"--output",tc+"/hepta-compiler","--seed-only"])],
 ["capacity-source",py("tools/compiler-profile/adapt.py",["--source-root",upstream,"--output",profile])],
 ["capacity-packer",py("tools/compiler-profile/generate_packer.py",["--source-root",upstream,"--output",profile])],
 ["capacity-native",["bash",base+"/tools/compiler-profile/rebuild.sh",tc+"/hepta-compiler/native-compiler",profile,expanded]],
 ["capacity-controls",py("tools/compiler-profile/check_capacity.py",["--compiler",expanded+"/hia-native-compiler","--output",tc+"/hepta-capacity-review"])],
 ["module-compiler-source",py("tools/modules/build_module_compiler.py",[...shared,"--output",mods])],
 ["module-linker-source",py("tools/modules/build_module_linker.py",[...shared,"--output",mods])],
 ["modules-native",["bash",base+"/tools/modules/rebuild.sh",expanded+"/hia-native-compiler",mods,native]],
 ["owned-native",py("tools/owned_modules/rebuild.py",[...shared,"--borrowed-tools",native,"--output",owned])],
 ["sessions-native",py("tools/owned_sessions/rebuild.py",["--source-root",upstream,"--owned-build",owned,"--owned-profile",base+"/tools/owned_modules/profile.json","--borrowed-tools",native,"--output",session])],
 ["stack-native",py("tools/stack_budget/rebuild.py",["--source-root",upstream,"--owned-build",owned,"--session-build",session,"--borrowed-tools",native,"--output",stack])],
 ["entropy-native",py("tools/current_runtime/entropy_linker/build_tool.py",["--upstream",upstream,"--stack-build",stack,"--output",tc+"/hepta-current-entropy"])]
 ];
 for(let i=0;i<argv.length;i++){N(T.processes[i].label===argv[i][0],"toolchain-process: original source order "+i);EQ(T.processes[i].argv,argv[i][1],"toolchain-process: entire original command "+argv[i][0]);}
 X.notes.push({scope:"original bootstrap",reported_inputs:113,fully_fixed_source_inputs:101,generated_fixed_SHA_executables:6,dynamic_host_executables:host.map(path=>({path,...T.inputs[path]})),whole_host_or_generated_executable_bytes_downloaded_here:false,original_custody_snapshot_archive_received_here:false});
 return{status:"PASS_COMPLETE_CURRENT_AND_HISTORICAL_LINKER_BINDING",qualified_linker:C.linker,historical_run_id:Q.run_id,historical_evidence_files:8,historical_object_reports:18,historical_native_processes:65,original_toolchain_processes:12,original_capacity_controls_reported:16,current_finite_behavior_reexecuted:false};
}

function reviewCurrent3777FreshLinkerBuilds(X){
 const {N,EQ,identity,pin,report,raw,contract:C,root,repo,base,upstream,EMPTY,physical,integer,supervised,flags}=X;
 const G=X.gateContract,B=report("linker-bind/result.json"),S=report("streamed-linker/source/result.json"),names=["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"],builds={},children=[];
 for(const label of ["cold-a","cold-b"]){
  const d="streamed-linker/"+label,b=report(d+"/build.json"),r=B.complete_builds[label],a=report(d+"/source-admission.json"),driver=report(d+"/driver-result.json");builds[label]=b;
  EQ(r.complete_build_report,identity(raw(d+"/build.json")),"stream-build: whole four-child report "+label);
  N(b.status==="PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"&&b.all_inputs_unchanged===true&&b.native_identity_locked===false&&b.native_lock===null&&b.all_other_42_image16_functions_unchanged===true&&b.all_other_entropy_instructions_unchanged===false,"stream-build: actual new unpinned bootstrap outcome "+label);
  EQ([b.input_bytes,b.application_image_limit,b.workspace_bytes,b.stack_bytes],[33554432,16777216,33554432,8388608],"stream-build: original resource limits "+label);
  EQ(b.processes.map(p=>p.name),names,"stream-build: four actual original children "+label);
  EQ(r.complete_four_children.map(p=>p.complete_original_receipt),b.processes,"stream-build: every entire original child receipt "+label);
  EQ(r.native,C.linker,"stream-build: complete actual tool identity "+label);EQ({bytes:b.native_bytes,sha256:b.native_sha256},C.linker,"stream-build: actual report executable identity "+label);
  physical({...r.native,mode:r.native_physical.st_mode&4095,stat:r.native_physical},C.linker,"fresh tool "+label);
  N((r.native_physical.st_mode&4095)===448,"stream-build: actual generated 0700 executable "+label);
  flags(b,["candidate_executed","application_executed","acceptance_qualified","full_pytorch_rewrite_complete"],"fresh tool report "+label);
  N(b.new_object_streaming_profile===true&&b.complete_entropy_source_inverse===true&&b.complete_bootstrap_authoring_inverse===true&&b.application_startup_unchanged===true,"stream-build: complete original derivations "+label);
  EQ(a.complete_streamed_source_composition,S.complete_candidate_composition,"stream-build: complete composition unchanged "+label);N(a.all_42_other_image16_bodies_unchanged===true,"stream-build: exact f5 and other42 functions "+label);EQ(a.source_sha256,G.candidate_source.sha256,"stream-build: complete compile source "+label);
  EQ(report(d+"/stream-build-derivation.json"),b.build_derivation,"stream-build: separately exported full builder derivation "+label);
  N(driver.status==="PASS_COLD_CANDIDATE_BUILD"&&driver.complete_four_native_processes_required===true&&driver.error===null&&driver.new_native_pin_predeclared===false,"stream-build: actual complete driver outcome "+label);EQ(driver.candidate_source,G.candidate_source,"stream-build: exact driver source "+label);
  EQ(Object.keys(b.inputs).sort(),Object.keys(b.complete_input_snapshots).sort(),"stream-snapshot: exact complete original population "+label);
  for(const [path,p]of Object.entries(b.inputs)){
   const s=b.complete_input_snapshots[path];EQ(pin(s),pin(p),"stream-snapshot: complete immutable source "+label+" "+path);N(s.mode===p.mode&&s.path==="input-snapshots/"+p.sha256+".bin","stream-snapshot: complete content-addressed snapshot "+label+" "+path);
   if(X.expected[path])EQ(pin(p),X.expected[path],"stream-snapshot: exact fixed input "+label+" "+path);
  }
  for(let i=0;i<4;i++){
   const p=b.processes[i],c=r.complete_four_children[i],compile=p.name.startsWith("compile"),bootstrap=p.name==="link-bootstrap";
   const tool=compile?root+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler":bootstrap?root+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-linker-linker":root+"/"+d+"/link-bootstrap/tool";
   EQ(p.argv,[tool],"stream-process: actual exact executable "+label+" "+p.name);
   N(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.timed_out===false,"stream-process: complete original successful both-EOF receipt "+label+" "+p.name);
   EQ({bytes:p.stdin_bytes,sha256:p.stdin_sha256},c.stdin,"stream-process: complete original stdin "+label+" "+p.name);EQ(X.streamPin(p,"stdout"),c.stdout,"stream-process: complete stdout receipt "+label+" "+p.name);EQ(X.streamPin(p,"stderr"),EMPTY,"stream-process: complete empty stderr "+label+" "+p.name);EQ(c.stderr,EMPTY,"stream-process: separate entire stderr receipt "+label+" "+p.name);
   EQ(r.complete_products[p.name],c.stdout,"stream-process: actual original native product "+label+" "+p.name);
   N(c.current_tool_physical.st_size>0&&(c.current_tool_physical.st_mode&4095)===448,"stream-process: actual tool physical mode "+label+" "+p.name);
   if(compile){N(p.tool_sha256===C.compiler.sha256&&p.stdout_bytes<=1048576,"stream-process: original compiler and object bound "+label+" "+p.name);N(p.stdin_sha256===(p.name==="compile-bootstrap"?b.bootstrap_source_sha256:G.candidate_source.sha256),"stream-process: complete generated HIA input "+label+" "+p.name);}
   else{const obj=r.complete_products[bootstrap?"compile-bootstrap":"compile-entropy"];N(p.stdin_bytes===obj.bytes+42,"stream-process: original one-object request byte length "+label+" "+p.name);N(p.tool_sha256===(bootstrap?G.original_tool_linker_sha256:r.complete_products["link-bootstrap"].sha256),"stream-process: entire correct native linker "+label+" "+p.name);}
   children.push({kind:"streamed-linker-tool",cold:label,name:p.name,argv:p.argv,stdin:c.stdin,stdout:c.stdout,stderr:c.stderr,tool_sha256:p.tool_sha256,elapsed_seconds:p.elapsed_seconds});
  }
  EQ(r.complete_products["link-entropy"],C.linker,"stream-process: final actual tool bytes "+label);
  const rec=supervised("streamed-linker/processes/"+label);
  EQ(rec.argv,["/usr/bin/python3.12","-I","-S","-B",repo+"/"+C.streamed_gate_namespace+"/build.py","--baseline",base,"--upstream",upstream,"--stack-build",root+"/streamed-linker/toolchain/hepta-stack-budget","--output",root+"/"+d],"stream-build: same-workspace original full CLI "+label);
 }
 EQ(builds["cold-a"].inputs,builds["cold-b"].inputs,"stream-snapshot: all whole original inputs equal");EQ(builds["cold-a"].complete_input_snapshots,builds["cold-b"].complete_input_snapshots,"stream-snapshot: all complete snapshot identities equal");
 EQ(B.complete_builds["cold-a"].complete_products,B.complete_builds["cold-b"].complete_products,"stream-build: all four original native products equal");
 const a=B.complete_builds["cold-a"].native_physical,b=B.complete_builds["cold-b"].native_physical;
 N(integer(a.st_dev,"fresh")!==integer(b.st_dev,"fresh")||integer(a.st_ino,"fresh")!==integer(b.st_ino,"fresh"),"stream-build: genuinely independent device/inode records");
 const expectedProducts=["bootstrap-authoring.txt","bootstrap.hepta","bootstrap-prefix.bin","bootstrap-startup-authoring.txt","linker.hepta","derived-build.py","stream-build-derivation.json","source-admission.json","generator-session-linker-object-stream"];
 for(const n of names)expectedProducts.push(...["input.bin","stdout.bin","stderr.bin"].map(p=>n+"/"+p),n+"/"+(n.startsWith("compile")?"object.o":"tool"));
 const snap=new Map(Object.values(builds["cold-a"].complete_input_snapshots).map(s=>[s.path,pin(s)]));expectedProducts.push(...[...snap.keys()].sort());
 EQ(B.complete_equal_files.map(r=>r.path),expectedProducts,"stream-equality: all original products and immutable input snapshots");
 for(const row of B.complete_equal_files){N(row.complete_bytes_equal===true&&row.distinct_devices_and_inodes===true,"stream-equality: complete original bytes and physical independence "+row.path);if(snap.has(row.path))EQ(row.identity,snap.get(row.path),"stream-equality: complete original snapshot "+row.path);if(row.path==="generator-session-linker-object-stream")EQ(row.identity,C.linker,"stream-equality: actual full tool");if(row.path==="linker.hepta")EQ(row.identity,G.candidate_source,"stream-equality: actual original HIA input");}
 N(children.length===8,"stream-process: separate eight original native children");X.processes.push(...children);
 return{status:"PASS_COMPLETE_TWO_FRESH_LINKER_COLD_BUILD_REPORTS",native:C.linker,fresh_native_children:8,independent_colds:2,complete_paired_products:B.complete_equal_files.length,complete_input_snapshots:Object.keys(builds["cold-a"].complete_input_snapshots).length,raw_tool_bytes_downloaded_here:false,application_executed:false,Torch_executed:false};
}

function reviewCurrent3777SupplementaryBindings(X){
 const {N,EQ,identity,pin,report,raw,contract:C,plan,root,repo,base,upstream,NS,SN,SOURCE,physical,supervised}=X;
 const A=report("admission/result.json"),Q=A.complete_source_proof,L=report("admission/literal/source-admission.json");
 const expectedExtras={[root+"/admission/complete-source/composed.hepta"]:SOURCE,[root+"/admission/literal/aggregate.hepta"]:SOURCE};
 for(const p of ["admission/frozen63/partition.json","admission/independent-source/build.json","admission/literal/composition.json","admission/literal/source-admission.json"])expectedExtras[root+"/"+p]=identity(raw(p));
 for(const [desc,name]of [[Q.complete_actual_composition.complete_report_parts,"composition.json"],[Q.complete_literal_report_parts,"source-admission.json"]]){
  const i=desc.complete_index;
  const ordered={schema:i.schema,whole:{bytes:i.whole.bytes,sha256:i.whole.sha256},whole_path:i.whole_path,maximum_part_bytes:i.maximum_part_bytes,parts:i.parts.map(p=>({ordinal:p.ordinal,offset:p.offset,path:p.path,bytes:p.bytes,sha256:p.sha256})),full_report_preserved:i.full_report_preserved};
  const rawIndex=JSON.stringify(ordered,null,2)+"\n";
  EQ(identity(rawIndex),desc.index,"sidecar: entire original immutable index serialization "+name);
  expectedExtras[root+"/admission/literal/"+name+".parts.json"]=desc.index;
  for(const p of i.parts)expectedExtras[root+"/admission/literal/"+p.path]=pin(p);
 }
 const proofFiles=A.complete_source_binding.complete_source_proof_files;
 EQ(Object.keys(proofFiles).sort(),Object.keys(X.expected).concat(Object.keys(expectedExtras)).sort(),"source-proof: all379 complete actual physical sources and derived files");
 for(const [path,p]of Object.entries(expectedExtras))physical(proofFiles[path],p,"source proof extra "+path);
 const I=report("admission/independent-source/build.json"),want={};
 want[repo+"/"+C.affinity_builder_path]=C.repository_inputs[C.affinity_builder_path];want[root+"/admission/frozen63/manifest.json"]=plan.manifest_identity;want[root+"/admission/frozen63/runtime.hepta"]=SOURCE;
 for(const u of plan.unit_roster)want[root+"/admission/frozen63/"+u.path]=u.source;
 EQ(Object.keys(I.inputs).sort(),Object.keys(want).sort(),"source-input: all66 exact original check-only inputs");for(const [path,p]of Object.entries(want))EQ(I.inputs[path],p,"source-input: full original check-only source "+path);
 const python=["/usr/bin/python3.12","-I","-S","-B"];
 const partitionArgs=output=>[...python,repo+"/"+C.partitioner_path,"--runtime",root+"/admission/complete-source/composed.hepta","--rng",repo+"/"+C.rng_path,"--owners",repo+"/"+C.owners_path,"--name",C.partition_name,"--prefix",C.partition_prefix,"--output",output];
 const args={
  "admission/processes/literal-compose":[...python,repo+"/"+NS+"compose.py","--base",base,"--output",root+"/admission/literal"],
  "admission/processes/frozen-partition":partitionArgs(root+"/admission/frozen63"),
  "admission/processes/independent-source":[...python,repo+"/"+C.affinity_builder_path,"--manifest",root+"/admission/frozen63/manifest.json","--source-root",root+"/admission/frozen63","--check-only","--output",root+"/admission/independent-source"]
 };
 for(const side of ["a","b"]){args["cold/processes/"+side+"-partition"]=partitionArgs(root+"/cold/"+side+"/source");args["cold/processes/"+side+"-native"]=[...python,repo+"/"+NS+"native_build.py","--base",base,"--upstream",upstream,"--manifest",root+"/cold/"+side+"/source/manifest.json","--source-root",root+"/cold/"+side+"/source","--compiler",root+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler","--linker",root+"/streamed-linker/cold-"+side+"/generator-session-linker-object-stream","--output",root+"/cold/"+side+"/native"];}
 for(const [dir,argv]of Object.entries(args))EQ(report(dir+"/runner.json").argv,argv,"exact-cli: all source/partition/native coordinator arguments "+dir);
 const got=X.processes.filter(r=>r.kind==="supervisor").map(r=>r.path).sort();
 EQ(got,X.expectedSupervisorPaths,"supervisor: all17 received full receipts actually audited exactly once");
 N(new Set(X.processes.filter(r=>r.kind==="supervisor").map(r=>r.pid)).size===17,"supervisor: all original independently started coordinator PIDs");
 return {status:"PASS_FULL_SIDECAR_SOURCE_INPUT_AND_COORDINATOR_BINDINGS",complete_source_proof_files:379,independent_source_inputs:66,lossless_original_sidecar_indices:2,all17_supervisors_checked:true};
}
const X=makeCurrent3777EvidenceContext(input,identity,parseJSON);
const sections={run:reviewCurrent3777RunCustody(X),source:reviewCurrent3777SourceEvidence(X),linker_binding:reviewCurrent3777LinkerBinding(X),fresh_linker:reviewCurrent3777FreshLinkerBuilds(X),cold:reviewCurrent3777ColdEvidence(X),supplement:reviewCurrent3777SupplementaryBindings(X)};
const complete_reports=Object.keys(input.files).sort().map(path=>({path,...identity(input.files[path])}));
return {schema:'heptatorch.current3777.matrix.actual-native.independent-report-review.v1',status:'PASS_COMPLETE_ACTUAL3777_DOUBLE_COLD_REPORT_EVIDENCE',run_id:50494832298,job_id:155805203695,head_sha:'0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237',attempt:1,source:X.SOURCE,Owner:X.contract.Owner_source,native:sections.cold.native,checks:Object.values(X.counts).reduce((a,n)=>a+n,0),check_categories:X.counts,sections,complete_reports,complete_current_source_files:X.sourceRows,complete_actual_process_bindings:X.processes,complete_actual_paired_products:X.products,qualification:'CURRENT3777_NATIVE_BUILD_ONLY',application_executed:false,application_executed_by_reader:false,application_complete_reports_received:false,application_qualification_performed:false,current_native_identity_verified_from_both_current_build_reports:true,baseline_native_identity_alone_is_not_current_qualification:true,Torch_executed:false,whole_artifact_received:false,raw_ELF_objects_received:false,actual_ELF_relocation_rows_received:false,source_call_prediction_is_not_an_ELF_count:true,original_global_prediction_accepted:false,original_failures_reclassified:false};
}
