async function reviewBackwardWorkflow(IO, H, E) {
  const checks=[], files=new Map(), transports=[], bodyCache=new Map();
  const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
  function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]));return v;}
  const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p){
    need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"typed complete input "+p.path);
    let raw=bodyCache.get(p.blob_sha);
    if(raw===undefined){
      if(p.blob_sha===E.original_wheel.blob_sha){
        const manifest=JSON.parse(await read(E.wheel_parts));
        need(same(manifest.logical_original,E.original_wheel)&&manifest.parts.length===4,"fixed original wheel transport only");
        const bodies=[];for(const q of manifest.parts)bodies.push(await read(q));
        raw=bodies.join("");transports.push({logical_original:p,manifest:E.wheel_parts,parts:manifest.parts,separator_bytes:0});
      }else raw=await IO.read(p);
      bodyCache.set(p.blob_sha,raw);
    }
    need(same(H.identity(raw),pin3(p)),"all three whole identities "+p.path);
    files.set(p.path+"@"+p.blob_sha,{...p});return raw;
  }
  function pyJSON(raw,name){
    const line=raw.match(new RegExp("^"+name+" = json\\.loads\\((.*)\\)$","m"));
    if(line)return JSON.parse(JSON.parse(line[1]));
    const match=raw.match(new RegExp("^"+name+" = \\{","m"));
    if(!match)throw Error("complete JSON constant "+name);
    const start=match.index+match[0].length-1;let depth=0,string=false,escape=false;
    for(let i=start;i<raw.length;i++){const c=raw[i];if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;continue;}if(c==='"'){string=true;continue;}if(c==="{")depth++;else if(c==="}"&&!--depth)return JSON.parse(raw.slice(start,i+1));}
    throw Error("unterminated fixed JSON constant "+name);
  }
  function definitions(raw){const rows=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];return Object.fromEntries(rows.map((m,i)=>{let end=i+1<rows.length?rows[i+1].index:raw.indexOf("\nif __name__",m.index);if(end<0)end=raw.length;return [m[1],raw.slice(m.index,end).trimEnd()+"\n"];}));}
  function tuple(raw,name){
    const match=raw.match(new RegExp("^"+name+" = \\(","m"));if(!match)throw Error("fixed tuple "+name);let i=match.index+match[0].length-1;
    const ws=()=>{while(i<raw.length&&/\s/.test(raw[i]))i++;};
    function value(){ws();if(raw[i]==="("){i++;const a=[];ws();while(raw[i]!==")"){a.push(value());ws();if(raw[i]===","){i++;ws();}else if(raw[i]!==")")throw Error("tuple comma");}i++;return a;}if(raw[i]==='"'){const start=i++;let escaped=false;while(i<raw.length){const c=raw[i++];if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c==='"')return JSON.parse(raw.slice(start,i));}throw Error("tuple string");}throw Error("unexpected tuple value");}
    return value();
  }
  const W=JSON.parse(await read(E.workflow_input)),D=JSON.parse(await read(E.derivation)),closure=JSON.parse(await read(E.path_closure));
  const wf=await read(E.workflow),generator=await read(E.workflow_generator),preflight=await read(E.preflight);
  const R=await read(E.reference_program),RI=JSON.parse(await read(E.reference_input)),N=await read(E.native_program),NI=JSON.parse(await read(E.native_input));
  const K=await read(E.cases),runner=await read(E.runner),emitter=await read(E.emitter);
  const CI=JSON.parse(await read(E.client_input));await read(E.client_program);
  const JI=JSON.parse(await read(E.core_input)),J=JSON.parse(await read(E.cold_input));await read(E.cold_program);
  await read(E.core_READY);await read(E.readme);for(const p of E.additional_evidence)await read(p);
  need(W.schema==="heptatorch.public-backward-retain-none.workflow-input.v1","fixed workflow schema");
  need(W.files.length===W.file_count&&W.file_count===173&&W.python_count===102,"173 complete runtime files and102 Python");
  need(W.files.reduce((s,p)=>s+p.bytes,0)===W.full_file_bytes&&W.full_file_bytes===9209048,"complete runtime byte census");
  need(new Set(W.files.map(p=>p.path)).size===173&&same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()),"unique exact ordered runtime paths");
  need(W.files.filter(p=>p.path.endsWith(".py")).length===102,"whole Python census by actual suffix");
  const declared=new Map(W.files.map(p=>[p.path,p])),bound=p=>need(same(declared.get(p.path),p),"runtime binding "+p.path);
  for(const p of W.files)await read(p);for(const p of Object.values(W.programs))bound(p);
  for(const k of ["client_program","client_input","reference_program","reference_input","native_program","native_input","core_program","core_input","cold_input","recovery_input"])bound(W[k]);
  need(same(W.reference_program,E.reference_program)&&same(W.reference_input,E.reference_input)&&same(W.native_program,E.native_program)&&same(W.native_input,E.native_input),"actual reference/native endpoint handoff");
  need(same(W.client_program,E.client_program)&&same(W.client_input,E.client_input)&&same(W.core_input,E.core_input)&&same(W.cold_input,E.cold_input),"client/source/cold endpoint handoff");
  need(same(W.programs.runner,E.runner)&&same(W.programs.emit,E.emitter)&&same(W.programs.preflight,E.preflight)&&same(W.programs.cold,E.cold_program),"all four exact workflow programs");
  need(same(J.source_input,E.core_input),"cold consumes exact integrated joint source input");
  need(same(J.programs.apply,W.core_program)&&same(J.programs.cold,E.cold_program)&&same(J.programs.supervisor,W.programs.supervisor),"cold complete actual producer/interface identities");
  need(J.files.length===113&&J.python_count===55&&J.files.reduce((s,p)=>s+p.bytes,0)===J.full_file_bytes,"113 whole cold dependencies");
  for(const p of J.files)bound(p);for(const p of Object.values(JI.fixed_dependencies))bound(p);
  need(J.cold_count===2&&J.processes_each===53&&J.products_each===56&&J.unchanged_object_count===48&&J.external_source_call_sites===22177&&J.numeric_qualification===false,"two53 processes/two56 products/48 exact objects/22177 physical relocations");
  need(same(J.changed_owner_units,["scan3920v1_01","scan3920v1_08","scan3920v1_13","owners"]),"same exact current joint image scope");
  for(const p of CI.files)bound(p);
  need(CI.file_count===22&&CI.python_count===20&&same(CI.programs.apply,E.client_program),"unchanged published client22-input SOURCE");

  for(const [key,expected] of [["FIXED",NI.dependencies],["CASES",E.cases],["CORE_INPUT",E.client_input],["REFERENCE_INPUT",E.reference_input],["REFERENCE_PROGRAM",E.reference_program]])need(same(pyJSON(N,key),expected),"native complete fixed "+key);
  need(same(NI.programs.native,E.native_program)&&same(NI.reference_input,E.reference_input)&&same(NI.reference_program,E.reference_program)&&NI.case_count===28&&NI.backward_attempts===46&&NI.before_None_refusals===2&&NI.HIA_modified===false&&NI.image_qualification_from_same_job_caller_required===true,"native input exact finite gate contract");
  for(const p of Object.values(NI.dependencies))bound(p);
  need(same(pyJSON(R,"PARENT_REFERENCE"),RI.parent_reference)&&same(pyJSON(R,"CASES"),E.cases)&&same(RI.cases,E.cases)&&same(RI.programs.reference,E.reference_program),"complete fixed reference input/program/cases");
  const parent=await read(RI.parent_reference),fixed=pyJSON(parent,"FIXED");
  need(same(RI.dependencies,fixed)&&Object.keys(fixed).length===19,"unchanged19 complete private-reference dependencies");
  for(const p of Object.values(fixed))bound(p);bound(RI.parent_reference);bound(RI.layout_custody);
  need(RI.layout_custody.path==="tests/rankn_expand_v1/reference.py"&&RI.layout_custody.blob_sha==="8cc31bd773615cd486794d19902ee39ada6c2d25","actual dynamic reference preparation dependency present");
  need(RI.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&RI.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&RI.oracle_version==="2.15.0+cpu","separate exact source semantics and actual wheel identities");
  need(RI.case_count===28&&RI.backward_attempts===46&&RI.successes===34&&RI.released_graph_errors===8&&RI.saved_version_errors===4&&RI.reference_children===1&&RI.child_deadline_seconds===600&&RI.full_PyTorch_qualification===false,"one original600s private child with complete28/46 population");
  const privatePin=Object.values(fixed).find(p=>p.blob_sha==="ad322ccd68ea9a246f8b9c735e0cea3648f50fe8");
  need(!!privatePin,"unchanged published complete private/cache boundary");await read(privatePin);
  const specs=tuple(K,"SPECS"),attempts=specs.flatMap(s=>s[2]).filter(s=>s[0]==="backward");
  need(specs.length===14&&new Set(specs.map(s=>s[0])).size===14,"all14 distinct original lifecycle specifications");
  need(attempts.length*2===46&&attempts.filter(s=>s[2]==="success").length*2===34&&attempts.filter(s=>s[2]==="released-graph-error").length*2===8&&attempts.filter(s=>s[2]==="saved-version-error").length*2===4,"exact planned F32/F64 backward success and rejection population");
  need(attempts.filter(s=>s[1]==="None").length*2===22&&K.includes('DTYPES = (("float32", 0, 4, "f"), ("float64", 4, 8, "d"))'),"all22 None calls across exact two floating dtypes");
  need(same(specs.map(s=>s[0]),["implicit-default","implicit-False","implicit-None","explicit-default","explicit-False","explicit-None","retain-then-default","retain-then-None","repeat-with-retain","non-retained-repeat","grad-reset-then-backward","saved-version-default","saved-version-None","shared-leaf-add-mul"]),"complete ordered actual API plan");
  need(K.includes("contains no derivative implementation")&&K.includes('gradient.backward')===false,"case plan does not supply a derivative implementation");
  for(const token of ["class TorchAPI:","private.begin(env, output, Path(__file__).absolute())","private.finish(state)","private.read(env, child_output, process, returned, argv, 600)","supervisor.execute(argv, process, 600","REPORT_LIMIT_BYTES = 64 << 20"])need(R.includes(token),"reference actual boundary "+token);
  need(R.includes('actual_Torch_execution_evidence="NOT_ATTEMPTED"')&&R.includes('report["actual_Torch_executed"] = None')&&R.includes('"UNKNOWN_CHILD_ATTEMPT_WITHOUT_COMPLETE_REPORT"')&&R.includes('and type(child_report["actual_Torch_executed"]) is bool')&&R.includes('report["actual_Torch_execution_evidence"] == "COMPLETE_IDENTITY_BOUND_CHILD_REPORT"'),"failure evidence keeps not-attempted, unknown attempt and identity-bound observation distinct");
  need(runner.includes('report[role] = value[field] if role == "actual_Torch" else report[role] or value[field]')&&runner.includes('role == "actual_Torch" and value[field] is None'),"outer caller preserves the reference execution three-state value");
  for(const token of ["class Live:","class Replay:","class NativeAPI:","def owner_reader(","def verify_transport(","def read_native(","whole_owner_unchanged=True",'self.call("final-audit", self.live.session.audit) is True','REPORT_LIMIT_BYTES = 64 << 20'])need(N.includes(token),"native actual/stopped boundary "+token);
  need(N.includes("whole actual gzip/CRC and entire original Owner bytes")&&N.includes("whole actual event bound to exact original response")&&N.includes("all whole retained frames and Owners consumed after stop")&&N.includes("entire actual public case/Owner/error/lifetime evidence exactly replayed"),"whole retained Owner/transport/case replay required");
  need(N.includes("same")&&N.includes("carrier")&&N.includes("NativeSession")&&N.includes("exchange"),"real original session exchange and compressed carrier gates retained");
  need(N.includes("def run_native(A, custody, I, repository, binary, expected_binary_pin,\n               reference_path, reference_pin, output, client_admission):")&&N.includes("def read_native(A, custody, I, repository, binary, expected_binary_pin,\n                reference_path, reference_pin, output, client_admission):"),"matching explicit10-argument run and stopped reader APIs");
  let literalGroups=0;const codeRoutes=[];
  for(const route of D.code_routes){
    const before=await read(route.before),after=await read(route.after);let value=before;
    for(const edit of route.complete_literal_groups){
      need(typeof edit.before==="string"&&edit.before.length>0&&typeof edit.after==="string"&&edit.after.length>0&&Number.isSafeInteger(edit.occurrences)&&edit.occurrences>0,"complete nonempty literal edit");
      need(value.split(edit.before).length-1===edit.occurrences,"forward exact literal occurrence "+route.after.path+" #"+literalGroups);
      value=value.split(edit.before).join(edit.after);literalGroups++;
    }
    need(value===after,"whole exact forward program "+route.after.path);
    for(const edit of [...route.complete_literal_groups].reverse()){
      need(value.split(edit.after).length-1===edit.occurrences,"inverse exact literal occurrence "+route.after.path);
      value=value.split(edit.after).join(edit.before);
    }
    need(value===before,"whole exact inverse program "+route.after.path);
    codeRoutes.push({before:route.before,after:route.after,complete_literal_groups:route.complete_literal_groups.length,whole_forward_equal:true,whole_inverse_equal:true});
  }
  need(D.code_routes.length===5&&literalGroups===24,"five complete code routes and24 exact literal groups");
  const jsonRoutes=[];let jsonOperations=0;
  for(const route of [D.cold_input_route,...D.failure_evidence_JSON_routes]){
    const beforeRaw=await read(route.before),afterRaw=await read(route.after);let value=JSON.parse(beforeRaw);
    for(const op of route.complete_operations){
      need(op.op==="replace"&&/^\/[A-Za-z_]+$/.test(op.path),"only explicit whole JSON-field replacement");
      const key=op.path.slice(1);need(same(value[key],op.before),"exact JSON original field "+key);value[key]=op.after;jsonOperations++;
    }
    need(JSON.stringify(value,null,2)+"\n"===afterRaw,"complete exact JSON forward "+route.after.path);
    for(const op of [...route.complete_operations].reverse()){const key=op.path.slice(1);need(same(value[key],op.after),"exact JSON inverse field "+key);value[key]=op.before;}
    need(JSON.stringify(value,null,2)+"\n"===beforeRaw,"complete exact JSON inverse "+route.after.path);
    jsonRoutes.push({before:route.before,after:route.after,operations:route.complete_operations.length,whole_forward_equal:true,whole_inverse_equal:true});
  }
  need(jsonRoutes.length===3&&jsonOperations===10,"three exact JSON routes and10 complete field operations");
  const oldParent=definitions(await read(D.code_routes[1].before)),newParent=definitions(runner);
  for(const row of D.preserved_complete_parent_functions){
    need(oldParent[row.name]===newParent[row.name]&&same(H.identity(oldParent[row.name]),row.before)&&same(H.identity(newParent[row.name]),row.after)&&row.whole_equal===true,"complete original parent function unchanged "+row.name);
  }
  need(same(D.preserved_complete_parent_functions.map(x=>x.name),["require","identity","module","run_phase","recovered_source","read_source","read_cold"]),"all seven original process/source/cold helper bodies unchanged");

  const generated=Function(generator+";return buildBackwardWorkflow;")()(W,E.workflow_input,preflight);
  need(generated===wf,"complete final workflow reproduced by sealed pure generator");
  const begin=wf.indexOf("<<'PY'\n"),end=wf.indexOf("\n          PY\n",begin);
  need(begin>=0&&end>begin,"unique actual CPython preflight heredoc boundaries");
  const inline=wf.slice(begin+7,end).split("\n").map(line=>{need(line.startsWith("          "),"preflight exact YAML indentation");return line.slice(10);}).join("\n")+"\n";
  need(inline===preflight,"actual workflow complete preflight body equals fixed source");
  const sparse=[...wf.matchAll(/sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(12)));
  const current=[...W.files.map(p=>p.path),E.workflow_input.path,E.workflow.path].sort();
  need(sparse.length===2&&same(sparse[0],current)&&same(sparse[1],W.retained_files.map(p=>p.path)),"all175 current and68 retained exact sparse paths");
  need(new Set(current).size===175&&W.retained_files.length===68&&new Set(W.retained_files.map(p=>p.path)).size===68,"no missing or duplicated checkout file");
  need(wf.split("\n      - name:").length-1===7&&wf.includes("timeout-minutes: 360")&&wf.includes("timeout-minutes: 350")&&wf.includes("timeout-minutes: 2")&&wf.includes("timeout-minutes: 5"),"seven actual steps with unchanged bounded job/runner/emitter and early compile");
  need(!wf.includes("schedule:")&&wf.includes("cancel-in-progress: false")&&wf.includes("include-hidden-files: true")&&wf.includes("compression-level: 0"),"independent unscheduled workflow preserves every complete artifact");
  need(wf.includes("always() && env.BACKWARD_NONE_SCOPE != ''")&&wf.includes("always() && steps.preflight.outcome == 'success'"),"preflight failures retained and uncompiled project entry prevented");
  need(wf.split(E.workflow_input.sha256).length-1===3&&wf.includes("/usr/bin/python3.12 -I -S -B"),"three exact current workflow input hashes and isolated Python3.12");
  need(preflight.includes('compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)')&&!preflight.includes("exec(")&&preflight.includes('report["files"].append(row)')&&preflight.includes('len(compiled) == 102'),"real compile-only preflight checks whole fixed population without project import or execution");
  need(W.preflight.before_any_project_import===true&&W.preflight.complete_input_files===173&&W.preflight.compiled_Python_files===102&&W.preflight.actual_HIA===false&&W.preflight.actual_Torch===false,"preflight qualification scope is explicit");
  need(runner.includes("preflight-report.json")&&runner.includes("preflight.stdout")&&runner.includes("preflight.stderr")&&runner.includes("preflight.exit")&&runner.includes("PASS_ACTUAL_COMPLETE_RUNTIME_CPYTHON_COMPILE_ONLY"),"controller consumes complete preflight report and original streams/exit");
  need(W.console.roles.length===176&&new Set(W.console.roles.map(r=>r[0])).size===176&&new Set(W.console.roles.map(r=>r[1])).size===176&&W.console.one_shared_budget_bytes===2097152,"all176 unique complete-or-index roles share one2MiB budget");
  need(emitter.includes("E.controls(scope)")&&emitter.includes("len(roles) == 176")&&emitter.includes('receipt["partial_JSON_payload_emitted"] is False')&&emitter.includes('receipt["all_unemitted_original_files_retained_in_artifact"] = True'),"original emitter controls, complete payloads and whole artifact retention");
  bound(W.console.original_complete_or_index_emitter);
  need(W.console.original_complete_or_index_emitter.blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","unchanged original complete bounded emitter");
  need(same(W.deadlines_seconds,{apply:600,cold:2040,recovery:2040})&&same(W.phase_deadlines_seconds,{client_source:600,reference_source:600,reference_prepare:2040,actual_reference:2040,native_each:600}),"all original SOURCE/cold/private/native phase deadlines remain finite");
  need(W.programs.phase_reader.blob_sha==="24adb1695d6ca572f656b653a8ade5be802614e8"&&W.programs.phase_reader.path.includes("retained-i64-expanded-native-v1/"),"stopped phase reader bound to exact immutable frozen namespace");
  need(closure.file_count===175&&closure.existing_exact===163&&closure.new_execution_files===12&&closure.conflicts===0&&closure.rows.length===175,"complete fixed-tree checkout closure with no conflicts");
  const closurePins=closure.rows.map(r=>r.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),expectedPins=[...W.files,E.workflow_input,E.workflow].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(same(closurePins,expectedPins),"fresh closure pins equal final updated execution files and workflow");
  for(const row of closure.rows)need(row.status==="EXACT"?row.actual&&row.actual.type==="blob"&&row.actual.sha===row.pin.blob_sha:row.status==="ABSENT"&&row.actual===null,"exact existing or explicit new tree entry "+row.pin.path);
  need(closure.whole_runtime_files===173&&closure.unique_runtime_bodies===158&&closure.whole_runtime_bytes===9209048&&closure.unique_runtime_body_bytes===8911872,"full final runtime file/body/byte census");
  need(D.actual_CPython===false&&D.actual_Torch===false&&D.actual_HIA===false&&D.native_numeric_qualification===false&&D.refs_written===false,"hosted construction cannot promote actual execution qualification");
  const orderedFiles=[...files.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  return {schema:"heptatorch.public-backward-retain-none.complete-workflow-review.v1",
    status:"PASS_COMPLETE_HOSTED_CONSTRUCTION_REPLAY_ONLY",checks,check_count:checks.length,
    complete_files:orderedFiles,complete_file_count:orderedFiles.length,
    complete_file_bytes:orderedFiles.reduce((s,p)=>s+p.bytes,0),
    complete_unique_bodies:bodyCache.size,official_wheel_original_transport:transports,
    code_routes:codeRoutes,literal_groups:literalGroups,JSON_routes:jsonRoutes,JSON_operations:jsonOperations,
    current_checkout:{base:closure.base,files:175,existing_exact:163,new_execution_files:12,conflicts:0},
    runtime:{files:173,Python:102,bytes:9209048},console:{roles:176,shared_budget:2097152},
    planned_actual_gate:{images:2,cases_each:28,backward_attempts_each:46,successes_each:34,released_graph_errors_each:8,saved_version_errors_each:4,None_attempts_each:22,before_None_refusals_each:2,original_Torch_children:1},
    actual_CPython:false,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false,
    CPython_compile:"PENDING_ACTUAL_INLINE_PREFLIGHT",refs_written:false,CI_changed:false,logs_or_artifacts_requested:false};
}
