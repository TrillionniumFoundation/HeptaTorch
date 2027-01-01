"use strict";
function assert(v,m){if(!v)throw Error(m);}
function parse(text){
 assert(typeof text==="string"&&text.endsWith("\n"),"complete LF body");
 const ls=text.split("\n"),head=ls.shift();
 const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(head);
 assert(h,"complete function header");
 const params=s=>s?s.split(",").map(x=>{const m=/^(\w+):(readbuf|mutbuf|u64|usize|u8|bool)$/.exec(x);assert(m,"typed parameter "+x);return{name:m[1],type:m[2]};}):[];
 const f={name:h[1],params:params(h[2]),returns:h[3].split(",").filter(Boolean),effects:h[4],entry:h[5],blocks:[],text};
 let b=null,ended=false;
 for(const l of ls){
  if(l==="end"){assert(b&&!ended,"end body");ended=true;continue;}
  if(l===""){assert(ended,"no blank inside function");continue;}
  assert(!ended,"no text after end");
  const bm=/^block (\w+)\(([^)]*)\)$/.exec(l);
  if(bm){b={name:bm[1],params:params(bm[2]),ops:[],term:null};assert(!f.blocks.some(x=>x.name===b.name),"unique block");f.blocks.push(b);continue;}
  assert(b&&!b.term,"line before block or after terminator");
  const om=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(l);
  if(om){let attrs=om[5]?JSON.parse(om[5]):{};if(om[3]==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(om[5]||"");assert(c,"exact decimal constant token");attrs={value:c[1]};}b.ops.push({out:om[1],type:om[2],opcode:om[3],args:om[4]?om[4].split(","):[],attrs});continue;}
  let tm=/^  ret\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"ret",args:tm[1]?tm[1].split(","):[]};continue;}
  tm=/^  jump (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"jump",target:tm[1],args:tm[2]?tm[2].split(","):[]};continue;}
  tm=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"branch",cond:tm[1],yes:{target:tm[2],args:tm[3]?tm[3].split(","):[]},no:{target:tm[4],args:tm[5]?tm[5].split(","):[]}};continue;}
  throw Error("unsupported full line: "+l);
 }
 assert(ended&&f.blocks.length&&f.blocks.every(x=>x.term),"complete CFG");
 const e=f.blocks.find(x=>x.name===f.entry);assert(e&&JSON.stringify(e.params)===JSON.stringify(f.params),"header-entry exact tuple");
 return f;
}
function render(f){
 const pp=a=>a.map(x=>x.name+":"+x.type).join(",");
 let s="fn "+f.name+"("+pp(f.params)+") -> ("+f.returns.join(",")+") effects("+f.effects+") entry("+f.entry+")\n";
 for(const b of f.blocks){
  s+="block "+b.name+"("+pp(b.params)+")\n";
  for(const o of b.ops)s+="  "+o.out+":"+o.type+" = "+o.opcode+"("+o.args.join(",")+")"+(Object.keys(o.attrs).length?" "+(o.opcode==="const"?'{"value":'+String(o.attrs.value)+'}':JSON.stringify(o.attrs)):"")+"\n";
  const t=b.term,edge=e=>e.target+"("+e.args.join(",")+")";
  if(t.kind==="ret")s+="  ret("+t.args.join(",")+")\n";
  else if(t.kind==="jump")s+="  jump "+edge(t)+"\n";
  else s+="  branch "+t.cond+" "+edge(t.yes)+" "+edge(t.no)+"\n";
 }
 return s+"end\n";
}
