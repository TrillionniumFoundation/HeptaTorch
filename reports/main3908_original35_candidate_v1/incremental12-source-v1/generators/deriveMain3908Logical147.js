function deriveMain3908Logical147(input,U){
  "use strict";
  const need=(v,m)=>{if(!v)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ns="tests/main3908_original35_candidate_v1/logical_reductions";
  need(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed source parent");
  need(same(Object.keys(input.originals),["qualify.py","native.py","cases.py","reference.py"]),"all four original logical sources");
  need(same(U.identity(input.context.raw),input.context.identity),"whole explicit context source");
  need(same(input.qualified_linker,{bytes:454656,sha256:"410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196"}),"qualified original3908 linker");
  const files={},reports=[];
  function blocks(raw){const all=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];return all.map((m,i)=>({name:m[1],raw:raw.slice(m.index,i+1<all.length?all[i+1].index:raw.length)}));}
  function derive(name,edits,allowed){
    const row=input.originals[name];need(same(U.identity(row.raw),row.identity),"complete original "+name);
    let current=row.raw;const history=[];
    for(const e of edits){
      need(e.before!==e.after&&e.before.length,"nonempty edit");
      const positions=[];let at=0;while((at=current.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
      need(positions.length===1,"unique exact edit "+name+" "+e.kind);
      const next=current.replace(e.before,e.after);
      need(next.split(e.after).length-1===1&&next.replace(e.after,e.before)===current,"whole global inverse");
      need(next.slice(positions[0],positions[0]+e.after.length)===e.after
        &&next.slice(0,positions[0])+e.before+next.slice(positions[0]+e.after.length)===current,"whole coordinate inverse");
      history.push({...e,count:1,character_offsets:positions,input:U.identity(current),output:U.identity(next),
        whole_global_inverse:true,whole_coordinate_inverse:true});
      current=next;
    }
    let reverse=current;for(let i=history.length-1;i>=0;i--){const e=history[i];need(same(U.identity(reverse),e.output),"reverse output");reverse=reverse.replace(e.after,e.before);need(same(U.identity(reverse),e.input),"reverse input");}
    need(reverse===row.raw,"full original recovered");
    const beforeBlocks=blocks(row.raw),afterBlocks=blocks(current),unchanged=[];
    need(same(beforeBlocks.map(x=>x.name),afterBlocks.map(x=>x.name)),"all original definitions retained");
    for(let i=0;i<beforeBlocks.length;i++)if(!allowed.includes(beforeBlocks[i].name)){
      need(beforeBlocks[i].raw===afterBlocks[i].raw,"whole original logical numeric/observer/resource body "+name+"."+beforeBlocks[i].name);
      unchanged.push({name:beforeBlocks[i].name,...U.identity(beforeBlocks[i].raw)});
    }
    files[ns+"/"+name]=current;
    reports.push({name,original_path:row.path,path:ns+"/"+name,before:row.identity,after:U.identity(current),
      complete_before:row.raw,complete_after:current,edits:history,complete_unchanged_blocks:unchanged,
      whole_inverse_exact:true,whole_original_equal:current===row.raw});
  }
  derive("qualify.py",[
    {kind:"isolated repository root and explicit invocation context",
     before:"ROOT=Path(__file__).resolve().parents[2]",
     after:'ROOT=Path(__file__).resolve().parents[3]\nsys.path.insert(0,str(ROOT/"tests"))\nfrom main3908_original35_candidate_v1 import context as _candidate'},
    {kind:"required candidate context CLI",before:"    args=parser.parse_args();build=args.build_directory.resolve();out=args.output.resolve()",
     after:"    _candidate.add_context_argument(parser)\n    args=parser.parse_args();build=args.build_directory.resolve();out=args.output.resolve()"},
    {kind:"preserve original custody in explicit context",before:"    try:\n        inputs.bind(Path(__file__).resolve())",
     after:"    try:\n        inputs=_candidate.with_context(inputs,args.candidate_context)\n        inputs.bind(Path(__file__).resolve())"},
    {kind:"replace whole canonical800 importer with exact current admission",
     before:"        profile_path=ROOT/'tools/current_runtime/qualification.py';inputs.bind(profile_path)\n        profile=module(profile_path,'logical_current_profile')\n        built=profile.admit_build(build,inputs.bind)",
     after:"        built=_candidate.admit_build(build,inputs.bind,\n            context=inputs.candidate_context,proof_sink=inputs.accept_admission)"},
    {kind:"separate complete build-only context proof from original result",
     before:"    report['inputs']=inputs.rows;dump(out/'report.json',report)",
     after:"    if isinstance(inputs,_candidate.ScopedInputs):\n        _candidate.report_scope(report,inputs)\n    report['inputs']=inputs.rows;dump(out/'report.json',report)"}
  ],["main"]);
  derive("native.py",[
    {kind:"actual qualified linker identity; all original cold and numerical predicates retained",
     before:"LINKER_SHA='761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e'",
     after:"LINKER_SHA='"+input.qualified_linker.sha256+"'"}
  ],[]);
  derive("cases.py",[],[]);
  derive("reference.py",[],[]);
  need(files[ns+"/cases.py"]===input.originals["cases.py"].raw
       &&files[ns+"/reference.py"]===input.originals["reference.py"].raw,"both original fixture and reference sources exact");
  need(files[ns+"/qualify.py"].includes("all eighteen packet controls must pass")
       &&files[ns+"/qualify.py"].includes("both real allocation failures and retries are required")
       &&files[ns+"/qualify.py"].includes("==150,'unexpected native child set'")
       &&files[ns+"/qualify.py"].includes("cases=147,packet_controls=18,allocation_controls=2,native_children=150"),"all original logical denominators and controls");
  return {schema:"heptatorch.main3908.original35.logical147-source-derivation.v1",canonical_parent:input.canonical_parent,
    files,reports,source_only:true,original_groups:1,original_comparisons:147,packet_controls:18,allocation_controls:2,
    original_native_children:150,original_numeric_or_resource_predicates_modified:false,canonical800_modified:false,
    original_fixtures_modified:false,runtime_qualified:false,CPython_executed:false,native_executed:false,Torch_executed:false};
}