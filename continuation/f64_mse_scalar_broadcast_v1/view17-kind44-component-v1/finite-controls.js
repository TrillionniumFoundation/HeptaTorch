function runView44FiniteControls(inlineComponent,twoBodyComponent,originals,originalView,U){
"use strict";
const MASK=(1n<<64n)-1n,checks=[],cases=[];
function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial_result={checks,cases};throw e;}}
const stringify=x=>JSON.stringify(x,(_,v)=>typeof v==="bigint"?v.toString():v);
const eq=(a,b)=>stringify(a)===stringify(b),p=n=>1000000n+n*1024n;
const read=(s,a)=>s.memory.get(a)||0n;
function write(s,a,v){s.memory.set(a,BigInt(v));return 1n;}
const field=(s,n,k)=>read(s,p(n)+BigInt(k)),count=shape=>shape.reduce((a,b)=>a*BigInt(b),1n);
function strides(shape){let x=1n;const out=Array(shape.length);for(let i=shape.length-1;i>=0;i--){out[i]=x;x*=BigInt(Math.max(shape[i],1));}return out;}
const slot=(kind,id)=>4000000n+kind*200000n+id*64n;
function state(shape,options={}){
 const s={memory:new Map(),buffer_length:16777216,events:[],actual_calls:{},external_calls:{},steps:0,options,next_slot:3000n,allocations:0,node_retains:0,storage_retains:0,version_retains:0,refs:new Map(),storage_refs:new Map(),version_refs:new Map(),node_ids:[1n],parent:1n,next_data:9000000n};
 write(s,8n,2n);write(s,120n,10n);write(s,80n,0n);
 const dtype=BigInt(options.dtype===undefined?4:options.dtype),req=BigInt(options.requires===undefined?1:options.requires),kind=BigInt(options.kind||0),n=1n,ps=p(n),st=strides(shape);
 for(let off=0n;off<672n;off+=8n)write(s,ps+off,0n);
 for(const [off,val]of [[0,BigInt(shape.length)],[8,count(shape)],[16,8000000n],[32,req],[40,kind],[64,n],[192,1001n],[200,2n],[208,1n],[216,2001n],[224,3001n],[240,1n],[304,1n],[320,options.bad_generation?999n:1n],[408,BigInt(options.view_flag||0)],[576,dtype]])write(s,ps+BigInt(off),val);
 shape.forEach((v,i)=>write(s,ps+96n+BigInt(i*8),BigInt(v)));st.forEach((v,i)=>write(s,ps+128n+BigInt(i*8),v));
 write(s,slot(1n,1001n)+16n,2001n);write(s,slot(1n,1001n)+24n,3001n);write(s,slot(1n,1001n)+40n,count(shape)*(dtype===0n?4n:8n));write(s,slot(3n,2001n)+24n,count(shape)*(dtype===0n?4n:8n));
 s.refs.set(n,1n);s.storage_refs.set(2001n,1n);s.version_refs.set(3001n,1n);
 if(options.clone){const clone=2n,cs=p(clone);for(let off=0n;off<672n;off+=8n)write(s,cs+off,read(s,ps+off));write(s,cs+40n,17n);write(s,cs+48n,1n);write(s,cs+64n,clone);write(s,cs+320n,2n);s.node_ids.push(clone);s.parent=clone;s.refs.set(clone,1n);write(s,8n,3n);}
 for(let i=0;i<4;i++)write(s,10000n+BigInt(i*8),0n);
 return s;
}
function shapeOf(s,n){return Array.from({length:Number(field(s,n,0))},(_,i)=>Number(field(s,n,96+i*8)));}
function geometry(s,n){if(n===0n||field(s,n,240)!==1n)return false;const shape=shapeOf(s,n);return shape.length<=4&&field(s,n,8)===count(shape)&&field(s,n,216)>0n&&field(s,n,224)>0n&&(!s.options.bad_geometry||n===s.parent);}
function contiguous(s,n){if(s.options.noncontiguous&&n===s.parent)return false;const shape=shapeOf(s,n);if(count(shape)===0n)return true;let x=1n;for(let i=shape.length-1;i>=0;i--){if(shape[i]>1&&field(s,n,128+i*8)!==x)return false;x*=BigInt(shape[i]);}return true;}
let functions={};
 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }

function external(name,a,s){
 s.external_calls[name]=(s.external_calls[name]||0)+1;
 if(name==="getw"||/^main3884calls_getw_/.test(name)||name==="so_uget")return read(a[0],a[1]);
 if(name==="putw"||name==="so_uput"){const value=write(a[0],a[1],a[2]);if(name==="putw"&&s.options.bad_binding&&a[1]===p(read(s,8n)-1n)+664n&&a[2]===1n)write(s,p(read(s,8n)-1n)+360n,1n);return value;}
 if(name==="dptr")return p(a[1]);
 if(name==="cumprodad3845_field")return field(s,a[1],a[2]);
 if(name==="terror"){if(read(s,0n)===0n)write(s,0n,a[1]);s.events.push({call:name,status:a[1].toString()});return 0n;}
 if(name==="valid")return a[1]>0n&&a[1]<read(s,8n)&&field(s,a[1],240)===1n?1n:0n;
 if(name==="is_contiguous"||name==="is_dense")return contiguous(s,a[1])?1n:0n;
 if(name==="dtype_width")return a[0]===0n?4n:a[0]===4n||a[0]===2n?8n:a[0]===1n?1n:0n;
 if(name==="object_address")return a[1];
 if(name==="descriptor_page"){s.events.push({call:name,node:a[1].toString()});if(s.options.fail_descriptor){write(s,0n,3n);return 0n;}return 1n;}
 if(name==="storage_capacity"){if(s.options.fail_capacity){write(s,0n,3n);return 0n;}return 1n;}
 if(name==="memory_fill"){for(let k=0n;k<a[2];k+=8n)write(s,a[1]+k,a[3]);s.node_ids.push((a[1]-1000000n)/1024n);return 1n;}
 if(name==="so_slot_new"){const id=s.next_slot++;s.events.push({call:name,kind:a[1].toString(),id:id.toString()});return id;}
 if(name==="so_slot_lookup")return slot(a[1],a[2]);
 if(name==="so_slot_drop")return 0n;
 if(name==="alloc"){s.allocations++;s.events.push({call:name,bytes:a[1].toString()});const at=s.next_data;s.next_data+=a[1]+64n;write(s,80n,4000n+BigInt(s.allocations));return at;}
 if(name==="so_storage_retain"){s.storage_retains++;s.events.push({call:name,id:a[1].toString()});if(s.options.fail_storage)return 1n;s.storage_refs.set(a[1],(s.storage_refs.get(a[1])||0n)+1n);return 0n;}
 if(name==="so_version_retain"){s.version_retains++;s.events.push({call:name,id:a[1].toString()});if(s.options.fail_version)return 1n;s.version_refs.set(a[1],(s.version_refs.get(a[1])||0n)+1n);return 0n;}
 if(name==="so_storage_live")return s.storage_refs.has(a[1])?slot(3n,a[1]):0n;
 if(name==="so_version_live")return s.version_refs.has(a[1])?slot(4n,a[1]):0n;
 if(name==="node_retain"){s.node_retains++;s.events.push({call:name,node:a[1].toString(),ordinal:s.node_retains});if(s.options.fail_node_retain===s.node_retains){write(s,0n,9n);return 0n;}s.refs.set(a[1],(s.refs.get(a[1])||0n)+1n);write(s,p(a[1])+208n,field(s,a[1],208)+1n);return 1n;}
 if(name==="tversion")return 7n;
 if(name==="typed_autograd217_gradient_structure")return geometry(s,a[1])?1n:0n;
 if(name==="f64mmad2806_previous_f64ad_node_valid")return geometry(s,a[1])&&field(s,a[1],576)===4n&&field(s,a[1],40)===0n&&field(s,a[1],408)===0n&&field(s,a[1],664)===0n?1n:0n;
 if(name==="f64mmad2806_clone_valid")return geometry(s,a[1])&&field(s,a[1],576)===4n&&field(s,a[1],40)===17n&&field(s,a[1],48)>0n&&field(s,a[1],32)===1n&&field(s,a[1],408)===0n&&field(s,a[1],664)===0n?1n:0n;
 if(name==="rankn_adview_common_private_base")return geometry(s,a[1])&&field(s,a[1],320)===a[2]?p(a[1]):0n;
 if(name==="gradient_parent_count")return field(s,a[1],40)===0n?0n:1n;
 if(name==="graph_parent_at"||name==="gradient_parent_at")return a[2]===0n?field(s,a[1],48):0n;
 if(name==="softmin_output_previous_route_new_edges")return 1n;
 if(name==="mse3608_selected")return 0n;
 if(name==="taddr"){let remaining=a[2],offset=0n;const shape=shapeOf(s,a[1]);for(let i=shape.length-1;i>=0;i--){const d=BigInt(shape[i]);if(d===0n)throw Error("NON_NATIVE no empty tensor address");offset+=(remaining%d)*field(s,a[1],128+i*8);remaining/=d;}return field(s,a[1],16)+offset*(field(s,a[1],576)===0n?4n:8n);}
 throw Error("NON_NATIVE unmodeled external "+name);
}
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  s.actual_calls[name]=(s.actual_calls[name]||0)+1;
  const f=functions[name];let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));let transition=false;
   const read=x=>{if(!v.has(x))throw Error("unbound "+x);return v.get(x);},as=x=>x?x.split(",").map(read):[];
   for(const line of b.lines){let m;if((m=/^  ret\(([^)]*)\)$/.exec(line)))return read(m[1]);
    if((m=/^  jump ([^(]+)\(([^)]*)\)$/.exec(line))){block=m[1];values=as(m[2]);transition=true;break;}
    if((m=/^  branch ([^ ]+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){const q=read(m[1]);block=q?m[2]:m[4];values=as(q?m[3]:m[5]);transition=true;break;}
    m=/^  ([^:]+):[^ ]+ = ([^(]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unsupported actual HIA line "+line);const a=as(m[3]),op=m[2];let r;
    if(op==="const")r=BigInt(/^\{"value":([0-9]+)\}$/.exec(m[4])[1]);
    else if(op==="call")r=invoke(JSON.parse(m[4]).function,a,s);
    else if(op==="compare.eq")r=a[0]===a[1];else if(op==="compare.ne")r=a[0]!==a[1];else if(op==="compare.lt")r=a[0]<a[1];else if(op==="compare.le")r=a[0]<=a[1];else if(op==="compare.gt")r=a[0]>a[1];else if(op==="compare.ge")r=a[0]>=a[1];
    else if(op==="bool.and")r=a[0]&&a[1];else if(op==="bool.or")r=a[0]||a[1];else if(op==="bool.not")r=!a[0];
    else if(op==="bit.or")r=a[0]|a[1];else if(op==="bit.and")r=a[0]&a[1];
    else if(op==="buffer.len")r=BigInt(a[0].buffer_length);else if(op==="int.cast")r=BigInt(a[0])&MASK;
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;else if(op==="int.div.checked"){if(a[1]===0n)throw Error("NON_NATIVE divide by zero");r=a[0]/a[1];}
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 }

function observation(s,returned){return{scope:"NON_NATIVE exact HIA instructions; declared fake storage/Owner/base-validator primitives",returned:returned.toString(),error:read(s,0n).toString(),parent:s.parent.toString(),allocations:s.allocations,node_retains:s.node_retains,storage_retains:s.storage_retains,version_retains:s.version_retains,events:s.events,refs:[...s.refs].map(([k,v])=>[k.toString(),v.toString()]),storage_refs:[...s.storage_refs].map(([k,v])=>[k.toString(),v.toString()]),version_refs:[...s.version_refs].map(([k,v])=>[k.toString(),v.toString()]),complete_memory:[...s.memory].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([k,v])=>[k.toString(),v.toString()]),actual_calls:s.actual_calls,external_calls:s.external_calls,steps:s.steps};}
function comparable(row){const out={...row};delete out.actual_calls;delete out.external_calls;delete out.steps;return out;}
const baseBodies=Object.fromEntries(originals.functions.map(x=>[x.name,x.complete_body]));
for(const row of originals.functions)need(eq(U.identity(row.complete_body),row.identity),"complete original HIA body identity "+row.name);
function execute(label,component,shape,newShape,options={}){
 const bodies={...baseBodies,...component.body_map};functions={};for(const [n,raw]of Object.entries(bodies))functions[n]=parseFunction(n,raw);
 const s=state(shape,options);newShape.slice(0,4).forEach((x,i)=>write(s,10000n+BigInt(i*8),BigInt(x)));
 let returned;try{returned=invoke("view",[s,options.invalid_handle?999n:s.parent,BigInt(newShape.length),10000n],s);}catch(error){error.complete_failed_case={label,input:{shape,newShape,options},state:observation(s,0n)};error.complete_partial_result={checks,cases};throw error;}
 const raw=observation(s,returned);
 const row={label,input:{shape,newShape,options},complete_original_return:raw};cases.push(row);return{s,returned,row};
}
const plans=[
 {label:"scalar-to-one",shape:[],to:[1],selected:true},
 {label:"one-to-scalar",shape:[1],to:[],selected:true},
 {label:"rank2",shape:[2,3],to:[3,2],selected:true},
 {label:"rank3",shape:[2,1,3],to:[6],selected:true},
 {label:"rank4",shape:[1,2,2,3],to:[12],selected:true},
 {label:"empty-rank2",shape:[0,3],to:[3,0],selected:true},
 {label:"empty-rank4",shape:[1,0,2,3],to:[0],selected:true},
 {label:"limit256",shape:[256],to:[16,16],selected:true},
 {label:"clone33",shape:[33],to:[3,11],options:{clone:true},selected:true},
 {label:"F32-fallback",shape:[3],to:[1,3],options:{dtype:0},fallback:true},
 {label:"untracked-F64-fallback",shape:[3],to:[3,1],options:{requires:0},fallback:true},
 {label:"count257-fallback",shape:[257],to:[257],fallback:true},
 {label:"nonleaf-fallback",shape:[2],to:[2],options:{kind:63291},fallback:true},
 {label:"invalid-handle",shape:[1],to:[1],options:{invalid_handle:true},error:0},
 {label:"noncontiguous",shape:[2,2],to:[4],options:{noncontiguous:true},error:2},
 {label:"shape-mismatch",shape:[3],to:[4],error:2},
 {label:"rank5",shape:[1],to:[1,1,1,1,1],error:2},
 {label:"shape-cap",shape:[1],to:[262145],error:3},
 {label:"descriptor-failure",shape:[2],to:[2],options:{fail_descriptor:true},error:3},
 {label:"slot-capacity-failure",shape:[2],to:[2],options:{fail_capacity:true},error:3},
 {label:"Storage-retain-failure",shape:[2],to:[2],options:{fail_storage:true},error:9},
 {label:"Version-retain-failure",shape:[2],to:[2],options:{fail_version:true},error:9},
 {label:"graph-parent-retain-failure",shape:[2],to:[2],options:{fail_node_retain:1},error:9},
 {label:"view-root-retain-failure",shape:[2],to:[2],options:{fail_node_retain:2},error:9},
 {label:"root-generation-failure",shape:[2],to:[2],options:{bad_generation:true},error:9},
 {label:"strict-final-binding-failure",shape:[2],to:[2],options:{bad_binding:true},error:5}
];
for(const plan of plans){
 const z=execute(plan.label+"/inline",inlineComponent,plan.shape,plan.to,plan.options||{});
 const y=execute(plan.label+"/two-body",twoBodyComponent,plan.shape,plan.to,plan.options||{});
 need(eq(comparable(z.row.complete_original_return),comparable(y.row.complete_original_return)),plan.label+" complete memory/return/mutating events identical after inline");
 if(plan.selected){
  need(z.returned>0n&&read(z.s,0n)===0n,plan.label+" selected constructor success");
  need(field(z.s,z.returned,40)===44n&&field(z.s,z.returned,32)===1n&&field(z.s,z.returned,576)===4n,plan.label+" kind44 tracked F64");
  need(field(z.s,z.returned,64)===z.returned&&field(z.s,z.returned,48)===z.s.parent&&field(z.s,z.returned,56)===0n,plan.label+" own geometry and original parent graph");
  need(field(z.s,z.returned,72)===1n&&field(z.s,z.returned,80)===0n,plan.label+" requires-grad edge");
  need(field(z.s,z.returned,216)===field(z.s,z.s.parent,216)&&field(z.s,z.returned,224)===field(z.s,z.s.parent,224)&&field(z.s,z.returned,16)===field(z.s,z.s.parent,16),plan.label+" same Storage Version data");
  need(field(z.s,z.returned,160)===0n&&field(z.s,z.returned,256)===0n&&z.s.allocations===0,plan.label+" no F32 gradient storage or new data allocation");
  need(field(z.s,z.returned,408)===1n&&field(z.s,z.returned,640)===z.s.parent&&field(z.s,z.returned,664)===1n&&field(z.s,z.returned,656)===7n,plan.label+" root binding");
  need(z.s.storage_retains===1&&z.s.version_retains===1&&z.s.node_retains===2,plan.label+" one alias and separate original graph/root retains");
  need(eq(shapeOf(z.s,z.returned),plan.to),plan.label+" complete output shape");
 }
 if(plan.fallback){const old=execute(plan.label+"/original",{body_map:{view:originalView}},plan.shape,plan.to,plan.options||{});need(eq(comparable(z.row.complete_original_return),comparable(old.row.complete_original_return)),plan.label+" complete original fallback memory and mutation events unchanged");}
 if(plan.error!==undefined){need(z.returned===0n&&read(z.s,0n)===BigInt(plan.error),plan.label+" original failure status");if(["invalid-handle","noncontiguous","shape-mismatch","rank5","shape-cap","descriptor-failure","slot-capacity-failure"].includes(plan.label))need(z.s.storage_retains===0&&z.s.node_retains===0,plan.label+" rejects before alias or graph/root retain");}
}
const old=execute("original-scalar-gradient-buffer-counterexample",{body_map:{view:originalView}},[],[1]);
need(old.returned>0n&&field(old.s,old.returned,40)===16n&&field(old.s,old.returned,160)>0n&&field(old.s,old.returned,256)>0n,"original scalar view kind16 and F32 gradient allocation");
const rejected=invoke("f64permview_valid_v1",[old.s,old.returned],old.s);cases.push({label:"original-kind44-validator-counterexample",complete_original_return:observation(old.s,rejected)});
need(rejected===0n,"strict kind44 validator rejects original kind16 descriptor");
return{schema:"heptatorch.f64-opcode17-kind44.finite-NON_NATIVE.v1",status:"PASS_FINITE_ACTUAL_TEXT_WITH_DECLARED_PRIMITIVES",checks:checks.length,complete_checks:checks,case_observations:cases.length,cases,actual_original_bodies:originals.functions.map(x=>({name:x.name,identity:x.identity})),primitive_boundaries:["abstract word memory and allocation/slot/Storage/Version primitives","lower original base-node geometry and clone validators","original history softmin route with leaf/clone targets only","Owner transaction rollback, native object addressing, native gradients and GC not modeled"],whole_owner_atomicity_proved:false,actual_CPython:false,actual_native:false,actual_Torch:false};
}
