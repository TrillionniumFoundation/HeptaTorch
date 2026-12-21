"use strict";
// SOURCE-only execution of the actual five HIA bodies using a bounded interpreter.
// Floating helpers and tensor memory are explicitly NON_NATIVE JavaScript models.
// This tests arithmetic order, not native ABI, Owner, allocation, Saved, or dispatch admission.
function runMseHiaArithmeticPeer(packet) {
 const MASK=(1n<<64n)-1n, checks=[], cases=[],functions={},validation_counts={};
 function guard(v,label){if(!v)need(false,label);validation_counts[label]=(validation_counts[label]||0)+1;}
 function need(v,label){checks.push({label,pass:!!v});if(!v){const e=new Error(label);e.complete_partial_result={checks,cases};throw e;}}
 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));let transition=false;
   const read=x=>{if(!v.has(x))throw Error("unbound "+x);return v.get(x);},as=x=>x?x.split(",").map(read):[];
   for(const line of b.lines){let m;if((m=/^  ret\(([^)]*)\)$/.exec(line)))return read(m[1]);
    if((m=/^  jump ([^(]+)\(([^)]*)\)$/.exec(line))){block=m[1];values=as(m[2]);transition=true;break;}
    if((m=/^  branch ([^ ]+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){const q=read(m[1]);block=q?m[2]:m[4];values=as(q?m[3]:m[5]);transition=true;break;}
    m=/^  ([^:]+):[^ ]+ = ([^(]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unsupported actual HIA line "+line);const a=as(m[3]),op=m[2];let r;
    if(op==="const")r=BigInt(/^\{"value":([0-9]+)\}$/.exec(m[4])[1]);
    else if(op==="call")r=invoke(JSON.parse(m[4]).function,a,s);
    else if(op==="compare.eq")r=a[0]===a[1];else if(op==="compare.ne")r=a[0]!==a[1];else if(op==="compare.lt")r=a[0]<a[1];else if(op==="compare.le")r=a[0]<=a[1];else if(op==="compare.gt")r=a[0]>a[1];else if(op==="compare.ge")r=a[0]>=a[1];
    else if(op==="bool.and")r=a[0]&&a[1];else if(op==="bool.or")r=a[0]||a[1];else if(op==="bool.not")r=!a[0];
    else if(op==="bit.or")r=a[0]|a[1];else if(op==="bit.and")r=a[0]&a[1];
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;else if(op==="int.div.checked"){if(a[1]===0n)throw Error("NON_NATIVE divide by zero");r=a[0]/a[1];}
    else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("NON_NATIVE shift range");r=(a[0]<<a[1])&MASK;}else if(op==="int.shr.checked"){if(a[1]>=64n)throw Error("NON_NATIVE shift range");r=a[0]>>a[1];}
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 }

 for(const row of packet.additions)functions[row.name]=parseFunction(row.name,row.body);
 need(packet.additions.length===5,"five actual arithmetic functions, no replacement of parent code");
 const dv=new DataView(new ArrayBuffer(8));
 const bits=x=>{dv.setFloat64(0,x,true);return dv.getBigUint64(0,true);};
 const number=x=>{dv.setBigUint64(0,x,true);return dv.getFloat64(0,true);};
 const hex=x=>x.toString(16).padStart(16,"0");
 function state(x,y,g=1){
  return{nodes:new Map([[1n,x.map(bits)],[2n,y.map(bits)],[3n,[bits(g)]]]),next:4n,error:0n,steps:0,reads:0,writes:0,allocations:0};
 }
 function external(name,a,s){
  if(name==="tget"){s.reads++;const v=s.nodes.get(a[1]);guard(!!v&&a[2]>=0n&&a[2]<BigInt(v.length),"bounded NON_NATIVE tensor word");return v[Number(a[2])];}
  if(name==="add64")return bits(number(a[0])+number(a[1]));
  if(name==="half_addsub_f64"){guard(a[2]===2n&&a[3]===0n,"actual square/gradient uses left-minus-right");return bits(number(a[0])-number(a[1]));}
  if(name==="half_mul_f64"){guard(a[2]===0n,"actual multiplication original operand order");return bits(number(a[0])*number(a[1]));}
  if(name==="half_div_f64")return bits(number(a[0])/number(a[1]));
  if(name==="integer_i64_to_f64")return bits(Number(BigInt.asIntN(64,a[0])));
  if(name==="dptr")return a[1]*1024n;
  if(name==="getw"){guard(a[1]%1024n===8n,"contribution reads full count field");return BigInt(s.nodes.get(a[1]/1024n).length);}
  if(name==="f64ad_empty_like"){const id=s.next++;s.nodes.set(id,Array(s.nodes.get(a[1]).length).fill(0n));s.allocations++;return id;}
  if(name==="taddr")return 1000000000n+a[1]*1000000n+a[2]*8n;
  if(name==="typed_store"){guard(a[2]===8n,"contribution stores eight bytes");const q=a[1]-1000000000n,id=q/1000000n,i=Number(q%1000000n/8n),v=s.nodes.get(id);guard(!!v&&i>=0&&i<v.length,"bounded NON_NATIVE output");v[i]=a[3];s.writes++;return 1n;}
  if(name==="terror"){if(s.error===0n)s.error=a[1];return 0n;}
  throw new Error("unsupported arithmetic external "+name);
 }
 // Independent transcription of C++ multi_row_sum's chunk/carry algorithm.
 function cppMulti(count,value){
  if(count===0)return 0;
  const power=Math.max(4,Math.floor(Math.ceil(Math.log2(count))/4)),step=2**power,mask=step-1;
  const acc=[0,0,0,0];let i=0;
  while(i+step<=count){
   for(let j=0;j<step;j++,i++)acc[0]+=value(i);
   for(let j=1;j<4;j++){acc[j]+=acc[j-1];acc[j-1]=0;if((i & (mask*2**(j*power)))!==0)break;}
  }
  for(;i<count;i++)acc[0]+=value(i);
  for(let j=1;j<4;j++)acc[0]+=acc[j];
  return acc[0];
 }
 function cppMean(x,y,width){
  const n=x.length,square=i=>{const d=x[i]-y[i];return d*d;};
  if(n<width){
   const k=Math.floor(n/4),p=Array.from({length:4},(_,j)=>cppMulti(k,i=>square(4*i+j)));
   for(let i=4*k;i<n;i++)p[0]+=square(i);
   for(let j=1;j<4;j++)p[0]+=p[j];
   return (0+p[0])/n;
  }
  const vectors=Math.floor(n/width),k=Math.floor(vectors/4);
  const p=Array.from({length:4},(_,j)=>Array.from({length:width},(_,lane)=>cppMulti(k,i=>square((4*i+j)*width+lane))));
  for(let i=4*k;i<vectors;i++)for(let lane=0;lane<width;lane++)p[0][lane]+=square(i*width+lane);
  for(let j=1;j<4;j++)for(let lane=0;lane<width;lane++)p[0][lane]+=p[j][lane];
  let sum=0;for(let i=vectors*width;i<n;i++)sum+=square(i);
  for(let lane=0;lane<width;lane++)sum+=p[0][lane];
  return (0+sum)/n;
 }
 function eqWord(actual,expected){return Number.isNaN(number(actual))&&Number.isNaN(expected)?true:actual===bits(expected);}
 const lengths=[0,1,2,3,4,5,7,8,9,15,16,17,31,32,33,63,64,65,255,256,257,513];
 for(const width of [4,8])for(const n of lengths){
  const x=Array.from({length:n},(_,i)=>i===0?2**27:(i%5-2)/4),y=Array.from({length:n},(_,i)=>i%3/8);
  const s=state(x,y),actual=invoke("mse_f64_v1_mean_word",[s,1n,2n,BigInt(n),BigInt(width)],s),expected=cppMean(x,y,width);
  cases.push({name:"actual_mean_body",width,N:n,actual_word:hex(actual),source_oracle_word:hex(bits(expected)),NaN_payload_compared:false,steps:s.steps,reads:s.reads,error:s.error.toString()});
  need(s.error===0n&&eqWord(actual,expected),"actual mean matches independent C++ source order width "+width+" N "+n);
 }
 // Exercise each carry level directly without a large public-case population.
 for(const n of [16,17,256,257,4096,4097]){
  const base=2,stride=3,size=base+(n-1)*stride+1,x=Array.from({length:size},(_,i)=>i===base?2**27:(i%7-3)/8),y=Array(size).fill(0),s=state(x,y);
  const actual=invoke("mse_f64_v1_cascade_lane",[s,1n,2n,BigInt(base),BigInt(stride),BigInt(n)],s);
  const expected=cppMulti(n,i=>{const d=x[base+i*stride]-y[base+i*stride];return d*d;});
  cases.push({name:"actual_cascade_body",N:n,base,stride,actual_word:hex(actual),source_oracle_word:hex(bits(expected)),steps:s.steps});
  need(eqWord(actual,expected),"actual cascade chunk/carry level N "+n);
 }
 const gradients=[
 {name:"scalar-overflow",x:[2**1023],y:[0],g:2**-1023},
 {name:"equal-zero",x:[1],y:[1],g:1},
 {name:"signed-zeros",x:[0,-0],y:[-0,0],g:1},
 {name:"third-rounding",x:[0.1,-0.2,0.3],y:[-0.4,0.5,-0.6],g:0.7},
 {name:"negative-seed",x:[1,2,-1,0.5],y:[0,1,-2,-0.5],g:-0.5},
 {name:"empty",x:[],y:[],g:1}
 ];
 for(const c of gradients)for(const side of [0,1]){
  const s=state(c.x,c.y,c.g),result=invoke("mse_f64_v1_contribution",[s,1n,2n,3n,BigInt(side)],s),actual=s.nodes.get(result);
  const left=side?c.y:c.x,right=side?c.x:c.y,expected=left.map((v,i)=>(2/left.length)*(v-right[i])*c.g);
  cases.push({name:"actual_contribution_body",case:c.name,side,actual_words:actual.map(hex),source_oracle_words:expected.map(x=>hex(bits(x))),writes:s.writes,allocations:s.allocations});
  need(s.error===0n&&actual.length===expected.length&&actual.every((x,i)=>eqWord(x,expected[i])),"actual independent gradient order "+c.name+" side "+side);
 }
 for(const [name,count,width] of [["width0",1,0],["width2",1,2],["width16",1,16],["count-over-cap",16777217,4]]){
  const s=state([],[]),result=invoke("mse_f64_v1_mean_word",[s,1n,2n,BigInt(count),BigInt(width)],s);
  cases.push({name:"actual_refusal_"+name,result:result.toString(),error:s.error.toString(),reads:s.reads});
  need(result===0n&&s.error===7n&&s.reads===0,"invalid bound rejected before tensor read "+name);
 }
 const s=state([1],[0]);const invalid=invoke("mse_f64_v1_contribution",[s,1n,2n,3n,2n],s);
 cases.push({name:"actual_refusal_side2",result:invalid.toString(),error:s.error.toString(),reads:s.reads});
 need(invalid===0n&&s.error===9n&&s.reads===0,"side2 rejected before reads");
 return{schema:"heptatorch.f64-mse.actual-arithmetic-body.NON_NATIVE-peer.v1",status:"PASS_FINITE_SOURCE_ARITHMETIC_MODELS",checks:checks.length,cases:cases.length,complete_cases:cases,complete_checks:checks,validation_counts,actual_HIA_bodies_interpreted:packet.additions.map(x=>({name:x.name,identity:x.identity,ABI:x.ABI})),external_arithmetic:"Explicit JavaScript IEEE binary64 stubs; original HIA floating helper implementation not executed",source_only:true,Torch_executed:false,native_executed:false,Owner_Saved_opcode16_integration_reviewed:false,parallel_reduction_or_actual_CPU_dispatch_qualified:false};
}
