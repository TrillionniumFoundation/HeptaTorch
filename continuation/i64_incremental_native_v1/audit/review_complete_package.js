(async function review({read,identity}, input) {
const checks=[],cache=new Map(),pins=new Map();
const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
function need(ok,name,detail=null){if(!ok)throw Error("I64_REVIEW "+name);checks.push({name,detail});}
async function whole(p){
 need(p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"typed complete pin",p.path);
 const k=p.blob_sha+":"+p.bytes+":"+p.sha256;
 if(!cache.has(k)){
  let r;
  if(p.bytes>1048576){
   const m=JSON.parse(await whole(input.physical_original_manifest));
   need(stable(m.original)===stable(p),"fixed original complete parts manifest");r="";
   for(const item of m.parts){need(item.offset_bytes===identity(r).bytes,"contiguous original part offset",item.offset_bytes);r+=await whole(item.pin);}
   need(m.parts.length===m.parts_count&&identity(r).bytes===m.total_bytes,"all original physical parts consumed");
  }else r=await read(p);
  need(stable(identity(r))===stable({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole body identity",p);cache.set(k,r);
 }
 pins.set(p.path+"@"+k,p);return cache.get(k);
}
function replay(before,after,edits,name){
 let v=before;
 for(const e of edits){need(typeof e.before==="string"&&typeof e.after==="string"&&e.before&&e.after&&e.before!==e.after&&Number.isSafeInteger(e.count)&&e.count>0,name+" literal shape");need(v.split(e.before).length-1===e.count,name+" forward count",e.count);v=v.split(e.before).join(e.after);}
 need(v===after,name+" full forward");
 for(const e of [...edits].reverse()){need(v.split(e.after).length-1===e.count,name+" inverse count",e.count);v=v.split(e.after).join(e.before);}
 need(v===before,name+" full inverse");
}
function marker(raw,s,name){need(raw.includes(s),name||s);}
const W=JSON.parse(await whole(input.workflow_input)),wf=await whole(input.workflow),builder=await whole(input.workflow_builder);
need(W.schema==="heptatorch.i64-incremental.actual-workflow-input.v1","W schema");
const files=new Map();
for(const p of W.files){need(!files.has(p.path),"one current identity per path",p.path);files.set(p.path,p);await whole(p);}
need(W.file_count===files.size&&W.python_count===W.files.filter(p=>p.path.endsWith(".py")).length,"all current files and Python bodies",{files:W.file_count,Python:W.python_count});
need(W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0),"current full byte sum",W.full_file_bytes);
function bound(p){need(stable(files.get(p.path))===stable(p),"exact current fixed relation",p.path);}
const I=JSON.parse(await whole(W.repair_input)),F=JSON.parse(await whole(W.reference_input));
Object.values(W.programs).forEach(bound);Object.values(I.programs).forEach(bound);I.fixed_dependencies.forEach(bound);
Object.values(F.programs).forEach(bound);Object.values(F.dependencies).forEach(bound);
need(stable(I.programs)===stable(W.repair_programs)&&stable(I.fixed_dependencies)===stable(W.repair_fixed_dependencies),"whole composed input relation");
need(stable(F.programs)===stable(W.reference_programs)&&stable(F.dependencies)===stable(W.reference_fixed_dependencies),"whole reference input relation");

for(const [name,pin] of Object.entries(input.derivations)){
 const D=JSON.parse(await whole(pin));
 if(name==="preparation"){
  const parent=await whole(D.original_workflow);
  need(D.blocks.length===2&&D.complete_original_run_regions.length===2,"two full original reference preparation blocks");
  for(let n=0;n<2;n++){
   const b=D.blocks[n],r=D.complete_original_run_regions[n];
   need(parent.slice(r.offset_bytes,r.offset_bytes+r.bytes)===r.complete_indented_source,"whole original workflow region",n);
   need(stable(identity(r.complete_indented_source))===stable({blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256}),"original run region identity",n);
   const unindent=r.complete_indented_source.split("\n").slice(0,-1).map(s=>{need(s.startsWith(" ".repeat(10)),"exact run indentation");return s.slice(10);}).join("\n")+"\n";
   need(unindent===b.complete_before,"whole original body unindent",n);
   replay(b.complete_before,b.complete_after,b.edits,"preparation block"+n);
  }
  need(await whole(D.program)===D.new_complete_header+D.blocks.map(b=>b.complete_after).join(""),"complete preparation concatenation");
 }else{
  const before=await whole(D.before),after=await whole(D.after);
  need(before===D.complete_before_source&&after===D.complete_after_source,name+" complete original source");
  replay(before,after,D.edits,name);
  for(const r of D.unchanged_complete_regions||[])need(before.split(r.complete_source).length-1===r.source_occurrences&&after.split(r.complete_source).length-1===r.source_occurrences,name+" whole preserved region");
  if(name==="composition"){
   const H=D.original_full_Custody_and_thirteen_helpers;
   need(before.slice(H.offset_before,H.offset_before+H.bytes)===H.complete_source&&after.slice(H.offset_after,H.offset_after+H.bytes)===H.complete_source,"all original Custody and thirteen helper bytes");
  }
 }
}
need(stable(Object.keys(I.families))===stable(["shift","divrem"]),"same-parent family order");
const routes=[];
for(const family of ["shift","divrem"]){
 const p=I.families[family].input;bound(p);
 const FI=JSON.parse(await whole(p));
 bound(FI.programs.cases);bound(FI.programs.source_controls);
 need(stable(FI.original_contract)===stable(I.original_contract)&&stable(FI.original_source_proof)===stable(I.original_source_proof),"same complete original parent",family);
 for(const r of FI.whole_function_routes){
  bound(r.before);bound(r.after);
  const b=await whole(r.before),a=await whole(r.after);
  replay(b,a,r.edits,family+"/"+r.name);
  routes.push({...r,family,before_body:b,after_body:a});
 }
}
need(routes.length===5&&new Set(routes.map(r=>r.name)).size===5&&stable(routes.map(r=>r.name))===stable(I.changed_functions),"five disjoint ordered whole-function routes");
for(const u of input.original_units){
 const before=await whole(u.pin);let after=before;
 const selected=routes.filter(r=>r.owner_unit===u.unit);
 for(const r of selected){need(after.split(r.before_body).length===2,"unique complete same-parent function",r.name);after=after.replace(r.before_body,r.after_body);}
 need(stable(identity(after))===stable(I.expected_composed_owner_units[u.unit]),"whole final combined unit identity",u.unit);
 let inverse=after;for(const r of [...selected].reverse()){need(inverse.split(r.after_body).length===2,"unique combined inverse function",r.name);inverse=inverse.replace(r.after_body,r.before_body);}
 need(inverse===before,"whole two-family unit inverse",u.unit);
}
need(stable(I.composed_runtime_counts)===stable({functions:4211,blocks:43198,instructions:198504})&&I.composed_external_call_sites===22155,"full declared composed runtime counts");
need(I.expected_composed_runtime.bytes===14593123&&I.expected_composed_runtime.sha256==="9ba836773837b0b55f1b7a4767adebb29e276b9a5c5e43d5d7cf06b1489c3881","root independently derived complete aggregate");

const CI=JSON.parse(await whole(I.client_input)),CR=JSON.parse(await whole(CI.routes));
need(stable(CR.final_client14)===stable(I.expected_client14)&&Object.keys(CR.final_client14).length===14,"complete final client14 relation");
need(CR.files.length===3&&CR.files.reduce((n,r)=>n+r.literal_edits.length,0)===5&&CR.operations.length===8,"three complete files five insertions eight operations");
for(const r of CR.files){bound(r.before);bound(r.after);replay(await whole(r.before),await whole(r.after),r.literal_edits.map(e=>({...e,count:1})),"client/"+r.path);}
for(const [path,pin]of Object.entries(CR.original_client14)){
 const p=CI.fixed_dependencies.find(p=>p.path.endsWith("/client14/"+path));
 need(p!==undefined&&stable({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})===stable(pin),"complete original client member",path);bound(p);await whole(p);
 if(!CR.files.some(r=>r.path===path))need(stable(CR.final_client14[path])===stable(pin),"every other whole client member unchanged",path);
}
need(stable(Object.keys(W.native_families))===stable(["shift","divrem","public"]),"all three ordered native families");
need(stable(Object.keys(W.reader_format_controls))===stable(["shift","divrem","public"]),"all three ordered SOURCE parser families");
const nativeContracts={shift:{function:"run_native",reader:"read_complete_native",style:"wrapped",file:"REPORT.json",args:["A","custody","I","repository","binary","expected_binary_pin","reference_path","reference_pin","output"]},divrem:{function:"run_native",reader:"read_complete_native",style:"report",file:"report.json",args:["A","custody","I","repository","binary","expected_binary_pin","reference_path","reference_pin","output"]},public:{function:"run_public_native",reader:"read_public_report",style:"readback",file:"REPORT.json",args:["A","custody","repository","binary","expected_binary_pin","client14","reference_files","output"]}};
function signature(raw,name){
 const m=raw.match(new RegExp("def "+name+"\\(([\\s\\S]*?)\\):"));need(m!==null,"whole function signature",name);return m[1].split(",").map(s=>s.trim()).filter(Boolean);
}
for(const [family,c]of Object.entries(nativeContracts)){
 const spec=W.native_families[family],cp=W.reader_format_controls[family];bound(spec.worker);bound(spec.reader);bound(cp.program);
 const worker=await whole(spec.worker),reader=await whole(spec.reader),control=await whole(cp.program);
 need(stable(signature(worker,c.function))===stable(c.args),"actual native producer positional API",family);
 const expected=family==="public"?["A","custody","repository","output","expected_binary_pin","client14","reference_files"]:c.args;
 need(stable(signature(reader,c.reader))===stable(expected),"actual stopped reader positional API",family);
 need(spec.reader_function===c.reader&&spec.result_style===c.style&&spec.report_relative===c.file,"saved report and return style",family);
 marker(worker,spec.worker_status,family+" fixed producer status");marker(reader,spec.reader_status,family+" fixed readback status");
 need(stable(signature(control,"source_controls"))===stable(["A","reader"]),"actual SOURCE parser API",family);
 if(family!=="divrem")need(stable(cp.program)===stable(spec.reader),"same imported parser instance",family);
 const counts={shift:[18,3,15],divrem:[17,2,15],public:[15,2,13]}[family];
 need(stable([cp.expected.total,cp.expected.positive,cp.expected.negative])===stable(counts),"complete SOURCE parser population",family);
 for(const k of ["actual_native_executed","actual_Torch_executed","actual_Owner_observed","native_output_replayed","qualification"])need(cp.expected[k]===false,"synthetic SOURCE has no native authority",family+"/"+k);
}
need(W.source_reader_format_populations.total===50,"all50 parser SOURCE cases");
const R=await whole(W.programs.read_outputs),bridge=await whole(W.programs.native_bridge),run=await whole(W.programs.runner),ref=await whole(F.programs.reference);
marker(R,'if A.same(control_pin, reader_pin):\n            program = reader',"original parser function identity retained");
marker(R,'name_key = "name" if family == "divrem" else "control"',"original producer control row schema");
const freeze=bridge.indexOf("returned = A.decode(A.encode(returned))"),readat=bridge.indexOf('actual_raw = inputs.read(');
need(freeze>=0&&freeze<readat,"original returned custody frozen before any added read");
marker(bridge,'elif spec["result_style"] == "readback":',"explicit complete public readback return");
marker(bridge,'A.same(returned, report["complete_native_readback"])',"entire public second readback equality");
marker(ref,"actual_Torch_reference=False","initial reference execution claim false");
marker(ref,'actual_oracle_build_commit',"observed wheel identity separate");
need(W.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&W.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","two distinct exact source/build commits");
need(F.complete_reference_children===11&&F.reference_attempts===318&&F.child_deadline_seconds===600,"complete finite actual-reference plan");

const recovery=JSON.parse(await whole(W.recovery_input));
need(stable(recovery.files)===stable(W.recovery_program_files)&&stable(recovery.retained_files)===stable(W.retained_files),"full original recovery input");
need(W.retained_files.length===68&&W.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b","fixed Git source/toolchain carrier");
const built=Function(builder+";return buildWorkflow")()(W,input.workflow_input);
need(built===wf,"complete executable workflow builder equals whole published YAML");
const current=[...W.files.map(p=>p.path),input.workflow_input.path,input.workflow.path],retained=W.retained_files.map(p=>p.path);
const lists=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/.*\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(13)));
need(lists.length===4&&stable(lists)===stable([current,retained,current,retained]),"both jobs exact current/retained sparse lists",{current:current.length,retained:retained.length});
need(!wf.includes("\n    env:")&&!wf.includes("runner.temp"),"no unavailable job.env runner context");
need(wf.includes("    runs-on: ubuntu-24.04-arm\n")&&wf.includes("    runs-on: ubuntu-24.04\n"),"independent actual ARM SOURCE and x86 native jobs");
need(!wf.includes("\n    needs:"),"native reexecutes same-job SOURCE without transferring another job qualification");
for(const [mode,M]of Object.entries(W.execution_modes)){
 marker(wf,"  "+M.job+":",mode+" exact job");
 marker(wf,'--mode '+mode+' \\',mode+" actual CLI");
 marker(wf,'$GITHUB_WORKSPACE/'+M.current_checkout,mode+" actual checkout CLI");
}
need(stable(W.deadlines_seconds)===stable({recovery:2040,composition:600,reference_source:600,cold:2040,original_builder:330,original_tool:120,reference_preparation:2040,reference_parent:6900,each_original_private_child:600,each_native_worker:600}),"all fixed nested deadlines");
marker(run,'scope / "recovery-process", 2040',"recovery outer exceeds original inner600");
marker(run,'base_environment=True',"original BASE3 SOURCE/native supervision");
marker(run,'for family in ("shift", "divrem", "public"):',"all three family execution order");
marker(run,'report["native_family_failures"] == []',"all family failures block qualification");
marker(run,'target_source_version_equivalence_qualified=False',"source-version equivalence not granted");
need(W.console.single_job_budget_bytes===2097152&&W.console.source_roles===27&&W.console.native_roles===136,"one unchanged complete bounded console per job");
const emit=await whole(W.programs.emit);
marker(emit,"assert E.LIMIT == 2 * 1024 * 1024","single bounded emitter");
need(wf.split("uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02").length-1===2,"one complete artifact per job");
need(wf.split("persist-credentials: false").length-1===4,"both detached checkouts retain no git credentials");
const nowWords=[];
for(const [name,p]of Object.entries(W.programs))nowWords.push({name,pin:p});
return {schema:"heptatorch.i64-incremental.hosted-complete-interface-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_RELATIONS_ONLY",checks:checks.length,whole_body_count:cache.size,whole_body_bytes:[...cache.values()].reduce((n,r)=>n+identity(r).bytes,0),complete_immutable_sources:[...pins.values()],current_source_files:W.file_count,current_full_Python_bodies:W.python_count,current_source_bytes:W.full_file_bytes,current_paths_per_job:current.length,retained_paths_per_job:retained.length,complete_unit_routes:routes.map(r=>({family:r.family,name:r.name,owner_unit:r.owner_unit,before:r.before,after:r.after})),native_return_contracts:nativeContracts,actual_CPython_SOURCE_executed:false,actual_HIA_cold_or_native_executed:false,actual_Torch_executed:false,native_qualification_granted:false,full_PyTorch_qualification:false,all_checks:checks};
})
