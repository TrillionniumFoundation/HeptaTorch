"use strict";
module.exports = function typedCheck(all, selected){
 const F={},errors=[],result={functions:0,blocks:0,instructions:0,calls:0,branches:0,max_block_parameters:0};
 for(const[n,s]of Object.entries(all)){
  const m=s.match(/^fn (\w+)\((.*?)\) -> \((.*?)\)/);if(!m)throw Error("header "+n);
  F[n]={args:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],ret:m[3]};
 }
 for(const n of selected){const s=all[n],blocks={},globalDefs=new Set();let current=null;result.functions++;
  for(const line of s.split("\n")){
   let m=line.match(/^block (\w+)\((.*)\)$/);
   if(m){if(blocks[m[1]])errors.push([n,"duplicate block",m[1]]);const vars=m[2]?m[2].split(",").map(x=>x.split(":")):[];current={name:m[1],vars,defs:Object.fromEntries(vars),lines:[],term:null};blocks[m[1]]=current;result.blocks++;result.max_block_parameters=Math.max(result.max_block_parameters,vars.length);if(vars.length>16)errors.push([n,m[1],"block arity",vars.length]);for(const [v]of vars){if(globalDefs.has(v))errors.push([n,"duplicate SSA",v]);globalDefs.add(v);}continue;}
   if(line.startsWith("  ")&&current)current.lines.push(line.trim());
  }
  for(const bl of Object.values(blocks)){
   const D={...bl.defs};
   function args(x){return x?x.split(","):[];}
   function checkEdge(name,astr){const ba=blocks[name],as=args(astr);result.branches++;if(!ba){errors.push([n,bl.name,"missing target",name]);return;}if(as.length!==ba.vars.length)errors.push([n,bl.name,"edge arity",name,as.length,ba.vars.length]);as.forEach((a,i)=>{if(!D[a])errors.push([n,bl.name,"edge use",a]);if(ba.vars[i]&&D[a]!==ba.vars[i][1])errors.push([n,bl.name,"edge type",a,D[a],ba.vars[i][1]]);});}
   let term=false;
   for(const line of bl.lines){
    if(term)errors.push([n,bl.name,"after terminator",line]);
    let m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
    if(m){const[,v,t,op,astr,attrs]=m,as=args(astr);result.instructions++;for(const a of as)if(!D[a])errors.push([n,bl.name,"undefined",a,line]);if(globalDefs.has(v))errors.push([n,"duplicate SSA",v]);globalDefs.add(v);
      if(op==="call"){result.calls++;const name=JSON.parse(attrs).function,fs=F[name];if(!fs)errors.push([n,bl.name,"missing callee",name]);else{if(fs.args.length!==as.length)errors.push([n,bl.name,"call arity",name,as.length,fs.args.length]);as.forEach((a,i)=>{if(fs.args[i]!==D[a])errors.push([n,bl.name,"call type",name,i,D[a],fs.args[i]]);});if(t!==fs.ret)errors.push([n,bl.name,"call return",name,t,fs.ret]);}}
      if(op.startsWith("compare.")&&t!=="bool")errors.push([n,bl.name,"compare return"]);
      if(op.startsWith("bool.")&&(t!=="bool"||as.some(a=>D[a]!=="bool")))errors.push([n,bl.name,"bool types"]);
      if(op==="select"&&(D[as[0]]!=="bool"||D[as[1]]!==t||D[as[2]]!==t))errors.push([n,bl.name,"select types",line]);
      D[v]=t;continue;
    }
    m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
    if(m){if(D[m[1]]!=="bool")errors.push([n,bl.name,"branch cond"]);checkEdge(m[2],m[3]);checkEdge(m[4],m[5]);term=true;continue;}
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){checkEdge(m[1],m[2]);term=true;continue;}
    m=line.match(/^ret\((.*)\)$/);if(m){if(D[m[1]]!==F[n].ret)errors.push([n,bl.name,"ret type",m[1],D[m[1]],F[n].ret]);term=true;continue;}
    if(line.startsWith("_ = buffer.")){result.instructions++;continue;}
    errors.push([n,bl.name,"unknown line",line]);
   }
   if(!term)errors.push([n,bl.name,"no terminator"]);
  }
 }
 return {result,errors};
};
