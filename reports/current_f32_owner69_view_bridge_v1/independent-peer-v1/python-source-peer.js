function reviewOwner69PythonComponent(packet,bridge,freshOriginalSources,identity) {
  function need(v,m){if(!v)throw Error("Owner69 Python source peer: "+m);}
  function same(a,b){return a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  const map={},files=[];
  for(const row of packet.files){need(!map[row.path]&&same(identity(row.content),row.identity),"full distinct candidate file "+row.path);map[row.path]=row.content;files.push({path:row.path,...row.identity});}
  need(files.length===15&&files.reduce((n,r)=>n+r.bytes,0)===327127,"15 complete files and full byte census");
  function get(suffix){const names=Object.keys(map).filter(p=>p.endsWith(suffix));need(names.length===1,"unique file suffix "+suffix);return map[names[0]];}
  const d=JSON.parse(get("/compose-derivation.json")),index=JSON.parse(get("/source-index.json")),ledger=JSON.parse(get("/source-edits.json")),contract=JSON.parse(get("/source-contract.json")),authored=JSON.parse(get("/source-review.json"));
  need(d.complete_original===freshOriginalSources["compose.py"]&&d.complete_derived===get("/compose.py"),"whole fresh original and physical derived producer");
  need(same(identity(d.complete_original),d.original)&&same(identity(d.complete_derived),d.derived),"two complete producer pins");
  function positions(raw,needle){need(needle.length>0,"nonempty literal edit");const a=[];for(let n=0;;){const i=raw.indexOf(needle,n);if(i<0)return a;a.push(i);n=i+needle.length;}}
  function at(raw,needle,replacement,ps){for(const p of ps.slice().reverse()){need(raw.slice(p,p+needle.length)===needle,"full position slice");raw=raw.slice(0,p)+replacement+raw.slice(p+needle.length);}return raw;}
  let current=d.complete_original;const stages=[];
  need(d.complete_edits.length===24,"complete 24 producer edits");
  for(let i=0;i<d.complete_edits.length;i++){
    const row=d.complete_edits[i];need(same(identity(current),row.input)&&JSON.stringify(positions(current,row.before))===JSON.stringify(row.positions_before),"complete input and occurrences "+i);
    const global=current.split(row.before).join(row.after),coordinate=at(current,row.before,row.after,row.positions_before);
    need(global===coordinate&&same(identity(global),row.output)&&JSON.stringify(positions(global,row.after))===JSON.stringify(row.positions_after),"complete global and positional forward "+i);
    stages.push({edit:i,input:row.input,output:row.output,positions_before:row.positions_before,positions_after:row.positions_after});current=global;
  }
  need(current===d.complete_derived,"entire derived source equals physical file");
  let global=current,coordinate=current;
  for(let i=d.complete_edits.length-1;i>=0;i--){
    const row=d.complete_edits[i];need(same(identity(global),row.output)&&same(identity(coordinate),row.output),"inverse output pin "+i);
    need(JSON.stringify(positions(global,row.after))===JSON.stringify(row.positions_after),"full inverse global occurrence population "+i);
    global=global.split(row.after).join(row.before);coordinate=at(coordinate,row.after,row.before,row.positions_after);
    need(global===coordinate&&same(identity(global),row.input),"full global and position inverse "+i);
  }
  need(global===d.complete_original&&coordinate===d.complete_original,"both entire originals restored");
  function defs(raw){const a=[...raw.matchAll(/^def (\w+)\(/gm)],m={};for(let i=0;i<a.length;i++){let end=i+1<a.length?a[i+1].index:raw.indexOf("\nif __name__",a[i].index);if(end<0)end=raw.length;need(!m[a[i][1]],"unique full top-level Python def");m[a[i][1]]=raw.slice(a[i].index,end);}return m;}
  const oldDefs=defs(d.complete_original),newDefs=defs(current),helpers=[];
  for(const [name,pin] of Object.entries(authored.unchanged_original_Python_helpers)){need(oldDefs[name]===newDefs[name]&&same(identity(oldDefs[name]),pin),"entire unchanged original helper "+name);helpers.push({name,...pin});}
  need(helpers.length===12&&Object.keys(oldDefs).length===14&&Object.keys(newDefs).length===15,"full producer function census");
  need(JSON.stringify(Object.keys(oldDefs).filter(n=>oldDefs[n]!==newDefs[n]))===JSON.stringify(["compose","main"])&&JSON.stringify(Object.keys(newDefs).filter(n=>!oldDefs[n]))===JSON.stringify(["exact_call_bridge"]),"only intended original definitions changed");
  const indexNames=Object.keys(index.files).sort();need(indexNames.length===9,"9 file manifest pins plus index");
  const directory="tools/current_runtime/current_f32_opcode69_view_v1/";
  need(JSON.stringify(Object.keys(map).filter(p=>p.startsWith(directory)).map(p=>p.slice(directory.length)).sort())===JSON.stringify([...indexNames,"source-index.json"].sort()),"physical 10-file namespace census");
  for(const name of indexNames)need(same(identity(map[directory+name]),index.files[name]),"entire indexed file "+name);
  const bases=["basis-source-checker.py","basis-call-checker.py","basis-build.py"],basePins=[];
  for(const name of bases){need(map[directory+name]===freshOriginalSources[name],"complete fresh original source gate "+name);basePins.push({name,...identity(map[directory+name])});}
  need(get("/original-functions.hepta")===bridge.complete_original_rng_command,"complete physical original caller");
  need(get("/kernels.hepta")===bridge.complete_derived_rng_command+bridge.complete_helper,"whole exact replacement plus appended helper");
  need(ledger.replacements.length===1&&ledger.replacements[0].before===bridge.complete_original_rng_command&&ledger.replacements[0].after===bridge.complete_derived_rng_command&&ledger.addition.body===bridge.complete_helper,"complete physical HIA edit ledger");
  need(JSON.stringify(JSON.parse(get("/whole-source-edits.json")).complete_transactions)===JSON.stringify(bridge.complete_whole_source_transactions),"entire two aggregate transactions preserved");
  need(same(contract.parent_source,bridge.report.parent)&&same(contract.candidate_source,bridge.report.source)&&contract.parent_functions===3205&&contract.functions===3206&&contract.candidate_bytes===bridge.report.source.bytes,"exact parent/candidate contract");
  need(contract.original_native_comparison_parent.functions===3204&&contract.original_native_comparison_parent.sha256==="95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"&&contract.qualification==="HOLD","native cancellation parent and qualification retained");
  function pythonBytesLine(name){
    const row=newDefs.exact_call_bridge.split("\n").find(l=>l.startsWith("    "+name+" = b'"));need(row&&row.endsWith("'"),"one complete ASCII bytes literal");
    const escaped=row.slice(("    "+name+" = b'").length,-1);
    need(!/\\(?![\\n'])/.test(escaped),"only audited bytes-literal escapes");
    return escaped.replace(/\\([\\n'])/g,(_,c)=>c==="n"?"\n":c);
  }
  const before=pythonBytesLine("before"),after=pythonBytesLine("after");
  need(before===bridge.complete_local_call_edit.before&&after===bridge.complete_local_call_edit.after,"decoded literal LF exactly matches two whole HIA calls");
  const literal=bridge.report.literal_bridge_structure,strict=contract.strict_affected.owner69_f32_strided_view;
  need(Object.keys(contract.strict_affected).join()==="owner69_f32_strided_view"&&same(strict,identity(bridge.complete_helper))&&strict.blocks===literal.complete_blocks.length&&strict.edges===literal.complete_edges.length&&strict.assignments===literal.instructions&&strict.instructions===literal.instructions+literal.complete_blocks.length&&strict.calls===literal.complete_call_occurrences.length,"strict new-helper contract exact static structure");
  need(get("/bridge-structure-checker.js")===bridge.complete_structural_checker+"\n"&&get("/bridge-structure-checker.js").slice(0,-1)===bridge.complete_structural_checker&&JSON.stringify(JSON.parse(get("/bridge-structure-report.json")))===JSON.stringify(literal),"exact single final-LF serialization bridge and complete same result");
  const mandatory=[
    'parsed_old, parsed_new = B.parse_source(parent), B.parse_source(source)',
    'for name, body in current.items():\n        S.check_function(name, body)',
    'external = C.check_calls({n: b.decode("ascii") for n, b in old.items()},',
    'strict = typed_affected(current, (ADDED,))',
    'bridge = exact_call_bridge(old, current, ledger)',
    'need(bridge == contract["exact_call_bridge"],',
    'need(strict == contract["strict_affected"],',
    'need(read(name) == raw, "all complete source inputs reread")'
  ];
  for(const line of mandatory)need(current.includes(line),"complete original gate invocation retained: "+line);
  return {schema:"heptatorch.owner69.independent-python-source-component-peer.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_REVIEW_ONLY_PYTHON_NOT_EXECUTED",complete_candidate_files:files,complete_original_producer:d.original,complete_derived_producer:d.derived,complete24_forward_and_inverse_stages:stages,whole_global_and_position_inverse:true,complete12_unchanged_original_helpers:helpers,complete3_unchanged_original_gate_modules:basePins,exact10_input_namespace:true,exact9_manifest_pins:true,whole_HIA_source_matches_previously_reconstructed3206:true,literal_call_LF:{before:identity(before),after:identity(after)},complete_new_helper_typed_census:strict,original_native_comparison_parent:contract.original_native_comparison_parent,construction_parent:contract.parent_source,candidate:contract.candidate_source,Python_executed:false,HIA_or_VM_executed:false,native_executed:false,original19_CodeType_equality_executed:false,source_gate_filesystem_checks_executed:false,qualification:"HOLD",refs_modified:false};
}