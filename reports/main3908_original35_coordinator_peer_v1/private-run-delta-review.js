function reviewOriginal35CoordinatorFinalDelta(input,U) {
  const rows=[];
  function need(value,label,detail=null){rows.push({ordinal:rows.length,label,passed:value===true,detail});if(value!==true)throw Error("original35 final delta peer: "+label);}
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const all={};
  for(const row of input.complete_sources){
    need(!Object.hasOwn(all,row.name),"unique final delta source "+row.name);
    need(equal(U.identity(row.raw),row.identity),"whole final delta source identity "+row.name);
    all[row.name]=row.raw;
  }
  const old=JSON.parse(all["coordinator-derivation-before.json"]),now=JSON.parse(all["coordinator-derivation-after.json"]);
  need(equal(now.complete_edits.slice(0,76),old.complete_edits),"all first76 edit records are unchanged");
  need(now.complete_edits.length===77,"one exact additional coordinator edit only");
  const last=now.complete_edits[76];
  need(last.before==='            ROOT, build, build_sha, generator_root, stack_build, fixtures.generator(), inputs)'
    &&last.after==='            ROOT, build, build_sha, generator_root, stack_build, fixtures.generator(), inputs, args.torch_python)'
    &&last.count===1&&last.scope==="main","last edit passes only explicit private Torch interpreter");
  need(old.complete_current_coordinator===all["qualify-before.py"]&&now.complete_current_coordinator===all["qualify-after.py"],
    "entire before and after coordinator bodies");
  need(old.complete_original_coordinator===now.complete_original_coordinator,"same entire historical coordinator");
  function apply(before,edits,label,expected) {
    let value=before;const inverse=[];
    for(let n=0;n<edits.length;n++){
      const e=edits[n],positions=[];
      need(typeof e.before==="string"&&e.before!==""&&typeof e.after==="string"&&Number.isSafeInteger(e.count)&&e.count>0,label+" edit shape "+n);
      need(equal(U.identity(value),e.complete_input),label+" whole before "+n);
      let cursor=0;while(true){const at=value.indexOf(e.before,cursor);if(at<0)break;positions.push(at);cursor=at+e.before.length;}
      need(positions.length===e.count,label+" exact preimage count "+n);
      if(e.original_character_offsets)need(equal(positions,e.original_character_offsets),label+" exact original offsets "+n);
      const prior=value;
      for(let i=positions.length-1;i>=0;i--){const at=positions[i];value=value.slice(0,at)+e.after+value.slice(at+e.before.length);}
      need(equal(U.identity(value),e.complete_output),label+" whole after "+n);
      inverse.push({e,positions,prior});
    }
    need(value===expected,label+" complete after bytes");
    for(let n=inverse.length-1;n>=0;n--){
      const {e,positions,prior}=inverse[n];
      for(let i=positions.length-1;i>=0;i--){
        const at=positions[i]+i*(e.after.length-e.before.length);
        need(value.slice(at,at+e.after.length)===e.after,label+" reverse exact postimage "+n+"/"+i);
        value=value.slice(0,at)+e.before+value.slice(at+e.after.length);
      }
      need(value===prior,label+" complete inverse intermediate "+n);
    }
    need(value===before,label+" complete inverse original");
  }
  apply(all["qualify-before.py"],[last],"single coordinator repair",all["qualify-after.py"]);
  const controller=JSON.parse(all["private-controller-edits.json"]);
  need(controller.complete_edits.length===4&&controller.published_original19_modified===false&&controller.original_numeric_phase_bodies_changed===false,
    "four explicit controller edits preserve original19 and original numerical phases");
  need(equal(controller.original,U.identity(all["published-controller.py"]))&&equal(controller.current,U.identity(all["private-controller.py"])),
    "private controller both complete endpoints");
  apply(all["published-controller.py"],controller.complete_edits,"private controller",all["private-controller.py"]);
  const helper=JSON.parse(all["helper-edits.json"]);
  need(helper.complete_edits.length===8&&helper.complete_before===all["helper-before.py"]&&helper.complete_after===all["helper-after.py"],
    "all eight helper edits bind full endpoints");
  apply(all["helper-before.py"],helper.complete_edits,"helper interpreter bridge",all["helper-after.py"]);
  const defs=text=>{const m=Array.from(text.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)),r={};for(let i=0;i<m.length;i++){need(!Object.hasOwn(r,m[i][1]),"unique controller definition "+m[i][1]);r[m[i][1]]=text.slice(m[i].index,i+1<m.length?m[i+1].index:text.length);}return r;};
  const before=defs(all["published-controller.py"]),after=defs(all["private-controller.py"]);
  need(equal(Object.keys(before),Object.keys(after)),"private controller exact original definition census");
  need(equal(Object.keys(before).filter(k=>before[k]!==after[k]),["main"]),"only controller main definition changes");
  for(const name of Object.keys(before).filter(k=>k!=="main"))need(before[name]===after[name],"entire original controller body "+name);
  const p=all["private-controller.py"],h=all["helper-after.py"];
  need(p.includes('HERE = Path(__file__).resolve().parents[1] / "main3908_generator131_v1"')&&h.includes('PRIVATE_RUN_PATH = "tools/current_runtime/main3908_original35_qualification_v1/generator-run.py"'),
    "run-only controller resolves real sibling original namespace");
  need(p.includes('parser.add_argument("--phase", choices=("run",), required=True)'),"run-only controller cannot perform source/prepare/qualify/custody");
  need(p.includes('and not sys.flags.isolated and not sys.flags.no_site')&&p.includes('and not sys.flags.optimize and sys.flags.dont_write_bytecode'),"original private interpreter normal site, bytecode-off and assertions preserved");
  need(p.includes('Path(sys.executable).absolute() == requested_python')&&p.includes('python_raw = inputs.bind(python_entity, {"bytes": args.expected_torch_python_bytes,'),
    "actual requested path and whole resolved executable bound");
  need(p.includes('derived, derivation = source.apply(original, ledger["complete_edits"])')&&p.includes('derived == current')&&p.includes('== ["main"]'),
    "actual run validates full original/new derivation before invoking phase");
  need(p.indexOf('derived, derivation = source.apply(')<p.indexOf('report["complete_result"] = handler(')&&p.indexOf('python_raw = inputs.bind(')<p.indexOf('report["complete_result"] = handler('),
    "all new source/interpreter admission checks precede actual run phase");
  need(h.includes('expected, python, flags = PRIVATE_RUN, self.torch_python, ["-B"]')
    &&h.includes('expected, python, flags, extra = RUN, Path(sys.executable), ["-I", "-S", "-B"], []'),
    "only numerical run uses caller private interpreter, other controllers remain isolated");
  need(h.includes('self.torch_python = Path(torch_python).absolute()')&&h.includes('self.torch_identity = C.identity(self.inputs.bind(self.torch_python.resolve(strict=True)))'),
    "requested and resolved interpreter custody precede run");
  need(h.includes('"complete_original_argv": self.command("run"), "isolated": 0, "no_site": 0')
    &&h.includes('"original": RUN, "current": PRIVATE_RUN, "ledger": PRIVATE_RUN_LEDGER'),
    "entire actual run interpreter record and full source-derivation record are reread");
  need(h.includes('counts == saved["complete_original_readback"]')&&h.includes('["entry_tool_and_probe_processes"] == 71')
    &&h.includes('["separate_preparation_processes"] == 9'),"original complete readback and original counts still mandatory");
  const source=JSON.parse(all["generator-source-edits.json"]),run=source.complete_files["run.py"];
  need(run.includes("with entry_output(out,argv):code=scope['main']()")
    &&all["oracle.py"].includes("support = runpy.run_path(str(paths['reference_support'])")
    &&all["oracle-support.py"].includes("    import torch\n"),"complete unchanged actual Torch oracle route restored");
  const oracle=all["oracle.py"],support=all["oracle-support.py"];
  need(oracle.includes("len(provenance['checks'])==11 and all(provenance['checks'].values())")
    &&oracle.indexOf("len(provenance['checks'])==11")<oracle.indexOf("for name in PLAN:"),"all original11 Torch provenance checks before original native case loop");
  need(support.includes("if PROVENANCE['status'] != 'PASS':")&&support.includes("raise SystemExit(2)"),"original reference initialization/provenance failures still refuse");
  need(h.includes('"original_run_timeout_seconds": 600')&&h.includes('CONTROLLER_TIMEOUT_SECONDS = {"qualify": 600, "custody": 600}'),"all original/independent phase timeouts unchanged");
  return {schema:"heptatorch.main3908.original35.independent-private-run-delta-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REPAIR_ONLY",
    complete_checks:rows,check_count:rows.length,complete_sources:input.complete_sources.map(x=>({name:x.name,origin:x.origin,identity:x.identity})),
    repaired_source_finding:"Only the original numerical run regains the explicit private Torch interpreter; no numeric body, original19 file, old proof or native enabled flag was changed.",
    qualification:"SOURCE_ONLY",actual_private_interpreter_verified:false,CPython_executed:false,native_executed:false,Torch_executed:false};
}