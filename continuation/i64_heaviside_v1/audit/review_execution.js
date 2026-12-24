const FIXED = {"input":{"path":"continuation/i64_heaviside_v1/execution-input.json","blob_sha":"073285a1e78ebb374fb43db6ba23fa024a3e4d83","bytes":31780,"sha256":"3cd7a63966a36684a4fd9fe7d0a70fd170ba668d8a3d5bc29282bf1f1640e557"},"derivation":{"path":"continuation/i64_heaviside_v1/complete-execution-derivation.json","blob_sha":"f20b1efdcc7820b83532ea3a85087f0af2bdbd12","bytes":112022,"sha256":"f2602c550ca13f49f898eaacee7986fb10475650ced9530294403355a5a2a79b"},"wheel_manifest":{"path":"continuation/i64_incremental_native_v1/audit/wheel-anchor-parts/manifest.json","blob_sha":"203600ace793c861db6a6c0d357d70756677dfb3","bytes":2727,"sha256":"48e1203fc6a5bf2fe0325689098a420c5bb81ccb3a14cc5c6389b89aa7753de9"}};

function stable(x){return Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;}
function same(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
function region(raw,name,kind="def"){const at=raw.indexOf(kind+" "+name+(kind==="def"?"(":""));if(at<0)throw Error("missing "+name);const m=[...raw.slice(at+1).matchAll(/^(?:class|def) /gm)];let end=m.length?at+1+m[0].index:raw.indexOf("if __name__",at);if(end<0)end=raw.length;return raw.slice(at,end).trimEnd()+"\n";}
async function reviewExecution(IO,H){
 const assertions=[],logical=new Map(),physical=new Map(),bodies=new Map();
 const need=(ok,name)=>{if(!ok)throw Error(name);assertions.push({name,pass:true});};
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function direct(p){const k=p.path+"@"+p.blob_sha;if(physical.has(k))return bodies.get(k);const raw=await IO.read(p);need(same(H.identity(raw),identity(p)),"physical whole three-ID "+k);physical.set(k,p);bodies.set(k,raw);return raw;}
 async function read(p){const k=p.path+"@"+p.blob_sha;if(logical.has(k))return bodies.get(k);let raw;
  if(p.bytes>1048576){need(p.path==="compatibility/pytorch-official-wheel-members.json","only large original anchor");const m=JSON.parse(await direct(FIXED.wheel_manifest));need(same(m.original,p)&&m.parts_count===6&&m.parts.length===6,"fixed full parts manifest");raw="";let at=0;
   for(const part of m.parts){const r=await direct(part.pin);need(part.offset_bytes===at&&H.utf8(r).length===part.pin.bytes,"complete ordered part "+part.pin.path);raw+=r;at+=part.pin.bytes;}
   need(at===p.bytes&&same(H.identity(raw),identity(p)),"whole anchor reassembly");
  }else raw=await direct(p);logical.set(k,p);bodies.set(k,raw);return raw;}
 const W=JSON.parse(await read(FIXED.input)),D=JSON.parse(await read(FIXED.derivation));
 need(W.schema==="heptatorch.i64-heaviside.execution-input.v1","execution schema");
 need(W.files.length===65&&W.file_count===65&&new Set(W.files.map(p=>p.path)).size===65,"65 unique runtime files");
 need(W.python_count===38&&W.files.filter(p=>p.path.endsWith(".py")).length===38&&W.full_file_bytes===3539061&&W.files.reduce((a,p)=>a+p.bytes,0)===3539061,"complete38 Python and3539061 bytes");
 for(let at=0;at<W.files.length;at+=6){const results=await Promise.allSettled(W.files.slice(at,at+6).map(read));for(const r of results)if(r.status!=="fulfilled")throw r.reason;}
 const catalog=new Map(W.files.map(p=>[p.path,p]));
 const closed=(p,label)=>need(same(catalog.get(p.path),{path:p.path,...identity(p)}),"runtime closure "+label);
 for(const [k,p]of Object.entries(W.programs))closed(p,k);
 for(const [k,p]of Object.entries(W.inputs))closed(p,k);
 const core=JSON.parse(await read(W.inputs.source)),N=JSON.parse(await read(W.inputs.native)),RI=JSON.parse(await read(W.inputs.reference)),OI=JSON.parse(await read(W.original_reference_input));
 for(const p of [...core.fixed_dependencies,...N.fixed_dependencies,...Object.values(RI.dependencies),...D.exact_prepare_files])closed(p,p.path);
 for(const [k,row]of Object.entries(W.fixed_native_pair))for(const n of ["input","worker","reader"])closed(row[n],k+":"+n);
 need(core.fixed_dependencies.length===31&&N.fixed_dependencies.length===34&&same(N.fixed_dependencies.slice(0,31),core.fixed_dependencies),"original31 ordered dependency prefix");
 need(same(W.prepare_only_files,D.exact_prepare_files)&&W.prepare_only_files.length===16&&catalog.get("tests/rankn_expand_v1/reference.py").blob_sha==="8cc31bd773615cd486794d19902ee39ada6c2d25","complete prepare16 with original dynamic module");
 const routes=[];
 for(const row of D.full_literal_routes){const before=await read(row.before),after=await read(row.after);let raw=before;
  need(row.edits.length===row.expected_complete_group_count,"route groups "+row.role);
  for(let n=0;n<row.edits.length;n++){const e=row.edits[n];need(e.before&&e.after&&Number.isInteger(e.count)&&e.count>0&&raw.split(e.before).length-1===e.count,"forward literal "+row.role+":"+n);raw=raw.split(e.before).join(e.after);}
  need(raw===after,"whole forward "+row.role);
  for(let n=row.edits.length-1;n>=0;n--){const e=row.edits[n];need(raw.split(e.after).length-1===e.count,"inverse literal "+row.role+":"+n);raw=raw.split(e.after).join(e.before);}
  need(raw===before,"whole inverse "+row.role);routes.push({role:row.role,before:row.before,after:row.after,groups:row.edits.length});
 }
 need(routes.map(r=>r.groups).join(",")==="7,9,10,1","all27 complete literal groups");
 const expected=JSON.parse(await read(D.original_reference_input.before));
 expected.programs=D.original_reference_input.exact_programs;expected.dependencies=D.original_reference_input.exact_dependencies;
 need(same(expected,OI),"only intended original reference descriptor successors");
 const native=JSON.parse(JSON.stringify(core));
 Object.assign(native.programs,D.native_input.added_programs);native.source_input=D.native_input.source_input;
 native.fixed_dependencies.push(...D.native_input.added_dependencies);native.native_contract=D.native_input.native_contract;
 need(same(native,N),"entire native input reconstruction");
 const oldN=await read(D.full_literal_routes[0].before),newN=await read(W.programs.native_worker);
 const oldE=await read(D.full_literal_routes[1].before),newE=await read(W.programs.native_reader);
 for(const name of ["snapshot","owner_record","input_pair"])need(region(oldN,name)===region(newN,name),"unchanged native complete "+name);
 need(region(newN,"numerical_case")===region(oldN,"numerical_case").replace("[(150, 1, 4, *handles)]","[(150, 1, 7, *handles)]"),"complete numerical/Owner case only stale-action successor");
 for(const name of ["complete_frames","complete_owner","inventory"])need(region(oldE,name)===region(newE,name),"unchanged original reader "+name);
 const replay=raw=>raw.slice(raw.indexOf("        class ReplayRun(S.Run):"),raw.indexOf("        replay = ReplayRun()"));
 need(replay(newE)===replay(oldE),"entire original read-only ReplayRun retained");
 const R=await read(W.parent_reference),C=await read(W.programs.heaviside_reference),P=await read(W.programs.native_pair),O=await read(W.programs.original_reference_parent);
 const writer=await read(D.report_writer.source),f=D.report_writer.full_function;
 need(same(H.identity(f),D.report_writer.identity)&&H.utf8(writer.slice(0,writer.indexOf(f))).length===D.report_writer.offset_bytes,"entire source report writer and exact byte span");
 need(writer.includes(f)&&C.includes(f)&&O.includes(f)&&C.includes("REPORT_LIMIT_BYTES = 64 << 20")&&O.includes("REPORT_LIMIT_BYTES = 64 << 20"),"same original64MiB helper in both complete report writers");
 need(P.includes(D.original_terminal_reader.full_function)&&R.includes(D.original_terminal_reader.full_function)&&same(H.identity(D.original_terminal_reader.full_function),D.original_terminal_reader.identity),"whole unchanged terminal reader");
 for(const entry of D.new_authored_parents.unchanged_reference_functions)need(same(H.identity(region(R,entry.name)),entry.identity),"entire unchanged original reference function "+entry.name);
 need(same(H.identity(region(R,"ReferenceInputs","class")),D.new_authored_parents.unchanged_reference_input_adapter.identity),"entire original installed-member input adapter");
 const sourceBefore=await read(D.full_literal_routes[3].before),sourceAfter=await read(W.programs.original_reference_source_controls);
 for(const name of ["run","main"])need(region(sourceBefore,name)===region(sourceAfter,name),"all original318 SOURCE function "+name);
 need(same(RI.dependencies,OI.dependencies)&&Object.keys(RI.dependencies).length===19&&RI.dependencies.private_boundary.blob_sha==="ad322ccd68ea9a246f8b9c735e0cea3648f50fe8","complete original19 private-cache closure");
 need(RI.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&RI.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","distinct complete source/wheel commits");
 need(RI.selected_case_count===52&&RI.actual_reference_attempts===52&&RI.complete_reference_children===1&&RI.child_deadline_seconds===600,"fixed52/one/600 reference scope");
 need(OI.complete_reference_children===11&&OI.reference_attempts===318&&same(OI.isolated_boundary_case_ids,["boundary-zero-divisor","boundary-min-negative-one","boundary-mixed-sign"]),"complete original318 and nine isolated boundaries retained");
 const tests=[
 [C.includes('return module.scalar_expected(left, right)')&&C.includes('scalar_expected=scalar')&&region(R,"expected_success").includes("module.scalar_expected(action, a, b)"),"exact three-to-two argument scalar cross-check adapter"],
 [region(R,"observe_case").includes("actual = getattr(torch, name)(left, right)")&&!region(newN,"numerical_case").includes("scalar_expected"),"actual Torch operations and native observed-reference comparison"],
 [C.includes('for number, chosen in enumerate(selected["selections"]):')&&C.includes('A.need(len(facts) == 104'),"all52 actual selections and104 complete observation files"],
 [C.includes('report["actual_Torch_reference"] = (True if any(value is True')&&C.includes("else None if any(value is None")&&C.includes("actual_Torch_reference=False"),"failure execution evidence remains three-state"],
 [C.includes('put_report(A, output / "reference-report.json"')&&C.includes('put_report(A, area / "observation.json"')&&C.includes('limit=REPORT_LIMIT_BYTES'),"explicit complete-report64MiB write and read roles"],
 [newN.includes("for start in range(0, len(rows), 10):")&&newE.includes("range(start, min(start + 10, len(rows)))"),"final native batch retains final2 cases"],
 [newE.includes("heaviside_count == 52 and successes == 50 and refusals == 2 and len(runs) == 6"),"all52,50successful,2refusal,6process reader predicates"],
 [newN.includes('error_before == error_after')&&newN.includes('recovery_owner == error_after')&&newN.includes('before == after'),"whole original Owner rollback, next-success and input regions"],
 [P.includes("returned = freeze(A,returned)")&&P.indexOf("returned = freeze(A,returned)")<P.indexOf('A.need(raw == A.encode(returned)'),"immediate child native-return freeze before new reads"],
 [P.includes("returned=S.execute(argv,process,600,cwd=repository,mirror_stderr=False)")&&P.includes("timeout_seconds=600,environment=BASE_ENV"),"each native family original600s full ProcessTree and BASE3"],
 [P.includes('report["producer_python"]')&&region(P,"read_native_pair").includes('producer["fact"]["identity"]')&&!region(P,"process_arguments").includes("sys.executable"),"historical actual producer executable independent of later consumer"],
 [P.includes('complete_stopped_readback_identity=A.identity(A.encode(readback))')&&P.includes('complete_stopped_readback_identity=A.identity(A.encode(value))'),"full original stopped readback compared without nesting duplicate"],
 [P.includes("A.same(saved,wanted)")&&P.includes("A.same(readback[\"complete_original_native_report\"][\"value\"],original)"),"whole actual native report and independently rebuilt receipt/readback"],
 [P.includes('{"original","heaviside","original-process","heaviside-process",')&&P.includes('"original-request.json","heaviside-request.json","pair-report.json"'),"closed full paired success output"],
 [P.includes('"intent.json","runner.json","runner.stdout","runner.stderr","parent-mirror.stdout"')&&P.includes('mirror==custody.read(process / "runner.stdout"'),"all original supervised streams and mirror retained and reread"],
 [!region(P,"read_native_pair").includes("S.execute(")&&!region(P,"read_native_pair").includes("worker.run_native("),"paired reader is pure stopped evidence"],
 [O.includes("value = R.run_one(")&&O.includes("R.case_plan(A, modules)")&&!O.includes("R.run(args)"),"original eleven-child case plan and run_one, no old aggregate parent"],
 [O.includes('report["observations"].append(observation_record(')&&!O.includes('report["observations"].append(value)'),"parent binds original whole observation files without duplicate child reports"],
 [O.includes('R.family_report(A, original, modules[family + "_cases"], family, complete_observations())'),"unchanged complete original family merger consumes physical observations"],
 [O.includes('counters == dict(files=636, children=11, observations=318)'),"complete original318 observations and636 before/result files"],
 [O.includes('private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)')&&O.includes('A.same(whole, value["complete_private_readback"])'),"all unchanged private custody reread per original child"],
 [O.includes('before["actual_process_pid"] == str(terminal["receipt"]["pid"])')&&O.includes('child["torch_identity"]["git_version"] == R.ORACLE_COMMIT'),"actual original process PID and frozen wheel commit"],
 [O.includes('set(original_inputs) <= set(custody.files)')&&O.includes('A.same(value, custody.files[name])'),"complete original custody physical facts reconstructed"],
 [!region(O,"read_complete_reference").includes("R.run_one(")&&!region(O,"read_complete_reference").includes("execute("),"original reference parent stopped reader starts no processes"],
 [W.budgets.each_original_private_child_seconds===600&&W.budgets.each_native_family_seconds===600&&W.budgets.retries===0&&!W.budgets.timeouts_increased,"no retry or timeout increase"],
 [W.qualification.actual_CPython_SOURCE===false&&W.qualification.actual_fixed_Torch===false&&W.qualification.actual_HIA===false&&W.qualification.native_numeric_qualification===false,"no actual execution qualification claimed"],
 [W.fixed_native_pair.original.cases===50&&W.fixed_native_pair.original.comparisons===183&&W.fixed_native_pair.original.processes===5&&W.fixed_native_pair.heaviside.cases===52&&W.fixed_native_pair.heaviside.comparisons===52&&W.fixed_native_pair.heaviside.processes===6,"original50/183 plus new52/52 same-image gate"]
 ];
 for(const [ok,name]of tests)need(ok,name);
 const batch=[0,10,20,30,40,50].map(n=>Math.min(10,52-n));need(same(batch,[10,10,10,10,10,2])&&batch.reduce((a,b)=>a+b,0)===52,"exact complete six-batch arithmetic");
 return {schema:"heptatorch.i64-heaviside.complete-runtime-hosted-review.v1",status:"PASS_COMPLETE_FIXED_RUNTIME_INTERFACE_REPLAY_ONLY",
 qualification:{actual_hosted_JS:true,actual_CPython:false,actual_Torch:false,actual_HIA:false,native_qualification:false},
 input:FIXED.input,derivation:FIXED.derivation,logical_whole_reads:[...logical.values()].sort((a,b)=>(a.path+a.blob_sha).localeCompare(b.path+b.blob_sha)),
 physical_whole_reads:[...physical.values()].sort((a,b)=>(a.path+a.blob_sha).localeCompare(b.path+b.blob_sha)),
 logical_whole_file_count:logical.size,physical_whole_file_count:physical.size,
 physical_whole_bytes:[...physical.values()].reduce((n,p)=>n+p.bytes,0),
 complete_assertions:assertions.sort((a,b)=>a.name.localeCompare(b.name)),assertion_count:assertions.length,
 complete_literal_routes:routes,native_batches:batch,
 execution_scope:"fixed callable sources and interfaces only; all original/new SOURCE and actual process gates remain pending"};
}
