function analyze(native,reference) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const norm=(n,e)=>{if(n===0n)return {n:0n,e:0};while((n&1n)===0n){n>>=1n;e++;}return {n,e};};
  const dec=w=>{w>>>=0;let e=(w>>>23)&255,m=BigInt(w&0x7fffff);need(e!==255,"finite analysis input");if(e)m+=1n<<23n;return norm(w>>>31?-m:m,e?e-150:-149);};
  const add=(a,b)=>{let e=Math.min(a.e,b.e);return norm((a.n<<BigInt(a.e-e))+(b.n<<BigInt(b.e-e)),e);};
  const neg=a=>({n:-a.n,e:a.e});
  const mul=(a,b)=>norm(a.n*b.n,a.e+b.e);
  const abs=a=>({n:a.n<0n?-a.n:a.n,e:a.e});
  const cmp=(a,b)=>{let d=add(a,neg(b));return d.n<0n?-1:d.n>0n?1:0;};
  const dyadic=a=>({integer:a.n.toString(),exponent2:a.e});
  let roundings=0;
  function rn(a){
    if(!a.n){roundings++;return 0;}
    let sign=a.n<0n?0x80000000:0,n=a.n<0n?-a.n:a.n,E=n.toString(2).length-1+a.e;
    need(E<=127,"finite model domain");let qexp=Math.max(-149,E-23),shift=a.e-qexp,q;
    if(shift>=0)q=n<<BigInt(shift);else{let k=BigInt(-shift);q=n>>k;let rem=n-(q<<k),half=1n<<(k-1n);if(rem>half||(rem===half&&(q&1n)))q++;}
    let w;if(E<-126){need(q<=1n<<23n,"subnormal");w=Number(q);}else{if(q===1n<<24n){q>>=1n;E++;}need(E<=127&&q>=1n<<23n&&q<1n<<24n,"normal significand");w=((E+127)<<23)|Number(q-(1n<<23n));}
    w=(w|sign)>>>0;
    const magnitude=w&0x7fffffff,target=abs(a),chosen=dec(magnitude),distance=abs(add(target,neg(chosen)));
    for(const other of [magnitude-1,magnitude+1])if(other>=0&&other<0x7f800000){const od=abs(add(target,neg(dec(other)))),c=cmp(distance,od);need(c<=0&&(!(c===0)||(magnitude&1)===0),"independent nearest/even check");}
    roundings++;return w;
  }
  const add32=(a,b)=>rn(add(dec(a),dec(b))),mul32=(a,b)=>rn(mul(dec(a),dec(b)));
  const sub32=(a,b)=>rn(add(dec(a),neg(dec(b)))),fma32=(a,b,c)=>rn(add(mul(dec(a),dec(b)),dec(c)));
  const hw=w=>"0x"+(w>>>0).toString(16).padStart(8,"0");
  const words=s=>{need(s.length%8===0,"hex width");let a=[];for(let i=0;i<s.length;i+=8){let w=0;for(let j=0;j<4;j++)w|=parseInt(s.slice(i+j*2,i+j*2+2),16)<<(j*8);a.push(w>>>0);}return a;};
  const hex=a=>a.map(w=>[0,8,16,24].map(s=>(w>>>s&255).toString(16).padStart(2,"0")).join("")).join("");
  const transpose=(a,r,c)=>Array.from({length:a.length},(_,i)=>a[(i%c)*r+Math.floor(i/c)]);
  function matmul(a,b,m,k,n,label){
    need(a.length===m*k&&b.length===k*n,"matrix shapes");const out=[],trace=[];
    for(let i=0;i<m;i++)for(let j=0;j<n;j++){let acc=0,exact=dec(0),terms=[];
      for(let q=0;q<k;q++){let l=a[i*k+q],r=b[q*n+j],p=mul32(l,r),old=acc;acc=add32(acc,p);let ex=mul(dec(l),dec(r));exact=add(exact,ex);terms.push({left:hw(l),right:hw(r),product:hw(p),product_exact:cmp(dec(p),ex)===0,acc_before:hw(old),acc_after:hw(acc),sum_exact:cmp(dec(acc),add(dec(old),dec(p)))===0});}
      out.push(acc);trace.push({index:out.length-1,terms,result:hw(acc),one_round_exact_sum:hw(rn(exact)),exact_sum:dyadic(exact)});
    }return {words:out,trace,label};
  }
  function vjp(op,g,y,fused){
    need(g.length===y.length&&[14,15].includes(op),"VJP domain");let out=[],trace=[];
    for(let i=0;i<g.length;i++){let v;
      if(op===15){const square=mul32(y[i],y[i]),split=sub32(0x3f800000,square),fm=fma32((y[i]^0x80000000)>>>0,y[i],0x3f800000),d=fused?fm:split;
        v=mul32(g[i],d);trace.push({index:i,saved:hw(y[i]),gradient:hw(g[i]),exact_square:dyadic(mul(dec(y[i]),dec(y[i]))),rounded_square:hw(square),exact_derivative:dyadic(add(dec(0x3f800000),neg(mul(dec(y[i]),dec(y[i]))))),split_derivative:hw(split),fused_derivative:hw(fm),result:hw(v)});
      }else v=mul32(mul32(g[i],sub32(0x3f800000,y[i])),y[i]);
      out.push(v);
    }return {words:out,trace};
  }
  need(native.rows.length===16&&reference.rows.length===16,"all original 16");
  let rows=[],differences=[];
  for(let i=0;i<16;i++){
    const n=native.rows[i],r=reference.rows[i],s=r.spec;
    need(n.name===r.name&&eq(n.spec,s),"case/spec identity");need(eq(s.inputs.a.shape.slice(-2),[2,3])&&eq(s.inputs.b.shape.slice(-2),[3,2])&&eq(s.seed.shape.slice(-2),[2,2]),"fixture dimensions");need(s.inputs.a.shape.slice(0,-2).every(x=>x===1)&&s.inputs.b.shape.slice(0,-2).every(x=>x===1),"batch dimensions");
    for(const name of ["a","b"])need(n.inputs[name].logical_hex===r.inputs[name].logical_hex,"input bits");
    need(n.seed.logical_hex===r.seed.logical_hex,"seed bits");need(n.operations.length===2&&r.operations.length===2,"two graph operators");
    for(let j=0;j<2;j++)need(n.operations[j].tensor.logical_hex===r.operations[j].tensor.logical_hex,"all forward bit equality");
    const a=words(r.inputs.a.logical_hex),b=words(r.inputs.b.logical_hex),seed=words(r.seed.logical_hex),y=words(r.operations.find(x=>x.operation.kind==="unary").tensor.logical_hex);
    let predictions=[];
    for(const fused of [false,true]){
      let ga,gb,v,mm=[];
      if(s.order==="prefix"){
        const dy=matmul(seed,transpose(b,2,3),2,2,3,"seed @ B^T");
        v=vjp(s.unary_operation,dy.words,y,fused);ga=v.words;
        const db=matmul(transpose(y,3,2),seed,3,2,2,"unary(A)^T @ seed");gb=db.words;mm=[dy,db];
      }else{
        need(s.order==="suffix","prefix/suffix");v=vjp(s.unary_operation,seed,y,fused);
        const da=matmul(v.words,transpose(b,2,3),2,2,3,"VJP @ B^T"),db=matmul(transpose(a,3,2),v.words,3,2,2,"A^T @ VJP");ga=da.words;gb=db.words;mm=[da,db];
      }
      const prediction={a:hex(ga),b:hex(gb)};predictions.push({prediction,vjp:v.trace,matmul:mm});
      const wanted=fused?r.cycles[0].gradients:n.gradients;
      for(const name of ["a","b"]){
        need(prediction[name]===wanted[name].logical_hex,(fused?"fused prediction ":"native reproduction ")+n.name+" "+name+" got="+prediction[name]+" expected="+wanted[name].logical_hex);
        for(const state of fused?[r.cycles[1].gradients,r.held]:[n.second_gradients,n.held])need(prediction[name]===state[name].logical_hex,"all second/held words "+n.name);
        need(wanted[name].logical_hex===wanted[name].storage_hex,"entire contiguous gradient storage");
      }
    }
    for(const name of ["a","b"]){const old=words(predictions[0].prediction[name]),cur=words(predictions[1].prediction[name]);for(let j=0;j<old.length;j++)if(old[j]!==cur[j])differences.push({case:n.name,tensor:name,index:j,native:hw(old[j]),oracle:hw(cur[j])});}
    rows.push({name:n.name,order:s.order,rank:s.rank,backward_opcode:s.backward_opcode,operation:s.unary_operation,all_original_inputs_and_forward_equal:true,old_HIA_gradient_words_reproduced:true,fused_derivative_prediction_matches_all_original_Torch_gradient_words:true,first_second_and_held_all_checked:true,unfused:predictions[0],fused:predictions[1]});
  }
  need(differences.length===4,"exact four independently differing words");
  return {schema:"heptatorch.original16.exact-dyadic-tanh-backward-analysis.v1",status:"PASS_EXACT_ORIGINAL_NATIVE_REPRODUCTION_AND_FUSED_REFERENCE_PREDICTION",arithmetic:"Signed BigInt dyadics; every operation round-to-nearest-even verified against adjacent binary32 values",cases:16,roundings_independently_verified:roundings,first_second_and_held_gradient_arrays:96,changed_words_in_first_gradients:differences,rows,Torch_executed:false,native_executed:false,numerical_qualification_granted:false,scope:"Pure arithmetic diagnostic on all fixed original reports. This is not a successor runtime execution or a replacement for the original 192 x 14 comparisons."};
}
export { analyze };
