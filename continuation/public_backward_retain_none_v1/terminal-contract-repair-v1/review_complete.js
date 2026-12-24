async function reviewBackwardTerminalContract(IO, H, E) {
  const checks=[], files=new Map(), cache=new Map(), transports=[];
  const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
  const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
  const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p){
    need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed whole pin "+p.path);
    let raw=cache.get(p.blob_sha);
    if(raw===undefined){
      if(p.blob_sha===E.original_wheel.blob_sha){
        const m=JSON.parse(await read(E.wheel_parts));
        need(same(m.logical_original,E.original_wheel)&&m.parts.length===4,"whole original wheel transport");
        const parts=[];for(const q of m.parts)parts.push(await read(q));raw=parts.join("");
        transports.push({original:p,parts:m.parts,separator_bytes:0});
      }else raw=await IO.read(p);
      cache.set(p.blob_sha,raw);
    }
    need(same(H.identity(raw),pin3(p)),"complete three identities "+p.path);
    files.set(p.path+"@"+p.blob_sha,p);return raw;
  }
  function jsonConstant(raw,name){
    const m=raw.match(new RegExp("^"+name+" = \\{","m"));if(!m)throw Error("constant "+name);
    const start=m.index+m[0].length-1;let depth=0,string=false,escape=false;
    for(let i=start;i<raw.length;i++){const c=raw[i];if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;continue;}if(c==='"'){string=true;continue;}if(c==="{")depth++;else if(c==="}"&&!--depth)return JSON.parse(raw.slice(start,i+1));}
    throw Error("unterminated constant "+name);
  }
  function regions(raw){
    const rr=[...raw.matchAll(/^(def|class) ([A-Za-z_]\w*)[(:]/gm)];
    return Object.fromEntries(rr.map((m,i)=>{let end=i+1<rr.length?rr[i+1].index:raw.indexOf("\nif __name__",m.index);if(end<0)end=raw.length;return [m[2],raw.slice(m.index,end).trimEnd()+"\n"];}));
  }
  const D=JSON.parse(await read(E.derivation)),W=JSON.parse(await read(E.workflow_input)),B=JSON.parse(await read(E.original_workflow_input));
  const bodies={},beforeBodies={},routes=[];
  for(const route of D.code_routes){
    const before=await read(route.before),after=await read(route.after);let value=before;
    for(const e of route.complete_literal_groups){
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after&&Number.isSafeInteger(e.occurrences)&&e.occurrences>0,"exact literal shape "+route.role);
      need(value.split(e.before).length-1===e.occurrences,"exact forward count "+route.role);
      value=value.split(e.before).join(e.after);
    }
    need(value===after,"whole forward "+route.role);
    for(const e of route.complete_literal_groups.slice().reverse()){
      need(value.split(e.after).length-1===e.occurrences,"exact inverse count "+route.role);
      value=value.split(e.after).join(e.before);
    }
    need(value===before,"whole inverse "+route.role);
    bodies[route.role]=after;beforeBodies[route.role]=before;
    routes.push({role:route.role,before:route.before,after:route.after,literal_groups:route.complete_literal_groups.length,whole_forward:true,whole_inverse:true});
  }
  for(const route of D.json_routes){
    const before=JSON.parse(await read(route.before)),after=JSON.parse(await read(route.after));let value=JSON.parse(JSON.stringify(before));
    for(const e of route.complete_field_operations){
      need(e.path.length===1&&typeof e.path[0]==="string"&&typeof e.before_present==="boolean"&&typeof e.after_present==="boolean","exact top-level complete JSON operation");
      const k=e.path[0];need(Object.prototype.hasOwnProperty.call(value,k)===e.before_present&&(!e.before_present||same(value[k],e.before)),"whole JSON before "+route.role+"."+k);
      if(e.after_present)value[k]=e.after;else delete value[k];
    }
    need(same(value,after),"complete JSON forward "+route.role);
    for(const e of route.complete_field_operations.slice().reverse()){
      const k=e.path[0];need(Object.prototype.hasOwnProperty.call(value,k)===e.after_present&&(!e.after_present||same(value[k],e.after)),"whole JSON inverse before "+route.role+"."+k);
      if(e.before_present)value[k]=e.before;else delete value[k];
    }
    need(same(value,before),"complete JSON inverse "+route.role);
  }
  for(const r of D.complete_definition_regions){
    const b=regions(beforeBodies[r.role]),a=regions(bodies[r.role]);
    need(Object.keys(b).length===r.original_definition_count&&Object.keys(a).length===r.successor_definition_count,"whole definition populations "+r.role);
    for(const row of r.all_original_definitions){
      need(same(H.identity(b[row.name]),row.before)&&same(H.identity(a[row.name]),row.after)&&(b[row.name]===a[row.name])===row.whole_bytes_equal,"whole original definition "+r.role+"."+row.name);
    }
    for(const row of r.added_definitions)need(same(H.identity(a[row.name]),row.identity),"whole added definition "+row.name);
  }
  const R=bodies.Reference,N=bodies.Native,F=bodies.Runner,P=bodies.Preflight;
  const RI=JSON.parse(await read(E.reference_input)),NI=JSON.parse(await read(E.native_input));
  const originalRI=JSON.parse(await read(D.json_routes.find(x=>x.role==="ReferenceInput").before));
  const originalNI=JSON.parse(await read(D.json_routes.find(x=>x.role==="NativeInput").before));
  const cf=regions(R),of=regions(beforeBodies.Reference);
  const requiredOld='returned["exit_code"] == 0 and returned["timed_out"] is False';
  const requiredNew='returned["exit_code"] == 0 and "timed_out" not in returned';
  need(of.verify_child.split(requiredOld).length-1===1&&cf.verify_child===of.verify_child.replace(requiredOld,requiredNew),"one exact production predicate edit and no other stopped verifier change");
  need(cf.TorchAPI===of.TorchAPI&&cf.child===of.child&&cf.family_report===of.family_report&&cf.put_report===of.put_report&&cf.complete_inventory===of.complete_inventory,"all actual Torch operations and complete child/family bodies unchanged");
  need(!cf.verify_child.includes(".get(")&&cf.verify_child.includes("R.full_terminal(A, custody, process, returned, argv, 600)")&&cf.verify_child.includes("private.read(env, child_output, process, returned, argv, 600)"),"no defaulting or bypass of original terminal/private gates");
  const term=jsonConstant(R,"TERMINAL_CONTRACT");
  need(same(term,RI.terminal_contract)&&same(term.actual_success,E.actual_fixture)&&same(term.original_reference,D.code_routes.find(x=>x.role==="Reference").before)&&same(term.supervisor,W.programs.supervisor),"exact actual fixture/original reference/original supervisor binding");
  const actualRaw=await read(E.actual_fixture),actual=JSON.parse(actualRaw);
  need(same(pin3(E.actual_fixture),pin3(D.causal_evidence.actual_supervisor_receipt))&&actualRaw===await read(D.causal_evidence.actual_supervisor_receipt),"runtime fixture is the whole exact retained actual receipt");
  need(!Object.prototype.hasOwnProperty.call(actual,"timed_out")&&actual.exit_code===0&&actual.started===true&&actual.forced_cleanup===false&&same(actual.terminated_process_groups,[])&&same(actual.cleanup_errors,[])&&same(actual.running_descendants_after_cleanup,[])&&actual.stdout_EOF===true&&actual.stderr_EOF===true&&actual.timeout_seconds===600,"actual successful producer shape");
  const supervisor=await read(term.supervisor);
  need((supervisor.match(/receipt\['timed_out'\] = True/g)||[]).length===2&&!supervisor.includes("timed_out=False")&&!supervisor.includes("'timed_out': False"),"exact supervisor has two timeout-only True writes");
  for(const s of ['compile(ast.fix_missing_locations(ast.Expression(expression))','evaluate(old_gate, actual)','evaluate(new_gate, actual) is True','len(rows) == 16','"timed_out", False, False','"missing-terminated-groups"'])need(cf.terminal_contract_source.includes(s),"actual Python predicate regression source "+s);
  need((R.match(/source_controls\(A, K, root, custody\)/g)||[]).length===4,"source CLI, run and stopped read all use the explicit repository/custody contract");
  need(F.includes('refsource["value"]["terminal_contract"]["control_count"] == 16')&&F.includes('refsource["value"]["terminal_contract"]["rejected_mutations"] == 14'),"same-job reference SOURCE16 is required before cold/reference/native execution");
  need(same(RI.dependencies,originalRI.dependencies)&&same(RI.parent_reference,originalRI.parent_reference)&&same(RI.cases,originalRI.cases)&&RI.case_count===28&&RI.backward_attempts===46&&RI.reference_children===1&&RI.child_deadline_seconds===600,"original reference19 and complete28/46/600 unchanged");
  need(same(NI.dependencies,originalNI.dependencies)&&same(NI.core_input,originalNI.core_input)&&same(NI.cases,originalNI.cases)&&NI.case_count===28&&NI.backward_attempts===46&&NI.before_None_refusals===2&&NI.HIA_modified===false,"entire native numerical/Owner scope unchanged");
  need(same(jsonConstant(N,"REFERENCE_PROGRAM"),E.reference_program)&&same(jsonConstant(N,"REFERENCE_INPUT"),E.reference_input)&&same(NI.reference_program,E.reference_program)&&same(NI.reference_input,E.reference_input)&&same(NI.programs.native,E.native_program)&&same(RI.programs.reference,E.reference_program),"all native/parent/stopped reference identities propagated");
  need(W.files.length===W.file_count&&W.file_count===175&&W.python_count===103&&W.full_file_bytes===9249048,"exact175/103/9249048 complete runtime census");
  need(new Set(W.files.map(p=>p.path)).size===175&&same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort())&&W.files.filter(p=>p.path.endsWith(".py")).length===103&&W.files.reduce((s,p)=>s+p.bytes,0)===W.full_file_bytes,"unique sorted whole runtime census");
  const declared=new Map(W.files.map(p=>[p.path,p]));const bound=p=>need(same(declared.get(p.path),p),"full runtime edge "+p.path);
  for(const p of W.files)await read(p);
  for(const p of Object.values(W.programs))bound(p);
  for(const k of ["client_program","client_input","reference_program","reference_input","native_program","native_input","core_program","core_input","cold_input","recovery_input"])bound(W[k]);
  for(const p of Object.values(term))bound(p);
  for(const p of Object.values(RI.dependencies))bound(p);
  for(const p of Object.values(NI.dependencies))bound(p);
  bound(RI.parent_reference);bound(RI.layout_custody);bound(RI.cases);bound(NI.core_input);
  for(const k of ["client_program","client_input","core_program","core_input","cold_input","recovery_input","recovery_programs","recovery_program_files","retained_files","retained_commit","retained_tree","execution","deadlines_seconds","phase_deadlines_seconds","public_context_fields","console","budgets","case_count","backward_attempts_each_image","original_None_refusals_each_image","native_images"])need(same(W[k],B[k]),"whole unchanged workflow contract "+k);
  for(const k of ["cold","original_emitter","outer","phase_reader","supervisor","prepare_reference","private_cache_source"])need(same(W.programs[k],B.programs[k]),"whole unchanged operational helper "+k);
  need(same(W.reference_program,E.reference_program)&&same(W.reference_input,E.reference_input)&&same(W.native_program,E.native_program)&&same(W.native_input,E.native_input),"exact current endpoints");
  const wf=bodies.Workflow,oldwf=beforeBodies.Workflow;
  const sparse=[...wf.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]*\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(s=>s.slice(12)));
  need(sparse.length===2&&same(sparse[0],[...W.files.map(p=>p.path),E.workflow_input.path,E.workflow.path].sort())&&same(sparse[1],B.retained_files.map(p=>p.path)),"exact177 current and68 original retained sparse paths");
  const embed=wf.match(/<<'PY'\n([\s\S]*?)^          PY$/m);
  need(!!embed&&embed[1].split("\n").map(s=>s.startsWith("          ")?s.slice(10):s).join("\n")===P,"entire stdlib preflight heredoc equals its fixed standalone program");
  need((wf.match(new RegExp(E.workflow_input.sha256,"g"))||[]).length===3&&(wf.match(new RegExp(E.original_workflow_input.sha256,"g"))||[]).length===0,"all three full input hashes updated");
  need(same(wf.match(/^      - name: .*$/gm),oldwf.match(/^      - name: .*$/gm))&&same(wf.match(/^ *timeout-minutes: .*$/gm),oldwf.match(/^ *timeout-minutes: .*$/gm)),"same ordered seven job steps and all original timeouts");
  need(F.includes('W["file_count"] == 175')&&F.includes('W["python_count"] == 103')&&P.includes('len(compiled) == 103')&&P.includes('== 175')&&bodies.Emitter.includes('len(roles) == 176'),"exact actual compile/retention populations");
  const actualChild=JSON.parse(await read(D.causal_evidence.actual_child_report)),actualParent=JSON.parse(await read(D.causal_evidence.actual_parent_report));
  need(actualChild.status==="PASS_ACTUAL_FIXED_TORCH_BACKWARD28_46_CHILD"&&actualChild.actual_Torch_executed===true&&actualChild.complete_original_private_finish===true&&actualChild.cases.length===28&&actualParent.primary_failure.type==="KeyError"&&actualParent.primary_failure.message==="'timed_out'","actual complete child success and failing parent preserved separately");
  await read(D.causal_evidence.root_complete_finding);
  return {schema:"heptatorch.public-backward-retain-none.terminal-contract.hosted-review.v1",status:"PASS_COMPLETE_DERIVATION_AND_CLOSURE_ONLY",checks:checks.length,complete_checks:checks,complete_inputs:[...files.values()].sort((a,b)=>(a.path+"@"+a.blob_sha)<(b.path+"@"+b.blob_sha)?-1:(a.path+"@"+a.blob_sha)>(b.path+"@"+b.blob_sha)?1:0),complete_input_versions:files.size,whole_input_bytes:[...files.values()].reduce((s,p)=>s+p.bytes,0),unique_bodies:cache.size,code_routes:routes,original_wheel_transport:transports,runtime_files:175,runtime_Python:103,current_checkout_paths:177,retained_checkout_paths:68,old_native_not_executed:true,new_source16_not_executed:true,new_actual_CPython:false,new_actual_Torch:false,new_actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false,refs_written:false,CI_started:false,logs_or_artifacts_requested:false};
}
