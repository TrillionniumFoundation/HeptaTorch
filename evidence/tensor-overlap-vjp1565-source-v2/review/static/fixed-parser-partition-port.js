(function(U){
 const need=(v,m)=>{if(!v)throw Error(m)},n="[A-Za-z_][A-Za-z_0-9]*";
 const lim={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 const call=t=>[...t.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 function parse(raw,unit=false){
  need(!/[^\x00-\x7f]/.test(raw),"ASCII exact byte-addressed HIA");const first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+n+"\\n").exec(raw);need(first,"header");
  let at=first[0].length,exports=[];if(raw.slice(at).startsWith("exports(")){const end=raw.indexOf(")\n",at);need(end>=0,"exports end");exports=raw.slice(at+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+n+"$").test(x)),"exports syntax");at=end+2}
  need(Boolean(exports.length)===unit,"unit exports");const defs={},imports={},sigs={},calls={};
  const h=new RegExp("^fn ("+n+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+n+"\\))\\n");
  while(at<raw.length){
   const m=h.exec(raw.slice(at));need(m,"unparsed at "+at);const name=m[1];need(!(name in sigs),"unique");
   const pars=m[2]?m[2].split(","):[],res=m[3]?m[3].split(","):[],eff=m[4]?m[4].split(","):[];
   need(pars.every(x=>new RegExp("^"+n+":"+n+"$").test(x))&&pars.length<=lim.parameters&&res.length<=lim.results&&new Set(eff).size===eff.length,"signature");
   sigs[name]=[pars.map(x=>x.split(":")[1]),res,eff.slice().sort()];
   if(m[5]==="external()"){imports[name]=sigs[name];at+=m[0].length;continue}
   const end=raw.indexOf("\nend\n",at+m[0].length);need(end>=0,"end");const body=raw.slice(at,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
   need(blocks.length>0&&blocks.length<=lim.blocks_per_function&&blocks.every(x=>!x[1]||x[1].split(",").length<=lim.parameters),"block bounds");
   const targets=call(body);need(targets.length===(body.match(/ = call\(/g)||[]).length,"all calls");
   defs[name]=body;calls[name]=[...new Set(targets)];at=end+5;
  }
  need(Object.keys(defs).length&&exports.every(x=>x in defs),"nonempty definitions and exports");
  if(!unit)need(Object.keys(imports).length===0,"no aggregate imports");
  const blocks=(raw.match(/^block /gm)||[]).length,instructions=(raw.match(/ = /g)||[]).length;
  if(unit){need(raw.length<=lim.source_bytes&&Object.keys(sigs).length<=lim.functions&&blocks<=lim.blocks&&instructions<=lim.instructions,"unit limits");for(const [name,c]of Object.entries(calls))need(c.every(x=>x in sigs),"undeclared "+name)}
  return{definitions:defs,imports,signatures:sigs,exports,calls,functions:Object.keys(defs).length,blocks,instructions};
 }
 function partition(runtime,rng,owners,prefix){
  const runtimeParsed=parse(runtime),core=runtimeParsed.definitions,support=parse(rng,true),external=new Set(support.exports),ordered=[],done=new Set(),active=new Set();
  function visit(name){if(external.has(name))return;need(name in core&&!active.has(name),"missing/cyclic "+name);if(done.has(name))return;active.add(name);for(const called of [...new Set(call(core[name]))].sort())visit(called);active.delete(name);done.add(name);ordered.push(name)}
  for(const name of Object.keys(core))visit(name);
  const groups=[];let group=[],instructions=0,blocks=0;
  for(const name of ordered){const b=core[name],ni=(b.match(/ = /g)||[]).length,nb=(b.match(/^block /gm)||[]).length;if(group.length&&(instructions+ni>3600||blocks+nb>1000||group.length>=65)){groups.push(group);group=[];instructions=0;blocks=0}group.push(name);instructions+=ni;blocks+=nb}
  if(group.length)groups.push(group);
  const units=[["rng03",rng]];
  groups.forEach((names,i)=>{const calls=new Set(names.flatMap(name=>call(core[name]))),local=new Set(names),declarations=[];for(const name of [...calls].filter(x=>!local.has(x)).sort()){const b=external.has(name)?support.definitions[name]:core[name];need(b,"declaration");declarations.push(b.split("\n")[0].replace(/ entry\(\w+\)$/," external()")+"\n")}const module=prefix+"_"+String(i).padStart(2,"0");units.push([module,"hia-asm.v1 hepta.hia.program.v8 "+module+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(x=>core[x]).join("")])});
  units.push(["owners",owners]);need(units.length>=3&&units.length<=lim.objects,"object bounds");
  for(const[name,body]of units)parse(body,true);
  const manifest={schema:"heptatorch.complete-runtime-source.v1",name:prefix,runtime:{path:"runtime.hepta",sha256:U.pin(runtime).sha256,functions:runtimeParsed.functions,blocks:runtimeParsed.blocks,instructions:runtimeParsed.instructions},units:units.map(([name,body])=>({name,path:name+".hepta",sha256:U.pin(body).sha256}))};
  return{manifest,unit_pins:units.map(([name,body])=>({name,...U.pin(body)})),limits:lim};
 }
 return{parse,partition};
})