function(){
 class H {
  constructor(name,args,results="u64",effects="read,write,trap"){this.name=name;this.args=args;this.lines=[`fn ${name}(${args.map(([n,t])=>n+":"+t).join(",")}) -> (${results}) effects(${effects}) entry(start)`];this.serial=0;this.scope={};this.blocks=[];}
  block(name,args){if(args.length>16)throw new Error(this.name+" "+name+" exceeds16");this.blocks.push({name,args});this.scope={};this.lines.push(`block ${name}(${args.map(([n,t])=>n+":"+t).join(",")})`);for(const[n,t]of args)this.scope[n]=t;return Object.fromEntries(args.map(([n])=>[n,n]));}
  op(type,op,args=[],attrs){for(const a of args)if(!(a in this.scope))throw new Error(this.name+" missing local "+a);const n="v"+(++this.serial);this.scope[n]=type;this.lines.push(`  ${n}:${type} = ${op}(${args.join(",")})`+(attrs?" "+JSON.stringify(attrs):""));return n;}
  u(n){const q=String(n);if(!/^[0-9]+$/.test(q)||BigInt(q)>18446744073709551615n)throw new Error("exact u64 constant required");const v="v"+(++this.serial);this.scope[v]="u64";this.lines.push("  "+v+":u64 = const() {\"value\":"+q+"}");return v;}
  call(name,...args){return this.op("u64","call",args,{function:name});}
  add(a,b){return this.op("u64","int.add.wrap",[a,b]);} sub(a,b){return this.op("u64","int.sub.wrap",[a,b]);} mul(a,b){return this.op("u64","int.mul.wrap",[a,b]);}
  div(a,b){return this.op("u64","int.div.checked",[a,b]);} rem(a,b){return this.op("u64","int.rem.checked",[a,b]);}
  cmp(op,a,b){return this.op("bool","compare."+op,[a,b]);}
  and(a,b){return this.op("bool","bool.and",[a,b]);} or(a,b){return this.op("bool","bool.or",[a,b]);}
  sel(c,a,b){return this.op("u64","select",[c,a,b]);}
  jump(label,args){for(const a of args)if(!(a in this.scope))throw new Error("jump missing "+a);this.lines.push(`  jump ${label}(${args.join(",")})`);}
  branch(c,yes,ya,no,na){for(const a of [c,...ya,...na])if(!(a in this.scope))throw new Error("branch missing "+a);this.lines.push(`  branch ${c} ${yes}(${ya.join(",")}) ${no}(${na.join(",")})`);}
  ret(v){if(!(v in this.scope))throw new Error("ret missing "+v);this.lines.push(`  ret(${v})`);}
  finish(){return this.lines.concat("end","").join("\n");}
 }
 const U=(...names)=>names.map(n=>[n,"u64"]);
 const args=(spec,prefix="")=>spec.map(([n,t])=>[prefix+n,t]);
 const block=(h,label,spec)=>{const prefix=label==="start"?"":label+"_";h.block(label,args(spec,prefix));return Object.fromEntries(spec.map(([n])=>[n,prefix+n]));};
 const vals=x=>Object.values(x);
 const error=(h,label,status)=>{const x=block(h,label,[["s","mutbuf"]]);h.ret(h.call("terror",x.s||x[label+"_s"],h.u(status)));};
 return {H,U,args,block,vals,error};
}
