function runScalarBroadcastModel(I) {
  const checks=[],failures=[],observations=[],calls=new Map();
  function need(value,label,detail){checks.push({label,pass:!!value});if(!value)failures.push({label,detail});}
  const dv=new DataView(new ArrayBuffer(8));
  function bits(x){dv.setFloat64(0,x,false);return dv.getBigUint64(0,false);}
  function number(x){dv.setBigUint64(0,x,false);return dv.getFloat64(0,false);}
  const hx=x=>x.toString(16).padStart(16,"0");
  const equal=(a,b)=>a===b||(Number.isNaN(number(a))&&Number.isNaN(number(b)));
  const add=(a,b)=>bits(number(a)+number(b));
  const mul=(a,b)=>bits(number(a)*number(b));
  const sub=(a,b)=>bits(number(a)-number(b));
  const div=(a,b)=>bits(number(a)/number(b));
  const MASK=(1n<<64n)-1n;
  const funcs=new Map();
  for(const raw of I.bodies){
    const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)/.exec(raw);
    if(!h)throw Error("body header");
    const blocks=new Map([...raw.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end$)/gm)].map(m=>[m[1],{parameters:m[2]?m[2].split(",").map(p=>p.split(":")[0]):[],lines:m[3].trimEnd().split("\n")}]));
    funcs.set(h[1],{raw,entry:h[5],blocks});
  }
  let S=null,steps=0;
  function reset(){S={tensors:new Map(),memory:new Map(),addresses:new Map(),next:100n,error:0n,allocations:0};steps=0;}
  function put(node,off,value){S.memory.set((node*4096n+BigInt(off)).toString(),BigInt(value));}
  function tensor(shape,words,requires=1n,contiguous=true){
    const node=S.next++;const count=shape.reduce((a,b)=>a*b,1);
    if(count!==words.length)throw Error("model tensor count");
    S.tensors.set(node,{shape:shape.slice(),words:words.slice(),requires:BigInt(requires),contiguous});
    put(node,0,shape.length);put(node,8,count);put(node,32,requires);put(node,40,0);
    for(let i=0;i<shape.length;i++)put(node,96+8*i,shape[i]);
    return node;
  }
  function primitive(name,a){
    const s=a[0];
    if(name==="dptr")return a[1]*4096n;
    if(name==="getw")return a[1]===0n?S.error:(S.memory.get(a[1].toString())||0n);
    if(name==="tget"){
      const t=S.tensors.get(a[1]),i=Number(a[2]);if(!t||i<0||i>=t.words.length){S.error=9n;return 0n;}return t.words[i];
    }
    if(name==="taddr"){const key=1000000000000n+a[1]*100000000n+a[2]*8n;S.addresses.set(key.toString(),[a[1],Number(a[2])]);return key;}
    if(name==="typed_store"){
      const target=S.addresses.get(a[1].toString());
      if(a[2]!==8n||!target||target[1]>=S.tensors.get(target[0]).words.length){S.error=9n;return 0n;}
      S.tensors.get(target[0]).words[target[1]]=a[3];return 1n;
    }
    if(name==="gradient_shape_matches"){
      const x=S.tensors.get(a[1]),y=S.tensors.get(a[2]);return x&&y&&JSON.stringify(x.shape)===JSON.stringify(y.shape)?1n:0n;
    }
    if(name==="is_contiguous"||name==="is_dense")return S.tensors.get(a[1])?.contiguous?1n:0n;
    if(name==="integer_pointwise_layout")return 1n;
    if(name==="mse_f64_v1_operand_valid"){
      const t=S.tensors.get(a[1]);return t&&t.shape.length<=4?1n:0n;
    }
    if(name==="mse_f64_v1_forward_graph")return 1n;
    if(name==="typed_descriptor"){
      const rank=Number(a[1]),shape=[];for(let i=0;i<rank;i++)shape.push(Number(S.memory.get((a[2]+BigInt(8*i)).toString())||0n));
      if(a[5]!==4n){S.error=9n;return 0n;}S.allocations++;
      return tensor(shape,Array(shape.reduce((x,y)=>x*y,1)).fill(0n),a[3]);
    }
    if(name==="mse_f64_v1_record"||name==="mse_f64_reduction_v1_record"){
      const [state,out,left,right,lanes,mode]=a;put(out,40,63292);put(out,48,left);put(out,56,right);put(out,168,lanes);put(out,176,mode===undefined?0n:mode);
      return out;
    }
    if(name==="terror"){S.error=a[1];return 0n;}
    if(name==="add64")return add(a[0],a[1]);
    if(name==="half_mul_f64"){if(a[2]!==0n)throw Error("multiply order");return mul(a[0],a[1]);}
    if(name==="half_addsub_f64"){if(a[2]!==2n||a[3]!==0n)throw Error("subtract order");return sub(a[0],a[1]);}
    if(name==="half_div_f64")return div(a[0],a[1]);
    if(name==="integer_i64_to_f64")return bits(Number(a[0]));
    throw Error("unbound primitive "+name);
  }
  function call(name,args){
    calls.set(name,(calls.get(name)||0)+1);
    const f=funcs.get(name);if(!f)return primitive(name,args);
    let block=f.entry,values=args;
    for(;;){
      if(++steps>3000000)throw Error("bounded model steps");
      const b=f.blocks.get(block);if(!b||b.parameters.length!==values.length)throw Error("block arity "+name+":"+block);
      const env=new Map(b.parameters.map((p,i)=>[p,values[i]]));
      function get(v){if(!env.has(v))throw Error("SSA use "+name+":"+v);return env.get(v);}
      function actual(raw){return raw?raw.split(",").map(get):[];}
      let jumped=false;
      for(const line of b.lines){
        let m;
        if((m=/^  (\w+):(\w+) = ([^(]+)\(([^)]*)\)(.*)$/.exec(line))){
          const op=m[3],a=actual(m[4]);let v;
          if(op==="const"){const c=/"value":(\d+)/.exec(m[5]);if(!c)throw Error("const");v=BigInt(c[1]);}
          else if(op==="call"){const c=/"function":"([^"]+)"/.exec(m[5]);v=call(c[1],a);}
          else if(op==="select")v=a[0]?a[1]:a[2];
          else if(op==="compare.eq")v=a[0]===a[1];
          else if(op==="compare.ne")v=a[0]!==a[1];
          else if(op==="compare.le")v=a[0]<=a[1];
          else if(op==="compare.lt")v=a[0]<a[1];
          else if(op==="compare.ge")v=a[0]>=a[1];
          else if(op==="compare.gt")v=a[0]>a[1];
          else if(op==="bool.and")v=a[0]&&a[1];
          else if(op==="bool.or")v=a[0]||a[1];
          else if(op==="bit.and")v=a[0]&a[1];
          else if(op==="bit.or")v=a[0]|a[1];
          else if(op==="int.add.wrap")v=(a[0]+a[1])&MASK;
          else if(op==="int.sub.wrap")v=(a[0]-a[1])&MASK;
          else if(op==="int.mul.wrap")v=(a[0]*a[1])&MASK;
          else if(op==="int.div.checked"){if(a[1]===0n)throw Error("integer zero divisor");v=a[0]/a[1];}
          else if(op==="int.shr.checked"){if(a[1]>=64n)throw Error("shift");v=a[0]>>a[1];}
          else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("shift");v=(a[0]<<a[1])&MASK;}
          else throw Error("unsupported model op "+op);
          env.set(m[1],v);
        } else if((m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){
          const which=get(m[1]);block=which?m[2]:m[4];values=actual(which?m[3]:m[5]);jumped=true;break;
        } else if((m=/^  jump (\w+)\(([^)]*)\)$/.exec(line))){
          block=m[1];values=actual(m[2]);jumped=true;break;
        } else if((m=/^  ret\(([^)]*)\)$/.exec(line)))return actual(m[1])[0];
        else if(line)throw Error("unsupported model line "+line);
      }
      if(!jumped)throw Error("unterminated model block");
    }
  }
  // Separate array formulation of fixed SumKernel.cpp multi_row_sum/row_sum/vectorized_inner_sum.
  function cascade(values){
    const levels=[0n,0n,0n,0n];let bitsCount=0,n=values.length-1;
    while(n>0){bitsCount++;n=Math.floor(n/2);}
    const power=Math.max(4,Math.floor(bitsCount/4)),step=2**power,mask=step-1;let i=0;
    while(i+step<=values.length){
      for(let j=0;j<step;j++,i++)levels[0]=add(levels[0],values[i]);
      for(let level=1;level<4;level++){
        levels[level]=add(levels[level],levels[level-1]);levels[level-1]=0n;
        if((BigInt(i)&(BigInt(mask)<<BigInt(level*power)))!==0n)break;
      }
    }
    for(;i<values.length;i++)levels[0]=add(levels[0],values[i]);
    for(let level=1;level<4;level++)levels[0]=add(levels[0],levels[level]);
    return levels[0];
  }
  function fixedSum(values){
    const width=values.length>=4?4:1,vectorCount=Math.floor(values.length/width),batches=Math.floor(vectorCount/4);
    const partial=Array.from({length:4},(_,group)=>Array.from({length:width},(_,lane)=>{
      const row=[];for(let k=0;k<batches;k++)row.push(values[(k*4+group)*width+lane]);return cascade(row);
    }));
    let i=batches*4;
    for(;i<vectorCount;i++)for(let lane=0;lane<width;lane++)partial[0][lane]=add(partial[0][lane],values[i*width+lane]);
    for(let group=1;group<4;group++)for(let lane=0;lane<width;lane++)partial[0][lane]=add(partial[0][lane],partial[group][lane]);
    let result=0n;
    for(let k=i*width;k<values.length;k++)result=add(result,values[k]);
    if(width===1)result=partial[0][0];else for(const p of partial[0])result=add(result,p);
    return add(0n,result);
  }
  for(const c of I.cases){
    reset();
    const lwords=c.left.map(x=>BigInt("0x"+x)),rwords=c.right.map(x=>BigInt("0x"+x));
    const left=tensor(c.left_shape,lwords,BigInt(c.left_requires??1),c.left_contiguous!==false);
    const right=tensor(c.right_shape,rwords,BigInt(c.right_requires??1),c.right_contiguous!==false);
    const output=call(c.reduction==="mean"?"mse_f64_v1_make":"mse_f64_reduction_v1_make",[S,left,right,c.reduction==="mean"?4n:BigInt(c.reduction==="none"?0:2)]);
    if(c.expected_error!==undefined){
      need(output===0n&&S.error===BigInt(c.expected_error),c.id+": exact refusal",{output:String(output),status:String(S.error)});
      need(S.allocations===0,c.id+": refusal before output allocation");
      observations.push({id:c.id,status:String(S.error),allocations:S.allocations});continue;
    }
    need(output!==0n&&S.error===0n,c.id+": accepted actual candidate make");
    if(!output||S.error)continue;
    const shape=c.left_shape.length===0?c.right_shape:c.left_shape, count=shape.reduce((x,y)=>x*y,1);
    const a=Array.from({length:count},(_,i)=>lwords[c.left_shape.length?i:0]);
    const b=Array.from({length:count},(_,i)=>rwords[c.right_shape.length?i:0]);
    const squares=a.map((x,i)=>{const d=sub(x,b[i]);return mul(d,d);});
    const wantOutput=c.reduction==="none"?squares:[c.reduction==="sum"?fixedSum(squares):div(fixedSum(squares),bits(count))];
    const out=S.tensors.get(output);
    need(JSON.stringify(out.shape)===JSON.stringify(c.reduction==="none"?shape:[]),c.id+": output geometry");
    need(out.words.length===wantOutput.length&&out.words.every((x,i)=>equal(x,wantOutput[i])),c.id+": forward per-word oracle",{got:out.words.map(hx),expected:wantOutput.map(hx)});
    need(out.requires===BigInt((c.left_requires??1)|(c.right_requires??1)),c.id+": original two-parent requires flags");
    const gwords=c.upstream.map(x=>BigInt("0x"+x));const gradient=tensor(out.shape,gwords,0n);
    const gradients=[];
    for(let side=0;side<2;side++){
      if(!(side===0?(c.left_requires??1):(c.right_requires??1))){gradients.push(null);continue;}
      const g=call("mse_f64_reduction_v1_contribution",[S,left,right,gradient,BigInt(side),output]);
      need(g!==0n&&S.error===0n,c.id+": side"+side+" contribution produced");
      if(!g||S.error){gradients.push(null);continue;}
      const targetShape=side===0?c.left_shape:c.right_shape;
      const norm=c.reduction==="mean"?div(bits(2),bits(count)):bits(2);
      const expanded=a.map((x,i)=>{
        const d=side===0?sub(x,b[i]):sub(b[i],x),up=gwords[c.reduction==="none"?i:0];
        return mul(mul(norm,d),up);
      });
      const actual=S.tensors.get(g),isBroadcast=JSON.stringify(c.left_shape)!==JSON.stringify(c.right_shape);
      const expected=targetShape.length===0&&isBroadcast?[fixedSum(expanded)]:expanded;
      need(JSON.stringify(actual.shape)===JSON.stringify(targetShape),c.id+": side"+side+" original parent gradient shape");
      need(actual.words.length===expected.length&&actual.words.every((x,i)=>equal(x,expected[i])),c.id+": side"+side+" direct then sum-to oracle",{got:actual.words.map(hx),expected:expected.map(hx)});
      gradients.push(actual.words.map(hx));
    }
    observations.push({id:c.id,output_shape:out.shape,output:out.words.map(hx),gradients,status:String(S.error),allocations:S.allocations,model_steps:steps});
  }
  return {schema:"heptatorch.f64-mse-scalar-broadcast.non-native-control.v1",status:failures.length?"NON_NATIVE_FAILURE":"NON_NATIVE_PASS",qualification:false,native_executed:false,torch_executed:false,
    scope:"Actual candidate HIA bodies interpreted with explicitly modeled state/allocation/IEEE primitives. This tests geometry and arithmetic call order, not real allocator/Owner/Saved/compiled execution.",
    abstractions:["dptr/getw/tget/taddr/typed_store over bounded synthetic descriptor memory","gradient_shape_matches structural shape oracle","operand_valid and forward_graph accepted synthetic contiguous leaf domain only","typed_descriptor and integer_pointwise_layout synthetic allocator/layout","record helpers synthetic parent/mode metadata; no Saved lifecycle emulation","half_addsub_f64/half_mul_f64/half_div_f64/add64 via ECMAScript binary64, NaN classification only"],
    checks,failures,case_count:I.cases.length,check_count:checks.length,observations,executed_calls:[...calls].sort((a,b)=>a[0]<b[0]?-1:1).map(([name,count])=>({name,count,real_body:funcs.has(name)}))};
}
