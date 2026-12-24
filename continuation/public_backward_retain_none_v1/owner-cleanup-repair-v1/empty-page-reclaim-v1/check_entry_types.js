function checkOwnerEntryTypes(body,sigs){
  const need=(v,m)=>{if(!v)throw Error(m);},params=s=>s?s.split(",").map(x=>x.split(":")):[];
  const head=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(body);need(head,"header");
  const blocks=new Map(),seen=new Set(),widths={u8:8,u32:32,u64:64,usize:64};let b=null,checks=0,instructions=0;
  for(const line of body.slice(head[0].length).trimEnd().split("\n")){
    const m=/^block (\w+)\(([^)]*)\)$/.exec(line);
    if(m){need(!blocks.has(m[1]),"duplicate block");b={name:m[1],params:params(m[2]),lines:[]};blocks.set(m[1],b);}
    else if(line!=="end"){need(b,"body before block");b.lines.push(line);}
  }
  for(const b of blocks.values()){
    const types=new Map(b.params);for(const[n]of b.params){need(!seen.has(n),"duplicate SSA parameter "+n);seen.add(n);}
    const typ=n=>{need(types.has(n),"undefined local "+b.name+"/"+n);return types.get(n);};
    function edge(n,args){const dest=blocks.get(n);need(dest&&dest.params.length===args.length&&args.every((v,i)=>typ(v)===dest.params[i][1]),"branch ABI "+n);checks++;}
    let terminated=false;
    for(const line of b.lines){
      need(!terminated,"after terminator");
      const a=/^  (?:(\w+):(\w+)|(_)) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
      if(a){
        instructions++;const n=a[1]||"_",t=a[2]||"void",op=a[4],args=a[5]?a[5].split(","):[],ts=args.map(typ);
        if(op==="const"){const value=BigInt(/"value":([0-9]+)/.exec(a[6])?.[1]||"-1");need(widths[t]&&value>=0n&&value<(1n<<BigInt(widths[t])),"constant range");}
        else if(op==="call"){const f=sigs[JSON.parse(a[6]).function];need(f&&f.params.join(",")===ts.join(",")&&f.returns.length===1&&f.returns[0]===t,"callee exact ABI");}
        else if(op==="int.cast")need(widths[t]&&widths[ts[0]]&&ts.length===1&&JSON.parse(a[6]).mode==="wrap","cast");
        else if(/^int\.(add|sub|mul)\.wrap$/.test(op))need(ts.length===2&&ts.every(v=>v===t)&&widths[t],"arithmetic type");
        else if(/^bit\.(and|or)$/.test(op))need(ts.length===2&&ts.every(v=>v===t)&&widths[t],"bit type");
        else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op))need(ts.length===2&&ts[0]===ts[1]&&widths[ts[0]]&&t==="bool","compare");
        else if(/^bool\.(and|or)$/.test(op))need(ts.join(",")==="bool,bool"&&t==="bool","bool");
        else if(op==="select")need(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&ts[1]===t,"select");
        else if(op==="buffer.len")need(ts.length===1&&["readbuf","mutbuf"].includes(ts[0])&&t==="usize","buffer len");
        else if(op==="buffer.fill_range")need(ts.join(",")==="mutbuf,usize,usize,u8"&&t==="void","buffer fill");
        else throw Error("unreviewed opcode "+op);
        if(n!=="_"){need(!seen.has(n),"duplicate SSA "+n);seen.add(n);types.set(n,t);}checks++;continue;
      }
      const r=/^  ret\(([^)]*)\)$/.exec(line),j=/^  jump (\w+)\(([^)]*)\)$/.exec(line),c=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
      if(r)need((r[1]?r[1].split(",").map(typ):[]).join(",")===head[3],"return ABI");
      else if(j)edge(j[1],j[2]?j[2].split(","):[]);
      else if(c){need(typ(c[1])==="bool","branch condition");edge(c[2],c[3]?c[3].split(","):[]);edge(c[4],c[5]?c[5].split(","):[]);}
      else throw Error("unparsed line "+line);
      terminated=true;checks++;
    }
    need(terminated,"missing terminator");
  }
  need(blocks.size<=256,"block limit");return{checks,blocks:blocks.size,ssa:seen.size,instructions,signatures:Object.keys(sigs).length};
}
