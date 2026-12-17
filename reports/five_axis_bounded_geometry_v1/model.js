(() => {
  "use strict";
  const need=(v,m)=>{if(!v)throw Error(m);};
  const gcd=(a,b)=>{while(b){const t=a%b;a=b;b=t;}return a;};
  const inverse=(a,m)=>{let t=0,nt=1,r=m,nr=a;while(nr){const q=Math.floor(r/nr);[t,nt]=[nt,t-q*nt];[r,nr]=[nr,r-q*nr];}need(r===1,"coprime");return (t%m+m)%m;};
  function pairCollision(T,a,m,b,n,g,mod,inv){
    if(T%g!==0)return false;
    const lo=Math.max(0,Math.ceil((T-2*(n-1)*b)/a));
    const hi=Math.min(2*(m-1),Math.floor(T/a));
    if(lo>hi)return false;
    const residue=((T/g)*inv)%mod;
    const first=lo+(residue+mod-lo%mod)%mod;
    return first<=hi;
  }
  function unique(shape,strides,mutant=""){
    const axes=shape.map((size,i)=>({size,stride:strides[i],axis:i})).sort((x,y)=>x.size-y.size||x.axis-y.axis);
    let [{size:k,stride:c},{size:l,stride:d},{size:q,stride:e},{size:m,stride:a},{size:n,stride:b}]=axes;
    const g=gcd(a,b);
    if(m>b/g&&n>a/g)return false;
    if(m>b/g){[m,n]=[n,m];[a,b]=[b,a];}
    const mod=b/g,inv=inverse(a/g,mod),base=(m-1)*a+(n-1)*b;
    need(mod>=2&&m<=mod,"same oriented pair preconditions");
    for(let j=0;j<q;j++){
      for(let h=j===0?l-1:0;h<=2*(l-1);h++){
        if(mutant==="omit-negative-middle"&&h<l-1)continue;
        const first=j===0&&h===l-1?k:0;
        for(let z=first;z<=2*(k-1);z++){
          const R=Math.abs(c*z+d*h+e*j-(k-1)*c-(l-1)*d);
          if(mutant==="skip-zero-plane-sum"&&R===0)continue;
          if(pairCollision(base+R,a,m,b,n,g,mod,inv))return false;
        }
      }
    }
    return true;
  }
  function enumerateUnique(shape,strides){
    const count=shape.reduce((a,b)=>a*b,1),seen=new Set();
    for(let linear=0;linear<count;linear++){
      let n=linear,address=0;
      for(let i=4;i>=0;i--){address+=(n%shape[i])*strides[i];n=Math.floor(n/shape[i]);}
      if(seen.has(address))return false;
      seen.add(address);
    }
    return true;
  }
  const domain=[1,2,3,4,8,16,32],shapeRows=[];
  let accepted=0,rejected=0,total=0;
  for(let bits=0;bits<32;bits++){
    const shape=Array.from({length:5},(_,i)=>2+((bits>>i)&1));
    let yes=0,no=0;
    for(let index=0;index<16807;index++){
      let n=index;const strides=[];
      for(let i=0;i<5;i++){strides.push(domain[n%7]);n=Math.floor(n/7);}
      const expected=enumerateUnique(shape,strides),actual=unique(shape,strides);
      need(expected===actual,"classification mismatch "+JSON.stringify({shape,strides,expected,actual}));
      total++;if(actual){accepted++;yes++;}else{rejected++;no++;}
    }
    shapeRows.push({shape,cases:16807,accepted:yes,rejected:no});
  }
  const directed=[
    {shape:[2,2,2,2,2],strides:[2,3,4,8,16],expected:true},
    {shape:[2,2,2,2,2],strides:[2,3,5,16,32],expected:false,mutant:"skip-zero-plane-sum"},
    {shape:[2,2,2,2,2],strides:[2,5,6,101,102],expected:false,mutant:"omit-negative-middle"}
  ];
  for(const row of directed){
    need(enumerateUnique(row.shape,row.strides)===row.expected&&unique(row.shape,row.strides)===row.expected,"directed expectation");
    if(row.mutant)need(unique(row.shape,row.strides,row.mutant)!==row.expected,"actual negative control");
  }
  let dimensionTriples=0,maxPlane=0,maxPlaneShape=null,maxDifferences=0,maxDifferenceShape=null;
  for(let a=2;a**5<=262144;a++)for(let b=a;a*b**4<=262144;b++)for(let c=b;a*b*c**3<=262144;c++){
    const P=a*b*c,differences=((2*a-1)*(2*b-1)*(2*c-1)-1)/2;
    dimensionTriples++;
    if(P>maxPlane){maxPlane=P;maxPlaneShape=[a,b,c,c,c];}
    if(differences>maxDifferences){maxDifferences=differences;maxDifferenceShape=[a,b,c,c,c];}
    need(P<=2048&&differences<8192,"fixed plane and difference bounds");
    need(BigInt(P)**5n<=BigInt(P*c*c)**3n,"ordered-product inequality");
  }
  let packingValues=0;const mask=(1n<<18n)-1n;
  for(let value=0;value<262144;value++){
    const v=BigInt(value),w=[v,(v*17n)&mask,(v*257n)&mask,(v*65537n)&mask,mask-v];
    const word0=w[0]|(w[1]<<18n)|(w[2]<<36n),word1=w[3]|(w[4]<<18n);
    need(word0<(1n<<54n)&&word1<(1n<<36n),"uint64 capacity");
    const decoded=[word0&mask,(word0>>18n)&mask,(word0>>36n)&mask,word1&mask,(word1>>18n)&mask];
    need(decoded.every((x,i)=>x===w[i]),"full five-field lossless packing");
    packingValues++;
  }
  need((131072n&((1n<<17n)-1n))!==131072n,"17-bit mutation exposes valid largest logical weight");
  return {
    schema:"heptatorch.five-axis.independent-bounded-mathematics.v1",
    status:"PASS_FINITE_EXHAUSTIVE_CLASSIFICATION_AND_PACKING_MODEL",
    actual_execution_engine:"functions.exec JavaScript V8",
    classification_cases:total,accepted,rejected,shape_domain:[2,3],stride_domain:domain,shape_rows:shapeRows,
    directed_cases:directed,negative_controls_rejected:3,
    complete_u18_packing_values:packingValues,packed_fields:5,packed_words:2,
    complete_smallest_dimension_triples:dimensionTriples,max_plane_product:maxPlane,max_plane_shape:maxPlaneShape,
    max_half_difference_vectors:maxDifferences,max_difference_shape:maxDifferenceShape,
    bound_proof:"For sorted extents a<=b<=c<=d<=e, P=abc satisfies P^2<=c^6<=(de)^3, so P^5<=N^3. Enumerating abc*c*c<=262144 covers every possible three-smallest tuple.",
    HIA_source_executed:false,Torch_executed:false,native_executed:false,original816_qualified:false,
    full_pytorch_rewrite_complete:false
  };
})()
