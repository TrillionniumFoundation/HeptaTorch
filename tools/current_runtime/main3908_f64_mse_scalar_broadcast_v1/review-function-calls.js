function reviewScalarBroadcastCalls(I) {
  const audit=function auditMSECalls(units,component,compiler){
const checks=[],failures=[],proofs=[],need=(ok,label,detail)=>{checks.push({label,pass:!!ok});if(!ok)failures.push({label,detail});};
const selected=new Set([...component.replacements.map(x=>x.name),...component.additions.map(x=>x.name)]);
for(const U of units)for(const f of U.functions)if(!f.external&&/^mse_f64/.test(f.name))selected.add(f.name);
need(compiler.includes('if resource_type(variable(w, other)) == 1 and get(w, CAPBASE + v * 24) == get(w, CAPBASE + other * 24):\n                    if variable(w, v) >= 7 or variable(w, other) >= 7:\n                        return fail(w, 62)'),"fixed compiler duplicate-root rejection");
need(compiler.includes('if n != get(w, fb + 24) or t != get(w, fb + 32):\n                    fail(w, 24)')&&compiler.includes('if typ != get(w, fb + 48 + i * 8):\n                        fail(w, 25)'),"fixed compiler exact count/result/argument types");
const resource=t=>["readbuf","mutbuf","buffer","chain"].includes(t);
const split=s=>s?s.split(","):[];
const params=s=>split(s).map(x=>{const [name,type]=x.split(":");return{name,type};});
let totalCalls=0,resourceCalls=0,edges=0,selectedBodies=0,borrowOperations=0;
for(const U of units){
const sigs=new Map(U.functions.map(f=>[f.name,f]));
for(const f of U.functions.filter(f=>!f.external&&selected.has(f.name))){
selectedBodies++;
const blocks=[...f.body.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end$)/gm)].map(m=>({name:m[1],params:params(m[2]),body:m[3]}));
const B=new Map(blocks.map(b=>[b.name,b]));
need(B.has(f.entry),"entry present "+f.name);
need(JSON.stringify(B.get(f.entry)?.params.map(x=>x.type))===JSON.stringify(f.args.map(x=>x.type)),"entry exact ABI "+f.name);
const types={};for(const p of f.args)types[p.name]=p.type;
for(const b of blocks)for(const p of b.params)types[p.name]=p.type;
for(const m of f.body.matchAll(/^\s+(\w+):(\w+) = /gm))types[m[1]]=m[2];
const instructions=[...f.body.matchAll(/^\s+(\w+):(\w+) = (\S+)\(([^)]*)\)/gm)];
need(instructions.every(m=>!resource(m[2])),"no new resource-producing operation "+f.name);
borrowOperations+=instructions.filter(m=>/^(borrow|buffer|chain|loan)\./.test(m[3])).length;
const edgeList=[];
for(const b of blocks)for(const line of b.body.split("\n")){
 let m;if((m=/^\s*jump (\w+)\(([^)]*)\)$/.exec(line)))edgeList.push({from:b.name,to:m[1],args:split(m[2])});
 else if((m=/^\s*branch \w+ (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line)))edgeList.push({from:b.name,to:m[1],args:split(m[2])},{from:b.name,to:m[3],args:split(m[4])});
}
edges+=edgeList.length;
for(const e of edgeList){const b=B.get(e.to);need(!!b&&JSON.stringify(e.args.map(x=>types[x]))===JSON.stringify(b.params.map(x=>x.type)),"whole block edge "+f.name+":"+e.from+"->"+e.to,e);}
const origins={};for(let i=0;i<f.args.length;i++)if(resource(f.args[i].type))origins[f.args[i].name]=new Set([i]);
const entry=B.get(f.entry);for(let i=0;i<entry.params.length;i++)if(resource(entry.params[i].type))origins[entry.params[i].name]=new Set([i]);
let changed=true,round=0;
while(changed&&round++<=blocks.length+2){changed=false;for(const e of edgeList){const target=B.get(e.to);if(!target)continue;for(let i=0;i<target.params.length;i++){const p=target.params[i];if(!resource(p.type))continue;const source=origins[e.args[i]];if(!source)continue;origins[p.name]??=new Set();for(const o of source)if(!origins[p.name].has(o)){origins[p.name].add(o);changed=true;}}}}
need(!changed,"resource-origin fixpoint "+f.name);
for(const b of blocks)for(const p of b.params)if(resource(p.type))need(origins[p.name]?.size===1,"one unchanged origin "+f.name+":"+b.name+":"+p.name,origins[p.name]?[...origins[p.name]]:null);
const callLines=f.body.split("\n").filter(l=>/= call\(/.test(l));
const matches=[...f.body.matchAll(/^\s+(\w+):(\w+) = call\(([^)]*)\) \{"function":"([^"]+)"\}$/gm)];
need(callLines.length===matches.length,"all actual call lines parsed "+f.name);
for(const m of matches){totalCalls++;const args=split(m[3]),sig=sigs.get(m[4]),actual=args.map(a=>types[a]),r=args.map((name,i)=>({name,type:actual[i],index:i,origins:origins[name]?[...origins[name]]:[]})).filter(x=>resource(x.type));
need(!!sig&&JSON.stringify(actual)===JSON.stringify(sig.args.map(x=>x.type))&&JSON.stringify([m[2]])===JSON.stringify(sig.returns),"actual call signature "+f.name+"->"+m[4],{line:m[0].trim(),actual,declared:sig?.header??null});
need(!!sig&&sig.effects.every(e=>f.effects.includes(e)),"actual call effects "+f.name+"->"+m[4]);
if(r.length>1){resourceCalls++;for(let i=0;i<r.length;i++)for(let j=0;j<i;j++)need(!r[i].origins.some(o=>r[j].origins.includes(o))||(r[i].type==="readbuf"&&r[j].type==="readbuf"),"distinct borrowed roots "+f.name+"->"+m[4],{line:m[0].trim(),resources:r});proofs.push({unit:U.name,caller:f.name,line:m[0].trim(),callee:sig.header,resources:r});}
}
}}
return {schema:"heptatorch.mse.targeted-loan-call-audit.v1",scope:"New MSE functions and all five reduction replacements in the four physical units; compiler call-count/result/type and resource-origin predicates only.",selected_bodies:selectedBodies,actual_calls:totalCalls,block_edges:edges,multi_resource_calls:resourceCalls,new_borrow_operations:borrowOperations,checks,check_count:checks.length,failures,complete_multi_resource_call_proofs:proofs,native_compiler_executed:false,old_graphs_replayed:false};
};
  const result=audit(I.units,I.component,I.compiler.raw);
  const duplicates=[],undefinedUses=[],functions=[];
  for(const unit of I.units)for(const f of unit.functions.filter(f=>!f.external)){
    const defs=new Map(),blocks=[...f.body.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end$)/gm)];
    for(const b of blocks)for(const p of (b[2]?b[2].split(","):[])){
      const [name,type]=p.split(":");if(defs.has(name))duplicates.push({function:f.name,name});defs.set(name,type);
    }
    for(const m of f.body.matchAll(/^  (\w+):(\w+) = /gm)){
      if(defs.has(m[1]))duplicates.push({function:f.name,name:m[1]});defs.set(m[1],m[2]);
    }
    for(const b of blocks){
      const local=new Set((b[2]?b[2].split(","):[]).map(p=>p.split(":")[0]));
      for(const line of b[3].trimEnd().split("\n")){
        let m;
        if((m=/^  (\w+):(\w+) = ([^ (]+)\(([^)]*)\)/.exec(line))){
          for(const a of m[4]?m[4].split(","):[])if(!local.has(a))undefinedUses.push({function:f.name,block:b[1],name:a,line});
          local.add(m[1]);
        }else if((m=/^  branch (\w+) /.exec(line))&&!local.has(m[1]))undefinedUses.push({function:f.name,block:b[1],name:m[1],line});
        if(/^  (branch|jump|ret)/.test(line))for(const m of line.matchAll(/\(([^)]*)\)/g))for(const a of m[1]?m[1].split(","):[])if(!local.has(a))undefinedUses.push({function:f.name,block:b[1],name:a,line});
      }
    }
    functions.push({name:f.name,unit:unit.name,blocks:blocks.length,max_block_arguments:Math.max(...blocks.map(b=>b[2]?b[2].split(",").length:0)),instructions:[...f.body.matchAll(/^  /gm)].length});
  }
  return {schema:"heptatorch.f64-mse-scalar-broadcast.finite-source-review.v1",status:result.failures.length||duplicates.length||undefinedUses.length?"SOURCE_REVIEW_FAIL":"SOURCE_REVIEW_PASS",call_and_resource_audit:result,SSA_names:{duplicates,undefinedUses,functions},whole64_graph_executed:false,compiler_executed:false,native_executed:false,qualification:false};
}
