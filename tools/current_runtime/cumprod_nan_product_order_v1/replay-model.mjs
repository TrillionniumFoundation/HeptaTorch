const floatingModel=function(){
 const buf=new ArrayBuffer(8),dv=new DataView(buf);
 function params(dtype){return dtype===4?{mask:0x7fffffffffffffffn,inf:0x7ff0000000000000n,q:0x8000000000000n,bad:0xfff8000000000000n,one:0x3ff0000000000000n}:{mask:0x7fffffffn,inf:0x7f800000n,q:0x400000n,bad:0xffc00000n,one:0x3f800000n};}
 function number(a,d){if(d===4){dv.setBigUint64(0,a,true);return dv.getFloat64(0,true);}dv.setUint32(0,Number(a),true);return dv.getFloat32(0,true);}
 function word(x,d){if(d===4){dv.setFloat64(0,x,true);return dv.getBigUint64(0,true);}dv.setFloat32(0,x,true);return BigInt(dv.getUint32(0,true));}
 function binary(a,b,d,op){const p=params(d);if((a&p.mask)>p.inf)return a|p.q;if((b&p.mask)>p.inf)return b|p.q;const x=number(a,d),y=number(b,d),z=op===1?x+y:op===3?x*y:x/y;return Number.isNaN(z)?p.bad:word(z,d);}
 function widen(a,d){if(d===4)return a;const p=params(0);if((a&p.mask)>p.inf)return ((a&0x80000000n)<<32n)|0x7ff8000000000000n|((a&0x7fffffn)<<29n);return word(number(a,0),4);}
 function narrow(a,d){if(d===4)return a;const p=params(4);if((a&p.mask)>p.inf)return ((a>>32n)&0x80000000n)|0x7fc00000n|((a>>29n)&0x7fffffn);return word(number(a,4),0);}
 function hex(a,d){dv.setBigUint64(0,a,true);return Array.from(new Uint8Array(buf).slice(0,d===4?8:4)).map(x=>x.toString(16).padStart(2,'0')).join('');}
 function logical(g,d){const w=d===4?8:4;const words=[];for(let i=0;i<g.storage_hex.length;i+=2*w){const h=g.storage_hex.slice(i,i+2*w).match(/../g).reverse().join('');words.push(BigInt('0x'+h));}const n=g.shape.reduce((a,b)=>a*b,1),out=[];for(let k=0;k<n;k++){let rem=k,at=g.offset;for(let i=g.shape.length-1;i>=0;i--){const c=rem%g.shape[i];rem=Math.floor(rem/g.shape[i]);at+=c*g.strides[i];}out.push(words[at]);}return out;}
 return {params,number,word,binary,widen,narrow,hex,logical};
};
const interpret=function(bodies,F,arrays){
 const parsed={};for(const [name,text]of Object.entries(bodies)){const blocks={};let block=null;for(const line of text.trim().split('\n')){let m;if((m=/^block ([^(]+)\(([^)]*)\)/.exec(line))){block={params:m[2]?m[2].split(',').map(s=>s.split(':')[0]):[],lines:[]};blocks[m[1]]=block;}else if(block&&!/^end$/.test(line))block.lines.push(line.trim());}parsed[name]={entry:/ entry\(([^)]+)\)/.exec(text)[1],blocks};}
 let steps=0;
 const calls={
 dtype_width:([d])=>d===4n?8n:4n,
 cumprodad3845_load:([s,n,i,w])=>arrays[Number(n)][Number(i)],
 cumprodad3845_store:([s,n,i,w,v])=>{arrays[Number(n)][Number(i)]=v;return 1n;},
 publiccumsum3595_widen:([a,d])=>F.widen(a,Number(d)),
 publiccumsum3595_narrow:([a,d])=>F.narrow(a,Number(d)),
 publiccumsum3595_add:([a,b])=>F.binary(a,b,4,1),
 native_softmax_exact_add:([a,b])=>F.binary(a,b,0,1),
 native_softmax_exact_mul:([a,b])=>F.binary(a,b,0,3),
 half_mul_f64:([a,b])=>F.binary(a,b,4,3),
 half_div_f64:([a,b])=>F.binary(a,b,4,4),
 cumprodad3845_div32:([a,b])=>F.binary(a,b,0,4)
 };
 function run(name,argv){if(calls[name])return calls[name](argv);const fn=parsed[name];if(!fn)throw Error('callee '+name);let label=fn.entry,args=argv;
 for(;;){const block=fn.blocks[label];if(!block||block.params.length!==args.length)throw Error('block arity '+name+'/'+label);const values=Object.fromEntries(block.params.map((p,i)=>[p,args[i]]));const get=s=>{if(!(s in values))throw Error('unknown '+s);return values[s];};let jumped=false;
 for(const line of block.lines){if(++steps>10000000)throw Error('budget');let m;
 if((m=/^ret\(([^)]*)\)$/.exec(line)))return get(m[1]);
 if((m=/^jump ([^(]+)\(([^)]*)\)$/.exec(line))){label=m[1];args=m[2]?m[2].split(',').map(get):[];jumped=true;break;}
 if((m=/^branch (\w+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){const yes=get(m[1]);label=m[yes?2:4];const a=m[yes?3:5];args=a?a.split(',').map(get):[];jumped=true;break;}
 m=/^(\w+):(\w+) = ([^(]+)\(([^)]*)\)(.*)$/.exec(line);if(!m)throw Error('line '+line);const a=m[4]?m[4].split(',').map(get):[];let v;const op=m[3];
 if(op==='const')v=BigInt(/"value":(\d+)/.exec(m[5])[1]);
 else if(op==='call')v=run(JSON.parse(m[5])['function'],a);
 else if(op==='select')v=a[0]?a[1]:a[2];
 else if(op==='compare.eq')v=a[0]===a[1];else if(op==='compare.ne')v=a[0]!==a[1];
 else if(op==='compare.lt')v=a[0]<a[1];else if(op==='compare.le')v=a[0]<=a[1];else if(op==='compare.gt')v=a[0]>a[1];else if(op==='compare.ge')v=a[0]>=a[1];
 else if(op==='bool.and')v=a[0]&&a[1];else if(op==='bool.or')v=a[0]||a[1];else if(op==='bool.not')v=!a[0];
 else if(op==='bit.and')v=a[0]&a[1];else if(op==='bit.or')v=a[0]|a[1];
 else if(op.startsWith('int.')){const kind=op.split('.')[1];v=kind==='add'?a[0]+a[1]:kind==='sub'?a[0]-a[1]:kind==='mul'?a[0]*a[1]:kind==='div'?a[0]/a[1]:kind==='rem'?a[0]%a[1]:kind==='shl'?a[0]<<a[1]:a[0]>>a[1];v=BigInt.asUintN(64,v);}
 else throw Error('op '+op);values[m[1]]=v;
 }if(!jumped)throw Error('no terminator');}
 }return {run,get steps(){return steps;}};
};
const runMatrix=function(B,A,F,I,cases){const rows=[];for(const c of cases){const shape=c.input.shape,n=shape.reduce((a,b)=>a*b,1),extent=shape.length?shape[c.axis]:1,inner=shape.slice(c.axis+1).reduce((a,b)=>a*b,1),outer=n&&extent?n/(extent*inner):0;const x=F.logical(c.input,c.dtype),g=F.logical(c.seed,c.dtype),y=Array(n).fill(0n);if(!shape.length)y[0]=x[0];else for(let o=0;o<outer;o++)for(let j=0;j<inner;j++){let acc=F.params(4).one;for(let k=0;k<extent;k++){const at=o*extent*inner+j+k*inner;acc=F.binary(acc,F.widen(x[at],c.dtype),4,3);y[at]=F.narrow(acc,c.dtype);}}const results=[];for(const bodies of [B,A]){const arrays={1:x.slice(),2:y.slice(),3:g.slice(),4:Array(n).fill(0n)};let steps=0;if(n<=1||extent===1)arrays[4]=g.slice();else {const vm=I(bodies,F,arrays);for(let o=0;o<outer;o++)for(let j=0;j<inner;j++){const first=o*extent*inner+j,r=vm.run('cumprodad3845_lane',[0n,1n,2n,3n,4n,BigInt(first),BigInt(extent),BigInt(inner),BigInt(c.dtype)]);if(r!==1n)throw Error('lane return '+c.index+' '+r);}steps=vm.steps;}if(arrays[1].some((v,k)=>v!==x[k])||arrays[2].some((v,k)=>v!==y[k])||arrays[3].some((v,k)=>v!==g[k]))throw Error('source write');results.push({hex:arrays[4].map(v=>F.hex(v,c.dtype)).join(''),steps});}const w=c.dtype===4?16:8,diffs=[];for(let k=0;k<n;k++)if(results[0].hex.slice(k*w,(k+1)*w)!==results[1].hex.slice(k*w,(k+1)*w))diffs.push(k);rows.push({index:c.index,name:c.name,kind:c.kind,dtype:c.dtype,shape,axis:c.axis,extent,inner,numel:n,changed_words:diffs,old:results[0],after:results[1]});}return rows;};
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const args=process.argv.slice(2);if(args.length!==2)throw Error('usage: node replay-model.mjs ORIGINAL_DIAGNOSTIC_JSON OUTPUT_JSON');
const here=path.dirname(new URL(import.meta.url).pathname),pkg=path.join(here,'source-package');
const read=p=>fs.readFileSync(p,'utf8'),pin=s=>({bytes:Buffer.byteLength(s),sha256:crypto.createHash('sha256').update(s).digest('hex')});
const diagnostic=read(args[0]),casesRaw=read(path.join(here,'cases240.json')),oldRaw=read(path.join(pkg,'basis-functions.hepta')),newRaw=read(path.join(pkg,'after-functions.hepta'));
const recorded=JSON.parse(read(path.join(here,'source-model-report.json')));
for(const [key,raw] of Object.entries({cases:casesRaw,original_diagnostic:diagnostic,original_functions:oldRaw,after_functions:newRaw}))if(JSON.stringify(pin(raw))!==JSON.stringify(recorded.input_pins[key]))throw Error('input pin '+key);
const bodies=s=>Object.fromEntries([...s.matchAll(/^fn ([^(]+)\([^]*?^end\n?/gm)].map(m=>[m[1],m[0]]));
const results=runMatrix(bodies(oldRaw),bodies(newRaw),floatingModel(),interpret,JSON.parse(casesRaw).cases),D=JSON.parse(diagnostic);
const changed=[];for(const r of results){const expected=recorded.rows.find(x=>x.index===r.index);if(JSON.stringify(pin(r.old.hex))!==JSON.stringify(expected.old)||JSON.stringify(pin(r.after.hex))!==JSON.stringify(expected.after))throw Error('whole result pin '+r.index);if(r.changed_words.length){const d=D.differences.find(x=>x.index===r.index&&x.path.join('/')==='observations/3/tensor/logical_hex');if(!d||r.old.hex!==d.native||r.after.hex!==d.reference)throw Error('native/reference '+r.index);changed.push(r.index);}}
if(JSON.stringify(changed)!=='[95,207]'||results.length!==240)throw Error('matrix');
const report={schema:'cumprod-final-product-model-reproduction-v1',status:'SOURCE_MODEL_PASS',cases:240,changed_cases:changed,all_result_pins_equal:true,original_diagnostic:pin(diagnostic),native_execution:false};fs.writeFileSync(args[1],JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(report));
