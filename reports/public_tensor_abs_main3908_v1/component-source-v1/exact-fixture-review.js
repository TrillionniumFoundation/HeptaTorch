function reviewAbsoluteValueFixtureArithmetic(fixtureRaw,U) {
 const f=JSON.parse(fixtureRaw),checks=[],counts={cases:0,actions:0,captures:0,arithmetic:0,words:0};
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 const data=new DataView(new ArrayBuffer(4));
 function word(value){data.setFloat32(0,value,true);return data.getUint32(0,true);}
 function number(w){data.setUint32(0,w,true);return data.getFloat32(0,true);}
 function rational(w){const sign=w>>>31,ex=(w>>>23)&255,m=w&0x7fffff;if(ex===255)throw Error("finite fixture only");return{n:BigInt(ex?m|0x800000:m)*(sign?-1n:1n),e:ex?ex-150:-149,negativeZero:sign===1&&ex===0&&m===0};}
 function pack(q){
  if(q.n===0n)return q.negativeZero?0x80000000:0;
  let n=q.n<0n?-q.n:q.n,e=q.e,sign=q.n<0n?0x80000000:0;
  while((n&1n)===0n){n>>=1n;e++;}
  const bits=n.toString(2).length,ex=bits-1+e;
  need(ex>=-126&&ex<=127&&bits<=24,"finite fixture arithmetic exactly representable as binary32");
  return (sign|((ex+127)<<23)|Number((n<<BigInt(24-bits))&0x7fffffn))>>>0;
 }
 function add(a,b){
  counts.arithmetic++;
  const x=rational(a),y=rational(b),e=Math.min(x.e,y.e);
  return pack({n:(x.n<<BigInt(x.e-e))+(y.n<<BigInt(y.e-e)),e,negativeZero:x.n===0n&&y.n===0n&&x.negativeZero&&y.negativeZero});
 }
 function mul(a,b){counts.arithmetic++;const x=rational(a),y=rational(b);return pack({n:x.n*y.n,e:x.e+y.e,negativeZero:((a^b)>>>31)===1});}
 function negate(a){counts.arithmetic++;return(a^0x80000000)>>>0;}
 function absolute(a){
  counts.arithmetic++;const x=rational(a);
  return pack({n:x.n<0n?-x.n:x.n,e:x.e,negativeZero:false});
 }
 function absContribution(g,x){
  const input=rational(x);
  return input.n===0n?mul(g,0):input.n<0n?negate(g):g;
 }
 function rawExpected(ex){
  const raw=ex.values.map(word);
  if(ex.values_binary32_hex!==undefined){
   need(/^(?:[0-9a-f]{8})*$/.test(ex.values_binary32_hex)&&ex.values_binary32_hex.length===raw.length*8,"whole expected zero-sign hex");
   for(let i=0;i<raw.length;i++){const h=ex.values_binary32_hex.slice(i*8,i*8+8);const w=parseInt(h.slice(6,8)+h.slice(4,6)+h.slice(2,4)+h.slice(0,2),16)>>>0;
    need(raw[i]===w,"expected number token and whole binary32 hex agree");raw[i]=w;}
  }return raw;
 }
 function equalExpected(n,ex,label){need(JSON.stringify(n.shape)===JSON.stringify(ex.shape)&&n.requires===ex.requires_grad,label+" full shape and grad domain");const w=rawExpected(ex);need(n.values.length===w.length,label+" full count");for(let i=0;i<w.length;i++){counts.words++;need(n.values[i]===w[i],label+" exact word "+i);}counts.captures++;}
 function contribution(map,n,value){if(!n.requires)return;if(!map.has(n))map.set(n,value.slice());else map.set(n,map.get(n).map((x,i)=>add(x,value[i])));}
 function backward(root,seed,bindings,retained){
  const sorted=[],seen=new Set();function walk(n){if(seen.has(n))return;seen.add(n);for(const p of n.parents)walk(p);sorted.push(n);}walk(root);
  need(root.requires,"backward tracked root");const incoming=new Map();incoming.set(root,seed?seed.values.slice():[0x3f800000]);
  for(const n of sorted.reverse()){
   const g=incoming.get(n);if(!g)continue;need(g.length===n.values.length,"complete incoming vector");
   if(n.op==="create"||retained.has(n)){
    const old=bindings.get(n),values=old?old.values.map((x,i)=>add(x,g[i])):g.slice();
    bindings.set(n,{op:"gradient",values,shape:n.shape.slice(),requires:false,parents:[]});
   }
   if(n.op==="abs")contribution(incoming,n.parents[0],g.map((w,i)=>absContribution(w,n.parents[0].values[i])));
   else if(n.op==="neg")contribution(incoming,n.parents[0],g.map(negate));
   else if(n.op==="add"){contribution(incoming,n.parents[0],g);contribution(incoming,n.parents[1],g);}
   else if(n.op==="mul"){contribution(incoming,n.parents[0],g.map((w,i)=>mul(w,n.parents[1].values[i])));contribution(incoming,n.parents[1],g.map((w,i)=>mul(w,n.parents[0].values[i])));}
   else if(n.op==="sum")contribution(incoming,n.parents[0],n.parents[0].values.map(()=>g[0]));
   else if(n.op==="matmul"){
    const [a,b]=n.parents,[m,k]=a.shape,ncols=b.shape[1],ga=Array(m*k).fill(0),gb=Array(k*ncols).fill(0);
    for(let i=0;i<m;i++)for(let j=0;j<k;j++)for(let z=0;z<ncols;z++)ga[i*k+j]=add(ga[i*k+j],mul(g[i*ncols+z],b.values[j*ncols+z]));
    for(let i=0;i<k;i++)for(let j=0;j<ncols;j++)for(let z=0;z<m;z++)gb[i*ncols+j]=add(gb[i*ncols+j],mul(a.values[z*k+i],g[z*ncols+j]));
    contribution(incoming,a,ga);contribution(incoming,b,gb);
   }else need(n.op==="create","known finite backward operation");
  }
 }
 const cases=[];
 for(const c of f.cases.slice(40)){
  const objects=new Map(),bindings=new Map(),retained=new Set(),observations=[];let count=0;
  for(const a of c.actions){
   let result=null;const get=id=>{need(objects.has(id),c.name+" existing role "+id);return objects.get(id);};const label=c.name+"/"+count+"/"+a.op;
   if(a.op==="create"){need(a.shape.reduce((n,v)=>n*v,1)===a.values.length,label+" geometry");result={op:"create",shape:a.shape.slice(),values:a.values.map(word),requires:a.requires_grad,parents:[]};objects.set(a.id,result);}
   else if(["abs","neg","add","mul","sum","matmul"].includes(a.op)){
    const ps=a.op==="abs"||a.op==="neg"||a.op==="sum"?[get(a.input)]:[get(a.left),get(a.right)];let shape,values;
    if(a.op==="abs"){shape=ps[0].shape.slice();values=ps[0].values.map(absolute);}
    else if(a.op==="neg"){shape=ps[0].shape.slice();values=ps[0].values.map(negate);}
    else if(a.op==="add"||a.op==="mul"){
     need(JSON.stringify(ps[0].shape)===JSON.stringify(ps[1].shape),label+" finite equal-shape case");
     shape=ps[0].shape.slice();values=ps[0].values.map((w,i)=>(a.op==="add"?add:mul)(w,ps[1].values[i]));
    }else if(a.op==="sum"){shape=[];values=[ps[0].values.reduce(add,0)];}
    else {
     const [x,y]=ps;need(x.shape.length===2&&y.shape.length===2&&x.shape[1]===y.shape[0],label+" actual rank2 product");
     const [m,k]=x.shape,n=y.shape[1];shape=[m,n];values=[];
     for(let i=0;i<m;i++)for(let j=0;j<n;j++){let v=0;for(let z=0;z<k;z++)v=add(v,mul(x.values[i*k+z],y.values[z*n+j]));values.push(v);}
    }
    result={op:a.op,shape,values,requires:ps.some(p=>p.requires),parents:ps};objects.set(a.id,result);
   }else if(a.op==="retain_grad"){const n=get(a.target);need(n.requires&&n.op==="matmul",label+" existing retained domain");retained.add(n);}
   else if(a.op==="backward"){const root=get(a.root);need(!root.freed,label+" graph not already freed");backward(root,a.seed===null?null:get(a.seed),bindings,retained);if(!a.retain_graph)root.freed=true;}
   else if(a.op==="grad"){const target=get(a.target);result=bindings.get(target)||null;if(a.expected===null)need(result===null,label+" absent complete gradient");else{need(result!==null,label+" present complete gradient");objects.set(a.id,result);}}
   else if(a.op==="same_grad")need(bindings.get(get(a.target))===get(a.existing),label+" current binding wrapper");
   else if(a.op==="clear")bindings.delete(get(a.target));
   else if(a.op==="capture")result=get(a.target);
   else if(a.op==="close"){for(const id of a.targets){get(id);objects.delete(id);}}
   else if(a.op==="forget"){get(a.target);objects.delete(a.target);}
   else if(a.op==="collect"){}
   else throw Error("unmodeled finite abs action "+a.op);
   if(a.expected!==undefined&&a.expected!==null){need(result!==null,label+" result captured");equalExpected(result,a.expected,label);observations.push({ordinal:count,operation:a.op,shape:result.shape.slice(),requires_grad:result.requires,complete_binary32_words:result.values.slice()});}
   count++;counts.actions++;
  }
  need(objects.size===0,c.name+" all public roles explicitly released in fixture");
  counts.cases++;cases.push({name:c.name,actions:count,observations});
 }
 need(counts.cases===8&&counts.actions===100&&counts.captures===57,"entire eight-case finite arithmetic population");
 return {schema:"heptatorch.public.tensor-abs-exact-fixture-arithmetic-source.v1",
  status:"PASS_EXACT_FINITE_ABS_FIXTURE_ARITHMETIC_ONLY",fixture:U.identity(fixtureRaw),counts,complete_cases:cases,complete_checks:checks,
  numeric_model:"exact signed dyadic addition and multiplication with exact representability; finite absolute value and sign derivative, positive-zero subgradient multiplied by upstream; negation and finite rank2 product; source fixture interpretation",
  actual_HIA_executed:false,actual_native_executed:false,Torch_executed:false,Python_executed:false,
  native_lifecycle_or_runtime_qualified:false,actual_signed_zero_reference_and_native_still_required:true};
}