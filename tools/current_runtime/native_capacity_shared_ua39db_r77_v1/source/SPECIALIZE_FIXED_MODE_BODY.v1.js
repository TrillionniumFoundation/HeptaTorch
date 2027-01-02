function specializeEntry(C, body, mode) {
  const need=C.need;
  const ms=[...body.matchAll(/^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)];
  const blocks=new Map(ms.map(m=>[m[1],{name:m[1],params:m[2]?m[2].split(",").map(x=>({n:x.split(":")[0],t:x.split(":")[1]})):[],lines:m[3].trimEnd().split("\n")}]));
  const isMode=new Set();for(const b of blocks.values())for(const p of b.params)if(/^sh_mode_|_mode$/.test(p.n))isMode.add(p.n);
  function edges(line){return [...line.matchAll(/\b([A-Za-z0-9_]+)\(([^()]*)\)/g)].filter(m=>blocks.has(m[1])).map(m=>({target:m[1],args:m[2]?m[2].split(","):[]}));}
  let more=true;while(more){more=false;for(const b of blocks.values())for(const e of edges(b.lines.at(-1))){const t=blocks.get(e.target);need(t.params.length===e.args.length,"edge arity");e.args.forEach((a,i)=>{if(isMode.has(a)&&!isMode.has(t.params[i].n)){isMode.add(t.params[i].n);more=true;}});}}
  const q=new Map();
  for(const b of blocks.values()){
    const env=new Map([...isMode].map(n=>[n,BigInt(mode)])),out=[];
    for(let line of b.lines){
      const a=line.match(/^  ([A-Za-z0-9_]+):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (.*))?$/);
      if(a){const [all,n,t,op,args,meta]=a,vs=args?args.split(",").map(x=>env.get(x)):[];let value;
        if(op==="const"&&meta&&/^\{"value":-?\d+\}$/.test(meta))value=BigInt(meta.match(/-?\d+/)[0]);
        else if(["compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"].includes(op)&&vs.length===2&&vs.every(v=>v!==undefined)){
          const [x,y]=vs;value=op==="compare.eq"?x===y:op==="compare.ne"?x!==y:op==="compare.lt"?x<y:op==="compare.le"?x<=y:op==="compare.gt"?x>y:x>=y;
        }else if(["bool.and","bool.or"].includes(op)&&vs.length===2&&vs.every(v=>typeof v==="boolean"))value=op==="bool.and"?(vs[0]&&vs[1]):(vs[0]||vs[1]);
        if(value!==undefined)env.set(n,value);else env.delete(n);
        if(/^(sh_|cap_)/.test(n)&&value!==undefined)continue;
      }
      const br=line.match(/^  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^()]*)\) ([A-Za-z0-9_]+)\(([^()]*)\)$/);
      if(br&&env.has(br[1])&&typeof env.get(br[1])==="boolean"){line=env.get(br[1])?"  jump "+br[2]+"("+br[3]+")":"  jump "+br[4]+"("+br[5]+")";}
      if(/^  (?:branch|jump) /.test(line))line=line.replace(/\b([A-Za-z0-9_]+)\(([^()]*)\)/g,(all,n,args)=>{
        if(!blocks.has(n))return all;const aa=args?args.split(","):[],ps=blocks.get(n).params;return n+"("+aa.filter((x,i)=>!isMode.has(ps[i].n)).join(",")+")";
      });
      out.push(line);
    }
    q.set(b.name,{name:b.name,params:b.params.filter(p=>!isMode.has(p.n)),lines:out});
  }
  function sub(line,map){return line.replace(/\b[A-Za-z_][A-Za-z0-9_]*\b/g,n=>map[n]??n);}
  function inline(lines,depth=0){need(depth<30,"bounded selector bridge");const last=lines.at(-1),m=last.match(/^  jump ((?:sh_|cap_)[A-Za-z0-9_]+)\(([^()]*)\)$/);if(!m)return lines;
    const t=q.get(m[1]),args=m[2]?m[2].split(","):[];need(t&&args.length===t.params.length,"bridge args");const map=Object.fromEntries(t.params.map((p,i)=>[p.n,args[i]]));return inline([...lines.slice(0,-1),...t.lines.map(l=>sub(l,map))],depth+1);
  }
  for(const b of q.values())if(!/^(sh_|cap_)/.test(b.name))b.lines=inline(b.lines);
  const reachable=new Set(),pending=["b0"];while(pending.length){const n=pending.pop();if(reachable.has(n))continue;reachable.add(n);need(q.has(n),"target defined");for(const e of edges(q.get(n).lines.at(-1)))pending.push(e.target);}
  need([...reachable].every(n=>!/^(sh_|cap_)/.test(n)),"no selector bridge remains");
  let header=body.split("\n")[0];header=header.replace(/^fn [A-Za-z0-9_]+\(/,"fn CANONICAL(");header=header.replace(/,sh_mode_b0:u64/,"");
  const result=[header,...ms.filter(m=>reachable.has(m[1])).map(m=>{const b=q.get(m[1]);return"block "+b.name+"("+b.params.map(p=>p.n+":"+p.t).join(",")+")\n"+b.lines.join("\n");}),"end",""].join("\n");
  const values=new Map();let k=0;for(const m of result.matchAll(/\b([A-Za-z0-9_]+):(?:readbuf|mutbuf|u64|u32|u8|usize|bool)\b/g)){if(!values.has(m[1]))values.set(m[1],"p"+k++);}
  return result.replace(/\b[A-Za-z_][A-Za-z0-9_]*\b/g,n=>values.get(n)??n);
}
