function buildChainRecipesV4(){
 const plan=(function buildChainRecipesV3(){
 const plan=(function buildChainRecipes(){
 const C=s=>s.map((_,i)=>s.slice(i+1).reduce((a,n)=>a*Math.max(n,1),1));
 const g=(shape,strides,offset=0)=>({shape,strides:strides||C(shape),storage_offset:offset}),view=(name,parent,geometry)=>({name,kind:"view",parent,geometry}),add=(name,left,right)=>({name,kind:"add",left,right}),rows=[],s5=[2,1,2,1,2];
 for(const dtype of [5,6]){
  const words=dtype===5?[0x3c00,0x3555,0xb555,0x0001,0x8000,0x03ff,0x0400,0x1000]:[0x3f80,0x3eab,0xbeab,0x0001,0x8000,0x007f,0x0080,0x3000],baseWords=dtype===5?[0,0x3c00,0xbc00,0x3800,0x4000]:[0,0x3f80,0xbf80,0x3f00,0x4000];
  const bytes=(n,p)=>Array.from({length:n},(_,i)=>{const w=p[i%p.length];return(w&255).toString(16).padStart(2,"0")+(w>>8).toString(16).padStart(2,"0");}).join("");
  function row(name,base,extent,graph,root,seed,seedExtent){rows.push({case_id:"typed-chain218-"+dtype+"-"+name,dtype,domain:"candidate-supported-finite",name,base:{...base,storage_hex:bytes(extent,baseWords)},graph,root,seed:{...seed,storage_hex:bytes(seedExtent,words)},release_order:rows.length%2===0?"base-first":"root-first"});}
  row("chain2",g(s5),8,[view("a","base",g(s5)),view("b","a",g(s5))],"b",g(s5),8);
  row("offset3-holes",g([1,1,1,1,24],null,3),32,[view("a","base",g([1,1,1,1,16],null,7)),view("b","a",g([1,1,1,1,8],null,11)),view("c","b",g([1,1,1,1,3],[6,6,6,6,2],12))],"c",g([1,1,1,1,3],[6,6,6,6,2],1),7);
  row("shared-parent-fanin",g([1,1,1,1,24],null,2),30,[view("a","base",g([1,1,1,1,12],null,6)),view("l","a",g([1,1,1,1,4],[8,8,8,8,2],7)),view("r","a",g([1,1,1,1,4],null,8)),add("sum","l","r")],"sum",g([1,1,1,1,4],[0,0,0,0,0]),1);
  row("identical-edge-fanin",g(s5,[4,0,2,17,1]),8,[view("a","base",g(s5)),add("sum","a","a")],"sum",g(s5),8);
  row("ancestor-fanin",g(s5),8,[view("a","base",g(s5)),view("b","a",g(s5)),view("c","b",g(s5,[1,8,2,4,4])),add("sum","a","c")],"sum",g(s5),8);
  row("ancestor-fanin-reversed",g(s5),8,[view("a","base",g(s5)),view("b","a",g(s5)),view("c","b",g(s5,[1,8,2,4,4])),add("sum","c","a")],"sum",g(s5),8);
  row("different-depth-shared-fanin",g([1,1,1,1,24],null,2),30,[view("a","base",g([1,1,1,1,12],null,6)),view("l","a",g([1,1,1,1,4],[8,8,8,8,2],7)),view("mid","a",g([1,1,1,1,8],null,8)),view("r","mid",g([1,1,1,1,4],null,9)),add("sum","l","r")],"sum",g([1,1,1,1,4],[0,0,0,0,0]),1);
  const s64=[...Array(60).fill(1),2,1,2,1],sc64=C(s64),odd64=sc64.map((x,i)=>s64[i]===1?(i%2?17:0):x),graph=[];
  for(let i=1;i<=8;i++)graph.push(view("v"+i,i===1?"base":"v"+(i-1),g(s64,i%2?sc64:odd64)));
  const seed64=C(s64);seed64[60]=1;seed64[62]=2;
  row("depth8-rank64",g(s64,odd64),4,graph,"v8",g(s64,seed64),4);
  row("empty-chain",g(s5),8,[view("a","base",g([1,1,1,1,8])),view("e","a",g([2,0,1,1,2],[19,0,7,5,1],8))],"e",g([2,0,1,1,2],[0,7,2,1,1]),0);
  row("empty-fanin",g(s5,[4,17,2,0,1]),8,[view("a","base",g([1,1,1,1,8])),view("l","a",g([1,0,2,1,1],[0,9,1,7,4],1)),view("r","a",g([1,0,2,1,1],[5,8,2,0,0],7)),add("sum","l","r")],"sum",g([1,0,2,1,1]),0);
  for(const [name,parent,baseExtent,childOffset]of[
   ["overlap-parent-observation",g([2,1,1,1,1],[0,1,1,1,1]),1,0],
   ["invisible-parent-hole-observation",g([2,1,1,1,1],[2,1,1,1,1]),3,1]]){
   rows.push({case_id:"typed-chain218-"+dtype+"-"+name,dtype,domain:"candidate-domain-refusal",name,base:{...g([1,1,1,1,baseExtent]),storage_hex:bytes(baseExtent,baseWords)},graph:[view("parent","base",parent),view("child","parent",g([1,1,1,1,1],null,childOffset))],root:"child",seed:{...g([1,1,1,1,1]),storage_hex:bytes(1,[dtype===5?0x3c00:0x3f80])},retain_parent_gradient:true,no_torch_outcome_expected:true});
  }
 }
 return {schema:"heptatorch.typed-chain218.fixed-inputs.v2",dtype_ids:[5,6],wire:218,planned_supported_cases:20,planned_domain_observations:4,cases:rows,actual_reference:null,actual_native:null};
})();

 for(const dtype of [5,6]){
  const source=plan.cases.find(r=>r.dtype===dtype&&r.name==="ancestor-fanin");
  const row=JSON.parse(JSON.stringify(source));row.name="leaf-direct-branches-fanin";
  row.case_id="typed-chain218-"+dtype+"-"+row.name;
  row.graph=[
   {...row.graph[0],name:"left",parent:"base"},
   {...row.graph[2],name:"right",parent:"base"},
   {name:"sum",kind:"add",left:"left",right:"right"}];
  row.root="sum";row.release_order=dtype===5?"base-first":"root-first";plan.cases.push(row);
 }
 plan.schema="heptatorch.typed-chain218.fixed-inputs.v3";plan.planned_supported_cases=22;
 return plan;
})();

 for(const dtype of [5,6]){
  const source=plan.cases.find(r=>r.dtype===dtype&&r.name==="leaf-direct-branches-fanin");
  for(const [layout,strides]of [["zero-singleton",[4,0,2,0,1]],["positive-singleton",[4,17,2,9,1]]]){
   const row=JSON.parse(JSON.stringify(source));row.name="leaf-direct-branches-"+layout;
   row.case_id="typed-chain218-"+dtype+"-"+row.name;row.base.strides=strides;plan.cases.push(row);
  }
 }
 plan.schema="heptatorch.typed-chain218.fixed-inputs.v4";plan.planned_supported_cases=26;
 return plan;
}
