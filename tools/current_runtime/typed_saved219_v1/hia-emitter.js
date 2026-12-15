"use strict";
// Small SSA text emitter derived from the frozen typed-chain218 generator.
const U=(n,t="u64")=>[n,t];
class H {
 constructor(name,args){this.name=name;this.args=args;this.next=0;this.bn=0;this.lines=[`fn ${name}(${args.map(([n,t])=>n+":"+t).join(",")}) -> (u64) effects(read,write,trap) entry(start)`];this.block("start",args);}
 block(name,args){this.lines.push(`block ${name}(${args.map(([n,t])=>`${name==="start"?n:name+"_"+n}:${t}`).join(",")})`);this.env=Object.fromEntries(args.map(([n])=>[n,name==="start"?n:name+"_"+n]));this.types=Object.fromEntries(args);}
 v(op,args=[],type="u64",attrs){const n="v"+this.next++;this.lines.push(`  ${n}:${type} = ${op}(${args.join(",")})${attrs?" "+JSON.stringify(attrs):""}`);return n;}
 c(x){if(typeof x!=="bigint")return this.v("const",[],"u64",{value:x});const n="v"+this.next++;this.lines.push(`  ${n}:u64 = const() {"value":${x}}`);return n;}
 call(n,...a){return this.v("call",a,"u64",{function:n});}
 bin(op,a,b){return this.v(op,[a,b],op.startsWith("bool.")?"bool":"u64");}
 cmp(op,a,b){return this.v("compare."+op,[a,b],"bool");}
 and(...v){return v.reduce((a,b)=>this.bin("bool.and",a,b));}
 or(...v){return v.reduce((a,b)=>this.bin("bool.or",a,b));}
 add(a,b){return this.bin("int.add.wrap",a,b);}
 at(p,f){return this.add(p,this.c(f));}
 get(p,f=0){return this.call("getw",this.env.s,f?this.at(p,f):p);}
 put(p,f,v){return this.call("putw",this.env.s,f?this.at(p,f):p,v);}
 ug(p,f=0){return this.call("so_uget",this.env.s,f?this.at(p,f):p);}
 up(p,f,v){return this.call("so_uput",this.env.s,f?this.at(p,f):p,v);}
 word(n,f){return this.call("tad218_word",this.env.s,n,this.c(f));}
 jump(n,args){this.lines.push(`  jump ${n}(${args.join(",")})`);}
 branch(c,yes,ya,no,na){this.lines.push(`  branch ${c} ${yes}(${ya.join(",")}) ${no}(${na.join(",")})`);}
 bind(k,v,t="u64"){this.env[k]=v;this.types[k]=t;return v;}
 guard(c,carry=Object.keys(this.env),bad="bad",badargs=[]){const n="g"+this.bn++;const args=carry.map(k=>[k,this.types[k]||"u64"]);this.branch(c,n,carry.map(k=>this.env[k]),bad,badargs);this.block(n,args);}
 ret(v){this.lines.push(`  ret(${v})`);}
 finish(bad="zero"){if(bad==="zero"){this.block("bad",[]);this.ret(this.c(0));}else if(bad==="terror"){this.block("bad",[U("s","mutbuf")]);this.ret(this.call("terror",this.env.s,this.c(9)));}this.lines.push("end");return this.lines.join("\n")+"\n";}
}
module.exports={H,U};
