function emitArgumentAdmissionSources(originalBodies, sourceAdmission, identity) {
 "use strict";
 const PREFIX="ranknmmad3128_";
 const need=(ok,why)=>{if(!ok)throw Error(why);};
 const args=(...names)=>names.map(name=>[name,["s","o"].includes(name)?"mutbuf":name==="r"?"readbuf":"u64"]);
 class FunctionBody {
  constructor(suffix,arguments_) {this.name=PREFIX+suffix;this.arguments=arguments_;this.lines=[];this.labels=new Map();this.edges=[];this.count=0;this.start=this.block("start",arguments_);}
  block(label,arguments_) {need(!this.labels.has(label),"unique native block "+this.name+":"+label);const values=arguments_.map(([name])=>label+"_"+name);need(values.length<=16&&new Set(values).size===values.length,"bounded distinct block arguments");this.labels.set(label,values.length);this.lines.push("block "+label+"("+values.map((v,i)=>v+":"+arguments_[i][1]).join(",")+")");return values;}
  emit(kind,op,values=[],attrs=undefined) {const value="v"+(++this.count);let line="  "+value+":"+kind+" = "+op+"("+values.join(",")+")";if(attrs!==undefined)line+=" "+JSON.stringify(attrs);this.lines.push(line);return value;}
  const(value){return this.emit("u64","const",[],{value});}
  call(name,...values){return this.emit("u64","call",values,{function:name});}
  own(name,...values){return this.call(PREFIX+name,...values);}
  op(name,...values){return this.emit(name.startsWith("compare.")||name.startsWith("bool.")?"bool":"u64",name,values);}
  choose(condition,yes,no){return this.emit("u64","select",[condition,yes,no]);}
  at(pointer,field){return field===0?pointer:this.op("int.add.wrap",pointer,this.const(field));}
  load(state,pointer,field=0){return this.call("getw",state,this.at(pointer,field));}
  put(state,pointer,field,value){return this.call("putw",state,this.at(pointer,field),value);}
  jump(label,values=[]){this.edges.push([label,values.length]);this.lines.push("  jump "+label+"("+values.join(",")+")");}
  branch(condition,left,lv,right,rv){this.edges.push([left,lv.length],[right,rv.length]);this.lines.push("  branch "+condition+" "+left+"("+lv.join(",")+") "+right+"("+rv.join(",")+")");}
  ret(value){this.lines.push("  ret("+value+")");}
  done(){for(const [label,count]of this.edges)need(this.labels.get(label)===count,"exact edge "+this.name+":"+label);return "fn "+this.name+"("+this.start.map((n,i)=>n+":"+this.arguments[i][1]).join(",")+") -> (u64) effects(read,write,trap) entry(start)\n"+this.lines.join("\n")+"\nend\n";}
 }
 const result=(f,label,value)=>{f.block(label,[]);f.ret(f.const(value));};
 const yes=(f,condition)=>f.choose(condition,f.const(1),f.const(0));
 const allof=(f,...conditions)=>conditions.length?conditions.slice(1).reduce((v,c)=>f.op("bool.and",v,c),conditions[0]):f.op("compare.eq",f.const(0),f.const(0));
 const zeroFields=(f,s,p,fields)=>{let merged=f.const(0);for(const field of fields)merged=f.op("bit.or",merged,f.load(s,p,field));return f.op("compare.eq",merged,f.const(0));};
 const emitted={},derivations=[];
 const add=f=>{need(!Object.hasOwn(emitted,f.name),"unique source addition");emitted[f.name]=f.done();};
 let f,s,node,p,dtype,rank,checked,accepted,ashape,bshape,axis,ap,bp,a,b,ar,br,scratch,public_,count,version;
 f=new FunctionBody("dtype",args("dtype"));[dtype]=f.start;f.ret(yes(f,f.op("bool.or",f.op("compare.eq",dtype,f.const(0)),f.op("compare.eq",dtype,f.const(4)))));add(f);
 f=new FunctionBody("basic",args("s","node"));[s,node]=f.start;checked=f.own("geometry",s,node);f.branch(f.op("compare.eq",checked,f.const(1)),"metadata",[s,node],"no",[]);
 [s,node]=f.block("metadata",args("s","node"));p=f.call("dptr",s,node);[rank,dtype]=[f.load(s,p),f.load(s,p,576)];
 const clean=zeroFields(f,s,p,[24,160,168,176,184,248,256,264,272,296,312,336,344,352,368,376,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664]);
 public_=f.load(s,p,200);count=f.call("native_softmin_protocol_public_count",public_);const publicValid=f.op("bool.or",f.op("compare.eq",public_,f.const(0)),f.op("compare.gt",count,f.const(0)));version=f.call("so_version_live",s,f.load(s,p,224));
 accepted=allof(f,clean,publicValid,f.op("compare.eq",f.own("dtype",dtype),f.const(1)),f.op("compare.ge",rank,f.const(1)),f.op("compare.le",rank,f.const(64)),f.op("compare.eq",f.load(s,p,64),node),f.op("compare.le",f.load(s,p,32),f.const(1)),f.op("compare.le",f.load(s,p,208),f.const(4294967295)),f.op("compare.le",f.load(s,p,88),f.load(s,p,208)),f.op("compare.le",f.load(s,p,400),f.const(1)),f.op("compare.gt",version,f.const(0)),f.op("compare.gt",f.load(s,p,320),f.const(0)));
 f.ret(yes(f,accepted));result(f,"no",0);add(f);
 f=new FunctionBody("plain",args("s","node"));[s,node]=f.start;checked=f.own("basic",s,node);f.branch(f.op("compare.eq",checked,f.const(1)),"state",[s,node],"no",[]);[s,node]=f.block("state",args("s","node"));p=f.call("dptr",s,node);accepted=allof(f,zeroFields(f,s,p,[32,40,48,56,72,80,88,280,288,328,360,384,392]),f.op("compare.ge",f.load(s,p,208),f.load(s,p,400)));f.ret(yes(f,accepted));result(f,"no",0);add(f);
 f=new FunctionBody("gradient",args("s","node","scratch"));[s,node,scratch]=f.start;checked=f.own("plain",s,node);f.branch(allof(f,f.op("compare.eq",checked,f.const(1)),f.op("compare.eq",scratch,f.const(0))),"state",[s,node],"no",[]);[s,node]=f.block("state",args("s","node"));p=f.call("dptr",s,node);f.ret(yes(f,f.op("compare.eq",f.load(s,p,208),f.load(s,p,400))));result(f,"no",0);add(f);
 f=new FunctionBody("shape_equal",args("s","a","b"));[s,a,b]=f.start;[ap,bp]=[f.call("dptr",s,a),f.call("dptr",s,b)];[ar,br]=[f.load(s,ap),f.load(s,bp)];accepted=allof(f,f.op("compare.eq",ar,br),f.op("compare.eq",f.load(s,ap,576),f.load(s,bp,576)),f.op("compare.eq",f.load(s,ap,8),f.load(s,bp,8)));f.branch(accepted,"begin",[s,a,b,ar],"no",[]);
 [s,a,b,rank]=f.block("begin",args("s","a","b","rank"));[ashape,bshape]=[f.call("rankn_shape_base",s,a),f.call("rankn_shape_base",s,b)];f.jump("loop",[s,ashape,bshape,rank,f.const(0)]);[s,ashape,bshape,rank,axis]=f.block("loop",args("s","ashape","bshape","rank","axis"));f.branch(f.op("compare.lt",axis,rank),"axis",[s,ashape,bshape,rank,axis],"yes",[]);
 [s,ashape,bshape,rank,axis]=f.block("axis",args("s","ashape","bshape","rank","axis"));const delta=f.op("int.mul.wrap",axis,f.const(8));const left=f.call("getw",s,f.op("int.add.wrap",ashape,delta)),right=f.call("getw",s,f.op("int.add.wrap",bshape,delta));f.branch(f.op("compare.eq",left,right),"loop",[s,ashape,bshape,rank,f.op("int.add.wrap",axis,f.const(1))],"no",[]);result(f,"yes",1);result(f,"no",0);add(f);
 f=new FunctionBody("leaf",args("s","node"));[s,node]=f.start;checked=f.own("basic",s,node);f.branch(f.op("compare.eq",checked,f.const(1)),"state",[s,node],"no",[]);[s,node]=f.block("state",args("s","node"));p=f.call("dptr",s,node);accepted=allof(f,zeroFields(f,s,p,[40,48,56,72,80,280,288,328,400]),f.op("compare.eq",f.load(s,p,32),f.const(1)),f.op("compare.eq",f.load(s,p,208),f.load(s,p,88)));f.branch(accepted,"binding",[s,node],"no",[]);[s,node]=f.block("binding",args("s","node"));f.ret(f.own("binding",s,node));result(f,"no",0);add(f);
 f=new FunctionBody("input",args("s","node"));[s,node]=f.start;const valid=f.call("rankn_previous_valid",s,node);f.branch(f.op("compare.eq",valid,f.const(1)),"classify",[s,node],"no",[]);[s,node]=f.block("classify",args("s","node"));p=f.call("dptr",s,node);f.branch(f.op("compare.eq",f.load(s,p,32),f.const(1)),"leaf",[s,node],"plain",[s,node]);[s,node]=f.block("leaf",args("s","node"));f.ret(f.own("leaf",s,node));[s,node]=f.block("plain",args("s","node"));p=f.call("dptr",s,node);checked=f.own("plain",s,node);f.ret(yes(f,allof(f,f.op("compare.eq",checked,f.const(1)),f.op("compare.eq",f.load(s,p,400),f.const(0)))));result(f,"no",0);add(f);
 for(const target of ["geometry","binding"]) {
  const row=sourceAdmission.whole_specialization_inverses.find(x=>x.new_name===PREFIX+target);need(!!row&&typeof row.complete_original==="string","whole frozen specialization");
  let body=row.complete_original;
  for(const edit of row.edits){need(body.split(edit.before).length-1===edit.occurrences,"exact original substitution census");need(!body.includes(edit.after),"unambiguous complete inverse");body=body.split(edit.before).join(edit.after);}
  need(JSON.stringify(identity(body))===JSON.stringify(row.new),"exact original emitted body "+target);
  let before=body;for(const edit of [...row.edits].reverse()){need(before.split(edit.after).length-1===edit.occurrences,"exact inverse census");before=before.split(edit.after).join(edit.before);}need(before===row.complete_original,"whole original inverse");
  need(!emitted[row.new_name],"one new specialization");emitted[row.new_name]=body;derivations.push(row);
 }
 f=new FunctionBody("command_argument",args("s","opcode","position","handle"));let opcode,position,handle;[s,opcode,position,handle]=f.start;
 const bounded=allof(f,f.op("compare.eq",opcode,f.const(32)),f.op("compare.ge",position,f.const(1)),f.op("compare.le",position,f.const(2)));f.branch(bounded,"lookup",[s,opcode,position,handle],"previous",[s,opcode,position,handle]);
 [s,opcode,position,handle]=f.block("lookup",args("s","opcode","position","handle"));node=f.call("rankn_previous_public_node",s,handle);f.branch(f.op("compare.ne",node,f.const(0)),"rank",[s,opcode,position,handle,node],"zero",[]);
 [s,opcode,position,handle,node]=f.block("rank",args("s","opcode","position","handle","node"));const high=f.op("compare.gt",f.load(s,f.call("dptr",s,node)),f.const(4));f.branch(high,"input",[s,opcode,position,handle,node],"previous",[s,opcode,position,handle]);
 [s,opcode,position,handle,node]=f.block("input",args("s","opcode","position","handle","node"));checked=f.own("input",s,node);f.branch(f.op("compare.eq",checked,f.const(1)),"done",[node],"previous",[s,opcode,position,handle]);
 [node]=f.block("done",args("node"));f.ret(node);
 [s,opcode,position,handle]=f.block("previous",args("s","opcode","position","handle"));f.ret(f.own("previous_command_argument",s,opcode,position,handle));result(f,"zero",0);
 const mainWrapper=f.done().replace("fn "+PREFIX+"command_argument(","fn command_argument(");
 const row=sourceAdmission.integration_whole_inverses.find(x=>x.kind==="whole_dispatch_wrapper"&&x.original_name==="command_argument");need(JSON.stringify(identity(mainWrapper))===JSON.stringify(row.new),"whole existing3204 wrapper exact");
 const old=originalBodies.command_argument;need(typeof old==="string","whole fixed2877 fallback");
 const previousName="scoped3204_previous_command_argument",previous=old.replace("fn command_argument(","fn "+previousName+"(");
 need(previous.replace("fn "+previousName+"(","fn command_argument(")===old,"whole2877 fallback inverse");
 const current=mainWrapper.replace('"function":"ranknmmad3128_previous_command_argument"','"function":"'+previousName+'"');
 need(current.replace('"function":"'+previousName+'"','"function":"ranknmmad3128_previous_command_argument"')===mainWrapper,"whole3204 wrapper inverse");
 return {emitted,derivations,mainWrapper,previousName,previous,current,original:old};
}