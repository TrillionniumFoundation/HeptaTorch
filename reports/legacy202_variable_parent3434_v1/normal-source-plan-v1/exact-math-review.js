function reviewLegacy202VariableParentMath(fixture,plan,identity){
"use strict";
const checks=[],need=(v,m)=>{checks.push({label:m,pass:!!v});if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(same(identity(JSON.stringify(fixture)),{bytes:773,sha256:"4d91b885cce071b134f5a9595c49dfe8d7cb7eee9312919553485e9094e7305c"}),"entire fixed normal fixture");
need(same(plan.source,fixture.source)&&plan.status==="SOURCE_PLAN_NOT_EXECUTED","exact prospective source scope");
const names=["a0","a1","b0","b1"],x=[1n,2n,3n,4n],J=[[1n,0n,0n,0n],[0n,1n,0n,0n],[0n,0n,1n,0n],[0n,0n,0n,1n],[1n,0n,0n,0n],[0n,1n,0n,0n]],dot=(a,b)=>a.reduce((s,z,i)=>s+z*b[i],0n),forward=q=>J.map(row=>dot(row,q)),observations=[];
for(const name of ["cat","stack"]){
 const seed=fixture.seeds[name].values.map(BigInt),out=forward(x),gradient=names.map((_,i)=>dot(J.map(row=>row[i]),seed)),loss=dot(out,seed);
 need(same(out.map(Number),plan.reference.forward[name].values),"all independent "+name+" forward coordinates");
 need(same(gradient.slice(0,2).map(Number),plan.reference.gradients[name].a.values)&&same(gradient.slice(2).map(Number),plan.reference.gradients[name].b.values),"all independent "+name+" leaf derivatives");
 const differences=[];
 for(let i=0;i<4;i++)for(const h of [1n,2n]){
  const plus=x.map((v,j)=>v+(j===i?h:0n)),minus=x.map((v,j)=>v-(j===i?h:0n)),numerator=dot(forward(plus),seed)-dot(forward(minus),seed);
  need(numerator===2n*h*gradient[i],"exact central difference "+name+" "+names[i]+" h="+h);
  differences.push({coordinate:names[i],step:String(h),positive_loss:String(dot(forward(plus),seed)),negative_loss:String(dot(forward(minus),seed)),exact_numerator:String(numerator),denominator:String(2n*h),derivative:String(gradient[i])});
 }
 need(dot(x,gradient)===loss,"linear transpose conservation "+name);
 const r=[1n,-2n,3n,-4n],directional=dot(forward(r),seed);need(directional===dot(r,gradient),"full simultaneous input direction "+name);
 need([...x,...out,...seed,...gradient,loss].every(v=>v>-(1n<<24n)&&v<(1n<<24n)),"selected integer quantities exact in binary32 "+name);
 const bits=[];
 for(const group of [plan.reference.forward[name],plan.reference.gradients[name].a,plan.reference.gradients[name].b]){
  const b=new Uint8Array(group.values.length*4),v=new DataView(b.buffer);group.values.forEach((z,i)=>v.setFloat32(4*i,z,true));const hex=Array.from(b,z=>z.toString(16).padStart(2,"0")).join("");
  need(hex===group.logical_hex,"complete independent F32 bytes "+name+" "+group.shape.join("x"));bits.push({shape:group.shape,values:group.values,hex});
 }
 observations.push({operation:name,forward:out.map(String),seed:seed.map(String),scalar_loss:String(loss),ordered_leaf_derivatives:gradient.map(String),directional_input:r.map(String),full_directional_derivative:String(directional),exact_differences:differences,binary32:bits});
}
const events=plan.events;
need(events.length===99&&plan.counts.query_read_pairs===32&&plan.counts.owner53_calls===9,"complete 99-frame observation plan");
const at=label=>{const i=events.findIndex(e=>e.label===label);need(i>=0,"event exists "+label);return i;},first=at("backward:cat"),second=at("backward:stack");
for(const name of ["a","b"]){
 const get=at("get-gradient:cat_grad_"+name),clear=at("clear:cat:"+name);need(first<get&&get<clear&&clear<second,"hold first gradient then explicit92 clear before second57 "+name);
 need(same(events[clear].words,["92","${"+name+"}","0","0","0","0","0","0"]),"original92 zero-binding words "+name);
 const secondGet=at("get-gradient:stack_grad_"+name),secondClear=at("clear:stack:"+name);need(second<secondGet&&secondGet<secondClear,"second gradient held before second clear "+name);
 for(const phase of ["cat","stack"]){
  const role=phase+"_grad_"+name,drop=at("release:"+role);need(drop>at("release:a")&&drop>at("release:b"),"held gradient released after both leaves "+role);
  need(at("held-after-leaf-release:"+role+":read")<drop,"read held gradient after parent release before own release "+role);
 }
}
need(at("release:cat")>second&&at("release:stack")>at("release:cat"),"two roots stay live across both57 then release one at a time");
const acquired=events.filter(e=>e.bind_result).map(e=>e.bind_result),released=events.filter(e=>e.released_role).map(e=>e.released_role);
need(acquired.length===10&&new Set(acquired).size===10&&same([...acquired].sort(),[...released].sort()),"ten public acquisitions released exactly once");
need(events.every(e=>e.expected_status==="0"),"only normal positive public operations");
need(events.filter(e=>e.words[0]==="57").every(e=>e.words[3]==="0"&&e.ordinary_original57),"two original ordinary57 retain0 calls");
const states=[{label:"initial",live:[],refs:{a:0,b:0}},{label:"cat-live",live:["cat"],refs:{a:2,b:1}},{label:"both-live",live:["cat","stack"],refs:{a:4,b:2}},{label:"cat-released",live:["stack"],refs:{a:2,b:1}},{label:"both-released",live:[],refs:{a:0,b:0}}];
for(const s of states){const counted={a:0,b:0};for(const name of s.live)for(const p of fixture.operations.find(op=>op.name===name).parents)counted[p]++;need(same(counted,s.refs),"every table occurrence conserved at "+s.label);}
const table={count:3,logical_Storage_bytes:8+16*3,public_wire_bytes:8+8*3,private_Hold_refcount:1,derived_count:(56-8)/16};
need(table.derived_count===3&&table.logical_Storage_bytes===56&&table.public_wire_bytes===32,"distinct exact constructor table and public-list extents");
return {schema:"heptatorch.legacy202-variable-parent3434.independent-exact-math-review.v1",status:"PASS_EXACT_MATH_AND_NORMAL_SOURCE_PLAN_ONLY",fixture:identity(JSON.stringify(fixture)),plan:identity(JSON.stringify(plan)),matrix:{coordinates:names,jacobian:J.map(row=>row.map(String)),row_meaning:["a[0]","a[1]","b[0]","b[1]","a[0]","a[1]"],cat_shape:[6],stack_shape:[3,2]},observations,exact_forward_values:12,central_directions:16,full_simultaneous_directions:2,clear_between_roots:true,unapplied_accumulation_for_comparison:{a:["6","12"],b:["6","4"],expected_in_this_cleared_binding_fixture:false},symbolic_parent_edge_conservation:states,table_geometry:table,checks,all_checks_passed:checks.every(x=>x.pass),qualification:{HIA_VM_executed:false,native_executed:false,Torch_executed:false,Owner_memory_read:false,Owner_memory_constructed:false,source_changed:false}};
}