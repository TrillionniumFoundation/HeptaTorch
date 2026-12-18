function decodeSixFixtureTensor(t,label) {
 const need=(v,m)=>{if(!v)throw Error("six-fixture physical decode "+label+": "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(t.dtype===0||t.dtype===4,"dtype F32/F64");
 need(Array.isArray(t.shape)&&t.shape.length>=2&&t.shape.every(x=>Number.isSafeInteger(x)&&x>0),"complete shape");
 need(t.shape.slice(0,-2).every(x=>x===1),"only singleton leading dimensions for this finite proof");
 need(t.strides.length===t.shape.length&&t.strides.every(x=>Number.isSafeInteger(x)&&x>=0),"complete strides");
 need(Number.isSafeInteger(t.offset)&&t.offset>=0&&Number.isSafeInteger(t.storage_elements),"storage geometry");
 const width=t.dtype===0?4:8;need(/^(?:[0-9a-f]{2})*$/.test(t.physical_hex)&&t.physical_hex.length===2*width*t.storage_elements,"entire physical byte count");
 const bytes=Uint8Array.from(t.physical_hex.match(/../g)||[],s=>parseInt(s,16)),view=new DataView(bytes.buffer);
 const n=t.shape.reduce((a,b)=>a*b,1),values=[],addresses=[];
 for(let linear=0;linear<n;linear++){
  let rem=linear,address=t.offset;
  for(let j=t.shape.length-1;j>=0;j--){const coord=rem%t.shape[j];rem=Math.floor(rem/t.shape[j]);address+=coord*t.strides[j];}
  need(address>=0&&address<t.storage_elements,"physical element address");
  const value=t.dtype===0?view.getFloat32(address*width,true):view.getFloat64(address*width,true);
  need(Number.isFinite(value)&&Number.isSafeInteger(value*1024),"finite exact 1/1024 grid");
  values.push(value);addresses.push(address);
 }
 need(same(values,t.logical_values),"whole physical/logical values");
 return {rows:t.shape.at(-2),cols:t.shape.at(-1),shape:t.shape.slice(),values,addresses,integers:values.map(v=>BigInt(v*1024)),dtype:t.dtype};
}

function sixFixturePolynomialMatrix(c,inputs,selected) {
 const need=(v,m)=>{if(!v)throw Error("six-fixture polynomial matrices: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const plus=(a,b)=>{const r=Array(Math.max(a.length,b.length)).fill(0n);for(let i=0;i<r.length;i++)r[i]=(a[i]||0n)+(b[i]||0n);return r;};
 const times=(a,b)=>{const r=Array(a.length+b.length-1).fill(0n);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)r[i+j]+=a[i]*b[j];return r;};
 const nodes={};
 for(const [name,t]of Object.entries(inputs))nodes[name]={rows:t.rows,cols:t.cols,shape:t.shape,exponent:10,polys:t.integers.map((n,i)=>selected&&selected.name===name&&selected.index===i?[n,1n]:[n])};
 for(const op of c.operations){
  need(op.kind==="matmul"&&nodes[op.a]&&nodes[op.b]&&!nodes[op.name],"topological original matrix operation");
  const a=nodes[op.a],b=nodes[op.b],polys=[];
  need(a.cols===b.rows&&same(a.shape.slice(0,-2),b.shape.slice(0,-2)),"complete matrix/batch compatibility");
  for(let i=0;i<a.rows;i++)for(let j=0;j<b.cols;j++){
   let p=[0n];for(let k=0;k<a.cols;k++)p=plus(p,times(a.polys[i*a.cols+k],b.polys[k*b.cols+j]));polys.push(p);
  }
  nodes[op.name]={rows:a.rows,cols:b.cols,shape:[...a.shape.slice(0,-2),a.rows,b.cols],exponent:a.exponent+b.exponent,polys};
 }
 return nodes;
}

function sixFixtureDyadicProofHelpers() {
 const need=(v,m)=>{if(!v)throw Error("six-fixture exact dyadic: "+m);};
 function number(n,e){if(n===0n)return 0;while(e>0&&(n&1n)===0n){n/=2n;e--;}const v=Number(n);need(Number.isFinite(v)&&BigInt(v)===n,"reduced integer exactly representable");const r=v/(2**e);need(Number.isFinite(r),"finite dyadic");return r;}
 function encoded(values,dtype){const b=new Uint8Array(values.length*(dtype===0?4:8)),v=new DataView(b.buffer);values.forEach((x,i)=>dtype===0?v.setFloat32(i*4,x,true):v.setFloat64(i*8,x,true));return Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");}
 function objective(root,seed){let coeff=[0n];for(let i=0;i<root.polys.length;i++)for(let j=0;j<root.polys[i].length;j++){if(coeff[j]===undefined)coeff[j]=0n;coeff[j]+=root.polys[i][j]*seed.integers[i];}let degree=coeff.length-1;while(degree>0&&coeff[degree]===0n)degree--;return{coeff,degree};}
 return {number,encoded,objective};
}

function reviewSixFixtureForward(c,row) {
 const need=(v,m)=>{if(!v)throw Error("six-fixture forward "+c.name+": "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),U=sixFixtureDyadicProofHelpers(),inputs={},physical=[];
 need(row.name===c.name,"case identity");
 for(const [name,t]of Object.entries(c.inputs)){need(t.dtype===c.dtype,"uniform dtype");inputs[name]=decodeSixFixtureTensor(t,name);physical.push({name,logical_addresses:inputs[name].addresses,logical_hex:U.encoded(inputs[name].values,c.dtype)});}
 const seed=decodeSixFixtureTensor(c.seed,"seed"),wrong=c.wrong_seed?decodeSixFixtureTensor(c.wrong_seed,"wrong_seed"):null;
 const nodes=sixFixturePolynomialMatrix(c,inputs,null),forward=[];
 for(const op of c.operations){
  const node=nodes[op.name],e=row.reference.forward[op.name],values=node.polys.map(p=>U.number(p[0],node.exponent));
  need(same(node.shape,e.shape)&&same(values,e.values)&&U.encoded(values,c.dtype)===e.logical_hex,"entire forward shape/values/bytes "+op.name);
  if(c.dtype===0)need(values.every(v=>Math.fround(v)===v),"exact F32 values");
  forward.push({name:op.name,shape:node.shape,denominator_power:node.exponent,complete_integer_numerators:node.polys.map(p=>p[0].toString()),values,logical_hex:U.encoded(values,c.dtype)});
 }
 const rootName=c.operations.at(-1).name;need(row.reference.root===rootName&&same(nodes[rootName].shape,seed.shape),"root/seed shape");
 if(wrong)need(!same(wrong.shape,seed.shape)&&c.wrong_seed_expected_error===2,"wrong seed shape and error2");
 return {inputs,seed,rootName,forward,physical};
}

function reviewSixFixtureGradients(c,row,degreeProof,prepared) {
 const need=(v,m)=>{if(!v)throw Error("six-fixture coefficients "+c.name+": "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),U=sixFixtureDyadicProofHelpers(),directions=[],gradients={};
 need(degreeProof.name===c.name,"degree case identity");
 for(const [name,input]of Object.entries(prepared.inputs)){
  if(!c.inputs[name].requires)continue;const e=row.reference.leaf_gradients[name],values=[];
  for(let index=0;index<input.values.length;index++){
   const nodes=sixFixturePolynomialMatrix(c,prepared.inputs,{name,index}),target=nodes[prepared.rootName],objective=U.objective(target,prepared.seed),bound=degreeProof.required_input_degree_bounds[name];
   need(Number.isInteger(bound)&&bound<=4&&objective.degree<=bound,"individual coordinate degree bound");
   const evalPoly=t=>objective.coeff.reduceRight((v,n)=>v*t+n,0n);
   const richardsonNumerator=64n*(evalPoly(32n)-evalPoly(-32n))-8n*(evalPoly(64n)-evalPoly(-64n));
   need(richardsonNumerator===3n*1024n*(objective.coeff[1]||0n),"exact Richardson/linear-coefficient identity in this separately perturbed coordinate");
   const derivative=U.number(objective.coeff[1]||0n,target.exponent);
   need(derivative===e.values[index],"complete gradient linear coefficient "+name+"/"+index);
   if(c.dtype===0)need(Math.fround(derivative)===derivative,"exact F32 gradient");
   values.push(derivative);
   directions.push({input:name,coordinate:index,perturbation:"x+t/1024",complete_objective_integer_coefficients:objective.coeff.map(String),objective_denominator_power:target.exponent+10,derivative_numerator:(objective.coeff[1]||0n).toString(),derivative_denominator_power:target.exponent,actual_degree:objective.degree,proven_degree_bound:bound,derivative});
  }
  need(same(input.shape,e.shape)&&same(values,e.values)&&U.encoded(values,c.dtype)===e.logical_hex,"all gradient shape/values/IEEE bytes "+name);
  gradients[name]={shape:input.shape,values,logical_hex:U.encoded(values,c.dtype)};
 }
 return {complete_leaf_gradients:gradients,complete_coordinate_coefficient_proofs:directions};
}

function reviewSixFixtureLineage(p,parent,positive,id) {
 const need=(v,m)=>{if(!v)throw Error("six-fixture lineage: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 for(const [k,v]of Object.entries(p.complete_original_inputs))need(eq(v,parent[k]),"complete fixed original input "+k);
 need(eq(p.complete_positive_source,positive),"entire positive parent");
 const before=JSON.stringify(parent.complete_cases),d=p.complete_derived,basis=positive.complete_derived.fixture;
 const fields=[["name","operations"],["name","operations"],["name","inputs","operations"],["name","inputs","seed","wrong_seed"],["name","retained_first_cycle","freeing_second_cycle","pre_backward_mutation","backward_expected_error","no_gradient_committed_on_refusal"],[]],proof=[];
 need(d.cases.length===6&&d.derivations.length===6,"six exact fixtures");
 for(let i=0;i<6;i++){
  const row=d.derivations[i],base=i===5?parent.complete_cases[16]:basis,target=d.cases[i];
  need(eq(row.complete_base,base)&&eq(row.base_identity,id(JSON.stringify(base)))&&eq(row.derived_identity,id(JSON.stringify(target))),"complete original/derived identities "+i);
  need(eq(row.complete_edits.map(e=>e.field),fields[i]),"only declared complete field set "+i);
  const forward=clone(base),inverse=clone(target);
  for(const e of row.complete_edits){
   need(e.before_present===Object.hasOwn(base,e.field)&&e.after_present===Object.hasOwn(target,e.field)&&eq(e.before,base[e.field])&&eq(e.after,target[e.field]),"whole field bytes "+i+"/"+e.field);
   if(e.after_present)forward[e.field]=clone(e.after);else delete forward[e.field];
   if(e.before_present)inverse[e.field]=clone(e.before);else delete inverse[e.field];
  }
  need(eq(forward,target)&&eq(inverse,base),"entire fixture forward and inverse "+i);
  proof.push({name:target.name,changed_fields:fields[i],base:id(JSON.stringify(base)),derived:id(JSON.stringify(target)),complete_forward_equal:true,complete_inverse_equal:true});
 }
 need(d.cases[0].operations[2].b==="m"&&d.cases[1].operations[2].b==="y","shared and duplicate internal endpoints");
 need(d.cases[2].operations[0].a==="a"&&d.cases[2].operations[0].b==="a","duplicate required leaf endpoints");
 need(Object.values(d.cases[3].inputs).concat([d.cases[3].seed,d.cases[3].wrong_seed]).every(r=>r.shape.length===2),"all rank2 geometry");
 need(eq(d.cases[4].pre_backward_mutation,parent.complete_cases[13].pre_backward_mutation)&&d.cases[4].backward_expected_error===6&&d.cases[4].no_gradient_committed_on_refusal===true,"original public201 no-grad mutation and Saved refusal contract");
 need(eq(d.cases[5],parent.complete_cases[16]),"entire original F64 fixture unchanged");
 need(parent.complete_cases[15].forward_refusal.error===7&&JSON.stringify(parent.complete_cases)===before,"original17/case15 unchanged");
 const replay=new Function("return ("+p.complete_generator+");")()(parent,positive,id);
 need(eq(replay,d),"whole author generator/reference/verifier result");
 return {complete_derivation_proofs:proof,whole_original17_identity:id(before),whole_original17_unchanged:true,original_case15_forward_refusal_error:7,complete_F64_case16_unchanged:true,author_complete_result_equal:true,original17_suite_not_rerun:true};
}

function independentlyReviewSixCoverageFixtures(input) {
 const id=new Function(input.identityCode)().identity,p=input.capsule,d=p.complete_derived;
 const lineage=reviewSixFixtureLineage(p,input.original17,input.positive,id);
 const cases=d.cases.map((c,i)=>{
  const prepared=reviewSixFixtureForward(c,d.references[i]),gradient=reviewSixFixtureGradients(c,d.references[i],d.degree_proofs[i],prepared);
  return {name:c.name,dtype:c.dtype,total_multivariate_degree:d.degree_proofs[i].total_degree,per_input_coordinate_bounds:d.degree_proofs[i].required_input_degree_bounds,complete_physical_input_mappings:prepared.physical,complete_forward:prepared.forward,...gradient,pre_mutation_mathematical_reference_only:!!c.pre_backward_mutation};
 });
 const forward=cases.reduce((s,c)=>s+c.complete_forward.reduce((q,r)=>q+r.values.length,0),0),directions=cases.reduce((s,c)=>s+c.complete_coordinate_coefficient_proofs.length,0);
 if(forward!==68||directions!==88)throw Error("complete six forward/direction census");
 return {schema:"heptatorch.independent3424.six-fixture-mathematics-review.v1",status:"PASS_COMPLETE_SIX_FINITE_REFERENCES_BY_SEPARATE_EXACT_POLYNOMIAL_COEFFICIENT_PROOF",complete_lineage_review:lineage,complete_cases:cases,total_forward_values:forward,total_derivative_directions:directions,method:"Decode the complete physical bytes through every logical stride/offset. Form the full seeded objective polynomial for each coordinate x+t/1024 using independent BigInt matrix coefficient convolution. Its linear coefficient equals the exact derivative; all 68 forwards and 88 derivatives match the full finite reference bytes. Verify 64*(P(32)-P(-32))-8*(P(64)-P(-64)) = 3072*linearCoefficient for each actual polynomial.",degree_scope:"Total multivariate degrees five and six are allowed here because each separately varied required input coordinate has proven degree at most two; no total-degree-at-most-four claim is made.",boundaries:{HIA_VM:false,Python:false,native:false,Torch:false,original17_suite_rerun:false,Saved_refusal_not_proved_by_mathematical_reference:true,Owner_lifecycle_requires_separate_actual_execution:true}};
}
