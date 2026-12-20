function deriveMain3908NumericAdapters(input, U) {
  "use strict";
  const need=(x,m)=>{if(!x)throw Error(m);};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const files={}, reports=[];
  const expectedNames=["half_logical","numeric_predicates","bf16_copy","half_mul","half_neg","half_addsub","wide_neg","half_div","public_f64_arithmetic","same_f64_arithmetic","typed_relu","signbit","typed_index_select","indexed_f32","forward_nograd","join_forward","spatial_forward"];
  need(equal(Object.keys(input.sources),expectedNames),"exact seventeen original runner inputs");
  function blocks(raw) {
    const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];
    return matches.map((m,i)=>({name:m[1],raw:raw.slice(m.index,i+1<matches.length?matches[i+1].index:raw.length)}));
  }
  for(const name of expectedNames) {
    const row=input.sources[name], original=row.raw;
    need(equal(U.identity(original),row.identity),"complete original source "+name);
    let current=original;const edits=[];
    function replace(before,after,count,kind) {
      need(before!==after&&before.length>0,"nonempty edit "+kind);
      const occurrences=current.split(before).length-1;
      need(occurrences===count,name+" exact "+kind+" occurrence count "+occurrences+"/"+count);
      const inputIdentity=U.identity(current),positions=[];
      let at=0;while((at=current.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
      const next=current.split(before).join(after);
      let inverse=next;
      for(let i=positions.length-1;i>=0;i--){const p=positions[i]+i*(after.length-before.length);need(inverse.slice(p,p+after.length)===after,"coordinate inverse exact");inverse=inverse.slice(0,p)+before+inverse.slice(p+after.length);}
      need(inverse===current,"whole coordinate reverse exact "+kind);
      const afterCount=next.split(after).length-1;
      const global=afterCount===count?next.split(after).join(before):null;
      need(global===current,"whole global reverse exact "+kind);
      edits.push({kind,before,after,count,character_offsets:positions,input:inputIdentity,output:U.identity(next),whole_global_inverse:true,whole_coordinate_inverse:true});
      current=next;
    }
    const rootLine=current.split("\n").find(x=>/^ROOT\s*=.*parents\[2\]/.test(x));
    need(rootLine,"old physical repository root");
    replace(rootLine,rootLine.replace("parents[2]","parents[3]"),1,"isolated namespace repository root");
    const importLine=current.split("\n").find(x=>x.startsWith("sys.path.insert(0,"));
    need(importLine,"original numeric imports remain rooted in original tests");
    replace(importLine,importLine+"\nfrom main3908_original35_candidate_v1 import context as _candidate\nFIXTURE_SOURCE = _candidate.FIXTURE_SOURCE",1,"explicit candidate module; original numeric modules untouched");
    if(name==="half_logical"){
      const before="    path = repository / 'tools/current_runtime/qualification.py'\n    inputs.bind(path)\n    spec = importlib.util.spec_from_file_location('half_logical_current_profile', path)\n    module = importlib.util.module_from_spec(spec)\n    spec.loader.exec_module(module)\n    result = module.admit_build(build, inputs.bind, build_sha)";
      const after="    result = _candidate.admit_build(build, inputs.bind, build_sha,\n        context=inputs.candidate_context, proof_sink=inputs.accept_admission)";
      replace(before,after,1,"explicit candidate admission replaces whole original profile import");
    }else if(name!=="spatial_forward"){
      const lines=current.split("\n").filter(l=>/^\s+qualification=module\(.*'tools\/current_runtime\/qualification.py'/.test(l));
      need(lines.length>=1&&lines.length<=2,"finite original qualification import sites");
      for(const line of lines)replace(line,line.slice(0,line.indexOf("qualification"))+"qualification=_candidate",1,"explicit candidate provider reference");
      const calls=[...current.matchAll(/qualification\.admit_build\(build,inputs\.bind,(build_sha|args\.expected_build_sha256)\)/g)].map(x=>x[0]);
      need(calls.length===lines.length,"all candidate admission calls paired with imports");
      for(const call of [...new Set(calls)])replace(call,call.slice(0,-1)+",context=inputs.candidate_context,proof_sink=inputs.accept_admission)",calls.filter(x=>x===call).length,"per-invocation context and complete proof sink");
    }
    const parserLine=current.split("\n").find(l=>/^    args\s*=\s*(parser|p)\.parse_args\(\)/.test(l));
    need(parserLine,"one original CLI parse");
    const parserName=/=\s*(parser|p)\.parse_args/.exec(parserLine)[1];
    replace(parserLine,"    _candidate.add_context_argument("+parserName+")\n"+parserLine,1,"mandatory explicit candidate-context CLI");
    const inputCalls=current.split("Inputs()").length-1;
    need(inputCalls===2,"original live and independent replay input contexts");
    const mainOffset=current.indexOf("\ndef main(");
    need(mainOffset>0&&current.slice(0,mainOffset).indexOf("Inputs()")<0,"input objects only constructed in original main");
    replace("Inputs()","_candidate.with_context(Inputs(),args.candidate_context)",inputCalls,"original custody objects retained in explicit context wrappers");
    const historical=/((?:combined_proof|view_proof|proof)\['source_sha256'\])==built\['source_sha256'\]/g;
    const historyMatches=[...current.matchAll(historical)];
    const expectedHistory=["numeric_predicates","public_f64_arithmetic","same_f64_arithmetic","signbit","typed_index_select","indexed_f32","forward_nograd","join_forward"].includes(name)?1:0;
    need(historyMatches.length===expectedHistory,"only historical fixture inverse binding");
    for(const match of historyMatches)replace(match[0],match[1]+"==FIXTURE_SOURCE",1,"historical800 fixture source explicitly separated from current build");
    if(name==="spatial_forward")replace("repository/'tests/indexed_f32/run.py'","repository/'tests/main3908_original35_candidate_v1/indexed_f32/run.py'",1,"explicit derived indexed source admission; original spatial numeric body unchanged");
    const main=current.slice(current.indexOf("\ndef main("));
    const dumpLines=main.split("\n").filter(l=>/dump\(output\s*\/\s*'report.json',\s*report\)/.test(l));
    need(dumpLines.length===1,"one original complete report write");
    const line=dumpLines[0];
    replace(line,"    _candidate.report_scope(report, inputs)\n"+line,1,"separate complete candidate build and historical-fixture scope");
    need(!current.includes("'tools/current_runtime/qualification.py'"),"no active canonical800 build importer");
    need(!/(?:combined_proof|view_proof|proof)\['source_sha256'\]==built\['source_sha256'\]/.test(current),"no candidate-as-historical-source identity");
    let reverse=current;
    for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(equal(U.identity(reverse),e.output),"whole reverse output "+name);need(reverse.split(e.after).length-1===e.count,"global reverse occurrence");reverse=reverse.split(e.after).join(e.before);need(equal(U.identity(reverse),e.input),"whole reverse input");}
    need(reverse===original,"all original source bytes recovered");
    const oldBlocks=blocks(original),newBlocks=blocks(current),unchanged=[];
    need(equal(oldBlocks.map(x=>x.name),newBlocks.map(x=>x.name)),"no original function/class added removed or renamed");
    const allowed=new Set(["main","profile","source_inverse","qualify"]);
    for(let i=0;i<oldBlocks.length;i++)if(!allowed.has(oldBlocks[i].name)){
      need(oldBlocks[i].raw===newBlocks[i].raw,"entire original numeric/observer/custody body "+name+"."+oldBlocks[i].name);
      unchanged.push({name:oldBlocks[i].name,...U.identity(oldBlocks[i].raw)});
    }
    const path="tests/main3908_original35_candidate_v1/"+name+"/run.py";
    files[path]=current;
    reports.push({name,original_path:row.path,path,before:row.identity,after:U.identity(current),complete_before:original,complete_after:current,edits,complete_unchanged_blocks:unchanged,whole_inverse_exact:true,original_numeric_modules_unmodified:true,original_cases_unmodified:true,source_and_build_domains_explicit:true,Python_executed:false,native_executed:false,Torch_executed:false});
  }
  return {schema:"heptatorch.main3908.original35.numeric-runner-derivation.v1",files,reports,source_only:true,qualification_status:"HOLD",all_original17_runner_numeric_bodies_preserved:true};
}