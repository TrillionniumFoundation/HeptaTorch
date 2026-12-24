/* Complete immutable Heaviside receipt-contract derivation; no Python execution. */
async function runHeavisideTerminalContractReview(IO,H){
  const DP={"path":"continuation/i64_heaviside_v1/native-workflow-v1/terminal-contract-repair-v1/complete-derivation.json","blob_sha":"992588c8f26bb0cd97c58272a05c784bb0f3c97d","bytes":275140,"sha256":"7724e0c311eb03d8c73aa94e5359b3fc9228862cc95e24ac9fa536c3f07d6743"};
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?
    Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const encode=x=>JSON.stringify(canonical(x),null,2)+"\n";
  const same=(a,b)=>encode(a)===encode(b);
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const findings=[],facts=new Map(),cache=new Map();let D=null;
  const check=(name,value)=>{if(value!==true)throw Error(name);findings.push({name,pass:true});};
  async function read(p){
    const key=p.path+"\0"+p.blob_sha;if(cache.has(key))return cache.get(key);
    let raw;
    if(D&&p.blob_sha===D.wheel_anchor.original.blob_sha){
      const index=JSON.parse(await read(D.wheel_anchor.index));
      check("whole original anchor index",index.original_path===p.path&&same(index.identity,id(p))&&index.parts.length===6);
      let offset=0;const parts=[];
      for(const [n,row]of index.parts.entries()){
        check("complete wheel physical part "+n,row.ordinal===n&&row.byte_offset===offset);
        const body=await read(row.pin);parts.push(body);offset+=row.pin.bytes;
      }
      raw=parts.join("");check("entire original anchor reconstructed",offset===p.bytes&&same(H.identity(raw),id(p)));
    }else raw=await IO.read(p);
    check("complete identity "+p.path,same(H.identity(raw),id(p)));
    facts.set(key,{path:p.path,...H.identity(raw)});cache.set(key,raw);return raw;
  }
  function functions(raw){
    const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm)],out={};
    for(let i=0;i<matches.length;i++){
      const start=matches[i].index,end=i+1<matches.length?matches[i+1].index:raw.indexOf('\nif __name__',start);
      out[matches[i][1]]=raw.slice(start,end<0?raw.length:end);
    }return out;
  }
  function wholeLiteral(before,after,edits,label){
    let raw=before;
    for(const [n,e]of edits.entries()){
      check(label+" forward occurrence "+n,typeof e.old==="string"&&e.old.length>0&&
        typeof e.new==="string"&&e.new.length>0&&e.old!==e.new&&Number.isSafeInteger(e.count)&&e.count>0&&
        raw.split(e.old).length-1===e.count);raw=raw.replaceAll(e.old,e.new);
    }
    check(label+" whole forward",raw===after);
    for(const [n,e]of edits.slice().reverse().entries()){
      check(label+" inverse occurrence "+n,raw.split(e.new).length-1===e.count);raw=raw.replaceAll(e.new,e.old);
    }check(label+" whole inverse",raw===before);
  }
  function applyOps(v,operations,reverse){
    v=JSON.parse(JSON.stringify(v));
    for(const [n,op]of (reverse?operations.slice().reverse():operations).entries()){
      let node=v;for(const key of op.path.slice(0,-1))node=node[key];
      const last=op.path.at(-1),before=reverse?op.after:op.before,after=reverse?op.before:op.after;
      check("exact JSON "+(reverse?"inverse":"forward")+" field "+n+" "+op.path.join("/"),
            Object.prototype.hasOwnProperty.call(node,last)&&same(node[last],before));
      node[last]=JSON.parse(JSON.stringify(after));
    }return v;
  }
  D=JSON.parse(await read(DP));
  const programBodies=new Map(),beforeBodies=new Map();
  check("seven program routes and14 exact literal groups",D.program_routes.length===7&&
    D.program_routes.reduce((a,r)=>a+r.complete_literal_edits.length,0)===14);
  let unchanged=0;
  for(const route of D.program_routes){
    const before=await read(route.before),after=await read(route.after);
    wholeLiteral(before,after,route.complete_literal_edits,route.after.path);
    const bf=functions(before),af=functions(after);
    for(const f of route.complete_unchanged_functions){
      check("whole unchanged function "+route.after.path+"::"+f.name,bf[f.name]===f.complete_body&&
        af[f.name]===f.complete_body&&same(H.identity(f.complete_body),f.identity));unchanged++;
    }
    for(const f of route.changed_functions)
      check("full changed function identity "+route.after.path+"::"+f.name,
        same(H.identity(bf[f.name]),f.before)&&same(H.identity(af[f.name]),f.after));
    for(const f of route.added_functions)
      check("full new function identity "+route.after.path+"::"+f.name,!(f.name in bf)&&
        af[f.name]===f.complete_body&&same(H.identity(f.complete_body),f.identity));
    check("complete function ledger "+route.after.path,
      Object.keys(bf).length===route.complete_unchanged_functions.length+route.changed_functions.length&&
      Object.keys(af).length===Object.keys(bf).length+route.added_functions.length);
    programBodies.set(route.after.path,after);beforeBodies.set(route.before.path,before);
  }
  check("54 complete unchanged functions",unchanged===54);
  const jsons=new Map();
  check("three JSON contracts and64 exact field operations",D.json_routes.length===3&&
    D.json_routes.reduce((a,r)=>a+r.operations.length,0)===64);
  for(const route of D.json_routes){
    const before=await read(route.before),after=await read(route.after),a=JSON.parse(before),b=JSON.parse(after);
    check("canonical complete JSON before "+route.before.path,encode(a)===before);
    check("canonical complete JSON after "+route.after.path,encode(b)===after);
    check("whole JSON forward "+route.after.path,encode(applyOps(a,route.operations,false))===after);
    check("whole JSON inverse "+route.after.path,encode(applyOps(b,route.operations,true))===before);
    jsons.set(route.after.path,{a,b,before:route.before,after:route.after});
  }
  const U=D.unchanged_runtime;
  const oldW=JSON.parse(await read(U.old_workflow_input)),W=JSON.parse(await read(U.new_workflow_input));
  check("all175 current paths/order retained",W.files.length===175&&W.file_count===175&&
    same(W.files.map(p=>p.path),oldW.files.map(p=>p.path))&&new Set(W.files.map(p=>p.path)).size===175);
  check("all94 full Python bodies retained",W.python_count===94&&W.files.filter(p=>p.path.endsWith(".py")).length===94);
  check("exact new full runtime total9590425",W.full_file_bytes===9590425&&
    W.files.reduce((a,p)=>a+p.bytes,0)===9590425&&oldW.full_file_bytes===9578301);
  const pins=new Map(W.files.map(p=>[p.path,p]));
  for(let n=0;n<W.files.length;n+=4){
    const completed=await Promise.allSettled(W.files.slice(n,n+4).map(read));
    for(const r of completed)if(r.status!=="fulfilled")throw r.reason;
  }
  for(const [role,p]of Object.entries(W.programs))check("whole workflow program role "+role,same(pins.get(p.path),p));
  const E=JSON.parse(await read(W.execution_input)),oldE=JSON.parse(await read(oldW.execution_input));
  check("exact65/38 execution closure",E.files.length===65&&E.file_count===65&&E.python_count===38&&
    E.files.filter(p=>p.path.endsWith(".py")).length===38&&E.full_file_bytes===3539130&&
    E.files.reduce((a,p)=>a+p.bytes,0)===3539130&&same(E.files.map(p=>p.path),oldE.files.map(p=>p.path)));
  for(const p of E.files)check("full execution dependency "+p.path,same(pins.get(p.path),p));
  for(const [role,p]of Object.entries(E.programs))check("full execution program "+role,same(pins.get(p.path),p));
  for(const p of Object.values(E.inputs))check("full execution input "+p.path,same(pins.get(p.path),p));
  check("all reference and native populations unchanged",same(E.populations,oldE.populations)&&
    E.populations.original_reference_actions===318&&E.populations.original_reference_children===11&&
    E.populations.preserved_original_native_actions===183&&E.populations.new_heaviside_actions===52);
  check("original core/cold source and all52-unit tools unmodified",same(W.core_program,oldW.core_program)&&
    same(W.core_input,oldW.core_input)&&same(W.cold_input,oldW.cold_input)&&same(W.programs.cold,oldW.programs.cold));
  const J=JSON.parse(await read(W.cold_input));
  for(const p of J.files)check("unchanged whole cold dependency "+p.path,same(pins.get(p.path),p));
  check("all execution limits unchanged",same(W.deadlines_seconds,oldW.deadlines_seconds)&&same(W.budgets,oldW.budgets)&&
    same(W.execution,oldW.execution)&&same(E.budgets,oldE.budgets)&&same(E.execution,oldE.execution));
  check("whole supervisor remains original",W.programs.supervisor.blob_sha==="d4341ebeaea9423433f92b1ea19807445a843724");
  const supervisor=await read(D.producer);
  check("only two timeout writes in complete producer",(supervisor.match(/receipt\['timed_out'\] = True/g)||[]).length===2&&
    !supervisor.includes("timed_out=False")&&!supervisor.includes("timed_out = False"));
  const base="continuation/i64_heaviside_v1/",support=programBodies.get(base+"native-workflow-v1/workflow_support.py");
  const sourceFn=functions(support).terminal_contract_source;
  check("complete71 SOURCE function bound",sourceFn===D.complete_source_function.body&&
    same(H.identity(sourceFn),D.complete_source_function.identity));
  check("five real AST-selected production functions",sourceFn.includes('"read_observation"')&&
    sourceFn.includes('"run_native_pair"')&&sourceFn.includes('"read_native_pair"')&&
    sourceFn.includes('"run_one"')&&sourceFn.includes('"read_complete_reference"')&&
    sourceFn.includes('current_dump == ast.dump(expected, include_attributes=False)'));
  check("71 exact boundaries and no synthetic execution qualification",sourceFn.includes('len(rows) == 71')&&
    sourceFn.includes('== 61')&&sourceFn.includes('== 5')&&sourceFn.includes('== 3')&&sourceFn.includes('== 2')&&
    sourceFn.includes('actual_supervisor_execution=False')&&sourceFn.includes('synthetic_receipts_only=True'));
  check("SOURCE report executes then independently replays all71",support.includes('terminal = terminal_contract_source(A, custody, root, E)')&&
    support.split('terminal = terminal_contract_source(A, custody, root, E)').length-1===2&&
    support.includes('complete_terminal_contract_source=terminal_pin')&&
    support.includes('complete_terminal_contract_source=terminal,'));
  const parent=programBodies.get(base+"original_reference_parent.py"),pair=programBodies.get(base+"native_pair.py"),
    reference=programBodies.get(base+"reference_heaviside.py");
  check("all direct timed_out indexing removed from three consumer programs",
    !/\["timed_out"\]/.test(parent)&&!/\["timed_out"\]/.test(pair)&&!/\["timed_out"\]/.test(reference));
  check("five strict absent-key gates",parent.split('"timed_out" not in terminal["receipt"]').length-1===1&&
    pair.split('"timed_out" not in returned').length-1===1&&pair.split('"timed_out" not in receipt').length-1===1&&
    reference.split('"timed_out" not in returned').length-1===1&&reference.split('"timed_out" not in terminal["receipt"]').length-1===1);
  check("full pair terminal function identical",functions(pair).full_terminal===functions(beforeBodies.get(base+"native_pair.py")).full_terminal);
  check("full original private interface inputs unchanged",same(E.parent_reference,oldE.parent_reference)&&
    same(E.inputs.original_reference,oldE.inputs.original_reference)&&same(E.inputs.original_native,oldE.inputs.original_native)&&
    same(E.fixed_native_pair,oldE.fixed_native_pair));
  const oldWF=await read(D.workflow_route.before),WF=await read(D.workflow_route.after);
  wholeLiteral(oldWF,WF,D.workflow_route.complete_literal_edits,"entire two-job workflow");
  const preflight=await read(D.python_preflight.program);
  const blocks=[...WF.matchAll(/^(          EXPECTED_INPUT = [^\n]+\n[\s\S]*?)^          PY$/gm)]
    .map(m=>m[1].split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n"));
  check("both full inline preflights equal saved program",blocks.length===2&&blocks.every(x=>x===preflight));
  check("new full byte total in both real preflights",preflight.includes('W["full_file_bytes"] == 9590425')&&
    preflight.includes('W["file_count"] == 175')&&preflight.includes('W["python_count"] == 94')&&
    preflight.includes('compile(')&&!preflight.includes("9578301"));
  const expected=JSON.parse(preflight.match(/^EXPECTED_INPUT = (\{[^\n]+\})/m)[1]);
  check("preflight exact current workflow four-pin",same(expected,U.new_workflow_input));
  const sparse=[...WF.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(x=>x.trim().slice(1)));
  const oldSparse=[...oldWF.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(x=>x.trim().slice(1)));
  check("all four original checkout rosters unchanged",same(sparse,oldSparse)&&sparse.length===4&&
    sparse[0].length===177&&sparse[1].length===68&&sparse[2].length===177&&sparse[3].length===68);
  const current=[...W.files.map(p=>p.path),U.new_workflow_input.path,D.new_workflow.path].sort();
  check("both177 current lists close every runtime path",same(sparse[0],current)&&same(sparse[2],current));
  check("shared console remains2MiB",W.console.one_shared_budget_bytes===2097152&&
    same(W.console.original_complete_or_index_emitter,oldW.console.original_complete_or_index_emitter));
  for(const mode of ["source","native"]){
    const roles=W.console.roles[mode],prior=oldW.console.roles[mode];
    check("one complete added terminal report role "+mode,same(roles[1],D.console.new_role)&&
      same(roles.filter((_,i)=>i!==1),prior)&&roles.length===prior.length+1&&
      new Set(roles.map(x=>x[0])).size===roles.length&&new Set(roles.map(x=>x[1])).size===roles.length);
  }
  const emitter=programBodies.get(base+"native-workflow-v1/emit_outputs.py");
  check("role counts and emitter agree30/182",same(W.console.role_counts,{source:30,native:182})&&
    emitter.includes('ROLE_COUNTS = {"source":30,"native":182}'));
  const actual=JSON.parse(await read(D.evidence[0])),stderr=await read(D.evidence[1]);
  check("actual complete failure evidence",actual.status==="FAIL_COMPLETE_ORIGINAL318_REFERENCE"&&
    actual.primary_failure.type==="KeyError"&&actual.primary_failure.message==="'timed_out'"&&
    Array.isArray(actual.observations)&&actual.observations.length===11&&
    stderr.includes('and not terminal["receipt"]["timed_out"]')&&stderr.includes("KeyError: 'timed_out'"));
  check("no actual population pass inferred from failure",D.observed_failure.native_not_started===true&&
    D.actual_qualification.CPython_not_run_here===true&&D.actual_qualification.HIA_not_run_here===true);
  const completeReads=[...facts.values()].sort((a,b)=>a.path.localeCompare(b.path,"en")||a.blob_sha.localeCompare(b.blob_sha,"en"));
  return{schema:"heptatorch.i64-heaviside.terminal-contract-repair.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_TERMINAL_DERIVATION_ONLY",checks:findings.length,findings,
    complete_whole_reads:completeReads,whole_files:completeReads.length,
    whole_bytes:completeReads.reduce((a,p)=>a+p.bytes,0),
    current_runtime:{files:175,python:94,bytes:9590425},execution_runtime:{files:65,python:38,bytes:3539130},
    complete_program_routes:7,complete_literal_groups:14,unchanged_functions:54,json_routes:3,json_operations:64,
    planned_actual_SOURCE:{groups:5,total:71,positive:5,negative:61,original_KeyError:3,original_acceptance:2},
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
    no_original_population_or_limit_changed:true,all_original_outputs_retained:true};
}
