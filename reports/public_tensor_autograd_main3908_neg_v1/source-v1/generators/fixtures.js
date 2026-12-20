function createNegationFixtures(parentRaw, U) {
  const parent=JSON.parse(parentRaw);
  if(parent.cases.length!==32||parent.host_rejections.length!==16)throw Error("exact parent32/16");
  function clone(x){return JSON.parse(JSON.stringify(x));}
  function tensor(shape,values,requires_grad){let step=1;const strides=[];for(const n of [...shape].reverse()){strides.unshift(step);step*=n;}const x={shape:[...shape],values:[...values],requires_grad,strides:values.length?strides:(shape.length?null:[])};if(values.some(v=>Object.is(v,-0))){const a=new Uint8Array(values.length*4),d=new DataView(a.buffer);values.forEach((v,i)=>d.setFloat32(4*i,v,true));x.values_binary32_hex=[...a].map(v=>v.toString(16).padStart(2,"0")).join("");}return x;}
  const create=(id,shape,values,grad)=>({op:"create",id,shape:[...shape],values:[...values],requires_grad:grad,expected:tensor(shape,values,grad)});
  const neg=(id,input,method,shape,values,grad=true)=>({op:"neg",id,input,method,expected:tensor(shape,values,grad)});
  const sum=(id,input,value)=>({op:"sum",id,input,expected:tensor([],[value],true)});
  const back=(root,seed=null,retain_graph=false)=>({op:"backward",root,seed,retain_graph});
  const grad=(id,target,shape,values)=>({op:"grad",id,target,expected:tensor(shape,values,false)});
  const absent=target=>({op:"grad",id:"absent-"+target,target,expected:null});
  const capture=(target,shape,values)=>({op:"capture",target,expected:tensor(shape,values,false)});
  const close=(...targets)=>({op:"close",targets});
  const same=(target,existing)=>({op:"same_grad",target,existing});
  const clear=(target,method="assignment")=>({op:"clear",target,method});
  const cases=[
    {name:"neg_scalar_operator_and_method_shared_leaf",actions:[
      create("x",[],[2.5],true),neg("method","x","method",[],[-2.5]),neg("operator","x","operator",[],[-2.5]),
      {op:"add",id:"loss",left:"method",right:"operator",expected:tensor([],[-5],true)},
      back("loss"),grad("g","x",[],[-2]),same("x","g"),clear("x"),absent("x"),capture("g",[],[-2]),
      close("loss","operator","method","x"),capture("g",[],[-2]),close("g")]},
    {name:"neg_explicit_seed_signed_zero_and_clear",actions:[
      create("x",[4],[0,-0,2,-3],true),neg("y","x","method",[4],[-0,0,-2,3]),
      create("seed",[4],[0,-0,2,-3],false),back("y","seed"),grad("g","x",[4],[-0,0,-2,3]),
      same("x","g"),clear("x","zero_grad"),absent("x"),capture("g",[4],[-0,0,-2,3]),
      close("seed","y","x"),capture("g",[4],[-0,0,-2,3]),close("g")]},
    {name:"neg_rank2_double_neg_and_released_intermediate",actions:[
      create("x",[2,2],[1.5,-2,0.25,4],true),neg("first","x","operator",[2,2],[-1.5,2,-0.25,-4]),
      neg("second","first","method",[2,2],[1.5,-2,0.25,4]),sum("loss","second",3.75),
      {op:"forget",target:"first"},{op:"collect"},back("loss"),grad("g","x",[2,2],[1,1,1,1]),
      close("loss","second","x"),capture("g",[2,2],[1,1,1,1]),close("g")]},
    {name:"neg_rank3_shared_branch_retained_graph_accumulation",actions:[
      create("x",[1,2,2],[1,2,3,4],true),neg("y","x","operator",[1,2,2],[-1,-2,-3,-4]),
      {op:"add",id:"shared",left:"y",right:"y",expected:tensor([1,2,2],[-2,-4,-6,-8],true)},
      sum("loss","shared",-20),back("loss",null,true),grad("g","x",[1,2,2],[-2,-2,-2,-2]),
      back("loss"),grad("current","x",[1,2,2],[-4,-4,-4,-4]),same("x","current"),
      clear("x","zero_grad"),absent("x"),capture("current",[1,2,2],[-4,-4,-4,-4]),
      close("loss","shared","y","x"),capture("current",[1,2,2],[-4,-4,-4,-4]),close("current","g")]},
    {name:"neg_rank4_untracked_both_zero_signs",actions:[
      create("x",[1,1,2,2],[-0,0,-1,2],false),
      neg("method","x","method",[1,1,2,2],[0,-0,1,-2],false),
      neg("operator","x","operator",[1,1,2,2],[0,-0,1,-2],false),
      neg("double","operator","method",[1,1,2,2],[-0,0,-1,2],false),
      absent("x"),absent("method"),absent("operator"),close("double","operator","method","x")]},
    {name:"neg_empty_backward",actions:[
      create("x",[2,0],[],true),neg("y","x","method",[2,0],[]),sum("loss","y",0),
      back("loss"),grad("g","x",[2,0],[]),same("x","g"),close("loss","y","x"),
      capture("g",[2,0],[]),close("g")]},
    {name:"neg_multiplication_loss_two_leaf_gradients",actions:[
      create("x",[2],[1,-2],true),create("w",[2],[3,4],true),
      {op:"mul",id:"product",left:"x",right:"w",method:"method",expected:tensor([2],[3,-8],true)},
      neg("y","product","operator",[2],[-3,8]),sum("loss","y",5),back("loss"),
      grad("gx","x",[2],[-3,-4]),grad("gw","w",[2],[-1,2]),same("x","gx"),
      close("loss","y","product","w","x"),capture("gx",[2],[-3,-4]),capture("gw",[2],[-1,2]),close("gx","gw")]},
    {name:"neg_after_matmul_retained_gradient_and_held_clear",actions:[
      create("a",[2,2],[1,2,3,4],true),create("b",[2,2],[2,0,1,3],true),
      {op:"matmul",id:"m",left:"a",right:"b",expected:tensor([2,2],[4,6,10,12],true)},
      {op:"retain_grad",target:"m"},neg("y","m","method",[2,2],[-4,-6,-10,-12]),
      create("seed",[2,2],[1,2,3,4],false),back("y","seed"),
      grad("gm","m",[2,2],[-1,-2,-3,-4]),grad("ga","a",[2,2],[-2,-7,-6,-15]),
      grad("gb","b",[2,2],[-10,-14,-14,-20]),same("m","gm"),clear("m"),absent("m"),
      capture("gm",[2,2],[-1,-2,-3,-4]),close("seed","y","m","a","b"),
      capture("gm",[2,2],[-1,-2,-3,-4]),capture("ga",[2,2],[-2,-7,-6,-15]),
      capture("gb",[2,2],[-10,-14,-14,-20]),close("gm","ga","gb")]}
  ];
  const next=clone(parent);next.cases.push(...cases);
  next.host_rejections.push({name:"closed_neg_method",type:"RuntimeError"},{name:"closed_neg_operator",type:"RuntimeError"});
  next.negation_extension={schema:"heptatorch.public.tensor-autograd-neg-extension.v1",parent_source_publication:"534a9c68b8c3b2be3ca4cda50f0613de31a86393",complete_parent_fixture_identity:U.identity(parentRaw),original_case_count:32,original_host_boundary_count:16,original_case_objects_unchanged:true,appended_case_names:cases.map(x=>x.name),appended_host_boundary_names:["closed_neg_method","closed_neg_operator"],public_request:{opcode:3,operation:6},domain:{dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,neg_result_admitted_as_matmul_operand:false,retain_grad_target:"existing admitted leaf or tracked matmul"},signed_zero:{input_tokens_preserved:true,expected_binary32_hex_is_exact:true,actual_values_normalized:false,gradient_sign_requires_actual_native_and_reference:true},native_executed:false,Torch_executed:false};
  function stringify(v,level=0){if(v===null)return "null";if(typeof v==="number"){if(!Number.isFinite(v))throw Error("nonfinitefixture");return Object.is(v,-0)?"-0.0":JSON.stringify(v);}if(typeof v!=="object")return JSON.stringify(v);const pad="  ".repeat(level),inpad=pad+"  ";if(Array.isArray(v))return v.length?"[\n"+v.map(x=>inpad+stringify(x,level+1)).join(",\n")+"\n"+pad+"]":"[]";const keys=Object.keys(v);return keys.length?"{\n"+keys.map(k=>inpad+JSON.stringify(k)+": "+stringify(v[k],level+1)).join(",\n")+"\n"+pad+"}":"{}";}
  const raw=stringify(next)+"\n";
  const parsed=JSON.parse(raw);
  if(JSON.stringify(parsed.cases.slice(0,32))!==JSON.stringify(parent.cases))throw Error("oldcase changed");
  if(!Object.is(parsed.cases[33].actions[0].values[1],-0)||!Object.is(parsed.cases[36].actions[0].values[0],-0))throw Error("negativezero lost");
  return {raw,value:next,appended_cases:cases,counts:{cases:next.cases.length,actions:next.cases.reduce((n,c)=>n+c.actions.length,0),captures:next.cases.reduce((n,c)=>n+c.actions.filter(a=>a.expected!==null&&a.expected!==undefined).length,0)+2,host_rejections:next.host_rejections.length,native_refusals:next.cases.flatMap(c=>c.actions).filter(a=>"native_status" in a).length},source_only:true};
}
