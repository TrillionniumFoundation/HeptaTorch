module.exports = function evaluator(sources){
const funcs={},mask=(1n<<64n)-1n,buf=new ArrayBuffer(4),dv=new DataView(buf);
const fvalue=w=>{dv.setUint32(0,Number(w),true);return dv.getFloat32(0,true);};
const fbits=x=>{dv.setFloat32(0,x,true);return BigInt(dv.getUint32(0,true));};
for(const raw of sources){for(const match of raw.matchAll(/^fn (\w+)\(([^)]*)\)[^\n]*\n([\s\S]*?)^end\n/gm)){const name=match[1],body=match[3],blocks={};const marks=[...body.matchAll(/^block (\w+)\(([^)]*)\)\n/gm)];for(let bi=0;bi<marks.length;bi++){const b=marks[bi],tail=body.slice(b.index+b[0].length,bi+1<marks.length?marks[bi+1].index:body.length);blocks[b[1]]={args:b[2]?b[2].split(",").map(a=>a.split(":")[0]):[],lines:tail.trim().split("\n").map(x=>x.trim()).filter(Boolean)};}if(!Object.keys(blocks).length)throw Error("parse "+name);funcs[name]={args:match[2].split(",").map(x=>x.split(":")[0]),blocks};}}
let snapshot=null,physical=null,steps=0;
function run(name,args){
if(name==="addf")return fbits(fvalue(args[0])+fvalue(args[1]));
if(name==="dptr")return 4096n;
if(name==="getw"){const a=Number(args[1])-4096;if(a===0)return BigInt(snapshot.shape.length);if(a>=96&&a<96+snapshot.shape.length*8&&(a-96)%8===0)return BigInt(snapshot.shape[(a-96)/8]);if(a>=128&&a<128+snapshot.shape.length*8&&(a-128)%8===0)return BigInt(snapshot.strides[(a-128)/8]);throw Error("unexpected shape read "+a);}
if(name==="tget"){let i=Number(args[2]);if(i<0||i>=snapshot.numel)throw Error("logical index");let rem=i,off=0;for(let k=snapshot.shape.length-1;k>=0;k--){const c=rem%snapshot.shape[k];rem=Math.floor(rem/snapshot.shape[k]);off+=c*snapshot.strides[k];}if(physical[off]===undefined)throw Error("dense load");return physical[off];}
const f=funcs[name];if(!f)throw Error("unknown call "+name);let block="entry",values=args;
for(;;){if(++steps>100000000)throw Error("step cap");const b=f.blocks[block];if(!b||b.args.length!==values.length)throw Error("block ABI "+name+":"+block);let env={};b.args.forEach((a,i)=>env[a]=values[i]);const get=a=>{if(!Object.prototype.hasOwnProperty.call(env,a))throw Error("unbound "+a+" in "+name+":"+block);return env[a];};
let jumped=false;
for(const line of b.lines){let m;if((m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/))){const [,target,type,op,aa,meta]=m,vs=aa?aa.split(",").map(get):[],a=vs[0],c=vs[1],attr=meta?JSON.parse(meta):{};let r;
if(op==="const")r=BigInt(attr.value);else if(op==="call")r=run(attr.function,vs);else if(op==="int.add.wrap")r=(a+c)&mask;else if(op==="int.sub.wrap")r=(a-c)&mask;else if(op==="int.mul.wrap")r=(a*c)&mask;else if(op==="int.div.checked"){if(c===0n)throw Error("division zero");r=a/c;}else if(op==="int.rem.checked"){if(c===0n)throw Error("rem zero");r=a%c;}else if(op==="bit.and")r=a&c;else if(op==="bit.or")r=a|c;else if(op==="bit.xor")r=a^c;else if(op==="select")r=a?vs[1]:vs[2];else if(op==="bool.and")r=a&&c;else if(op==="bool.or")r=a||c;else if(op.startsWith("compare.")){const q=op.slice(8);r=q==="lt"?a<c:q==="le"?a<=c:q==="gt"?a>c:q==="ge"?a>=c:q==="eq"?a===c:q==="ne"?a!==c:undefined;}else throw Error("opcode "+op);if(r===undefined||type==="bool"&&typeof r!=="boolean"||type==="u64"&&typeof r!=="bigint")throw Error("value type "+line);env[target]=r;}
else if((m=line.match(/^jump (\w+)\(([^)]*)\)$/))){block=m[1];values=m[2]?m[2].split(",").map(get):[];jumped=true;break;}
else if((m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/))){const ok=get(m[1]);block=ok?m[2]:m[4];const aa=ok?m[3]:m[5];values=aa?aa.split(",").map(get):[];jumped=true;break;}
else if((m=line.match(/^ret\((\w+)\)$/)))return get(m[1]);else throw Error("statement "+line);}
if(!jumped)throw Error("missing terminator "+name+":"+block);
}}
return {functions:Object.keys(funcs),sum(words,shape,strides){snapshot={shape,strides,numel:words.length};physical=words.map(BigInt);steps=0;const result=run("mse_reduce_order_sum",[0n,1n,BigInt(words.length)]);return {word:result,steps};},floatBits:fbits,floatValue:fvalue};
};
