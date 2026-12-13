(class Fn {
 constructor(name,params){this.name=name;this.n=0;this.lines=[];this.lines.push(`fn ${name}(${params.map(([n,t])=>`start_${n}:${t}`).join(",")}) -> (u64) effects(read,write,trap) entry(start)`);this.a=this.block("start",params);}
 block(name,params=[]){if(this.lines.length>1&&!this.blockDone)throw new Error("unterminated "+this.name+"/"+this.current);this.current=name;this.blockDone=false;const a={};for(const[n]of params)a[n]=`${name}_${n}`;this.lines.push(`block ${name}(${params.map(([n,t])=>`${a[n]}:${t}`).join(",")})`);return a;}
 op(type,op,args=[],attrs=null){if(this.blockDone)throw new Error("after terminator");const v=`v${this.n++}`;this.lines.push(`  ${v}:${type} = ${op}(${args.join(",")})${attrs?" "+JSON.stringify(attrs):""}`);return v;}
 c(n){return this.op("u64","const",[],{value:n});}
 call(name,args){return this.op("u64","call",args,{function:name});}
 add(a,b){return this.op("u64","int.add.wrap",[a,b]);} sub(a,b){return this.op("u64","int.sub.wrap",[a,b]);} mul(a,b){return this.op("u64","int.mul.wrap",[a,b]);}
 cmp(op,a,b){return this.op("bool","compare."+op,[a,b]);} and(a,b){return this.op("bool","bool.and",[a,b]);} or(a,b){return this.op("bool","bool.or",[a,b]);} bor(a,b){return this.op("u64","bit.or",[a,b]);} sel(c,a,b){return this.op("u64","select",[c,a,b]);}
 at(base,offset){return offset===0?base:this.add(base,this.c(offset));} get(s,base,offset=0){return this.call("getw",[s,this.at(base,offset)]);} put(s,base,offset,value){return this.call("putw",[s,this.at(base,offset),value]);}
 jump(name,args=[]){this.lines.push(`  jump ${name}(${args.join(",")})`);this.blockDone=true;} branch(c,yes,ya,no,na){this.lines.push(`  branch ${c} ${yes}(${ya.join(",")}) ${no}(${na.join(",")})`);this.blockDone=true;} ret(v){this.lines.push(`  ret(${v})`);this.blockDone=true;}
 err(label,value){const a=this.block(label,[["s","mutbuf"]]);this.ret(this.call("terror",[a.s,this.c(value)]));} zero(){this.block("zero");this.ret(this.c(0));}
 finish(){if(!this.blockDone)throw new Error("unterminated final");return this.lines.join("\n")+"\nend\n";}
})
