function singlemulFiniteReview(input, pin) {
 "use strict";
 const U=(1n<<64n)-1n,S="ordinary-tensor-state",L=1n,R=2n,N=3n,G=9n,A=101n,B=102n,C=201n;
 function requireTrue(v,label){if(!v)throw Error("INTERPRETER_CONTRACT: "+label);}
 function normal(v){if(typeof v==="bigint")return v.toString();if(Array.isArray(v))return v.map(normal);if(v&&typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,normal(x)]));return v;}
 function same(a,b){return JSON.stringify(normal(a))===JSON.stringify(normal(b));}
 function expect(v,label,details){if(!v){const e=Error("SEMANTIC_MISMATCH: "+label);e.semantic=true;e.details=normal(details);throw e;}}
 function params(t){if(!t)return[];return t.split(",").map(s=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):(u64|mutbuf|bool)$/.exec(s);requireTrue(m,"typed block parameter");return{name:m[1],type:m[2]};});}
 function args(t){return t===""?[]:t.split(",");}
 function parse(text){
  const lines=text.split("\n");requireTrue(lines.pop()==="","complete HIA final LF");
  const head=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(lines.shift());
  requireTrue(head,"whole function header");requireTrue(lines.pop()==="end","whole end");
  const blocks={};let block=null;
  for(const line of lines){
   let m=/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
   if(m){if(block)requireTrue(block.terminal,"previous complete terminator");requireTrue(!Object.hasOwn(blocks,m[1]),"unique block");block={name:m[1],params:params(m[2]),instructions:[],terminal:null};blocks[m[1]]=block;continue;}
   requireTrue(block&&!block.terminal,"instruction inside one unfinished block");
   m=/^  ([A-Za-z_][A-Za-z0-9_]*):(u64|bool|mutbuf) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
   if(m){block.instructions.push({name:m[1],type:m[2],op:m[3],args:args(m[4]),attr:m[5]?JSON.parse(m[5]):{}});continue;}
   m=/^  ret\(([^)]*)\)$/.exec(line);if(m){block.terminal={op:"ret",args:args(m[1])};continue;}
   m=/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);if(m){block.terminal={op:"jump",name:m[1],args:args(m[2])};continue;}
   m=/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
   requireTrue(m,"supported complete instruction or terminator");
   block.terminal={op:"branch",condition:m[1],yes:{name:m[2],args:args(m[3])},no:{name:m[4],args:args(m[5])}};
  }
  requireTrue(block&&block.terminal&&blocks[head[3]],"complete parsed function");
  return{name:head[1],entry:head[3],params:params(head[2]),blocks,text};
 }
 function ptr(node,offset=0n){return{descriptor:node,field:offset};}
 function isPtr(v){return v&&typeof v==="object"&&typeof v.descriptor==="bigint"&&typeof v.field==="bigint";}
 function check(type,v){requireTrue(type==="u64"?(isPtr(v)||(typeof v==="bigint"&&v>=0n&&v<=U)):type==="bool"?typeof v==="boolean":v===S,"declared pure value type "+type);}
 function number(v){requireTrue(typeof v==="bigint"&&v>=0n&&v<=U,"ordinary u64 value");return v;}
 function execute(program,start,values,ctx,stops=new Set()){
  let name=start,arguments_=values;const visited=[];let steps=0;
  for(;;){
   if(stops.has(name))return{boundary:name,arguments:arguments_,visited,calls:ctx.calls,reads:ctx.reads,writes:ctx.writes};
   const b=program.blocks[name];requireTrue(b&&arguments_.length===b.params.length,"complete block arity");
   requireTrue(++steps<=256,"finite route block budget");
   const env={};b.params.forEach((p,i)=>{check(p.type,arguments_[i]);env[p.name]=arguments_[i];});
   visited.push(program.name+"."+name);
   const value=n=>{requireTrue(Object.hasOwn(env,n),"defined SSA "+n);return env[n];};
   for(const i of b.instructions){
    requireTrue(!Object.hasOwn(env,i.name),"unique SSA assignment");const a=i.args.map(value);let v;
    switch(i.op){
     case "const":v=i.type==="bool"?i.attr.value:BigInt(i.attr.value);break;
     case "int.add.wrap":if(isPtr(a[0]))v=ptr(a[0].descriptor,(a[0].field+number(a[1]))&U);else if(isPtr(a[1]))v=ptr(a[1].descriptor,(number(a[0])+a[1].field)&U);else v=(number(a[0])+number(a[1]))&U;break;
     case "int.sub.wrap":v=(number(a[0])-number(a[1]))&U;break;
     case "int.mul.wrap":v=(number(a[0])*number(a[1]))&U;break;
     case "int.shr.checked":requireTrue(number(a[1])<64n,"checked shift range");v=number(a[0])>>a[1];break;
     case "bit.or":v=number(a[0])|number(a[1]);break;
     case "bit.and":v=number(a[0])&number(a[1]);break;
     case "bool.or":check("bool",a[0]);check("bool",a[1]);v=a[0]||a[1];break;
     case "bool.and":check("bool",a[0]);check("bool",a[1]);v=a[0]&&a[1];break;
     case "compare.eq":v=same(a[0],a[1]);break;
     case "compare.ne":v=!same(a[0],a[1]);break;
     case "compare.lt":v=number(a[0])<number(a[1]);break;
     case "compare.le":v=number(a[0])<=number(a[1]);break;
     case "compare.gt":v=number(a[0])>number(a[1]);break;
     case "select":check("bool",a[0]);v=a[0]?a[1]:a[2];break;
     case "call":requireTrue(typeof i.attr.function==="string","one bound source callee");v=ctx.call(i.attr.function,a);break;
     default:throw Error("INTERPRETER_CONTRACT: unsupported HIA operation "+i.op);
    }
    check(i.type,v);env[i.name]=v;
   }
   const t=b.terminal;if(t.op==="ret"){requireTrue(t.args.length===1,"one complete return");return{returned:value(t.args[0]),visited,calls:ctx.calls,reads:ctx.reads,writes:ctx.writes};}
   const edge=t.op==="jump"?t:(check("bool",value(t.condition)),value(t.condition)?t.yes:t.no);
   name=edge.name;arguments_=edge.args.map(value);
  }
 }
 function descriptor(overrides={}){
  const fields={};for(let offset=0;offset<672;offset+=8)fields[offset]=0n;
  Object.assign(fields,{0:0n,8:1n,32:1n,40:0n,48:L,56:R,72:1n,80:1n,576:4n},overrides);return fields;
 }
 function context(programs,fields,options={}){
  const c={fields,calls:[],reads:[],writes:[],options};
  c.call=function(name,a){
   requireTrue(a[0]===S,"ordinary state argument");
   if(name==="dptr"){requireTrue(fields[a[1].toString()],"named normal descriptor");const result=ptr(a[1]);c.reads.push({function:name,arguments:a,result});return result;}
   if(name==="getw"){
    let result;if(a[1]===0n)result=0n;else{requireTrue(isPtr(a[1]),"symbolic descriptor field only");const d=fields[a[1].descriptor.toString()];requireTrue(d&&Object.hasOwn(d,a[1].field.toString()),"declared complete descriptor field");result=d[a[1].field.toString()];}
    c.reads.push({function:name,arguments:a,result});return result;
   }
   if(name==="putw"){requireTrue(isPtr(a[1]),"symbolic record field");fields[a[1].descriptor.toString()][a[1].field.toString()]=number(a[2]);c.writes.push({function:name,arguments:a});return 1n;}
   c.calls.push({function:name,arguments:a});
   if(name==="node_retain")return 1n;
   if(name==="saved_create"){requireTrue(a[2]===0n,"original Saved creation flag");return a[1]===L?A:a[1]===R?B:(()=>{throw Error("INTERPRETER_CONTRACT: unexpected Saved parent");})();}
   if(name==="f64binaryad_multiply_tensor")return options.product;
   if(name==="f64binaryad_computed_leaf")return options.accumulate;
   if(name==="release_backward_saved")return options.release;
   if(name==="f64binaryad_node_valid")return options.node_valid;
   if(name==="f64mmad2806_previous_f64ad_node_valid")return options.base_leaf_valid;
   if(name==="terror")return 0n;
   if(name==="graph_saved_check"){requireTrue(a[1]===A||a[1]===B,"graph check uses present Saved only");return a[1]===A?options.graph_left:options.graph_right;}
   if(name==="so_slot_lookup"||name==="so_saved_live")return execute(programs[name],programs[name].entry,a,c).returned;
   if(name==="f64ad_saved_valid"){
    if(a[1]===0n)return execute(programs[name],programs[name].entry,a,c).returned;
    if(a[1]===A&&a[2]===L)return options.saved_left;
    if(a[1]===B&&a[2]===R)return options.saved_right;
    return 0n;
   }
   throw Error("INTERPRETER_CONTRACT: undeclared opaque call "+name);
  };
  return c;
 }
 function fields(op,lf,rf,extra={}){return{"1":descriptor({32:lf,48:0n,56:0n,...extra.left}),"2":descriptor({32:rf,48:0n,56:0n,...extra.right}),"3":descriptor({40:op,72:lf,80:rf,...extra.output})};}
 const actual={},prior={};for(const [name,row]of Object.entries(input.functions)){requireTrue(same(pin(row.current),row.current_pin),"complete current source pin "+name);requireTrue(same(pin(row.previous),row.previous_pin),"complete previous source pin "+name);actual[name]=parse(row.current);prior[name]=parse(row.previous);}
 function exercise(p){
  const groups={binary:[],node_fields:[],record_saved:[],node_saved:[],saved_check:[],backward:[],zero_saved:[],leaf_domain:[]};
  function add(group,domain,result){const row={domain,...result};groups[group].push(normal(row));return row;}
  const operations=[1n,2n,3n,4n,9n],flags=[0n,1n,2n],types=[4n,3n];
  for(const op of operations)for(const ld of types)for(const rd of types)for(const lf of flags)for(const rf of flags){
   const domain={operation:op,left_dtype:ld,right_dtype:rd,left_flag:lf,right_flag:rf};
   const c=context(p,fields(op,lf,rf,{left:{576:ld},right:{576:rd}}));
   const r=execute(p.binary,"kind",[S,op,L,R],c,new Set(["left_admit","previous"]));
   const single=(lf===1n&&rf===0n)||(lf===0n&&rf===1n),both=lf===1n&&rf===1n,selected=op>=1n&&op<=4n;
   const wanted=selected&&ld===4n&&rd===4n&&(single||both)?"left_admit":"previous";
   expect(r.boundary===wanted,"complete binary kind classification",{domain,expected:wanted,result:r});
   const oc=context(prior,fields(op,lf,rf,{left:{576:ld},right:{576:rd}})),old=execute(prior.binary,"kind",[S,op,L,R],oc,new Set(["left_admit","previous"]));
   expect((old.boundary!==r.boundary)===(op===3n&&single&&ld===4n&&rd===4n),"only new single-gradient multiplication binary class",{domain,old,result:r});
   add("binary",domain,r);
  }
  for(const op of operations)for(const lf of flags)for(const rf of flags){
   const domain={operation:op,left_flag:lf,right_flag:rf,other_original_field_predicates:true};
   const c=context(p,fields(op,lf,rf)),r=execute(p.f64binaryad_node_valid,"fields",[S,N],c,new Set(["binding","no"]));
   const single=(lf===1n&&rf===0n)||(lf===0n&&rf===1n),both=lf===1n&&rf===1n;
   const wanted=op>=1n&&op<=4n&&(single||both)?"binding":"no";
   expect(r.boundary===wanted,"complete cached node flag classification",{domain,expected:wanted,result:r});
   const oc=context(prior,fields(op,lf,rf)),old=execute(prior.f64binaryad_node_valid,"fields",[S,N],oc,new Set(["binding","no"]));
   expect((old.boundary!==r.boundary)===(op===3n&&single),"only new multiplication cached-flag class",{domain,old,result:r});
   add("node_fields",domain,r);
  }
  for(const op of [1n,2n,3n,4n])for(const lf of [0n,1n])for(const rf of [0n,1n]){
   const domain={operation:op,left_flag:lf,right_flag:rf};
   const c=context(p,fields(op,lf,rf,{output:{32:lf|rf}}));
   const r=execute(p.record_body,p.record_body.entry,[S,N,op,L,R],c);
   const saved=c.calls.filter(x=>x.function==="saved_create").map(x=>x.arguments[1]);
   const wantA=op===3n||op===4n?rf===1n:false,wantB=op===3n?lf===1n:op===4n?(lf===1n||rf===1n):false;
   const wanted=[...(wantA?[L]:[]),...(wantB?[R]:[])];
   expect(same(saved,wanted)&&r.returned===N,"unchanged complete record_body Saved direction",{domain,expected:wanted,result:r});
   expect(c.fields["3"]["280"]===(wantA?A:0n)&&c.fields["3"]["288"]===(wantB?B:0n),"exact recorded Saved slots",{domain,expected_left:wantA?A:0n,expected_right:wantB?B:0n,result:r});
   expect(c.calls.filter(x=>x.function==="node_retain").length===(lf||rf?2:0),"original parent retaining remains unchanged",{domain,result:r});
   add("record_saved",domain,r);
  }
  const admitted=[[1n,0n],[0n,1n],[1n,1n]];
  for(const op of [1n,2n,3n,4n])for(const [lf,rf]of admitted)for(const freed of [0n,1n])for(const a of [0n,A])for(const b of [0n,B])for(const qa of [0n,1n])for(const qb of [0n,1n]){
   const domain={operation:op,left_flag:lf,right_flag:rf,freed,left_saved:a,right_saved:b,left_saved_predicate:qa,right_saved_predicate:qb,all_prior_node_geometry_leaf_shape_and_cache_guards:true};
   const c=context(p,fields(op,lf,rf,{output:{280:a,288:b,328:freed}}),{saved_left:qa,saved_right:qb});
   const r=execute(p.f64binaryad_node_valid,"saved",[S,ptr(N),L,R,op],c);
   let accepted;
   if(op<3n)accepted=a===0n&&b===0n&&freed===0n;
   else if(freed===1n)accepted=a===0n&&b===0n;
   else{
    const leftRequired=rf===1n,rightRequired=op===4n||lf===1n;
    accepted=(leftRequired?(a===A&&qa===1n):a===0n)&&(rightRequired?(b===B&&qb===1n):b===0n);
   }
   expect(r.returned===(accepted?1n:0n),"exact multiplication and prior Saved relation",{domain,expected:accepted?1n:0n,result:r});
   add("node_saved",domain,r);
  }
  for(const op of [1n,2n,3n,4n])for(const [lf,rf]of admitted)for(const ga of [0n,1n,2n,U])for(const gb of [0n,1n,2n,U]){
   const a=op>=3n&&rf===1n?A:0n,b=op===4n||(op===3n&&lf===1n)?B:0n;
   const domain={operation:op,left_flag:lf,right_flag:rf,complete_node_valid:1n,freed:0n,left_saved:a,right_saved:b,left_saved_check:ga,right_saved_check:gb};
   const c=context(p,fields(op,lf,rf,{output:{280:a,288:b}}),{node_valid:1n,graph_left:ga,graph_right:gb});
   const r=execute(p.f64binaryad_saved_check,"start",[S,N],c);
   const graph=[];
   let want;
   if(op<3n)want=1n;
   else if(a!==0n&&ga!==1n){graph.push(A);want=0n;}
   else{if(a!==0n)graph.push(A);if(b!==0n){graph.push(B);want=gb;}else want=1n;}
   expect(r.returned===want&&same(c.calls.filter(x=>x.function==="graph_saved_check").map(x=>x.arguments[1]),graph),"complete Saved check order and return propagation",{domain,expected_return:want,expected_graph_checks:graph,result:r});
   expect(c.calls[0].function==="f64binaryad_node_valid","complete node validation precedes all optional Saved routes",{domain,result:r});
   add("saved_check",domain,r);
  }
  for(const op of [3n,4n])for(const [lf,rf]of admitted){
   const domain={operation:op,left_flag:lf,right_flag:rf,complete_node_valid:1n,freed:1n,left_saved:0n,right_saved:0n};
   const c=context(p,fields(op,lf,rf,{output:{328:1n}}),{node_valid:1n});
   const r=execute(p.f64binaryad_saved_check,"start",[S,N],c);
   expect(r.returned===0n&&same(c.calls.map(x=>x.function),["f64binaryad_node_valid","terror"])&&c.calls[1].arguments[1]===5n,"original freed error before absent Saved skipping",{domain,result:r});
   add("saved_check",domain,r);
  }
  for(const valid of [0n,2n,U]){
   const domain={complete_node_valid:valid};
   const c=context(p,fields(3n,0n,1n),{node_valid:valid}),r=execute(p.f64binaryad_saved_check,"start",[S,N],c);
   expect(r.returned===0n&&same(c.calls.map(x=>x.function),["f64binaryad_node_valid","terror"])&&c.calls[1].arguments[1]===7n,"all non-one node validation returns retain original error",{domain,result:r});
   add("saved_check",domain,r);
  }
  for(const [lf,rf]of [[1n,0n],[0n,1n]])for(const retain of [0n,1n,2n])for(const product of [0n,C])for(const accumulate of [0n,1n,2n])for(const release of [0n,1n,2n]){
   const domain={operation:3n,left_flag:lf,right_flag:rf,retain,multiply_result:product,accumulate_result:accumulate,release_result:release,original_node_saved_seed_and_retain_preflight_passed:true};
   const c=context(p,fields(3n,lf,rf),{product,accumulate,release});
   const r=execute(p.f64binaryad_backward,"operation",[S,N,G,retain],c);
   const target=lf===1n?L:R,other=lf===1n?R:L;
   const calls=[{function:"f64binaryad_multiply_tensor",arguments:[S,3n,G,other]}];
   let want=0n;
   if(product!==0n){
    calls.push({function:"f64binaryad_computed_leaf",arguments:[S,target,product]});
    if(accumulate===1n){if(retain===0n){calls.push({function:"release_backward_saved",arguments:[S,N]});want=release;}else want=1n;}
   }
   expect(r.returned===want&&same(c.calls,calls)&&c.writes.length===0,"one requested-side multiply and unchanged accumulate/release boundary",{domain,expected_return:want,expected_calls:calls,result:r});
   add("backward",domain,r);
  }
  for(const retain of [0n,1n,2n])for(const shared of [false,true]){
   const right=shared?L:R,domain={operation:3n,left_flag:1n,right_flag:1n,retain,shared_parent:shared};
   const f=fields(3n,1n,1n,{output:{56:right}}),c=context(p,f),r=execute(p.f64binaryad_backward,"operation",[S,N,G,retain],c,new Set(["mul_left"]));
   const oc=context(prior,fields(3n,1n,1n,{output:{56:right}})),old=execute(prior.f64binaryad_backward,"operation",[S,N,G,retain],oc,new Set(["mul_left"]));
   expect(r.boundary==="mul_left"&&same(r.arguments,old.arguments)&&c.calls.length===0&&c.writes.length===0,"both-gradient path reaches entire original mul_left with exact arguments",{domain,old,result:r});
   add("backward",domain,r);
  }
  for(const op of [1n,2n,4n])for(const [lf,rf]of admitted)for(const retain of [0n,1n,2n]){
   const stop=op===1n?"linear_add_flags":op===2n?"linear_sub_flags":"div_flags",domain={operation:op,left_flag:lf,right_flag:rf,retain};
   const c=context(p,fields(op,lf,rf)),r=execute(p.f64binaryad_backward,"operation",[S,N,G,retain],c,new Set([stop]));
   const oc=context(prior,fields(op,lf,rf)),old=execute(prior.f64binaryad_backward,"operation",[S,N,G,retain],oc,new Set([stop]));
   expect(r.boundary===stop&&same(r.arguments,old.arguments)&&same(c.calls,oc.calls)&&same(c.writes,oc.writes),"prior add/sub/div dispatch boundary unchanged",{domain,old,result:r});
   add("backward",domain,r);
  }
  {
   const c=context(p,{}),r=execute(p.f64ad_saved_valid,"start",[S,0n,L],c);
   expect(r.returned===0n&&c.reads.length===0&&c.writes.length===0&&same(c.calls.map(x=>x.function),["so_saved_live","so_slot_lookup"]),"zero Saved is rejected by complete original token-kind gate before any descriptor read",{result:r});
   add("zero_saved",{Saved_token:0n,slot_kind:5n},r);
  }
  const baseCases=[
   {label:"ordinary_constant",base:1n,overrides:{32:0n,48:0n,56:0n},constant:1n,leaf:0n},
   {label:"ordinary_leaf",base:1n,overrides:{32:1n,48:0n,56:0n},constant:0n,leaf:1n},
   {label:"base_rejected",base:0n,overrides:{32:0n},constant:0n,leaf:0n},
   {label:"base_other_return",base:2n,overrides:{32:0n},constant:0n,leaf:0n},
   {label:"constant_rank4",base:1n,overrides:{32:0n,0:4n},constant:1n,leaf:0n},
   {label:"constant_rank5",base:1n,overrides:{32:0n,0:5n},constant:0n,leaf:0n},
   {label:"constant_numel256",base:1n,overrides:{32:0n,8:256n},constant:1n,leaf:0n},
   {label:"constant_numel257",base:1n,overrides:{32:0n,8:257n},constant:0n,leaf:0n},
   {label:"leaf_numel256",base:1n,overrides:{32:1n,8:256n},constant:0n,leaf:1n},
   {label:"leaf_numel257",base:1n,overrides:{32:1n,8:257n},constant:0n,leaf:0n},
   {label:"constant_nonleaf_op",base:1n,overrides:{32:0n,40:1n},constant:0n,leaf:0n},
   {label:"leaf_nonleaf_op",base:1n,overrides:{32:1n,40:1n},constant:0n,leaf:0n},
   {label:"other_flag",base:1n,overrides:{32:2n},constant:0n,leaf:0n},
   ...[360,384,392].map(k=>({label:"constant_binding_field_"+k,base:1n,overrides:{32:0n,[k]:1n},constant:0n,leaf:0n}))
  ];
  for(const row of baseCases)for(const [name,want]of [["f64divad_constant_leaf_valid",row.constant],["f64inplacead_leaf_valid",row.leaf]]){
   const c=context(p,{"1":descriptor(row.overrides)},{base_leaf_valid:row.base}),r=execute(p[name],"start",[S,L],c);
   expect(r.returned===want,"complete unchanged ordinary leaf/constant predicate",{domain:row,function:name,expected:want,result:r});
   add("leaf_domain",{...row,function:name},r);
  }
  return groups;
 }
 function atomUse(program,block,variable,expected){
  const instructions=program.blocks[block].instructions,constants={};
  for(const i of instructions)if(i.op==="const")constants[i.name]=BigInt(i.attr.value);
  const uses=instructions.filter(i=>i.args.includes(variable)),literals=[];
  for(const i of uses){requireTrue(i.op==="compare.eq"&&i.args[0]===variable&&Object.hasOwn(constants,i.args[1]),"complete equality atom uses "+variable);literals.push(constants[i.args[1]]);}
  const found=[...new Set(literals.map(String))].sort();
  requireTrue(same(found,expected.map(String).sort()),"exact finite atom partition "+variable);
  return{variable,equalities:found,all_instruction_uses_are_these_equalities:true};
 }
 const atoms={
  binary_kind:[
   atomUse(actual.binary,"kind","kind_operation",[1n,2n,3n,4n]),
   atomUse(actual.binary,"kind","v16",[4n]),atomUse(actual.binary,"kind","v21",[4n]),
   atomUse(actual.binary,"kind","v26",[0n,1n]),atomUse(actual.binary,"kind","v31",[0n,1n])],
  node_fields:[atomUse(actual.f64binaryad_node_valid,"fields","v206",[1n,2n,3n,4n]),
   atomUse(actual.f64binaryad_node_valid,"fields","v221",[0n,1n]),atomUse(actual.f64binaryad_node_valid,"fields","v226",[0n,1n])]
 };
 const groups=exercise(actual);
 const controls=[
  {name:"binary_multiplication_single_flag_omitted",function:"binary",
   before:"  single_supported_operation:bool = bool.or(single_previous_operation,v12)\n",
   after:"  single_supported_operation:bool = bool.or(single_previous_operation,div_selected)\n"},
  {name:"node_multiplication_single_flag_omitted",function:"f64binaryad_node_valid",
   before:"  single_node_supported_operation:bool = bool.or(single_node_previous_operation,v212)\n",
   after:"  single_node_supported_operation:bool = bool.or(single_node_previous_operation,div_node_selected)\n"},
  {name:"right_only_mul_requires_nonzero_right_saved",function:"f64binaryad_node_valid",
   before:"  mul_no_right_absent:bool = compare.eq(mul_no_right_b,mul_no_right_zero)\n",
   after:"  mul_no_right_absent:bool = compare.ne(mul_no_right_b,mul_no_right_zero)\n"},
  {name:"optional_right_saved_applied_to_division",function:"f64binaryad_node_valid",
   before:"  mul_saved_three:u64 = const() {\"value\":3}\n",
   after:"  mul_saved_three:u64 = const() {\"value\":4}\n"},
  {name:"single_multiply_targets_unrequested_leaf",function:"f64binaryad_backward",
   before:"  mul_single_target:u64 = select(mul_single_left_needed,mul_single_left,mul_single_right)\n",
   after:"  mul_single_target:u64 = select(mul_single_left_needed,mul_single_right,mul_single_left)\n"},
  {name:"single_multiply_uses_requested_operand",function:"f64binaryad_backward",
   before:"  mul_single_other:u64 = select(mul_single_left_needed,mul_single_right,mul_single_left)\n",
   after:"  mul_single_other:u64 = select(mul_single_left_needed,mul_single_left,mul_single_right)\n"},
  {name:"single_multiply_passes_wrong_operation",function:"f64binaryad_backward",
   before:"  mul_single_three:u64 = const() {\"value\":3}\n",
   after:"  mul_single_three:u64 = const() {\"value\":4}\n"},
  {name:"absent_right_saved_returns_failure",function:"f64binaryad_saved_check",
   before:"  branch mul_check_absent yes() right_present(right_s,v23)\n",
   after:"  branch mul_check_absent zero() right_present(right_s,v23)\n"}
 ];
 const rejected=[];
 for(const control of controls){
  const text=actual[control.function].text;
  requireTrue(text.split(control.before).length===2,"one semantic control mutation");
  const changed=text.replace(control.before,control.after),mutated={...actual,[control.function]:parse(changed)};
  let failure=null;
  try{exercise(mutated);}catch(e){if(!e.semantic)throw e;failure={message:e.message,details:e.details};}
  requireTrue(failure,"semantic mutation must be rejected");
  rejected.push({...control,modified_source_pin:pin(changed),rejected:true,reason:"original semantic expectation failed; not parsing, budget or unsupported-operation failure",first_failure:failure});
 }
 return normal({
  schema:"heptatorch.singlemul3400.finite-source-routes.r157.v1",
  status:"PASS_COMPLETE_DECLARED_FINITE_SOURCE_ROUTE_CHECKS",
  source:input.source,parent:input.parent,
  functions:Object.fromEntries(Object.entries(input.functions).map(([n,r])=>[n,{current:r.current_pin,previous:r.previous_pin}])),
  finite_atom_census:atoms,
  counts:Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,v.length])),
  total_complete_cells:Object.values(groups).reduce((n,v)=>n+v.length,0),
  unfinished_cells:0,discarded_cells:0,semantic_negative_controls:rejected.length,
  groups,negative_controls:rejected,
  declared_domain:{
   binary_kind:"Every operation equality class {1,2,3,4,other}, each dtype class {4,other}, and each flag class {0,1,other}; ordinary validated descriptors and unchanged earlier valid() calls are premises.",
   node_fields:"Every operation/flag equality class, conditional on all unchanged original geometry, descriptor, parent-order and numeric-range predicates. Exact other-field normal fixtures are used.",
   record_saved:"Complete unchanged record_body evaluated on operations1..4, normalized 0/1 flags, nonfailed ordinary parent retaining and Saved creation; no tensor values or allocation effects are evaluated.",
   node_saved:"Operations1..4 with normalized single/both flags, freed0/1, absent/present Saved tokens and every 0/1 required-Saved validity outcome. The complete original zero-token rejection chain is evaluated.",
   saved_check:"Complete node_valid is a caller precondition, including the preceding Saved relation. All observed optional Saved routes retain validation first, freed error5, invalid-node error7 and full selected-check return order.",
   backward:"Complete original node/Saved/seed/retain preflight has already passed. Arithmetic and accumulation/release helpers are opaque call boundaries with explicit outcomes. Only caller target/order/arguments are proved.",
   leaf_domain:"Complete unchanged leaf/constant function boundaries and every listed scalar field check, conditional on the unchanged full prior F64 node-valid predicate.",
   values:"All integers are exact u64 BigInt values. Descriptor fields are named symbolic dictionary entries; there is no process memory access and no tensor floating-point computation."
  },
  limitations:{
   no_original_runtime_or_observer_execution:true,no_Torch_execution:true,no_memory_or_owner_safety_qualification:true,
   no_hidden_callee_side_effect_or_numeric_equivalence_claim:true,no_broader_shape_rank_alias_or_resource_qualification:true,
   no_family_source_universal_proof:true,no_default_runtime_promotion:true,complete_PyTorch_rewrite_claim:false
  }
 });
}
