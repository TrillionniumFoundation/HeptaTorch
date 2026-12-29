function reviewForward9(inputRaw,specRaw,highRaw,indexRaw,makeReview,B){
 const need=(v,m)=>{if(!v)throw Error(m);},J=JSON.parse,input=J(inputRaw),spec=J(specRaw),high=J(highRaw),index=J(indexRaw),R=makeReview();
 const fixed={input:{bytes:942519,sha256:"15eca59aa3040c6a3a30e6fb843b8ee67af9f0c249bd30fde2a89a78c1450bae"},spec:{bytes:186578,sha256:"48dfc6c3416af92de8ea145b30421aad5da470254b3cb7bb50fea94340f036ef"},high:{bytes:1311046,sha256:"55b1d96598840c1e53954eeff6ddf1ded42f6705aa6ae1560583925e3cf31c0f"},index:{bytes:39023,sha256:"bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452"}};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pinMatches=(raw,p)=>{const q=B.pin(raw);return q.bytes===p.bytes&&q.sha256===p.sha256;};
 for(const [key,raw]of Object.entries({input:inputRaw,spec:specRaw,high:highRaw,index:indexRaw}))need(pinMatches(raw,fixed[key]),"complete fixed "+key);
 need(Object.keys(input.functions).length===18&&Object.keys(spec.functions).length===9,"18 complete bodies / 9 wrappers");
 need(Object.keys(high.functions).length===38&&Object.keys(input.complete_call_graph).length===4461&&index.unit_count===64&&Object.keys(index.limits).length===14,"fixed populations");
 need(pinMatches(indexRaw,input.parent_index)&&pinMatches(indexRaw,spec.parent_index),"common bf27 parent");
 const calls=p=>[...new Set(Object.values(p.blocks).flatMap(b=>b.instructions.filter(x=>x.op==="call").map(x=>{const a=JSON.parse(x.attrs);need(typeof a.function==="string"&&Object.keys(a).length===1,"literal exact call attribute");return a.function;})))].sort();
 const aliases=Object.keys(spec.functions).sort(),cannames=aliases.map(n=>spec.functions[n].canonical);
 need(new Set(cannames).size===9,"canonical population");
 need([...aliases,...cannames].every(n=>!Object.hasOwn(high.functions,n)),"disjoint from all38");
 const graph=Object.fromEntries(Object.entries(input.complete_call_graph).map(([n,a])=>[n,[...a].sort()]));
 const inputParsed={};
 for(const [name,f]of Object.entries(input.functions)){
  need(pinMatches(f.before.text,f.before),"body input pin "+name);const parsed=R.parse(f.before.text);need(parsed.name===name,"input name");
  need(same(calls(parsed),graph[name]),"input body / complete graph agreement "+name);inputParsed[name]=parsed;
  const member=index.source82[f.owner];need(member&&member.bytes===f.owner_input.bytes&&member.sha256===f.owner_input.sha256,"whole physical owner binding "+name);
 }
 for(const [name,f]of Object.entries(high.functions)){
  const p=R.parse(f.before.text);need(same(calls(p),graph[name]),"38 parent graph binding "+name);graph[name]=calls(R.parse(f.after.text));
 }
 const reviews=[],negative=[];let deltaAssignments=0,deltaBlocks=0,textDelta=0;
 function check(name,f,after){
  const old=input.functions[name],canonical=input.functions[f.canonical];need(old&&canonical,"selected bound pair");
  need(f.before.text===old.before.text&&f.canonical_before.text===canonical.before.text,"complete source inputs");
  need(old.owner===canonical.owner&&f.owner===old.owner,"same unit");
  need(old.owner_input.bytes===canonical.owner_input.bytes&&old.owner_input.sha256===canonical.owner_input.sha256,"same whole owner pin");
  const a=R.parse(after),b=inputParsed[name],c=inputParsed[f.canonical];
  need(a.name===name&&same(a.params,b.params)&&same(a.results,b.results)&&same(a.effects,b.effects)&&a.entry===b.entry,"wrapper ABI effects and entry");
  need(same(b.params,c.params)&&same(b.results,c.results)&&same(b.effects,c.effects)&&b.entry===c.entry,"canonical ABI and entry");
  const ab=Object.values(a.blocks);need(ab.length===1&&ab[0].name===a.entry&&same(ab[0].params,a.params),"one original entry block");
  need(ab[0].instructions.length===1,"exactly one instruction");
  const x=ab[0].instructions[0];need(x.op==="call"&&x.outputs.length===1&&x.outputs[0][1]==="u64"&&same(a.results,["u64"]),"one single-u64 call");
  need(same(x.args,a.params.map(x=>x[0])),"identity parameter order");
  need(same(JSON.parse(x.attrs),{function:f.canonical}),"exact canonical target");
  need(ab[0].terminal.kind==="ret"&&same(ab[0].terminal.args,[x.outputs[0][0]]),"return exact call result");
  const oldLines=f.before.text.split("\n"),canLines=f.canonical_before.text.split("\n");
  need(oldLines[0].replace("fn "+name+"(","fn X(")===canLines[0].replace("fn "+f.canonical+"(","fn X("),"equal header after name erasure");
  const expanded=oldLines[0]+"\n"+canLines.slice(1).join("\n");need(expanded===f.before.text,"whole byte-exact one-call unfolding");
  return {before:b.structure,after:a.structure,canonical:c.structure,expanded:B.pin(expanded),same_owner:true,identity_argument_order:x.args,call_target:f.canonical,return_value:x.outputs[0][0]};
 }
 for(const name of aliases){
  const f=spec.functions[name];for(const side of["before","after","canonical_before"])need(pinMatches(f[side].text,f[side]),"spec whole pin "+name+"/"+side);
  const result=check(name,f,f.after.text);const da=result.after.assignments-result.before.assignments,db=result.after.blocks-result.before.blocks;
  need(da===f.assignments_delta&&db===f.blocks_delta,"all-instruction count delta");deltaAssignments+=da;deltaBlocks+=db;textDelta+=f.after.bytes-f.before.bytes;
  const args=result.identity_argument_order,swapped=[...args];[swapped[0],swapped[1]]=[swapped[1],swapped[0]];
  const mutations=[
   ["wrong_target",f.after.text.replace('"function":"'+f.canonical+'"','"function":"'+name+'"')],
   ["argument_order",f.after.text.replace("call("+args.join(",")+")","call("+swapped.join(",")+")")],
   ["extra_call",f.after.text.replace("  ret(", '  extra:u64 = call('+args.join(",")+') {"function":"'+f.canonical+'"}\n  ret(')],
   ["wrong_return",f.after.text.replace("ret("+result.return_value+")","ret("+args[1]+")")]
  ];
  for(const[k,raw]of mutations){need(raw!==f.after.text,"active independent negative");let rejected=false,message="";try{check(name,f,raw);}catch(e){rejected=true;message=e.message;}need(rejected,"reject "+k);negative.push({name,kind:k,mutated:B.pin(raw),rejected,message});}
  graph[name]=[f.canonical];reviews.push({name,owner:f.owner,...result,assignments_delta:da,blocks_delta:db,text_bytes_delta:f.after.bytes-f.before.bytes});
 }
 const reachable={};
 for(const name of aliases){const canonical=spec.functions[name].canonical,gray=new Set(),done=new Set(),order=[],stack=[];
  function visit(n){need(n!==name,"alias reached from canonical "+name);need(Object.hasOwn(graph,n),"unknown reachable "+n);if(done.has(n))return;need(!gray.has(n),"reachable call cycle "+stack.concat(n).join(" -> "));gray.add(n);stack.push(n);for(const t of graph[n])visit(t);stack.pop();gray.delete(n);done.add(n);order.push(n);}
  visit(canonical);reachable[name]={canonical,nodes:[...done].sort(),count:done.size,reverse_topological_order:order,no_alias_reentry:true,no_unknown:true,no_cycles:true};
 }
 need(deltaAssignments===-355&&deltaBlocks===-52,"exact nine delta");
 const hdelta=high.changes.reduce((a,f)=>({assignments:a.assignments+f.instructions_delta,blocks:a.blocks+f.blocks_delta,text_bytes:a.text_bytes+f.after.bytes-f.before.bytes}),{assignments:0,blocks:0,text_bytes:0});
 return {schema:"r47.forward9.independent-review.v1",status:"PASS_EXACT_WRAPPER_BODY_AND_COMBINED_GRAPH_REVIEW",inputs:fixed,reviews,negative_controls:negative,combined_graph_nodes:Object.keys(graph).length,reachable,capacity_delta:{assignments:deltaAssignments,blocks:deltaBlocks,text_bytes:textDelta},highcomplex_delta:hdelta,combined_delta:{assignments:deltaAssignments+hdelta.assignments,blocks:deltaBlocks+hdelta.blocks,text_bytes:textDelta+hdelta.text_bytes},scope:"Independent exact whole-body and parsed wrapper review plus complete reachable graph DFS after all38+9 replacements. Source text and graph operations only; no HIA semantic execution or host process.",qualifications:{actual_structure:null,actual_image_bytes:null,actual_stack:null,SOURCE:null,model:null,cold:null,native:null,Owner:null,original196:null}};
}