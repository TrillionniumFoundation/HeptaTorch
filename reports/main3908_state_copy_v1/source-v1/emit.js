"use strict";
function emitStateCopyKernels() {
  const prefix="state_copy60200_", functions=[];
  function fn(name,parameters,results) {
    let next=0;const lines=[],blocks=new Map(),edges=[],calls=[];
    const entry=parameters.map(t=>"v"+next+++":"+t);
    lines.push("fn "+name+"("+entry.join(",")+") -> ("+results.join(",")+") effects(read,write,trap) entry(start)");
    function block(label,types) {
      const vars=label==="start"?entry.map(x=>x.split(":")[0]):types.map(()=>"v"+next++);
      if(blocks.has(label))throw Error("duplicate block");
      blocks.set(label,types);lines.push("block "+label+"("+vars.map((v,i)=>v+":"+types[i]).join(",")+")");return vars;
    }
    function op(type,operation,args,attrs) {
      const v="v"+next++;lines.push("  "+v+":"+type+" = "+operation+"("+args.join(",")+")"+(attrs===undefined?"":" "+JSON.stringify(attrs)));return v;
    }
    function call(name,args,types=["u64"]) {
      const vars=types.map(()=>"v"+next++);
      lines.push("  "+vars.map((v,i)=>v+":"+types[i]).join(",")+" = call("+args.join(",")+") "+JSON.stringify({function:name}));
      calls.push(name);return types.length===1?vars[0]:vars;
    }
    function c(value){return op("u64","const",[],{value});}
    function cmp(kind,a,b){return op("bool","compare."+kind,[a,b]);}
    function and(a,b){return op("bool","bool.and",[a,b]);}
    function or(a,b){return op("bool","bool.or",[a,b]);}
    function add(a,b){return op("u64","int.add.wrap",[a,b]);}
    function sub(a,b){return op("u64","int.sub.wrap",[a,b]);}
    function mul(a,b){return op("u64","int.mul.wrap",[a,b]);}
    function load(s,p,off=0){return call(prefix+"getw",[s,off?add(p,c(off)):p]);}
    function jump(label,args){edges.push([label,args.length]);lines.push("  jump "+label+"("+args.join(",")+")");}
    function branch(v,left,a,right,b){edges.push([left,a.length],[right,b.length]);lines.push("  branch "+v+" "+left+"("+a.join(",")+") "+right+"("+b.join(",")+")");}
    function ret(values){lines.push("  ret("+values.join(",")+")");}
    function end(){for(const [label,count]of edges)if(!blocks.has(label)||blocks.get(label).length!==count)throw Error("edge arity: "+name+"/"+label);lines.push("end");const raw=lines.join("\n")+"\n";functions.push({name,raw,calls});return raw;}
    return {block,op,call,c,cmp,and,or,add,sub,mul,load,jump,branch,ret,end};
  }
  for(const [local,external,types]of [["getw","getw",["mutbuf","u64"]],["getr","getr",["readbuf","u64"]],["refuse","terror",["mutbuf","u64"]]]) {
    const f=fn(prefix+local,types,["u64"]),a=f.block("start",types);f.ret([f.call(external,a)]);f.end();
  }
  {
    // No Tensor/Storage/Version/AD allocation. The complete maximum affine
    // offset proves every nonnegative-stride address before any store.
    const f=fn(prefix+"layout",["mutbuf","u64","u64"],["u64","u64","u64"]);
    let [s,source,target]=f.block("start",["mutbuf","u64","u64"]);
    let sp=f.call("dptr",[s,source]),tp=f.call("dptr",[s,target]);
    let rank=f.load(s,sp),tr=f.load(s,tp),count=f.load(s,sp,8),tc=f.load(s,tp,8);
    let dtype=f.load(s,sp,576),td=f.load(s,tp,576);
    let sameRank=f.cmp("eq",rank,tr),range=f.cmp("le",rank,f.c(4)),sameCount=f.cmp("eq",count,tc);
    f.branch(f.and(f.and(sameRank,range),sameCount),"dtype",[s,source,target,sp,tp,rank,count,dtype,td],"shape_error",[s]);
    let a=f.block("dtype",["mutbuf","u64","u64","u64","u64","u64","u64","u64","u64"]);
    [s,source,target,sp,tp,rank,count,dtype,td]=a;
    let width=f.call("dtype_width",[dtype]);
    let legal=f.and(f.cmp("ne",dtype,f.c(3)),f.cmp("ne",width,f.c(0)));
    f.branch(f.and(f.cmp("eq",dtype,td),legal),"shape_begin",[s,source,target,sp,tp,rank,count,width],"dtype_error",[s]);
    [s,source,target,sp,tp,rank,count,width]=f.block("shape_begin",["mutbuf",...Array(7).fill("u64")]);
    const storageS=f.load(s,sp,216),storageT=f.load(s,tp,216),offsetS=f.load(s,sp,232),offsetT=f.load(s,tp,232);
    const sameStorage=f.cmp("eq",storageS,storageT),sameOffset=f.cmp("eq",offsetS,offsetT);
    const sameMap=f.and(sameStorage,sameOffset),zero=f.c(0),one=f.c(1);
    f.jump("shape_loop",[s,source,target,sp,tp,rank,count,width,zero,f.op("u64","select",[sameMap,one,zero])]);
    [s,source,target,sp,tp,rank,count,width,...a]=f.block("shape_loop",["mutbuf",...Array(9).fill("u64")]);
    let [axis,identity]=a;
    f.branch(f.cmp("lt",axis,rank),"shape_axis",[s,source,target,sp,tp,rank,count,width,axis,identity],"shape_done",[s,source,target,sp,tp,rank,count,width,identity]);
    [s,source,target,sp,tp,rank,count,width,axis,identity]=f.block("shape_axis",["mutbuf",...Array(9).fill("u64")]);
    let delta=f.mul(axis,f.c(8)),ss=f.load(s,f.add(sp,delta),96),ts=f.load(s,f.add(tp,delta),96);
    let sourceStride=f.load(s,f.add(sp,delta),128),targetStride=f.load(s,f.add(tp,delta),128);
    let strideOK=f.or(f.cmp("le",ss,f.c(1)),f.cmp("eq",sourceStride,targetStride));
    let stillSame=f.and(f.cmp("ne",identity,f.c(0)),strideOK);
    let nextIdentity=f.op("u64","select",[stillSame,f.c(1),f.c(0)]);
    f.branch(f.cmp("eq",ss,ts),"shape_loop",[s,source,target,sp,tp,rank,count,width,f.add(axis,f.c(1)),nextIdentity],"shape_error",[s]);
    [s,source,target,sp,tp,rank,count,width,identity]=f.block("shape_done",["mutbuf",...Array(8).fill("u64")]);
    f.branch(f.cmp("eq",count,f.c(0)),"success_skip",[width,count],"bounds",[s,source,target,sp,tp,rank,count,width,identity]);
    [s,source,target,sp,tp,rank,count,width,identity]=f.block("bounds",["mutbuf",...Array(8).fill("u64")]);
    const sa=f.call("rankn_clone_common_available",[s,source]),ta=f.call("rankn_clone_common_available",[s,target]);
    const capOK=f.and(f.cmp("ne",sa,f.c(0)),f.cmp("ne",ta,f.c(0)));
    f.branch(capOK,"max_offsets",[s,source,target,sp,tp,rank,count,width,identity,sa,ta],"failed",[]);
    [s,source,target,sp,tp,rank,count,width,identity,...a]=f.block("max_offsets",["mutbuf",...Array(10).fill("u64")]);
    const [scap,tcap]=a;
    const last=f.sub(count,f.c(1));
    const se=f.call("rankn_checked_linear_offset",[s,rank,f.add(sp,f.c(96)),f.add(sp,f.c(128)),last,scap]);
    const te=f.call("rankn_checked_linear_offset",[s,rank,f.add(tp,f.c(96)),f.add(tp,f.c(128)),last,tcap]);
    f.branch(f.and(f.cmp("ne",se,f.c(0)),f.cmp("ne",te,f.c(0))),"identity_gate",[s,target,sp,tp,count,width,identity,se,te],"corrupt",[s]);
    [s,target,sp,tp,count,width,identity,...a]=f.block("identity_gate",["mutbuf",...Array(8).fill("u64")]);
    let [sourceEnd,targetEnd]=a;
    f.branch(f.cmp("ne",identity,f.c(0)),"success_skip",[width,count],"nonoverlap",[s,target,sp,tp,count,width,sourceEnd,targetEnd]);
    [s,target,sp,tp,count,width,sourceEnd,targetEnd]=f.block("nonoverlap",["mutbuf",...Array(7).fill("u64")]);
    let separate=f.call("leaflayout2849_nonoverlap",[s,target]);
    f.branch(f.cmp("eq",separate,f.c(1)),"alias",[s,sp,tp,count,width,sourceEnd,targetEnd],"unsupported",[s]);
    [s,sp,tp,count,width,sourceEnd,targetEnd]=f.block("alias",["mutbuf",...Array(6).fill("u64")]);
    let storageDifferent=f.cmp("ne",f.load(s,sp,216),f.load(s,tp,216));
    const so=f.load(s,sp,232),to=f.load(s,tp,232);
    const exclusiveS=f.add(so,f.mul(sourceEnd,width)),exclusiveT=f.add(to,f.mul(targetEnd,width));
    const rangesDisjoint=f.or(f.cmp("le",exclusiveS,to),f.cmp("le",exclusiveT,so));
    f.branch(f.or(storageDifferent,rangesDisjoint),"success_copy",[width,count],"unsupported",[s]);
    [width,count]=f.block("success_skip",["u64","u64"]);f.ret([width,count,f.c(1)]);
    [width,count]=f.block("success_copy",["u64","u64"]);f.ret([width,count,f.c(0)]);
    for(const [label,status]of [["shape_error",2],["dtype_error",5],["unsupported",7],["corrupt",9]]){
      [s]=f.block(label,["mutbuf"]);f.call(prefix+"refuse",[s,f.c(status)]);f.jump("failed",[]);
    }
    f.block("failed",[]);let z=f.c(0);f.ret([z,z,z]);f.end();
  }
  {
    const f=fn(prefix+"copy_words",["mutbuf","u64","u64","u64","u64"],["u64"]);
    let[s,source,target,width,count]=f.block("start",["mutbuf",...Array(4).fill("u64")]);
    f.jump("loop",[s,source,target,width,count,f.c(0)]);
    let index;[s,source,target,width,count,index]=f.block("loop",["mutbuf",...Array(5).fill("u64")]);
    f.branch(f.cmp("lt",index,count),"word",[s,source,target,width,count,index],"done",[]);
    [s,source,target,width,count,index]=f.block("word",["mutbuf",...Array(5).fill("u64")]);
    const sourceAt=f.call("taddr",[s,source,index]),targetAt=f.call("taddr",[s,target,index]);
    const word=f.call("typed_load",[s,sourceAt,width]);f.call("typed_store",[s,targetAt,width,word]);
    f.jump("loop",[s,source,target,width,count,f.add(index,f.c(1))]);
    f.block("done",[]);f.ret([f.c(1)]);f.end();
  }
  {
    const f=fn(prefix+"tensor",["mutbuf","u64","u64"],["u64"]);
    let[s,source,target]=f.block("start",["mutbuf","u64","u64"]);
    let[width,count,skip]=f.call(prefix+"layout",[s,source,target],["u64","u64","u64"]);
    f.branch(f.cmp("ne",width,f.c(0)),"version",[s,source,target,width,count,skip],"failed",[]);
    [s,source,target,width,count,skip]=f.block("version",["mutbuf",...Array(5).fill("u64")]);
    const ready=f.call("version_can_bump",[s,target,f.c(1)]);
    f.branch(f.cmp("eq",ready,f.c(1)),"choose",[s,source,target,width,count,skip],"failed",[]);
    [s,source,target,width,count,skip]=f.block("choose",["mutbuf",...Array(5).fill("u64")]);
    f.branch(f.cmp("ne",skip,f.c(0)),"commit",[s,target],"copy",[s,source,target,width,count]);
    [s,source,target,width,count]=f.block("copy",["mutbuf",...Array(4).fill("u64")]);
    const copied=f.call(prefix+"copy_words",[s,source,target,width,count]);
    f.branch(f.cmp("eq",copied,f.c(1)),"commit",[s,target],"failed",[]);
    [s,target]=f.block("commit",["mutbuf","u64"]);f.ret([f.call("bump_version",[s,target])]);
    f.block("failed",[]);f.ret([f.c(0)]);f.end();
  }
  {
    const f=fn(prefix+"emit_response",["mutbuf","mutbuf","u64","u64","u64"],["u64"]);
    let[s,o,at,result,payload]=f.block("start",["mutbuf","mutbuf",...Array(3).fill("u64")]);
    const zero=f.c(0),error=f.load(s,zero),bad=f.cmp("ne",error,zero);
    const value=f.op("u64","select",[bad,zero,result]),size=f.op("u64","select",[bad,zero,payload]);
    f.call("putw",[o,at,f.c(60200)]);f.call("putw",[o,f.add(at,f.c(8)),error]);
    f.call("putw",[o,f.add(at,f.c(16)),value]);f.call("putw",[o,f.add(at,f.c(24)),size]);
    f.ret([f.add(f.add(at,f.c(32)),size)]);f.end();
  }
  {
    const f=fn(prefix+"command",["readbuf","mutbuf","mutbuf","u64","u64","u64"],["u64"]);
    let[r,o,s,rec,at,floor]=f.block("start",["readbuf","mutbuf","mutbuf",...Array(3).fill("u64")]);
    const get=off=>f.call(prefix+"getr",[r,f.add(rec,f.c(off))]);
    let version=get(8),action=get(16),destHandle=get(24),sourceHandle=get(32),nograd=get(40),r48=get(48),r56=get(56);
    let one=f.c(1),zero=f.c(0);
    let header=f.and(f.and(f.cmp("eq",version,one),f.cmp("eq",action,one)),f.cmp("eq",nograd,one));
    header=f.and(header,f.and(f.cmp("eq",r48,zero),f.cmp("eq",r56,zero)));
    f.branch(header,"lookup",[s,o,at,destHandle,sourceHandle],"format",[s,o,at]);
    [s,o,at,destHandle,sourceHandle]=f.block("lookup",["mutbuf","mutbuf",...Array(3).fill("u64")]);
    let target=f.call("public_node",[s,destHandle]),source=f.call("public_node",[s,sourceHandle]);
    const live=f.and(f.cmp("ne",target,f.c(0)),f.cmp("ne",source,f.c(0)));
    f.branch(live,"tensor",[s,o,at,target,source],"failed",[s,o,at]);
    [s,o,at,target,source]=f.block("tensor",["mutbuf","mutbuf",...Array(3).fill("u64")]);
    const ok=f.call(prefix+"tensor",[s,source,target]),dp=f.call("dptr",[s,target]);
    const canonical=f.load(s,dp,192),result=f.op("u64","select",[f.cmp("ne",ok,f.c(0)),canonical,f.c(0)]);
    f.ret([f.call(prefix+"emit_response",[s,o,at,result,f.c(0)])]);
    [s,o,at]=f.block("format",["mutbuf","mutbuf","u64"]);f.call(prefix+"refuse",[s,f.c(7)]);f.jump("failed",[s,o,at]);
    [s,o,at]=f.block("failed",["mutbuf","mutbuf","u64"]);let z=f.c(0);f.ret([f.call(prefix+"emit_response",[s,o,at,z,z])]);f.end();
  }
  {
    const f=fn("command",["readbuf","mutbuf","mutbuf","u64","u64","u64"],["u64"]);
    let a=f.block("start",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);
    const opcode=f.call(prefix+"getr",[a[0],a[3]]);
    f.branch(f.cmp("eq",opcode,f.c(60200)),"selected",a,"previous",a);
    a=f.block("selected",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);f.ret([f.call(prefix+"command",a)]);
    a=f.block("previous",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);f.ret([f.call(prefix+"previous_command",a)]);f.end();
  }
  return {schema:"heptatorch.state-copy60200.authored-native-bodies.v1",functions,kernels:functions.filter(f=>f.name!=="command").map(f=>f.raw).join(""),router:functions.find(f=>f.name==="command").raw};
}
