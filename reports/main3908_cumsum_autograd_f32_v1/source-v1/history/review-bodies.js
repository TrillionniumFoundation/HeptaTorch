function reviewCumsumADBodies(originalUnits,plan,replacements,composition) {
  const checks=[];const need=(v,m,d)=>{checks.push({check:m,passed:!!v,...(d===undefined?{}:{detail:d})});if(!v)throw new Error(m);};
  const signatures={};
  const abi=raw=>{const h=raw.match(/^fn (\w+)\((.*?)\) -> \((.*?)\) effects\((.*?)\)/);if(!h)throw new Error("ABI header");return{name:h[1],parameters:h[2]?h[2].split(",").map(s=>s.split(":")[1]):[],results:h[3]?h[3].split(","):[],effects:h[4]?h[4].split(",").sort():[]};};
  const oldOps=new Set();
  for(const row of plan.unit_roster){const raw=originalUnits[row.name];for(const m of raw.matchAll(/^fn (\w+)\([^\n]*\n/gm)){const a=abi(m[0]);if(row.name.startsWith("main_")||row.exports.includes(a.name))signatures[a.name]=a;}for(const m of raw.matchAll(/ = ([a-zA-Z0-9_.]+)\(/g))oldOps.add(m[1]);}
  for(const [name,raw]of Object.entries(replacements))signatures[name]=abi(raw);
  for(const [name,raw]of Object.entries(replacements)){
    const head=abi(raw),entry=raw.match(/^fn .* entry\((\w+)\)\n/)[1],blocks={},globalDefs=new Set();
    const chunks=raw.slice(raw.indexOf("\n")+1,-4).split(/(?=^block )/m).filter(Boolean);
    for(const chunk of chunks){
      const lines=chunk.trimEnd().split("\n"),m=lines[0].match(/^block (\w+)\((.*)\)$/);
      need(!!m,name+": exact block header");
      const params=m[2]?m[2].split(",").map(p=>p.split(":")):[];
      need(params.length<=16&&params.every(p=>p.length===2),name+": unchanged block ABI limit");
      need(!blocks[m[1]],name+": distinct block "+m[1]);
      blocks[m[1]]={params,lines:lines.slice(1)};
      for(const [n,t]of params){need(!globalDefs.has(n),name+": distinct block SSA "+n);globalDefs.add(n);}
    }
    need(!!blocks[entry],name+": actual entry exists");
    need(JSON.stringify(blocks[entry].params.map(x=>x[1]))===JSON.stringify(head.parameters),name+": complete entry ABI");
    const edges={};
    for(const [label,b]of Object.entries(blocks)){
      const types=Object.fromEntries(b.params),next=[];
      const typeOf=n=>{need(Object.prototype.hasOwnProperty.call(types,n),name+":"+label+": locally defined "+n);return types[n];};
      const typedArgs=args=>args?args.split(",").map(typeOf):[];
      const target=(block,args)=>{
        need(!!blocks[block],name+":"+label+": existing target "+block);
        need(JSON.stringify(typedArgs(args))===JSON.stringify(blocks[block].params.map(x=>x[1])),name+":"+label+": full edge ABI "+block);
        next.push(block);
      };
      let terminated=false;
      for(const line of b.lines){
        need(!terminated,name+":"+label+": no instructions after terminator");
        const m=line.match(/^  (\w+):(\w+) = ([\w.]+)\((.*?)\)(?: (\{.*\}))?$/);
        if(m){
          const [,out,type,op,args,json]=m;need(!globalDefs.has(out),name+":"+label+": distinct instruction SSA "+out);globalDefs.add(out);
          need(oldOps.has(op),name+":"+label+": existing HIA operation "+op);
          const ts=typedArgs(args),attribute=json?JSON.parse(json):null;
          if(op==="call"){
            need(attribute&&Object.keys(attribute).length===1&&typeof attribute.function==="string",name+":"+label+": complete call attribute");
            const callee=signatures[attribute.function];need(!!callee,name+":"+label+": fixed callee "+attribute.function);
            need(JSON.stringify(ts)===JSON.stringify(callee.parameters)&&callee.results.length===1&&callee.results[0]===type,name+":"+label+": actual callee complete ABI "+attribute.function);
          }else if(op==="const"){need(ts.length===0&&attribute&&Object.keys(attribute).length===1&&Object.hasOwn(attribute,"value")&&type==="u64",name+":"+label+": explicit integer constant");}
          else if(op.startsWith("compare.")){need(ts.length===2&&ts[0]===ts[1]&&type==="bool",name+":"+label+": comparison types");}
          else if(op==="bool.and"||op==="bool.or"){need(ts.length===2&&ts.every(t=>t==="bool")&&type==="bool",name+":"+label+": Boolean types");}
          else if(op==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===type&&ts[2]===type,name+":"+label+": select types");}
          else if(op.startsWith("int.")){need(ts.length===2&&ts.every(t=>t==="u64")&&type==="u64",name+":"+label+": integer arithmetic types");}
          else need(false,name+": candidate operation needs explicit static rule "+op);
          types[out]=type;
        }else{
          let x;
          if((x=line.match(/^  jump (\w+)\((.*?)\)$/))){target(x[1],x[2]);terminated=true;}
          else if((x=line.match(/^  branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)$/))){need(typeOf(x[1])==="bool",name+":"+label+": branch condition type");target(x[2],x[3]);target(x[4],x[5]);terminated=true;}
          else if((x=line.match(/^  ret\((.*?)\)$/))){need(JSON.stringify(typedArgs(x[1]))===JSON.stringify(head.results),name+":"+label+": exact return ABI");terminated=true;}
          else need(false,name+":"+label+": completely parsed instruction",line);
        }
      }
      need(terminated,name+":"+label+": terminated block");edges[label]=next;
    }
    const reached=new Set(),visit=block=>{if(reached.has(block))return;reached.add(block);for(const next of edges[block])visit(next);};visit(entry);
    need(reached.size===Object.keys(blocks).length,name+": no unreachable candidate block");
  }
  const originalOnly = Object.keys(replacements).filter(n=>!n.startsWith("cumsumad_"));
  need(JSON.stringify(originalOnly.sort())===JSON.stringify(["partial_apply_node","partial_check_node","u1524_rankn_i64_cumsum_tensor"]),"only three original semantic bodies differ");
  need(composition.core_functions===3912&&composition.total_native_defined_functions===3940&&composition.global_exports===3923&&composition.unit_roster.length===64,"complete candidate counts");
  need(composition.all_calls===43627&&composition.predicted_external_calls===32764&&32764<32768,"complete same64 source call prediction under original strict cap");
  need(composition.original_unchanged_bodies===3905&&composition.whole_original_supports_unchanged===true,"remaining original bodies and Owner/RNG exact");
  return {schema:"heptatorch.main3908.cumsum-autograd.f32-body-source-review.v1",status:"PASS_SOURCE_STRUCTURAL_INTERFACE_ONLY",checks:checks.length,complete_checks:checks,compiler_executed:false,CPython_executed:false,native_executed:false,Torch_executed:false,numeric_qualified:false};
}