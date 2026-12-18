function emitPortableRankNForward(whole2877,argumentFragment,originalFunctionsRaw,identity) {
 "use strict";
 const PREFIX="scoped3204_rankn_forward_v1_";
 const need=(x,m)=>{if(!x)throw Error("portable forward: "+m);};
 const equal=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 need(equal(identity(whole2877),{bytes:9367458,sha256:"fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab"}),"whole fixed2877");
 need(equal(identity(argumentFragment),{bytes:53364,sha256:"43e74e7e3789c451aa861245348c194c0c629bb01dafb28e4bb9ffa4e76dbdef"}),"whole published argument fragment");
 need(equal(identity(originalFunctionsRaw),{bytes:119385,sha256:"240625ed07bdaa3f5c273f94a101c1586d07e1d94a7db83f445f4981f9719c1c"}),"whole fixed original restore basis");
 function functions(raw){const out={};for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!out[m[1]],"unique "+m[1]);out[m[1]]=m[0];}return out;}
 const old=functions(whole2877),fragment=functions(argumentFragment),basis=JSON.parse(originalFunctionsRaw);
 need(Object.keys(old).length===2877&&Object.keys(fragment).length===11,"whole function censuses");
 const validators=Object.fromEntries(Object.entries(fragment).filter(([n])=>n.startsWith("ranknmmad3128_")));
 need(Object.keys(validators).length===9,"exact nine validators only; no argument wrapper imported");
 const dependencies=Object.entries(basis).filter(([n,b])=>old[n]===b).map(([name,body])=>({name,...identity(body)}));
 need(dependencies.length===28,"all 28 identical original dependencies");
 const args=(...names)=>names.map(n=>[n,["s","o"].includes(n)?"mutbuf":n==="r"?"readbuf":"u64"]);
 class F {
  constructor(suffix,arguments_){this.name=PREFIX+suffix;this.arguments=arguments_;this.lines=[];this.labels=new Map();this.edges=[];this.count=0;this.start=this.block("start",arguments_);}
  block(label,arguments_){need(!this.labels.has(label),"unique block");const values=arguments_.map(([n])=>label+"_"+n);need(values.length<=16&&new Set(values).size===values.length,"bounded block");this.labels.set(label,values.length);this.lines.push("block "+label+"("+values.map((n,i)=>n+":"+arguments_[i][1]).join(",")+")");return values;}
  emit(kind,op,values=[],attrs){const n="v"+(++this.count);this.lines.push("  "+n+":"+kind+" = "+op+"("+values.join(",")+")"+(attrs===undefined?"":" "+JSON.stringify(attrs)));return n;}
  const(n){return this.emit("u64","const",[],{value:n});}
  call(n,...a){return this.emit("u64","call",a,{function:n});}
  own(n,...a){return this.call(PREFIX+n,...a);}
  op(n,...a){return this.emit(n.startsWith("compare.")||n.startsWith("bool.")?"bool":"u64",n,a);}
  choose(c,a,b){return this.emit("u64","select",[c,a,b]);}
  at(p,k){return k===0?p:this.op("int.add.wrap",p,this.const(k));}
  load(s,p,k=0){return this.call("getw",s,this.at(p,k));}
  branch(c,l,la,r,ra){this.edges.push([l,la.length],[r,ra.length]);this.lines.push("  branch "+c+" "+l+"("+la.join(",")+") "+r+"("+ra.join(",")+")");}
  jump(l,a=[]){this.edges.push([l,a.length]);this.lines.push("  jump "+l+"("+a.join(",")+")");}
  ret(v){this.lines.push("  ret("+v+")");}
  done(){for(const[l,n]of this.edges)need(this.labels.get(l)===n,"whole edge arity");return"fn "+this.name+"("+this.start.map((n,i)=>n+":"+this.arguments[i][1]).join(",")+") -> (u64) effects(read,write,trap) entry(start)\n"+this.lines.join("\n")+"\nend\n";}
 }
 const result=(f,label,value)=>{f.block(label,[]);f.ret(f.const(value));};
 const error=(f,label,value)=>{const[s]=f.block(label,args("s"));f.ret(f.call("terror",s,f.const(value)));};
 const all=(f,...v)=>v.slice(1).reduce((a,b)=>f.op("bool.and",a,b),v[0]);
 const added={...validators},derivations=[];
 const add=f=>{need(!added[f.name]&&!old[f.name],"fresh complete function");added[f.name]=f.done();};
 function derive(name,suffix,changes){
  const original=basis[name];need(typeof original==="string","fixed complete basis "+name);
  let raw=original;const edits=[];
  for(const[before,after]of [["fn "+name+"(","fn "+PREFIX+suffix+"("],...changes]){
   need(before!==after&&!raw.includes(after),"unique inverse image "+name);
   const positions=[];for(let at=raw.indexOf(before);at>=0;at=raw.indexOf(before,at+before.length))positions.push(at);
   need(positions.length>0,"complete edit "+name);
   const input=identity(raw);raw=raw.split(before).join(after);
   const afterPositions=[];for(let at=raw.indexOf(after);at>=0;at=raw.indexOf(after,at+after.length))afterPositions.push(at);
   need(afterPositions.length===positions.length,"exact whole inverse multiplicity "+name);
   edits.push({before,after,count:positions.length,positions_before:positions,positions_after:afterPositions,input,output:identity(raw)});
  }
  let inverse=raw,coordinate=raw;
  for(const e of [...edits].reverse()){
   inverse=inverse.split(e.after).join(e.before);
   for(const at of [...e.positions_after].reverse()){need(coordinate.slice(at,at+e.after.length)===e.after,"coordinate inverse");coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}
  }
  need(inverse===original&&coordinate===original,"both entire original inverses "+name);
  need(!added[PREFIX+suffix]&&!old[PREFIX+suffix],"fresh specialization");
  added[PREFIX+suffix]=raw;
  derivations.push({original_name:name,derived_name:PREFIX+suffix,complete_original:original,complete_derived:raw,original:identity(original),derived:identity(raw),edits,whole_global_inverse:true,whole_coordinate_inverse:true});
 }
 let f,s,node,dtype;
 f=new F("dtype",args("dtype"));[dtype]=f.start;f.ret(f.choose(f.op("bool.or",f.op("compare.eq",dtype,f.const(0)),f.op("compare.eq",dtype,f.const(4))),f.const(1),f.const(0)));add(f);
 f=new F("available",args("s","node","dtype"));[s,node,dtype]=f.start;
 f.branch(f.op("compare.eq",dtype,f.const(4)),"wide",[s,node],"single",[s,node,dtype]);
 [s,node]=f.block("wide",args("s","node"));f.ret(f.call("rankn_f64_binary_available",s,node));
 [s,node,dtype]=f.block("single",args("s","node","dtype"));f.branch(f.op("compare.eq",dtype,f.const(0)),"f32",[s,node],"format",[s]);
 [s,node]=f.block("f32",args("s","node"));f.ret(f.call("rankn_f32_binary_available",s,node));error(f,"format",7);add(f);
 f=new F("admit",args("s","node","dtype"));[s,node,dtype]=f.start;
 const prior=f.call("rankn_previous_valid",s,node);f.branch(f.op("compare.eq",prior,f.const(1)),"state",[s,node,dtype],"zero",[]);
 [s,node,dtype]=f.block("state",args("s","node","dtype"));
 const plain=f.call("ranknmmad3128_plain",s,node),actual=f.call("tensor_dtype",s,node);
 f.branch(all(f,f.op("compare.eq",plain,f.const(1)),f.op("compare.eq",actual,dtype),f.op("compare.eq",f.own("dtype",dtype),f.const(1))),"yes",[],"format",[s]);
 result(f,"yes",1);result(f,"zero",0);error(f,"format",7);add(f);
 derive("int64mm2962_offset_add","offset_add",[]);
 derive("int64mm_v1_value","value",[
  ['call(start_s,start_node) {"function":"rankn_i64_binary_available"}','call(start_s,start_node,start_dtype) {"function":"'+PREFIX+'available"}'],
  ['"function":"int64mm2962_offset_add"','"function":"'+PREFIX+'offset_add"']
 ]);
 derive("int64mm_v1_point","point",[
  ['"function":"int64mm_v1_value"','"function":"'+PREFIX+'value"'],
  ['int.mul.wrap(wide_left,wide_right)','call(wide_left,wide_right) {"function":"mul64"}'],
  ['int.add.wrap(wide_total,v13)','call(wide_total,v13) {"function":"add64"}'],
  ['int.mul.wrap(single_left,single_right)','call(single_left,single_right) {"function":"mulf"}'],
  ['int.add.wrap(single_total,v17)','call(single_total,v17) {"function":"addf"}']
 ]);
 f=new F("store",args("s","node","index","word","dtype"));let index,word,available,p,encoded;[s,node,index,word,dtype]=f.start;
 available=f.own("available",s,node,dtype);f.branch(f.op("compare.ne",available,f.const(0)),"offset",[s,node,index,word,dtype,available],"corrupt",[s]);
 [s,node,index,word,dtype,available]=f.block("offset",args("s","node","index","word","dtype","available"));
 p=f.call("dptr",s,node);encoded=f.call("rankn_checked_linear_offset",s,f.load(s,p),f.call("rankn_shape_base",s,node),f.call("rankn_stride_base",s,node),index,available);
 f.branch(f.op("compare.ne",encoded,f.const(0)),"write",[s,p,word,dtype,encoded],"corrupt",[s]);
 [s,p,word,dtype,encoded]=f.block("write",args("s","p","word","dtype","encoded"));
 const width=f.call("dtype_width",dtype),relative=f.op("int.sub.wrap",encoded,f.const(1)),delta=f.op("int.mul.wrap",relative,width);
 f.ret(f.call("typed_store",s,f.op("int.add.wrap",f.load(s,p,16),delta),width,word));error(f,"corrupt",9);add(f);
 derive("int64mm_v1_fill","fill",[
  ['"function":"int64mm_v1_point"','"function":"'+PREFIX+'point"'],
  ['call(store_s,store_output,store_i,store_value) {"function":"int64mm_v1_store"}','call(store_s,store_output,store_i,store_value,store_dtype) {"function":"'+PREFIX+'store"}']
 ]);
 derive("int64mm_v1_tensor","tensor",[
  ['  v10:u64 = const() {"value":2}\n  v11:bool = compare.eq(v5,v10)\n  v12:u64 = const() {"value":2}\n  v13:bool = compare.eq(v5,v12)\n  v14:bool = bool.or(v11,v13)\n  v15:bool = bool.and(v9,v14)\n','  numeric_dtype:u64 = call(v5) {"function":"'+PREFIX+'dtype"}\n  numeric_one:u64 = const() {"value":1}\n  numeric_allowed:bool = compare.eq(numeric_dtype,numeric_one)\n  v15:bool = bool.and(v9,numeric_allowed)\n'],
  ['"function":"int64mm_v1_admit"','"function":"'+PREFIX+'admit"'],
  ['"function":"int64mm_v1_fill"','"function":"'+PREFIX+'fill"']
 ]);
 derive("int64mm_v2_publish","publish",[
  ['  v20:u64 = const() {"value":2}\n  v21:bool = compare.eq(v19,v20)\n  v22:u64 = const() {"value":2}\n  v23:bool = compare.eq(v19,v22)\n  v24:bool = bool.or(v21,v23)\n','  publish_dtype:u64 = call(v19) {"function":"'+PREFIX+'dtype"}\n  publish_one:u64 = const() {"value":1}\n  v24:bool = compare.eq(publish_dtype,publish_one)\n']
 ]);
 f=new F("run",args("s","left","right"));let left,right,a,b,start,y,token;[s,left,right]=f.start;
 a=f.call("rankn_previous_public_node",s,left);f.branch(f.op("compare.ne",a,f.const(0)),"right",[s,a,right],"zero",[]);
 [s,a,right]=f.block("right",args("s","a","right"));b=f.call("rankn_previous_public_node",s,right);f.branch(f.op("compare.ne",b,f.const(0)),"rank",[s,a,b],"zero",[]);
 [s,a,b]=f.block("rank",args("s","a","b"));const ar=f.load(s,f.call("dptr",s,a)),br=f.load(s,f.call("dptr",s,b));
 f.branch(f.op("bool.or",f.op("compare.gt",ar,f.const(4)),f.op("compare.gt",br,f.const(4))),"make",[s,a,b],"format",[s]);
 [s,a,b]=f.block("make",args("s","a","b"));start=f.call("getw",s,f.const(8));y=f.own("tensor",s,a,b);f.branch(f.op("compare.ne",y,f.const(0)),"publish",[s,y,start],"zero",[]);
 [s,y,start]=f.block("publish",args("s","y","start"));token=f.own("publish",s,y,f.const(32));f.branch(f.op("compare.ne",token,f.const(0)),"finish",[s,start,token],"zero",[]);
 [s,start,token]=f.block("finish",args("s","start","token"));const done=f.call("finish_command",s,start),status=f.call("getw",s,f.const(0));
 f.branch(all(f,f.op("compare.ne",done,f.const(0)),f.op("compare.eq",status,f.const(0))),"done",[token],"zero",[]);
 [token]=f.block("done",args("token"));f.ret(token);result(f,"zero",0);error(f,"format",7);f.name=PREFIX+"run_body";add(f);
 f=new F("run",args("s","left","right"));[s,left,right]=f.start;
 const callerCache=f.call("getw",s,f.const(80)),answer=f.own("run_body",s,left,right),callerStatus=f.call("getw",s,f.const(0));
 f.branch(all(f,f.op("compare.ne",answer,f.const(0)),f.op("compare.eq",callerStatus,f.const(0))),"restore",[s,callerCache,answer],"zero",[]);
 let cache;[s,cache,token]=f.block("restore",args("s","cache","token"));f.call("putw",s,f.const(80),cache);f.ret(token);result(f,"zero",0);add(f);
 const suffix=Object.values(added).join(""),whole=whole2877+suffix;
 need(whole.slice(0,-suffix.length)===whole2877,"whole appended suffix inverse");
 const map=functions(whole);need(Object.keys(map).length===Object.keys(old).length+Object.keys(added).length,"whole function census");
 need(Object.entries(old).every(([n,b])=>map[n]===b),"all2877 original bodies unchanged");
 return{schema:"heptatorch.scoped-main3204-typed2877.portable-rankn-forward-source.v1",status:"SOURCE_COMPONENT_ONLY_PRODUCTION_HOLD",prefix:PREFIX,entry:PREFIX+"run",added,derivations,whole,suffix,source:identity(whole),suffix_identity:identity(suffix),original:identity(whole2877),functions:Object.keys(map).length,original_functions_unchanged:2877,all_original_production_callsites_unchanged:true,argument_wrapper_imported:false,complete_shared_basis_identities:dependencies,whole_append_inverse:true,qualification:{native:false,Torch:false,current3204_whole_equivalence:false,public_opcode32_integrated:false,gradient_integrated:false,production:"HOLD"}};
}