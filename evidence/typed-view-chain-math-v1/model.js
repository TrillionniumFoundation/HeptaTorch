function runExactViewChainModel() {
  const need=(ok,message)=>{if(!ok)throw Error(message);};
  const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){const t=a%b;a=b;b=t;}return a;};
  const q=(n,d=1n)=>{n=BigInt(n);d=BigInt(d);need(d!==0n,"nonzero denominator");if(d<0n){n=-n;d=-d;}const g=gcd(n,d);return[n/g,d/g];};
  const add=(a,b)=>q(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
  const div=(a,n)=>q(a[0],a[1]*BigInt(n));
  const text=a=>a[1]===1n?String(a[0]):String(a[0])+"/"+String(a[1]);
  const same=(a,b)=>a.length===b.length&&a.every((x,i)=>text(x)===text(b[i]));
  function addresses(g) {
    need(g.shape.length===g.strides.length&&g.shape.length<=64,"rank");
    need(Number.isSafeInteger(g.offset)&&g.offset>=0,"offset");
    need(g.shape.every(n=>Number.isSafeInteger(n)&&n>=0&&n<=64),"finite dimensions");
    need(g.strides.every(n=>Number.isSafeInteger(n)&&n>=0),"nonnegative strides");
    let rows=[g.offset];
    for(let d=0;d<g.shape.length;d++){
      const next=[];
      for(const a of rows)for(let i=0;i<g.shape[d];i++){
        const v=a+i*g.strides[d];need(Number.isSafeInteger(v),"safe address");
        next.push(v);need(next.length<=4096,"finite reference domain");
      }
      rows=next;
    }
    return rows;
  }
  function vjp(input,output,gradient,normalize=true) {
    const ia=addresses(input),oa=addresses(output);
    need(gradient.length===oa.length,"complete output seed");
    const counts=new Map(),sums=new Map();
    for(const a of ia)counts.set(a,(counts.get(a)||0)+1);
    for(let i=0;i<oa.length;i++)sums.set(oa[i],add(sums.get(oa[i])||q(0),gradient[i]));
    return ia.map(a=>normalize?div(sums.get(a)||q(0),counts.get(a)):(sums.get(a)||q(0)));
  }
  function contiguous(g) {
    if(g.shape.some(n=>n===0))return false;
    let stride=1;
    for(let d=g.shape.length-1;d>=0;d--){
      if(g.shape[d]>1&&g.strides[d]!==stride)return false;
      stride*=g.shape[d];
    }
    return true;
  }
  function firstDomain(parent,child) {
    const pa=addresses(parent),ca=addresses(child),visible=new Set(pa);
    return pa.length>0&&ca.length>0&&contiguous(parent)
      &&new Set(ca).size===ca.length&&ca.every(a=>visible.has(a));
  }
  const g=(shape,strides,offset=0)=>({shape,strides,offset}),vec=(...v)=>v.map(x=>q(x));
  const cases=[];
  {
    const leaf=g([1],[1]),parent=g([2],[0]),child=g([1],[1]),seed=vec(1);
    const local=vjp(parent,child,seed),root=vjp(leaf,parent,local);
    const wrong=vjp(leaf,parent,vjp(parent,child,seed,false));
    need(same(local,[q(1,2),q(1,2)])&&same(root,vec(1))&&same(wrong,vec(2)),"overlap input normalization");
    need(!firstDomain(parent,child),"overlapping parent outside first native domain");
    cases.push({id:"overlap-parent-multiplicity",leaf,parent,child,local:local.map(text),root:root.map(text),unnormalized_root:wrong.map(text),first_native_domain:false});
  }
  {
    const leaf=g([3],[1]),parent=g([1],[1],1),child=g([3],[1]);
    const nested=vjp(leaf,parent,vjp(parent,child,vec(1,1,1))),direct=vjp(leaf,child,vec(1,1,1));
    need(same(nested,vec(0,1,0))&&same(direct,vec(1,1,1)),"intermediate visibility projector");
    need(!firstDomain(parent,child),"visible-range escape outside first domain");
    cases.push({id:"intermediate-visible-range",leaf,parent,child,nested:nested.map(text),direct:direct.map(text),first_native_domain:false});
  }
  {
    const leaf=g([4],[1]),parent=g([2],[2]),child=g([2],[1],1);
    const nested=vjp(leaf,parent,vjp(parent,child,vec(1,1))),direct=vjp(leaf,child,vec(1,1));
    need(same(nested,vec(0,0,1,0))&&same(direct,vec(0,1,1,0)),"intermediate holes");
    need(!firstDomain(parent,child),"noncontiguous parent outside first domain");
    cases.push({id:"intermediate-holes",leaf,parent,child,nested:nested.map(text),direct:direct.map(text),first_native_domain:false});
  }
  {
    const leaf=g([5],[1]),parent=g([3],[1],1),child=g([2],[1],2);
    const nested=vjp(leaf,parent,vjp(parent,child,vec(2,-1))),direct=vjp(leaf,child,vec(2,-1));
    need(same(nested,vec(0,0,2,-1,0))&&same(nested,direct),"bounded contiguous chain");
    need(firstDomain(leaf,parent)&&firstDomain(parent,child),"both edges admitted");
    cases.push({id:"bounded-contiguous-chain",leaf,parent,child,nested:nested.map(text),direct:direct.map(text),first_native_domain:true});
  }
  {
    const leaf=g([4],[1]),left=g([2],[1]),right=g([2],[1],1);
    const a=vjp(leaf,left,vec(1,2)),b=vjp(leaf,right,vec(3,4)),total=a.map((x,i)=>add(x,b[i]));
    need(same(total,vec(1,5,4,0)),"two branch contributions");
    need(firstDomain(leaf,left)&&firstDomain(leaf,right),"two distinct legal edges");
    cases.push({id:"shared-leaf-two-branches",leaf,left,right,first:a.map(text),second:b.map(text),total:total.map(text),first_native_domain:true});
  }
  {
    const leaf=g([2],[1]),parent=g([0],[1]),child=g([0],[1]);
    const nested=vjp(leaf,parent,vjp(parent,child,[]));
    need(same(nested,vec(0,0))&&!firstDomain(parent,child),"empty domain explicit");
    cases.push({id:"empty-chain",leaf,parent,child,root:nested.map(text),first_native_domain:false});
  }
  function positiveSubnormalRNE(value,quantumExponent,maxMantissa) {
    need(value[0]>=0n,"positive subnormal reference only");
    const scaled=value[0]*(1n<<BigInt(quantumExponent)),d=value[1];
    let n=scaled/d;const r=scaled%d;
    if(2n*r>d||(2n*r===d&&(n&1n)))n++;
    need(n<=BigInt(maxMantissa),"narrow subnormal reference domain");
    return n;
  }
  const rounding=[];
  for(const [dtype,e,max]of [["Half",24,1023],["BF16",133,127]]){
    const seed=q(1n,1n<<BigInt(e)),half=div(seed,2);
    const piece=positiveSubnormalRNE(half,e,max),direct=positiveSubnormalRNE(seed,e,max);
    need(piece===0n&&direct===1n,"ties-to-even subnormal loss");
    rounding.push({dtype,seed:text(seed),local_exact_half:text(half),each_rounded_local_mantissa:String(piece),sum_of_two_rounded_local_mantissas:String(piece+piece),direct_seed_mantissa:String(direct),actual_Torch_graph_not_measured:true});
  }
  return{schema:"heptatorch.view-chain.exact-rational-design-reference.v1",status:"PASS_EXACT_RATIONAL_MODEL_ONLY",cases,rounding,
    domain:"First proposed native extension: nonempty contiguous immediate parent, nonoverlapping child, every child address visible in its immediate parent.",
    scope:{native_executed:false,Torch_executed:false,compiled_HIA:false,actual_graph_flattening_measured:false,Half_BF16_backend_rounding_measured:false,full_autograd_claimed:false}};
}
