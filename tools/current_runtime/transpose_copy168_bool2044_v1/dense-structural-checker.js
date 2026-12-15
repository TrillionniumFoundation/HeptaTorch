return function check(body, functions) {
  function need(ok,msg){if(!ok)throw Error(msg);}
  const lines=body.trimEnd().split("\n"),blocks=new Map();let current=null;
  for(const line of lines.slice(1,-1)){
    const m=/^block ([A-Za-z_][A-Za-z0-9_]*)\((.*)\)$/.exec(line);
    if(m){need(!blocks.has(m[1]),"duplicate block");const params=m[2]?m[2].split(",").map(p=>p.split(":")):[];current={params,lines:[]};blocks.set(m[1],current);}
    else {need(current&&line.startsWith("  "),"instruction within block");current.lines.push(line.trim());}
  }
  let instructions=0, calls=0, edges=0, maximum=0;
  const signatures={};for(const [name,text]of Object.entries(functions)){const m=/^fn \w+\(([^)]*)\) -> \(([^)]*)\)/.exec(text);if(m)signatures[name]={args:m[1]?m[1].split(",").map(p=>p.split(":")[1]):[],returns:m[2]?m[2].split(","):[]};}
  for(const [name,b]of blocks){const vars=Object.fromEntries(b.params);maximum=Math.max(maximum,b.params.length);
    const args=s=>s?s.split(","):[];
    function checkArgs(s,types,label){const a=args(s);need(a.length===types.length,"arity "+label);a.forEach((v,i)=>need(vars[v]===types[i],"argument type "+label+" "+v));}
    function edge(label,s){need(blocks.has(label),"target "+label);checkArgs(s,blocks.get(label).params.map(p=>p[1]),"edge "+label);edges++;}
    for(let i=0;i<b.lines.length;i++){const line=b.lines[i];instructions++;
      let m=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(m){edge(m[1],m[2]);need(i===b.lines.length-1,"jump terminal");continue;}
      m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){need(vars[m[1]]==="bool","branch type");edge(m[2],m[3]);edge(m[4],m[5]);need(i===b.lines.length-1,"branch terminal");continue;}
      m=/^ret\(([^)]*)\)$/.exec(line);if(m){checkArgs(m[1],["u64"],"ret");need(i===b.lines.length-1,"return terminal");continue;}
      m=/^(\w+)(?::(\w+))? = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);need(m,"instruction grammar "+line);
      const a=args(m[4]);a.forEach(v=>need(v in vars,"defined input "+name+" "+v));
      if(m[3]==="call"){const target=JSON.parse(m[5]).function;need(target in signatures,"function "+target);checkArgs(m[4],signatures[target].args,"call "+target);need(signatures[target].returns.join()===m[2],"call return");calls++;}
      if(m[1]!=="_"){need(!(m[1]in vars)&&m[2],"unique typed definition");vars[m[1]]=m[2];}
    }
  }
  need(maximum<=16&&blocks.has("canonical_bool"),"bounded canonical block");
  return {status:"PASS_V8_COMPLETE_DENSE_STRUCTURAL_CHECK",blocks:blocks.size,instructions,calls,edges,maximum_block_parameters:maximum,formal_parser_executed:false};
};