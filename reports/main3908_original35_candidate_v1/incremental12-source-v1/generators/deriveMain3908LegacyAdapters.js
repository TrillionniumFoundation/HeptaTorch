function deriveMain3908LegacyAdapters(input,U) {
  "use strict";
  const need=(value,message)=>{if(!value)throw Error(message);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ns="tests/main3908_original35_candidate_v1/current_runtime_legacy";
  need(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed complete canonical parent");
  need(same(Object.keys(input.originals),["run.py","sum32.py"]),"two complete original adapters");
  need(same(U.identity(input.context.raw),input.context.identity),"full explicit candidate context");
  const files={}, reports=[];
  function blocks(raw) {
    const all=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];
    return all.map((m,i)=>({name:m[1],raw:raw.slice(m.index,i+1<all.length?all[i+1].index:raw.length)}));
  }
  function derive(name,changes,allowed){
    const original=input.originals[name];
    need(same(U.identity(original.raw),original.identity),"full original "+name);
    let current=original.raw;const edits=[];
    function edit(before,after,kind,count=1){
      need(before!==after&&before.length>0,"nonempty edit");
      const positions=[];let at=0;
      while((at=current.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
      need(positions.length===count,name+" unique source edit "+kind);
      const old=current,next=current.split(before).join(after);
      need(next.split(after).length-1===count,"global inverse occurrence "+kind);
      need(next.split(after).join(before)===old,"whole global inverse "+kind);
      let inverse=next;
      for(let i=positions.length-1;i>=0;i--){
        const p=positions[i]+i*(after.length-before.length);
        need(inverse.slice(p,p+after.length)===after,"whole coordinate inverse span "+kind);
        inverse=inverse.slice(0,p)+before+inverse.slice(p+after.length);
      }
      need(inverse===old,"whole coordinate inverse "+kind);
      edits.push({kind,before,after,count,character_offsets:positions,
        input:U.identity(old),output:U.identity(next),whole_global_inverse:true,whole_coordinate_inverse:true});
      current=next;
    }
    changes(edit);
    let inverse=current;
    for(let i=edits.length-1;i>=0;i--){
      const e=edits[i];need(same(U.identity(inverse),e.output),"inverse output");
      inverse=inverse.split(e.after).join(e.before);
      need(same(U.identity(inverse),e.input),"inverse input");
    }
    need(inverse===original.raw,"complete original recovered");
    const oldBlocks=blocks(original.raw),newBlocks=blocks(current),unchanged=[];
    need(same(oldBlocks.map(b=>b.name),newBlocks.map(b=>b.name)),"all original functions and classes retained");
    for(let i=0;i<oldBlocks.length;i++){
      if(allowed.includes(oldBlocks[i].name))continue;
      need(oldBlocks[i].raw===newBlocks[i].raw,"complete original body retained "+name+"."+oldBlocks[i].name);
      unchanged.push({name:oldBlocks[i].name,...U.identity(oldBlocks[i].raw)});
    }
    files[ns+"/"+name]=current;
    reports.push({name,original_path:original.path,path:ns+"/"+name,before:original.identity,after:U.identity(current),
      complete_before:original.raw,complete_after:current,edits,complete_unchanged_blocks:unchanged,
      whole_inverse_exact:true,canonical800_modified:false,original_fixture_modified:false,
      original_numeric_or_resource_predicates_modified:false,source_only:true});
    return current;
  }
  const legacy=derive("run.py",edit=>{
    edit("ROOT = Path(__file__).resolve().parents[2]","ROOT = Path(__file__).resolve().parents[3]","isolated namespace repository root");
    edit("import time\n","import time\nfrom types import SimpleNamespace\n","local original custody wrapper constructor");
    const old='_profile_path = ROOT / "tools/current_runtime/qualification.py"\n_profile_spec = importlib.util.spec_from_file_location("current_runtime_qualification", _profile_path)\ncurrent_profile = importlib.util.module_from_spec(_profile_spec)\n_profile_spec.loader.exec_module(current_profile)';
    const now='sys.path.insert(0, str(ROOT / "tests"))\nfrom main3908_original35_candidate_v1 import context as current_profile';
    edit(old,now,"explicit candidate context replaces complete canonical profile import");
    edit("def build_binding(directory, expected, out, bind):\n    built = current_profile.admit_build(directory, bind, expected)",
         "def build_binding(directory, expected, out, bind, *, candidate_context, proof_sink):\n    built = current_profile.admit_build(directory, bind, expected,\n        context=candidate_context, proof_sink=proof_sink)",
         "per-invocation build context and independent full admission sink");
    edit("    args = ap.parse_args()","    current_profile.add_context_argument(ap)\n    args = ap.parse_args()","required explicit context CLI");
    edit("    def save():\n        dump(out / \"report.json\", report)",
         "    scoped_inputs = None\n\n    def save():\n        if scoped_inputs is not None:\n            current_profile.report_scope(report, scoped_inputs)\n        dump(out / \"report.json\", report)",
         "separate scope report; original input dictionary and report retained");
    edit("    try:\n        bind(Path(__file__).resolve())",
         "    try:\n        scoped_inputs = current_profile.with_context(SimpleNamespace(bind=bind), args.candidate_context)\n        bind(Path(__file__).resolve())",
         "original bind closure retained in explicit scoped input wrapper");
    edit("        profile = build_binding(args.build_directory.resolve(), args.expected_build_sha256, out, bind)",
         "        profile = build_binding(args.build_directory.resolve(), args.expected_build_sha256, out, bind,\n            candidate_context=scoped_inputs.candidate_context, proof_sink=scoped_inputs.accept_admission)",
         "legacy76 actual build context passed explicitly");
  },["build_binding","main"]);
  const legacyPin=U.identity(legacy);
  derive("sum32.py",edit=>{
    edit("ROOT = Path(__file__).resolve().parents[2]",
         "ROOT = Path(__file__).resolve().parents[3]\nsys.path.insert(0, str(ROOT / \"tests\"))\nfrom main3908_original35_candidate_v1 import context as _candidate",
         "isolated namespace and explicit candidate context");
    edit('LEGACY_RUNNER_SHA = "'+input.originals["run.py"].identity.sha256+'"',
         'LEGACY_RUNNER_SHA = "'+legacyPin.sha256+'"',"complete derived legacy source identity");
    edit("    args = parser.parse_args()","    _candidate.add_context_argument(parser)\n    args = parser.parse_args()","required explicit context CLI");
    edit("    try:\n        inputs.bind(Path(__file__).resolve())",
         "    try:\n        inputs = _candidate.with_context(inputs, args.candidate_context)\n        inputs.bind(Path(__file__).resolve())",
         "unchanged original custody object retained in per-invocation wrapper");
    edit("        profile = helper.build_binding(args.build_directory.resolve(), args.expected_build_sha256, out, inputs.bind)",
         "        profile = helper.build_binding(args.build_directory.resolve(), args.expected_build_sha256, out, inputs.bind,\n            candidate_context=inputs.candidate_context, proof_sink=inputs.accept_admission)",
         "Sum32 invokes exact derived helper with complete build context");
    edit("        dump(out / \"report.json\", result)",
         "        if isinstance(inputs, _candidate.ScopedInputs):\n            _candidate.report_scope(result, inputs)\n        dump(out / \"report.json\", result)",
         "separate context and build proof; original final result and failures retained");
  },["main"]);
  need(!files[ns+"/run.py"].includes('ROOT / "tools/current_runtime/qualification.py"'),"no active canonical profile importer");
  need(files[ns+"/run.py"].includes('bridge = {**built, "schema": "heptatorch.current-runtime.legacy76-build-binding.v1"'),"original actual-build format bridge unchanged");
  need(files[ns+"/run.py"].includes('timeout=7200'),"original suite child time bound unchanged");
  need(files[ns+"/sum32.py"].includes('case_count": 32, "event_count": 626'),"all original Sum32 events");
  return {schema:"heptatorch.main3908.original35.legacy76-sum32-source-derivation.v1",
    canonical_parent:input.canonical_parent,files,reports,
    source_only:true,original_groups:2,original_comparisons:108,
    legacy76_native_suites:4,sum32_original_events:626,
    original_numeric_or_resource_predicates_modified:false,
    canonical800_modified:false,original_fixtures_modified:false,
    runtime_qualified:false,CPython_executed:false,native_executed:false,Torch_executed:false};
}