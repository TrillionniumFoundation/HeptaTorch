function inspectModule(raw,H){
 const need=(v,m)=>{if(!v)throw Error(m)};
 const declarations=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z0-9_]*)\))\n/gm)];
 need(declarations.length>0,"function declarations");
 const functions=[],imports=[];
 for(let fi=0;fi<declarations.length;fi++){
  const m=declarations[fi],limit=fi+1<declarations.length?declarations[fi+1].index:raw.length;
  const text=raw.slice(m.index,limit);
  if(m[5]==="external()"){need(text===m[0],"external has no extra body");imports.push({name:m[1],signature:m[0]});continue;}
  need(text.endsWith("end\n"),"complete definition "+m[1]);
  const headers=[...text.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n/gm)];
  need(headers.length>0,"blocks "+m[1]);
  need(text.slice(0,headers[0].index)===m[0],"definition header "+m[1]);
  const blocks=headers.map((b,bi)=>{
   const end=bi+1<headers.length?headers[bi+1].index:text.length-4;
   const body=text.slice(b.index,end),ops=text.slice(b.index+b[0].length,end).trimEnd().split("\n");
   need(ops.length>0,"block not empty");
   const last=ops.at(-1),edges=[];
   let t=last.match(/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/);
   if(t)edges.push({target:t[1],args:t[2]?t[2].split(","):[]});
   else if(t=last.match(/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/)){
    edges.push({target:t[2],args:t[3]?t[3].split(","):[]},{target:t[4],args:t[5]?t[5].split(","):[]});
   } else need(/^  ret\(([^)]*)\)$/.test(last),"unknown terminal "+m[1]+"."+b[1]);
   need(ops.slice(0,-1).every(s=>/^  [A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+ = /.test(s)),"nonterminal instructions "+m[1]+"."+b[1]);
   return {name:b[1],params:b[2]?b[2].split(","):[],body,offset:m.index+b.index,edges,assignments:ops.length-1,terminal:last};
  });
  const byName=new Map(blocks.map(b=>[b.name,b]));
  need(byName.size===blocks.length,"unique blocks");
  need(byName.has(m[6]),"entry resolves");
  for(const b of blocks)for(const e of b.edges){need(byName.has(e.target),"target resolves");need(e.args.length===byName.get(e.target).params.length,"edge argument arity");}
  const reached=new Set(),todo=[m[6]];
  while(todo.length){const name=todo.pop();if(reached.has(name))continue;reached.add(name);for(const e of byName.get(name).edges)todo.push(e.target);}
  const unreachable=blocks.filter(b=>!reached.has(b.name)).map(b=>({...b,incoming:blocks.filter(q=>q.edges.some(e=>e.target===b.name)).map(q=>q.name)}));
  functions.push({name:m[1],entry:m[6],signature:m[0],body:text,identity:H.identity(text),offset:m.index,blocks,reachable:blocks.filter(b=>reached.has(b.name)).map(b=>b.name),unreachable});
 }
 need(new Set(declarations.map(m=>m[1])).size===declarations.length,"unique functions");
 return {module_header:raw.slice(0,declarations[0].index),imports,functions};
}

function runCompleteCompilationCFGReview(rawByRole,H){
 const fixed=[{"role":"Original","pin":{"path":"continuation/public_backward_inputs_v1/core/module-dag-v2/after/public_backward_inputs_v1.hepta","blob_sha":"892fd467fe24a86888e09884396b1e41fbbba79a","bytes":68159,"sha256":"101bb37759f546056576b7003b1bd2d2053e00819d6c806d758d9a6e859d7543"}},{"role":"After","pin":{"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/after/public_backward_inputs_v1.hepta","blob_sha":"ad040783fb3eb86f0220010b04ec34005506af9d","bytes":68047,"sha256":"5fb4e4c789cf4cd2831b4ac401c618ce4cfcfe53ebe399bed273f37efcfcf71b"}},{"role":"Delta","pin":{"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/whole-function-delta.json","blob_sha":"f00d7a13ea2b9f5db29d09dc395020d0d8e6ce18","bytes":12080,"sha256":"728dbe42c8a3b08fc87dfa0c019bb6a58f7b86d87e53e60145f98c6198a63ed7"}},{"role":"Compiler","pin":{"repository":"TrillionniumFoundation/Hepta","commit":"f33d8da316de8fdf27b504371f1a5310997ff548","path":"tools/generate_hia_selfhost.py","blob_sha":"5a509c2592420c6fcb869be2dc41da2e1630a419","bytes":86483,"sha256":"3c31aebb1114987142c14742cd10ee3efb6967fb25b74c7d1fdb5620947466a0"}},{"role":"CapacityAdapter","pin":{"path":"tools/compiler-profile/adapt.py","blob_sha":"ba3495e19566856a91ed17949f0253e9e930246b","bytes":15968,"sha256":"5d9d0494198bc4159d81b714f0571045333fc8ac000e33fddd69bab146a3f6f3"}},{"role":"ModuleAdapter","pin":{"path":"tools/owned_modules/build_module_compiler.py","blob_sha":"97b4bc6692b163c85bdd3b723576bf05ecddfb94","bytes":13438,"sha256":"100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12"}},{"role":"ABIAdapter","pin":{"path":"tools/stack_budget/adapt.py","blob_sha":"bc582074143aa0818bbc2139f811f5d4b8409904","bytes":19026,"sha256":"34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"}},{"role":"OwnedProfile","pin":{"blob_sha":"b9d32d8cc82fd88878f24b7597edb3071d2e3de7","bytes":10820,"sha256":"79eed3cb308a1a38e8312ebdcc14bc8da4cca45a6119915f51a904bdfa792eb8","repository":"TrillionniumFoundation/HeptaTorch"}},{"role":"StackProfile","pin":{"blob_sha":"0f533b6f99a259d8234652a04a6dce301360fd78","bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3","repository":"TrillionniumFoundation/HeptaTorch"}}];
 let checks=0; const need=(condition,label)=>{checks++;if(!condition)throw Error(label)};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 for(const f of fixed){const raw=rawByRole[f.role];need(typeof raw==="string","complete text "+f.role);const id=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(id[k]===f.pin[k],"fixed "+f.role+" "+k);}
 const before=inspectModule(rawByRole.Original,H),after=inspectModule(rawByRole.After,H),delta=JSON.parse(rawByRole.Delta);
 need(before.module_header===after.module_header,"header and exports");
 need(same(before.imports,after.imports),"complete external declarations");
 need(before.functions.length===after.functions.length,"same function count");
 const changed=[],unchanged=[];
 for(let i=0;i<before.functions.length;i++){
  const b=before.functions[i],a=after.functions[i];
  need(b.name===a.name,"function order"); need(b.signature===a.signature,"signature");need(b.entry===a.entry,"entry");
  const d=delta.changes.find(x=>x.name===b.name);
  if(!d){need(b.body===a.body,"unmodified complete function");unchanged.push({name:b.name,identity:b.identity});continue;}
  need(b.body===d.before_body&&a.body===d.body,"complete declared function bodies");
  need(same(b.identity,d.before_identity)&&same(a.identity,d.after_identity),"complete function identities");
  need(b.unreachable.length===1&&b.unreachable[0].name==="done"&&b.unreachable[0].incoming.length===0,"unique unreachable done");
  const removed=b.unreachable[0];
  need(removed.body===d.removed_block,"exact deletion");
  need(a.unreachable.length===0,"all resulting blocks reachable");
  need(b.body.replace(removed.body,"")===a.body,"only whole dead block removed");
  const kept=b.blocks.filter(x=>x.name!==removed.name);
  need(kept.length===a.blocks.length,"reachable block count");
  for(let j=0;j<kept.length;j++){
   need(kept[j].name===a.blocks[j].name,"reachable block order");
   need(kept[j].body===a.blocks[j].body,"reachable block bytes");
   need(same(kept[j].edges,a.blocks[j].edges),"edge targets and arguments");
  }
  for(const m of removed.body.matchAll(/^  (\w+):\w+ = /gm))need(!new RegExp("\\b"+m[1]+"\\b").test(a.body),"no surviving removed SSA use");
  need(b.body.split(d.edit.old).length-1===d.edit.count,"forward unique anchor");
  need(a.body.split(d.edit.new).length-1===d.edit.count,"inverse unique anchor");
  need(b.body.replace(d.edit.old,d.edit.new)===a.body,"function forward");
  need(a.body.replace(d.edit.new,d.edit.old)===b.body,"function inverse");
  const calls=s=>[...s.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]);
  need(same(calls(b.body),calls(a.body)),"same call order");
  changed.push({name:b.name,before:b.identity,after:a.identity,entry:b.entry,signature:b.signature,
    deleted:{...H.identity(removed.body),body:removed.body,incoming:removed.incoming},
    before_blocks:b.blocks.length,after_blocks:a.blocks.length,
    reachable_block_order:a.blocks.map(x=>x.name),calls:calls(a.body)});
 }
 need(changed.length===2,"exactly two changed functions");
 let forward=rawByRole.Original;
 for(const d of delta.changes){need(forward.split(d.before_body).length-1===1,"whole forward occurrence");forward=forward.replace(d.before_body,d.body);}
 need(forward===rawByRole.After,"whole module forward");
 let inverse=rawByRole.After;
 for(const d of [...delta.changes].reverse()){need(inverse.split(d.body).length-1===1,"whole inverse occurrence");inverse=inverse.replace(d.body,d.before_body);}
 need(inverse===rawByRole.Original,"whole module inverse");
 need(H.identity(rawByRole.Original).bytes-H.identity(rawByRole.After).bytes===112,"exact 112-byte deletion");
 const anchors=[{"role":"Compiler","body":"    while i < count:\n        if get(w, BBASE + (start + i) * BSTRIDE + 24) != 1:\n            return fail(w, 43)\n        i = i + 1\n    return 0\n","byte_offset":28679,"identity":{"blob_sha":"57f1b5c6606c683a2e168db446af47ebc7e6e386","bytes":143,"sha256":"8ae0e07dd826676c33c12a0f7161b0a439d75463591c50381d578746e3edc0ec"}},{"role":"Compiler","body":"    if get(w, 48) == 0:\n        put(w, fb + 16, get(w, 96))\n        if get(w, 40) == 0 and get(w, 432) == 0:\n            check_graph(s, o, w)\n    return 0\n","byte_offset":8729,"identity":{"blob_sha":"0490af935f928ecad30051540ff6cfcd92b7c514","bytes":155,"sha256":"8044b0524e8c5bc94d8aed4e8659acd3986b0bf054011100ca47a9d2dfb4c6ae"}},{"role":"ModuleAdapter","body":"change(needle,needle.replace('    return 0\\n','    if get(w, 48) > 0:\\n        put(w, fb + 280, get(w, 56) - get(w, fb))\\n    return 0\\n'))","byte_offset":8134,"identity":{"blob_sha":"d257478891ccdace8857c071dd58439a8c11ea29","bytes":139,"sha256":"b0c87250ac9003c51b94af352f16d6a6b546b59b1d17dafee6b458ddcd0b6378"}},{"role":"ABIAdapter","body":"    if node.name not in ('exports_finish', 'module_interface'):\n        before = ast.dump(node, include_attributes=False)\n        after = ast.dump(ast.parse(function_source(source, node.name)).body[0], include_attributes=False)\n        assert before == after, node.name","byte_offset":8009,"identity":{"blob_sha":"9f57f9db21ac7735c79f580cce98437dd2e6ac8d","bytes":269,"sha256":"b4f79690d4893c260d3ae098d692b2db2b784fa65371f981a80672668e4a011b"}}];
 for(const x of anchors){const raw=rawByRole[x.role];need(raw.split(x.body).length-1===1,"unique compiler source anchor");need(raw.indexOf(x.body)===x.byte_offset,"exact compiler source offset");need(same(H.identity(x.body),x.identity),"compiler anchor whole identity");}
 const counts=x=>({functions:x.functions.length,external_declarations:x.imports.length,blocks:x.functions.reduce((n,f)=>n+f.blocks.length,0),assignments:x.functions.reduce((n,f)=>n+f.blocks.reduce((m,b)=>m+b.assignments,0),0),edges:x.functions.reduce((n,f)=>n+f.blocks.reduce((m,b)=>m+b.edges.length,0),0),unreachable:x.functions.reduce((n,f)=>n+f.unreachable.length,0)});
 return {schema:"heptatorch.public-backward-inputs.peer-cfg.v1",status:"PASS_STATIC_CFG_AND_EXACT_DELETION_REVIEW",
   static_assertions:checks,complete_input_count:fixed.length,complete_input_bytes:fixed.reduce((n,f)=>n+f.pin.bytes,0),
   before:counts(before),after:counts(after),changed,unchanged,
   compiler_gate:{original_generator:fixed.find(x=>x.role==="Compiler").pin,unreachable_flag:0,required_flag:1,rejection_code:43,adapters_source_review_only:true},
   actual_CPython:false,actual_native_compiler:false,actual_HIA_execution:false,protocol_or_memory_safety_tests_added:false};
}
