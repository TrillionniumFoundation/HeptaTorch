"use strict";
// Explicitly NON_NATIVE IEEE-754 source models. No Torch, HIA, tool, or decoder calls.
// The reduction model covers small contiguous x86-style F64 rows only (N <= 32,
// ILP 4, hypothetical vector widths 2/4/8). It does not select a real CPU dispatch.
function runFixedTorchMeanMseModels(population) {
  const checks=[], rows=[];
  const dv=new DataView(new ArrayBuffer(8));
  function word(x){dv.setFloat64(0,x,false);return dv.getBigUint64(0,false).toString(16).padStart(16,"0");}
  function number(w){if(!/^[0-9a-f]{16}$/.test(w))throw new Error("bad F64 word");dv.setBigUint64(0,BigInt("0x"+w),false);return dv.getFloat64(0,false);}
  function require(name,ok,observed){checks.push({name,passed:!!ok,observed});if(!ok)throw new Error(name);}
  function leftSum(x){let s=0;for(const v of x)s+=v;return s;}
  function smallSum(x,width){
    if(![2,4,8].includes(width)||x.length>32)throw new Error("outside bounded SOURCE model");
    const n=x.length;
    if(n===0)return 0;
    if(n<width){
      const p=[0,0,0,0], k=Math.floor(n/4);
      for(let i=0;i<k;i++)for(let j=0;j<4;j++)p[j]+=x[4*i+j];
      // multi_row_sum adds three still-zero higher levels for these small sizes.
      for(let j=0;j<4;j++)for(let level=1;level<4;level++)p[j]+=0;
      for(let i=4*k;i<n;i++)p[0]+=x[i];
      for(let j=1;j<4;j++)p[0]+=p[j];
      return 0+p[0]; // CastStoreAccumulate into an output initialized to +0.
    }
    const vectors=Math.floor(n/width), blocks=Math.floor(vectors/4);
    const p=Array.from({length:4},()=>Array(width).fill(0));
    for(let i=0;i<blocks;i++)for(let j=0;j<4;j++)for(let lane=0;lane<width;lane++)p[j][lane]+=x[(4*i+j)*width+lane];
    for(let j=0;j<4;j++)for(let lane=0;lane<width;lane++)for(let level=1;level<4;level++)p[j][lane]+=0;
    for(let i=4*blocks;i<vectors;i++)for(let lane=0;lane<width;lane++)p[0][lane]+=x[i*width+lane];
    for(let j=1;j<4;j++)for(let lane=0;lane<width;lane++)p[0][lane]+=p[j][lane];
    let total=0;
    for(let i=vectors*width;i<n;i++)total+=x[i]; // scalar tail precedes lane fold
    for(let lane=0;lane<width;lane++)total+=p[0][lane];
    return 0+total;
  }
  function mseGradient(x,y,g,n){return (2/n)*(x-y)*g;}
  function compositeGradient(x,y,g,n){const d=x-y,q=g/n;return d*q+d*q;}
  const d=number("7fe0000000000000"),g=number("0008000000000000");
  const direct=mseGradient(d,0,g,1),composite=compositeGradient(d,0,g,1);
  rows.push({name:"normalization_multiplication_order",input_word:word(d),seed_word:word(g),direct_word:word(direct),composite_word:word(composite)});
  require("direct norm*d*g overflows",word(direct)==="7ff0000000000000",word(direct));
  require("composite square VJP stays two",word(composite)==="4000000000000000",word(composite));
  const self=mseGradient(1,1,1,1),target=mseGradient(1,1,1,1),negated=-self;
  rows.push({name:"target_uses_swapped_subtraction",self_word:word(self),target_word:word(target),negated_self_word:word(negated)});
  require("swapped target is +0",word(target)==="0000000000000000",word(target));
  require("negating rounded self is -0",word(negated)==="8000000000000000",word(negated));
  const max=number("7fefffffffffffff");
  rows.push({name:"mean_sum_before_division",sum_then_divide:word((max+max)/2),divide_then_sum:word(max/2+max/2)});
  require("sum-first mean overflows",word((max+max)/2)==="7ff0000000000000",word((max+max)/2));
  require("per-term division changes result",word(max/2+max/2)==="7fefffffffffffff",word(max/2+max/2));
  rows.push({name:"mean_singleton_signed_zero",forward:word(smallSum([-0],4)/1),backward:word(-0/1)});
  require("mean singleton forward starts +0",word(smallSum([-0],4))==="0000000000000000",word(smallSum([-0],4)));
  require("mean singleton backward preserves -0",word(-0/1)==="8000000000000000",word(-0/1));
  require("empty mean is NaN classification only",Number.isNaN(0/0),"NaN payload deliberately not an oracle");
  for(const [name,values] of [["mean16",[2**53,...Array(15).fill(1)]],["mse_squares32",[2**54,...Array(31).fill(1)]]]){
    const sequential=leftSum(values);
    const variants=[2,4,8].map(width=>({hypothetical_F64_vector_width:width,sum_word:word(smallSum(values,width)),mean_word:word(smallSum(values,width)/values.length)}));
    rows.push({name,N:values.length,sequential_sum_word:word(sequential),variants,actual_CPU_dispatch_selected:false});
    require(name+" distinguishes sequential reduction",variants.some(v=>v.sum_word!==word(sequential)),variants);
    require(name+" exposes a dispatch-dependent order",new Set(variants.map(v=>v.sum_word)).size>1,variants);
  }
  const nonpower=[number("3fb999999999999a"),number("bfc999999999999a"),number("3fd3333333333333")];
  const targets=[number("bfd999999999999a"),number("3fe0000000000000"),number("bfe3333333333333")], seed=number("3fe6666666666666");
  rows.push({name:"non_power_of_two_normalization",direct:nonpower.map((x,i)=>word(mseGradient(x,targets[i],seed,3))),composite:nonpower.map((x,i)=>word(compositeGradient(x,targets[i],seed,3))),classification:"SOURCE observations, not fixed-Torch output"});
  require("planned population exact size",population.case_count===21&&population.cases.length===21,population.cases.length);
  require("preserve old populations",population.scope.old_populations_preserved.public===135&&population.scope.old_populations_preserved.cumsum_typed===126&&population.scope.old_population_files_changed===0,population.scope.old_populations_preserved);
  const ids=new Set();
  for(let i=0;i<population.cases.length;i++){
    const c=population.cases[i];require("case "+i+" identity",c.ordinal===i&&!ids.has(c.id),c.id);ids.add(c.id);
    for(const name of ["input","target","weight","bias"]){
      const s=c[name];if(!s)continue;
      require(c.id+" "+name+" exact shape/words",s.shape.length<=4&&s.shape.every(x=>Number.isInteger(x)&&x>=0)&&s.shape.reduce((a,b)=>a*b,1)===s.words.length&&s.words.every(x=>/^[0-9a-f]{16}$/.test(x)),{shape:s.shape,words:s.words.length});
    }
  }
  return {schema:"heptatorch.f64-mean-mse.NON_NATIVE-source-models.v1",status:"PASS_NON_NATIVE_SOURCE_MODELS",checks:checks.length,complete_checks:checks,complete_model_observations:rows,planned_cases:population.case_count,Torch_executed:false,CPython_executed:false,HIA_executed:false,native_qualified:false,model_scope:"Small contiguous rows, host JavaScript IEEE binary64, no actual CPU dispatch or NaN-payload oracle."};
}
