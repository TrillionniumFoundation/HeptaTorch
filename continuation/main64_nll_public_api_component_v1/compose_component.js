function composeNllPublicApi(H, L, bodies) {
  "use strict";
  let checks = 0;
  const require = (ok, label) => { checks++; if (!ok) throw new Error("NLL component: " + label); };
  const same = (a,b,label) => require(JSON.stringify(a) === JSON.stringify(b), label);
  const identity = raw => H.identity(raw);
  const pin3 = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const source = key => {
    const p = L.source_pins[key], raw = bodies[key];
    require(p && typeof raw === "string", "complete fixed source " + key);
    same(identity(raw), pin3(p), "three identities " + key);
    return raw;
  };
  require(L.schema === "heptatorch.nll-public-api-component.source-locators.v1", "locator schema");
  const P = L.namespace;
  require(P === "continuation/main64_nll_public_api_component_v1/", "independent component namespace");
  const raw = Object.fromEntries(Object.keys(L.source_pins).map(k => [k,source(k)]));
  const I = JSON.parse(raw["SUA:Acceptance:source4400Input"]);
  const G = JSON.parse(raw["SUA:NLL:graph"]);
  const manifest = JSON.parse(raw["SUA:NLL:manifest"]);
  const limits = I.original14_limits;
  require(Object.keys(limits).length === 14 && limits.functions === 256 && limits.objects === 64, "all fourteen unchanged limits");
  require(G.node_count === 8146 && G.edge_count === 27464 && G.unit_order.length === 64, "fixed 4400 graph census");
  const sourcePaths = Object.keys(I.source82).filter(p=>p.startsWith("tools/current_runtime/source/units/"));
  require(sourcePaths.length === 64 && Object.keys(I.client14).length === 14, "64 physical units and 14 clients");
  const count = (s,t) => s.split(t).length - 1;
  const replace = (s,a,b,label) => {
    require(a.length > 0 && count(s,a) === 1, label + " unique complete preimage");
    const out = s.replace(a,b);
    require(count(out,b) === 1 && out.replace(b,a) === s, label + " full inverse");
    return out;
  };
  const tokens = s => s ? s.split(",") : [];
  const paramTypes = s => tokens(s).map(t=>t.slice(t.lastIndexOf(":")+1));
  const abi = h => [paramTypes(h.params),tokens(h.results),tokens(h.effects)];
  const headerRx = /^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z_0-9]*)\))\n/gm;
  function functions(s) {
    const out = [], seen = new Set();
    for (const m of s.matchAll(headerRx)) {
      const imported = m[5] === "external()";
      let end = m.index + m[0].length;
      if (!imported) { end = s.indexOf("\nend\n", end); require(end >= 0, "complete function end " + m[1]); end += 5; }
      require(!seen.has(m[1]), "unique signature " + m[1]); seen.add(m[1]);
      out.push({name:m[1],header:m[0],params:m[2],results:m[3],effects:m[4],entry:m[6]||null,imported,body:s.slice(m.index,end),offset:m.index});
    }
    require(out.length === (s.match(/^fn /gm)||[]).length, "all function headers parsed");
    return out;
  }
  function blocks(s) {
    const out = {}, order=[];
    for (const m of s.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)\n[\s\S]*?(?=^block |^end\n)/gm)) {
      require(!Object.hasOwn(out,m[1]), "unique block " + m[1]);
      out[m[1]]=m[0]; order.push(m[1]);
    }
    require(order.length === (s.match(/^block /gm)||[]).length, "all block headers parsed");
    return {byName:out,order};
  }
  const calls = s => [...s.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
  function parseUnit(s, name) {
    require(s.startsWith("hia-asm.v1 hepta.hia.program.v8 " + name + "\n"), "whole unit header " + name);
    const all=functions(s), byName=Object.fromEntries(all.map(f=>[f.name,f]));
    const ex=/^exports\(([^\n]*)\)\n/m.exec(s);
    require(ex && count(s,ex[0])===1, "single exports " + name);
    const exports=tokens(ex[1]);
    same(exports.length,new Set(exports).size,"unique exports " + name);
    const defs=all.filter(f=>!f.imported), imports=all.filter(f=>f.imported);
    require(exports.every(n=>byName[n]&&!byName[n].imported), "exports have actual definitions " + name);
    require(exports.length===defs.length && defs.every(f=>exports.includes(f.name)), "whole export coverage " + name);
    const byteCount=identity(s).bytes;
    require(byteCount<=limits.source_bytes && all.length<=limits.functions, "original source/signature limits " + name);
    const census={bytes:byteCount,definitions:defs.length,imports:imports.length,signatures:all.length,blocks:(s.match(/^block /gm)||[]).length,instructions:count(s," = "),external_call_sites:0,max_block_parameters:0,max_function_blocks:0};
    require(census.blocks<=limits.blocks && census.instructions<=limits.instructions, "original block/assignment limits " + name);
    for (const f of all) {
      require(tokens(f.params).length<=limits.parameters && tokens(f.results).length<=limits.results, "original function ABI limits " + f.name);
      if (f.imported) continue;
      const bs=blocks(f.body);
      require(bs.order.length>0 && bs.order.length<=limits.blocks_per_function, "original function block limit " + f.name);
      census.max_function_blocks=Math.max(census.max_function_blocks,bs.order.length);
      for(const block of Object.values(bs.byName)){
        const params=/^block [^(]+\(([^)]*)\)/.exec(block)[1];
        const n=tokens(params).length;
        require(n<=limits.parameters, "original block parameter limit " + f.name);
        census.max_block_parameters=Math.max(census.max_block_parameters,n);
      }
      const cs=calls(f.body);
      require(cs.length===count(f.body," = call("), "all direct calls decoded " + f.name);
      for(const n of cs){require(!!byName[n],"declared callee " + f.name + " -> " + n); if(byName[n].imported)census.external_call_sites++;}
    }
    return {name,raw:s,all,byName,defs,imports,exports,exportsLine:ex[0],census};
  }
  function oneFn(s,name) {
    const list=functions(s), item=list.find(x=>x.name===name&&!x.imported);
    require(item && list.length===1 && item.body===s, "one complete definition " + name);
    return item;
  }
  const unitKeys={scan3920v1_15:"SUA:NLL:scan3920v1_15",layernorm_interface_r46_v1:"SUA:NLL:layernorm_interface_r46_v1",scan3920v1_27:"SUA:NLL:scan3920v1_27"};
  const beforeUnits=Object.fromEntries(Object.entries(unitKeys).map(([n,k])=>[n,parseUnit(raw[k],n)]));
  for(const [n,k] of Object.entries(unitKeys)) same(identity(raw[k]),I.source82["tools/current_runtime/source/units/"+n+".hepta"],"actual current4400 whole unit " + n);
  const oldNames=["classnll3410_backward_check","layernorm_dispatch_saved_failure_r46_v1","publicinspect_typed_body_v1"];
  const unitFor={classnll3410_backward_check:"scan3920v1_15",layernorm_dispatch_saved_failure_r46_v1:"layernorm_interface_r46_v1",publicinspect_typed_body_v1:"scan3920v1_27"};
  const helpers=["nll_saved_failure_owner32_r46_v1","nll_saved_metadata32_r46_v1","nll_saved_weight_metadata32_r46_v1"];
  const donorBefore={}, donorAfter={}, current={}, changed={};
  for(const n of oldNames) {
    donorBefore[n]=source("SUA:NLL:main:nll/"+n+".before.hepta");
    donorAfter[n]=source("SUA:NLL:main:nll/"+n+".after.hepta");
    current[n]=beforeUnits[unitFor[n]].byName[n].body;
    same(identity(current[n]),L.current_functions[n],"fixed current function " + n);
    same(abi(oneFn(donorBefore[n],n)),abi(oneFn(donorAfter[n],n)),"donor unchanged function ABI " + n);
    same(abi(oneFn(current[n],n)),abi(oneFn(donorBefore[n],n)),"current ABI " + n);
  }
  for(const n of oldNames.slice(0,2)){
    require(current[n]===donorBefore[n],"whole donor preimage matches " + n);
    changed[n]=donorAfter[n];
  }
  const pn="publicinspect_typed_body_v1", pb=blocks(donorBefore[pn]), pa=blocks(donorAfter[pn]), pc=blocks(current[pn]);
  same(pb.order,pc.order,"publicinspect current and donor block order");
  same(pb.order.filter(n=>pb.byName[n]!==pc.byName[n]),["gradfn_metadata_read","gradfn_classify"],"two existing independent publicinspect blocks");
  same(pb.order.filter(n=>pb.byName[n]!==pa.byName[n]),["gradfn_metadata_validate"],"donor changes only validation branch block");
  const newBlocks=pa.order.filter(n=>!Object.hasOwn(pb.byName,n));
  same(newBlocks,["gradfn_nll_gate_r46","gradfn_nll_parent_r46","gradfn_nll_class_r46"],"three exact donor gradfn blocks");
  same(pa.order.filter(n=>Object.hasOwn(pb.byName,n)),pb.order,"donor old block order retained");
  require(pc.byName.gradfn_metadata_validate===pb.byName.gradfn_metadata_validate,"exact current splice preimage");
  const addedText=newBlocks.map(n=>pa.byName[n]).join("");
  require(donorBefore[pn].replace(pb.byName.gradfn_metadata_validate,pa.byName.gradfn_metadata_validate).replace(/\nend\n$/,"\n"+addedText+"end\n")===donorAfter[pn],"full donor region-only forward");
  changed[pn]=replace(current[pn],pc.byName.gradfn_metadata_validate,pa.byName.gradfn_metadata_validate,"current publicinspect block splice").replace(/\nend\n$/,"\n"+addedText+"end\n");
  let inversePI=changed[pn];
  require(inversePI.endsWith(addedText+"end\n"),"appended original NLL blocks at end");
  inversePI=inversePI.slice(0,-("end\n".length+addedText.length))+"end\n";
  inversePI=replace(inversePI,pa.byName.gradfn_metadata_validate,pc.byName.gradfn_metadata_validate,"publicinspect inverse validation");
  require(inversePI===current[pn],"complete current publicinspect inverse");
  const mergedPI=blocks(changed[pn]);
  for(const n of pc.order) if(n!=="gradfn_metadata_validate") require(mergedPI.byName[n]===pc.byName[n],"retain complete current publicinspect block " + n);
  const newFns=Object.fromEntries(helpers.map(n=>[n,source("SUA:NLL:main:nll/"+n+".new.hepta")]));
  for(const n of helpers){oneFn(newFns[n],n);require(!Object.values(G.nodes).some(v=>v[0]===n),"new helper globally absent from current definitions/imports " + n);}
  const addedImports=["normalization_cast_guard_reference_counts_r46_v1","to_view_base_node","tversion","private_hold"];
  const owners={normalization_cast_guard_reference_counts_r46_v1:"normalization_cast_low_r46_v1",to_view_base_node:"scan3920v1_01",tversion:"scan3920v1_01",private_hold:"scan3920v1_00"};
  const importSources={normalization_cast_guard_reference_counts_r46_v1:"SUA:NLL:normalization_cast_low_r46_v1",to_view_base_node:"SUA:NLL:scan3920v1_27",tversion:"SUA:NLL:unit19",private_hold:"SUA:NLL:scan3920v1_15"};
  const newHeaders={};
  for(const n of addedImports){
    const list=functions(raw[importSources[n]]), matches=list.filter(f=>f.name===n);
    require(matches.length===1, "one exact ABI carrier " + n);
    newHeaders[n]=matches[0].header.replace(/entry\([^)]*\)\n$/,"external()\n");
    require(newHeaders[n].endsWith("external()\n"),"derive external header from actual current ABI " + n);
    require(!beforeUnits.layernorm_interface_r46_v1.byName[n],"new import not already present " + n);
    const oi=G.unit_order.indexOf(owners[n]);
    require(Object.entries(G.nodes).some(([id,v])=>id.startsWith(oi+":")&&!v[1]&&v[0]===n),"current full graph actual owner " + n);
  }
  const afterText={};
  for(const n of oldNames){const u=unitFor[n];afterText[u]=replace(beforeUnits[u].raw,current[n],changed[n],"complete function substitution " + n);}
  const layer=beforeUnits.layernorm_interface_r46_v1;
  const exportAfter="exports("+layer.exports.concat(helpers).join(",")+")\n";
  afterText[layer.name]=replace(afterText[layer.name],layer.exportsLine,exportAfter,"append exact helper exports");
  const importAnchor=layer.defs[0].header;
  afterText[layer.name]=replace(afterText[layer.name],importAnchor,addedImports.map(n=>newHeaders[n]).join("")+importAnchor,"append four exact imports before first definition");
  const helperSuffix=helpers.map(n=>newFns[n]).join("");
  afterText[layer.name]+=helperSuffix;
  const afterUnits=Object.fromEntries(Object.entries(afterText).map(([n,s])=>[n,parseUnit(s,n)]));
  const inverses={};
  for(const [n,b] of Object.entries(beforeUnits)){
    const a=afterUnits[n];
    same(a.exports.filter(x=>!helpers.includes(x)),b.exports,"preserve full old export order " + n);
    same(a.imports.filter(x=>!addedImports.includes(x.name)||b.byName[x.name]).map(x=>x.header),b.imports.map(x=>x.header),"old whole import declarations retained " + n);
    for(const f of b.defs){
      require(a.byName[f.name].header===f.header,"preserve exact original function header " + n+"/"+f.name);
      if(!oldNames.includes(f.name))require(a.byName[f.name].body===f.body,"preserve unrelated complete function " + n+"/"+f.name);
    }
    let inv=a.raw;
    if(n===layer.name){
      require(inv.endsWith(helperSuffix),"whole helper suffix in layernorm unit");
      inv=inv.slice(0,-helperSuffix.length);
      inv=replace(inv,addedImports.map(x=>newHeaders[x]).join("")+importAnchor,importAnchor,"remove exact four import declarations");
      inv=replace(inv,exportAfter,layer.exportsLine,"restore complete exports line");
    }
    for(const fn of oldNames.filter(x=>unitFor[x]===n))inv=replace(inv,changed[fn],current[fn],"inverse complete function " + fn);
    require(inv===b.raw,"full unit byte inverse " + n); inverses[n]=identity(inv);
  }
  // Check explicit call ABI and block-edge arity/types for only the six changed/new functions.
  const functionChecks=[];
  for(const n of oldNames.concat(helpers)){
    const unit=afterUnits[unitFor[n]||layer.name], f=unit.byName[n], bs=blocks(f.body), blockMap={};
    for(const bname of bs.order){
      const first=bs.byName[bname].slice(0,bs.byName[bname].indexOf("\n"));
      blockMap[bname]=tokens(/^block [^(]+\(([^)]*)\)$/.exec(first)[1]);
    }
    same(blockMap[f.entry].map(x=>x.split(":")[1]),paramTypes(f.params),"entry ABI types " + n);
    let checkedCalls=0,checkedEdges=0;
    for(const bname of bs.order){
      const env=new Map(blockMap[bname].map(x=>x.split(":")));
      const valueType=x=>{require(env.has(x),"explicit local SSA operand "+n+"/"+bname+"/"+x);return env.get(x);};
      const edge=(target,args)=>{
        require(Object.hasOwn(blockMap,target),"actual edge target "+n+" -> "+target);
        same(tokens(args).map(valueType),blockMap[target].map(x=>x.split(":")[1]),"explicit edge argument types "+n+"/"+bname+" -> "+target);checkedEdges++;
      };
      for(const line of bs.byName[bname].split("\n").slice(1).filter(Boolean)){
        let m=/^  ([A-Za-z_0-9:,]+) = call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(line);
        if(m){const callee=unit.byName[m[3]];require(!!callee,"exact call declaration "+m[3]);same(tokens(m[2]).map(valueType),paramTypes(callee.params),"call parameter ABI "+n+" -> "+m[3]);same(paramTypes(m[1]),tokens(callee.results),"call result ABI "+n+" -> "+m[3]);checkedCalls++;}
        const assign=/^  ([A-Za-z_0-9:,]+) = /.exec(line);
        if(assign)for(const entry of tokens(assign[1])){const kv=entry.split(":");require(kv.length===2&&!env.has(kv[0]),"single block SSA definition "+n+"/"+kv[0]);env.set(kv[0],kv[1]);}
        m=/^  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line); if(m)edge(m[1],m[2]);
        m=/^  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line); if(m){require(valueType(m[1])==="bool","branch bool "+n);edge(m[2],m[3]);edge(m[4],m[5]);}
        m=/^  ret\(([^)]*)\)$/.exec(line);if(m)same(tokens(m[1]).map(valueType),tokens(f.results),"return ABI "+n+"/"+bname);
      }
    }
    require(checkedCalls===calls(f.body).length,"complete call ABI coverage "+n);
    functionChecks.push({name:n,unit:unit.name,before:current[n]?identity(current[n]):null,after:identity(f.body),abi:abi(f),blocks:bs.order.length,assignments:count(f.body," = "),calls:checkedCalls,edges:checkedEdges,callees:[...new Set(calls(f.body))]});
  }
  // Metadata-only whole unpruned callgraph overlay. All unchanged nodes/edges are carried by exact identities.
  const byId=G.nodes, qById={}, oldGraph={}, ownersByName={};
  for(const [id,v] of Object.entries(byId)){
    const ui=Number(id.split(":")[0]), q=G.unit_order[ui]+"::"+v[0];
    require(!Object.hasOwn(oldGraph,q),"unique qualified graph signature "+q);
    qById[id]=q;
    oldGraph[q]={unit:G.unit_order[ui],name:v[0],imported:v[1],targets:[]};
    if(!v[1]){(ownersByName[v[0]]||(ownersByName[v[0]]=[])).push(q);}
  }
  for(const [id,v] of Object.entries(byId)){
    require(v[2].every(t=>qById[t]),"complete original graph target "+id);
    oldGraph[qById[id]].targets=v[2].map(t=>qById[t]);
  }
  require(Object.keys(oldGraph).length===G.node_count,"all current graph nodes");
  require(Object.values(oldGraph).reduce((s,n)=>s+n.targets.length,0)===G.edge_count,"all current graph edges");
  const graph={};
  for(const [q,n] of Object.entries(oldGraph))graph[q]={...n,targets:n.targets.slice()};
  const unique=x=>[...new Set(x)];
  const edgeTargets=(unit,f)=>unique(calls(f.body)).filter(n=>n!==f.name).map(n=>unit.name+"::"+n);
  const graphChanges=[];
  for(const [name,u] of Object.entries(beforeUnits)){
    const oldOrder=Object.entries(byId).filter(([id])=>Number(id.split(":")[0])===G.unit_order.indexOf(name)).sort((a,b)=>Number(a[0].split(":")[1])-Number(b[0].split(":")[1])).map(([,v])=>[v[0],v[1]]);
    same(oldOrder,u.all.map(f=>[f.name,f.imported]),"whole unit matches graph signature order "+name);
    for(const f of u.defs)same(unique(oldGraph[name+"::"+f.name].targets).sort(),edgeTargets(u,f).sort(),"actual full original caller graph "+name+"/"+f.name);
  }
  for(const [name,u] of Object.entries(afterUnits)){
    for(const f of u.all){
      const q=name+"::"+f.name;
      let targets;
      if(f.imported){
        if(oldGraph[q])targets=oldGraph[q].targets.slice();
        else{const owner=owners[f.name]+"::"+f.name;require(addedImports.includes(f.name)&&ownersByName[f.name]?.includes(owner),"new import exact original owner");targets=[owner];}
      } else targets=edgeTargets(u,f);
      if(!oldGraph[q]||JSON.stringify(targets.slice().sort())!==JSON.stringify(oldGraph[q].targets.slice().sort()))graphChanges.push({signature:q,imported:f.imported,before:oldGraph[q]?.targets||null,after:targets});
      graph[q]={unit:name,name:f.name,imported:f.imported,targets};
    }
  }
  const indegree={}, reverse={};
  for(const q of Object.keys(graph)){indegree[q]=0;reverse[q]=[];}
  let graphEdges=0,selfEdges=0;
  for(const [q,n] of Object.entries(graph))for(const t of n.targets){require(Object.hasOwn(graph,t),"candidate graph target "+q+" -> "+t);require(t!==q,"no direct self edge "+q);indegree[q]++;reverse[t].push(q);graphEdges++;}
  const queue=Object.keys(graph).filter(q=>indegree[q]===0).sort(), topological=[];
  for(let i=0;i<queue.length;i++){const q=queue[i];topological.push(q);for(const c of reverse[q])if(--indegree[c]===0)queue.push(c);}
  require(topological.length===Object.keys(graph).length,"complete unpruned candidate graph acyclic");
  const qToId={}, compactNodes={};
  for(let ui=0;ui<G.unit_order.length;ui++){
    const unitName=G.unit_order[ui];
    const names=afterUnits[unitName]?afterUnits[unitName].all.map(f=>f.name):Object.entries(byId).filter(([id])=>Number(id.split(":")[0])===ui).sort((a,b)=>Number(a[0].split(":")[1])-Number(b[0].split(":")[1])).map(([,v])=>v[0]);
    names.forEach((name,si)=>{qToId[unitName+"::"+name]=ui+":"+si;});
  }
  for(const [q,n]of Object.entries(graph))compactNodes[qToId[q]]=[n.name,n.imported,n.targets.map(t=>qToId[t])];
  const graphArtifact={schema:"heptatorch.nll-public-api-component.call-graph-after.v1",parent:L.source_pins["SUA:NLL:graph"],basis:"Complete original metadata graph plus actual changed units; qualified names remapped to exact new signature order. No mode pruning.",unit_order:G.unit_order,node_count:Object.keys(graph).length,edge_count:graphEdges,node_value_fields:["name","imported","targets"],nodes:compactNodes,complete_acyclic_topological_resolution:topological.map(q=>qToId[q]),compiled_frames_or_stack_bytes_supplied:false,original_physical_object_inspect_and_longest_required:true};
  function diffHunks(s){
    const list=[];let h=null;
    for(const line of s.split("\n")){
      if(line.startsWith("@@")){h={before:"",after:"",added:"",removed:""};list.push(h);continue;}
      if(!h)continue;
      if(line.startsWith(" ")){h.before+=line.slice(1)+"\n";h.after+=line.slice(1)+"\n";}
      else if(line.startsWith("+")){h.after+=line.slice(1)+"\n";h.added+=line.slice(1)+"\n";}
      else if(line.startsWith("-")){h.before+=line.slice(1)+"\n";h.removed+=line.slice(1)+"\n";}
      else require(line===""||line.startsWith("\\"),"supported exact unified diff line");
    }
    return list;
  }
  function pythonDefinitions(raw) {
    const rows=raw.split("\n"), offsets=[]; let at=0;for(const line of rows){offsets.push(at);at+=line.length+1;}
    const stack=[], seen={}, defs=[], classes=[];
    for(let i=0;i<rows.length;i++){
      const m=/^( *)(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)\b/.exec(rows[i]);
      if(!m)continue;
      const indent=m[1].length,kind=m[3],name=m[4];
      while(stack.length&&stack[stack.length-1].indent>=indent)stack.pop();
      const qual=stack.map(x=>x.name).concat(name).join(".");
      const occurrence=(seen[kind+":"+qual]||0);seen[kind+":"+qual]=occurrence+1;
      if(kind==="class")classes.push({key:qual+"#"+occurrence,header:rows[i]});
      else{
        let end=rows.length;
        for(let j=i+1;j<rows.length;j++){
          const line=rows[j];if(!line.trim())continue;
          const spaces=/^ */.exec(line)[0].length;
          if(spaces<=indent){end=j;break;}
        }
        const body=raw.slice(offsets[i],end===rows.length?raw.length:offsets[end]).replace(/\n+$/,"\n");
        defs.push({key:qual+"#"+occurrence,name,raw:body,line:i+1});
      }
      stack.push({indent,name,kind});
    }
    return {defs,classes};
  }
  function clientCoverage(before,after,file){
    const b=pythonDefinitions(before),a=pythonDefinitions(after),am=new Map(a.defs.map(x=>[x.key,x]));
    const records=[],changed=[];
    for(const f of b.defs){
      const n=am.get(f.key);if(!n)throw new Error("NLL retained current Python definition missing: "+file+"/"+f.key);
      const unchanged=f.raw===n.raw;
      if(!unchanged)changed.push(f.name);
      records.push({key:f.key,before:identity(f.raw),after:identity(n.raw),whole_body_unchanged:unchanged});
    }
    const expected=file==="_tensor.py"?["_saved_failure_message","backward"]:[];
    if(JSON.stringify(changed.slice().sort())!==JSON.stringify(expected.slice().sort()))throw new Error("NLL unexpected changed current Python definition: "+file+"/"+changed.join(","));
    const ac=new Map(a.classes.map(x=>[x.key,x.header]));
    for(const c of b.classes)if(ac.get(c.key)!==c.header)throw new Error("NLL changed old class header: "+file+"/"+c.key);
    return {extraction:"Lexical complete def bodies through next nonblank peer-or-outer indentation; whole-file forward/inverse separately exact. No Python AST/compiler invocation.",original_definitions:records,original_class_headers:b.classes,original_class_headers_unchanged:true,unchanged_original_definition_count:records.filter(x=>x.whole_body_unchanged).length,changed_original_definition_names:changed,added_definitions:a.defs.filter(x=>!b.defs.some(y=>y.key===x.key)).map(x=>({key:x.key,identity:identity(x.raw)})),source_checks:records.length+b.classes.length};
  }
  const clientBefore={"_functional.py":raw["SUA:Acceptance:functional4400"],"_tensor.py":raw["SUA:NLL:tensor"],"nn.py":raw["SUA:Acceptance:nn4400"]};
  const clientAfter={},clientDeltas=[];
  for(const n of Object.keys(clientBefore)){
    const base=clientBefore[n], pin=I.client14["heptatorch/"+n];
    same(identity(base),pin,"actual fixed whole client "+n);
    const hunks=diffHunks(source("SUA:NLL:main:client/"+n+".diff"));
    let a=base, operations=[];
    if(n!=="_tensor.py"){
      require(hunks.length===1&&hunks[0].removed==="","donor whole append only "+n);
      const added=hunks[0].added;
      require(base.endsWith("\n")&&!base.includes(n==="nn.py"?"class NLLLoss(":"def nll_loss("),"append new API absent "+n);
      a=base+added;operations.push({kind:"append-original-donor-body-to-current-EOF",before:"",after:added});
      require(a.slice(0,-added.length)===base,"complete current-prefix inverse "+n);
    }else{
      require(hunks.length===4&&hunks[3].removed==="","exact four tensor donor hunks");
      for(let j=0;j<3;j++){a=replace(a,hunks[j].before,hunks[j].after,"tensor original hunk "+j);operations.push({kind:"unique-complete-literal",before:hunks[j].before,after:hunks[j].after});}
      require(!/\bclass (NllLossBackward0|NllLoss2DBackward0|ViewBackward0)\(/.test(base),"new native grad classes absent");
      for(const k of [41,42,43])require(!base.includes("_GRAD_NODE_TYPES["+k+"]"),"new native class slot absent "+k);
      for(const k of [39,40])require(base.includes("_GRAD_NODE_TYPES["+k+"]"),"preserve current native class slot "+k);
      a+=hunks[3].added;operations.push({kind:"append-original-donor-body-to-current-EOF",before:"",after:hunks[3].added});
      let inv=a.slice(0,-hunks[3].added.length);
      for(let j=2;j>=0;j--)inv=replace(inv,hunks[j].after,hunks[j].before,"tensor inverse hunk "+j);
      require(inv===base,"complete current tensor inverse");
    }
    clientAfter[n]=a;
    clientDeltas.push({path:"heptatorch/"+n,before:identity(base),after:identity(a),operations,whole_method_coverage:clientCoverage(base,a,n)});
  }
  // Preserve current session/native protocol and the original four/tensor command argument framing.
  require(clientAfter["_functional.py"].includes("63270, 1 if weight is None else 2, ih, th, reduction_code,\n                ignored & ((1 << 64) - 1), wh, 0"),"original eight-word native command call");
  require(clientAfter["nn.py"].includes('self.register_buffer("weight", weight)'),"original registered weight buffer");
  const clientMap={...I.client14};
  for(const [name,s]of Object.entries(clientAfter))clientMap["heptatorch/"+name]=identity(s);
  require(Object.keys(clientMap).length===14,"unchanged fourteen-file client population");
  for(const [p,v]of Object.entries(I.client14))if(!Object.keys(clientBefore).some(n=>p==="heptatorch/"+n))same(clientMap[p],v,"full unchanged client "+p);
  const beforeCounts={functions:4400,blocks:44503,instructions:207236,units:64,external_calls:24044};
  const delta={functions:0,blocks:0,instructions:0,external_calls:0};
  const unitRecords=[];
  for(const n of Object.keys(beforeUnits)){
    const b=beforeUnits[n],a=afterUnits[n];
    delta.functions+=a.census.definitions-b.census.definitions;delta.blocks+=a.census.blocks-b.census.blocks;delta.instructions+=a.census.instructions-b.census.instructions;delta.external_calls+=a.census.external_call_sites-b.census.external_call_sites;
    unitRecords.push({name:n,before:identity(b.raw),after:identity(a.raw),before_census:b.census,after_census:a.census,unchanged_original_definitions:b.defs.filter(f=>!oldNames.includes(f.name)).map(f=>({name:f.name,identity:identity(f.body)})),full_inverse:inverses[n]});
  }
  const counts={...beforeCounts};
  for(const k of Object.keys(delta))counts[k]+=delta[k];
  const sourceMap={...I.source82}, invalidatedLogical=["tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","CLIENT_INPUTS.json"];
  for(const [n,s]of Object.entries(afterText))sourceMap["tools/current_runtime/source/units/"+n+".hepta"]=identity(s);
  for(const [n,s]of Object.entries(clientAfter))sourceMap["client/heptatorch/"+n]=identity(s);
  for(const p of invalidatedLogical)sourceMap[p]=null;
  const artifacts={};
  const emit=(path,s)=>{require(!Object.hasOwn(artifacts,path),"unique output path "+path);artifacts[P+path]=s;};
  for(const n of oldNames){emit("before/functions/"+n+".hepta",current[n]);emit("after/functions/"+n+".hepta",changed[n]);}
  for(const n of helpers)emit("after/functions/"+n+".hepta",newFns[n]);
  for(const [n,u]of Object.entries(beforeUnits)){emit("before/units/"+n+".hepta",u.raw);emit("after/units/"+n+".hepta",afterText[n]);}
  for(const [n,s]of Object.entries(clientBefore)){emit("before/client/heptatorch/"+n,s);emit("after/client/heptatorch/"+n,clientAfter[n]);}
  const encode=v=>JSON.stringify(v,null,2)+"\n";
  emit("candidate-call-graph-overlay.json",JSON.stringify(graphArtifact)+"\n");
  const derivation={
    schema:"heptatorch.nll-public-api-component.complete-derivation.v1",
    status:"SOURCE_COMPONENT_WITH_PENDING_FULL_SOURCE_AND_NATIVE_QUALIFICATION",
    fixed_current_source_input:L.source_pins["SUA:Acceptance:source4400Input"],
    fixed_original_donor_main:L.fixed_main_donor, original_sources:L.source_pins,
    original_fourteen_limits:limits, original_case_population_changed:false,
    old_native_function_count:3,new_native_helpers:helpers,changed_physical_units:unitRecords,
    native_functions:functionChecks, import_additions:addedImports.map(n=>({name:n,owner:owners[n],exact_header:newHeaders[n],abi_source:L.source_pins[importSources[n]]})),
    publicinspect:{donor_before:identity(donorBefore[pn]),donor_after:identity(donorAfter[pn]),current_before:identity(current[pn]),candidate:identity(changed[pn]),whole_donor_after_used:false,complete_changed_region:"gradfn_metadata_validate",added_blocks:newBlocks,preserved_current_divergent_blocks:["gradfn_metadata_read","gradfn_classify"].map(n=>({name:n,current:identity(pc.byName[n]),donor_before:identity(pb.byName[n]),unchanged_candidate:identity(mergedPI.byName[n])})),before_region:pc.byName.gradfn_metadata_validate,after_region:pa.byName.gradfn_metadata_validate,added_complete_regions:addedText,inverse_equals_current_whole:true},
    clients:clientDeltas,complete_client14_after:clientMap,
    unchanged_client_paths:Object.keys(I.client14).filter(p=>!Object.keys(clientBefore).some(n=>p==="heptatorch/"+n)),
    unchanged_unit_paths:sourcePaths.filter(p=>!Object.keys(beforeUnits).some(n=>p.endsWith("/"+n+".hepta"))),
    six_forward_bodies_unchanged:true, source_projection_partial:sourceMap,
    full_source_invalidated_and_not_reconstructed:invalidatedLogical,
    counts:{before:beforeCounts,delta,projected_after:counts,basis:"Fixed original complete source census plus exact lexical deltas of three whole units; no aggregate or compiler invocation."},
    graph:{before_nodes:G.node_count,before_edges:G.edge_count,after_nodes:Object.keys(graph).length,after_edges:graphEdges,complete_unpruned_qualified_overlay:identity(JSON.stringify(graphArtifact)+"\n"),changed_nodes:graphChanges,acyclic:true,physical_frame_stack_inspect_pending:true},
    unresolved:{complete_aggregate_and_manifest:true,client_inputs_manifest:true,source_producer_full_physical_gates:true,object_equality_domain_recompute:true,typed_and_effect_execution:true,two_cold_native_build:true,original_NLL_cases_on_candidate:true,public_python_import_and_runtime:true,physical_stack_frames:true,image_capacity:true},
    qualification:{executed_python:false,executed_hia:false,old_closed_entry_called:false,actual_workflow_changed:false,old_252_of_252_transferred:false,full_acceptance_changed:false},
    source_checks:checks
  };
  emit("complete-component-derivation.json",encode(derivation));
  return {artifacts,derivation,checks,counts,unit_census:unitRecords.map(u=>({name:u.name,before:u.before_census,after:u.after_census})),graph_census:derivation.graph};
}
