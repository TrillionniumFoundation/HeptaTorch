function deriveMain3908OwnerAdapters(input,U){
  "use strict";
  const need=(v,m)=>{if(!v)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ns="tests/main3908_original35_candidate_v1";
  need(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed canonical parent");
  need(same(Object.keys(input.originals),["binding.py","constructor_transition.py","observer.py","worker.py","current_runtime270.py"]),"complete five original binding sources");
  need(same(U.identity(input.current_source.raw),input.current_source.identity),"complete current source guard implementation");
  need(same(U.identity(input.source_model.raw),input.source_model.identity),"complete current source guard model");
  const files={},reports=[];
  const blocks=raw=>{const m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];return m.map((r,i)=>({name:r[1],raw:raw.slice(r.index,i+1<m.length?m[i+1].index:raw.length)}));};
  function originalBlock(raw,name){const found=blocks(raw).filter(x=>x.name===name);need(found.length===1,"one original full block "+name);return found[0].raw;}
  function derive(name,path,change,allowed){
    const o=input.originals[name];need(same(U.identity(o.raw),o.identity),"complete original "+name);
    let current=o.raw;const history=[];
    function edit(before,after,kind,count=1){
      need(before!==after&&before.length,"explicit nonempty edit");
      const positions=[];let at=0;while((at=current.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
      need(positions.length===count,"exact edit "+name+" "+kind);
      const next=current.split(before).join(after);
      need(next.split(after).length-1===count&&next.split(after).join(before)===current,"whole global inverse "+kind);
      let inverse=next;for(let i=positions.length-1;i>=0;i--){const p=positions[i]+i*(after.length-before.length);need(inverse.slice(p,p+after.length)===after,"coordinate span");inverse=inverse.slice(0,p)+before+inverse.slice(p+after.length);}
      need(inverse===current,"whole coordinate inverse "+kind);
      history.push({kind,before,after,count,character_offsets:positions,input:U.identity(current),output:U.identity(next),whole_global_inverse:true,whole_coordinate_inverse:true});
      current=next;
    }
    change(edit,current);
    let reverse=current;for(let i=history.length-1;i>=0;i--){const e=history[i];need(same(U.identity(reverse),e.output),"inverse output");reverse=reverse.split(e.after).join(e.before);need(same(U.identity(reverse),e.input),"inverse input");}
    need(reverse===o.raw,"entire original recovered");
    const before=blocks(o.raw),after=blocks(current),unchanged=[];
    need(same(before.map(x=>x.name),after.map(x=>x.name)),"all original definitions retained");
    for(let i=0;i<before.length;i++)if(!allowed.includes(before[i].name)){
      need(before[i].raw===after[i].raw,"whole original body unchanged "+name+"."+before[i].name);
      unchanged.push({name:before[i].name,...U.identity(before[i].raw)});
    }
    files[path]=current;
    reports.push({name,original_path:o.path,path,before:o.identity,after:U.identity(current),complete_before:o.raw,complete_after:current,edits:history,complete_unchanged_blocks:unchanged,whole_inverse_exact:true,source_identity_and_explicit_context_edits_only:true});
  }
  derive("binding.py",ns+"/current_runtime_original35/binding.py",(edit)=>{
    edit("import stat\n","import stat\nimport sys\n","explicit package import support");
    edit("ROOT = Path(__file__).resolve().parents[2]","ROOT = Path(__file__).resolve().parents[3]\nsys.path.insert(0,str(ROOT / 'tests'))\nfrom main3908_original35_candidate_v1 import context as _candidate","isolated physical root and candidate namespace");
    edit('    helper = ROOT / "tools/current_runtime/qualification.py"\n    inputs.bind(helper)\n    spec = importlib.util.spec_from_file_location("inherited_current_build_admission", helper)\n    module = importlib.util.module_from_spec(spec)\n    spec.loader.exec_module(module)\n    built = module.admit_build(directory, inputs.bind, expected)',
         '    require(isinstance(inputs, _candidate.ScopedInputs), "explicit per-invocation candidate custody")\n    built = _candidate.admit_build(directory, inputs.bind, expected,\n        context=inputs.candidate_context, proof_sink=inputs.accept_admission)',
         "complete canonical importer replaced by actual candidate provider");
  },["bind_build"]);
  derive("constructor_transition.py",ns+"/current_runtime_original35/constructor_transition.py",(edit,raw)=>{
    edit("from binding import require, sha","from main3908_original35_candidate_v1.current_runtime_original35.binding import require, sha\nfrom main3908_original35_candidate_v1 import current_source as _source","isolated constructor guard imports");
    const before=originalBlock(raw,"checked_transition");
    const after='def checked_transition(build, bodies, published_pins, constructor_names, inputs):\n    """Bind current wrappers and retain all original historical constructor inverses."""\n    return _source.checked_constructor_transition(\n        build, bodies, published_pins, constructor_names, EDITS, HELPERS, inputs)\n\n\n';
    edit(before,after,"explicit current source relation; no historical build envelope");
  },["checked_transition"]);
  derive("observer.py",ns+"/current_runtime_original35/observer.py",(edit,raw)=>{
    edit("from binding import ROOT, require, sha\nfrom constructor_transition import checked_transition","from main3908_original35_candidate_v1.current_runtime_original35.binding import ROOT, require, sha\nfrom main3908_original35_candidate_v1.current_runtime_original35.constructor_transition import checked_transition\nfrom main3908_original35_candidate_v1 import current_source as _source","isolated source guards; original observer modules retained");
    edit(originalBlock(raw,"source_tag"),
         'def source_tag(bodies, producer, checker, inputs):\n    """Read the actual tag through the pinned current checker wrapper route."""\n    return _source.source_tag(bodies, producer, checker, inputs)\n\n\n',"actual state wrapper route replaces obsolete direct-literal assumption");
    edit('        build, bodies, config["function_pins"], CONSTRUCTORS)','        build, bodies, config["function_pins"], CONSTRUCTORS, inputs)',"complete current constructor source evidence");
    edit('    viewinfo_pins = {}\n    for name in VIEWINFO_ROOT_FUNCTIONS:\n        expected = config["function_pins"][name]\n        require(name in bodies and sha(bodies[name]) == expected, "ViewInfo root contract changed: " + name)\n        viewinfo_pins[name] = expected',
         '    viewinfo_pins, current_viewinfo_sources = _source.checked_viewinfo(\n        build, bodies, config["function_pins"], VIEWINFO_ROOT_FUNCTIONS, inputs)',"whole current ViewInfo and explicit canonical body relations");
    edit('    viewinfo["published_HIA_root_body_pins"] = viewinfo_pins','    viewinfo["published_HIA_root_body_pins"] = viewinfo_pins\n    viewinfo["explicit_main3908_source_relations"] = current_viewinfo_sources',"separate exact current and original ViewInfo source evidence");
    edit('    state = source_tag(bodies, "init_state", "state_header")','    state = source_tag(bodies, "init_state", "state_header", inputs)',"actual state header route input custody");
    edit('    backing = source_tag(bodies, "so_state_init", "so_state_header")','    backing = source_tag(bodies, "so_state_init", "so_state_header", inputs)',"actual backing header input custody");
    edit('        adaptation["owner800_constructor_transition"] = constructor_transition','        adaptation["main3908_constructor_transition"] = constructor_transition',"do not relabel current source proof as an800 transition");
  },["source_tag","configure"]);
  derive("worker.py",ns+"/current_runtime_original35/worker.py",(edit)=>{
    edit('sys.path.insert(0, str(HERE))\nfrom binding import ROOT, Inputs, bind_build, dump, require, sha\nimport observer as adapter\nfrom constructor_transition import observe_frozen_domain',
         'sys.path.insert(0, str(HERE.parents[2] / "tests"))\nfrom main3908_original35_candidate_v1.current_runtime_original35.binding import ROOT, Inputs, bind_build, dump, require, sha\nfrom main3908_original35_candidate_v1.current_runtime_original35 import observer as adapter\nfrom main3908_original35_candidate_v1.current_runtime_original35.constructor_transition import observe_frozen_domain\nfrom main3908_original35_candidate_v1 import context as _candidate',"isolated current adapter imports");
    edit("    args = parser.parse_args()","    _candidate.add_context_argument(parser)\n    args = parser.parse_args()","required explicit candidate context");
    edit('    try:\n        for path in sorted(HERE.glob("*.py")):','    try:\n        inputs = _candidate.with_context(inputs, args.candidate_context)\n        for path in sorted(HERE.glob("*.py")):',"original custody retained with explicit context");
    edit('                if "owner800_constructor_transition" in adaptation:\n                    report["owner800_constructor_workload"] = observe_frozen_domain(',
         '                if "main3908_constructor_transition" in adaptation:\n                    report["main3908_constructor_workload"] = observe_frozen_domain(',"original 35 journal scope executes for current source guard");
    edit('        dump(out / (args.phase + "-stage.json"), report)',
         '        if isinstance(inputs, _candidate.ScopedInputs):\n            _candidate.report_scope(report, inputs)\n        dump(out / (args.phase + "-stage.json"), report)',"complete stage context report retained separately");
  },["main"]);
  derive("current_runtime270.py",ns+"/current_runtime270.py",(edit,raw)=>{
    edit("ROOT = Path(__file__).resolve().parents[1]","ROOT = Path(__file__).resolve().parents[2]","isolated candidate launcher root");
    edit("sys.path.insert(0, str(ROOT / 'tests/current_runtime_original35'))\nfrom binding import Inputs, bind_build, dump, require, sha",
         "from main3908_original35_candidate_v1.current_runtime_original35.binding import Inputs, bind_build, dump, require, sha\nfrom main3908_original35_candidate_v1 import context as _candidate\nfrom main3908_original35_candidate_v1 import current_source as _source","explicit candidate bindings without global binding alias");
    edit(originalBlock(raw,"source_tag"),
         'def source_tag(bodies, producer, checker, inputs):\n    """Use the entire actual checker route, preserving every original Owner predicate."""\n    return _source.source_tag(bodies, producer, checker, inputs).decode("ascii")\n\n\n',"actual tag route uses current complete body pins");
    edit("    state = source_tag(bodies, 'init_state', 'state_header')","    state = source_tag(bodies, 'init_state', 'state_header', inputs)","current state tag evidence");
    edit("    backing = source_tag(bodies, 'so_state_init', 'so_state_header')","    backing = source_tag(bodies, 'so_state_init', 'so_state_header', inputs)","current backing tag evidence");
    edit("'tools/current_runtime/qualification.py'","'tools/current_runtime/main3908_original35_qualification_v1/candidate.py'","actual admission source in original report",2);
    edit("    args = parser.parse_args(argv)","    _candidate.add_context_argument(parser)\n    args = parser.parse_args(argv)","required explicit context CLI");
    edit("    try:\n        inputs.bind(Path(__file__).resolve())","    try:\n        inputs = _candidate.with_context(inputs, args.candidate_context)\n        inputs.bind(Path(__file__).resolve())","per-invocation wrapper over unchanged custody");
    edit("'tests/current_runtime_original35/binding.py'","'tests/main3908_original35_candidate_v1/current_runtime_original35/binding.py'","bind actual candidate source");
    edit("        dump(output / 'current-adapter.json', receipt)","        if isinstance(inputs, _candidate.ScopedInputs):\n            _candidate.report_scope(receipt, inputs)\n        dump(output / 'current-adapter.json', receipt)","separate exact current context and proof");
  },["source_tag","make_bindings","main"]);
  files[ns+"/current_source.py"]=input.current_source.raw;
  files[ns+"/current-source-guard.json"]=input.source_model.raw;
  return {schema:"heptatorch.main3908.original35.owner-binding-source-derivation.v1",canonical_parent:input.canonical_parent,
    files,reports,source_only:true,canonical800_files_modified:false,original_numeric_or_resource_predicates_modified:false,
    original_general_84_word_observer_unchanged:true,original_ViewInfo_accounting_extension_unchanged:true,
    current_source_guards_use_explicit_body_relations:true,current_entry_wrappers_projected_away:false,
    runtime_qualified:false,CPython_executed:false,native_executed:false,Torch_executed:false};
}